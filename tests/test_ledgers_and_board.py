"""Ledger scripts and web board tests: coordinator ledger scripts
(requirement-track / issue-track) and the local read-only web board
(src/skills/viewing-ledger-board/board), all against real temp Git repos.

Also guards purification for the nine source files in this domain: the
forbidden brand tokens (legacy archive directory, remote doc carrier, carrier
CLI) are assembled from fragments so this test file itself never contains them.
"""

import http.client
import importlib.util
import json
import os
import random
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.parse
from pathlib import Path

MORTISE_ROOT = Path(__file__).resolve().parents[1]
REQ_TRACK = MORTISE_ROOT / "src/skills/tracking-requirements/scripts/requirement-track"
REQ_SKILL = MORTISE_ROOT / "src/skills/tracking-requirements/SKILL.md"
ISSUE_TRACK = MORTISE_ROOT / "src/skills/tracking-issues/scripts/issue-track"
ISSUE_SKILL = MORTISE_ROOT / "src/skills/tracking-issues/SKILL.md"
BOARD_FILES = (
    MORTISE_ROOT / "src/skills/viewing-ledger-board/board/serve.py",
    MORTISE_ROOT / "src/skills/viewing-ledger-board/board/capabilities/requirements/capability.py",
    MORTISE_ROOT / "src/skills/viewing-ledger-board/board/capabilities/requirements/page.html",
    MORTISE_ROOT / "src/skills/viewing-ledger-board/board/capabilities/issues/capability.py",
    MORTISE_ROOT / "src/skills/viewing-ledger-board/board/capabilities/issues/page.html",
)

# Fragments join into the forbidden literals without spelling them out here.
FORBIDDEN_FRAGMENTS = (
    ("docs/ho", "ne"),
    ("飞", "书"),
    ("la", "rk"),
    ("document-", "carriers"),
    ("tick_fei", "shu"),
)

GIT_ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": "mortise-test",
    "GIT_AUTHOR_EMAIL": "mortise-test@example.com",
    "GIT_COMMITTER_NAME": "mortise-test",
    "GIT_COMMITTER_EMAIL": "mortise-test@example.com",
}

# Importing src modules must not drop __pycache__ artifacts into the source tree.
sys.dont_write_bytecode = True

_SERVE_MODULE = None


