"""Planning & coordination skill tests: the seven planning/coordination skill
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

# 历史名 SIX_SKILLS：原六技能；brainstorming 迁出为 analyst 包的
# clarifying-requirements 后，随附新增的 analyzing-requirements 一起纳入扫描。
SIX_SKILLS = (
    "verification-before-completion",
    "clarifying-requirements",
    "analyzing-requirements",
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

    def _scenario_wt_text(self, target: str) -> str:
        path = (
            MORTISE_ROOT / "src" / "scenarios" / target
            / "skills/orchestrating-plans/references/worktrees.md"
        )
        if not path.is_file():
            self.fail(f"缺少场景 worktrees 文件: {path}")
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
        # 五红线净化：13 份文件逐一扫描
        for rel in REL_FILES:
            path = SKILLS / rel
            if not path.is_file():
                self.fail(f"缺少文件: {path}")
            text = path.read_text(encoding="utf-8")
            for frags, token in zip(FORBIDDEN_FRAGMENTS, FORBIDDEN_PURIFICATION):
                if token in text:
                    self.fail(f"{rel} 含禁词 {'+'.join(frags)}（净化红线）")

    # ---------- spec §2.1：clarifying-requirements（brainstorming 迁移改造） ----------

    def test_clarifying_requirements_allows_throwaway_spike_non_git_tolerance_and_no_visual_server(self):
        text = self._skill_text("clarifying-requirements")
        # 非 Git 目录（或交接单未指夹）直接落本地 spec.md 不报错
        self.assertIn("并非 Git 仓库", text)
        self.assertIn("spec.md", text)
        # 探路（Spike）：可自行写抛弃式探路代码落 tmp/；可选写简报素材派发 developer/debugger
        self.assertIn("Spike", text)
        self.assertIn("developer", text)
        self.assertIn("抛弃式探路代码", text)
        self.assertIn("tmp/", text)
        self.assertIn("不算交付物", text)
        self.assertNotIn("绝不亲自写", text)
        self.assertNotIn("经人类伙伴同意后", text)
        self.assertNotIn("点头同意的一次 spike", text)
        self.assertNotIn("他们同意的 spike", text)
        # 可构建性检查交 architect（或按其核对表自检）
        self.assertIn("reviewing-specs", text)
        self.assertIn("architect", text)
        # 零可视化伴侣
        self.assertNotIn(_j("visual", "-companion"), text)
        self.assertNotIn(_j("start", "-server"), text)
        self.assertNotIn(_j("server", ".cjs"), text)
        # 定稿核对单与批准前硬闸门保留；定稿回执为终点
        self.assertIn("<HARD-GATE>", text)
        for cell in ("走查", "对照", "边界"):
            self.assertIn(cell, text)
        self.assertIn("定稿回执", text)
        # R6：analyst 包不点名统筹官侧记账机制（逐词扫描之外的显式复核）
        for banned in ("requirement-track", "tracking-requirements", "统筹官", "协调者"):
            self.assertNotIn(banned, text, f"clarifying-requirements 不得引用 {banned}")

    def test_analyzing_requirements_cross_item_health_check(self):
        text = self._skill_text("analyzing-requirements")
        # 五类发现与全集推理纪律
        for token in ("五类体检", "逻辑矛盾", "歧义词", "互相冲突的约束", "未言明假设", "缺失边缘场景"):
            self.assertIn(token, text, f"analyzing-requirements 缺五类发现: {token}")
        self.assertIn("逐条隔离审", text)
        # 假设压力测试 → 可自行写抛弃式探路代码落 tmp/；需派发时写简报素材
        self.assertIn("Spike", text)
        self.assertIn("developer", text)
        self.assertIn("通过", text)
        self.assertIn("失败", text)
        self.assertIn("抛弃式探路代码", text)
        self.assertNotIn("绝不亲自写", text)
        self.assertNotIn("经人类伙伴同意后", text)
        self.assertNotIn("须先获", text)
        # 问题四件套、比例原则、复检与原地改写
        for token in ("澄清问题", "设计判断", "明示留白", "复检", "跳过", "原地改写"):
            self.assertIn(token, text, f"analyzing-requirements 缺契约要素: {token}")
        # R6：analyst 包不点名统筹官侧记账机制
        for banned in ("requirement-track", "tracking-requirements", "统筹官", "协调者"):
            self.assertNotIn(banned, text, f"analyzing-requirements 不得引用 {banned}")

    def test_tracking_requirements_carries_ledger_handoff_wording(self):
        """原 brainstorming 的记账断言迁到统筹官侧：建档、梳理开始、设计定稿由
        tracking-requirements 承载，且对照表/建档与流转段点名交接需求梳理师。"""
        tr = (SKILLS / "tracking-requirements" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("requirement-track", tr)
        self.assertIn("梳理开始", tr)
        self.assertIn("设计定稿", tr)
        self.assertIn("需求梳理师", tr)
        self.assertIn("交接单", tr)

    def test_tracking_requirements_asks_where_to_work_before_filing(self):
        """建档先问在哪儿做（需求 20261231121304 修订轮 2）：建档块之前有「先问
        三选一」问询段——开场先判定 orchestrating-plans 的
        references/worktrees.md（本包所属场景提供）在不在：不在＝本包场景没提供
        worktree，不问、照旧在主目录建档；在＝git 仓才问三选一（主目录直接做/
        新开/用已有），选 worktree 后一律带 -C，修订轮开场同样问。具体命令与
        第 2 项亮什么由场景文件载明。"""
        tr = self._skill_text("tracking-requirements")
        for token in (
            "references/worktrees.md",
            "本包所属场景提供",
            "主目录直接做",
            "新开",
            "修订轮",
            "-C",
        ):
            self.assertIn(token, tr, f"tracking-requirements 缺建档先问要素: {token}")
        self.assertIn(
            "不问、照旧", tr, "tracking-requirements 缺「场景文件缺失时不问、照旧」的行为"
        )
        self.assertLess(
            tr.index("先问在哪儿做"),
            tr.index("**建档——新需求开场的第一动作"),
            "「先问在哪儿做」段必须位于建档块之前",
        )

    def test_planning_ready_ledger_prompt_in_orchestrating_and_tracking(self):
        """计划就绪记账时序：orchestrating-plans 起手兑底 待排计划 补记与未挂载
        plan.md 补挂；tracking-requirements 载 计划就绪 的对照表与自动挂载语义。
        brainstorming 已迁出，spec 定稿与计划环节的衔接归统筹官侧技能（orchestrating-plans 与 tracking-requirements）。"""
        orch = self._skill_text("orchestrating-plans")
        tr = (SKILLS / "tracking-requirements" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("计划就绪", orch, "orchestrating-plans 缺 计划就绪 记账提示")
        self.assertIn("requirement-track <定位> 计划就绪", orch, "orchestrating-plans 缺调用形态")
        self.assertIn("计划就绪", tr, "tracking-requirements 缺 计划就绪 对照行")
        self.assertIn("自动挂载", tr, "tracking-requirements 缺 plan.md 自动挂载语义")
        for premature in (
            "交出去之前，若在 Git 仓库内且需求卡处于「待排计划」",
            "多半尚未落盘",
            "交 architect 写计划之前",
        ):
            self.assertNotIn(premature, orch, f"orchestrating-plans 不得在写计划前抢跑计划就绪: {premature}")
            self.assertNotIn(premature, tr, f"tracking-requirements 不得规定写计划前抢跑计划就绪: {premature}")
        self.assertIn("产物:plan.md", orch, "orchestrating-plans 应兜底补挂未挂载的 plan.md")
        # 修复波1②（BUG-006 销账句钉住）：需求住 worktree 时，记账的
        # requirement-track 调用须带 -C DIR 前缀。锚点取 SKILL.md 现行文句逐字。
        self.assertIn(
            "requirement-track 调用带 `-C DIR` 前缀",
            orch,
            "orchestrating-plans 计划就绪记账缺 worktree 场景的 -C 前缀语义",
        )
        self.assertIn("-C DIR", orch, "orchestrating-plans 记账句缺 -C DIR 字面")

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

    def test_orchestrating_plans_stop_conditions_are_four(self):
        """停下情形收敛为四种：停止的理由只有点名的四种，旧计数措辞
        零残留；净化红线对该技能仍零命中。"""
        text = self._skill_text("orchestrating-plans")
        self.assertIn("让你停下来的只有四件事", text)
        self.assertIn("点名的四种", text)
        for token in ("借 Mortise 之外的 Bot", "五件事", "五种"):
            self.assertNotIn(token, text, f"orchestrating-plans 含旧词「{token}」")
        for frags, token in zip(FORBIDDEN_FRAGMENTS, FORBIDDEN_PURIFICATION):
            self.assertNotIn(
                token, text, f"orchestrating-plans 含禁词 {'+'.join(frags)}（净化红线）"
            )

    def test_orchestrating_plans_worktree_docs_and_draft_folder_wording(self):
        """worktree 生命周期接入（需求 20261231121304 修订轮 2）：orchestrating-plans
        文档族的「工作区」清零、改称「计划草稿夹」；SKILL.md 速查表 worktree 两脚本
        行收敛为一条指引，指向 references/worktrees.md（本包所属场景提供）；具体
        建删命令与失败语义迁入两份场景文件——standalone 版覆盖退出码/撞名/恢复与
        standalone 场景归属，orca 版覆盖模式判定（repo list）、字段名
        （displayName/branchDeleted）、--parent-worktree、登记为 Orca 项目、
        问询只报名字、不在 worktree 里起 agent 与侧栏可见。"""
        orch = self._skill_text("orchestrating-plans")
        self.assertNotIn("工作区", orch, "orchestrating-plans/SKILL.md 不得再称「工作区」")
        self.assertIn("计划草稿夹", orch, "orchestrating-plans/SKILL.md 须改称「计划草稿夹」")
        self.assertIn("references/worktrees.md", orch)
        self.assertIn("本包所属场景提供", orch)
        for ref in ("final-review", "resuming"):
            text = self._ref_text(ref)
            self.assertNotIn("工作区", text, f"{ref}.md 不得再称「工作区」")
            self.assertIn("计划草稿夹", text, f"{ref}.md 须改称「计划草稿夹」")
        standalone = self._scenario_wt_text("standalone")
        for token in ("退出码", "撞名", "恢复", "standalone 场景"):
            self.assertIn(token, standalone, f"standalone worktrees.md 缺关键词: {token}")
        orca = self._scenario_wt_text("orca")
        for token in (
            "repo list",
            "displayName",
            "branchDeleted",
            "--parent-worktree",
            "登记为 Orca 项目",
            "只报名字",
            "起 agent",
            "侧栏",
        ):
            self.assertIn(token, orca, f"orca worktrees.md 缺关键词: {token}")

    # ---------- spec §6.2.6：finishing-a-development-branch ----------

    def test_finishing_branch_has_named_and_detached_menus_and_worktree_cleanup(self):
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
        # 非 worktree 场景照旧用 git branch -d 删已合并分支
        self.assertIn("branch -d", text)
        # 集成前全套测试验绿
        self.assertIn("全套测试", text)
        # requirement-track 联动：待交付 / 交付 / 废弃
        self.assertIn("requirement-track", text)
        for ev in ("待交付", "交付", "废弃"):
            self.assertIn(ev, text)
        # worktree 场景四出口清理：删法由场景文件载明（全局净化扫描之外点名复核）
        self.assertIn("references/worktrees.md", text)
        self.assertIn("本包所属场景提供", text)
        self.assertIn("git rev-parse --show-toplevel", text)
        self.assertIn("git worktree list", text)
        # BUG-007 销账：丢弃确认清单列出 worktree 目录及其中未提交的改动
        self.assertIn("worktree 目录", text)
        self.assertIn("未提交", text)
        # 宿主专有 worktree 工具词仍然零出现
        for banned in ("using-git-worktrees", "EnterWorktree", "WorktreeCreate", ".worktrees"):
            self.assertNotIn(banned, text)
        # 终局记账落主目录（裁定补全）：pull/翻卡/提交在主目录、不带 -C；
        # 丢弃路先 docs-only 合入主线再翻废弃，然后才 close
        for token in ("主目录 pull", "交付翻卡", "合入主线", "废弃翻卡", "不带 `-C`"):
            self.assertIn(token, text)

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

    def test_on_demand_ux_workflow_in_orchestrating_and_final_review(self):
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
            self.assertIn(token, orch, f"orchestrating-plans 缺少按需 UX 契约: {token}")
        self.assertIn("需求梳理师", orch)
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
