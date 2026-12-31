"""Skill path wording tests: the plugin-root concept is gone across ``src/``
and generated ``seats/``.

Skill docs and the charter template must carry no legacy plugin-root/package
wording; bundled script paths use only ``<本技能目录>`` or
``<技能名 技能目录>`` (pointing at a real skill directory in ``src/skills/``).
"""

import re
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

MORTISE_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = MORTISE_ROOT / "src"

from test_isolation_and_harnesses import iter_text_files

LEGACY_WORDS = ("插件根", "插件路径", "插件包", "插件目录", "（插件 `", "(插件 `")

# 占位路径引用：`<本技能目录>/xxx` 或 `<技能名 技能目录>/xxx`。路径段不含反引号、
# 空白与常见标点（中英文逗号句号等）——否则会贪婪吞进后续中文说明造成假红。
PLACEHOLDER_PATH_RE = re.compile(
    r"<(?:本|[a-z][a-z0-9-]* )技能目录>/[^`\s，。、；：！？（）「」『』【】…—,;()!?]*"
)
# 调用语境：行内含调用动词，或是表格行（命令表里的调用一律要求解释器前缀）。
INVOCATION_VERB_RE = re.compile(r"运行|跑|执行")
# 合规形态：占位路径紧随 `bash ` 或 `python3 `（行内代码），允许中间夹 flag（与
# test_isolation 的 _PREFIXED_CMD_RE 口径一致，如 `bash -n <本技能目录>/…`）。
INTERPRETER_PREFIX_RE = re.compile(r"`(?:bash|python3)(?: -\S+)* $")


def _iter_visible_md_lines(path: Path):
    """逐行产出 (行号, 行文本, 是否在 ``` 围栏内)。围栏按行首 ``` 翻转。"""
    fence = False
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        yield lineno, line, fence


def _skill_md_files():
    for path in sorted((SRC_ROOT / "skills").rglob("*.md")):
        skill_dir = next(
            (p for p in path.parents if p.parent.name == "skills"), None
        )
        if skill_dir is None:
            # 技能根直下的散落 md（不属于任何技能）不扫，也不许让它崩掉测试。
            continue
        yield path, skill_dir


