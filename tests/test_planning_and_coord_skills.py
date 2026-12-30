"""Planning & coordination skill tests: the six planning/coordination skill
modules and the seven orchestrating-plans references.

Covers the builder's SKILL.md frontmatter contract (``name`` +
``description`` only, description opens with the bootstrap prefix,
name+description within the size budget), the purification red lines
(legacy archive brand, remote doc carrier and its CLI, host subagent
mechanisms, model-tier prompts, Git worktree rules, browser visual
companion), and the per-skill behavioral contracts.

Forbidden literals are assembled from fragments so this test file itself
never contains them.
"""

import re
import sys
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

SIX_SKILLS = (
    "verification-before-completion",
    "brainstorming",
    "orchestrating-plans",
    "finishing-a-development-branch",
    "reviewing-specs",
    "writing-plans",
)

ORCH_REFS = (
    "preflight",
    "batching",
    "cannot-verify",
    "fix-loop",
    "handling-reports",
    "resuming",
    "final-review",
)

REL_FILES = tuple(
    [
        f"{name}/SKILL.md"
        for name in SIX_SKILLS
    ]
    + [f"orchestrating-plans/references/{ref}.md" for ref in ORCH_REFS]
)


class PlanningAndCoordSkillTests(unittest.TestCase):
    maxDiff = None

    def _skill_text(self, name: str) -> str:
        path = SKILLS / name / "SKILL.md"
        if not path.is_file():
            self.fail(f"缺少技能文件: {path}")
        return path.read_text(encoding="utf-8")

    def _ref_text(self, ref: str) -> str:
        path = SKILLS / "orchestrating-plans" / "references" / f"{ref}.md"
        if not path.is_file():
            self.fail(f"缺少编排参考文件: {path}")
        return path.read_text(encoding="utf-8")

    # ---------- Step 1 契约：frontmatter 与体积预算 + 全量净化 ----------

    def test_frontmatter_and_size_budget_for_six_skills(self):
        for name in SIX_SKILLS:
            text = self._skill_text(name)
            fields = parse_frontmatter(text, name)
            self.assertEqual(sorted(fields), ["description", "name"], name)
            self.assertEqual(fields["name"], name, f"{name}: name 须与目录名一致")
            self.assertRegex(
                fields["name"], r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$", name
            )
            self.assertTrue(
                fields["description"].startswith(BOOTSTRAP_PREFIX),
                f"{name}: description 须以 {BOOTSTRAP_PREFIX} 开头",
            )
            budget = len(fields["name"]) + len(fields["description"])
            self.assertLessEqual(
                budget, FRONTMATTER_BUDGET, f"{name}: name+description 超预算"
            )
        for ref in ORCH_REFS:
            self._ref_text(ref)  # 存在性
        # 六红线净化：13 份文件逐一扫描
        for rel in REL_FILES:
            path = SKILLS / rel
            if not path.is_file():
                self.fail(f"缺少文件: {path}")
            text = path.read_text(encoding="utf-8")
            for frags, token in zip(FORBIDDEN_FRAGMENTS, FORBIDDEN_PURIFICATION):
                if token in text:
                    self.fail(f"{rel} 含禁词 {'+'.join(frags)}（净化红线）")

    # ---------- spec §6.2.2：brainstorming ----------

    def test_brainstorming_enforces_no_code_spike_non_git_tolerance_and_no_visual_server(self):
        text = self._skill_text("brainstorming")
        # 非 Git 目录自动跳过 requirement-track（直接落本地 spec.md 不报错）
        self.assertIn("并非 Git 仓库", text)
        self.assertIn("跳过 `requirement-track`", text)
        self.assertIn("spec.md", text)
        # 代码级 Spike 委派开发/排障角色执行并清理，绝不亲自写
        self.assertIn("Spike", text)
        self.assertIn("developer", text)
        self.assertIn("清理未提交试验改动", text)
        self.assertIn("绝不亲自写", text)
        # 可构建性检查交 architect（或按其核对表自检）
        self.assertIn("reviewing-specs", text)
        self.assertIn("architect", text)
        # 零可视化伴侣
        self.assertNotIn(_j("visual", "-companion"), text)
        self.assertNotIn(_j("start", "-server"), text)
        self.assertNotIn(_j("server", ".cjs"), text)
        # 定稿核对单与批准前硬闸门保留
        self.assertIn("<HARD-GATE>", text)
        for cell in ("走查", "对照", "边界"):
            self.assertIn(cell, text)
        # 联动 requirement-track 建档与记设计定稿
        self.assertIn("requirement-track", text)
        self.assertIn("梳理开始", text)
        self.assertIn("设计定稿", text)

    def test_planning_ready_ledger_prompt_in_brainstorming_and_orchestrating(self):
        """计划就绪记账时序：brainstorming 在交 architect 写计划前保持 待排计划 态，
        待 architect 将 plan.md 落盘回需求夹后再跑 计划就绪（确保自动挂载 plan.md）；
        orchestrating-plans 起手同时兜底 待排计划 补记与未挂载 plan.md 补挂。"""
        bs = self._skill_text("brainstorming")
        orch = self._skill_text("orchestrating-plans")
        tr = (SKILLS / "tracking-requirements" / "SKILL.md").read_text(encoding="utf-8")
        for name, text in (("brainstorming", bs), ("orchestrating-plans", orch)):
            self.assertIn("计划就绪", text, f"{name} 缺 计划就绪 记账提示")
            self.assertIn("requirement-track <定位> 计划就绪", text, f"{name} 缺调用形态")
        for premature in (
            "交出去之前，若在 Git 仓库内且需求卡处于「待排计划」",
            "多半尚未落盘",
            "交 architect 写计划之前",
        ):
            self.assertNotIn(premature, bs, f"brainstorming 不得在写计划前抢跑计划就绪: {premature}")
            self.assertNotIn(premature, tr, f"tracking-requirements 不得规定写计划前抢跑计划就绪: {premature}")
        self.assertIn("产物:plan.md", orch, "orchestrating-plans 应兜底补挂未挂载的 plan.md")

    def test_fix_loop_and_final_review_never_commit_before_re_review(self):
        """反目标 #5（先审后提）：无论 Commit mode 是 auto 还是 ask，修复轮与终审集中修复
        在范围受限复审通过前一律保持未提交态，绝不先入库再打包/复审。"""
        fix = self._ref_text("fix-loop")
        fr = self._ref_text("final-review")
        for label, text in (("fix-loop.md", fix), ("final-review.md", fr)):
            for forbidden in ("批准后入库，再做下一轮打包", "批准后入库，再跑范围受限复审", "入库，再跑", "入库，再做"):
                self.assertNotIn(forbidden, text, f"{label} 违反先审后提: {forbidden}")
            self.assertIn("保持未提交", text, f"{label} 须明确修复期间保持未提交态送复审")

    # ---------- spec §6.2.5：orchestrating-plans ----------

    def test_orchestrating_plans_uses_uncommitted_review_task_tick_and_5_round_breaker(self):
        text = self._skill_text("orchestrating-plans")
        self.assertIn("references/role-roster.md", text)
        self.assertIn("review-package --uncommitted", text)
        self.assertIn("task-brief", text)
        self.assertIn("task-tick", text)
        self.assertIn("Tree SHA", text)
        self.assertIn("snapshot:", text)
        self.assertIn("Ruling:", text)
        self.assertIn("5 轮", text)
        self.assertIn("第 5 轮", text)
        # 协调者绝不亲自改业务/测试/探路代码（铁律）
        self.assertIn("绝不亲自改", text)
        # 台账提交模式措辞：auto 直接提交 / ask 问过人类伙伴再提交
        self.assertIn("按台账提交模式", text)
        self.assertIn("Commit mode: auto", text)
        self.assertIn("Commit mode: ask", text)
        # 首轮 BASE=任务起点，修复轮 BASE=上轮快照
        self.assertIn("上轮", text)
        # 未修项转 tracking-issues；收尾衔接 finishing
        self.assertIn("issue-track", text)
        self.assertIn("finishing-a-development-branch", text)
        # 七份参考文件的内容契约
        fix = self._ref_text("fix-loop")
        self.assertIn("Ruling:", fix)
        self.assertIn("/5", fix)
        self.assertIn("Tree SHA", fix)
        res = self._ref_text("resuming")
        self.assertIn("git log", res)
        self.assertIn("不信", res)
        cv = self._ref_text("cannot-verify")
        self.assertIn("Cannot verify from diff", cv)
        self.assertIn("亲自", cv)
        hr = self._ref_text("handling-reports")
        self.assertIn("DONE_WITH_CONCERNS", hr)
        self.assertIn("BLOCKED", hr)
        pf = self._ref_text("preflight")
        self.assertIn("台账", pf)
        self.assertIn("Global Constraints", pf)
        bat = self._ref_text("batching")
        self.assertIn("同形", bat)
        fr = self._ref_text("final-review")
        self.assertIn("MERGE_BASE", fr)
        self.assertIn("Rulings I made", fr)
        self.assertIn("finishing-a-development-branch", fr)

    # ---------- spec §6.2.6：finishing-a-development-branch ----------

    def test_finishing_branch_has_named_and_detached_menus_without_worktree_rules(self):
        text = self._skill_text("finishing-a-development-branch")
        # 具名分支 3 选项
        self.assertIn("1. 本地合并回", text)
        self.assertIn("2. 推送并创建 Pull Request", text)
        self.assertIn("3. 保持分支原样", text)
        # 游离 HEAD 2 选项
        self.assertIn("detached HEAD", text)
        self.assertIn("推送为新分支并创建 Pull Request", text)
        self.assertIn("保持原样", text)
        # 丢弃：人类明确要求 + 键入 discard，切回基分支后强制删除
        self.assertIn("discard", text)
        self.assertIn("branch -D", text)
        # 集成前全套测试验绿
        self.assertIn("全套测试", text)
        # requirement-track 联动：待交付 / 交付 / 废弃
        self.assertIn("requirement-track", text)
        for ev in ("待交付", "交付", "废弃"):
            self.assertIn(ev, text)
        # 零 Worktree 逻辑（全局净化扫描之外点名复核）
        self.assertNotIn(_j("git work", "tree"), text)
        self.assertNotIn(_j("Work", "tree"), text)

    # ---------- spec §6.2.7/§6.2.8：architect 双技能 ----------

    def test_architect_skills_are_standalone_and_use_static_commit_field(self):
        for name in ("reviewing-specs", "writing-plans"):
            text = self._skill_text(name)
            for banned in ("coordinator", "协调者", "台账", "requirement-track", "progress.md"):
                self.assertNotIn(banned, text, f"{name} 不得引用 {banned}")
        rs = self._skill_text("reviewing-specs")
        self.assertIn("无法与作者沟通", rs)
        self.assertIn("只能靠猜", rs)
        self.assertIn("无重要遗留", rs)
        self.assertIn("核对", rs)
        wp = self._skill_text("writing-plans")
        for token in (
            "Global Constraints",
            "Review Focus",
            "Consumes",
            "Produces",
            "**Commit:**",
            "运行验证并确认通过",
            "规格覆盖",
            "步骤扫描",
            "类型一致性",
            "比例",
            "终态",
        ):
            self.assertIn(token, wp)
        # 提交说明是静态字段，不是复选框步骤
        self.assertIsNone(
            re.search(r"(?m)^- \[ \].*[Cc]ommit", wp),
            "writing-plans 模板中提交不得写成 - [ ] 步骤",
        )

    # ---------- ux-designer：按需 UX 编排与架构师零耦合 ----------

    def test_on_demand_ux_workflow_in_brainstorming_and_final_review(self):
        bs = self._skill_text("brainstorming")
        orch = self._skill_text("orchestrating-plans")
        fr = self._ref_text("final-review")
        for token in (
            "UX 设计师",
            "ux-spec.md",
            "assets/",
            "产物:ux-spec.md",
            "自动跳过",
            "纯后端",
            "注明",
            "同级目录",
        ):
            self.assertIn(token, bs, f"brainstorming 缺少按需 UX 契约: {token}")
        self.assertIn("UX 设计师", orch)
        self.assertIn("references/role-roster.md", orch)
        for token in (
            "UX 设计师",
            "reviewing-ux",
            "ux-spec.md",
            "DESIGN.md",
            "去重合并",
            "恰好一轮集中修复",
            "保持未提交态",
            "reviewer",
            "范围受限复审",
            "issue-track add",
        ):
            self.assertIn(token, fr, f"final-review.md 缺少按需 UX 终审契约: {token}")
        for arch_skill in ("reviewing-specs", "writing-plans"):
            arch_text = self._skill_text(arch_skill)
            for coupled in ("ux-spec.md", "UX 设计师", "ux-designer"):
                self.assertNotIn(coupled, arch_text, f"{arch_skill} 须保持零 UX 硬编码耦合: {coupled}")


if __name__ == "__main__":
    unittest.main()
