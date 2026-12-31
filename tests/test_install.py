"""Installer tests: four-phase install state machine behind fully stubbed orca/git.

Every external effect is replaced: ``ORCA_CLI_COMMAND`` points at a generated
stub executable that replays preset ``repo list`` / ``bot list`` / ``repo add``
/ ``bot create`` responses and logs every invocation; a fake ``git`` stub (or a
failing one) controls version probing; the fixture root carries a fake
``scripts/build.py`` that materializes a preset ``seats/orca/manifest.json``.
The real ``orca`` binary is never invoked anywhere in this suite. The installer
runs as a subprocess with a scrubbed environment, so exit codes, stdout/stderr
and the ``--json`` contract are asserted end to end.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True

MORTISE_ROOT = Path(__file__).resolve().parents[1]
INSTALLER = MORTISE_ROOT / "scripts" / "install.py"

# Task 1 已落接口：前缀真源是 build.py 的 BOT_NAME_PREFIX；夹具 Bot 名与期望值
# 都用它拼装，install.py 侧同名常量与它相等由本文件常量一致性测试锁定。
_build_spec = importlib.util.spec_from_file_location(
    "mortise_build_for_install", MORTISE_ROOT / "scripts" / "build.py"
)
BUILD_MODULE = importlib.util.module_from_spec(_build_spec)
_build_spec.loader.exec_module(BUILD_MODULE)
BOT_NAME_PREFIX = BUILD_MODULE.BOT_NAME_PREFIX

ROLE_IDS = (
    "coordinator",
    "analyst",
    "architect",
    "developer",
    "debugger",
    "reviewer",
    "auditor",
    "skill-writer",
    "ux-designer",
)
ROLE_NAMES = {
    "coordinator": "统筹官",
    "analyst": "需求梳理师",
    "architect": "架构师",
    "developer": "开发工程师",
    "debugger": "排障师",
    "reviewer": "审查员",
    "auditor": "审计官",
    "skill-writer": "技能编写师",
    "ux-designer": "UX 设计师",
}


def charter(name: str) -> str:
    return (
        f"你是**{name}**岗位。开始任何回应或行动之前，先调用 `using-mortise` "
        "技能读你的岗位章程，并照它行事；整个会话期间你就是这个岗位。"
    )


ROLE_PURPOSES = {rid: charter(ROLE_NAMES[rid]) for rid in ROLE_IDS}

MANIFEST = {
    "roles": [
        {
            "id": rid,
            "name": BOT_NAME_PREFIX + ROLE_NAMES[rid],
            "purpose": ROLE_PURPOSES[rid],
            "path": f"seats/orca/{rid}",
        }
        for rid in ROLE_IDS
    ]
}

# 安装器「下一步」话术（本轮修订，逐字照 spec 详细设计 3；更新器「要你动手」
# 类别 1 在「章程过期」句前加「<岗位名> Bot：」，两处共用这一句）。
STALE_CHARTER_NEXT_STEP = (
    "章程是旧版：这句负责内容只在建 Bot 时写入一次，Orca 没有修改界面；"
    "要核对一致只能删除该 Bot 后重跑"
    "（会重新出卡并填入新句，会丢该 Bot 的聊天记录，建好后要重新关联项目）；"
    "忽略也不影响章程生效（章程本体在 SOUL.md 与岗位技能里，照常生效）"
)
TOOLONG_CHARTER_NEXT_STEP = (
    "已建但章程无法完整核对：负责内容超过 120 字，Orca 的负责内容字段只保留前 120 字；"
    "这句只在建 Bot 时写入一次、没有修改界面，忽略不影响章程生效"
    "（章程本体在 SOUL.md 与岗位技能里，照常生效）"
)
EMPTY_CHARTER_NEXT_STEP = "已建但未读到章程（specialty 为空），暂无法核对"

# ≥121 码点的长负责内容（验收 9 统筹官场景在夹具中的对应物；末段纯 CJK，
# 保证 [:120] 截断点不落在空白串里）。
LONG_PURPOSE = (
    "你是**统筹官**岗位。开始任何回应或行动之前，先调用 `using-mortise` "
    "技能读你的岗位章程，并照它行事；整个会话期间你就是这个岗位。"
    "统筹官面向人类统筹：接单建档、派单送审、组织先审后提闭环，"
    "过审后受控执行 Git 提交与分支收尾，管理需求卡与问题账本，"
    "跨仓任务按任务隔离会话派发并在验收后交付，遇到范围外需求先停下报备，绝不越权改动。"
)

# 统筹官旧句夹具（spec 方案 5：本机实证的存量形态——旧句、带岗位签名、
# 与现行章程归一化后不等）：含「你是**统筹官**岗位」与 using-mortise。
OLD_COORDINATOR_CHARTER = (
    "你是**统筹官**岗位。开始任何回应或行动之前，先调用 `using-mortise` 技能读岗位章程；"
    "你统筹全机器：接单建档、派单送审，过审后受控执行 Git 提交与收尾。"
)

# 归一化夹具：清单 purpose 带连续空格与 U+3000，specialty 是其归一化形并带首尾空白。
WS_PURPOSE = "你是**需求梳理师**岗位。开场带  两个连续空格，中间带　一个全角空格，收尾句号。"
WS_SPECIALTY = "  你是**需求梳理师**岗位。开场带 两个连续空格，中间带 一个全角空格，收尾句号。  "

BUILD_STUB = r'''#!/usr/bin/env python3
"""测试假构建器：登记一次调用，把 manifest-src.json 物化为 seats/orca/manifest.json。"""
import sys
from pathlib import Path

argv = sys.argv[1:]
root = Path(argv[argv.index("--root") + 1])
with (root / "build-calls.log").open("a", encoding="utf-8") as fh:
    fh.write("build\n")
data = (root / "manifest-src.json").read_text(encoding="utf-8")
seats = root / "seats" / "orca"
seats.mkdir(parents=True, exist_ok=True)
(seats / "manifest.json").write_text(data, encoding="utf-8")
sys.exit(0)
'''

ORCA_STUB = r'''#!/usr/bin/env python3
"""测试桩 orca：按 INSTALL_STUB_CONFIG 预置响应回复，并把每次调用记入日志。"""
import json
import os
import sys

argv = sys.argv[1:]
cfg = json.load(open(os.environ["INSTALL_STUB_CONFIG"], encoding="utf-8"))
log_path = cfg["log"]
try:
    log = json.load(open(log_path, encoding="utf-8"))
except Exception:
    log = []
log.append({"args": argv})
json.dump(log, open(log_path, "w", encoding="utf-8"), ensure_ascii=False)


def jdump(obj):
    return json.dumps(obj, ensure_ascii=False)


def respond(spec):
    if spec.get("stdout"):
        print(spec["stdout"], file=sys.stdout)
    if spec.get("stderr"):
        print(spec["stderr"], file=sys.stderr)
    sys.exit(spec.get("exit", 0))


kind = argv[0] if argv else ""
sub = argv[1] if len(argv) > 1 else ""

if kind == "repo" and sub == "list":
    respond(cfg["repoList"])

if kind == "repo" and sub == "add":
    nth = sum(1 for e in log[:-1] if e["args"][:2] == ["repo", "add"]) + 1
    if cfg["repoAdd"].get("failAtCallNumber") == nth:
        respond({"exit": 1, "stderr": "orca: repo add failed: path refused by runtime"})
    respond({
        "exit": 0,
        "stdout": jdump({"id": "req", "ok": True, "result": {"repo": {"id": "r"}}}),
    })

if kind == "bot" and sub == "list":
    respond(cfg["botList"])

if kind == "bot" and sub == "create":
    mode = cfg["botCreate"].get("mode", "ok")
    if mode == "reject_bot_chat":
        respond({
            "exit": 0,
            "stdout": jdump({
                "ok": False,
                "error": {
                    "code": "invalid_argument",
                    "message": "bot create --offer 只能在 bot's chat 里运行",
                },
            }),
        })
    if mode == "unknown_flag":
        respond({"exit": 1, "stderr": "orca: Unknown flag: --offer"})
    respond({
        "exit": 0,
        "stdout": jdump({"id": "req", "ok": True, "result": {"offered": True}}),
    })

respond({
    "exit": 1,
    "stderr": "orca stub: unexpected argv " + " ".join(argv),
})
'''

# 预置 40 位完整哈希：rev-parse HEAD 分支返回它，基线 commit 断言与它比对。
FULL_COMMIT = "0123456789abcdef0123456789abcdef01234567"

GIT_STUB_OK = rf'''#!/usr/bin/env python3
"""测试桩 git：四条只读命令返回预置值，其余退出 1。"""
import sys

args = sys.argv[1:]
tail = args[2:] if len(args) >= 2 and args[0] == "-C" else args
if tail == ["rev-parse", "--short", "HEAD"]:
    print("abc1234")
    sys.exit(0)
if tail == ["rev-parse", "HEAD"]:
    print("{FULL_COMMIT}")
    sys.exit(0)
if tail == ["branch", "--show-current"]:
    print("main")
    sys.exit(0)
if tail == ["status", "--porcelain"]:
    sys.exit(0)
sys.exit(1)
'''

GIT_STUB_PARTIAL = '''#!/usr/bin/env python3
"""测试桩 git（部分失败）：前两条只读命令成功，status --porcelain 失败。"""
import sys

args = sys.argv[1:]
tail = args[2:] if len(args) >= 2 and args[0] == "-C" else args
if tail == ["rev-parse", "--short", "HEAD"]:
    print("abc1234")
    sys.exit(0)
if tail == ["branch", "--show-current"]:
    print("main")
    sys.exit(0)
sys.exit(1)
'''

GIT_STUB_DETACHED = '''#!/usr/bin/env python3
"""测试桩 git（detached HEAD）：branch --show-current 成功返回空串。"""
import sys

args = sys.argv[1:]
tail = args[2:] if len(args) >= 2 and args[0] == "-C" else args
if tail == ["rev-parse", "--short", "HEAD"]:
    print("abc1234")
    sys.exit(0)
if tail == ["branch", "--show-current"]:
    sys.exit(0)
if tail == ["status", "--porcelain"]:
    sys.exit(0)
sys.exit(1)
'''

GIT_STUB_FAIL = "#!/usr/bin/env python3\nimport sys\nsys.exit(128)\n"


def repo_paths(root: Path, ids=ROLE_IDS):
    return [str(root / "seats" / "orca" / rid) for rid in ids]


def manifest_with_purposes(**overrides):
    """默认九岗清单的副本，把点名岗位的 purpose 换成给定文本（章程核对夹具）。"""
    doc = json.loads(json.dumps(MANIFEST, ensure_ascii=False))
    for role in doc["roles"]:
        if role["id"] in overrides:
            role["purpose"] = overrides[role["id"]]
    return json.dumps(doc, ensure_ascii=False, indent=2) + "\n"


def bots_fixture(overrides=None):
    overrides = overrides or {}
    entries = []
    for rid in ROLE_IDS:
        entry = {"name": BOT_NAME_PREFIX + ROLE_NAMES[rid], "specialty": ROLE_PURPOSES[rid]}
        entry.update(overrides.get(rid, {}))
        entries.append(entry)
    return entries


class InstallTestCase(unittest.TestCase):
    """共用夹具：fixture 仓根 + 桩 orca + 可控环境。"""

    def make_fixture(self, manifest_text=None):
        """manifest_text=None 用默认九岗清单；传字符串原样作为清单内容；传 False 不写。"""
        td = tempfile.TemporaryDirectory(prefix="mortise-install-test-")
        self.addCleanup(td.cleanup)
        self.td = Path(td.name)
        root = self.td / "proj"
        (root / "scripts").mkdir(parents=True)
        (root / "scripts" / "build.py").write_text(BUILD_STUB, encoding="utf-8")
        if manifest_text is not False:
            if manifest_text is None:
                manifest_text = json.dumps(MANIFEST, ensure_ascii=False, indent=2) + "\n"
            (root / "manifest-src.json").write_text(manifest_text, encoding="utf-8")
            # 同步物化盘上清单：--dry-run 跳过构建阶段，安装器直接读盘上文件。
            seats = root / "seats" / "orca"
            seats.mkdir(parents=True, exist_ok=True)
            (seats / "manifest.json").write_text(manifest_text, encoding="utf-8")
        self.root = root
        return root

    def make_stub(self, *, repos=None, bots=None, repo_add_fail_at=None,
                  bot_create_mode="ok", repo_list_fail=False):
        stub_dir = self.td / "stub"
        stub_dir.mkdir()
        exe = stub_dir / "orca"
        exe.write_text(ORCA_STUB, encoding="utf-8")
        exe.chmod(0o755)
        log = stub_dir / "calls.json"
        if repo_list_fail:
            repo_list = {
                "exit": 1,
                "stderr": "orca: runtime unreachable (cannot connect to Orca app)",
            }
        else:
            repo_list = {
                "exit": 0,
                "stdout": json.dumps(
                    {"ok": True, "result": {"repos": [{"path": p} for p in repos or []]}},
                    ensure_ascii=False,
                ),
            }
        bot_list = {
            "exit": 0,
            "stdout": json.dumps(
                {"ok": True, "result": {"bots": bots or []}}, ensure_ascii=False
            ),
        }
        cfg = {
            "log": str(log),
            "repoList": repo_list,
            "botList": bot_list,
            "repoAdd": {"failAtCallNumber": repo_add_fail_at},
            "botCreate": {"mode": bot_create_mode},
        }
        (stub_dir / "config.json").write_text(
            json.dumps(cfg, ensure_ascii=False), encoding="utf-8"
        )
        self.orca_exe = exe
        self.calls_log = log
        return exe

    def run_install(self, args, *, in_chat=True, git="inherit", cwd=None,
                    orca_cmd=None):
        env = os.environ.copy()
        env["ORCA_CLI_COMMAND"] = str(orca_cmd or self.orca_exe)
        env["INSTALL_STUB_CONFIG"] = str(self.td / "stub" / "config.json")
        env.pop("ORCA_AGENT_SESSION_ID", None)
        if in_chat:
            env["ORCA_AGENT_SESSION_ID"] = "stub-session"
        if git in ("ok", "fail", "partial", "detached"):
            gdir = self.td / {
                "ok": "git-ok",
                "fail": "git-fail",
                "partial": "git-partial",
                "detached": "git-detached",
            }[git]
            gdir.mkdir(exist_ok=True)
            stub_text = {
                "ok": GIT_STUB_OK,
                "fail": GIT_STUB_FAIL,
                "partial": GIT_STUB_PARTIAL,
                "detached": GIT_STUB_DETACHED,
            }[git]
            git_exe = gdir / "git"
            git_exe.write_text(stub_text, encoding="utf-8")
            git_exe.chmod(0o755)
            env["PATH"] = str(gdir) + os.pathsep + env.get("PATH", "")
        return subprocess.run(
            [sys.executable, str(INSTALLER), "--root", str(self.root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            cwd=str(cwd or self.td),
            timeout=180,
        )

    def calls(self):
        if not self.calls_log.exists():
            return []
        raw = self.calls_log.read_text(encoding="utf-8").strip()
        return json.loads(raw) if raw else []

    def args_of(self, kind, sub):
        return [c["args"] for c in self.calls() if c["args"][:2] == [kind, sub]]

    def repo_add_calls(self):
        return self.args_of("repo", "add")

    def bot_create_calls(self):
        return self.args_of("bot", "create")

    def build_calls(self):
        marker = self.root / "build-calls.log"
        if not marker.exists():
            return []
        return marker.read_text(encoding="utf-8").splitlines()

    def json_out(self, proc):
        for line in reversed(proc.stdout.strip().splitlines()):
            s = line.strip()
            if s.startswith("{"):
                return json.loads(s)
        raise AssertionError("stdout 未找到 JSON 对象：" + proc.stdout[-2000:])


class InstallerScenarioTests(InstallTestCase):
    # ① 全新机器（登记 0、Bot 0，在 Bot 聊天里）
    def test_fresh_machine_registers_and_offers_nine(self):
        root = self.make_fixture()
        self.make_stub(repos=[], bots=[])
        proc = self.run_install([], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        adds = self.repo_add_calls()
        creates = self.bot_create_calls()
        self.assertEqual(len(adds), 9, str(adds))
        self.assertEqual(len(creates), 9, str(creates))
        for i, rid in enumerate(ROLE_IDS):
            self.assertEqual(
                adds[i],
                [
                    "repo", "add",
                    "--path", os.path.realpath(str(root / "seats/orca" / rid)),
                    "--kind", "folder",
                    "--json",
                ],
            )
            self.assertEqual(
                creates[i],
                [
                    "bot", "create", "--offer",
                    "--name", BOT_NAME_PREFIX + ROLE_NAMES[rid],
                    "--purpose", ROLE_PURPOSES[rid],
                    "--json",
                ],
            )
            self.assertNotIn("--agent", creates[i])
            self.assertNotIn("--agent", adds[i])
        self.assertEqual(proc.stdout.count("[登记]"), 9, proc.stdout)
        self.assertEqual(proc.stdout.count("[出卡]"), 9, proc.stdout)
        self.assertIn("Mortise 安装结果", proc.stdout)

    # ② 重跑（登记 9、Bot 9）→ 0 次写调用
    def test_rerun_with_everything_present_is_noop(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        proc = self.run_install(["--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])
        doc = self.json_out(proc)
        self.assertEqual(doc["registered"], [])
        self.assertEqual(doc["alreadyRegistered"], list(ROLE_IDS))
        self.assertEqual(doc["offered"], [])
        self.assertEqual(doc["alreadyBuilt"], list(ROLE_IDS))
        self.assertIsNone(doc["error"])
        self.assertTrue(doc["built"])
        self.assertTrue(doc["inBotChat"])
        self.assertFalse(doc["dryRun"])
        self.assertEqual(doc["staleCharters"], [])
        self.assertEqual(doc["pendingOffers"], [])
        self.assertEqual(doc["staleRegistrations"], [])
        self.assertFalse(doc["offersSkipped"])
        self.assertTrue(doc["root"].endswith("proj"))

    # ③ 补装（登记 9、Bot 8）→ 恰 1 次 bot create
    def test_backfill_issues_exactly_one_card(self):
        root = self.make_fixture()
        bots = [b for b in bots_fixture() if b["name"] != BOT_NAME_PREFIX + "UX 设计师"]
        self.make_stub(repos=repo_paths(root), bots=bots)
        proc = self.run_install([], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        creates = self.bot_create_calls()
        self.assertEqual(len(creates), 1, str(creates))
        self.assertIn(BOT_NAME_PREFIX + "UX 设计师", creates[0])
        self.assertIn(ROLE_PURPOSES["ux-designer"], creates[0])
        self.assertEqual(self.repo_add_calls(), [])

    # ④ 纯终端（无 ORCA_AGENT_SESSION_ID，有未建岗位）
    def test_plain_terminal_with_unbuilt_roles_exits_2(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=[])
        proc = self.run_install([], in_chat=False)
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        self.assertEqual(self.bot_create_calls(), [])
        self.assertIn("在任一 Orca Bot 的聊天里让 Bot 运行：", proc.stdout)
        self.assertIn("待出卡", proc.stdout)

    # ⑤ 纯终端且无未建岗位 → 退出 0
    def test_plain_terminal_with_all_built_exits_0(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        proc = self.run_install([], in_chat=False)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])

    # ⑥ --dry-run：0 次写调用，输出含将执行的命令与每个跳过项及原因
    def test_dry_run_makes_no_writes_and_prints_commands(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root, ROLE_IDS[:3]), bots=bots_fixture()[:2])
        proc = self.run_install(["--dry-run"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        kinds = {(c["args"][0], c["args"][1]) for c in self.calls()}
        self.assertEqual(kinds, {("repo", "list"), ("bot", "list")})
        self.assertEqual(self.build_calls(), [])
        self.assertEqual(proc.stdout.count("[将登记]"), 6, proc.stdout)
        self.assertEqual(proc.stdout.count("[将出卡]"), 7, proc.stdout)
        self.assertEqual(proc.stdout.count("跳过登记"), 3, proc.stdout)
        self.assertEqual(proc.stdout.count("跳过出卡"), 2, proc.stdout)
        self.assertIn("（已登记）", proc.stdout)
        self.assertIn("（已建）", proc.stdout)
        self.assertIn("repo add", proc.stdout)
        self.assertIn("bot create", proc.stdout)

    # ⑦ --agent codex：每条 bot create 含 --agent codex
    def test_agent_flag_passed_to_every_bot_create(self):
        root = self.make_fixture()
        self.make_stub(repos=[], bots=[])
        proc = self.run_install(["--agent", "codex"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        creates = self.bot_create_calls()
        self.assertEqual(len(creates), 9)
        for i, rid in enumerate(ROLE_IDS):
            self.assertEqual(
                creates[i],
                [
                    "bot", "create", "--offer",
                    "--name", BOT_NAME_PREFIX + ROLE_NAMES[rid],
                    "--purpose", ROLE_PURPOSES[rid],
                    "--agent", "codex",
                    "--json",
                ],
            )
        for add in self.repo_add_calls():
            self.assertNotIn("--agent", add)

    # ⑧ orca 不在 PATH → 退出 1 且桩未被调用
    def test_missing_orca_binary_fails_before_anything(self):
        self.make_fixture()
        self.make_stub(repos=[], bots=[])
        absent = self.td / "stub" / "no-such-orca"
        proc = self.run_install([], orca_cmd=absent)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("未找到 orca 命令", proc.stderr)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.build_calls(), [])

    # ⑨ repo list 失败 → 退出 1 且构建未被调用
    def test_repo_list_failure_aborts_before_build(self):
        self.make_fixture()
        self.make_stub(repo_list_fail=True)
        proc = self.run_install(["--json"], in_chat=True)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(self.build_calls(), [])
        self.assertIn("Orca 运行时不可达", proc.stderr)
        self.assertIn("runtime unreachable", proc.stderr)
        doc = self.json_out(proc)
        self.assertIsNotNone(doc["error"])
        self.assertEqual(doc["error"]["stage"], "preflight")
        self.assertFalse(doc["built"])
        self.assertEqual(doc["registered"], [])

    # ⑩ 第 3 个 repo add 失败 → 退出 1，后续写调用全停
    def test_third_repo_add_failure_halts_pipeline(self):
        root = self.make_fixture()
        self.make_stub(repos=[], repo_add_fail_at=3)
        proc = self.run_install([], in_chat=True)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(len(self.repo_add_calls()), 3, str(self.calls()))
        self.assertEqual(self.bot_create_calls(), [])
        self.assertGreaterEqual(proc.stdout.count("本次登记"), 2, proc.stdout)
        self.assertIn("coordinator", proc.stdout)
        self.assertIn("analyst", proc.stdout)
        self.assertNotIn("architect", proc.stdout.split("本次登记")[-1])
        self.assertIn("修复后重新运行同一命令即可从断点继续", proc.stdout)
        self.assertIn("repo add", proc.stderr)
        self.assertIn("path refused by runtime", proc.stderr)

    # ⑪ bot create 返回 bot's chat 拒绝 → 剩余记待出卡，退出 2
    def test_bot_create_rejection_marks_rest_pending(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=[], bot_create_mode="reject_bot_chat")
        proc = self.run_install([], in_chat=True)
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        self.assertEqual(len(self.bot_create_calls()), 1, str(self.calls()))
        self.assertIn("在任一 Orca Bot 的聊天里让 Bot 运行：", proc.stdout)
        self.assertIn("待出卡", proc.stdout)

    def test_bot_create_rejection_json_shape(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=[], bot_create_mode="reject_bot_chat")
        proc = self.run_install(["--json"], in_chat=True)
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(doc["pendingOffers"], list(ROLE_IDS))
        self.assertTrue(doc["offersSkipped"])
        self.assertIsNone(doc["error"])
        self.assertEqual(doc["offered"], [])

    # ⑫ bot create 返回 Unknown flag → 退出 1，stderr 含「请更新 Orca」
    def test_unknown_flag_fails_with_update_hint(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=[], bot_create_mode="unknown_flag")
        proc = self.run_install([], in_chat=True)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(len(self.bot_create_calls()), 1)
        self.assertIn("请更新 Orca", proc.stderr)
        self.assertIn("Unknown flag", proc.stderr)

    # ⑬ 清单损坏（非 JSON）→ 退出 1
    def test_corrupt_manifest_fails_build_stage(self):
        self.make_fixture(manifest_text="this is {{{ not json")
        self.make_stub(repos=[], bots=[])
        proc = self.run_install([], in_chat=True)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(self.build_calls(), ["build"])
        self.assertIn("清单缺失或损坏，请重跑构建", proc.stderr)

    # ⑭ 章程核对（本轮修订，需求 20261231004953）：app120 截断比对、三档判定、
    #    如实话术与 unverifiableCharters。夹具给统筹官一条 ≥121 码点的长负责内容。
    def test_long_charter_specialty_is_120_prefix_reports_built(self):
        # ① 长章程岗位 specialty 恰为负责内容前 120 码点 → 「已建」，两清单都不进。
        self.assertGreater(len(LONG_PURPOSE), 120)
        root = self.make_fixture(manifest_text=manifest_with_purposes(coordinator=LONG_PURPOSE))
        bots = bots_fixture(overrides={"coordinator": {"specialty": LONG_PURPOSE[:120]}})
        self.make_stub(repos=repo_paths(root), bots=bots)
        proc = self.run_install([], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(
            f"{BOT_NAME_PREFIX}统筹官（coordinator） | 已登记 | 已建 | —", proc.stdout
        )
        self.assertNotIn("已建·章程过期", proc.stdout)
        self.assertNotIn("已建·章程无法核对", proc.stdout)
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])
        doc = self.json_out(self.run_install(["--json"], in_chat=True))
        self.assertEqual(doc.get("staleCharters"), [])
        self.assertEqual(doc.get("unverifiableCharters"), [])
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])

    def test_long_charter_other_specialty_is_unverifiable_toolong(self):
        # ② specialty 为其他文本（带「…」的 84 字显示截断文）→「已建·章程无法核对」，
        #    下一步为 tooLong 话术，进 unverifiableCharters、不进 staleCharters。
        root = self.make_fixture(manifest_text=manifest_with_purposes(coordinator=LONG_PURPOSE))
        bots = bots_fixture(overrides={"coordinator": {"specialty": LONG_PURPOSE[:84] + "…"}})
        self.make_stub(repos=repo_paths(root), bots=bots)
        proc = self.run_install([], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("已建·章程无法核对", proc.stdout)
        self.assertNotIn("已建·章程过期", proc.stdout)
        self.assertIn(TOOLONG_CHARTER_NEXT_STEP, proc.stdout)
        for needle in ("无法完整核对", "前 120 字", "忽略不影响章程生效"):
            self.assertIn(needle, proc.stdout)
        self.assertNotIn("章程是旧版", proc.stdout)
        self.assertNotIn("设置里", proc.stdout)
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])
        doc = self.json_out(self.run_install(["--json"], in_chat=True))
        self.assertEqual(
            doc.get("unverifiableCharters"), [{"id": "coordinator", "reason": "tooLong"}]
        )
        self.assertEqual(doc.get("staleCharters"), [])
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])

    def test_short_charter_mismatch_reports_stale_with_new_wording(self):
        # ③ 短章程（≤120）specialty 不同 →「已建·章程过期」，下一步为新话术，
        #    不含「设置里」与该岗位 purpose 全文，进 staleCharters。
        root = self.make_fixture()
        bots = bots_fixture(overrides={
            "coordinator": {"specialty": "旧版章程文本，不含 --chat 约定"},
        })
        self.make_stub(repos=repo_paths(root), bots=bots)
        proc = self.run_install([], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("已建·章程过期", proc.stdout)
        self.assertIn(STALE_CHARTER_NEXT_STEP, proc.stdout)
        for needle in ("只在建 Bot 时写入一次", "删除该 Bot 后重跑", "忽略也不影响章程生效"):
            self.assertIn(needle, proc.stdout)
        self.assertNotIn("设置里", proc.stdout)
        self.assertNotIn(ROLE_PURPOSES["coordinator"], proc.stdout)
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])
        doc = self.json_out(self.run_install(["--json"], in_chat=True))
        self.assertEqual(doc.get("staleCharters"), ["coordinator"])
        self.assertEqual(doc.get("unverifiableCharters"), [])
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])

    def test_empty_specialty_reports_unverifiable_empty_unchanged(self):
        # ④ specialty 为空 →「未读到章程」话术不变，unverifiableCharters 记 empty。
        root = self.make_fixture()
        bots = bots_fixture(overrides={"analyst": {"specialty": "   "}})
        self.make_stub(repos=repo_paths(root), bots=bots)
        proc = self.run_install([], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("已建·章程无法核对", proc.stdout)
        self.assertIn(EMPTY_CHARTER_NEXT_STEP, proc.stdout)
        self.assertNotIn("已建·章程过期", proc.stdout)
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])
        doc = self.json_out(self.run_install(["--json"], in_chat=True))
        self.assertEqual(
            doc.get("unverifiableCharters"), [{"id": "analyst", "reason": "empty"}]
        )
        self.assertEqual(doc.get("staleCharters"), [])
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])

    def test_whitespace_only_differences_normalize_to_built(self):
        # ⑤ specialty 与 purpose 仅差首尾空白、连续空格或 U+3000 → 归一化后相等
        #    即「已建」。
        root = self.make_fixture(manifest_text=manifest_with_purposes(analyst=WS_PURPOSE))
        bots = bots_fixture(overrides={"analyst": {"specialty": WS_SPECIALTY}})
        self.make_stub(repos=repo_paths(root), bots=bots)
        proc = self.run_install([], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(
            f"{BOT_NAME_PREFIX}需求梳理师（analyst） | 已登记 | 已建 | —", proc.stdout
        )
        self.assertNotIn("已建·章程过期", proc.stdout)
        self.assertNotIn("已建·章程无法核对", proc.stdout)
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])
        doc = self.json_out(self.run_install(["--json"], in_chat=True))
        self.assertEqual(doc.get("staleCharters"), [])
        self.assertEqual(doc.get("unverifiableCharters"), [])
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])

    # ⑮ 过期登记 → 汇总末尾列出、staleRegistrations 含它、无写调用
    def test_stale_registration_listed_without_writes(self):
        root = self.make_fixture()
        stale = str(root / "seats/orca/old-seat")
        self.make_stub(repos=repo_paths(root) + [stale], bots=bots_fixture())
        proc = self.run_install(["--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(
            doc["staleRegistrations"], [os.path.realpath(stale)]
        )
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])
        plain = self.run_install([], in_chat=True)
        self.assertIn("old-seat", plain.stdout)

    # ⑯ 版本行：git 桩可用时含短哈希
    def test_version_line_contains_git_info_when_git_works(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        proc = self.run_install([], in_chat=True, git="ok")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("abc1234", proc.stdout)
        self.assertIn("main", proc.stdout)
        doc = self.json_out(self.run_install(["--json"], in_chat=True, git="ok"))
        self.assertEqual(doc["version"]["commit"], "abc1234")
        self.assertEqual(doc["version"]["branch"], "main")
        self.assertFalse(doc["version"]["dirty"])

    # ⑯ 版本行：git 不可用时含「版本未知」且不算失败
    def test_version_line_falls_back_when_git_fails(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        proc = self.run_install([], in_chat=True, git="fail")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("版本未知", proc.stdout)
        doc = self.json_out(self.run_install(["--json"], in_chat=True, git="fail"))
        self.assertIsNone(doc["version"]["commit"])
        self.assertIsNone(doc["version"]["branch"])

    # 补充：--dry-run --json 字段契约
    def test_dry_run_json_marks_would_do_ids(self):
        root = self.make_fixture()
        self.make_stub(repos=[], bots=[])
        proc = self.run_install(["--dry-run", "--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertTrue(doc["dryRun"])
        self.assertFalse(doc["built"])
        self.assertEqual(doc["registered"], list(ROLE_IDS))
        self.assertEqual(doc["offered"], list(ROLE_IDS))
        self.assertEqual(doc["alreadyRegistered"], [])
        self.assertIsNone(doc["error"])

    # 补充：--dry-run 且清单缺失 → 退出 1 并提示去掉 --dry-run 或先跑构建
    def test_dry_run_without_manifest_fails_with_hint(self):
        self.make_fixture(manifest_text=False)
        self.make_stub(repos=[], bots=[])
        proc = self.run_install(["--dry-run"], in_chat=True)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("清单缺失或损坏，请重跑构建", proc.stderr)
        self.assertIn("去掉 --dry-run", proc.stderr)
        self.assertIn("先跑构建", proc.stderr)

    # 补充：detached HEAD（branch --show-current 空串）→ 版本行含 commit、分支显示「未知」、
    # JSON branch=null，不得整行落「非 git 检出」（交付后裁定）
    def test_version_detached_head_shows_commit_with_unknown_branch(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        proc = self.run_install([], in_chat=True, git="detached")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("abc1234", proc.stdout)
        self.assertIn("分支 未知", proc.stdout)
        self.assertNotIn("非 git 检出", proc.stdout)
        doc = self.json_out(self.run_install(["--json"], in_chat=True, git="detached"))
        self.assertEqual(doc["version"]["commit"], "abc1234")
        self.assertIsNone(doc["version"]["branch"])
        self.assertFalse(doc["version"]["dirty"])

    # 补充：--dry-run 纯终端且有未建岗位 → 退出 0（统筹官裁定：Interfaces 专条），
    # 但待出卡提示照常打印。
    def test_dry_run_plain_terminal_with_pending_exits_0(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=[])
        proc = self.run_install(["--dry-run"], in_chat=False)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        kinds = {(c["args"][0], c["args"][1]) for c in self.calls()}
        self.assertEqual(kinds, {("repo", "list"), ("bot", "list")})
        self.assertIn("在任一 Orca Bot 的聊天里让 Bot 运行：", proc.stdout)
        self.assertIn("待出卡", proc.stdout)

    # 补充：仅 status --porcelain 失败 → 版本行同样落「版本未知」，不显示「干净」
    def test_version_partial_failure_shows_unknown(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        proc = self.run_install([], in_chat=True, git="partial")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("版本未知", proc.stdout)
        self.assertNotIn("干净", proc.stdout)
        doc = self.json_out(self.run_install(["--json"], in_chat=True, git="partial"))
        self.assertIsNone(doc["version"]["dirty"])

    # 补充：--root 与当前工作目录无关（cwd 取临时目录其他位置）
    def test_root_flag_independent_of_cwd(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        elsewhere = self.td / "elsewhere"
        elsewhere.mkdir()
        proc = self.run_install([], in_chat=True, cwd=elsewhere)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])


class InstallerBaselineTests(InstallTestCase):
    """安装基线（.install-state.json）与旧位置登记（更新机制需求 Task 1）。"""

    def _baseline_doc(self, root: Path) -> dict:
        return json.loads(
            (root / ".install-state.json").read_text(encoding="utf-8")
        )

    # ① 成功运行（全部已登记已建、git 可用）→ 基线存在、四字段齐全、
    #    commit 等于桩完整哈希、roles 顺序同清单、root 为 realpath、
    #    字节格式 indent 2 + 末尾换行、模式 0644；--json stateWritten: true。
    def test_success_run_writes_baseline_with_four_fields(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        proc = self.run_install(["--json"], in_chat=True, git="ok")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertTrue(doc["stateWritten"])
        self.assertEqual(doc["elsewhereRegistrations"], [])
        baseline = root / ".install-state.json"
        self.assertTrue(baseline.is_file())
        raw = baseline.read_bytes()
        parsed = json.loads(raw.decode("utf-8"))
        self.assertEqual(
            raw,
            (json.dumps(parsed, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
        )
        self.assertEqual(set(parsed), {"commit", "installedAt", "root", "roles"})
        self.assertEqual(parsed["commit"], FULL_COMMIT)
        self.assertEqual(
            parsed["roles"],
            [{"id": rid, "name": BOT_NAME_PREFIX + ROLE_NAMES[rid]} for rid in ROLE_IDS],
        )
        self.assertEqual(parsed["root"], os.path.realpath(str(root)))
        installed_at = datetime.fromisoformat(parsed["installedAt"])
        self.assertEqual(installed_at.utcoffset(), timedelta(0))
        self.assertEqual(installed_at.microsecond, 0)
        self.assertEqual(os.stat(baseline).st_mode & 0o777, 0o644)

    # ② --dry-run：基线文件不存在，--json 的 stateWritten: false。
    def test_dry_run_writes_no_baseline_and_reports_false(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        proc = self.run_install(["--dry-run", "--json"], in_chat=True, git="ok")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertFalse(doc["stateWritten"])
        self.assertFalse((root / ".install-state.json").exists())

    # ③ 阶段 0 失败（repo list 失败）：基线不存在，stateWritten: false。
    def test_preflight_failure_writes_no_baseline(self):
        self.make_fixture()
        self.make_stub(repo_list_fail=True)
        proc = self.run_install(["--json"], in_chat=True, git="ok")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertFalse(doc["stateWritten"])
        self.assertFalse((self.root / ".install-state.json").exists())

    # ④ 基线写入失败（该路径被目录占用）：stderr 含「基线未记录」，
    #    退出码与不失败时相同（0），--json 的 stateWritten: false。
    def test_baseline_write_failure_notes_stderr_and_keeps_exit_code(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        (root / ".install-state.json").mkdir()
        proc = self.run_install(["--json"], in_chat=True, git="ok")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertFalse(doc["stateWritten"])
        self.assertIn("基线未记录", proc.stderr)
        self.assertTrue((root / ".install-state.json").is_dir())

    # ⑤ git 桩失败（rev-parse HEAD 与 --short 都失败）：基线 commit 为 null，
    #    仍写出，不算失败（退出 0，stateWritten: true）。
    def test_git_failure_writes_baseline_with_null_commit(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        proc = self.run_install(["--json"], in_chat=True, git="fail")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertTrue(doc["stateWritten"])
        parsed = self._baseline_doc(root)
        self.assertIsNone(parsed["commit"])
        self.assertEqual(
            parsed["roles"],
            [{"id": rid, "name": BOT_NAME_PREFIX + ROLE_NAMES[rid]} for rid in ROLE_IDS],
        )

    # ⑥ 旧位置登记：repo list 含 /elsewhere/mortise/seats/orca/analyst →
    #    汇总末尾出现「旧位置登记」段并列出该路径，--json 的
    #    elsewhereRegistrations 含它，无写调用。
    def test_elsewhere_registration_listed_without_writes(self):
        root = self.make_fixture()
        elsewhere = "/elsewhere/mortise/seats/orca/analyst"
        self.make_stub(repos=repo_paths(root) + [elsewhere], bots=bots_fixture())
        proc = self.run_install(["--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(doc["elsewhereRegistrations"], [elsewhere])
        self.assertEqual(doc["staleRegistrations"], [])
        self.assertEqual(self.repo_add_calls(), [])
        self.assertEqual(self.bot_create_calls(), [])
        plain = self.run_install([], in_chat=True)
        self.assertIn("旧位置登记（指向其他目录下的 Mortise，请手动移除）：", plain.stdout)
        self.assertIn(f"  {elsewhere}", plain.stdout)

    # ⑦ 不误报：父目录不是 seats/orca、或目录名不在清单 → 不列入。
    def test_elsewhere_rule_does_not_misfire(self):
        root = self.make_fixture()
        self.make_stub(
            repos=repo_paths(root)
            + ["/elsewhere/analyst", "/elsewhere/seats/orca/not-a-seat"],
            bots=bots_fixture(),
        )
        proc = self.run_install(["--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(doc["elsewhereRegistrations"], [])
        self.assertEqual(doc["staleRegistrations"], [])
        plain = self.run_install([], in_chat=True)
        self.assertNotIn("旧位置登记", plain.stdout)

    # ⑧ 现有过期登记行为不变，两条规则可同时命中：staleRegistrations 与
    #    elsewhereRegistrations 各自命中，汇总两段都在。
    def test_stale_and_elsewhere_rules_can_hit_together(self):
        root = self.make_fixture()
        stale = str(root / "seats/orca/old-seat")
        elsewhere = "/elsewhere/mortise/seats/orca/analyst"
        self.make_stub(
            repos=repo_paths(root) + [stale, elsewhere], bots=bots_fixture()
        )
        proc = self.run_install(["--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(doc["staleRegistrations"], [os.path.realpath(stale)])
        self.assertEqual(doc["elsewhereRegistrations"], [elsewhere])
        plain = self.run_install([], in_chat=True)
        self.assertIn(
            "过期登记（Orca 里指向 seats/orca/ 下已不存在于清单的旧路径，请手动移除）：",
            plain.stdout,
        )
        self.assertIn("旧位置登记（指向其他目录下的 Mortise，请手动移除）：", plain.stdout)
        self.assertIn(f"  {elsewhere}", plain.stdout)


class InstallerFourTierTests(InstallTestCase):
    """Task 4 四档判定（spec 方案 5）：旧名待改名、名字拼写不符、重名——
    只提示不出卡、不计已建、退出码不变；JSON 三键形态与缺省 []。"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        spec = importlib.util.spec_from_file_location(
            "mortise_install_for_install", INSTALLER
        )
        cls.install = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.install)

    # ---- 常量一致与 Produces 接口 ----

    def test_bot_name_prefix_constant_matches_build_module(self):
        self.assertEqual(
            getattr(self.install, "BOT_NAME_PREFIX", None),
            BUILD_MODULE.BOT_NAME_PREFIX,
        )

    def test_has_mortise_signature_requires_role_sentence_and_skill_word(self):
        has = self.install.has_mortise_signature
        self.assertTrue(has(charter("架构师"), "架构师"))
        self.assertTrue(has("前后噪音 " + charter("统筹官") + " 噪音", "统筹官"))
        self.assertFalse(has(charter("架构师"), "统筹官"))  # 岗位句不匹配
        self.assertFalse(has("你是**统筹官**岗位。但不带技能词。", "统筹官"))  # 缺 using-mortise
        self.assertFalse(has(None, "统筹官"))
        self.assertFalse(has(123, "统筹官"))
        self.assertFalse(has("", "统筹官"))

    # ---- 第①档：带标识名在，三档判定不变，新键缺省 [] ----

    def test_exact_prefixed_names_keep_three_tiers_and_new_keys_default_empty(self):
        root = self.make_fixture()
        self.make_stub(repos=repo_paths(root), bots=bots_fixture())
        # plain dry-run：逐档行提示（--json 模式下 say 不打印普通行）。
        plain = self.run_install(["--dry-run"], in_chat=True)
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        self.assertEqual(plain.stdout.count("（已建）"), 9, plain.stdout)
        self.assertNotIn("旧名待改名", plain.stdout)
        self.assertNotIn("名字拼写不符", plain.stdout)
        self.assertNotIn("重名提醒", plain.stdout)
        proc = self.run_install(["--dry-run", "--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(doc["alreadyBuilt"], list(ROLE_IDS))
        self.assertEqual(doc["legacyNamed"], [])
        self.assertEqual(doc["misspelledNames"], [])
        self.assertEqual(doc["duplicates"], [])

    # ---- 第②档：旧名带签名 → 旧名待改名 ----

    def test_legacy_name_with_fresh_charter_pends_rename_and_never_cards(self):
        root = self.make_fixture()
        bots = bots_fixture(overrides={"coordinator": {
            "name": "统筹官",
            "specialty": ROLE_PURPOSES["coordinator"],
        }})
        self.make_stub(repos=repo_paths(root), bots=bots)
        plain = self.run_install(["--dry-run"], in_chat=True)
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        self.assertIn("跳过出卡：统筹官（旧名待改名）", plain.stdout)
        # 话术四件事：改名去哪改（正确写法）、为什么、什么不受影响、兜底
        for needle in (
            f"「{BOT_NAME_PREFIX}统筹官」",
            "聊天记录",
            "记忆",
            "关联项目",
            "界面改不了名",
            "不影响使用",
        ):
            self.assertIn(needle, plain.stdout)
        self.assertNotIn("旧版", plain.stdout)  # 章程一致不触发旧句话术
        self.assertNotIn("[将出卡]", plain.stdout)
        proc = self.run_install(["--dry-run", "--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(
            doc["legacyNamed"],
            [{"id": "coordinator", "name": "统筹官", "charterStale": False}],
        )
        self.assertNotIn("coordinator", doc["alreadyBuilt"])
        self.assertEqual(doc["offered"], [])
        self.assertEqual(doc["misspelledNames"], [])
        self.assertEqual(doc["duplicates"], [])

    def test_legacy_name_with_old_charter_marks_charter_stale(self):
        root = self.make_fixture()
        bots = bots_fixture(overrides={"coordinator": {
            "name": "统筹官",
            "specialty": OLD_COORDINATOR_CHARTER,
        }})
        self.make_stub(repos=repo_paths(root), bots=bots)
        plain = self.run_install(["--dry-run"], in_chat=True)
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        self.assertIn("跳过出卡：统筹官（旧名待改名）", plain.stdout)
        for needle in (f"「{BOT_NAME_PREFIX}统筹官」", "旧版"):
            self.assertIn(needle, plain.stdout)
        proc = self.run_install(["--dry-run", "--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(
            doc["legacyNamed"],
            [{"id": "coordinator", "name": "统筹官", "charterStale": True}],
        )
        self.assertNotIn("coordinator", doc["alreadyBuilt"])

    def test_legacy_name_without_signature_still_issues_card(self):
        # 旧名无签名（含 specialty 为空）→ 视为别人的 Bot，落第④档出卡。
        root = self.make_fixture()
        bots = bots_fixture(overrides={"analyst": {
            "name": "需求梳理师",
            "specialty": "业主自建的梳理助手，负责整理会议纪要",
        }})
        self.make_stub(repos=repo_paths(root), bots=bots)
        proc = self.run_install(["--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        creates = self.bot_create_calls()
        self.assertEqual(len(creates), 1, str(creates))
        self.assertIn(BOT_NAME_PREFIX + "需求梳理师", creates[0])
        doc = self.json_out(proc)
        self.assertEqual(doc["legacyNamed"], [])
        self.assertEqual(doc["misspelledNames"], [])
        self.assertEqual(doc["offered"], ["analyst"])

    # ---- 第③档：拼写变体只提示，近似形态落出卡 ----

    def test_misspelled_variants_prompt_correct_name_and_never_card(self):
        root = self.make_fixture()
        variants = {
            "coordinator": "Mortise•统筹官",
            "analyst": "mortise· 需求梳理师",
            "ux-designer": "Mortise・UX 设计师",
        }
        bots = bots_fixture(
            overrides={rid: {"name": variant} for rid, variant in variants.items()}
        )
        self.make_stub(repos=repo_paths(root), bots=bots)
        plain = self.run_install(["--dry-run"], in_chat=True)
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        for rid in variants:
            self.assertIn(
                f"跳过出卡：{variants[rid]}（名字拼写不符）", plain.stdout
            )
            # 提示正确写法 Mortise·X
            self.assertIn(f"「{BOT_NAME_PREFIX}{ROLE_NAMES[rid]}」", plain.stdout)
        for needle in ("聊天记录", "记忆", "关联项目", "界面改不了名"):
            self.assertIn(needle, plain.stdout)
        self.assertNotIn("[将出卡]", plain.stdout)
        proc = self.run_install(["--dry-run", "--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(
            doc["misspelledNames"],
            [
                {"id": "coordinator", "name": "Mortise•统筹官"},
                {"id": "analyst", "name": "mortise· 需求梳理师"},
                {"id": "ux-designer", "name": "Mortise・UX 设计师"},
            ],
        )
        self.assertEqual(doc["legacyNamed"], [])
        self.assertEqual(doc["duplicates"], [])
        self.assertEqual(doc["offered"], [])
        for rid in variants:
            self.assertNotIn(rid, doc["alreadyBuilt"])

    def test_misspelled_lookalikes_do_not_match_and_fall_to_card(self):
        # 双分隔符、漏内部空格不命中第③档（Review Focus 钉死）→ 出卡。
        root = self.make_fixture()
        variants = {"coordinator": "Mortise··统筹官", "ux-designer": "Mortise·UX设计师"}
        bots = bots_fixture(
            overrides={rid: {"name": variant} for rid, variant in variants.items()}
        )
        self.make_stub(repos=repo_paths(root), bots=bots)
        plain = self.run_install(["--dry-run"], in_chat=True)
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        self.assertIn("[将出卡] " + BOT_NAME_PREFIX + "统筹官", plain.stdout)
        self.assertIn("[将出卡] " + BOT_NAME_PREFIX + "UX 设计师", plain.stdout)
        proc = self.run_install(["--dry-run", "--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(doc["misspelledNames"], [])
        self.assertEqual(doc["offered"], ["coordinator", "ux-designer"])

    # ---- 新旧同在：按第①档算已建，旧名仍记入 legacyNamed ----

    def test_new_and_legacy_together_counts_built_and_still_flags_legacy(self):
        root = self.make_fixture()
        bots = bots_fixture() + [
            {"name": "统筹官", "specialty": OLD_COORDINATOR_CHARTER}
        ]
        self.make_stub(repos=repo_paths(root), bots=bots)
        plain = self.run_install(["--dry-run"], in_chat=True)
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        self.assertIn(f"跳过出卡：{BOT_NAME_PREFIX}统筹官（已建）", plain.stdout)
        self.assertIn("跳过出卡：统筹官（旧名多余）", plain.stdout)
        self.assertNotIn("旧名待改名", plain.stdout)
        self.assertNotIn("[将出卡]", plain.stdout)
        proc = self.run_install(["--dry-run", "--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertIn("coordinator", doc["alreadyBuilt"])
        self.assertEqual(doc["offered"], [])
        self.assertEqual(
            doc["legacyNamed"],
            [{"id": "coordinator", "name": "统筹官", "charterStale": True}],
        )
        self.assertEqual(doc["duplicates"], [])

    # ---- 重名：首条优先判三档，另记 duplicates；首条 specialty 空不掷第④档 ----

    def test_duplicate_exact_bots_keep_first_tier_judgment_and_record_count(self):
        root = self.make_fixture()
        bots = bots_fixture()
        bots.append({
            "name": BOT_NAME_PREFIX + "架构师",
            "specialty": "第二个同名 Bot 的负责内容",
        })
        self.make_stub(repos=repo_paths(root), bots=bots)
        plain = self.run_install(["--dry-run"], in_chat=True)
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        self.assertIn(f"跳过出卡：{BOT_NAME_PREFIX}架构师（已建）", plain.stdout)
        self.assertNotIn("已建·章程过期", plain.stdout)
        self.assertNotIn("[将出卡]", plain.stdout)
        # 汇总追加重名提醒段（样式同过期登记段），重名句给条数
        self.assertIn("重名提醒（", plain.stdout)
        self.assertIn("删到只剩一个", plain.stdout)
        self.assertIn(f"「{BOT_NAME_PREFIX}架构师」", plain.stdout)
        self.assertIn("2 个", plain.stdout)
        proc = self.run_install(["--dry-run", "--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(
            doc["duplicates"],
            [{"id": "architect", "name": BOT_NAME_PREFIX + "架构师", "count": 2}],
        )
        self.assertIn("architect", doc["alreadyBuilt"])
        self.assertEqual(doc["offered"], [])

    def test_duplicate_with_empty_first_specialty_is_unverifiable_and_duplicate(self):
        # 两条精确同名且首条 specialty 空：取首条判无法核对并记重名，不出第二张卡。
        root = self.make_fixture()
        bots = bots_fixture(overrides={"auditor": {"specialty": "   "}})
        bots.append({
            "name": BOT_NAME_PREFIX + "审计官",
            "specialty": ROLE_PURPOSES["auditor"],
        })
        self.make_stub(repos=repo_paths(root), bots=bots)
        plain = self.run_install(["--dry-run"], in_chat=True)
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        self.assertIn(
            f"跳过出卡：{BOT_NAME_PREFIX}审计官（已建，章程无法核对）", plain.stdout
        )
        self.assertNotIn("[将出卡]", plain.stdout)
        proc = self.run_install(["--dry-run", "--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(
            doc["duplicates"],
            [{"id": "auditor", "name": BOT_NAME_PREFIX + "审计官", "count": 2}],
        )
        self.assertEqual(
            doc["unverifiableCharters"], [{"id": "auditor", "reason": "empty"}]
        )
        # 首条 specialty 空：取首条判无法核对并记重名；岗位精确名在，仍属已建。
        self.assertIn("auditor", doc["alreadyBuilt"])
        self.assertEqual(doc["offered"], [])

    # ---- 仅新档时退出码不变 ----

    def test_only_new_tiers_leave_exit_code_zero_on_plain_terminal(self):
        root = self.make_fixture()
        overrides = {
            "coordinator": {"name": "统筹官", "specialty": OLD_COORDINATOR_CHARTER}
        }
        for rid in ROLE_IDS[1:]:
            overrides[rid] = {"name": ROLE_NAMES[rid], "specialty": ROLE_PURPOSES[rid]}
        bots = bots_fixture(overrides=overrides)
        self.make_stub(repos=repo_paths(root), bots=bots)
        proc = self.run_install([], in_chat=False)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(self.bot_create_calls(), [])
        self.assertEqual(self.repo_add_calls(), [])
        self.assertNotIn("待出卡", proc.stdout)
        doc = self.json_out(self.run_install(["--json"], in_chat=False))
        self.assertEqual(doc["pendingOffers"], [])
        self.assertFalse(doc["offersSkipped"])
        self.assertEqual(
            doc["legacyNamed"],
            [{"id": "coordinator", "name": "统筹官", "charterStale": True}]
            + [
                {"id": rid, "name": ROLE_NAMES[rid], "charterStale": False}
                for rid in ROLE_IDS[1:]
            ],
        )

    # ---- 去前缀硬边界：清单名非法 → 阶段 3 InstallError ----

    def test_manifest_name_without_prefix_fails_offer_stage(self):
        doc_src = json.loads(json.dumps(MANIFEST, ensure_ascii=False))
        doc_src["roles"][0]["name"] = "统筹官"
        self.make_fixture(
            manifest_text=json.dumps(doc_src, ensure_ascii=False, indent=2) + "\n"
        )
        self.make_stub(repos=[], bots=[])
        proc = self.run_install(["--json"], in_chat=True)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(doc["error"]["stage"], "offer")
        self.assertEqual(self.bot_create_calls(), [])

    def test_manifest_name_that_strips_to_empty_fails_offer_stage(self):
        doc_src = json.loads(json.dumps(MANIFEST, ensure_ascii=False))
        doc_src["roles"][0]["name"] = BOT_NAME_PREFIX
        self.make_fixture(
            manifest_text=json.dumps(doc_src, ensure_ascii=False, indent=2) + "\n"
        )
        self.make_stub(repos=[], bots=[])
        proc = self.run_install(["--json"], in_chat=True)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        doc = self.json_out(proc)
        self.assertEqual(doc["error"]["stage"], "offer")
        self.assertEqual(self.bot_create_calls(), [])

    # ---- BUG-013 防回归钉子：两形态直接用例（行为已正确，预期直接绿） ----

    def test_legacy_name_with_none_or_empty_specialty_falls_to_card(self):
        root = self.make_fixture()
        bots = bots_fixture(overrides={
            "analyst": {"name": "需求梳理师", "specialty": None},
            "developer": {"name": "开发工程师", "specialty": ""},
        })
        self.make_stub(repos=repo_paths(root), bots=bots)
        proc = self.run_install(["--json"], in_chat=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        creates = self.bot_create_calls()
        self.assertEqual(len(creates), 2, str(creates))
        self.assertIn(BOT_NAME_PREFIX + "需求梳理师", creates[0])
        self.assertIn(BOT_NAME_PREFIX + "开发工程师", creates[1])
        doc = self.json_out(proc)
        self.assertEqual(doc["legacyNamed"], [])
        self.assertEqual(doc["misspelledNames"], [])
        self.assertEqual(doc["offered"], ["analyst", "developer"])
        plain = self.run_install(["--dry-run"], in_chat=True)
        self.assertIn("[将出卡] " + BOT_NAME_PREFIX + "需求梳理师", plain.stdout)
        self.assertIn("[将出卡] " + BOT_NAME_PREFIX + "开发工程师", plain.stdout)
        self.assertNotIn("旧名待改名", plain.stdout)

    def test_misspelled_variant_with_space_before_separator_never_cards(self):
        root = self.make_fixture()
        bots = bots_fixture(overrides={"coordinator": {"name": "mortise ·统筹官"}})
        self.make_stub(repos=repo_paths(root), bots=bots)
        plain = self.run_install(["--dry-run"], in_chat=True)
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        self.assertIn("跳过出卡：mortise ·统筹官（名字拼写不符）", plain.stdout)
        self.assertNotIn("[将出卡]", plain.stdout)
        doc = self.json_out(self.run_install(["--dry-run", "--json"], in_chat=True))
        self.assertEqual(
            doc["misspelledNames"], [{"id": "coordinator", "name": "mortise ·统筹官"}]
        )
        self.assertEqual(doc["legacyNamed"], [])
        self.assertEqual(doc["offered"], [])


if __name__ == "__main__":
    unittest.main()