def load_serve():
    """Import src/skills/viewing-ledger-board/board/serve.py as a module (kept
    lazy so ledger tests report their own failures before the board exists)."""
    global _SERVE_MODULE
    if _SERVE_MODULE is None:
        spec = importlib.util.spec_from_file_location(
            "mortise_board_serve",
            MORTISE_ROOT / "src/skills/viewing-ledger-board/board/serve.py",
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _SERVE_MODULE = module
    return _SERVE_MODULE


def forbidden_tokens_in(text):
    return ["".join(frag) for frag in FORBIDDEN_FRAGMENTS if "".join(frag) in text]


def base_payload():
    return {
        "标题": "导出按钮在千行以上表格点击后无响应",
        "定级": "次要",
        "定级依据": "仅导出场景受影响、有替代路径，不阻塞合入",
        "类型": ["体验"],
        "端": ["前端"],
        "位置": ["web/src/export.ts:88"],
        "现象与机制": ["点导出无任何反馈", "同步序列化阻塞主线程"],
        "核验": "export.ts:88 在点击回调内同步全表序列化",
    }


class LedgersAndBoardTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.repo = base / "repo"
        self.repo.mkdir()
        self.plain = base / "plain"  # ordinary directory, no git
        self.plain.mkdir()
        self._old_cwd = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, self._old_cwd)
        self.git("-c", "init.defaultBranch=main", "init")

    # ---------- helpers ----------

    def git(self, *args):
        proc = subprocess.run(
            ["git", *args],
            cwd=self.repo,
            env=GIT_ENV,
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout

    def run_track(self, *args, cwd=None, env=None):
        return subprocess.run(
            ["bash", str(REQ_TRACK), *args],
            cwd=cwd or self.repo,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
        )

    def run_issue(self, *args):
        return subprocess.run(
            ["bash", str(ISSUE_TRACK), *args],
            cwd=self.repo,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
        )

    def card(self, folder):
        return self.repo / "docs/mortise" / folder / "README.md"

    def read_card(self, folder):
        return self.card(folder).read_text(encoding="utf-8")

    def assert_cjk_stderr(self, proc):
        self.assertNotEqual(proc.stderr.strip(), "", "expected a Chinese stderr message")
        self.assertTrue(any("\u4e00" <= ch <= "\u9fff" for ch in proc.stderr), proc.stderr)

    def write_json(self, data, name):
        path = self.repo / name
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return str(path)

    # ---------- requirement-track ----------

    def test_requirement_track_lifecycle_autolink_rename_and_recovery(self):
        src = REQ_TRACK.read_text(encoding="utf-8")
        self.assertIn("docs/mortise", src)
        self.assertNotIn("--doc", src)
        self.assertEqual(forbidden_tokens_in(src), [])
        self.assertEqual(forbidden_tokens_in(REQ_SKILL.read_text(encoding="utf-8")), [])

        # init creates the card under docs/mortise with a real-clock 14-digit ID.
        out = self.run_track("init", "2026-12-27_示例需求")
        self.assertEqual(out.returncode, 0, out.stderr)
        folder, rid = out.stdout.strip().split("\t")
        self.assertEqual(folder, "2026-12-27_示例需求")
        self.assertRegex(rid, r"^\d{14}$")
        card = self.read_card(folder)
        self.assertIn("# 2026-12-27_示例需求\n", card)
        self.assertIn("- ID：%s\n" % rid, card)
        self.assertIn("- 状态：待梳理\n", card)
        self.assertIn("- 优先级：P2\n", card)
        self.assertIn(" 建档\n", card)
        self.assertNotIn("- 文档：", card)
        self.assertTrue((self.repo / "docs/mortise" / folder / "assets").is_dir())

        # The remote-carrier option is gone: unknown parameter must fail.
        out = self.run_track("init", "2026-12-27_另一需求", "--doc", "md")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)
        self.assertFalse((self.repo / "docs/mortise" / "2026-12-27_另一需求").exists())

        # Events locate the card by folder path or by ID; exercise both forms.
        out = self.run_track("docs/mortise/" + folder, "梳理开始")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "status:梳理中")

        # Rename while untracked: plain mv fallback, title and event synced.
        # (The ID survives renames, so it keeps locating the card afterwards.)
        out = self.run_track(rid, "改名:更名需求")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "status:梳理中")
        folder = "2026-12-27_更名需求"
        card_text = self.read_card(folder)
        self.assertIn("# 2026-12-27_更名需求\n", card_text)
        self.assertIn("改名：示例需求→更名需求", card_text)
        self.assertFalse(self.card("2026-12-27_示例需求").exists())

        self.git("add", "-A")
        self.git("commit", "-m", "archive requirement folder")

        # 设计定稿 auto-mounts an existing spec.md with a paired event line.
        (self.repo / "docs/mortise" / folder / "spec.md").write_text("# Spec\n", encoding="utf-8")
        out = self.run_track(rid, "设计定稿")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "status:待排计划")
        card_text = self.read_card(folder)
        self.assertIn("- 产物：\n  - spec.md\n", card_text)
        self.assertIn("产物:spec.md", card_text)

        # Rename while tracked: git mv path.
        out = self.run_track(rid, "改名:终名需求")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "status:待排计划")
        folder = "2026-12-27_终名需求"
        self.assertTrue(self.card(folder).is_file())
        self.assertFalse(self.card("2026-12-27_更名需求").exists())

        # 计划就绪 auto-mounts an existing plan.md.
        (self.repo / "docs/mortise" / folder / "plan.md").write_text(
            "# Plan\n- [ ] 任务A\n", encoding="utf-8"
        )
        out = self.run_track(rid, "计划就绪")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "status:待开发")
        self.assertIn("  - plan.md\n", self.read_card(folder))

        out = self.run_track(rid, "进开发")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "status:开发中")

        # Priority change keeps status and writes the paired event line.
        out = self.run_track(rid, "优先级:P0")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "status:开发中")
        card_text = self.read_card(folder)
        self.assertIn("- 优先级：P0\n", card_text)
        self.assertIn("优先级变更为 P0", card_text)

        # Artifact grammar: existing relative path, external URL, labeled URL.
        (self.repo / "docs/mortise" / folder / "assets" / "说明.md").write_text(
            "n\n", encoding="utf-8"
        )
        out = self.run_track(rid, "产物:assets/说明.md")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("  - assets/说明.md\n", self.read_card(folder))
        out = self.run_track(rid, "产物:https://example.com/review.html")
        self.assertEqual(out.returncode, 0, out.stderr)
        out = self.run_track(rid, "产物:评审:https://example.com/x.html")
        self.assertEqual(out.returncode, 0, out.stderr)

        # Duplicate mount is an idempotent no-op: card byte-identical, no event.
        before = self.card(folder).read_bytes()
        out = self.run_track(rid, "产物:assets/说明.md")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(self.card(folder).read_bytes(), before)

        # Removal, then idempotent re-removal.
        out = self.run_track(rid, "产物-:assets/说明.md")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertNotIn("  - assets/说明.md\n", self.read_card(folder))  # entry line gone
        before = self.card(folder).read_bytes()
        out = self.run_track(rid, "产物-:assets/说明.md")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(self.card(folder).read_bytes(), before)

        # 挂起 then 恢复: status is re-judged from local spec/plan artifacts.
        out = self.run_track(rid, "挂起")
        self.assertEqual(out.stdout.strip(), "status:已搁置")
        out = self.run_track(rid, "恢复")  # plan.md still has an unchecked box
        self.assertEqual(out.stdout.strip(), "status:开发中")

        plan = self.repo / "docs/mortise" / folder / "plan.md"
        plan.write_text("# Plan\n- [x] 任务A\n", encoding="utf-8")
        self.run_track(rid, "挂起")
        self.assertEqual(self.run_track(rid, "恢复").stdout.strip(), "status:待交付")

        plan.write_text("# Plan\n没有复选框\n", encoding="utf-8")
        self.run_track(rid, "挂起")
        self.assertEqual(self.run_track(rid, "恢复").stdout.strip(), "status:开发中")

        # Missing spec -> 待梳理; spec without plan -> 待排计划.
        (self.repo / "docs/mortise" / folder / "spec.md").unlink()
        self.run_track(rid, "挂起")
        self.assertEqual(self.run_track(rid, "恢复").stdout.strip(), "status:待梳理")
        (self.repo / "docs/mortise" / folder / "spec.md").write_text("# Spec\n", encoding="utf-8")
        (self.repo / "docs/mortise" / folder / "plan.md").unlink()
        self.run_track(rid, "挂起")
        self.assertEqual(self.run_track(rid, "恢复").stdout.strip(), "status:待排计划")

        # Deliver, then rename inside the 已交付 safe window (git mv, tracked).
        plan.write_text("# Plan\n- [x] 任务A\n", encoding="utf-8")
        self.run_track(rid, "挂起")
        self.assertEqual(self.run_track(rid, "恢复").stdout.strip(), "status:待交付")
        out = self.run_track(rid, "交付")
        self.assertEqual(out.stdout.strip(), "status:已交付")
        out = self.run_track(rid, "改名:终版需求")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "status:已交付")
        self.assertTrue(self.card("2026-12-27_终版需求").is_file())
        self.assertFalse(self.card(folder).exists())

    def test_requirement_track_rejects_non_root_init_dev_rename_and_traversal(self):
        # Argument-count errors must also exit 1 with Chinese stderr (spec §7.2).
        for bad_argv in ((), ("init",), ("init", "2026-12-27_甲", "多余"), ("99999999999999", "交付", "多余")):
            out = self.run_track(*bad_argv)
            self.assertEqual(out.returncode, 1, f"argv={bad_argv!r}: {out.stderr}")
            self.assert_cjk_stderr(out)

        # init must run at the repository root.
        (self.repo / "docs").mkdir()
        out = self.run_track("init", "2026-12-27_子目录", cwd=self.repo / "docs")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)
        self.assertFalse((self.repo / "docs/mortise").exists())

        # init outside any git repository fails.
        out = self.run_track("init", "2026-12-27_野目录", cwd=self.plain)
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)

        # Malformed folder names: 结构、非法日历日期（13 月 45 日、2 月 30 日）、
        # 名称段含空白（空格/制表符）一律 exit 1 且不建档（spec §8.3）。
        for bad in (
            "无日期",
            "2026-12-27_",
            "2026-12-27_含/斜杠",
            "2026-13-45_月份越界",
            "2026-02-30_不存在的日子",
            "2026-12-27_含 空格",
            "2026-12-27_含\t制表符",
        ):
            out = self.run_track("init", bad)
            self.assertEqual(out.returncode, 1, f"{bad!r}: {out.stderr}")
            self.assert_cjk_stderr(out)
            self.assertFalse(
                (self.repo / "docs/mortise" / bad).exists(),
                f"{bad!r}: 校验失败却建了档",
            )

        out = self.run_track("init", "2026-12-27_重复")
        self.assertEqual(out.returncode, 0, out.stderr)
        folder = "2026-12-27_重复"
        path = "docs/mortise/" + folder
        out = self.run_track("init", "2026-12-27_重复")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)

        # 裸夹名不是合法定位：必须用 docs/mortise/ 前缀路径或 14 位 ID。
        out = self.run_track("2026-12-27_重复", "梳理开始")
        self.assertEqual(out.returncode, 1, out.stderr)

        self.run_track(path, "梳理开始")
        self.run_track(path, "设计定稿")  # spec.md absent: event still recorded
        self.run_track(path, "计划就绪")
        self.run_track(path, "进开发")

        before = self.card(folder).read_bytes()

        # Rename while 开发中 is rejected; card and folder stay untouched.
        out = self.run_track(path, "改名:擅自改名")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)
        self.assertEqual(self.card(folder).read_bytes(), before)
        self.assertTrue((self.repo / "docs/mortise" / folder).is_dir())

        # Traversal artifact target rejected, card untouched.
        out = self.run_track(path, "产物:../secret")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)
        self.assertEqual(self.card(folder).read_bytes(), before)

        # Absolute artifact path rejected as well.
        out = self.run_track(path, "产物:/etc/passwd")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)
        self.assertEqual(self.card(folder).read_bytes(), before)

        # Unknown event word.
        out = self.run_track(path, "不存在的事件")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)

        # Out-of-range priority.
        out = self.run_track(path, "优先级:P9")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)

        # Unknown 14-digit ID.
        out = self.run_track("99999999999999", "交付")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)

        # Ambiguous ID (two cards share one ID) refuses to write any card.
        rid = re.search(r"- ID：(\d{14})\n", self.read_card(folder)).group(1)
        clone = self.repo / "docs/mortise" / "2026-12-27_克隆"
        clone.mkdir(parents=True)
        (clone / "README.md").write_text(self.read_card(folder), encoding="utf-8")
        out = self.run_track(rid, "交付")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)

        # Rename with whitespace, tabs, newlines (card injection), or dot segments
        # in an otherwise allowed state (待梳理) must exit 1 leaving card untouched.
        out = self.run_track("init", "2026-12-27_改名边界")
        self.assertEqual(out.returncode, 0, out.stderr)
        rename_folder, rename_id = out.stdout.strip().split("\t")
        rename_before = self.card(rename_folder).read_bytes()
        for bad_new in ("含 空格", "含\t制表符", "注入行\n- 状态：已交付", "注入回车\rX", ".", ".."):
            out = self.run_track(rename_id, f"改名:{bad_new}")
            self.assertEqual(out.returncode, 1, f"bad_new={bad_new!r}: {out.stderr}")
            self.assert_cjk_stderr(out)
            self.assertEqual(self.card(rename_folder).read_bytes(), rename_before)

        # Malformed card (status line removed) refuses the event.
        card_path = self.card(folder)
        original = card_path.read_text(encoding="utf-8")
        card_path.write_text(original.replace("- 状态：开发中\n", ""), encoding="utf-8")
        out = self.run_track(path, "交付")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)

    def test_requirement_track_dash_c_targets_worktree_and_rejects_bad_dir(self):
        # A commit is needed first so `git worktree add` can branch off HEAD.
        (self.repo / "base.txt").write_text("base\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-m", "base")
        wt = self.repo.parent / "wt"
        self.git("worktree", "add", str(wt))

        # -C DIR cd's into DIR before parsing: init archives inside the worktree.
        out = self.run_track("-C", str(wt), "init", "2026-12-27_工树需求")
        self.assertEqual(out.returncode, 0, out.stderr)
        folder, rid = out.stdout.strip().split("\t")
        self.assertEqual(folder, "2026-12-27_工树需求")
        wt_card = wt / "docs/mortise" / folder / "README.md"
        self.assertTrue(wt_card.is_file())
        self.assertIn("- ID：%s\n" % rid, wt_card.read_text(encoding="utf-8"))

        # ID lookup scans the -C target repo: the event lands in the worktree card.
        out = self.run_track("-C", str(wt), rid, "梳理开始")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "status:梳理中")
        self.assertIn("- 状态：梳理中\n", wt_card.read_text(encoding="utf-8"))

        # The main checkout's ledger stays untouched: no such folder at all.
        self.assertFalse((self.repo / "docs/mortise" / folder).exists())
        self.assertFalse((self.repo / "docs/mortise").exists())

        # Board data mirrors the split: parse the requirements API for both roots
        # via the same capability loader the board uses — the main view must not
        # contain the card, the worktree view must contain exactly this one.
        serve = load_serve()
        caps = serve.load_capabilities(serve.CAP_DIR)
        api = next(
            r["handler"]
            for c in caps
            for r in c["routes"]
            if r["path"] == "/api/requirements.json"
        )
        self.assertEqual(api(self.repo)["requirements"], [])
        rows = api(wt)["requirements"]
        self.assertEqual([r["folder"] for r in rows], [folder])
        self.assertEqual(rows[0]["id"], rid)
        self.assertEqual(rows[0]["status"], "梳理中")

        # -C with no directory argument: usage, exit 1.
        out = self.run_track("-C")
        self.assertEqual(out.returncode, 1)
        self.assert_cjk_stderr(out)
        # Bare -C DIR with nothing after it: usage, exit 1.
        out = self.run_track("-C", str(wt))
        self.assertEqual(out.returncode, 1)
        self.assert_cjk_stderr(out)
        # -C pointing at a nonexistent path: die, exit 1, nothing archived anywhere.
        out = self.run_track("-C", str(self.repo.parent / "no-such-dir"), "init", "2026-12-27_野需求")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)
        self.assertFalse((wt / "docs/mortise" / "2026-12-27_野需求").exists())
        # -C pointing at an existing non-directory (a plain file): die, exit 1.
        stray = self.repo.parent / "stray-file"
        stray.write_text("x\n", encoding="utf-8")
        out = self.run_track("-C", str(stray), "init", "2026-12-27_野需求")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assert_cjk_stderr(out)

    def test_requirement_track_init_creates_self_ignoring_tmp_and_rename_preserves_it(self):
        self.git("config", "core.quotepath", "false")
        out = self.run_track("init", "2027-01-02_临时夹验证")
        self.assertEqual(out.returncode, 0, out.stderr)
        folder, rid = out.stdout.strip().split("\t")
        req_dir = self.repo / "docs/mortise" / folder
        tmp_dir = req_dir / "tmp"
        gi = tmp_dir / ".gitignore"
        self.assertTrue(tmp_dir.is_dir())
        self.assertEqual(gi.read_bytes(), b"*\n!/.gitignore\n")

        # 写普通文件、隐藏文件与多层嵌套子目录临时物
        (tmp_dir / "note.txt").write_text("scratch\n", encoding="utf-8")
        (tmp_dir / ".hidden").write_text("h\n", encoding="utf-8")
        nested = tmp_dir / "sub/deep"
        nested.mkdir(parents=True)
        (nested / "shot.png").write_bytes(b"\x89PNG")

        expected = sorted([
            f"docs/mortise/{folder}/README.md",
            f"docs/mortise/{folder}/tmp/.gitignore",
        ])
        self.git("add", f"docs/mortise/{folder}")
        self.assertEqual(
            sorted(self.git("diff", "--cached", "--name-only").splitlines()),
            expected,
        )
        self.git("reset")
        self.git("add", "-A")
        self.assertEqual(
            sorted(self.git("diff", "--cached", "--name-only").splitlines()),
            expected,
        )
        self.git("commit", "-m", "init with self-ignoring tmp")
        self.assertEqual(self.git("status", "--porcelain"), "")

        # 带着被忽略临时物执行 git mv 改名：临时夹忽略文件随夹迁移，临时物仍不被跟踪
        out = self.run_track(rid, "改名:更名临时夹")
        self.assertEqual(out.returncode, 0, out.stderr)
        new_folder = "2027-01-02_更名临时夹"
        new_dir = self.repo / "docs/mortise" / new_folder
        self.assertEqual((new_dir / "tmp/.gitignore").read_bytes(), b"*\n!/.gitignore\n")
        self.assertTrue((new_dir / "tmp/sub/deep/shot.png").is_file())
        self.git("add", "-A")
        tracked = sorted(self.git("ls-files").splitlines())
        self.assertEqual(
            tracked,
            sorted([
                f"docs/mortise/{new_folder}/README.md",
                f"docs/mortise/{new_folder}/tmp/.gitignore",
            ]),
        )

        if os.geteuid() != 0:
            mortise = self.repo / "docs/mortise"
            mortise.chmod(0o555)
            try:
                out = self.run_track("init", "2027-01-02_不可写验证")
                self.assertNotEqual(out.returncode, 0)
                self.assert_cjk_stderr(out)
            finally:
                mortise.chmod(0o755)

            # docs/mortise 可建、但 tmp/.gitignore 写入失败：PATH 上的 mkdir
            # 垫片新建 tmp/ 后立刻 chmod 0555，使随后的重定向失败并走 || die。
            real_mkdir = shutil.which("mkdir")
            self.assertIsNotNone(real_mkdir)
            shim_dir = self.repo.parent / "mkdir-shim"
            shim_dir.mkdir()
            shim = shim_dir / "mkdir"
            shim.write_text(
                "#!/bin/sh\n"
                f'"{real_mkdir}" "$@" || exit $?\n'
                'for last in "$@"; do :; done\n'
                'case "$last" in */tmp) chmod 0555 "$last" ;; esac\n',
                encoding="utf-8",
            )
            shim.chmod(0o755)
            folder = "2027-01-02_忽略文件不可写验证"
            env = {
                **os.environ,
                "PATH": str(shim_dir) + os.pathsep + os.environ.get("PATH", ""),
            }
            tmp_dir = mortise / folder / "tmp"
            try:
                out = self.run_track("init", folder, env=env)
                self.assertEqual(out.returncode, 1, out.stderr)
                self.assertIn("无法写入临时夹忽略文件", out.stderr)
                self.assertTrue(tmp_dir.is_dir())
                self.assertFalse((tmp_dir / ".gitignore").exists())
                self.assertFalse(self.card(folder).exists())
            finally:
                if tmp_dir.is_dir():
                    tmp_dir.chmod(0o755)

    # ---------- issue-track ----------

    def test_issue_track_high_water_mark_add_resolve_and_validation(self):
        src = ISSUE_TRACK.read_text(encoding="utf-8")
        self.assertIn("docs/mortise", src)
        self.assertEqual(forbidden_tokens_in(src), [])
        self.assertEqual(forbidden_tokens_in(ISSUE_SKILL.read_text(encoding="utf-8")), [])

        ledger = self.repo / "docs/mortise" / "issues.md"

        out = self.run_issue("add", self.write_json(base_payload(), "payload.json"))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "BUG-001")
        text = ledger.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("- 水位：BUG-001\n"))
        self.assertIn("## BUG-001 导出按钮在千行以上表格点击后无响应\n", text)
        self.assertIn("- 定级：次要\n", text)
        self.assertIn("- 类型：体验\n", text)
        self.assertIn("- 位置：\n  - web/src/export.ts:88\n", text)
        self.assertIn("- 现象与机制：\n  1. 点导出无任何反馈\n  2. 同步序列化阻塞主线程\n", text)
        self.assertIn("- 核验：", text)

        # Deleting BUG-001 keeps the watermark: the next add assigns BUG-002,
        # never reusing the removed number.
        out = self.run_issue("resolve", "BUG-001")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "removed BUG-001")
        text = ledger.read_text(encoding="utf-8")
        self.assertNotIn("## BUG-001", text)
        self.assertTrue(text.startswith("- 水位：BUG-001\n"))

        out = self.run_issue("add", self.write_json(base_payload(), "payload2.json"))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "BUG-002")
        text = ledger.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("- 水位：BUG-002\n"))
        self.assertIn("## BUG-002", text)

        # Sequential numbering keeps rising past the retained high-water mark.
        out = self.run_issue("add", self.write_json(base_payload(), "payload3.json"))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "BUG-003")

        before = ledger.read_bytes()

        # Validation rejections: exit 2, Chinese stderr, ledger untouched.
        missing = base_payload()
        del missing["核验"]
        newline = base_payload()
        newline["核验"] = "第一行\n第二行"
        dunhao = base_payload()
        dunhao["类型"] = ["体、验"]
        bad_grade = base_payload()
        bad_grade["定级"] = "致命"
        unknown = base_payload()
        unknown["额外字段"] = "x"
        empty_list = base_payload()
        empty_list["端"] = []
        cases = (
            ("missing", missing),
            ("newline", newline),
            ("dunhao", dunhao),
            ("grade", bad_grade),
            ("unknown", unknown),
            ("emptylist", empty_list),
        )
        for name, data in cases:
            out = self.run_issue("add", self.write_json(data, f"bad-{name}.json"))
            self.assertEqual(out.returncode, 2, out.stderr)
            self.assert_cjk_stderr(out)
            self.assertEqual(ledger.read_bytes(), before)

        # resolve failures.
        out = self.run_issue("resolve", "BUG-999")
        self.assertEqual(out.returncode, 2, out.stderr)
        self.assert_cjk_stderr(out)
        out = self.run_issue("resolve", "BUG-1")
        self.assertEqual(out.returncode, 2, out.stderr)
        self.assert_cjk_stderr(out)
        self.assertEqual(ledger.read_bytes(), before)

        # Missing payload file.
        out = self.run_issue("add", str(self.repo / "no-such.json"))
        self.assertEqual(out.returncode, 2, out.stderr)
        self.assert_cjk_stderr(out)

        # Legacy ledger without a watermark line: bootstrap from the max entry.
        ledger.unlink()
        ledger.write_text(
            "## BUG-005 旧条目\n\n- 定级：次要\n- 定级依据：历史遗留\n- 类型：缺陷\n"
            "- 端：后端\n- 位置：\n  - a.py:1\n- 现象与机制：\n  1. 步骤\n- 核验：a.py:1\n",
            encoding="utf-8",
        )
        out = self.run_issue("add", self.write_json(base_payload(), "payload4.json"))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "BUG-006")
        text = ledger.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("- 水位：BUG-006\n"))
        self.assertIn("## BUG-005", text)
        self.assertIn("## BUG-006", text)

    # ---------- board ----------

    def test_board_serves_apis_tolerates_malformed_entries_and_blocks_traversal(self):
        serve = load_serve()
        for path in BOARD_FILES:
            self.assertEqual(
                forbidden_tokens_in(path.read_text(encoding="utf-8")), [], str(path)
            )

        # Seed: one valid card (via the real script) and one malformed card.
        out = self.run_track("init", "2026-12-26_好卡需求")
        self.assertEqual(out.returncode, 0, out.stderr)
        good_folder, rid = out.stdout.strip().split("\t")
        self.run_track(rid, "梳理开始")
        (self.repo / "docs/mortise" / good_folder / "spec.md").write_text(
            "# S\n", encoding="utf-8"
        )
        self.run_track(rid, "设计定稿")
        (self.repo / "docs/mortise" / good_folder / "plan.md").write_text(
            "# P\n- [x] 完成\n- [ ] 待办\n", encoding="utf-8"
        )

        bad_folder = self.repo / "docs/mortise" / "2026-12-25_残卡夹"
        bad_folder.mkdir(parents=True)
        (bad_folder / "README.md").write_text(
            "# 2026-12-25_残卡夹\n\n- 类型：requirement\n- 状态：待梳理\n"
            "- 变更记录：\n  - 2026-12-25 00:00:00 建档\n",
            encoding="utf-8",
        )
        (self.repo / "docs/mortise" / "杂项.txt").write_text("not a folder\n", encoding="utf-8")

        # Seed issues: one valid entry via the real script, one malformed entry.
        out = self.run_issue("add", self.write_json(base_payload(), "payload.json"))
        self.assertEqual(out.returncode, 0, out.stderr)
        ledger = self.repo / "docs/mortise" / "issues.md"
        with ledger.open("a", encoding="utf-8") as fh:
            fh.write(
                "\n## BUG-002 残缺条目\n\n- 定级：致命\n- 定级依据：档外定级\n"
                "- 类型：缺陷\n- 端：后端\n- 核验：缺位置缺现象\n"
            )

        caps = serve.load_capabilities(serve.CAP_DIR)
        route_paths = sorted({r["path"] for c in caps for r in c["routes"]})
        self.assertEqual(
            route_paths,
            sorted(
                [
                    "/requirements/",
                    "/api/requirements.json",
                    "/docs/mortise/",
                    "/issues/",
                    "/api/issues.json",
                ]
            ),
        )
        handler = serve.make_handler(caps)
        handler.log_message = lambda self, fmt, *args: None  # keep test output clean
        srv = serve.pick_server("127.0.0.1", random.randint(20000, 45000), handler)
        self.addCleanup(srv.server_close)
        thread = threading.Thread(
            target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
        )
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(srv.shutdown)
        port = srv.server_address[1]

        def get(path):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            try:
                conn.request("GET", path)
                res = conn.getresponse()
                return res.status, res.headers.get_content_type(), res.read()
            finally:
                conn.close()

        # Entry page tabs and capability pages.
        status, ctype, body = get("/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", ctype)
        self.assertIn("需求看板".encode("utf-8"), body)
        self.assertIn("问题看板".encode("utf-8"), body)
        status, ctype, body = get("/requirements/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", ctype)
        self.assertIn("需求看板".encode("utf-8"), body)
        status, ctype, body = get("/issues/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", ctype)
        self.assertIn("问题看板".encode("utf-8"), body)

        # Requirements API: malformed card and stray file silently skipped.
        status, ctype, body = get("/api/requirements.json")
        self.assertEqual(status, 200)
        self.assertEqual(ctype, "application/json")
        payload = json.loads(body.decode("utf-8"))
        rows = payload["requirements"]
        self.assertEqual([r["folder"] for r in rows], [good_folder])
        self.assertEqual(rows[0]["status"], "待排计划")
        self.assertEqual(rows[0]["priority"], "P2")
        self.assertEqual(rows[0]["id"], rid)
        self.assertIn("spec.md", rows[0]["artifacts"])
        self.assertEqual((rows[0]["checked"], rows[0]["total"]), (1, 2))

        # Issues API: malformed entry silently skipped.
        status, ctype, body = get("/api/issues.json")
        self.assertEqual(status, 200)
        self.assertEqual(ctype, "application/json")
        issues = json.loads(body.decode("utf-8"))["issues"]
        self.assertEqual([i["num"] for i in issues], ["BUG-001"])
        self.assertEqual(issues[0]["grade"], "次要")
        self.assertEqual(issues[0]["locations"], ["web/src/export.ts:88"])

        # Static passthrough inside the whitelist.
        quoted = urllib.parse.quote(good_folder)
        status, _ctype, body = get(f"/docs/mortise/{quoted}/README.md")
        self.assertEqual(status, 200)
        self.assertIn("好卡需求", body.decode("utf-8"))

        # Traversal (raw and percent-encoded) and unregistered paths: 404.
        for path in (
            "/docs/mortise/../../etc/passwd",
            "/docs/mortise/%2e%2e/secret",
            "/docs/mortise/",
            "/secret",
            "/api/nope.json",
            "/requirements/../../../etc/passwd",
            "/issues/../../etc/passwd",
        ):
            status, _ctype, _body = get(path)
            self.assertEqual(status, 404, path)

        # HEAD works too.
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        try:
            conn.request("HEAD", "/")
            res = conn.getresponse()
            res.read()
            self.assertEqual(res.status, 200)
        finally:
            conn.close()

    def test_board_increments_port_when_default_port_is_occupied(self):
        serve = load_serve()
        self.assertEqual(serve.DEFAULT_HOST, "127.0.0.1")
        self.assertEqual(serve.DEFAULT_PORT, 28079)
        self.assertEqual(serve.MAX_PORT_TRIES, 100)
        help_proc = subprocess.run(
            [sys.executable, str(MORTISE_ROOT / "src/skills/viewing-ledger-board/board/serve.py"), "--help"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(help_proc.returncode, 0, help_proc.stderr)
        self.assertIn("--host", help_proc.stdout)
        self.assertIn("127.0.0.1", help_proc.stdout)

        caps = serve.load_capabilities(serve.CAP_DIR)
        handler = serve.make_handler(caps)
        handler.log_message = lambda self, fmt, *args: None

        blocker = socket.socket()
        blocker.bind(("127.0.0.1", 0))
        port = blocker.getsockname()[1]
        blocker.listen(1)
        self.addCleanup(blocker.close)
        # 显式连占两个相邻端口：起始候选与它的下一个都被占死。
        blocker2 = socket.socket()
        blocker2.bind(("127.0.0.1", port + 1))
        blocker2.listen(1)
        self.addCleanup(blocker2.close)

        # 前两个候选端口 busy -> server 落到第三个端口。
        srv = serve.pick_server("127.0.0.1", port, handler)
        self.addCleanup(srv.server_close)
        self.assertEqual(srv.server_address[1], port + 2)

        # With both candidate ports busy, pick_server must give up loudly.
        original_tries = serve.MAX_PORT_TRIES
        serve.MAX_PORT_TRIES = 2
        try:
            with self.assertRaises(SystemExit) as ctx:
                serve.pick_server("127.0.0.1", port, handler)
            self.assertIn("均不可用", str(ctx.exception))
        finally:
            serve.MAX_PORT_TRIES = original_tries

    def test_viewing_ledger_board_skill_documents_usage(self):
        skill_md = MORTISE_ROOT / "src/skills/viewing-ledger-board/SKILL.md"
        text = skill_md.read_text(encoding="utf-8")
        self.assertIn("name: viewing-ledger-board", text)
        self.assertIn("description: 何时使用：", text)
        for needle in (
            "python3 <本技能目录>/board/serve.py",
            "28079",
            "127.0.0.1",
            "--host 0.0.0.0",
            "docs/mortise/",
        ):
            self.assertIn(needle, text, needle)

    def test_board_server_leaves_no_bytecode_cache(self):
        src_board = MORTISE_ROOT / "src/skills/viewing-ledger-board/board"
        env = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            tmp_board = tmp / "board"
            shutil.copytree(
                src_board,
                tmp_board,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )
            repo = tmp / "repo"
            repo.mkdir()
            serve_py = tmp_board / "serve.py"

            # 1) 真实脚本运行态：在临时仓库起服务触发 load_capabilities，停服后整棵 board/ 无缓存。
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(("127.0.0.1", 0))
                free_port = s.getsockname()[1]
            with subprocess.Popen(
                [sys.executable, str(serve_py), "--port", str(free_port)],
                cwd=repo,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            ) as proc:
                try:
                    ready_line = ""
                    for _ in range(20):
                        line = proc.stdout.readline()
                        if line:
                            ready_line += line
                            if f"127.0.0.1:{free_port}" in line:
                                break
                    self.assertIn(f"127.0.0.1:{free_port}", ready_line)
                finally:
                    proc.terminate()
                    try:
                        proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait(timeout=5)
            self.assertEqual(list(tmp_board.rglob("__pycache__")), [])

            # 2) 模块方式导入并调用 load_capabilities：sys.dont_write_bytecode 阻止 capabilities/ 落缓存。
            code = (
                "import importlib.util\n"
                f"spec = importlib.util.spec_from_file_location('s', {str(serve_py)!r})\n"
                "m = importlib.util.module_from_spec(spec)\n"
                "spec.loader.exec_module(m)\n"
                "caps = m.load_capabilities(m.CAP_DIR)\n"
                "assert len(caps) == 2, caps\n"
            )
            imp = subprocess.run(
                [sys.executable, "-c", code],
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(imp.returncode, 0, imp.stderr)
            self.assertEqual(list((tmp_board / "capabilities").rglob("__pycache__")), [])


if __name__ == "__main__":
    unittest.main()
