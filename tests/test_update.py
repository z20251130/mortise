"""Updater tests: the ten-stage updater behind fully stubbed git/installer.

The real ``git`` and ``orca`` binaries are never invoked: a generated ``git``
stub on ``PATH`` replays preset responses for every whitelisted subcommand and
logs each call; the fixture checkout carries a stub ``scripts/install.py``
whose exit code / stdout / stderr / latency / baseline writing are preset via
a config file; a loud canary executable named ``orca`` sits first on the
stub ``PATH`` so any direct orca call fails loudly and is logged (asserted
empty). The updater itself runs as a subprocess with a
scrubbed environment, so exit codes, stdout/stderr, the ``--json`` contract
and the on-disk baseline effects are asserted end to end.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MORTISE_ROOT = Path(__file__).resolve().parents[1]
UPDATER = MORTISE_ROOT / "scripts" / "update.py"

OLD_FULL = "1111111111111111111111111111111111111111"
NEW_FULL = "2222222222222222222222222222222222222222"
OLD_SHORT = OLD_FULL[:7]
NEW_SHORT = NEW_FULL[:7]

UPDATE_ROLES = (
    ("coordinator", "统筹官"),
    ("analyst", "需求梳理师"),
    ("ux-designer", "UX 设计师"),
)
DEFAULT_ROLE_PAIRS = [{"id": rid, "name": name} for rid, name in UPDATE_ROLES]

JSON_TODO_KINDS = {
    "charter",
    "offer",
    "pendingOffer",
    "removedRole",
    "elsewhereRegistrations",
    "staleRegistrations",
}

JSON_FULL_FIELDS = (
    "root",
    "oldCommit",
    "newCommit",
    "branch",
    "behind",
    "ahead",
    "pulled",
    "alreadyLatest",
    "localAhead",
    "dirty",
    "hadBaseline",
    "skillChanges",
    "otherChangedFiles",
    "addedRoles",
    "removedRoles",
    "installExit",
    "staleCharters",
    "unverifiableCharters",
    "offered",
    "pendingOffers",
    "registered",
    "elsewhereRegistrations",
    "staleRegistrations",
    "todo",
    "error",
)

JSON_DRY_RUN_FIELDS = {
    "root",
    "oldCommit",
    "newCommit",
    "branch",
    "behind",
    "ahead",
    "pulled",
    "alreadyLatest",
    "localAhead",
    "dirty",
    "hadBaseline",
    "error",
}


def charter(name: str) -> str:
    return (
        f"你是**{name}**岗位。开始任何回应或行动之前，先调用 `using-mortise` "
        "技能读你的岗位章程，并照它行事；整个会话期间你就是这个岗位。"
    )


ROLE_PURPOSES = {rid: charter(name) for rid, name in UPDATE_ROLES}

# 安装器「章程过期」下一步话术（本轮修订，逐字照 spec 详细设计 3）；「要你动手」
# 类别 1 = 「<岗位名> Bot：」+ 本句，不再自嵌新句全文。
STALE_CHARTER_NEXT_STEP = (
    "章程是旧版：这句负责内容只在建 Bot 时写入一次，Orca 没有修改界面；"
    "要核对一致只能删除该 Bot 后重跑"
    "（会重新出卡并填入新句，会丢该 Bot 的聊天记录，建好后要重新关联项目）；"
    "忽略也不影响章程生效（章程本体在 SOUL.md 与岗位技能里，照常生效）"
)

MANIFEST = {
    "roles": [
        {
            "id": rid,
            "name": name,
            "purpose": ROLE_PURPOSES[rid],
            "path": f"seats/orca/{rid}",
        }
        for rid, name in UPDATE_ROLES
    ]
}

# 桩 git 的 log --name-only 预置输出：技能路径映射为技能名，README.md 应被忽略。
SKILL_PATHS = {
    "coordinator": [
        "seats/orca/coordinator/.agents/skills/orchestrating-plans/SKILL.md",
        "seats/orca/coordinator/.agents/skills/tracking-issues/SKILL.md",
        "seats/orca/coordinator/README.md",
    ],
    "analyst": [
        "seats/orca/analyst/.agents/skills/clarifying-requirements/SKILL.md",
    ],
}

INSTALLER_STUB = r'''#!/usr/bin/env python3
"""测试桩安装器：按 UPDATE_INSTALLER_STUB_CONFIG 预置行为回复并记录调用。"""
import json
import os
import sys
import time
from pathlib import Path

argv = sys.argv[1:]
root = Path(argv[argv.index("--root") + 1])
cfg = json.load(open(os.environ["UPDATE_INSTALLER_STUB_CONFIG"], encoding="utf-8"))
try:
    log = json.load(open(cfg["log"], encoding="utf-8"))
except Exception:
    log = []
log.append({"args": argv})
json.dump(log, open(cfg["log"], "w", encoding="utf-8"))

if cfg.get("sleep"):
    time.sleep(cfg["sleep"])

lines = cfg.get("stdoutLines")
if lines is None:
    doc = {
        "registered": [],
        "alreadyRegistered": [],
        "offered": [],
        "alreadyBuilt": [],
        "staleCharters": [],
        "pendingOffers": [],
        "staleRegistrations": [],
        "elsewhereRegistrations": [],
        "stateWritten": True,
        "error": None,
    }
    doc.update(cfg.get("json", {}))
    lines = [cfg.get("noise", "构建完成：9 个岗位包"), json.dumps(doc, ensure_ascii=False)]
for line in lines:
    print(line, flush=True)
if cfg.get("stderr"):
    print(cfg["stderr"], file=sys.stderr, flush=True)

exit_code = cfg.get("exit", 0)
baseline = cfg.get("baseline")
if baseline is not None and exit_code in (0, 2):
    payload = {
        "commit": baseline.get("commit"),
        "installedAt": "2026-12-31T00:49:53+00:00",
        "root": str(root),
        "roles": baseline.get("roles", []),
    }
    (root / ".install-state.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
sys.exit(exit_code)
'''

GIT_STUB = r'''#!/usr/bin/env python3
"""测试桩 git：按 UPDATE_GIT_STUB_CONFIG 预置回复并记录每次调用；pull 成功翻转 HEAD。"""
import json
import os
import sys

cfg = json.load(open(os.environ["UPDATE_GIT_STUB_CONFIG"], encoding="utf-8"))
args = sys.argv[1:]
tail = args[2:] if len(args) >= 2 and args[0] == "-C" else args
try:
    log = json.load(open(cfg["log"], encoding="utf-8"))
except Exception:
    log = []
log.append({"args": args})
json.dump(log, open(cfg["log"], "w", encoding="utf-8"))

try:
    state = json.load(open(cfg["state"], encoding="utf-8"))
except Exception:
    state = dict(cfg["initial"])

sig = " ".join(tail)
if sig in cfg.get("fail", []):
    print(cfg.get("failStderr", {}).get(sig, f"git stub: {sig} failed"), file=sys.stderr)
    sys.exit(128)

# failAfterPull：仅当本桩会话已经 pull 成功后才按 sig 失败（state 带 pulled 标记）。
if state.get("pulled") and " ".join(tail) in cfg.get("failAfterPull", []):
    sig2 = " ".join(tail)
    print(cfg.get("failStderr", {}).get(sig2, f"git stub: post-pull {sig2} failed"), file=sys.stderr)
    sys.exit(128)

if tail == ["rev-parse", "HEAD"]:
    print(state["head"])
    sys.exit(0)
if tail == ["branch", "--show-current"]:
    print(cfg.get("branch", "main"))
    sys.exit(0)
if tail == ["rev-parse", "--abbrev-ref", "@{u}"]:
    if not cfg.get("upstream"):
        print("fatal: no upstream configured for branch", file=sys.stderr)
        sys.exit(128)
    print(cfg["upstream"])
    sys.exit(0)
if tail == ["status", "--porcelain"]:
    if cfg.get("dirty"):
        print(" M seats/orca/coordinator/SKILL.md")
    sys.exit(0)
if tail == ["fetch"]:
    sys.exit(0)
if tail == ["rev-list", "--count", "HEAD..@{u}"]:
    print(cfg.get("behind", 0))
    sys.exit(0)
if tail == ["rev-list", "--count", "@{u}..HEAD"]:
    print(cfg.get("ahead", 0))
    sys.exit(0)
if tail == ["pull", "--ff-only"]:
    if cfg.get("afterPull"):
        json.dump(cfg["afterPull"], open(cfg["state"], "w", encoding="utf-8"))
    sys.exit(0)
if tail[:3] == ["log", "--name-only", "--format="]:
    if cfg.get("logFail"):
        print("fatal: bad object", file=sys.stderr)
        sys.exit(128)
    rest = tail[3:]
    if "--" in rest:
        target = rest[rest.index("--") + 1]
        rid = target.strip("/").split("/")[-1]
        for line in cfg.get("logSkills", {}).get(rid, []):
            print(line)
        sys.exit(0)
    lines = []
    for group in cfg.get("logSkills", {}).values():
        lines.extend(group)
    lines.extend(cfg.get("logOther", []))
    for line in lines:
        print(line)
    sys.exit(0)
print(f"git stub: unexpected argv {sig}", file=sys.stderr)
sys.exit(1)
'''

ORCA_CANARY = '''#!/usr/bin/env python3
"""金丝雀：更新器测试里任何对 orca 的直接调用都应当失败并留痕。"""
import json
import os
import sys

log_path = os.environ.get("UPDATE_ORCA_CANARY_LOG")
if log_path:
    try:
        log = json.load(open(log_path, encoding="utf-8"))
    except Exception:
        log = []
    log.append({"args": sys.argv[1:]})
    json.dump(log, open(log_path, "w", encoding="utf-8"))
print("orca canary: update tests must never invoke orca directly", file=sys.stderr)
sys.exit(127)
'''


class UpdateTestCase(unittest.TestCase):
    """共用夹具：fixture 检出 + 桩 git + 桩安装器 + orca 金丝雀。"""

    def make_fixture(self, *, baseline=True, manifest_text=None):
        td = tempfile.TemporaryDirectory(prefix="mortise-update-test-")
        self.addCleanup(td.cleanup)
        self.td = Path(td.name)
        root = self.td / "proj"
        (root / "scripts").mkdir(parents=True)
        (root / "scripts" / "install.py").write_text(INSTALLER_STUB, encoding="utf-8")
        seats = root / "seats" / "orca"
        seats.mkdir(parents=True)
        if manifest_text is None:
            manifest_text = json.dumps(MANIFEST, ensure_ascii=False, indent=2) + "\n"
        (seats / "manifest.json").write_text(manifest_text, encoding="utf-8")
        self.root = root
        self.real_root = os.path.realpath(str(root))
        if baseline:
            self.write_baseline(OLD_FULL)
        stub = self.td / "stub"
        stub.mkdir()
        self.stub_dir = stub
        git_exe = stub / "git"
        git_exe.write_text(GIT_STUB, encoding="utf-8")
        git_exe.chmod(0o755)
        canary = stub / "orca"
        canary.write_text(ORCA_CANARY, encoding="utf-8")
        canary.chmod(0o755)
        self.orca_canary = canary
        self.orca_calls_log = stub / "orca-calls.json"
        self.git_calls_log = stub / "git-calls.json"
        self.installer_calls_log = stub / "installer-calls.json"
        self.git_cfg = {
            "log": str(self.git_calls_log),
            "state": str(stub / "git-state.json"),
            "initial": {"head": OLD_FULL},
            "afterPull": {"head": NEW_FULL, "pulled": True},
            "branch": "main",
            "upstream": "origin/main",
            "behind": 0,
            "ahead": 0,
            "dirty": False,
            "fail": [],
            "failAfterPull": [],
            "failStderr": {},
            "logSkills": {},
            "logOther": [],
            "logFail": False,
        }
        self.inst_cfg = {
            "log": str(self.installer_calls_log),
            "exit": 0,
            "sleep": 0,
            "noise": "构建完成：9 个岗位包",
            "json": {},
            "stderr": None,
            "stdoutLines": None,
            "baseline": {"commit": OLD_FULL, "roles": DEFAULT_ROLE_PAIRS},
        }
        self._write_git_cfg()
        self._write_inst_cfg()
        (self.td / "elsewhere").mkdir()
        return root

    # ---- 夹具配置 ----

    def _write_git_cfg(self):
        (self.stub_dir / "git-config.json").write_text(
            json.dumps(self.git_cfg, ensure_ascii=False), encoding="utf-8"
        )

    def _write_inst_cfg(self):
        (self.stub_dir / "installer-config.json").write_text(
            json.dumps(self.inst_cfg, ensure_ascii=False), encoding="utf-8"
        )

    def set_git(self, **kw):
        self.git_cfg.update(kw)
        self._write_git_cfg()

    def set_inst(self, **kw):
        self.inst_cfg.update(kw)
        self._write_inst_cfg()

    def set_inst_json(self, **kw):
        self.inst_cfg.setdefault("json", {}).update(kw)
        self._write_inst_cfg()

    def set_baseline_commit(self, commit):
        self.inst_cfg["baseline"]["commit"] = commit
        self._write_inst_cfg()

    def write_baseline(self, commit, roles=None):
        payload = {
            "commit": commit,
            "installedAt": "2026-12-31T00:49:53+00:00",
            "root": str(self.root),
            "roles": DEFAULT_ROLE_PAIRS if roles is None else roles,
        }
        (self.root / ".install-state.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def baseline_doc(self):
        return json.loads(
            (self.root / ".install-state.json").read_text(encoding="utf-8")
        )

    # ---- 运行与桩日志 ----

    def run_update(self, args, *, root=None, cwd=None, extra_env=None):
        env = os.environ.copy()
        env["PATH"] = str(self.stub_dir) + os.pathsep + env.get("PATH", "")
        env["ORCA_CLI_COMMAND"] = str(self.orca_canary)
        env["UPDATE_ORCA_CANARY_LOG"] = str(self.orca_calls_log)
        env["UPDATE_GIT_STUB_CONFIG"] = str(self.stub_dir / "git-config.json")
        env["UPDATE_INSTALLER_STUB_CONFIG"] = str(
            self.stub_dir / "installer-config.json"
        )
        env.pop("ORCA_AGENT_SESSION_ID", None)
        # 开发者机器全局设的小安装器超时不得影响桩安装器；用例内显式设置走
        # extra_env，在这之后仍会覆盖回来。
        env.pop("UPDATE_INSTALLER_TIMEOUT", None)
        env.update(extra_env or {})
        argv = [
            sys.executable,
            str(UPDATER),
            "--root",
            str(root or self.root),
            *args,
        ]
        return subprocess.run(
            argv,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            cwd=str(cwd or self.td / "elsewhere"),
            timeout=120,
        )

    def git_calls(self):
        if not self.git_calls_log.exists():
            return []
        raw = self.git_calls_log.read_text(encoding="utf-8").strip()
        return json.loads(raw) if raw else []

    def git_tails(self, sub=None):
        """返回桩 git 每次调用的参数尾部（剥掉 -C <root>），可按子命令过滤。"""
        tails = []
        for call in self.git_calls():
            args = call["args"]
            tail = args[2:] if len(args) >= 2 and args[0] == "-C" else args
            if sub is None or (tail and tail[0] == sub):
                tails.append(tail)
        return tails

    def installer_calls(self):
        if not self.installer_calls_log.exists():
            return []
        raw = self.installer_calls_log.read_text(encoding="utf-8").strip()
        return json.loads(raw) if raw else []

    def orca_calls(self):
        """金丝雀留痕：更新器全程应当为空。"""
        if not self.orca_calls_log.exists():
            return []
        raw = self.orca_calls_log.read_text(encoding="utf-8").strip()
        return json.loads(raw) if raw else []

    def json_out(self, proc):
        """--json 契约：stdout 恰一个 JSON 对象。"""
        try:
            return json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            raise AssertionError(
                f"stdout 不是单个 JSON 对象（{exc}）：{proc.stdout[-2000:]}"
            )

    def numbered_lines(self, text):
        return [line for line in text.splitlines() if re.match(r"\d+\. ", line)]


class UpdaterTests(UpdateTestCase):
    """用例清单 1–31（plan.md Task 2 Step 1），短语为断言关键子串。"""

    # 用例 1：已是最新（behind 0、ahead 0）：无 pull；安装器被调用；报告含
    # 「已是最新」；退出 0；基线 commit 为 HEAD。
    def test_already_latest_skips_pull_but_runs_installer(self):
        self.make_fixture()
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(self.git_tails("pull"), [])
        calls = self.installer_calls()
        self.assertEqual(len(calls), 1, str(calls))
        self.assertIn("--json", calls[0]["args"])
        self.assertIn("已是最新，未拉取。", proc.stdout)
        self.assertIn("Mortise 更新结果（", proc.stdout)
        self.assertNotIn(" → ", proc.stdout)
        self.assertEqual(self.baseline_doc()["commit"], OLD_FULL)

    # 用例 2：落后并成功拉取（behind 3）：pull --ff-only 恰一次且带 --ff-only；
    # 首行含「<旧短哈希> → <新短哈希>」；逐岗位行列出桩 log 返回的技能名；
    # 「要你动手」按安装器 JSON 组织；退出 0；基线更新为新 HEAD。
    def test_behind_pulls_ff_only_and_reports_changes(self):
        self.make_fixture()
        self.set_git(behind=3, logSkills=SKILL_PATHS)
        self.set_baseline_commit(NEW_FULL)
        self.set_inst_json(staleCharters=["coordinator"])
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(self.git_tails("pull"), [["pull", "--ff-only"]])
        self.assertEqual(self.git_tails("fetch"), [["fetch"]])
        self.assertIn(f"{OLD_SHORT} → {NEW_SHORT}", proc.stdout)
        self.assertIn("远端领先 3 个提交，已快进拉取。", proc.stdout)
        self.assertIn(
            "技能改动 2 个岗位包（已自动生效）；章程要改 1；新增 0；移除 0。",
            proc.stdout,
        )
        self.assertIn("orchestrating-plans、tracking-issues", proc.stdout)
        self.assertIn("需求梳理师 | 技能：clarifying-requirements | 章程：不变", proc.stdout)
        self.assertIn("其余 1 个岗位无改动", proc.stdout)
        self.assertIn("统筹官 Bot：章程是旧版：", proc.stdout)
        self.assertIn(f"{OLD_SHORT} → {NEW_SHORT}", proc.stdout)
        self.assertEqual(self.baseline_doc()["commit"], NEW_FULL)

    # 用例 3：本地领先远端（ahead 2、behind 0）：无 pull；报告含「本地领先远端」；
    # 安装器被调用；退出 0。
    def test_local_ahead_reports_and_still_installs(self):
        self.make_fixture()
        self.set_git(ahead=2)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(self.git_tails("pull"), [])
        self.assertEqual(len(self.installer_calls()), 1)
        self.assertIn("本地领先远端 2 个提交（开发检出？），未拉取。", proc.stdout)
        self.assertNotIn(" → ", proc.stdout)

    # 用例 4：分叉（ahead 1、behind 1）：无 pull、不调安装器；stderr 含「分叉」；
    # 退出 1；基线不变。
    def test_diverged_stops_without_pull_or_install(self):
        self.make_fixture()
        self.set_git(behind=1, ahead=1)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("分叉", proc.stderr)
        self.assertIn("本地领先 1，落后 1", proc.stderr)
        self.assertEqual(self.git_tails("pull"), [])
        self.assertEqual(self.installer_calls(), [])
        self.assertEqual(self.baseline_doc()["commit"], OLD_FULL)

    # 用例 5：fetch 失败：stderr 含桩输出与「已停下」；不调安装器；退出 1。
    def test_fetch_failure_stops_with_raw_output(self):
        self.make_fixture()
        self.set_git(
            fail=["fetch"],
            failStderr={
                "fetch": "fatal: unable to access 'https://git.example.invalid/mortise.git/': connection refused"
            },
        )
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("connection refused", proc.stderr)
        self.assertIn("已停下", proc.stderr)
        self.assertEqual(self.git_tails("pull"), [])
        self.assertEqual(self.installer_calls(), [])
        self.assertEqual(self.baseline_doc()["commit"], OLD_FULL)

    # 用例 6：pull 失败：stderr 含桩输出与「已停下」；退出 1；基线不变。
    def test_pull_failure_stops_before_installer(self):
        self.make_fixture()
        self.set_git(
            behind=3,
            fail=["pull --ff-only"],
            failStderr={
                "pull --ff-only": "error: Your local changes would be overwritten by merge"
            },
        )
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("would be overwritten by merge", proc.stderr)
        self.assertIn("已停下", proc.stderr)
        self.assertEqual(self.installer_calls(), [])
        self.assertEqual(self.baseline_doc()["commit"], OLD_FULL)

    # 用例 7：工作区脏且 pull 成功：pull 前有「工作区有未提交改动」行；首行含该
    # 短语；退出 0。
    def test_dirty_workspace_warns_before_pull(self):
        self.make_fixture()
        self.set_git(behind=3, dirty=True)
        self.set_baseline_commit(NEW_FULL)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        lines = proc.stdout.splitlines()
        warning_indexes = [
            i for i, line in enumerate(lines)
            if line == "工作区有未提交改动，拉取若冲突会停下"
        ]
        header_indexes = [
            i for i, line in enumerate(lines) if line.startswith("Mortise 更新结果（")
        ]
        self.assertEqual(len(warning_indexes), 1, proc.stdout)
        self.assertEqual(len(header_indexes), 1, proc.stdout)
        self.assertLess(warning_indexes[0], header_indexes[0], proc.stdout)
        self.assertIn("，工作区有未提交改动", lines[header_indexes[0]])
        self.assertEqual(self.git_tails("pull"), [["pull", "--ff-only"]])

    # 用例 8：无基线文件：报告含「无基线」；安装器写出新基线；退出 0。
    def test_missing_baseline_notes_and_installer_writes_new(self):
        self.make_fixture(baseline=False)
        self.set_git(behind=3)
        self.set_baseline_commit(NEW_FULL)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("无基线：本次不列技能变更，下次更新起列出。", proc.stdout)
        self.assertIn("远端领先 3 个提交，已快进拉取。", proc.stdout)
        self.assertNotIn(" → ", proc.stdout)
        self.assertTrue((self.root / ".install-state.json").is_file())
        self.assertEqual(self.baseline_doc()["commit"], NEW_FULL)

    # 用例 9：基线损坏（非 JSON）：stderr 含「基线文件损坏」；按无基线处理；退出 0。
    def test_corrupt_baseline_treated_as_no_baseline(self):
        self.make_fixture()
        (self.root / ".install-state.json").write_text(
            "this is {{{ not json", encoding="utf-8"
        )
        self.set_git(behind=3)
        self.set_baseline_commit(NEW_FULL)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("基线文件损坏，按无基线处理", proc.stderr)
        self.assertIn("无基线：本次不列技能变更，下次更新起列出。", proc.stdout)
        self.assertEqual(self.baseline_doc()["commit"], NEW_FULL)

    # 用例 10：log 命令失败（桩返回非零）：stderr 含「变更比对失败」；报告按
    # 无基线处理；退出 0。
    def test_log_failure_treated_as_no_baseline(self):
        self.make_fixture()
        self.set_git(behind=3, logFail=True)
        self.set_baseline_commit(NEW_FULL)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("变更比对失败", proc.stderr)
        self.assertIn("按无基线处理", proc.stderr)
        self.assertIn("无基线：本次不列技能变更，下次更新起列出。", proc.stdout)
        self.assertIn("技能改动 0 个岗位包", proc.stdout)

    # 用例 11：非 git 检出（rev-parse HEAD 失败）：退出 1；stderr 含「非 git 检出」；
    # 无 fetch。
    def test_not_git_checkout_fails_before_fetch(self):
        self.make_fixture()
        self.set_git(fail=["rev-parse HEAD"])
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("非 git 检出", proc.stderr)
        self.assertIn("scripts/install.py", proc.stderr)
        self.assertEqual(self.git_tails("fetch"), [])
        self.assertEqual(self.installer_calls(), [])

    # 用例 12：detached HEAD：退出 1；stderr 含「detached HEAD」；无 fetch。
    def test_detached_head_fails_before_fetch(self):
        self.make_fixture()
        self.set_git(branch="")
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("detached HEAD", proc.stderr)
        self.assertEqual(self.git_tails("fetch"), [])
        self.assertEqual(self.installer_calls(), [])

    # 用例 13：无上游：退出 1；stderr 含「上游」；无 fetch。
    def test_no_upstream_fails_before_fetch(self):
        self.make_fixture()
        self.set_git(upstream=None)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("上游", proc.stderr)
        self.assertEqual(self.git_tails("fetch"), [])
        self.assertEqual(self.installer_calls(), [])

    # 用例 14：安装器退出 1：stderr 含安装器 stderr 与 error.message；退出 1；
    # --json 的 error 非空。
    def test_installer_exit_1_forwards_stderr_and_error_message(self):
        self.make_fixture()
        self.set_inst(
            exit=1,
            stderr="orca: repo list failed: connection refused",
            json={"error": {"stage": "preflight", "message": "Orca 运行时不可达，先打开 Orca"}},
        )
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("orca: repo list failed: connection refused", proc.stderr)
        self.assertIn("Orca 运行时不可达，先打开 Orca", proc.stderr)
        self.assertNotIn("Mortise 更新结果", proc.stdout)
        self.assertEqual(self.baseline_doc()["commit"], OLD_FULL)
        proc_json = self.run_update(["--json"])
        self.assertEqual(proc_json.returncode, 1, proc_json.stdout + proc_json.stderr)
        doc = self.json_out(proc_json)
        self.assertIsNotNone(doc["error"])
        self.assertIn("stage", doc["error"])
        self.assertEqual(doc["error"]["message"], "Orca 运行时不可达，先打开 Orca")

    # 用例 15：安装器退出 2（待出卡）：「要你动手」含「在任一 Orca Bot 的聊天里
    # 让 Bot 运行：python3 <root>/scripts/update.py」；退出 2。
    def test_installer_exit_2_lists_pending_offer_and_exits_2(self):
        self.make_fixture()
        self.set_inst(exit=2)
        self.set_inst_json(pendingOffers=["ux-designer"])
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        self.assertIn("要你动手：", proc.stdout)
        self.assertIn(
            "在任一 Orca Bot 的聊天里让 Bot 运行："
            f"python3 {self.real_root}/scripts/update.py",
            proc.stdout,
        )

    # 用例 16：--dry-run 且落后：无 pull、不调安装器、基线不变；stdout 含
    # 「将拉取」；退出 0。
    def test_dry_run_behind_stops_before_pull_and_install(self):
        self.make_fixture()
        self.set_git(behind=3)
        proc = self.run_update(["--dry-run"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("远端领先 3 个提交，将拉取。", proc.stdout)
        self.assertNotIn("要你动手", proc.stdout)
        self.assertNotIn("技能改动", proc.stdout)
        self.assertEqual(self.git_tails("pull"), [])
        self.assertEqual(self.installer_calls(), [])
        self.assertEqual(self.baseline_doc()["commit"], OLD_FULL)
        proc_json = self.run_update(["--dry-run", "--json"])
        self.assertEqual(proc_json.returncode, 0, proc_json.stdout + proc_json.stderr)
        doc = self.json_out(proc_json)
        self.assertFalse(set(doc) - JSON_DRY_RUN_FIELDS, set(doc) - JSON_DRY_RUN_FIELDS)
        self.assertIsNone(doc["error"])
        self.assertEqual(doc["behind"], 3)
        self.assertFalse(doc["pulled"])
        self.assertNotIn("installExit", doc)
        self.assertNotIn("todo", doc)

    # 用例 17：--dry-run 且已最新：不调安装器；stdout 含「已是最新」；退出 0。
    def test_dry_run_already_latest_stops_before_install(self):
        self.make_fixture()
        proc = self.run_update(["--dry-run"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("已是最新，未拉取。", proc.stdout)
        self.assertEqual(self.installer_calls(), [])
        self.assertEqual(self.git_tails("pull"), [])

    # 用例 18：--json：stdout 恰一个 JSON 对象，Interfaces 所列字段齐全；todo
    # 条数与文本报告「要你动手」的编号条数一致，各 kind 取值合法。
    def test_json_contract_fields_and_todo_alignment(self):
        self.make_fixture()
        self.set_git(behind=3, logSkills=SKILL_PATHS)
        self.set_baseline_commit(NEW_FULL)
        self.set_inst_json(
            staleCharters=["coordinator"],
            offered=["ux-designer"],
            elsewhereRegistrations=["/elsewhere/mortise/seats/orca/analyst"],
        )
        proc = self.run_update(["--json"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        for field in JSON_FULL_FIELDS:
            self.assertIn(field, doc)
        self.assertEqual(doc["root"], self.real_root)
        self.assertEqual(doc["oldCommit"], OLD_FULL)
        self.assertEqual(doc["newCommit"], NEW_FULL)
        self.assertEqual(doc["branch"], "main")
        self.assertEqual(doc["behind"], 3)
        self.assertEqual(doc["ahead"], 0)
        self.assertTrue(doc["pulled"])
        self.assertFalse(doc["alreadyLatest"])
        self.assertFalse(doc["localAhead"])
        self.assertFalse(doc["dirty"])
        self.assertTrue(doc["hadBaseline"])
        self.assertEqual(doc["installExit"], 0)
        self.assertEqual(doc["staleCharters"], ["coordinator"])
        self.assertEqual(doc["offered"], ["ux-designer"])
        self.assertEqual(doc["pendingOffers"], [])
        self.assertEqual(doc["registered"], [])
        self.assertEqual(
            doc["elsewhereRegistrations"], ["/elsewhere/mortise/seats/orca/analyst"]
        )
        self.assertEqual(doc["staleRegistrations"], [])
        self.assertIsNone(doc["error"])
        self.assertEqual(
            doc["skillChanges"],
            {
                "coordinator": ["orchestrating-plans", "tracking-issues"],
                "analyst": ["clarifying-requirements"],
            },
        )
        self.assertGreater(len(doc["todo"]), 0)
        for item in doc["todo"]:
            self.assertIn(item["kind"], JSON_TODO_KINDS)
            self.assertTrue(item["text"])
            self.assertIn("roleId", item)
            self.assertIn("paths", item)
        plain = self.run_update([])
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        self.assertEqual(len(self.numbered_lines(plain.stdout)), len(doc["todo"]))
        kinds_in_order = [item["kind"] for item in doc["todo"]]
        self.assertEqual(
            kinds_in_order, ["charter", "offer", "elsewhereRegistrations"]
        )

    # 用例 19：--json 且工作区脏且落后：stdout 仍恰一个 JSON 对象、dirty: true，
    # 不含「工作区有未提交改动」文本行。
    def test_json_dirty_omits_warning_line(self):
        self.make_fixture()
        self.set_git(behind=3, dirty=True)
        self.set_baseline_commit(NEW_FULL)
        proc = self.run_update(["--json"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertTrue(doc["dirty"])
        self.assertTrue(doc["pulled"])
        self.assertNotIn("工作区有未提交改动", proc.stdout)

    # 用例 20：安装器 stdout 前有非 JSON 行（桩 build 输出「构建完成…」）时仍正确
    # 解析；安装器退出 0 但 stdout 无 JSON 行 → stderr 含「安装器输出无法解析」，
    # 退出 1。
    def test_installer_noise_parsed_but_unparseable_fails(self):
        self.make_fixture()
        self.set_git(behind=3)
        self.set_baseline_commit(NEW_FULL)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("Mortise 更新结果（", proc.stdout)
        self.set_inst(stdoutLines=["构建完成：9 个岗位包", "second noise line"])
        proc2 = self.run_update([])
        self.assertEqual(proc2.returncode, 1, proc2.stdout + proc2.stderr)
        self.assertIn("安装器输出无法解析", proc2.stderr)
        self.assertIn("构建完成：9 个岗位包", proc2.stderr)
        self.assertIn("second noise line", proc2.stderr)

    # 用例 21：安装器子进程超时（桩安装器睡眠）：stderr 含「未结束」，退出 1。
    def test_installer_timeout_fails(self):
        self.make_fixture()
        self.set_git(behind=3)
        self.set_inst(sleep=3)
        proc = self.run_update(["--json"], extra_env={"UPDATE_INSTALLER_TIMEOUT": "1"})
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("未结束", proc.stderr)
        self.assertIn("1s", proc.stderr)
        self.assertEqual(self.baseline_doc()["commit"], OLD_FULL)

    # 用例 22：--agent codex：安装器收到的参数含 --agent codex。
    def test_agent_flag_forwarded_to_installer(self):
        self.make_fixture()
        proc = self.run_update(["--agent", "codex"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        calls = self.installer_calls()
        self.assertEqual(len(calls), 1)
        argv = calls[0]["args"]
        self.assertIn("--agent", argv)
        self.assertEqual(argv[argv.index("--agent") + 1], "codex")
        self.assertIn("--json", argv)
        self.assertIn("--root", argv)

    # 用例 23：--root 指向临时检出且 cwd 在别处：按 --root 操作（日志中的路径）。
    def test_root_flag_drives_all_operations_from_elsewhere_cwd(self):
        self.make_fixture()
        self.set_git(behind=3)
        self.set_baseline_commit(NEW_FULL)
        elsewhere = self.td / "elsewhere"
        proc = self.run_update([], cwd=elsewhere)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(self.real_root, proc.stdout)
        argv = self.installer_calls()[0]["args"]
        self.assertEqual(argv[argv.index("--root") + 1], self.real_root)
        for call in self.git_calls():
            self.assertEqual(call["args"][0], "-C")
            self.assertEqual(call["args"][1], self.real_root)

    # 用例 24：新增岗位（inst.offered 含 ux-designer）：「要你动手」含
    # 「点卡片上的 Create bot」与「只勾 ux-designer」。
    def test_offered_role_numbered_in_todo(self):
        self.make_fixture()
        self.set_inst_json(offered=["ux-designer"])
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("点卡片上的 Create bot", proc.stdout)
        self.assertIn("只勾 ux-designer", proc.stdout)

    # 用例 25：移除岗位（old.roles 多出 legacy-seat）：计数行「移除 1」，
    # 「要你动手」含「被移除的岗位」。
    def test_removed_role_counted_and_numbered(self):
        self.make_fixture()
        self.write_baseline(
            OLD_FULL,
            DEFAULT_ROLE_PAIRS + [{"id": "legacy-seat", "name": "遗留下岗"}],
        )
        self.set_git(behind=3)
        self.set_baseline_commit(NEW_FULL)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("移除 1", proc.stdout)
        self.assertIn("被移除的岗位 遗留下岗：其 Bot 若还在，到 Orca 里手动处理", proc.stdout)

    # 用例 26：旧位置登记（inst.elsewhereRegistrations 非空）：「要你动手」含
    # 「旧位置登记」与路径。
    def test_elsewhere_registrations_numbered_with_paths(self):
        self.make_fixture()
        self.set_inst_json(
            elsewhereRegistrations=["/elsewhere/mortise/seats/orca/analyst"]
        )
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("旧位置登记（1 条，指向其他目录下的 Mortise，请手动移除）：", proc.stdout)
        self.assertIn("/elsewhere/mortise/seats/orca/analyst", proc.stdout)

    # 用例 27：过期登记（inst.staleRegistrations 非空）：「要你动手」含
    # 「过期登记」与路径。
    def test_stale_registrations_numbered_with_paths(self):
        self.make_fixture()
        stale = str(self.root / "seats/orca/old-seat")
        self.set_inst_json(staleRegistrations=[stale])
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("过期登记（1 条，当前目录下已不存在的岗位，请手动移除）：", proc.stdout)
        self.assertIn(stale, proc.stdout)

    # 用例 28（本轮修订）：章程过期（inst.staleCharters 含 coordinator）：「要你
    # 动手」为「<岗位名> Bot：」+ 安装器「章程过期」话术全文，不再嵌入新句全文。
    def test_stale_charter_todo_uses_installer_wording_without_purpose(self):
        self.make_fixture()
        self.set_inst_json(staleCharters=["coordinator"])
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("章程：要改", proc.stdout)
        self.assertIn(f"统筹官 Bot：{STALE_CHARTER_NEXT_STEP}", proc.stdout)
        self.assertIn("章程是旧版", proc.stdout)
        self.assertIn("只在建 Bot 时写入一次", proc.stdout)
        self.assertIn("删除该 Bot 后重跑", proc.stdout)
        self.assertIn("忽略也不影响章程生效", proc.stdout)
        self.assertNotIn(ROLE_PURPOSES["coordinator"], proc.stdout)
        self.assertNotIn("设置里", proc.stdout)

    # 用例 29：无任何事项：报告含「无要你动手的事项」；退出 0。
    def test_no_action_items_message(self):
        self.make_fixture()
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("无要你动手的事项。", proc.stdout)
        self.assertIn("所有岗位包无改动", proc.stdout)

    # 用例 30：非岗位包改动（全仓 log 返回 scripts/x.py、README.md）：报告含
    # 「另有 2 个非岗位包文件改动」；为 0 时无此行。
    def test_other_changed_files_count_and_zero_case(self):
        self.make_fixture()
        self.set_git(behind=3, logSkills=SKILL_PATHS, logOther=["scripts/x.py", "README.md"])
        self.set_baseline_commit(NEW_FULL)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("另有 2 个非岗位包文件改动（脚本、文档等），无需操作。", proc.stdout)
        self.set_git(logOther=[])
        proc2 = self.run_update([])
        self.assertEqual(proc2.returncode, 0, proc2.stdout + proc2.stderr)
        self.assertNotIn("另有", proc2.stdout)

    # 用例 31：--root 指向无 scripts/install.py 的目录：退出 1；stderr 含
    # 「不是 Mortise 检出」。
    def test_missing_install_script_fails_as_not_mortise_checkout(self):
        self.make_fixture()
        bare = self.td / "bare"
        bare.mkdir()
        proc = self.run_update([], root=bare)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("不是 Mortise 检出", proc.stderr)
        self.assertIn(str(bare), proc.stderr)
        self.assertEqual(self.git_calls(), [])
        self.assertEqual(self.installer_calls(), [])

    # 用例 32：金丝雀真的在岗：桩目录里必须有名为 orca 的可执行文件，被调用即
    # 报错并留痕；更新器全流程（含 pull 与安装器）不得触发它。
    def test_orca_canary_on_path_catches_direct_calls_and_updater_never_hits_it(self):
        self.make_fixture()
        canary = self.stub_dir / "orca"
        self.assertTrue(
            canary.is_file(), "桩目录必须有一个名为 orca 的金丝雀可执行文件"
        )
        env = os.environ.copy()
        env["PATH"] = str(self.stub_dir) + os.pathsep + env.get("PATH", "")
        env["UPDATE_ORCA_CANARY_LOG"] = str(self.stub_dir / "orca-calls.json")
        probe = subprocess.run(
            ["orca", "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            timeout=30,
        )
        self.assertEqual(probe.returncode, 127, probe.stdout + probe.stderr)
        self.assertIn("orca canary", probe.stderr)
        self.assertEqual(self.orca_calls(), [{"args": ["--version"]}])
        (self.stub_dir / "orca-calls.json").unlink()
        self.set_git(behind=3)
        self.set_baseline_commit(NEW_FULL)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(len(self.installer_calls()), 1)
        self.assertEqual(self.orca_calls(), [], "更新器不得直接调用 orca")

    # 用例 33：开发者机器全局设了小的 UPDATE_INSTALLER_TIMEOUT 也不得影响桩
    # 安装器（run_update 构造 env 时 pop 掉外层该变量；用例内显式设置的除外，
    # 见用例 21 的显式 1s 超时用例）。
    def test_outer_installer_timeout_env_does_not_break_stub_installer(self):
        self.make_fixture()
        self.set_inst(sleep=2)
        os.environ["UPDATE_INSTALLER_TIMEOUT"] = "1"
        self.addCleanup(os.environ.pop, "UPDATE_INSTALLER_TIMEOUT", None)
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(len(self.installer_calls()), 1)

    # 用例 34：拉取后 rev-parse HEAD 失败：不得静默回落到拉取前 head；走
    # UpdateError 路径（stderr 报错、退出 1）；此时安装器已跑（阶段 6 在前）。
    def test_post_pull_rev_parse_failure_raises_instead_of_falling_back(self):
        self.make_fixture()
        self.set_git(behind=3, failAfterPull=["rev-parse HEAD"])
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("拉取后", proc.stderr)
        self.assertIn("rev-parse", proc.stderr)
        self.assertNotIn("Mortise 更新结果", proc.stdout)
        # 重置桩 git 状态（上一轮 pull 已把 state 翻到 afterPull），让 --json
        # 轮次从拉取前状态重新走完整流程。
        (self.stub_dir / "git-state.json").write_text(
            json.dumps({"head": OLD_FULL}), encoding="utf-8"
        )
        proc_json = self.run_update(["--json"])
        self.assertEqual(proc_json.returncode, 1, proc_json.stdout + proc_json.stderr)
        doc = self.json_out(proc_json)
        self.assertEqual(doc["error"]["stage"], "git")
        self.assertTrue(doc["pulled"])

    # 用例 35：--dry-run 且本地领先（ahead 2、behind 0）：状态行用与正常路径
    # 一致的「本地领先远端 2 个提交（开发检出？），未拉取。」，不打「已是最新」；
    # 无 pull、不调安装器。
    def test_dry_run_local_ahead_uses_local_ahead_wording(self):
        self.make_fixture()
        self.set_git(ahead=2)
        proc = self.run_update(["--dry-run"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("本地领先远端 2 个提交（开发检出？），未拉取。", proc.stdout)
        self.assertNotIn("已是最新", proc.stdout)
        self.assertEqual(self.git_tails("pull"), [])
        self.assertEqual(self.installer_calls(), [])

    # 用例 36（本轮修订）：章程无法核对（inst.unverifiableCharters）：逐岗位行两
    # 种显示按 reason 选（安装器 JSON 缺键按空数组）；「要你动手」无该岗位条目；
    # 计数行「章程要改」不计它；--json 原样透传。
    def test_unverifiable_charter_row_todo_exclusion_and_json_passthrough(self):
        self.make_fixture()
        self.set_inst_json(
            staleCharters=["analyst"],
            unverifiableCharters=[{"id": "coordinator", "reason": "tooLong"}],
        )
        proc = self.run_update([])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("统筹官 | 技能：无 | 章程：无法核对（字段限 120 字）", proc.stdout)
        self.assertIn("需求梳理师 | 技能：无 | 章程：要改", proc.stdout)
        self.assertIn("章程要改 1", proc.stdout)
        self.assertNotIn("统筹官 Bot：", proc.stdout)
        self.assertNotIn("无法核对（未读到章程）", proc.stdout)
        self.set_inst_json(
            staleCharters=[],
            unverifiableCharters=[{"id": "coordinator", "reason": "empty"}],
        )
        proc2 = self.run_update([])
        self.assertEqual(proc2.returncode, 0, proc2.stdout + proc2.stderr)
        self.assertIn("统筹官 | 技能：无 | 章程：无法核对（未读到章程）", proc2.stdout)
        self.assertIn("章程要改 0", proc2.stdout)
        self.set_inst_json(
            staleCharters=["analyst"],
            unverifiableCharters=[{"id": "coordinator", "reason": "tooLong"}],
        )
        proc_json = self.run_update(["--json"])
        self.assertEqual(proc_json.returncode, 0, proc_json.stdout + proc_json.stderr)
        doc = self.json_out(proc_json)
        self.assertEqual(
            doc.get("unverifiableCharters"),
            [{"id": "coordinator", "reason": "tooLong"}],
        )


if __name__ == "__main__":
    unittest.main()
