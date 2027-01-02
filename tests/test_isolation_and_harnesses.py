"""Integration tests: physical isolation, seven purification redlines,
and the Orca seat-package contract on the REAL compiled mortise/ tree.

Unlike the fixture suites, this suite exercises the actual build products:
``mortise/seats/orca/<id>/`` (.agents/skills/ only). It therefore fails
until ``python3 scripts/build.py`` has run; ``tests/run-all.sh`` wires
build --check -> python suite -> bash suite.
"""

import importlib.util
import re
import stat
import subprocess
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

from _shared import ROLE_IDS

MORTISE_ROOT = Path(__file__).resolve().parents[1]

_spec = importlib.util.spec_from_file_location(
    "mortise_build_integration", MORTISE_ROOT / "scripts" / "build.py"
)
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)

ROLE_ZH_NAMES = {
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

# spec.md section 6.1 role matrix, exact-equality: each
# seats/orca/<id>/.agents/skills/ directory set must match this and nothing
# else (using-mortise is rendered by the builder;
# verification-before-completion ships to every role).
EXPECTED_SKILLS = {
    "coordinator": frozenset(
        {
            "using-mortise",
            "verification-before-completion",
            "tracking-requirements",
            "tracking-issues",
            "orchestrating-plans",
            "finishing-a-development-branch",
            "viewing-ledger-board",
            "excalidraw-canvas",
        }
    ),
    "analyst": frozenset(
        {
            "using-mortise",
            "verification-before-completion",
            "clarifying-requirements",
            "analyzing-requirements",
            "excalidraw-canvas",
        }
    ),
    "architect": frozenset(
        {
            "using-mortise",
            "verification-before-completion",
            "reviewing-specs",
            "writing-plans",
            "excalidraw-canvas",
        }
    ),
    "developer": frozenset(
        {
            "using-mortise",
            "verification-before-completion",
            "executing-tasks",
            "test-driven-development",
            "receiving-code-review",
        }
    ),
    "debugger": frozenset(
        {
            "using-mortise",
            "verification-before-completion",
            "systematic-debugging",
            "test-driven-development",
            "receiving-code-review",
        }
    ),
    "reviewer": frozenset(
        {"using-mortise", "verification-before-completion", "reviewing-changes"}
    ),
    "auditor": frozenset(
        {"using-mortise", "verification-before-completion", "auditing-changes"}
    ),
    "skill-writer": frozenset(
        {
            "using-mortise",
            "verification-before-completion",
            "writing-skills",
            "receiving-code-review",
        }
    ),
    "ux-designer": frozenset(
        {
            "using-mortise",
            "verification-before-completion",
            "designing-ux",
            "reviewing-ux",
            "excalidraw-canvas",
        }
    ),
}

# Seven content redlines (spec section 7.6, verbatim words).
# R1-R4 and R5 sweep every text file under mortise/src/ and mortise/seats/;
# R4b (the bare worktree rule words) and R6 (upstream-identity branch words)
# apply ONLY to the eight non-coordinator seat packages — the coordinator
# seat and the coordinator-only src skills legitimately carry those words.
REDLINE_GROUPS = (
    (
        "R1 零飞书残留",
        ("lark-cli", "飞书", "document-carriers", "tick_feishu"),
        None,
    ),
    (
        "R2 零子代理干预",
        (
            "<SUBAGENT-STOP>",
            "Subagent (",
            "spawn_agent",
            "wait_agent",
            "followup_task",
            "invoke_subagent",
            "pi-subagents",
            "并行派发子代理",
            "你不派发子代理",
        ),
        None,
    ),
    (
        "R3 零模型干预",
        (
            "最强模型",
            "标准档模型",
            "便宜模型",
            "中档模型",
            "高一档模型",
            "显式指定模型",
        ),
        None,
    ),
    (
        "R4 零宿主 Worktree 工具词",
        ("using-git-worktrees", "EnterWorktree", "WorktreeCreate", ".worktrees"),
        None,
    ),
    (
        "R4b 零 Worktree 规则（仅非 coordinator 的 8 个岗位包）",
        ("worktree", "Worktree"),
        frozenset(ROLE_IDS) - {"coordinator"},
    ),
    (
        "R5 零可视化伴侣服务残留",
        (
            "visual-companion",
            "server.cjs",
            "start-server.sh",
            ".mortise/brainstorm",
        ),
        None,
    ),
    (
        "R6 零上行身份条件分支（仅非 coordinator 的 8 个岗位包）",
        (
            "coordinator",
            "协调者",
            "统筹官",
            "requirement-track",
            "issue-track",
            "docs/mortise/",
            "viewing-ledger-board",
            "tracking-requirements",
            "tracking-issues",
            "orchestrating-plans",
            "brainstorming",
            "finishing-a-development-branch",
        ),
        frozenset(ROLE_IDS) - {"coordinator"},
    ),
)

# R6 豁免（需求 20261231115020）：非统筹官岗位包的渲染章程带「向其他岗位派活」
# 节，渲染名单含 `Mortise·统筹官` 一行，整份章程文件豁免 R6；
# R1–R5 仍直接覆盖 seats 下的渲染章程；平台词扫描只扫 src/，
# 渲染产物经 scripts/build.py --check 逐字节同步，等价覆盖。
R6_EXEMPT_CHARTERS = frozenset(
    f"seats/orca/{rid}/.agents/skills/using-mortise/SKILL.md"
    for rid in frozenset(ROLE_IDS) - {"coordinator"}
)

# 平台词守卫的禁扫场景名按 src/scenarios/* 真实目录名动态生成
# （需求 20261231121304 修订轮 2，spec 决议 8）：新增场景目录即自动纳入
# 守卫，共享区 src/skills、src/harness 不得出现任何场景名。
SCENARIO_NAMES = sorted(
    p.name for p in (MORTISE_ROOT / "src/scenarios").iterdir() if p.is_dir()
)

# Text files by extension for the redline sweep; everything else (e.g. .png)
# is binary and skipped. Extensionless shell scripts count as text.
TEXT_EXTENSIONS = {
    ".md",
    ".py",
    ".sh",
    ".bash",
    ".json",
    ".ts",
    ".js",
    ".cjs",
    ".mjs",
    ".yaml",
    ".yml",
    ".toml",
    ".xml",
    ".css",
    ".ps1",
    ".tmpl",
    ".svg",
    ".dot",
    ".html",
    ".txt",
    ".cmd",
}

# 围栏边界：行首 ```，语言取首个非空白 token；允许多词注解尾串（如 ```bash (示例)），
# 否则注解围栏会漏出围栏态、围栏内检查整体失明。
FENCE_RE = re.compile(r"^\s*```(\S*)(?:\s.*)?\s*$")
BASH_FENCE_LANGS = ("bash", "sh", "shell")


def iter_text_files(base: Path):
    """Yield every text file under base, skipping binaries and __pycache__."""
    for path in sorted(base.rglob("*")):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts or path.suffix.lower() == ".pyc":
            continue
        if path.suffix.lower() in TEXT_EXTENSIONS or path.suffix == "":
            yield path


def bundled_skill_scripts() -> dict[str, Path]:
    """Map bundled executable script basenames (scripts/* and board/serve.py) to source."""
    out: dict[str, Path] = {}
    scripts_root = MORTISE_ROOT / "src" / "skills"
    for pattern in ("*/scripts/*", "*/board/serve.py"):
        for script in sorted(scripts_root.glob(pattern)):
            if script.is_file():
                out[script.name] = script
    return out


_CMD_SPLIT_RE = re.compile(r"\s*(?:&&|\|\||;|\|)\s*")
_PREFIXED_CMD_RE = r"^(?:[A-Za-z_][A-Za-z0-9_]*=\S+\s+)*(?:bash|python3)\s+(?:-\S+\s+)*\S*"


def bash_fence_script_prefix_violations(md_path: Path, bundled: dict[str, Path]) -> list[str]:
    """Inside ```bash fences, calls of bundled scripts must carry an explicit
    `bash ` or `python3 ` interpreter prefix (never rely on exec bits,
    unpacking archives strips them)."""
    violations: list[str] = []
    in_fence = False
    lang = ""
    for lineno, line in enumerate(
        md_path.read_text(encoding="utf-8", errors="replace").split("\n"), 1
    ):
        m = FENCE_RE.match(line)
        if m:
            in_fence = not in_fence
            lang = m.group(1) if in_fence else ""
            continue
        if not in_fence or lang not in BASH_FENCE_LANGS:
            continue
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        for segment in _CMD_SPLIT_RE.split(stripped):
            seg = segment.strip()
            for name in bundled:
                if name not in seg:
                    continue
                if not re.search(_PREFIXED_CMD_RE + re.escape(name), seg):
                    violations.append(
                        f"{md_path.relative_to(MORTISE_ROOT)}:{lineno}: "
                        f"bash 围栏内对随附脚本 {name} 的调用缺少 bash/python3 前缀"
                    )
    return violations


def redline_hits(rel: str, text: str) -> list[str]:
    """逐组逐词扫一份文本的内容红线命中；R4b 组大小写不敏感
    （BUG-005 销账），其余组字节精确；only_roles 作用域与 R6 豁免
    语义不变。返回与旧内联扫描相同的违规消息格式。"""
    hits: list[str] = []
    for label, words, only_roles in REDLINE_GROUPS:
        if only_roles is not None:
            m = re.match(r"seats/orca/([^/]+)/", rel)
            if m is None or m.group(1) not in only_roles:
                continue
            if label.startswith("R6") and rel in R6_EXEMPT_CHARTERS:
                continue
        case_insensitive = label.startswith("R4b")
        for word in words:
            hit = word.lower() in text.lower() if case_insensitive else word in text
            if hit:
                hits.append(f"[{label}] {rel}: 命中 {word!r}")
    return hits


def files_under(base: Path) -> dict[str, bytes]:
    return {
        p.relative_to(base).as_posix(): p.read_bytes()
        for p in sorted(base.rglob("*"))
        if p.is_file() and "__pycache__" not in p.parts
    }


def in_outer_repo() -> bool:
    """本仓是外层仓的普通子目录时为 True；自身就是版本库根（独立发布仓）
    或不在任何版本库内（纯导出副本）时为 False。外层仓专属守卫只在 True 时生效。"""
    proc = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=MORTISE_ROOT, capture_output=True, text=True,
    )
    return proc.returncode == 0 and Path(proc.stdout.strip()).resolve() != MORTISE_ROOT


