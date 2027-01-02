"""Specialist skill tests: the nine specialist skill modules.

Covers the builder's SKILL.md frontmatter contract (``name`` +
``description`` only, description opens with the bootstrap prefix,
name+description within the size budget), the purification red lines
(legacy archive brand, remote doc carrier and its CLI, host subagent
mechanisms, model-tier prompts, Git worktree rules, browser visual
companion), the zero-topology / zero-ledger decoupling contract for the
developer / debugger / reviewer / auditor / skill-writer / ux-designer
modules, and a real run of the find-polluter.sh bisection script against
a constructed shared-state pollution scenario in a temp directory.

Forbidden red-line literals are assembled from fragments so this test
file itself never contains them; the topology/ledger tokens are checked
only inside the specialist skill directories, so they appear here literally.
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

from _shared import (
    BOOTSTRAP_PREFIX,
    FORBIDDEN_FRAGMENTS,
    FORBIDDEN_PURIFICATION,
    FRONTMATTER_BUDGET,
    _j,
    parse_frontmatter,
)

MORTISE_ROOT = Path(__file__).resolve().parents[1]
SKILLS = MORTISE_ROOT / "src" / "skills"

SPECIALIST_SKILLS = (
    "executing-tasks",
    "test-driven-development",
    "receiving-code-review",
    "systematic-debugging",
    "reviewing-changes",
    "auditing-changes",
    "writing-skills",
    "designing-ux",
    "reviewing-ux",
)

EXPECTED_FILES = tuple(
    [
        "executing-tasks/SKILL.md",
        "test-driven-development/SKILL.md",
        "test-driven-development/writing-good-tests.md",
        "receiving-code-review/SKILL.md",
        "systematic-debugging/SKILL.md",
        "systematic-debugging/root-cause-tracing.md",
        "systematic-debugging/defense-in-depth.md",
        "systematic-debugging/condition-based-waiting.md",
        "systematic-debugging/condition-based-waiting-example.ts",
        "systematic-debugging/scripts/find-polluter.sh",
        "reviewing-changes/SKILL.md",
        "auditing-changes/SKILL.md",
        "writing-skills/SKILL.md",
        "writing-skills/references/discovery.md",
        "writing-skills/references/flowcharts.md",
        "writing-skills/references/graphviz-conventions.dot",
        "writing-skills/references/testing-skills.md",
        "designing-ux/SKILL.md",
        "designing-ux/references/design-patterns.md",
        "reviewing-ux/SKILL.md",
        "reviewing-ux/references/ux-audit-checklist.md",
    ]
)

# 零拓扑/零台账：各专业模块对外部团队拓扑零感知，绝不出现调用者身份
# 分支或台账/看板耦合（spec §6.1 红线、§1.4 反目标）。
TOPOLOGY_FORBIDDEN = (
    "coordinator",
    "协调者",
    "统筹",
    "requirement-track",
    "issue-track",
    "docs/mortise/issues.md",
    "台账",
    "问题看板",
    "progress.md",
    "控制器",
)


class SpecialistSkillTests(unittest.TestCase):
    maxDiff = None

    def _skill_text(self, name: str) -> str:
        path = SKILLS / name / "SKILL.md"
        if not path.is_file():
            self.fail(f"缺少技能文件: {path}")
        return path.read_text(encoding="utf-8")

    def _module_file_text(self, rel: str) -> str:
        path = SKILLS / rel
        if not path.is_file():
            self.fail(f"缺少模块文件: {path}")
        return path.read_text(encoding="utf-8")

    # ---------- Step 1 契约：frontmatter 预算 + 文件清单 + 五红线 + 零拓扑 ----------

    def test_frontmatter_and_universal_zero_topology_for_specialist_skills(self):
        # 文件清单逐一对齐：既不缺计划点名的文件，也没有计划外的多余文件
        actual = sorted(
            str(p.relative_to(SKILLS))
            for folder in SPECIALIST_SKILLS
            for p in (SKILLS / folder).rglob("*")
            if p.is_file()
        )
        self.assertEqual(actual, sorted(EXPECTED_FILES))
        # 构建器 frontmatter 契约：仅 name/description，何时使用：开头，总长 ≤1024
        for name in SPECIALIST_SKILLS:
            text = self._skill_text(name)
            fields = parse_frontmatter(text, name)
            self.assertEqual(sorted(fields), ["description", "name"], name)
            self.assertEqual(fields["name"], name, f"{name}: name 须与目录名一致")
            self.assertRegex(fields["name"], r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$", name)
            self.assertTrue(
                fields["description"].startswith(BOOTSTRAP_PREFIX),
                f"{name}: description 须以 {BOOTSTRAP_PREFIX} 开头",
            )
            budget = len(fields["name"]) + len(fields["description"])
            self.assertLessEqual(
                budget, FRONTMATTER_BUDGET, f"{name}: name+description 超预算"
            )
        # 五红线净化 + 零拓扑/零台账：9 个目录全部文件逐一扫描
        for rel in EXPECTED_FILES:
            text = self._module_file_text(rel)
            for frags, token in zip(FORBIDDEN_FRAGMENTS, FORBIDDEN_PURIFICATION):
                if token in text:
                    self.fail(f"{rel} 含禁词 {'+'.join(frags)}（净化红线）")
            for word in TOPOLOGY_FORBIDDEN:
                if word in text:
                    self.fail(f"{rel} 含拓扑/台账耦合词 {word!r}（零拓扑红线）")

    # ---------- spec §6.2.9：executing-tasks ----------

    def test_executing_tasks_enforces_2_attempt_stoploss_and_no_auto_commit(self):
        text = self._skill_text("executing-tasks")
        # 单一无身份分支规程：读给定任务/简报或整份计划
        self.assertIn("任务说明", text)
        self.assertIn("整份计划", text)
        self.assertIn("- [x]", text)
        # 实质歧义先停下提问
        self.assertIn("实质歧义", text)
        # TDD 链接与验证命令预期输出核对
        self.assertIn("test-driven-development", text)
        self.assertIn("Expected:", text)
        # 止损护栏：连续 2 次卡壳、禁凑症状补丁、范围外存量故障即停
        self.assertIn("连续 2 次", text)
        self.assertIn("凑症状补丁", text)
        self.assertIn("存量", text)
        self.assertIn("BLOCKED", text)
        # 四维自审与全项目测试套件
        self.assertIn("四维自审", text)
        for dim in ("完整性", "质量", "YAGNI", "测试"):
            self.assertIn(dim, text)
        self.assertIn("测试套件", text)
        # 结构化结果（状态、改动文件清单、测试摘要、疑虑）
        self.assertIn("结构化", text)
        self.assertIn("改动文件清单", text)
        self.assertIn("测试摘要", text)
        # 默认不执行 git commit
        self.assertIn("默认不执行", text)
        self.assertIn("git commit", text)

    # ---------- spec §6.2.12：systematic-debugging ----------

    def test_systematic_debugging_enforces_3_failure_breaker_and_find_polluter(self):
        text = self._skill_text("systematic-debugging")
        # 铁律与四阶段
        self.assertIn("没有根因调查在先，不得动手修复", text)
        for phase in ("根因调查", "模式", "假设", "实现"):
            self.assertIn(phase, text)
        self.assertIn("root-cause-tracing.md", text)
        self.assertIn("defense-in-depth.md", text)
        self.assertIn("condition-based-waiting.md", text)
        # 连续 3 次修复失败熔断并质疑架构
        self.assertIn("连续 3 次", text)
        self.assertIn("熔断", text)
        self.assertIn("质疑架构", text)
        # find-polluter.sh 命令示例显式带 bash 前缀
        self.assertIn("find-polluter.sh", text)
        self.assertRegex(text, r"bash\s+\S*find-polluter\.sh")
        traced = self._module_file_text("systematic-debugging/root-cause-tracing.md")
        self.assertIn("find-polluter.sh", traced)
        self.assertRegex(traced, r"bash\s+\S*find-polluter\.sh")

        # 实跑臂：临时目录构造「两个测试共享状态污染」场景，脚本须定位污染源
        script = SKILLS / "systematic-debugging" / "scripts" / "find-polluter.sh"
        if not script.is_file():
            self.fail(f"缺少污染源定位脚本: {script}")
        writer = (
            "#!/bin/bash\n"
            "# A test that leaks shared state: writes a marker, never cleans up.\n"
            "mkdir -p state\n"
            "printf 'leftover\\n' > state/leftover.txt\n"
            "exit 0\n"
        )
        reader = (
            "#!/bin/bash\n"
            "# A test that fails when an earlier test leaked shared state.\n"
            "if [ -e state/leftover.txt ]; then\n"
            "  echo 'shared state polluted by an earlier test' >&2\n"
            "  exit 1\n"
            "fi\n"
            "exit 0\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "test_writer.sh").write_text(writer, encoding="utf-8")
            (tmp_path / "test_reader.sh").write_text(reader, encoding="utf-8")
            # 场景自证：干净时 reader 单跑通过；writer 泄漏后再跑 reader 失败
            clean = subprocess.run(
                ["bash", "test_reader.sh"], cwd=tmp_path, capture_output=True, text=True
            )
            self.assertEqual(clean.returncode, 0, "场景构造失败：无污染时 reader 应通过")
            polluted = subprocess.run(
                ["bash", "-c", "bash test_writer.sh; bash test_reader.sh"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(
                polluted.returncode, 0, "场景构造失败：writer 泄漏后 reader 应失败"
            )
            shutil.rmtree(tmp_path / "state")
            # 实跑脚本：须 pinpoint 污染源测试并以 1 退出
            proc = subprocess.run(
                ["bash", str(script), "bash", "test_*.sh"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                proc.returncode, 1, f"应定位污染源并以 1 退出；stdout={proc.stdout!r}"
            )
            self.assertIn("test_writer.sh", proc.stdout)
            self.assertIn("leftover.txt", proc.stdout)
            # 清理核对：脚本自身不留临时文件——移除场景自带的污染后，目录里只剩两个测试脚本
            shutil.rmtree(tmp_path / "state")
            leftovers = sorted(p.name for p in tmp_path.iterdir())
            self.assertEqual(leftovers, ["test_reader.sh", "test_writer.sh"])

    # ---------- spec §6.2.13 / §6.2.14：reviewing-changes 与 auditing-changes ----------

    def test_reviewer_and_auditor_enforce_readonly_and_verified_evidence_chains(self):
        reviewer = self._skill_text("reviewing-changes")
        auditor = self._skill_text("auditing-changes")
        # 双向共同契约：100% 纯只读 + 经核实的 file:line 证据链
        for label, text in (("reviewing-changes", reviewer), ("auditing-changes", auditor)):
            self.assertIn("纯只读", text, label)
            self.assertIn("HEAD", text, label)
            self.assertIn("file:line", text, label)
            self.assertIn("核验证据链", text, label)
            self.assertIn("有 diff 文件读文件", text, label)
            self.assertIn("无 diff 文件", text, label)
            self.assertIn("定级依据", text, label)
            self.assertIn("受影响方", text, label)
        # 收敛审查：双闸门初审 + 范围受限复审
        self.assertIn("双闸门", reviewer)
        self.assertIn("规格符合性", reviewer)
        self.assertIn("✅", reviewer)
        self.assertIn("❌", reviewer)
        for direction in ("少做", "多做", "做错"):
            self.assertIn(direction, reviewer)
        self.assertIn("plan-mandated", reviewer)
        self.assertIn("Cannot verify from diff", reviewer)
        self.assertIn("ADDRESSED", reviewer)
        self.assertIn("NOT ADDRESSED", reviewer)
        self.assertIn("范围外的观察", reviewer)
        self.assertIn("git diff", reviewer)
        self.assertIn("git status", reviewer)
        self.assertIn("mock", reviewer)
        # 发散审计：规格沉默许可、使用者期待、Declined to judge、三档准入
        self.assertIn("规格是愿景文档", auditor)
        self.assertIn("沉默不是弄坏程序的许可", auditor)
        self.assertIn("合理期待", auditor)
        self.assertIn("Declined to judge", auditor)
        self.assertIn("优点", auditor)
        for grade in ("严重", "重要", "次要"):
            self.assertIn(grade, auditor)
        for verdict in ("可合入", "修完再合入", "不可合入"):
            self.assertIn(verdict, auditor)
        self.assertIn("git log", auditor)
        self.assertIn("git diff", auditor)

    # ---------- spec §6.2.15：writing-skills ----------

    def test_writing_skills_contract_and_clean_references(self):
        """writing-skills 正文含「内容契约」两条与「先看没它时会怎样」（只锁句子在场，
        不锁条数），全包无 TDD 术语、无 ATX/Setext「借口/危险信号」标题节、
        「借口/危险信号」全包恰 1 处、无已删旧参考引用，并保留
        render-graphs / CLAUDE_MD_TESTING / ../using- 洁净断言。
        """
        text = self._skill_text("writing-skills")
        for needle in (
            "## 内容契约",
            "用最简短的语言写约束与产出的形状。",
            "场景、示例、反例、借口表、危险信号清单，任务明确要求才写；要求了只写要求的那一种。",
            "## 先看没它时会怎样，再写",
            "references/testing-skills.md",
            "references/discovery.md",
            "references/flowcharts.md",
        ):
            self.assertIn(needle, text, f"writing-skills/SKILL.md 缺少关键句: {needle}")
        forbidden_heading = (
            r"(?m)(?:^[ \t]*#+\s+.*(?:借口|危险信号)"
            r"|^.*(?:借口|危险信号).*\n[ \t]*(?:=+|-+)[ \t]*$)"
        )
        term_lines = []
        for rel in (r for r in EXPECTED_FILES if r.startswith("writing-skills/")):
            body = self._module_file_text(rel)
            self.assertNotRegex(body, forbidden_heading, rel)
            self.assertNotRegex(
                body, r"(?<![A-Za-z0-9_])(?:RED|GREEN|REFACTOR|TDD)(?![A-Za-z0-9_])", rel
            )
            if rel.startswith("writing-skills/references/"):
                for forbidden in ("压力", "借口", "危险信号"):
                    self.assertNotIn(forbidden, body, rel)
            term_lines.extend(
                f"{rel}: {line}"
                for line in body.splitlines()
                if "借口" in line or "危险信号" in line
            )
        # spec 验收 4：全包「借口|危险信号」匹配行恰 1 行（内容契约里的那一行）。
        self.assertEqual(
            len(term_lines),
            1,
            f"writing-skills 全包「借口|危险信号」应恰 1 处，实际: {term_lines}",
        )
        for folder in SPECIALIST_SKILLS:
            for path in (SKILLS / folder).rglob("*"):
                self.assertFalse(
                    "render-graphs" in path.name or "CLAUDE_MD_TESTING" in path.name,
                    f"计划外文件残留: {path}",
                )
        for rel in EXPECTED_FILES:
            body = self._module_file_text(rel)
            self.assertNotIn("CLAUDE_MD_TESTING", body, rel)
            self.assertNotIn("../using-", body, rel)
            for gone in ("anthropic-best-practices", "bulletproofing", "persuasion-principles"):
                self.assertNotIn(gone, body, rel)
        self.assertNotIn(
            "render-graphs", self._module_file_text("writing-skills/references/flowcharts.md")
        )

    def test_designing_ux_enforces_three_entries_required_slots_and_safety_guards(self):
        text = self._skill_text("designing-ux")
        patterns = self._module_file_text("designing-ux/references/design-patterns.md")
        for token in (
            "references/design-patterns.md",
            "DESIGN.md",
            "ux-spec.md",
            "扫描模式",
            "种子模式",
            "严禁静默覆盖",
            "刷新",
            "合并",
            "重写",
            "渐进打磨",
            "推倒重做",
            "说服型",
            "操作型",
            "阅读型",
            "体验型",
            "混合型",
            "设计判断",
            "全状态矩阵",
            "正常态",
            "空态",
            "加载态",
            "部分态",
            "错误态",
            "极值态",
            "禁用与只读态",
            "不适用",
            "不可变 UX 决策",
            "必须实现形态",
            "禁止降级为",
            "未决决策",
            "优先于反模板",
            "prefers-reduced-motion",
            "4.5:1",
            "44×44",
            "24×24",
            "CLI",
            "TUI",
            "100% 只读",
        ):
            self.assertIn(token, text, f"designing-ux/SKILL.md 缺少契约要素: {token}")
        for pat_token in (
            "colors",
            "typography",
            "rounded",
            "spacing",
            "components",
            "Overview",
            "Elevation & Depth",
            "Do's and Don'ts",
            "说服型",
            "操作型",
            "阅读型",
            "体验型",
            "混合型",
        ):
            self.assertIn(pat_token, patterns, f"design-patterns.md 缺少要素: {pat_token}")

    def test_reviewing_ux_enforces_readonly_five_sections_and_honest_declined_to_judge(self):
        text = self._skill_text("reviewing-ux")
        checklist = self._module_file_text("reviewing-ux/references/ux-audit-checklist.md")
        for token in (
            "纯只读",
            "HEAD",
            "git diff",
            "git status",
            "references/ux-audit-checklist.md",
            "无障碍与核心任务阻塞",
            "交互完整性与规格保真",
            "认知负荷与信息架构",
            "设计系统一致性",
            "微文案与细节打磨",
            "### 优点",
            "### 不可变 UX 决策保真核对",
            "无上游 UX 规格对照",
            "### 问题",
            "严重",
            "重要",
            "次要",
            "file:line",
            "现象与机制",
            "受影响方",
            "定级依据",
            "核验证据链",
            "系统性模式",
            "### Declined to judge",
            "### 评审结论",
            "通过",
            "改后通过",
            "不通过",
            "### 发现判定",
            "ADDRESSED",
            "NOT ADDRESSED",
            "### 修复中的新 UX 破坏",
            "### 范围外的观察",
            "### 复审结论",
        ):
            self.assertIn(token, text, f"reviewing-ux/SKILL.md 缺少契约要素: {token}")
        for rule in (
            "WCAG",
            "200%",
            "prefers-reduced-motion",
            "首次访客",
            "高效熟手",
            "无障碍依赖者",
            "边界压力测试者",
            "单手易被打断的移动端用户",
            "min-w-0",
            "overscroll-behavior: contain",
            "tabular-nums",
            "aria-live",
            "color-scheme: dark",
            "Intl.",
        ):
            self.assertIn(rule, checklist, f"ux-audit-checklist.md 缺少规则: {rule}")


if __name__ == "__main__":
    unittest.main()
