#!/usr/bin/env python3
"""Mortise 一键安装器：构建 → 登记 → 出卡 → 汇总（四阶段状态机）。

用法：``python3 scripts/install.py [--root DIR] [--dry-run] [--agent <id>] [--json]``

- 数据输入只有 ``seats/orca/manifest.json``（构建产物清单）；构建阶段以子进程
  ``python3 <root>/scripts/build.py --root <root>`` 调用构建器并透传输出，
  绝不 import 其内部函数。
- 对 Orca CLI 只用四条子命令：``repo list`` / ``repo add`` / ``bot list`` /
  ``bot create --offer``；可执行文件取环境变量 ``ORCA_CLI_COMMAND``（缺省
  ``orca``）；一律列表传参、utf-8；不读写 ``~/.orca/``。
- git 只跑四条只读命令（``rev-parse --short HEAD`` / ``rev-parse HEAD`` /
  ``branch --show-current`` / ``status --porcelain``，均带 ``-C <root>``），任一失败按「非 git 检出，版本未知」展示，
  不算失败；完整哈希仅供安装基线使用。
- 四个阶段全部完成后在检出根写 ``.install-state.json`` 安装基线（``--dry-run``
  或失败不写也不删；读取方只有更新器 ``scripts/update.py``）。
- ``repo add`` 成功判定按统一规则：退出码 0 且（输出无法解析为 JSON，或顶层
  ``ok`` 不为字面 ``false``）。
- 阶段 3 按名单岗位四档判定（spec 方案 5）：① 名字精确等于
  ``BOT_NAME_PREFIX + 岗位中文名`` → 既有三档判定，同名精确命中 ≥2 另记重名；
  ② 去首尾空白后等于岗位中文名且 specialty 带岗位签名 → 「旧名待改名」只提示；
  ③ 名字匹配拼写护栏正则 → 「名字拼写不符」只提示；④ 其余照旧出卡。
  新档不出卡、不计已建、不影响退出码；重名在汇总追加提醒段。

退出码：``0`` 全部阶段完成；``1`` 失败（orca 调用失败、构建失败、清单缺失或
损坏）；``2`` 部分完成（构建与登记已做，出卡阶段因不在 Bot 聊天里而跳过，
且确有未建岗位）。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

ORCA_TIMEOUT = 120
BUILD_TIMEOUT = 600
GIT_TIMEOUT = 30

STAGE_CN = {
    "preflight": "预检",
    "build": "构建",
    "register": "登记",
    "offer": "出卡",
}

STATUS_REGISTERED = "已登记"
STATUS_REGISTERED_NOW = "本次登记"
STATUS_WILL_REGISTER = "将登记"
STATUS_BUILT = "已建"
STATUS_STALE_CHARTER = "已建·章程过期"
STATUS_CHARTER_UNVERIFIABLE = "已建·章程无法核对"
STATUS_OFFERED_NOW = "本次出卡"
STATUS_WILL_OFFER = "将出卡"
STATUS_PENDING = "待出卡"
STATUS_LEGACY_RENAME = "旧名待改名"
STATUS_MISSPELLED_NAME = "名字拼写不符"

# Bot 名统一前缀（需求 20261231115020，单一真源）：与 build.py 同名常量逐字
# 相等，由测试锁定；manifest name = BOT_NAME_PREFIX + zhName，阶段 3 去前缀
# 得岗位中文名再判四档。
BOT_NAME_PREFIX = "Mortise·"

# 「下一步」话术（逐字照 spec 详细设计 3）：「章程过期」句与更新器「要你动手」
# 类别 1 逐字同源（更新器在句前加「<岗位名> Bot：」，两处共用这一句）。
CHARTER_STALE_NEXT_STEP = (
    "章程是旧版：这句负责内容只在建 Bot 时写入一次，Orca 没有修改界面；"
    "要核对一致只能删除该 Bot 后重跑"
    "（会重新出卡并填入新句，会丢该 Bot 的聊天记录，建好后要重新关联项目）；"
    "忽略也不影响章程生效（章程本体在 SOUL.md 与岗位技能里，照常生效）"
)
CHARTER_TOOLONG_NEXT_STEP = (
    "已建但章程无法完整核对：负责内容超过 120 字，Orca 的负责内容字段只保留前 120 字；"
    "这句只在建 Bot 时写入一次、没有修改界面，忽略不影响章程生效"
    "（章程本体在 SOUL.md 与岗位技能里，照常生效）"
)
CHARTER_EMPTY_NEXT_STEP = "已建但未读到章程（specialty 为空），暂无法核对"

# 「旧名待改名」「名字拼写不符」「重名」话术（spec 方案 5：每条说清要做什么、
# 为什么、什么不受影响、兜底）。占位符：{correct} 正确 Bot 名；{name} 重名
# Bot 名；{count} 重名条数。scripts/update.py 存逐字同源副本（Task 5 消费），
# 由测试锁相等。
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

# 应用截断规则 app120(t) 的空白折叠范围：JS \s 与 U+0085（U+FEFF 已在第①步去掉）。
_APP120_WHITESPACE = re.compile(
    "[\t\n\v\f\r \u00a0\u0085\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+"
)
# ③ 保留例外：U+200C/U+200D 虽属 Cf，不清除。
_APP120_KEEP = ("\u200c", "\u200d")
_APP120_DROP_CATEGORIES = ("Cc", "Cf", "Cs", "Zl", "Zp")
_APP120_LIMIT = 120


class InstallError(Exception):
    """任一阶段失败：携带阶段、完整命令与原始消息。"""

    def __init__(self, stage: str, command: str | None, message: str):
        super().__init__(message)
        self.stage = stage
        self.command = command
        self.message = message


class InstallContext:
    """跨阶段共享的运行状态。"""

    def __init__(self, root: Path, dry_run: bool, agent: str | None, as_json: bool):
        self.root = root
        self.dry_run = dry_run
        self.agent = agent
        self.as_json = as_json
        self.orca_cmd = os.environ.get("ORCA_CLI_COMMAND") or "orca"
        self.in_bot_chat = bool(os.environ.get("ORCA_AGENT_SESSION_ID"))
        self.registered_paths: set[str] = set()
        self.roles: list[dict] = []
        self.built = False
        self.registered: list[str] = []
        self.already_registered: list[str] = []
        self.offered: list[str] = []
        self.already_built: list[str] = []
        self.stale_charters: list[str] = []
        self.unverifiable_charters: list[dict] = []
        self.unverifiable_reasons: dict[str, str] = {}
        self.legacy_named: list[dict] = []
        self.misspelled_names: list[dict] = []
        self.duplicates: list[dict] = []
        self.legacy_stale: dict[str, bool] = {}
        self.pending: list[str] = []
        self.stale_registrations: list[str] = []
        self.elsewhere_registrations: list[str] = []
        self.will_register: list[str] = []
        self.will_offer: list[str] = []
        self.offer_status: dict[str, str] = {}
        self.offers_skipped = False
        self.state_written = False
        self.error: dict | None = None
        self.version: dict = {
            "commit": None,
            "branch": None,
            "dirty": None,
            "full_commit": None,
        }

    def say(self, line: str) -> None:
        if not self.as_json:
            print(line, flush=True)


def _run_capture(argv: list[str], timeout: int) -> tuple[int, str, str]:
    """列表传参运行子命令并捕获输出，返回 (退出码, stdout 文本, stderr 文本)。"""
    try:
        proc = subprocess.run(argv, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode("utf-8", "replace")
        err = (exc.stderr or b"").decode("utf-8", "replace")
        return 124, out, err + f"\n（超过 {timeout}s 超时）"
    except OSError as exc:
        return 127, "", str(exc)
    return (
        proc.returncode,
        proc.stdout.decode("utf-8", "replace"),
        proc.stderr.decode("utf-8", "replace"),
    )


def _orca_success(returncode: int, stdout_text: str) -> bool:
    """统一成功判定：退出码 0 且（输出无法解析为 JSON，或顶层 ok 不为字面 false）。"""
    if returncode != 0:
        return False
    try:
        doc = json.loads(stdout_text)
    except (json.JSONDecodeError, ValueError):
        return True
    return not (isinstance(doc, dict) and doc.get("ok") is False)


def probe_version(root: Path) -> dict:
    """四条 git 只读命令探测版本；任一失败对应字段为 None，绝不抛错。"""
    version = {
        "commit": None,
        "branch": None,
        "dirty": None,
        "full_commit": None,
    }
    specs = (
        ("commit", ["rev-parse", "--short", "HEAD"]),
        ("branch", ["branch", "--show-current"]),
        ("dirty", ["status", "--porcelain"]),
        ("full_commit", ["rev-parse", "HEAD"]),
    )
    for key, git_args in specs:
        code, out, _err = _run_capture(["git", "-C", str(root), *git_args], GIT_TIMEOUT)
        if code != 0:
            continue
        text = out.strip()
        if key == "dirty":
            version[key] = bool(text)
        elif text:
            version[key] = text
    return version


def phase_preflight(ctx: InstallContext) -> None:
    """阶段 0 预检：orca 可执行、repo list 可达；记录 inBotChat 与已登记路径。"""
    if shutil.which(ctx.orca_cmd) is None:
        raise InstallError(
            "preflight", None, "未找到 orca 命令，请确认 Orca 已安装且在 PATH 中"
        )
    argv = [ctx.orca_cmd, "repo", "list", "--json"]
    code, out, err = _run_capture(argv, ORCA_TIMEOUT)
    if not _orca_success(code, out):
        raise InstallError(
            "preflight", " ".join(argv), f"{out.strip()}\n{err.strip()}\nOrca 运行时不可达，先打开 Orca"
        )
    try:
        doc = json.loads(out)
        repos = doc["result"]["repos"]
        paths = [entry["path"] for entry in repos]
    except (ValueError, KeyError, TypeError) as exc:
        raise InstallError("preflight", " ".join(argv), f"repo list 输出无法解析: {exc}")
    ctx.registered_paths = {os.path.realpath(p) for p in paths}


def phase_build(ctx: InstallContext) -> None:
    """阶段 1 构建：子进程调构建器并透传输出；随后读清单。--dry-run 跳过构建。"""
    if not ctx.dry_run:
        argv = [sys.executable, str(ctx.root / "scripts" / "build.py"), "--root", str(ctx.root)]
        try:
            proc = subprocess.run(argv, timeout=BUILD_TIMEOUT)
        except subprocess.TimeoutExpired as exc:
            raise InstallError("build", " ".join(argv), f"构建超过 {BUILD_TIMEOUT}s 超时")
        if proc.returncode != 0:
            raise InstallError("build", " ".join(argv), f"构建器退出码 {proc.returncode}")
        ctx.built = True
    manifest_path = ctx.root / "seats" / "orca" / "manifest.json"
    hint = "清单缺失或损坏，请重跑构建"
    if ctx.dry_run:
        hint += "（--dry-run 不执行构建：请去掉 --dry-run 或先跑构建）"
    if not manifest_path.is_file():
        raise InstallError("build", None, hint)
    try:
        doc = json.loads(manifest_path.read_text(encoding="utf-8"))
        roles = doc["roles"]
        if not isinstance(roles, list) or not roles:
            raise ValueError("roles 必须是非空数组")
        for role in roles:
            for field in ("id", "name", "purpose", "path"):
                if not isinstance(role.get(field), str) or not role[field]:
                    raise ValueError(f"清单项缺少字段 {field}")
    except (OSError, ValueError) as exc:
        raise InstallError("build", None, f"{hint}（{exc}）")
    ctx.roles = roles


def phase_register(ctx: InstallContext) -> None:
    """阶段 2 登记：比对 realpath 集合，缺什么登记什么；顺带记过期登记与旧位置登记。"""
    seats_root = os.path.realpath(str(ctx.root / "seats" / "orca"))
    id_set = {role["id"] for role in ctx.roles}
    ctx.stale_registrations = sorted(
        p
        for p in ctx.registered_paths
        if p.startswith(seats_root + os.sep) and os.path.basename(p) not in id_set
    )
    # 旧位置登记：指向其他目录下 …/seats/orca/<清单内岗位id> 的同一岗位，
    # 只记入集合（排序）提示，不做任何处理。
    ctx.elsewhere_registrations = sorted(
        p
        for p in ctx.registered_paths
        if not p.startswith(seats_root + os.sep)
        and os.path.basename(p) in id_set
        and os.path.dirname(p).endswith("/seats/orca")
    )
    for role in ctx.roles:
        rid = role["id"]
        abs_path = os.path.realpath(str(Path(ctx.root) / role["path"]))
        if abs_path in ctx.registered_paths:
            ctx.already_registered.append(rid)
            if ctx.dry_run:
                ctx.say(f"跳过登记：{rid}（已登记）")
            continue
        if ctx.dry_run:
            ctx.will_register.append(rid)
            ctx.say(f"[将登记] {rid}")
            ctx.say(
                f"  $ {ctx.orca_cmd} repo add --path {abs_path} --kind folder --json"
            )
            continue
        argv = [ctx.orca_cmd, "repo", "add", "--path", abs_path, "--kind", "folder", "--json"]
        code, out, err = _run_capture(argv, ORCA_TIMEOUT)
        if not _orca_success(code, out):
            raise InstallError("register", " ".join(argv), f"{out.strip()}\n{err.strip()}")
        ctx.registered.append(rid)
        ctx.say(f"[登记] {rid} → 已登记")


def _app120_core(text: object) -> str:
    """应用截断规则前四步（①去 U+FEFF；②连续空白折成单空格；③去 Cc/Cf/Cs/Zl/Zp
    但保留 U+200C/U+200D；④两端去空白）。镜像 Orca 应用记录层对「负责内容」字段
    的截断规则（spec 详细设计 3；ANSI 转义清洗从略——负责内容与读到的 specialty
    都不含 ESC）；非字符串返回空串。"""
    if not isinstance(text, str):
        return ""
    text = text.replace("\ufeff", "")
    text = _APP120_WHITESPACE.sub(" ", text)
    text = "".join(
        ch
        for ch in text
        if ch in _APP120_KEEP
        or unicodedata.category(ch) not in _APP120_DROP_CATEGORIES
    )
    return text.strip()


def app120(text: object) -> str:
    """应用截断规则全文：在①–④基础上，⑤超 120 码点取前 120 再去尾空白。"""
    text = _app120_core(text)
    if len(text) > _APP120_LIMIT:
        text = text[:_APP120_LIMIT].rstrip()
    return text


def has_mortise_signature(specialty: object, zh_name: str) -> bool:
    """Mortise 岗位签名（spec 方案 5，全文唯一）：specialty 为 str、含
    「你是**<zh_name>**岗位」且含 using-mortise。认自己人靠它，不靠逐字相等。"""
    return (
        isinstance(specialty, str)
        and f"你是**{zh_name}**岗位" in specialty
        and "using-mortise" in specialty
    )


def _misspelled_name_pattern(zh_name: str) -> "re.Pattern[str]":
    """第③档拼写护栏（spec 边界表钉死的正则）：mortise 前缀忽略大小写、
    间隔号敲偏（•・‧…）、漏符号、多敲空格都命中；re.escape 防中文名
    自带空格/元字符（如「UX 设计师」）被当模式误配。"""
    return re.compile(
        r"^\s*mortise\s*\W{0,1}\s*" + re.escape(zh_name) + r"\s*$",
        re.IGNORECASE,
    )


def _scan_four_tier_hits(
    bots: list, full_name: str, zh_name: str
) -> tuple[int, dict | None, dict | None]:
    """按 ``bot list`` 顺序扫描四档命中（spec 方案 5）：返回（精确命中条数，
    首个旧名带签名 Bot，首个拼写变体 Bot）；每档各取首条命中。"""
    pattern = _misspelled_name_pattern(zh_name)
    exact_count = 0
    legacy_bot: dict | None = None
    misspelled_bot: dict | None = None
    for bot in bots:
        if not (isinstance(bot, dict) and isinstance(bot.get("name"), str)):
            continue
        bot_name = bot["name"]
        if bot_name == full_name:
            exact_count += 1
        elif bot_name.strip() == zh_name and has_mortise_signature(
            bot.get("specialty"), zh_name
        ):
            if legacy_bot is None:
                legacy_bot = bot
        elif pattern.match(bot_name):
            if misspelled_bot is None:
                misspelled_bot = bot
    return exact_count, legacy_bot, misspelled_bot


def phase_offer(ctx: InstallContext) -> None:
    """阶段 3 出卡：去前缀后按名单岗位四档判定；不在 Bot 聊天则跳过并提示。"""
    # 去前缀硬边界（spec 边界表）：清单名不以 BOT_NAME_PREFIX 开头或剥后为空
    # → 阶段 3 InstallError。
    zh_names: dict[str, str] = {}
    for role in ctx.roles:
        name = role["name"]
        zh = name[len(BOT_NAME_PREFIX):] if name.startswith(BOT_NAME_PREFIX) else ""
        if not zh:
            raise InstallError(
                "offer",
                None,
                f"清单 Bot 名「{name}」不是「{BOT_NAME_PREFIX}+岗位中文名」形态，"
                "请重跑构建后再安装",
            )
        zh_names[role["id"]] = zh
    argv = [ctx.orca_cmd, "bot", "list", "--json"]
    code, out, err = _run_capture(argv, ORCA_TIMEOUT)
    if not _orca_success(code, out):
        raise InstallError("offer", " ".join(argv), f"{out.strip()}\n{err.strip()}")
    try:
        doc = json.loads(out)
        bots = doc["result"]["bots"]
        if not isinstance(bots, list):
            raise ValueError("result.bots 必须是数组")
    except (ValueError, KeyError, TypeError) as exc:
        raise InstallError("offer", " ".join(argv), f"bot list 输出无法解析: {exc}")
    specialty_by_name: dict[str, object] = {}
    for bot in bots:
        if isinstance(bot, dict) and isinstance(bot.get("name"), str):
            # 同名 Bot 按 bot list 顺序首条优先（spec 方案 5），不再后者覆盖。
            specialty_by_name.setdefault(bot["name"], bot.get("specialty"))

    rejection_hit = False
    for role in ctx.roles:
        rid, name, purpose = role["id"], role["name"], role["purpose"]
        exact_count, legacy_bot, misspelled_bot = _scan_four_tier_hits(
            bots, name, zh_names[rid]
        )

        # 第②/③档记录与逐档行提示：与第①档相互独立（每档各取首条、每岗位
        # 每档至多记一条）——精确名已建而存量旧名/拼写变体仍在时照记照提示，
        # 提醒业主处理存量 Bot。
        if legacy_bot is not None:
            stale = app120(legacy_bot.get("specialty")) != app120(purpose)
            ctx.legacy_stale[rid] = stale
            ctx.legacy_named.append(
                {"id": rid, "name": legacy_bot["name"], "charterStale": stale}
            )
            if ctx.dry_run:
                if exact_count:
                    ctx.say(f"跳过出卡：{legacy_bot['name']}（旧名多余）")
                else:
                    ctx.say(f"跳过出卡：{legacy_bot['name']}（旧名待改名）")
        if misspelled_bot is not None:
            ctx.misspelled_names.append({"id": rid, "name": misspelled_bot["name"]})
            if ctx.dry_run:
                ctx.say(f"跳过出卡：{misspelled_bot['name']}（名字拼写不符）")

        # ① 精确等于前缀+岗位中文名（不 strip）：三档判定不变；同名精确
        #    命中 ≥2 另记重名（新旧同在也按本档算已建）。
        if exact_count:
            ctx.already_built.append(rid)
            if exact_count >= 2:
                ctx.duplicates.append({"id": rid, "name": name, "count": exact_count})
            specialty_norm = app120(specialty_by_name.get(name))
            purpose_norm = app120(purpose)
            if not specialty_norm:
                # specialty 缺失或归一化后为空 → 无法核对（empty）；话术不变。
                ctx.offer_status[rid] = STATUS_CHARTER_UNVERIFIABLE
                ctx.unverifiable_reasons[rid] = "empty"
                ctx.unverifiable_charters.append({"id": rid, "reason": "empty"})
                if ctx.dry_run:
                    ctx.say(f"跳过出卡：{name}（已建，章程无法核对）")
            elif specialty_norm == purpose_norm:
                # 各先过一遍 app120 再比较，截断与空白差异不再误判过期。
                ctx.offer_status[rid] = STATUS_BUILT
                if ctx.dry_run:
                    ctx.say(f"跳过出卡：{name}（已建）")
            elif len(_app120_core(purpose)) > _APP120_LIMIT:
                # purpose 归一化后超 120 码点：字段只留前 120，无法逐字核对（tooLong）。
                ctx.offer_status[rid] = STATUS_CHARTER_UNVERIFIABLE
                ctx.unverifiable_reasons[rid] = "tooLong"
                ctx.unverifiable_charters.append({"id": rid, "reason": "tooLong"})
                if ctx.dry_run:
                    ctx.say(f"跳过出卡：{name}（已建，章程无法核对）")
            else:
                # 短章程且确实不同 → 章程过期（staleCharters 语义收窄）。
                ctx.stale_charters.append(rid)
                ctx.offer_status[rid] = STATUS_STALE_CHARTER
                if ctx.dry_run:
                    ctx.say(f"跳过出卡：{name}（已建，章程过期）")
            continue
        # ②③ 的记录与逐档行提示已在上面完成；此处仅按档序定状态与话术。
        if legacy_bot is not None:
            ctx.offer_status[rid] = STATUS_LEGACY_RENAME
            continue
        if misspelled_bot is not None:
            ctx.offer_status[rid] = STATUS_MISSPELLED_NAME
            continue
        # ④ 其余照旧：出卡流程不变（旧名无签名视为别人的 Bot）。
        if rejection_hit or not ctx.in_bot_chat:
            ctx.pending.append(rid)
            ctx.offer_status[rid] = STATUS_PENDING
            ctx.offers_skipped = True
            continue
        if ctx.dry_run:
            ctx.will_offer.append(rid)
            ctx.say(f"[将出卡] {name}")
            cmd = (
                f"{ctx.orca_cmd} bot create --offer --name {name} --purpose {purpose}"
            )
            if ctx.agent:
                cmd += f" --agent {ctx.agent}"
            ctx.say(f"  $ {cmd} --json")
            continue
        argv2 = [ctx.orca_cmd, "bot", "create", "--offer", "--name", name, "--purpose", purpose]
        if ctx.agent:
            argv2 += ["--agent", ctx.agent]
        argv2 += ["--json"]
        code2, out2, err2 = _run_capture(argv2, ORCA_TIMEOUT)
        raw = f"{out2.strip()}\n{err2.strip()}".strip()
        try:
            doc2 = json.loads(out2)
        except (json.JSONDecodeError, ValueError):
            doc2 = None
        accepted = (
            isinstance(doc2, dict)
            and doc2.get("ok") is True
            and isinstance(doc2.get("result"), dict)
            and doc2["result"].get("offered") is True
        )
        rejected = (
            isinstance(doc2, dict)
            and doc2.get("ok") is False
            and isinstance(doc2.get("error"), dict)
            and doc2["error"].get("code") == "invalid_argument"
            and "bot's chat" in str(doc2["error"].get("message", ""))
        )
        if accepted:
            ctx.offered.append(rid)
            ctx.offer_status[rid] = STATUS_OFFERED_NOW
            ctx.say(f"[出卡] {name} → 卡片已出")
        elif rejected:
            rejection_hit = True
            ctx.pending.append(rid)
            ctx.offer_status[rid] = STATUS_PENDING
            ctx.offers_skipped = True
            ctx.say(f"[出卡] {name} → 不在 Bot 聊天，改记待出卡")
        else:
            message = raw
            if "Unknown command" in raw or "Unknown flag" in raw:
                message += "\n当前 Orca 不支持 bot create --offer，请更新 Orca 后重试"
            raise InstallError("offer", " ".join(argv2), message)


def _next_step(ctx: InstallContext, role: dict) -> str:
    rid, name = role["id"], role["name"]
    status = ctx.offer_status.get(rid)
    install_cmd = _install_command(ctx)
    if status == STATUS_OFFERED_NOW or status == STATUS_WILL_OFFER:
        return (
            f"在 Orca 里点该卡片上的 Create bot 建 Bot，再到 设置→技能→关联项目 关联 {role['path']}"
        )
    if status == STATUS_STALE_CHARTER:
        return CHARTER_STALE_NEXT_STEP
    if status == STATUS_CHARTER_UNVERIFIABLE:
        if ctx.unverifiable_reasons.get(rid) == "tooLong":
            return CHARTER_TOOLONG_NEXT_STEP
        return CHARTER_EMPTY_NEXT_STEP
    if status == STATUS_LEGACY_RENAME:
        if ctx.legacy_stale.get(rid):
            return RENAME_STALE_NEXT_STEP.format(correct=name)
        return RENAME_NEXT_STEP.format(correct=name)
    if status == STATUS_MISSPELLED_NAME:
        return MISSPELLED_NAME_NEXT_STEP.format(correct=name)
    if status == STATUS_PENDING:
        return f"在任一 Orca Bot 的聊天里让 Bot 运行：{install_cmd}"
    return "—"


def _install_command(ctx: InstallContext) -> str:
    cmd = f"python3 {ctx.root / 'scripts' / 'install.py'}"
    if ctx.agent:
        cmd += f" --agent {ctx.agent}"
    return cmd


def _version_line(ctx: InstallContext) -> str:
    version = ctx.version
    # 裁定链：commit 取不到（git 不可用/非仓库）→ 整行「非 git 检出，版本未知」；
    # branch --show-current 空串（detached HEAD）→ 分支渲染「未知」，不落版本未知；
    # 仅 status --porcelain 失败 → 仍按第 1 轮裁定整行版本未知，不得显示「干净」。
    if not version["commit"] or version["dirty"] is None:
        return "版本：非 git 检出，版本未知"
    branch_txt = version["branch"] or "未知"
    dirty_txt = "有未提交改动" if version["dirty"] else "干净"
    return f"版本：{version['commit']}（分支 {branch_txt}，工作区{dirty_txt}）"


def _write_baseline(ctx: InstallContext) -> bool:
    """阶段 5 记录基线：在检出根写 .install-state.json；返回是否写出成功。

    仅在四个阶段全部完成且非 --dry-run 时被调用（失败路径不进这里）；
    写入失败不算失败：stderr 一行「基线未记录：<原因>」，退出码不变。
    """
    payload = {
        "commit": ctx.version.get("full_commit"),
        "installedAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "root": str(ctx.root),
        "roles": [{"id": role["id"], "name": role["name"]} for role in ctx.roles],
    }
    state_path = ctx.root / ".install-state.json"
    try:
        with state_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
        os.chmod(state_path, 0o644)
    except OSError as exc:
        print(f"基线未记录：{exc}", file=sys.stderr, flush=True)
        return False
    return True


def summarize(ctx: InstallContext) -> None:
    """阶段 4 汇总：表头、逐岗位表格、待出卡命令、过期登记、旧位置登记。"""
    ctx.say("Mortise 安装结果" + ("（--dry-run 试运行，未做任何改动）" if ctx.dry_run else ""))
    ctx.say(f"root：{ctx.root}")
    ctx.say(_version_line(ctx))
    ctx.say("")
    ctx.say("岗位 | 项目 | Bot | 下一步")
    dry_register = ctx.will_register if ctx.dry_run else ctx.registered
    dry_offer = ctx.will_offer if ctx.dry_run else ctx.offered
    for role in ctx.roles:
        rid, name = role["id"], role["name"]
        if rid in dry_register:
            project = STATUS_WILL_REGISTER if ctx.dry_run else STATUS_REGISTERED_NOW
        else:
            project = STATUS_REGISTERED
        status = ctx.offer_status.get(rid, "—")
        ctx.say(f"{name}（{rid}） | {project} | {status} | {_next_step(ctx, role)}")
    if ctx.offers_skipped:
        ctx.say("")
        ctx.say(f"有岗位待出卡。在任一 Orca Bot 的聊天里让 Bot 运行：{_install_command(ctx)}")
    if ctx.stale_registrations:
        ctx.say("")
        ctx.say("过期登记（Orca 里指向 seats/orca/ 下已不存在于清单的旧路径，请手动移除）：")
        for path in ctx.stale_registrations:
            ctx.say(f"  {path}")
    if ctx.elsewhere_registrations:
        ctx.say("")
        ctx.say("旧位置登记（指向其他目录下的 Mortise，请手动移除）：")
        for path in ctx.elsewhere_registrations:
            ctx.say(f"  {path}")
    if ctx.duplicates:
        ctx.say("")
        ctx.say("重名提醒（同名 Bot 会让按名派活命中不确定，请在 Orca 界面删到只剩一个）：")
        for dup in ctx.duplicates:
            ctx.say(
                "  "
                + DUPLICATE_NAME_NOTICE.format(name=dup["name"], count=dup["count"])
            )


def _print_failure_summary(ctx: InstallContext) -> None:
    """失败时 stdout 打印已完成部分；stderr 已由 main 打印阶段详情。"""
    if ctx.as_json:
        return
    print("—— 未完成，已完成部分 ——")
    for rid in ctx.registered:
        print(f"本次登记 {rid}")
    for rid in ctx.offered:
        print(f"本次出卡 {rid}")
    if not ctx.registered and not ctx.offered:
        print("（尚无已完成的登记或出卡）")
    print("修复后重新运行同一命令即可从断点继续。")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mortise 一键安装器")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="项目根目录（默认为脚本所在仓根，与当前工作目录无关）",
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="只读预览：不构建、不登记、不出卡"
    )
    parser.add_argument("--agent", default=None, help="透传给每条 bot create 的 agent id")
    parser.add_argument(
        "--json", action="store_true", help="stdout 只输出一个 JSON 结果对象"
    )
    args = parser.parse_args(argv)
    ctx = InstallContext(Path(args.root).resolve(), args.dry_run, args.agent, args.json)

    install_error = None
    try:
        ctx.version = probe_version(ctx.root)
        phase_preflight(ctx)
        phase_build(ctx)
        phase_register(ctx)
        phase_offer(ctx)
    except InstallError as exc:
        ctx.error = {"stage": exc.stage, "command": exc.command, "message": exc.message}
        install_error = exc
    except OSError as exc:
        ctx.error = {"stage": "preflight", "command": None, "message": str(exc)}
        install_error = InstallError("preflight", None, str(exc))

    if install_error is not None:
        stage_cn = STAGE_CN.get(install_error.stage, install_error.stage)
        print(f"安装失败（阶段：{stage_cn}）", file=sys.stderr, flush=True)
        if install_error.command:
            print(f"命令：{install_error.command}", file=sys.stderr, flush=True)
        print(f"{install_error.message}", file=sys.stderr, flush=True)
        _print_failure_summary(ctx)
    else:
        summarize(ctx)
        # 阶段 5 记录基线：四阶段全部完成且非 --dry-run 时，在汇总打印之后写。
        if not ctx.dry_run:
            ctx.state_written = _write_baseline(ctx)

    if install_error is not None:
        exit_code = 1
    elif ctx.pending and not ctx.dry_run:
        # 统筹官裁定：--dry-run 是只读预览，退出码 0（Interfaces 专条）——
        # 待出卡照常提示，但不以 2 中断 dry-run 调用方链路。
        exit_code = 2
    else:
        exit_code = 0

    if ctx.as_json:
        result = {
            "root": str(ctx.root),
            "version": ctx.version,
            "dryRun": ctx.dry_run,
            "built": ctx.built,
            "registered": ctx.will_register if ctx.dry_run else ctx.registered,
            "alreadyRegistered": ctx.already_registered,
            "offered": ctx.will_offer if ctx.dry_run else ctx.offered,
            "alreadyBuilt": ctx.already_built,
            "staleCharters": ctx.stale_charters,
            "unverifiableCharters": ctx.unverifiable_charters,
            "legacyNamed": ctx.legacy_named,
            "misspelledNames": ctx.misspelled_names,
            "duplicates": ctx.duplicates,
            "pendingOffers": ctx.pending,
            "staleRegistrations": ctx.stale_registrations,
            "elsewhereRegistrations": ctx.elsewhere_registrations,
            "inBotChat": ctx.in_bot_chat,
            "offersSkipped": ctx.offers_skipped,
            "stateWritten": ctx.state_written,
            "error": ctx.error,
        }
        print(json.dumps(result, ensure_ascii=False), flush=True)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