class IsolationAndHarnessIntegrationTests(unittest.TestCase):
    def test_root_anti_goals_and_outer_marketplace_untouched(self):
        outer = in_outer_repo()
        if outer:
            # 外层仓子目录形态：严禁在本目录内嵌套独立 .git（独立发布仓自身带 .git，跳过）
            self.assertFalse((MORTISE_ROOT / ".git").exists())
        for name in ("plugin.json", "package.json", "hooks", "skills", "board",
                     "roles", ".claude-plugin", ".agents"):
            self.assertFalse((MORTISE_ROOT / name).exists(), f"mortise/ 根下不得存在 {name}")
        for rel in ("src/board", "src/project.json", "src/assets", "src/harness/hooks", "src/harness/pi"):
            self.assertFalse((MORTISE_ROOT / rel).exists(), f"{rel} 是插件外壳，应已删除")
        if outer:
            # 外层仓的市场索引不得再收录本仓（仅在外层仓形态下可检）
            outer_marketplace = MORTISE_ROOT.parent / ".claude-plugin" / "marketplace.json"
            self.assertNotIn("mortise", outer_marketplace.read_text(encoding="utf-8").lower())
        for pat in ("__pycache__/", "*.pyc", ".mortise-build-*"):
            self.assertIn(pat, (MORTISE_ROOT / ".gitignore").read_text(encoding="utf-8"))
        for d in [MORTISE_ROOT / "seats", *[p for p in (MORTISE_ROOT / "seats").rglob("*") if p.is_dir()]]:
            self.assertEqual(stat.S_IMODE(d.stat().st_mode), 0o755, str(d))
        self.assertIn("一席一角", (MORTISE_ROOT / "README.md").read_text(encoding="utf-8"))

    def test_build_check_passes_with_zero_drift(self):
        """`python3 scripts/build.py --check` re-renders in memory and must
        find zero drift, zero missing and zero stray files."""
        proc = subprocess.run(
            [sys.executable, str(MORTISE_ROOT / "scripts" / "build.py"), "--check"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f"build --check 报告漂移/缺失/多余：\n{proc.stdout}\n{proc.stderr}",
        )

    def test_each_seat_contains_exact_authorized_skills(self):
        seats = MORTISE_ROOT / "seats/orca"
        self.assertEqual(sorted(p.name for p in seats.iterdir() if p.is_dir()), sorted(ROLE_IDS))
        for rid in ROLE_IDS:
            self.assertFalse((seats / rid / "SOUL.md").exists(), rid)
            actual = {d.name for d in (seats / rid / ".agents/skills").iterdir() if d.is_dir()}
            self.assertEqual(actual, EXPECTED_SKILLS[rid], rid)

    def test_seat_skills_are_byte_identical_to_sources(self):
        src_skills = MORTISE_ROOT / "src/skills"
        rendered = build.render_expected_tree(MORTISE_ROOT)
        roster_key = "seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md"
        scene_skills = MORTISE_ROOT / "src/scenarios/orca/skills"
        for rid in ROLE_IDS:
            seat_skills = MORTISE_ROOT / "seats/orca" / rid / ".agents/skills"
            for skill in sorted(seat_skills.iterdir()):
                if skill.name == "using-mortise":
                    continue
                expected = files_under(src_skills / skill.name)
                if rid == "coordinator" and skill.name == "orchestrating-plans":
                    expected["references/role-roster.md"] = rendered[roster_key]
                # 场景叠加：任意岗位、任意技能，只要 orca 场景地盘存在同名技能
                # 目录，即按相对路径并入期望树（与构建器的叠加规则一致）。
                scene_dir = scene_skills / skill.name
                if scene_dir.is_dir():
                    for p in sorted(scene_dir.rglob("*")):
                        if p.is_file() and "__pycache__" not in p.parts:
                            expected[p.relative_to(scene_dir).as_posix()] = (
                                p.read_bytes()
                            )
                self.assertEqual(files_under(skill), expected, f"{rid}/{skill.name}")
        for script in sorted(src_skills.glob("*/scripts/*")):
            if not script.is_file():
                continue
            for rid in ROLE_IDS:
                if script.parent.parent.name in EXPECTED_SKILLS[rid]:
                    self.assertTrue(
                        (MORTISE_ROOT / "seats/orca" / rid / ".agents/skills" / script.parent.parent.name
                         / "scripts" / script.name).is_file(),
                        f"{rid} 缺脚本 {script.name}",
                    )
        self.assertTrue(
            (MORTISE_ROOT / "seats/orca/coordinator/.agents/skills/viewing-ledger-board/board/serve.py").is_file(),
            "coordinator 缺看板脚本 serve.py",
        )

    def test_harness_holds_only_the_opening_skill_template(self):
        names = sorted(p.name for p in (MORTISE_ROOT / "src/harness").iterdir())
        self.assertEqual(names, ["using-mortise.md.tmpl"])

    def test_coordinator_roster_lists_exactly_eight_specialist_roles(self):
        """The rendered roster lists exactly the eight specialist roles and
        never the roster owner itself."""
        roster = (
            MORTISE_ROOT
            / "seats"
            / "orca"
            / "coordinator"
            / ".agents"
            / "skills"
            / "orchestrating-plans"
            / "references"
            / "role-roster.md"
        )
        self.assertTrue(roster.is_file(), "角色花名册尚未生成——先运行 scripts/build.py")
        text = roster.read_text(encoding="utf-8")
        headings = re.findall(r"^## (.+)$", text, flags=re.MULTILINE)
        self.assertEqual(headings, [ROLE_ZH_NAMES[r] for r in ROLE_IDS if r != "coordinator"])
        self.assertIn("- Bot 名：Mortise·架构师（派活时按这个名字找；寻路规则见 using-mortise 技能「向其他岗位派活」一节）", text)
        self.assertIn("## 需求梳理师", text)
        self.assertIn("- Bot 名：Mortise·需求梳理师（派活时按这个名字找；寻路规则见 using-mortise 技能「向其他岗位派活」一节）", text)
        self.assertIn("## UX 设计师", text)
        self.assertIn("- Bot 名：Mortise·UX 设计师（派活时按这个名字找；寻路规则见 using-mortise 技能「向其他岗位派活」一节）", text)
        self.assertNotIn("统筹官", text)
        self.assertNotIn("mortise-", text)
        self.assertNotIn("版本库规矩", text)

    def test_seven_purification_redlines_across_all_src_and_built_roles(self):
        """Zero redline-word hits across every text file under mortise/src/
        and mortise/seats/ (R4b and R6 restricted to the eight non-coordinator
        seat packages), plus explicit bash/python3 prefixes on bundled-script
        call examples inside skill docs."""
        bundled = bundled_skill_scripts()
        self.assertTrue(bundled, "src/skills/*/scripts/ 下应有随附脚本")
        violations: list[str] = []

        scan_roots = [MORTISE_ROOT / "src", MORTISE_ROOT / "seats"]
        for root in scan_roots:
            self.assertTrue(root.is_dir(), f"{root} 不存在")
            for path in iter_text_files(root):
                rel = path.relative_to(MORTISE_ROOT).as_posix()
                text = path.read_text(encoding="utf-8", errors="replace")
                violations.extend(redline_hits(rel, text))
                if path.suffix == ".md":
                    violations.extend(bash_fence_script_prefix_violations(path, bundled))

        self.assertEqual(violations, [], "七条内容红线扫描命中：\n" + "\n".join(violations))

    def test_redline_hits_r4b_matches_case_insensitively(self):
        """BUG-005 销账：R4b 组大小写不敏感——混合大小写 WorkTree 与小写
        worktree 都要命中（仅非 coordinator 的 8 个岗位包作用域）。"""
        hits = redline_hits("seats/orca/analyst/x.md", "混合形态 WorkTree 出现")
        self.assertTrue(any(h.startswith("[R4b") for h in hits), hits)
        hits = redline_hits("seats/orca/analyst/x.md", "宿主的 worktree 词也命中")
        self.assertTrue(any(h.startswith("[R4b") for h in hits), hits)

    def test_redline_hits_r4b_scope_still_excludes_coordinator(self):
        """R4b 作用域不变：coordinator 岗位包文本对 worktree/WorkTree 无 R4b 命中。"""
        hits = redline_hits("seats/orca/coordinator/x.md", "worktree WorkTree")
        self.assertFalse(any(h.startswith("[R4b") for h in hits), hits)

    def test_redline_hits_scope_none_groups_stay_byte_exact(self):
        """scope-None 组仍字节精确：小写 orca 不属任何红线组、不命中；
        R4 词表不因大小写放松（小写变体不命中，原词才命中）。"""
        self.assertEqual(redline_hits("seats/orca/analyst/x.md", "orca 岗位包"), [])
        self.assertEqual(redline_hits("src/skills/foo/SKILL.md", "enterworktree"), [])
        self.assertEqual(
            redline_hits("src/skills/foo/SKILL.md", "EnterWorktree"),
            ["[R4 零宿主 Worktree 工具词] src/skills/foo/SKILL.md: 命中 'EnterWorktree'"],
        )

    def test_redline_hits_r6_charter_exemption_unchanged(self):
        """R6 豁免语义不变：章程路径对 R6 跳过；同词在普通路径仍命中。"""
        hits = redline_hits(
            "seats/orca/analyst/.agents/skills/using-mortise/SKILL.md",
            "统筹官 tracking-issues",
        )
        self.assertFalse(any(h.startswith("[R6") for h in hits), hits)
        hits = redline_hits("seats/orca/analyst/notes.md", "统筹官 tracking-issues")
        self.assertEqual(len([h for h in hits if h.startswith("[R6")]), 2, hits)

    def test_skills_carry_no_platform_specific_wording(self):
        """Anti-goal #5: 平台/场景专有词永不进入 src/skills/ 与 src/harness/
        ——禁扫场景名按 src/scenarios/* 目录名动态生成（spec 决议 8）。"""
        self.assertTrue(SCENARIO_NAMES, "src/scenarios 下应有场景目录")
        self.assertEqual(SCENARIO_NAMES, ["orca", "standalone"])
        violations: list[str] = []
        for path in iter_text_files(MORTISE_ROOT / "src/skills"):
            rel = path.relative_to(MORTISE_ROOT).as_posix()
            text = path.read_text(encoding="utf-8", errors="replace")
            for name in SCENARIO_NAMES:
                if re.search(rf"\b{re.escape(name)}\b", text, flags=re.IGNORECASE):
                    violations.append(f"{rel}: 命中场景名 {name}")
            for token in ("关联项目", "SOUL.md", "岗位包", "seats/orca"):
                if token in text:
                    violations.append(f"{rel}: 命中平台专有词 {token!r}")
        for path in iter_text_files(MORTISE_ROOT / "src/harness"):
            rel = path.relative_to(MORTISE_ROOT).as_posix()
            text = path.read_text(encoding="utf-8", errors="replace")
            for name in SCENARIO_NAMES:
                if re.search(rf"\b{re.escape(name)}\b", text, flags=re.IGNORECASE):
                    violations.append(f"{rel}: 命中场景名 {name}")
            for token in ("关联项目", "SOUL.md", "seats/orca"):
                if token in text:
                    violations.append(f"{rel}: 命中平台专有词 {token!r}")
        self.assertEqual(violations, [], "src/skills 或 src/harness 混入平台专有词：\n" + "\n".join(violations))

    def test_charter_skill_in_each_seat_names_its_role(self):
        for rid in ROLE_IDS:
            charter = (
                MORTISE_ROOT / "seats/orca" / rid / ".agents/skills/using-mortise/SKILL.md"
            ).read_text(encoding="utf-8")
            name, description = build.parse_skill_frontmatter(charter, rid)
            self.assertEqual(name, "using-mortise")
            self.assertTrue(description.startswith("何时使用：开始任何对话时"), rid)
            self.assertIn(ROLE_ZH_NAMES[rid], charter)
            self.assertNotIn("版本库规矩", charter, rid)
            self.assertNotIn("平台适配", charter, rid)
            self.assertNotIn("tools.md", charter, rid)
            self.assertNotIn("插件", charter, rid)

    def test_all_nine_charters_carry_dispatch_routing_section(self):
        """九份渲染章程含「向其他岗位派活」节、寻址变量已替换、无残留占位符、无旧派活词残留。"""
        for rid in ROLE_IDS:
            charter = (
                MORTISE_ROOT / "seats/orca" / rid / ".agents/skills/using-mortise/SKILL.md"
            ).read_text(encoding="utf-8")
            self.assertIn("## 向其他岗位派活", charter, rid)
            self.assertIn(f"`Mortise·{ROLE_ZH_NAMES[rid]}`", charter, rid)
            self.assertNotIn("{{", charter, rid)
            for legacy in ("危险信号", "借外部先问", "认签名", "回统筹官一律用", "九岗", "静默"):
                self.assertNotIn(legacy, charter, rid)

    def test_all_nine_charters_carry_unified_output_placement_rule(self):
        """九份渲染章程均携带统一工作产物落点规则，且无旧落点残留。"""
        required = ("assets/", "tmp/", "tmp/.gitignore", "含 `*` 与 `!/.gitignore`", "非目录占用")
        for rid in ROLE_IDS:
            charter = (
                MORTISE_ROOT / "seats/orca" / rid / ".agents/skills/using-mortise/SKILL.md"
            ).read_text(encoding="utf-8")
            for phrase in required:
                self.assertIn(phrase, charter, f"{rid}: 缺 {phrase!r}")
            self.assertNotIn("/tmp/mortise", charter, rid)
            self.assertNotIn("桌面/canvas", charter, rid)

    def test_charter_skill_in_each_seat_leads_with_conclusion_by_default(self):
        """每个岗位章程都要求回复默认一行、结论先行（需求 20270101023434）。"""
        for rid in ROLE_IDS:
            charter = (
                MORTISE_ROOT / "seats/orca" / rid / ".agents/skills/using-mortise/SKILL.md"
            ).read_text(encoding="utf-8")
            self.assertIn("默认一行", charter, rid)
            self.assertNotIn("一律写进最终消息", charter, rid)

    def test_coordinator_charter_alone_carries_decision_request_discipline(self):
        """统筹官章程（且仅统筹官）含收发一体转达纪律关键词且无旧尾句残留；探针词不落其他产物。"""
        keywords = ("只有业主答得了的问题", "随回件", "不在派工会话里问")
        for rid in ROLE_IDS:
            charter = (
                MORTISE_ROOT / "seats/orca" / rid / ".agents/skills/using-mortise/SKILL.md"
            ).read_text(encoding="utf-8")
            if rid == "coordinator":
                for kw in keywords:
                    self.assertIn(kw, charter, f"{rid} 缺 {kw}")
                for retired in ("自己能答、能裁的照旧", "选型、口径、拍板"):
                    self.assertNotIn(retired, charter, f"{rid} 残留旧尾句 {retired}")
            else:
                for kw in keywords:
                    self.assertNotIn(kw, charter, f"{rid} 不应含 {kw}")
        for stray in (
            MORTISE_ROOT / "seats/orca/manifest.json",
            MORTISE_ROOT / "README.md",
            MORTISE_ROOT / "seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md",
        ):
            text = stray.read_text(encoding="utf-8")
            for kw in keywords:
                self.assertNotIn(kw, text, f"{stray.name} 不应含 {kw}")


if __name__ == "__main__":
    unittest.main()