class SkillWordingTests(unittest.TestCase):
    def test_skill_sources_have_no_plugin_root_wording(self):
        roots = [SRC_ROOT, MORTISE_ROOT / "seats"]
        for root in roots:
            self.assertTrue(root.is_dir(), f"{root} 不存在——先运行 scripts/build.py")
        hits = [
            p.relative_to(MORTISE_ROOT).as_posix()
            for root in roots
            for p in iter_text_files(root)
            if any(w in p.read_text(encoding="utf-8") for w in LEGACY_WORDS)
        ]
        self.assertEqual(hits, [])

    def test_coordinator_docs_point_at_skill_directories(self):
        ops = (SRC_ROOT / "skills/orchestrating-plans/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("<本技能目录>/scripts/task-brief", ops)
        self.assertIn("<本技能目录>/scripts/review-package", ops)
        self.assertIn("<本技能目录>/scripts/worktree-open", ops)
        self.assertIn("<本技能目录>/scripts/worktree-close", ops)
        self.assertIn("<tracking-requirements 技能目录>/scripts/requirement-track", ops)
        self.assertIn("<tracking-issues 技能目录>/scripts/issue-track", ops)
        self.assertNotIn("…/scripts/", ops)
        self.assertIn(
            "<tracking-requirements 技能目录>/scripts/requirement-track",
            (SRC_ROOT / "skills/finishing-a-development-branch/SKILL.md").read_text(encoding="utf-8"),
        )
        # brainstorming 已迁出为 analyst 包的 clarifying-requirements：不再点名
        # 统筹官侧记账技能（R6），改为校验它指向 architect 的盲审规程。
        self.assertIn(
            "reviewing-specs",
            (SRC_ROOT / "skills/clarifying-requirements/SKILL.md").read_text(encoding="utf-8"),
        )
        refs = SRC_ROOT / "skills/orchestrating-plans/references"
        self.assertIn(
            "<tracking-issues 技能目录>/scripts/issue-track",
            (refs / "final-review.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "<本技能目录>/scripts/review-package",
            (refs / "fix-loop.md").read_text(encoding="utf-8"),
        )
        req = (SRC_ROOT / "skills/tracking-requirements/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("bash <本技能目录>/scripts/requirement-track", req)
        self.assertNotIn("bash scripts/requirement-track", req)
        self.assertIn("<viewing-ledger-board 技能目录>/board/serve.py", req)
        iss = (SRC_ROOT / "skills/tracking-issues/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("<viewing-ledger-board 技能目录>/board/serve.py", iss)
        board = (SRC_ROOT / "skills/viewing-ledger-board/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("python3 <本技能目录>/board/serve.py", board)

    def test_skill_docs_use_only_the_path_placeholders(self):
        real_skills = {p.name for p in (SRC_ROOT / "skills").iterdir() if p.is_dir()}
        bad = []
        for path in iter_text_files(SRC_ROOT):
            text = path.read_text(encoding="utf-8")
            for token in re.findall(
                r"<[^<>\n]{0,40}(?:目录|root|插件根|插件路径)>|<[^<>\n]*技能目录[^<>\n]*>",
                text,
                flags=re.IGNORECASE,
            ):
                if token in ("<本技能目录>", "<X 技能目录>"):
                    continue
                m = re.fullmatch(r"<([a-z][a-z0-9-]*) 技能目录>", token)
                if m and m.group(1) in real_skills:
                    continue
                bad.append(f"{path.relative_to(MORTISE_ROOT).as_posix()}: {token}")
        self.assertEqual(bad, [])

    def test_charter_template_has_no_plugin_wording(self):
        text = (SRC_ROOT / "harness/using-mortise.md.tmpl").read_text(encoding="utf-8")
        self.assertNotIn("插件", text)
        self.assertIn("岗位包的物理文件边界", text)

    def test_charter_template_carries_dispatch_routing_contract(self):
        """章程模板按 spec 落「向其他岗位派活」契约词（R-2 测试同步 needles：
        「绝不向名字不带标识」「先问业主」「worker-start」「回统筹官一律用」
        「里写着「你是**」），并消费两个寻址变量、带危险信号两行。

        此处锁模板源；seats/ 与 src/ 的逐字节同步由 build --check 证明。
        """
        text = (SRC_ROOT / "harness/using-mortise.md.tmpl").read_text(encoding="utf-8")
        self.assertIn("## 向其他岗位派活", text)
        self.assertIn("绝不向名字不带标识", text)
        self.assertIn("先问业主", text)
        self.assertIn("orchestration worker-start", text)
        self.assertIn("回统筹官一律用", text)
        self.assertIn("里写着「你是**", text)
        self.assertIn("{{ROLE_BOT_NAME}}", text)
        self.assertIn("{{ALL_BOT_NAMES}}", text)
        self.assertIn("「同名不问」", text)
        self.assertIn("「三步没走完不算找不到」", text)

    def test_inline_script_invocations_carry_interpreter_prefix(self):
        """围栏外的脚本调用必须带 bash/python3 前缀。

        只扫 src/（seats/ 由 build --check 证明与 src/ 逐字节同步）。含调用动词
        （运行/跑/执行）的行与表格行视为调用语境，语境里每个占位路径都必须紧跟
        `bash ` 或 `python3 `；不含动词的行（如「入口是 `<…serve.py>`」）是提及
        语境，不要求前缀。
        """
        guarded = 0
        bad = []
        for path, _skill_dir in _skill_md_files():
            rel = path.relative_to(MORTISE_ROOT).as_posix()
            for lineno, line, fence in _iter_visible_md_lines(path):
                if fence:
                    continue
                matches = list(PLACEHOLDER_PATH_RE.finditer(line))
                if not matches:
                    continue
                if not (INVOCATION_VERB_RE.search(line) or line.lstrip().startswith("|")):
                    continue
                for m in matches:
                    guarded += 1
                    if not INTERPRETER_PREFIX_RE.search(line[: m.start()]):
                        bad.append(f"{rel}:{lineno} 调用缺解释器前缀: {m.group(0)}")
        self.assertEqual(bad, [])
        self.assertGreaterEqual(
            guarded, 20, f"调用语境扫描仅命中 {guarded} 处——占位路径正则或文档布局变了"
        )

    def test_placeholder_paths_resolve_to_real_files(self):
        """每个 `<…技能目录>/路径` 都必须解析到真实存在的文件或目录。

        `<本技能目录>` 解析到所在技能目录；`<技能名 技能目录>` 解析到
        src/skills/<技能名>/。只扫 src/，理由同上。
        """
        checked = 0
        bad = []
        for path, skill_dir in _skill_md_files():
            rel = path.relative_to(MORTISE_ROOT).as_posix()
            for lineno, line, _fence in _iter_visible_md_lines(path):
                for m in PLACEHOLDER_PATH_RE.finditer(line):
                    token = m.group(0)
                    owner = skill_dir
                    if not token.startswith("<本"):
                        name = token[1:].split(" ", 1)[0]
                        owner = SRC_ROOT / "skills" / name
                    target = token.split(">/", 1)[1]
                    if not target:
                        continue
                    checked += 1
                    if not owner.is_dir():
                        bad.append(f"{rel}:{lineno} 技能目录不存在: {token}")
                    elif not (owner / target).exists():
                        bad.append(f"{rel}:{lineno} 占位路径解析不到真实文件: {token}")
        self.assertEqual(bad, [])
        self.assertGreaterEqual(
            checked, 20, f"占位路径扫描仅命中 {checked} 处——正则或文档布局变了"
        )


if __name__ == "__main__":
    unittest.main()
