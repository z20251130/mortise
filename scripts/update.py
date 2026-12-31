#!/usr/bin/env python3
"""Mortise 更新器：定位 → 读旧基线 → git 前置 → fetch → 比对 → pull →
调用安装器 → 按基线比对变更 → 打印「Mortise 更新结果」。

用法：``python3 scripts/update.py [--root DIR] [--dry-run] [--agent <id>] [--json]``

- 十个阶段顺序固定，任一阶段失败即停止后续；git 命令只用清单内的只读命令
  （``rev-parse HEAD`` / ``branch --show-current`` / ``rev-parse --abbrev-ref
  @{u}`` / ``rev-list --count`` / ``status --porcelain`` / ``log --name-only
  --format=``）与写命令（``fetch`` / ``pull --ff-only``），均带 ``-C <root>``、
  列表传参、utf-8；fetch / pull 失败时原始输出原样进 stderr，成功时丢弃。
- 安装器只以子进程 ``python3 <root>/scripts/install.py --json`` 调用，绝不
  import 其内部函数；更新器不直接调用 ``orca``，不读写 ``~/.orca/``。
- ``--dry-run`` 只做阶段 0–4：不 pull、不调安装器、不动基线。
- 退出码：``0`` 跑完（含「已是最新」）；``1`` 失败；``2`` 安装器退出 2
  （有岗位待出卡），照透。

安装器子进程超时缺省 1680s（构建 600s + 九次 orca 调用 × 120s）；环境变量
``UPDATE_INSTALLER_TIMEOUT`` 可覆盖秒数（仅供测试缩短超时）。
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

INSTALLER_TIMEOUT = 1680
GIT_TIMEOUT = 30

# 安装器「章程过期」下一步话术（逐字同源，spec 详细设计 3；与
# scripts/install.py 的 CHARTER_STALE_NEXT_STEP 保持一致；「要你动手」类别 1
# = 「<岗位名> Bot：」+ 本句，不再自嵌新句全文）。
CHARTER_STALE_NEXT_STEP = (
    "章程是旧版：这句负责内容只在建 Bot 时写入一次，Orca 没有修改界面；"
    "要核对一致只能删除该 Bot 后重跑"
    "（会重新出卡并填入新句，会丢该 Bot 的聊天记录，建好后要重新关联项目）；"
    "忽略也不影响章程生效（章程本体在 SOUL.md 与岗位技能里，照常生效）"
)

# 安装器「旧名待改名」「名字拼写不符」「重名」下一步话术（与 scripts/install.py
# 的同名常量逐字同源，由 tests 锁相等；spec 方案 5）。占位符：{correct} 正确
# Bot 名；{name} 重名 Bot 名；{count} 重名条数。使用侧同键 .format。
RENAME_NEXT_STEP = (
    "旧名待改名：这个 Bot 是 Mortise 的岗位 Bot（负责内容带岗位签名），"
    "但名字还是不带前缀的旧名，列表里认不出、按名派活也找不到；"
    "请在 Orca 界面把它改名为「{correct}」（间隔号 U+00B7，首尾不带空格）；"
    "改名只是换名字：聊天记录、记忆、关联项目都原样保留；"
    "若界面改不了名也不影响使用——派活时按负责内容里的岗位签名仍能认出它"
)
RENAME_STALE_NEXT_STEP = (
    "旧名待改名：这个 Bot 是 Mortise 的岗位 Bot（负责内容带岗位签名），"
    "但名字还是不带前缀的旧名，且负责内容是旧版句子；"
    "请在 Orca 界面把它改名为「{correct}」（间隔号 U+00B7，首尾不带空格）；"
    "改名只是换名字：聊天记录、记忆、关联项目都原样保留，旧版负责内容照常生效"
    "（章程本体在 SOUL.md 与岗位技能里）；"
    "若界面改不了名也不影响使用——派活时按负责内容里的岗位签名仍能认出它"
)
MISSPELLED_NAME_NEXT_STEP = (
    "名字拼写不符：这个 Bot 的名字与「{correct}」不一致"
    "（大小写、间隔号或空格敲偏了），按名派活会找不到；"
    "请在 Orca 界面把它改名为完全一致的「{correct}」（间隔号 U+00B7，首尾不带空格）；"
    "改名只是换名字：聊天记录、记忆、关联项目都原样保留；"
    "若界面改不了名也不影响使用——派活时按负责内容里的岗位签名仍能认出它"
)
DUPLICATE_NAME_NOTICE = (
    "重名：叫「{name}」的 Bot 有 {count} 个，按名派活只取列表第一个，命中谁不确定；"
    "请在 Orca 界面删到只剩一个；留下的 Bot 照常工作，"
    "它的聊天记录、记忆、关联项目与章程都不受影响；"
    "一时不删也不影响使用，只是派活可能命中同名里的另一个；"
    "删除多余的会丢被删 Bot 的聊天记录与记忆，关联项目要重新设置"
)

# 安装器「旧名并存」下一步话术（spec 方案 1）：新名 Bot 已建好（岗位 id 在安装
# 器 alreadyBuilt 里）时，旧名条目不再催改名，改报「旧名多余」；占位符
# {correct} 正确 Bot 名，使用侧同键 .format。两条路各说代价（不把业主往丢记录
# 的方向引）；话术不区分「章程是旧句」——旧 Bot 多余，章程新旧无关。
LEGACY_REDUNDANT_NEXT_STEP = (
    "旧名多余：新名 Bot「{correct}」已建好，派活认新名；"
    "旧名 Bot 与它重复，请在 Orca 界面删到只剩一个；"
    "留新名、删旧名 Bot，会丢旧 Bot 的聊天记录与记忆；"
    "留旧名、删新名 Bot，什么都不丢，下次更新按「待改名」提示改名；"
    "一时不删不影响使用"
)


class UpdateError(Exception):
    """任一阶段失败：携带阶段名与完整消息（stderr 原样打印）。"""

    def __init__(self, stage: str, message: str):
        super().__init__(message)
        self.stage = stage
        self.message = message


def _git(root: Path, git_args: list[str]) -> tuple[int, str, str]:
    """带 -C <root> 列表传参运行 git，返回 (退出码, stdout, stderr)。"""
    argv = ["git", "-C", str(root), *git_args]
    try:
        proc = subprocess.run(
            argv, capture_output=True, encoding="utf-8", timeout=GIT_TIMEOUT
        )
    except subprocess.TimeoutExpired:
        return 124, "", f"git {' '.join(git_args)} 超过 {GIT_TIMEOUT}s"
    except OSError as exc:
        return 127, "", str(exc)
    return proc.returncode, proc.stdout, proc.stderr


def _installer_timeout() -> int:
    raw = os.environ.get("UPDATE_INSTALLER_TIMEOUT")
    if raw:
        try:
            return int(raw)
        except ValueError:
            pass
    return INSTALLER_TIMEOUT


def read_old_baseline(root: Path, res: dict) -> dict | None:
    """阶段 1 读旧基线；损坏时 stderr 一行提示并按无基线处理。"""
    path = root / ".install-state.json"
    if not path.exists():
        return None
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(doc, dict) or "commit" not in doc or "roles" not in doc:
            raise ValueError("基线缺少 commit/roles 字段")
    except (OSError, ValueError):
        print("基线文件损坏，按无基线处理", file=sys.stderr, flush=True)
        return None
    res["hadBaseline"] = True
    return doc


def run_installer(root: Path, agent: str | None) -> tuple[dict, int]:
    """阶段 6 调用安装器：捕获输出、转发 stderr、解析最后一个非空行。"""
    argv = [sys.executable, str(root / "scripts" / "install.py"), "--root", str(root)]
    if agent:
        argv += ["--agent", agent]
    argv += ["--json"]
    timeout = _installer_timeout()
    try:
        proc = subprocess.run(
            argv,
            capture_output=True,
            encoding="utf-8",
            timeout=timeout,
            cwd=str(root),
        )
    except subprocess.TimeoutExpired:
        raise UpdateError("install", f"安装器超过 {timeout}s 未结束")
    if proc.stderr:
        sys.stderr.write(proc.stderr)
        if not proc.stderr.endswith("\n"):
            sys.stderr.write("\n")
        sys.stderr.flush()
    inst = _parse_last_json_line(proc.stdout)
    if proc.returncode not in (0, 2):
        # 退出码 1（或其他）：解析成功打印 error.message，失败打印 stdout 末 20 行。
        if isinstance(inst, dict) and isinstance(inst.get("error"), dict) \
                and inst["error"].get("message"):
            raise UpdateError("install", str(inst["error"]["message"]))
        tail = "\n".join(proc.stdout.strip().splitlines()[-20:])
        raise UpdateError("install", tail or f"安装器退出码 {proc.returncode}")
    if inst is None:
        tail = "\n".join(proc.stdout.strip().splitlines()[-20:])
        message = "安装器输出无法解析" if not tail else f"{tail}\n安装器输出无法解析"
        raise UpdateError("install", message)
    return inst, proc.returncode


def _parse_last_json_line(stdout: str) -> dict | None:
    """安装器构建阶段不捕获 build.py 输出，JSON 之前会有文案：取最后一个非空行。"""
    for line in reversed(stdout.splitlines()):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            doc = json.loads(stripped)
        except ValueError:
            return None
        return doc if isinstance(doc, dict) else None
    return None


def load_manifest(root: Path) -> list[dict]:
    """阶段 6 收尾：读取安装后清单，只取每个岗位的 id 与 name（章程条目不再
    嵌入新句全文，purpose 用不到）。"""
    path = root / "seats" / "orca" / "manifest.json"
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
        roles = doc["roles"]
        if not isinstance(roles, list) or not roles:
            raise ValueError("roles 必须是非空数组")
        for role in roles:
            for field in ("id", "name"):
                if not isinstance(role.get(field), str) or not role[field]:
                    raise ValueError(f"清单项缺少字段 {field}")
        return roles
    except (OSError, ValueError, KeyError, TypeError):
        raise UpdateError("manifest", "安装后清单不可读")


def compute_changes(
    root: Path, old: dict | None, new: str, manifest_roles: list[dict], res: dict
) -> tuple[dict, set[str], bool]:
    """阶段 7 变更比对；返回 (技能变更, 非岗位包改动文件集合, 是否按无基线处理)。"""
    skill_changes: dict[str, list[str]] = {}
    other_files: set[str] = set()
    no_baseline = old is None or not old.get("commit")
    if no_baseline:
        return skill_changes, other_files, True
    old_commit = str(old["commit"])
    manifest_ids = [role["id"] for role in manifest_roles]
    try:
        for rid in manifest_ids:
            code, out, err = _git(
                root,
                [
                    "log", "--name-only", "--format=",
                    f"{old_commit}..{new}",
                    "--", f"seats/orca/{rid}/",
                ],
            )
            if code != 0:
                reason = (err or out).strip() or f"log 退出码 {code}"
                raise RuntimeError(reason)
            prefix = f"seats/orca/{rid}/.agents/skills/"
            skills = set()
            for line in out.splitlines():
                path = line.strip()
                if path.startswith(prefix):
                    skill = path[len(prefix):].split("/")[0]
                    if skill:
                        skills.add(skill)
            if skills:
                skill_changes[rid] = sorted(skills)
        code, out, err = _git(
            root, ["log", "--name-only", "--format=", f"{old_commit}..{new}"]
        )
        if code != 0:
            reason = (err or out).strip() or f"log 退出码 {code}"
            raise RuntimeError(reason)
        role_prefixes = tuple(f"seats/orca/{rid}/" for rid in manifest_ids)
        for line in out.splitlines():
            path = line.strip()
            if path and not path.startswith(role_prefixes):
                other_files.add(path)
    except RuntimeError as exc:
        print(f"变更比对失败：{exc}，按无基线处理", file=sys.stderr, flush=True)
        return {}, set(), True
    return skill_changes, other_files, False


def _name_issue_entries(inst: dict, key: str) -> list[dict]:
    """安装器新列表三键之一（legacyNamed/misspelledNames/duplicates）：缺键按
    []，非 dict 项过滤（兼容旧安装器输出，Review Focus：新旧脚本次序颠倒）。"""
    entries = inst.get(key)
    if not isinstance(entries, list):
        return []
    return [item for item in entries if isinstance(item, dict)]


def build_todo(
    root: Path,
    manifest_roles: list[dict],
    inst: dict,
    added: list[str],
    removed: list[str],
    removed_names: dict[str, str],
) -> list[dict]:
    """「要你动手」八类事项，按固定顺序逐条编号（类别 1–6 每岗位一条，7–8 各一条）。"""
    name_by_id = {role["id"]: role["name"] for role in manifest_roles}
    built_ids = set(inst.get("alreadyBuilt") or [])
    todo: list[dict] = []
    for rid in inst.get("staleCharters", []):
        name = name_by_id.get(rid, rid)
        todo.append({
            "kind": "charter",
            "text": f"{name} Bot：{CHARTER_STALE_NEXT_STEP}",
            "roleId": rid,
            "paths": None,
        })
    for entry in _name_issue_entries(inst, "legacyNamed"):
        rid = entry.get("id")
        name = name_by_id.get(rid, rid)
        correct = name_by_id.get(rid) or entry.get("name") or rid
        if rid in built_ids:
            # 并存（spec 方案 1）：新名 Bot 已建，改报旧名多余，不再催改名；
            # 话术不区分章程新旧。
            wording_text = LEGACY_REDUNDANT_NEXT_STEP.format(correct=correct)
        else:
            wording = (
                RENAME_STALE_NEXT_STEP if entry.get("charterStale") else RENAME_NEXT_STEP
            )
            wording_text = wording.format(correct=correct)
        todo.append({
            "kind": "rename",
            "text": f"{name} Bot：{wording_text}",
            "roleId": rid,
            "paths": None,
        })
    for entry in _name_issue_entries(inst, "misspelledNames"):
        rid = entry.get("id")
        name = name_by_id.get(rid, rid)
        correct = name_by_id.get(rid) or entry.get("name") or rid
        todo.append({
            "kind": "rename",
            "text": f"{name} Bot：{MISSPELLED_NAME_NEXT_STEP.format(correct=correct)}",
            "roleId": rid,
            "paths": None,
        })
    for entry in _name_issue_entries(inst, "duplicates"):
        rid = entry.get("id")
        dup_name = entry.get("name")
        if not isinstance(dup_name, str) or not dup_name:
            dup_name = name_by_id.get(rid, rid)
        # 兜底（spec 方案 3，BUG-011）：缺 id 时展示名回退到条目名；缺 count
        # 取缺省值 2（重名至少两个）——话术不得出现 None。
        name = name_by_id.get(rid) or dup_name
        count = entry.get("count")
        if not isinstance(count, int) or isinstance(count, bool):
            count = 2
        todo.append({
            "kind": "duplicate",
            "text": (
                f"{name}："
                + DUPLICATE_NAME_NOTICE.format(name=dup_name, count=count)
            ),
            "roleId": rid,
            "paths": None,
        })
    for rid in inst.get("offered", []):
        name = name_by_id.get(rid, rid)
        todo.append({
            "kind": "offer",
            "text": (
                f"{name}（新增）：点卡片上的 Create bot，再到 设置 → 技能 → 关联项目"
                f" 只勾 {rid}"
            ),
            "roleId": rid,
            "paths": None,
        })
    for rid in inst.get("pendingOffers", []):
        name = name_by_id.get(rid, rid)
        todo.append({
            "kind": "pendingOffer",
            "text": (
                f"{name}（新增）：在任一 Orca Bot 的聊天里让 Bot 运行："
                f"python3 {root}/scripts/update.py"
            ),
            "roleId": rid,
            "paths": None,
        })
    for rid in removed:
        name = removed_names.get(rid, rid)
        todo.append({
            "kind": "removedRole",
            "text": f"被移除的岗位 {name}：其 Bot 若还在，到 Orca 里手动处理",
            "roleId": rid,
            "paths": None,
        })
    elsewhere = list(inst.get("elsewhereRegistrations", []))
    if elsewhere:
        todo.append({
            "kind": "elsewhereRegistrations",
            "text": f"旧位置登记（{len(elsewhere)} 条，指向其他目录下的 Mortise，请手动移除）：",
            "roleId": None,
            "paths": elsewhere,
        })
    stale_regs = list(inst.get("staleRegistrations", []))
    if stale_regs:
        todo.append({
            "kind": "staleRegistrations",
            "text": f"过期登记（{len(stale_regs)} 条，当前目录下已不存在的岗位，请手动移除）：",
            "roleId": None,
            "paths": stale_regs,
        })
    return todo


def _header(res: dict, new_commit: str, old: dict | None, pulled: bool) -> str:
    """首行：箭头只在本次确实拉取且有旧基线时出现；dirty 为真加后缀。"""
    new_short = new_commit[:7]
    old_commit = (old or {}).get("commit")
    if pulled and old_commit:
        core = f"{res['root']}，{str(old_commit)[:7]} → {new_short}，{res['branch']}"
    else:
        core = f"{res['root']}，{new_short}，{res['branch']}"
    if res["dirty"]:
        core += "，工作区有未提交改动"
    return f"Mortise 更新结果（{core}）"


def update(args: argparse.Namespace, res: dict) -> int:
    """阶段 0–9 顺序固定；返回安装器退出码（决定最终退出码 0/2）。"""
    root = Path(args.root).resolve()
    res["root"] = str(root)

    # 阶段 0 定位
    if not (root / "scripts" / "install.py").is_file():
        raise UpdateError(
            "locate", f"{root} 不是 Mortise 检出（缺少 scripts/install.py）"
        )

    # 阶段 1 读旧基线
    old = read_old_baseline(root, res)
    res["oldCommit"] = old.get("commit") if old else None

    # 阶段 2 git 前置（只读）；dirty 无论走哪条路径都在这里取一次
    code, out, _err = _git(root, ["rev-parse", "HEAD"])
    if code != 0:
        raise UpdateError(
            "git", "非 git 检出，无法更新；手动处理代码后可运行 scripts/install.py"
        )
    head = out.strip()
    code, out, _err = _git(root, ["branch", "--show-current"])
    branch = out.strip()
    if code != 0 or not branch:
        raise UpdateError(
            "git", "detached HEAD，不在分支上，无法更新；开发检出请手动 git pull"
        )
    res["branch"] = branch
    code, _out, _err = _git(root, ["rev-parse", "--abbrev-ref", "@{u}"])
    if code != 0:
        raise UpdateError("git", "当前分支没有上游，无法更新")
    code, out, _err = _git(root, ["status", "--porcelain"])
    res["dirty"] = bool(out.strip()) if code == 0 else False

    # 阶段 3 fetch
    code, out, err = _git(root, ["fetch"])
    if code != 0:
        raw = f"{out.strip()}\n{err.strip()}".strip()
        raise UpdateError(
            "fetch", f"{raw}\n拉取远端信息失败，已停下，未做任何改动"
        )

    # 阶段 4 比对
    code, out, _err = _git(root, ["rev-list", "--count", "HEAD..@{u}"])
    if code != 0 or not out.strip().isdigit():
        raise UpdateError("compare", "无法确定落后提交数（git rev-list 失败）")
    behind = int(out.strip())
    code, out, _err = _git(root, ["rev-list", "--count", "@{u}..HEAD"])
    if code != 0 or not out.strip().isdigit():
        raise UpdateError("compare", "无法确定领先提交数（git rev-list 失败）")
    ahead = int(out.strip())
    res["behind"] = behind
    res["ahead"] = ahead
    res["alreadyLatest"] = behind == 0 and ahead == 0
    res["localAhead"] = behind == 0 and ahead > 0
    if behind > 0 and ahead > 0:
        raise UpdateError(
            "compare",
            f"本地与远端分叉（本地领先 {ahead}，落后 {behind}），"
            "无法快进更新；开发检出请手动处理",
        )
    pulled = behind > 0

    # --dry-run 只做到这里：不 pull、不调安装器、不动基线。
    if args.dry_run:
        res["newCommit"] = head
        if not args.json:
            print(_header(res, head, old, False), flush=True)
            if behind > 0:
                print(f"远端领先 {behind} 个提交，将拉取。", flush=True)
            elif res["localAhead"]:
                print(
                    f"本地领先远端 {ahead} 个提交（开发检出？），未拉取。",
                    flush=True,
                )
            else:
                print("已是最新，未拉取。", flush=True)
        return 0

    # 阶段 5 pull
    if pulled:
        if res["dirty"] and not args.json:
            print("工作区有未提交改动，拉取若冲突会停下", flush=True)
        code, out, err = _git(root, ["pull", "--ff-only"])
        if code != 0:
            raw = f"{out.strip()}\n{err.strip()}".strip()
            raise UpdateError("pull", f"{raw}\n拉取失败，已停下，未继续安装")
        res["pulled"] = True

    # 阶段 6 调用安装器
    inst, install_exit = run_installer(root, args.agent)
    res["installExit"] = install_exit
    manifest_roles = load_manifest(root)

    # 阶段 7 变更比对：拉取后必须能确定新 HEAD，失败即停，不回落到拉取前 head。
    code, out, _err = _git(root, ["rev-parse", "HEAD"])
    if code != 0:
        raise UpdateError(
            "git", f"拉取后无法确定新 HEAD（git rev-parse HEAD 退出码 {code}），已停下"
        )
    new = out.strip()
    res["newCommit"] = new
    skill_changes, other_files, no_baseline = compute_changes(
        root, old, new, manifest_roles, res
    )
    res["skillChanges"] = skill_changes
    res["otherChangedFiles"] = len(other_files)

    manifest_ids = [role["id"] for role in manifest_roles]
    name_by_id = {role["id"]: role["name"] for role in manifest_roles}
    if old:
        old_entries = [
            entry
            for entry in old.get("roles", [])
            if isinstance(entry, dict) and entry.get("id")
        ]
        old_ids = [entry["id"] for entry in old_entries]
        added = [rid for rid in manifest_ids if rid not in set(old_ids)]
        removed = [rid for rid in old_ids if rid not in set(manifest_ids)]
        removed_names = {
            entry["id"]: entry.get("name") or entry["id"] for entry in old_entries
        }
    else:
        added = list(dict.fromkeys(
            list(inst.get("registered", []))
            + list(inst.get("offered", []))
            + list(inst.get("pendingOffers", []))
        ))
        removed = []
        removed_names = {}
    res["addedRoles"] = added
    res["removedRoles"] = removed

    stale = list(inst.get("staleCharters", []))
    unverifiable = inst.get("unverifiableCharters")
    if not isinstance(unverifiable, list):
        # 安装器 JSON 缺该键按空数组。
        unverifiable = []
    unverifiable = [item for item in unverifiable if isinstance(item, dict)]
    unverifiable_reasons = {
        item.get("id"): item.get("reason")
        for item in unverifiable
        if isinstance(item.get("id"), str)
    }
    offered = list(inst.get("offered", []))
    pending = list(inst.get("pendingOffers", []))
    res["staleCharters"] = stale
    res["unverifiableCharters"] = unverifiable
    res["offered"] = offered
    res["pendingOffers"] = pending
    res["registered"] = list(inst.get("registered", []))
    res["elsewhereRegistrations"] = list(inst.get("elsewhereRegistrations", []))
    res["staleRegistrations"] = list(inst.get("staleRegistrations", []))
    legacy_named = _name_issue_entries(inst, "legacyNamed")
    misspelled = _name_issue_entries(inst, "misspelledNames")
    duplicates = _name_issue_entries(inst, "duplicates")
    res["legacyNamed"] = legacy_named
    res["misspelledNames"] = misspelled
    res["duplicates"] = duplicates
    rename_ids = {
        entry.get("id")
        for entry in legacy_named + misspelled
        if isinstance(entry.get("id"), str)
    }
    duplicate_ids = {
        entry.get("id") for entry in duplicates if isinstance(entry.get("id"), str)
    }

    # 阶段 8 报告
    todo = build_todo(root, manifest_roles, inst, added, removed, removed_names)
    res["todo"] = todo
    if not args.json:
        print(_header(res, new, old, pulled), flush=True)
        if pulled:
            print(f"远端领先 {behind} 个提交，已快进拉取。", flush=True)
        elif res["localAhead"]:
            print(f"本地领先远端 {ahead} 个提交（开发检出？），未拉取。", flush=True)
        else:
            print("已是最新，未拉取。", flush=True)
        count_line = (
            f"技能改动 {len(skill_changes)} 个岗位包（已自动生效）；"
            f"章程要改 {len(stale)}；待改名 {len(legacy_named) + len(misspelled)}；"
            f"重名 {len(duplicates)}；新增 {len(added)}；移除 {len(removed)}。"
        )
        if no_baseline:
            count_line += "无基线：本次不列技能变更，下次更新起列出。"
        print(count_line, flush=True)

        listed_ids = [
            rid
            for rid in manifest_ids
            if rid in skill_changes or rid in stale or rid in added
            or rid in unverifiable_reasons
            or rid in rename_ids or rid in duplicate_ids
        ] + [rid for rid in removed]
        if listed_ids:
            for rid in listed_ids:
                skills = skill_changes.get(rid)
                skill_txt = "、".join(skills) if skills else "无"
                if rid in stale:
                    charter_txt = "要改"
                elif rid in unverifiable_reasons:
                    charter_txt = (
                        "无法核对（未读到章程）"
                        if unverifiable_reasons[rid] == "empty"
                        else "无法核对（字段限 120 字）"
                    )
                elif rid in added:
                    charter_txt = "新增"
                elif rid in removed:
                    charter_txt = "移除"
                elif rid in rename_ids:
                    charter_txt = "待改名"
                elif rid in duplicate_ids:
                    charter_txt = "重名"
                else:
                    charter_txt = "不变"
                name = name_by_id.get(rid) or removed_names.get(rid) or rid
                print(f"{name} | 技能：{skill_txt} | 章程：{charter_txt}", flush=True)
            rest = sum(1 for rid in manifest_ids if rid not in listed_ids)
            if rest > 0:
                print(f"其余 {rest} 个岗位无改动", flush=True)
        else:
            print("所有岗位包无改动", flush=True)
        if other_files:
            print(
                f"另有 {len(other_files)} 个非岗位包文件改动（脚本、文档等），无需操作。",
                flush=True,
            )
        if todo:
            print("要你动手：", flush=True)
            for number, item in enumerate(todo, 1):
                print(f"{number}. {item['text']}", flush=True)
                for path in item.get("paths") or []:
                    print(f"   {path}", flush=True)
        else:
            print("无要你动手的事项。", flush=True)

    # 阶段 9 基线：已由阶段 6 的安装器写成新 HEAD，更新器不写。
    return install_exit


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mortise 更新器")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="项目根目录（默认为脚本所在仓根，与当前工作目录无关）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="只做定位、读基线、git 前置、fetch 与比对：不拉取、不调安装器、不动基线",
    )
    parser.add_argument("--agent", default=None, help="原样透传给安装器")
    parser.add_argument(
        "--json", action="store_true", help="stdout 只输出一个 JSON 结果对象"
    )
    args = parser.parse_args(argv)
    res: dict = {
        "root": None,
        "oldCommit": None,
        "newCommit": None,
        "branch": None,
        "behind": None,
        "ahead": None,
        "pulled": False,
        "alreadyLatest": False,
        "localAhead": False,
        "dirty": False,
        "hadBaseline": False,
        "error": None,
    }
    exit_code = 0
    try:
        exit_code = update(args, res)
    except UpdateError as exc:
        res["error"] = {"stage": exc.stage, "message": exc.message}
        print(exc.message, file=sys.stderr, flush=True)
        exit_code = 1
    if args.json:
        print(json.dumps(res, ensure_ascii=False), flush=True)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
