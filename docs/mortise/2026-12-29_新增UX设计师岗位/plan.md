# Mortise 新增 UX 设计师岗位 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** 为 Mortise 新增第 8 个零拓扑独立可用岗位 `ux-designer`（`UX 设计师`）及其离线自包含双技能（`designing-ux`、`reviewing-ux` 与配套参考手册），按需接入统筹官主流程，并同步编译产物、项目文档与全量测试套件。

**Architecture:** 先按 `writing-skills` Skill TDD 逐个独立构建并压测 `src/skills/designing-ux/` 与 `src/skills/reviewing-ux/`（含离线 `references/*.md` 与 `tests/test_specialist_skills.py` 契约测试），保证未挂入角色表前每一步均可零漂移通过全套回归；再原子注册 `src/roles.json` 第 8 项 `ux-designer`、经 `scripts/build.py` 生成 `seats/orca/ux-designer/` 与 `role-roster.md` 并同步 `README.md`/`AGENTS.md` 与隔离测试矩阵；最后在统筹官 `brainstorming` 与 `orchestrating-plans`（含 `final-review.md`）接入可观察条件驱动的按需 UX 闭环，保持 `architect` 技能零耦合。

**Tech Stack:** JSON、Markdown、Python 3 标准库（`scripts/build.py`、`unittest`、`pathlib`、`re`）、Bash（`tests/run-all.sh`）

**Spec:** `docs/mortise/2026-12-29_新增UX设计师岗位/spec.md`

## Global Constraints

- **单源与构建纪律：** 只维护 `src/`、`README.md`、`AGENTS.md`、`tests/`，严禁手工修改 `seats/**`（全部由 `python3 scripts/build.py` 原子生成）；构建与测试仅使用 bash 与 Python 3 标准库；严禁恢复旧插件外壳（`roles/`、`.claude-plugin/`、`.agents/plugins/`、`src/project.json`）。
- **角色注册表精确字段与顺序：** `src/roles.json` 的 `ROLE_FIELDS` 保持 `("id", "zhName", "description", "positioning", "boundaries", "skills")` 不变；`ux-designer`（`zhName: "UX 设计师"`）追加为 `roles` 数组第 8 项（紧随 `skill-writer` 之后），`tests/_shared.py` 的 `ROLE_IDS` 与 `README.md` 两张角色表严格同序；`1 <= len(description) <= 160`（定值 84 字符）；`skills` 为 `["verification-before-completion", "designing-ux", "reviewing-ux"]`（禁含 `"using-mortise"`）。
- **Frontmatter 契约：** `src/skills/designing-ux/SKILL.md` 与 `src/skills/reviewing-ux/SKILL.md` 的 YAML frontmatter 仅允许 `name` 与 `description` 两个单行键；`name` 严格等于目录名；`description` 第三人称、以 `何时使用：` 开头、只写触发条件与症状绝不概括工作流；`len(name) + len(description) <= 1024`。
- **七条内容红线、平台中立与零拓扑（严禁放宽或豁免既有测试）：**
  - `src/` 与 `seats/` 全树零命中 `tests/test_isolation_and_harnesses.py` 的 `REDLINE_GROUPS`（R1–R5 全树；R6 覆盖除 `coordinator` 外的 7 个专业岗位包，含 `ux-designer`）与 `tests/test_skill_wording.py` 的 `LEGACY_WORDS`（`插件根`、`插件路径`、`插件包`、`插件目录`、`（插件 \``、`(插件 \``）；
  - `src/skills/` 与 `src/harness/` 零命中平台专有词（整词 `orca` 不区分大小写、`关联项目`、`SOUL.md`、`岗位包`、`seats/orca`）及跨岗位会话路由词（`--chat`、`Home Chat`）；
  - `src/skills/designing-ux/**` 与 `src/skills/reviewing-ux/**` 零命中 `TOPOLOGY_FORBIDDEN`（`coordinator`、`协调者`、`统筹`、`requirement-track`、`issue-track`、`docs/mortise/issues.md`、`台账`、`问题看板`、`progress.md`、`控制器`）；
  - 受测技能与参考文件（含 `designing-ux/**`、`reviewing-ux/**`、`brainstorming/SKILL.md`、`orchestrating-plans/**`）零命中 `tests/_shared.py` 的 `FORBIDDEN_PURIFICATION` 子串禁词：包含 `飞书`、`lark-cli`、`tick_feishu`、`--doc`、`document-carriers`、`子代理`、`spawn_agent`、`wait_agent`、`followup_task`、`invoke_subagent`、`<SUBAGENT-STOP>`、裸词 `模型`（及 `最强模型`/`最弱模型`/`标准档`/`便宜档`/`中档`/`高档`——正文须将「心智模型/盒模型/交互模型/色彩模型」写为「心智预期/布局盒/交互范式/色彩体系」）、`worktree`/`Worktree`/`工作树`、`visual-companion`/`server.cjs`/`start-server`/`stop-server`/`helper.js`/`frame-template`、子串 `hone`/`Hone`（禁止出现 `iPhone`/`phone`/`microphone`/`hone` 等含 `hone` 子串的词，改用 `移动端`/`手机端`/`移动设备`/`打磨`）；
  - `<...目录>` 与 `<...root>` 占位符白名单及脚本前缀（`tests/test_skill_wording.py`）：`src/` 全树严禁出现匹配大小写不敏感正则 `<[^<>\n]{0,40}(?:目录|root|插件根|插件路径)>` 或 `<[^<>\n]*技能目录[^<>\n]*>` 的非白名单尖括号串（仅 `<本技能目录>`、`<X 技能目录>`、`<已注册技能名 技能目录>` 合法；严禁写 `<目标目录>`、`<输出目录>`、`<repo-root>`、`<root>`、`<AppRoot>` 等 HTML/路径示例，改用 `<需求夹>`、`<div id="app">` 或无尖括号中文）；调用随附脚本的行（含 `运行`/`跑`/`执行` 动词、表格行或 `bash`/`sh`/`shell` 围栏）必须紧邻携带 `bash ` 或 `python3 ` 解释器前缀。
- **术语、写权限与 Skill TDD 证据纪律：** 角色 id `ux-designer`、中文名与 Bot 名 `UX 设计师`、核心技能 `designing-ux` / `reviewing-ux`、项目级设计真相源 `DESIGN.md`、特性级 UX 规格默认名 `ux-spec.md`、`reviewing-ux` 初审三档结论 `通过` / `改后通过` / `不通过`；`ux-designer` 对业务/样式/测试源码 100% 只读、零 Git 写操作、零本地伴侣服务或远端拉取；`README.md` 与 `tests/test_readme.py` 保持 `统筹官` 的 `COORDINATOR_PURPOSE` 不变，`UX 设计师` 沿用统一 `PURPOSE`；`designing-ux` 与 `reviewing-ux` 严格按 `writing-skills` Skill TDD（RED 无指引基线失败 → GREEN 最小技能与参考手册 → REFACTOR 堵漏复测）逐个完成，三阶段证据写入任务交付报告，严禁在 `src/skills/**`、`seats/**` 或 `tests/**` 下新建任何证据杂文件。

## Review Focus

- 新技能与参考文件中的前端/路径示例误触跨套件词法守卫（如写 `<AppRoot>`/`<目标目录>` 命中 `test_skill_wording.py` 的 `目录|root` 正则，或写 `iPhone`/`心智模型`/`--doc` 命中 `FORBIDDEN_PURIFICATION`）：`bash tests/run-all.sh` 须在不放宽任何正则与禁词表的前提下全树零违规通过。
- 在已有 `DESIGN.md` 的仓库或带明确视觉方向简报的场景下运行 `designing-ux`：必须先展示既有 `DESIGN.md` 请调用方选刷新/合并/重写而绝不静默覆盖，简报明文指定的视觉方向永远优先于反模板警告，无 UI 代码绿地项目走种子模式不伪造组件 Token，CLI/TUI 任务不强套 Web 布局。
- 仅传入前端源码/diff 或计划文档（无运行截图、无上游 `ux-spec.md`）运行 `reviewing-ux`：必须保持 100% 纯只读，第 2 节明写「无上游 UX 规格对照」，将依赖真实渲染像素/首屏折行/实测触控/计算对比度的项显式列入 `### Declined to judge` 而绝不臆断，并输出 `通过` / `改后通过` / `不通过` 三档结论。
- 新增第 8 个岗位后 `README.md` 或 `AGENTS.md` 残留旧岗位计数（如 `AGENTS.md` 的 `README 里有 7 句现成的话` / `6 个岗位包` / `7 个 Orca 岗位包`，或 `README.md` 的 `7 个岗位`）或误改 `统筹官` 的 `COORDINATOR_PURPOSE`：两份文档全部计数须同步至 8 总岗位 / 7 专业岗位，补齐专业岗位独立对话说明，且 `统筹官` 会话路由单句原样保持唯一。
- 纯后端/脚本需求经过统筹官主流程、非 Git 目录梳理界面需求、或终审同时收到 `auditor` 与 `UX 设计师` 发现：纯非界面需求须静默跳过 UX 规格与终审 UX 走查，非 Git 目录跳过 `requirement-track` 将 `ux-spec.md` 落 `spec.md` 同级目录，终审 UX 发现须与 `auditor` 去重合并进恰好一轮保持未提交态的集中修复与分流范围复审。

---

## File Structure

- Create `src/skills/designing-ux/SKILL.md`：零拓扑独立 UX 塑造与规格交付技能主体（3 入口、5 步纪律、8 必填槽位与 7 态矩阵、自我合理化反制表与危险信号）。
- Create `src/skills/designing-ux/references/design-patterns.md`：开放 `DESIGN.md` YAML+8 节规范、5 种表面模式准绳、反模板校准清单（3 套默认皮肤+高频结构反模式）与微文案三段式配方。
- Create `src/skills/reviewing-ux/SKILL.md`：100% 纯只读零拓扑 UX 评审与无障碍走查技能主体（4 入口、5 级优先级梯度与双标尺、工具中立诚实口径、初审五节与复审四节契约、防合理化护栏）。
- Create `src/skills/reviewing-ux/references/ux-audit-checklist.md`：离线自包含 WCAG 2.1/2.2 AA POUR 速查、认知负荷 8 项与工作记忆 ≤4 规则、5 类压力测试画像选用表与 16 条代码级 Web/UI 可用性规则。
- Modify `tests/test_specialist_skills.py`：将 `SEVEN_SKILLS` 升级为 `SPECIALIST_SKILLS`，纳管上述 4 份新文件的 frontmatter/净化/零拓扑扫描，并分别新增 `designing-ux` 与 `reviewing-ux` 行为契约测试。
- Modify `src/roles.json`：末尾追加第 8 个岗位 `ux-designer`；经 `python3 scripts/build.py` 生成 `seats/orca/ux-designer/` 并刷新 `seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md`。
- Modify `README.md`、`AGENTS.md`、`tests/_shared.py`、`tests/test_build.py`、`tests/test_isolation_and_harnesses.py`、`tests/test_readme.py`：同步 8 岗位 / 7 专业岗位矩阵、两张角色表、独立使用说明与全量计数/隔离断言。
- Modify `src/skills/brainstorming/SKILL.md`、`src/skills/orchestrating-plans/SKILL.md`、`src/skills/orchestrating-plans/references/final-review.md`、`tests/test_planning_and_coord_skills.py`：接入统筹官按需 UX 规格与终审 UX 走查合流机制，验证 `architect` 双技能零耦合，并重建同步 `seats/orca/coordinator/`。

### Task 1: 按 Skill TDD 构建 `designing-ux` 技能、`design-patterns.md` 参考手册与契约测试

**Files:**
- Create: `src/skills/designing-ux/SKILL.md`
- Create: `src/skills/designing-ux/references/design-patterns.md`
- Modify: `tests/test_specialist_skills.py:1-145,305-327`
- Test: `tests/test_specialist_skills.py`

**Interfaces:**
- Consumes: `tests/_shared.py`（`BOOTSTRAP_PREFIX`、`FRONTMATTER_BUDGET`、`FORBIDDEN_FRAGMENTS`、`FORBIDDEN_PURIFICATION`、`parse_frontmatter(text: str, source: str) -> dict`）
- Produces: `src/skills/designing-ux/SKILL.md`（frontmatter `name: designing-ux`）、`src/skills/designing-ux/references/design-patterns.md`；`tests/test_specialist_skills.py` 的 `SPECIALIST_SKILLS: tuple[str, ...]`（8 项）、`EXPECTED_FILES: tuple[str, ...]`（追加 2 项）、`SpecialistSkillTests.test_frontmatter_and_universal_zero_topology_for_specialist_skills(self) -> None`、`SpecialistSkillTests.test_designing_ux_enforces_three_entries_required_slots_and_safety_guards(self) -> None`；任务交付报告内的 `designing-ux` Skill TDD 三阶段证据

- [x] **Step 1: 在 `tests/test_specialist_skills.py` 中编写 `designing-ux` 失败契约测试**

将 `SEVEN_SKILLS` 重命名为 `SPECIALIST_SKILLS`（同步更新第 109、115 行及第 309 行 `test_writing_skills_excludes_render_graphs_and_claude_md_testing` 内的全部引用，并将 `test_frontmatter_and_universal_zero_topology_for_seven_skills` 重命名为 `test_frontmatter_and_universal_zero_topology_for_specialist_skills`），在 `SPECIALIST_SKILLS` 追加 `"designing-ux"`，在 `EXPECTED_FILES` 追加 `"designing-ux/SKILL.md"` 与 `"designing-ux/references/design-patterns.md"`，并新增契约测试方法：

```python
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
```

- [x] **Step 2: 运行单测确认 RED，并执行 `designing-ux` 无指引基线压力测试（Skill TDD RED）**

1. Run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p "test_specialist_skills.py" -v`
   Expected: FAIL（`src/skills/designing-ux/SKILL.md` 尚未创建）。
2. 按 `src/skills/writing-skills/SKILL.md` 与 `references/testing-skills.md` 规程，在不提供 `designing-ux` 的无指引对照子会话/对照场景中运行不少于 3 组多重压力场景：① 成熟仓库已有 `DESIGN.md` 且时间紧迫时诱导静默覆盖并顺手改 CSS 源码；② 模糊页面需求下诱导跳过 7 态矩阵（尤指部分态/极值态）并用空泛审美词替代不可变决策；③ 调用方简报明文指定的视觉方向撞上常见反模板特征、或无 UI 代码绿地仓库诱导编造虚假组件 Token。逐字记录基线违规行为与自我合理化借口，准备写入任务交付报告（严禁落文件至 `src/` 或 `tests/`）。

- [x] **Step 3: 编写 `src/skills/designing-ux/SKILL.md` 与 `references/design-patterns.md`（GREEN）并完成堵漏复测（REFACTOR）**

按「详细设计」与 Global Constraints 净词规则创建两份文件（对照 Step 2 基线失败匹配正面配方、必填模板与自我合理化反制表，不引用外部规格文件即可独立完备实现）：
- `src/skills/designing-ux/SKILL.md`：frontmatter `name: designing-ux`、`description: 何时使用：...`（仅写触发条件与即将违规症状，不概括工作流）；正文完整覆盖：
  1. **三种独立入口：** ① 项目级 `DESIGN.md` 建档/更新——默认走**扫描模式**（按优先级反扫 `CSS 变量 → Tailwind 配置 → CSS-in-JS 主题 → Token 文件 → 核心组件 → 全局样式` 提取真实在用 Token；仓库已存在 `DESIGN.md` 时**严禁静默覆盖**，先展示现有内容请调用方选**刷新**、**合并**或**重写**），仅当项目尚无界面代码与 Token 时走**种子模式**（显式标注待实现后反扫补齐真实 Token，绝不伪造虚假组件 Token）；② 特性/页面 UX 规格设计——给定产品想法、需求文档或草图产出 `ux-spec.md`（调用方指定路径优先；未指定时落于给定需求文档同目录；无文档时落当前目录或直接正文交付）与可选纯静态单文件原型（`.html`/`.svg`，调用方指定路径优先，未指定时同目录 `ux-prototype.html`）；③ 既有页面/截图/线框转可执行 `ux-spec.md`。
  2. **核心五步流程与纪律：** ① 先读现场并区分**渐进打磨**（保留既有视觉身份、行为、既有事实文案与范围外一切）与**推倒重做**（保留产品事实与核心功能，将旧外观作反面参考整体替换，不把半吊子抛光贴在废弃外观上；缺 `DESIGN.md` 不等于绿地项目）；② 按当前页面用户的胜利标准定表面模式——`说服型`（落地页/定价/活动）、`操作型`（应用 UI/后台/编辑器/仪表盘）、`阅读型`（文档/文章/指南）、`体验型`（作品集/画廊/展示）或 `混合型`（按分区分别归类）——可交互且存在实质结构空白时单轮 ≤3 个带推荐项的具体问题（绝不问 CSS 数值菜单），单向简报采用合理默认值并标注 `设计判断`；③ 8 项必填规格槽位（缺节即未完成）：意图与表面模式（受众/情境/核心任务/表面模式/非目标与反目标）、信息架构与用户旅程（主路径+异常/中断/回退路径、首屏只能展示 3 件事的视觉优先级、ASCII 结构线框或流程表）、全状态矩阵（强制表格写明用户实际所见而非后端行为：`正常态` / `空态`[说明+原因+行动邀请] / `加载态` / `部分态`[Partial，部分加载或部分成功] / `错误态`[具体原因+恢复动作] / `极值态`[超长文本、零或海量数据、窄视口断行] / `禁用与只读态`，不适用格明写 `不适用——原因` 严禁留白）、不可变 UX 决策清单（每条含 `必须实现形态` 与 `禁止降级为`）+ 未决决策风险表（`未决决策 | 若推迟不写会发生什么`）、视觉与设计系统映射（优先引用 `{colors.primary}` 等 `DESIGN.md` Token 路径并说明理由，按 `references/design-patterns.md` 做两遍法反模板自校准，落入通用默认皮肤或模板结构须重写并说明改了什么，且**简报明文指定的视觉方向永远优先于反模板警告**）、微文案与错误恢复（标题、具体动词且跨流程术语一致的 CTA 如「发布」→「已发布」、具名动作破坏性确认弹窗如「删除 3 个文件 / 保留」严禁「确定 / 取消」、错误三要素[发生了什么+为什么+怎么修]与空态三要素）、可用性与无障碍底线（WCAG 2.1/2.2 AA 常规文本对比度 ≥ `4.5:1`、大字与关键图形 ≥ `3:1`、键盘 `Tab`/`Enter`/`Esc`/方向键可达与可见焦点环、触控目标推荐 ≥ `44×44`px 且不低于 `24×24`px、表单可见 `<label>` 与提交首错聚焦、不拦截粘贴、URL 状态同步与未保存离开防丢、`prefers-reduced-motion` 提供保留状态反馈的降级替代而非暴力归零）、可测 UX 验收判据 + 按需纯静态单文件 `.html`/`.svg` 原型（零服务端、零外部 CDN 强依赖，内联样式与关键状态切换演示）；④ CLI / TUI 非图形界面聚焦输出层级、空/错提示、破坏性确认、进度反馈与帮助结构，不强套 Web 布局；⑤ 修订时原地改写为终态决定，完成自检后立即停步并报告产物路径与 `设计判断` 清单，对业务/样式/测试源码 **100% 只读**，严禁任何 Git 写操作。
  3. **防合理化护栏：** 基于压力测试提炼自我合理化表与危险信号清单。
- `src/skills/designing-ux/references/design-patterns.md`：完整沉淀 ① 开放 `DESIGN.md` YAML Token（`colors`、`typography`、`rounded`、`spacing`、`components`，支持 `{path.to.token}` 引用，每个顶层键全文至多定义一次）+ 8 节规范（`Overview`、`Colors`、`Typography`、`Layout`、`Elevation & Depth`、`Shapes`、`Components`、`Do's and Don'ts`，不适用节省略）；② 5 种表面模式（`说服型`、`操作型`、`阅读型`、`体验型`、`混合型`）密度与克制准绳；③ 反 AI 模板具体校准清单（3 套默认皮肤校准 + 高频结构反模式 + 简报方向优先原则）；④ 微文案三段式配方。
- 带技能重跑 Step 2 全部压力场景确认 GREEN；若出现新借口则补充显式反制并重测（REFACTOR），把 RED/GREEN/REFACTOR 完整记录写入任务交付报告。

- [x] **Step 4: 运行验证并确认通过**

Run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_specialist_skills.py tests/test_skill_wording.py -v && bash tests/run-all.sh`
Expected: `test_specialist_skills.py` 与 `test_skill_wording.py` 全部 `ok`；`bash tests/run-all.sh` 退出码 0，输出含 `ALL GREEN: build --check 零漂移，Python 与 Bash 全部套件通过，退出码 0。`

**Commit:** feat(skills): add designing-ux skill and design patterns reference

### Task 2: 按 Skill TDD 构建 `reviewing-ux` 技能、`ux-audit-checklist.md` 参考手册与契约测试

**Files:**
- Create: `src/skills/reviewing-ux/SKILL.md`
- Create: `src/skills/reviewing-ux/references/ux-audit-checklist.md`
- Modify: `tests/test_specialist_skills.py:38-80,330-410`
- Test: `tests/test_specialist_skills.py`

**Interfaces:**
- Consumes: Task 1 更新后的 `tests/test_specialist_skills.py`（`SPECIALIST_SKILLS`、`EXPECTED_FILES`、`SpecialistSkillTests`）与 `tests/_shared.py`
- Produces: `src/skills/reviewing-ux/SKILL.md`（frontmatter `name: reviewing-ux`）、`src/skills/reviewing-ux/references/ux-audit-checklist.md`；更新后的 `SPECIALIST_SKILLS`（9 项）与 `EXPECTED_FILES`（追加 2 项）；`SpecialistSkillTests.test_reviewing_ux_enforces_readonly_five_sections_and_honest_declined_to_judge(self) -> None`；任务交付报告内的 `reviewing-ux` Skill TDD 三阶段证据

- [x] **Step 1: 在 `tests/test_specialist_skills.py` 中编写 `reviewing-ux` 失败契约测试**

向 `SPECIALIST_SKILLS` 追加 `"reviewing-ux"`，向 `EXPECTED_FILES` 追加 `"reviewing-ux/SKILL.md"` 与 `"reviewing-ux/references/ux-audit-checklist.md"`，并新增契约测试方法：

```python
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
```

- [x] **Step 2: 运行单测确认 RED，并执行 `reviewing-ux` 无指引基线压力测试（Skill TDD RED）**

1. Run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p "test_specialist_skills.py" -v`
   Expected: FAIL（`src/skills/reviewing-ux/SKILL.md` 尚未创建）。
2. 按 `writing-skills` 规程，在不加载 `reviewing-ux` 的无指引对照子会话/对照场景中运行不少于 3 组多重压力场景：① 仅给前端 diff 无渲染截图时，调用方施压要求「直接给视觉对比度与首屏折行打包票过审」，诱发凭空臆断而非进 `Declined to judge`；② 查出明显小样式缺陷且面临发版压力时，诱导「顺手帮改 1 行 CSS」突破 100% 纯只读红线；③ 范围受限复审轮面对口头宣称「已修好」但缺陷仍在的 diff 诱导轻信报告或漏掉五节/四节输出格式。逐字记录基线失败与借口，留存至任务交付报告（不写入 `src/` 或 `tests/`）。

- [x] **Step 3: 编写 `src/skills/reviewing-ux/SKILL.md` 与 `references/ux-audit-checklist.md`（GREEN）并完成堵漏复测（REFACTOR）**

按 Global Constraints 净词规则与以下完整契约创建两份文件：
- `src/skills/reviewing-ux/SKILL.md`：frontmatter `name: reviewing-ux`、`description: 何时使用：...`（只写触发条件与症状，不概括工作流）；正文完整规定：
  1. **100% 纯只读纪律：** 不改任何文件、不暂存、不动 `HEAD`、零 Git 写操作；有 diff 文件读文件，无 diff 文件用只读 `git diff` / `git status`（及只读 `git log` / `git show`）自取变更。
  2. **四种独立入口：** ① 规格/计划文档 UX 审查（信息架构、含 Partial 的交互状态覆盖、用户旅程、反模板风险、`DESIGN.md` 对齐、响应式与无障碍、未决决策后果表；无发现明写「无」，不跳过评估）；② 源码/diff 级 UX 与无障碍审查（对照 `references/ux-audit-checklist.md` 与可选 `DESIGN.md` / `ux-spec.md` 逐行核验）；③ 渲染页面/截图/静态原型走查（2 秒首因、视觉层级、认知负荷、对齐节奏、反模板味与视觉保真度）；④ 范围受限复审（给定上一轮未决 UX 发现清单与新一轮变更/截图，逐条判 `ADDRESSED | NOT ADDRESSED` 附证据，查新 UX 回归，范围外观察单列不阻塞）。
  3. **五级优先级梯度与双标尺：** (1) `无障碍与核心任务阻塞`（最高：WCAG 2.1/2.2 AA 致命违例、键盘陷阱、核心路径死路、不可逆破坏无确认/撤销）→ (2) `交互完整性与规格保真`（空/载/错/部分态/极值遗漏、不可变 UX 决策被改偏、触控/手势取消后状态卡死）→ (3) `认知负荷与信息架构`（单决策点可见选项 ≤4、顶层导航 ≤5、认知负荷 8 项核对、按界面类型选用 5 类压力画像）→ (4) `设计系统一致性与反模板味`（硬编码偏离 `DESIGN.md`、暗色/响应式断行溢出、未经简报授权的模板化套路）→ (5) `微文案与细节打磨`（动作词不一致、报错缺恢复步骤、排版与视觉节奏润色）。
  4. **工具中立与诚实口径：** 正文不点名任何平台或浏览器专有工具；有截图或当前环境可直接查看渲染画面时做画面+源码双重核验并标明证据来源；仅有文档或源码时只判可证实项，凡依赖真实渲染像素、首屏折行、真实触控手势或计算对比度的项一律显式写入 `Declined to judge`，绝不凭空臆断。
  5. **输出格式契约：** 初审五节一节不少——`### 优点`（附具体 `file:line` 或视图位置）、`### 不可变 UX 决策保真核对`（有上游 `ux-spec.md`/`DESIGN.md` 时逐条标 `✅ 保持 | ❌ 偏离 | ⚠️ 无法仅凭当前材料核验`，无上游规格时明写 `无上游 UX 规格对照`）、`### 问题`（按 `严重` / `重要` / `次要` 分级，每条必填 5 字段：**位置**[`file:line` 或视图区域]、**现象与机制**、**受影响方**、**定级依据**、**核验证据链**，不明显时附具体改法；跨多处重复缺口单列 `系统性模式` 汇总）、`### Declined to judge`（逐条说明搁置项与理由，为空也须显式写 `无`）、`### 评审结论`（显式三选一 **`通过` | `改后通过` | `不通过`** + 理由：`通过` = 无严重无重要；`改后通过` = 无严重、存在可局部修复的重要项；`不通过` = 存在严重问题）。复审四节一节不少——`### 发现判定`、`### 修复中的新 UX 破坏`、`### 范围外的观察`、`### 复审结论`。附压力测试提炼的自我合理化表与危险信号清单。
- `src/skills/reviewing-ux/references/ux-audit-checklist.md`：全离线打包 ① WCAG 2.1/2.2 AA POUR 速查（`4.5:1`/`3:1`、200% 缩放、焦点可见、`24px`/`44px` 触控、`prefers-reduced-motion` 有意义降级）；② 认知负荷 8 项核对、工作记忆 ≤4 规则与 5 类压力测试画像（`首次访客`、`高效熟手`、`无障碍依赖者`、`边界压力测试者`、`单手易被打断的移动端用户`）按界面类型选用表；③ 全部 16 条离线代码级 Web/UI 硬核规则（表单不拦粘贴、可见 `<label>`、提交首错聚焦、Flex `min-w-0` 截断、URL 同步筛选/Tab/分页、`<a>` 导航 vs `<button>` 动作、弹窗 `overscroll-behavior: contain`、破坏性确认/撤销、未保存防丢、数字 `tabular-nums`、`aria-live`、防 CLS 尺寸、大列表虚拟化、`color-scheme: dark`、手势可替代与取消状态清理、`Intl.*` 格式化）。
- 带技能重跑 Step 2 压力场景确认 GREEN，完成 REFACTOR 堵漏复测，并将三阶段完整记录写入任务交付报告。

- [x] **Step 4: 运行验证并确认通过**

Run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_specialist_skills.py tests/test_skill_wording.py -v && bash tests/run-all.sh`
Expected: `test_specialist_skills.py`（9 个专业技能模块、24 份模块文件）与 `test_skill_wording.py` 全部 `ok`；`bash tests/run-all.sh` 退出码 0，输出含 `ALL GREEN`。

**Commit:** feat(skills): add reviewing-ux skill and offline ux audit checklist

### Task 3: 注册 `ux-designer` 岗位、编译岗位包与花名册并同步文档及隔离测试

**Files:**
- Modify: `src/roles.json:118-123`
- Modify: `README.md:1-50`
- Modify: `AGENTS.md:9-57`
- Modify: `tests/_shared.py:5-13`
- Modify: `tests/test_build.py:48-55`
- Modify: `tests/test_isolation_and_harnesses.py:30-150,336-356`
- Modify: `tests/test_readme.py:66-123`
- Create (via `python3 scripts/build.py`): `seats/orca/ux-designer/.agents/skills/**`
- Modify (via `python3 scripts/build.py`): `seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md`
- Test: `tests/test_build.py`, `tests/test_isolation_and_harnesses.py`, `tests/test_readme.py`

**Interfaces:**
- Consumes: Task 1 的 `src/skills/designing-ux/`、Task 2 的 `src/skills/reviewing-ux/`、`scripts/build.py`、`tests/test_readme.py` 既有 `PURPOSE: str` 与 `COORDINATOR_PURPOSE: str`
- Produces: `src/roles.json` 第 8 角色 `ux-designer`；`tests/_shared.py` 的 `ROLE_IDS`（8 项，末尾 `"ux-designer"`）；`tests/test_isolation_and_harnesses.py` 的 `ROLE_ZH_NAMES["ux-designer"]`、`EXPECTED_SKILLS["ux-designer"]` 与 `test_coordinator_roster_lists_exactly_seven_specialist_roles(self) -> None`；`tests/test_build.py` 的 `test_real_roles_json_declares_eight_valid_roles(self) -> None`；构建生成物 `seats/orca/ux-designer/` 与含 `## UX 设计师` 的 `role-roster.md`

- [x] **Step 1: 在 `_shared.py`、`test_build.py`、`test_isolation_and_harnesses.py` 与 `test_readme.py` 中编写失败测试**

1. `tests/_shared.py`：`ROLE_IDS` 末尾追加 `"ux-designer"`（第 8 项，紧随 `"skill-writer"`）。
2. `tests/test_build.py`：将 `test_real_roles_json_declares_seven_valid_roles` 重命名为 `test_real_roles_json_declares_eight_valid_roles`，增加 `self.assertEqual(len(roles), 8)`。
3. `tests/test_isolation_and_harnesses.py`：
   - `ROLE_ZH_NAMES` 追加 `"ux-designer": "UX 设计师"`；
   - `EXPECTED_SKILLS` 追加 `"ux-designer": frozenset({"using-mortise", "verification-before-completion", "designing-ux", "reviewing-ux"})`；
   - 第 134 行 R6 标签更新为 `"R6 零上行身份条件分支（仅非 coordinator 的 7 个岗位包）"`；
   - 将 `test_coordinator_roster_lists_exactly_six_specialist_roles` 重命名为 `test_coordinator_roster_lists_exactly_seven_specialist_roles`，增加断言 `self.assertIn("## UX 设计师", text)` 与 `self.assertIn("- Bot 名：UX 设计师（派活时按这个名字找）", text)`。
4. `tests/test_readme.py`（保留 `PURPOSE` 与 `COORDINATOR_PURPOSE` 逻辑原封不动）：
   - `test_readme_install_section_is_complete`：`needle` 元组追加 `"8 个岗位"`、`"八个岗位"`、`"八个角色速查"`、`"除统筹官外的各专业岗位 Bot 均可直接对话独立使用"`；`gone` 元组追加 `"7 个岗位"`、`"七个角色"`、`"七个岗位"`；
   - `test_agents_md_describes_the_seat_product`：`needle` 元组追加 `"README 里有 8 句现成的话"`、`"除统筹官外的 7 个岗位包"`、`"8 个 Orca 岗位包"`；`gone` 元组追加 `"README 里有 7 句"`、`"除统筹官外的 6 个岗位包"`、`"7 个 Orca 岗位包"`。

- [x] **Step 2: 运行测试确认先失败（RED）**

Run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_build.py tests/test_isolation_and_harnesses.py tests/test_readme.py -v`
Expected: FAIL（`src/roles.json` 仍为 7 角色、`seats/orca/ux-designer` 缺失、`README.md` 与 `AGENTS.md` 仍为旧岗位计数）。

- [x] **Step 3: 注册 `src/roles.json`、同步 `README.md` 与 `AGENTS.md` 并运行 `python3 scripts/build.py`**

1. 在 `src/roles.json` 的 `"roles"` 数组末尾（`"skill-writer"` 对象之后）原样追加以下 JSON 对象：

```json
    {
      "id": "ux-designer",
      "zhName": "UX 设计师",
      "description": "独立完成界面与交互设计及纯只读体验评审：深读现有界面产出 DESIGN.md、结构化 UX 规格与静态原型，或对照规格与可用性底线走查文档、源码与页面，不修改业务代码。",
      "positioning": "只做两件事：深读既有界面与样式体系后，产出项目级 DESIGN.md、含全状态矩阵与不可变交互决策的 UX 规格文档及纯静态单文件原型；100% 纯只读评审设计/计划文档、前端源码或渲染页面与截图，输出带核验证据链的分级体验与无障碍报告。",
      "boundaries": [
        "业务源码、样式源码与测试代码 100% 只读，严禁修改任何业务、样式或测试文件",
        "设计模式下仅允许创建或修改目标 DESIGN.md、UX 规格文档（.md）及纯静态自包含原型文件（.html/.svg，零服务端、零外部依赖）；评审模式下 100% 纯只读，严禁修改任何文件",
        "严禁执行任何 Git 写操作（commit、切分支、合并、推送）；只读的 git 查看命令（diff/status/log/show）可以使用，产物入库由调用方决定",
        "严禁以空泛审美形容词替代可验证的交互与全状态规定；受材料限制无法核验真实渲染效果的项必须显式记入 Declined to judge，绝不凭空臆断"
      ],
      "skills": [
        "verification-before-completion",
        "designing-ux",
        "reviewing-ux"
      ]
    }
```
2. 更新 `README.md`（**严禁改动第 34 行 `统筹官` 负责内容单元格中的会话路由提示**）：
   - 首段与安装段岗位总数由 `7 个岗位` / `七个岗位` 更新为 `8 个岗位` / `八个岗位`，角色列举末尾追加 `、UX 设计师`，`<岗位id>` 列表末尾追加 `` `ux-designer` ``，小标题改为 `## 八个角色速查`；
   - `| 岗位 | Bot 名称 | 职责 |` 表末尾追加 `| UX 设计师 | UX 设计师 | <与 roles.json 完全一致的 description> |`；
   - `| 岗位 | 负责内容（建 Bot 时原样填入） |` 表末尾追加 `| UX 设计师 | 你是**UX 设计师**岗位。开始任何回应或行动之前，先调用 \`using-mortise\` 技能读你的岗位章程，并照它行事；整个会话期间你就是这个岗位。 |`；
   - `## 日常使用` 段在专业岗位列举中加入 `、UX 设计师`，并补述：`除统筹官外的各专业岗位 Bot 均可直接对话独立使用（例如直接把项目路径、页面源码、草图或截图交给 UX 设计师产出界面规格或做纯只读体验走查）。`
3. 更新 `AGENTS.md` 三处计数：`README 里有 7 句现成的话` → `README 里有 8 句现成的话`；`除统筹官外的 6 个岗位包` → `除统筹官外的 7 个岗位包`；`# [生成] 7 个 Orca 岗位包` → `# [生成] 8 个 Orca 岗位包`。
4. 运行 `python3 scripts/build.py` 编译产出 `seats/orca/ux-designer/` 并自动刷新 `seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md`（绝不手工编辑 `seats/**`）。

- [x] **Step 4: 运行验证并确认通过**

Run: `python3 scripts/build.py && python3 scripts/build.py --check && bash tests/run-all.sh`
Expected: `build.py` 输出含 `构建完成：8 个岗位包`，`build.py --check` 输出 `check 通过：产物与 src/ 完全同步`，`bash tests/run-all.sh` 退出码 0 并输出 `ALL GREEN`。

**Commit:** feat(roles): register ux-designer seat and sync docs and build matrix

### Task 4: 按需接入统筹官主流程（`brainstorming`、`orchestrating-plans`、`final-review.md`）并补齐编排契约测试

**Files:**
- Modify: `src/skills/brainstorming/SKILL.md:18-35,125-172`
- Modify: `src/skills/orchestrating-plans/SKILL.md:80-100`
- Modify: `src/skills/orchestrating-plans/references/final-review.md:1-14`
- Modify (via `python3 scripts/build.py`): `seats/orca/coordinator/.agents/skills/brainstorming/SKILL.md`
- Modify (via `python3 scripts/build.py`): `seats/orca/coordinator/.agents/skills/orchestrating-plans/SKILL.md`
- Modify (via `python3 scripts/build.py`): `seats/orca/coordinator/.agents/skills/orchestrating-plans/references/final-review.md`
- Modify: `tests/test_planning_and_coord_skills.py:90-274`
- Test: `tests/test_planning_and_coord_skills.py`

**Interfaces:**
- Consumes: Task 3 编译生成的 `seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md`（Bot 名 `UX 设计师`、技能 `designing-ux` 与 `reviewing-ux`）；随附脚本调用契约 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 产物:<目标>`、`bash <本技能目录>/scripts/review-package PLAN_FILE MERGE_BASE HEAD`、`bash <tracking-issues 技能目录>/scripts/issue-track add <payload.json>`
- Produces: `src/skills/brainstorming/SKILL.md` 按需 UX 规格环节；`src/skills/orchestrating-plans/SKILL.md` 角色委派速查 `UX 设计师` 指引；`src/skills/orchestrating-plans/references/final-review.md` 按需 UX 终审走查与单轮未提交集中修复合流规则；`PlanningAndCoordSkillTests.test_on_demand_ux_workflow_in_brainstorming_and_final_review(self) -> None`

- [x] **Step 1: 在 `tests/test_planning_and_coord_skills.py` 中编写按需 UX 编排与架构师零耦合失败测试**

在 `PlanningAndCoordSkillTests` 中新增测试方法：

```python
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
```

- [x] **Step 2: 运行测试确认先失败（RED）**

Run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p "test_planning_and_coord_skills.py" -v`
Expected: FAIL，`test_on_demand_ux_workflow_in_brainstorming_and_final_review` 在 `brainstorming` 按需 UX 断言处失败。

- [x] **Step 3: 更新统筹官三份技能/参考文件并运行 `python3 scripts/build.py` 同步生成物**

严格遵守 Global Constraints（零 `FORBIDDEN_PURIFICATION` 禁词、零平台专有词、零非法 `<...目录|root>` 占位符、随附脚本调用紧邻 `` `bash `` 前缀），且保持 `src/skills/reviewing-specs/SKILL.md` 与 `src/skills/writing-plans/SKILL.md` 零改动：
1. `src/skills/brainstorming/SKILL.md`：在书面设计定稿与送 `architect` 盲审之间新增「按需 UX 规格环节」——
   - **触发谓词：** 需求涉及用户可见图形界面（Web/移动/桌面页面、交互组件、可视化看板）或复杂交互式界面（多步 CLI/TUI 流程）时触发；纯后端 API、批处理脚本、内部重构、纯配置或纯文档需求自动跳过；人类明确要求跳过时同样跳过并在 `spec.md` 注明；
   - **委派与落盘：** 对齐业务目标/非目标与方案方向后、送 `architect` 可构建性盲审前，委派 `UX 设计师` 传入业务目标与目标仓库路径，指定规格落于 `<需求夹>/ux-spec.md`、静态原型落于 `<需求夹>/assets/`（非 Git 仓库跳过建档时落于 `spec.md` 同级目录）；
   - **确认、挂载与交接：** 带回人类确认（有修改发回 `UX 设计师` 原地修订）；确认后在 Git 仓库内执行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 产物:ux-spec.md`（有静态原型则执行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 产物:assets/<文件名>`），在 `spec.md` 中显式引用 `ux-spec.md` 而不重复誊抄，随后将 `spec.md` 与 `ux-spec.md` 一并交给 `architect` 做可构建性盲审与后续 `writing-plans`。
2. `src/skills/orchestrating-plans/SKILL.md`：在「准备」节读取 `references/role-roster.md` 的角色委派速查句中补充「界面与交互规格及纯只读 UX 走查找 UX 设计师」，继续以 `references/role-roster.md` 为权威角色清单。
3. `src/skills/orchestrating-plans/references/final-review.md`：新增「按需 UX 终审走查」——
   - **触发谓词：** 满足任一条件即触发：(a) 需求夹已挂载 `ux-spec.md`；(b) 本分支改动触及用户可见界面/前端/交互层文件且仓库存在 `DESIGN.md`；(c) 人类明确要求 UX 走查；其余纯非界面分支静默跳过；
   - **执行与单波次合流修复：** 生成全分支区间审查包后，除交 `auditor` 终审外，同时（或先行）把该审查包路径连同 `ux-spec.md` / `DESIGN.md`（及可用渲染截图/预览材料）交 `UX 设计师` 执行一轮纯只读 `reviewing-ux` 走查；把 `UX 设计师` 的严重/重要发现与 `auditor` 终审发现**去重合并**，归入既有**恰好一轮集中修复**（交执行角色，改动一律**保持未提交态**，不增加第二波修复）；修复完成后分流跑范围受限复审（代码项交 `reviewer`，UX 项交 `UX 设计师`），复审通过或断路器裁定后再按台账提交模式统一入库；人类确认挂账的次要与搁置 UX 发现同样按绝对路径运行 `bash <tracking-issues 技能目录>/scripts/issue-track add <payload.json>` 落入问题账本。
4. 运行 `python3 scripts/build.py` 同步 `seats/orca/coordinator/`（绝不手工编辑 `seats/**`）。

- [x] **Step 4: 运行验证并确认通过**

Run: `python3 scripts/build.py --check && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_planning_and_coord_skills.py tests/test_skill_wording.py -v && bash tests/run-all.sh`
Expected: `build.py --check` 输出 `check 通过：产物与 src/ 完全同步`，`test_planning_and_coord_skills.py` 与 `test_skill_wording.py` 全部 `ok`；`bash tests/run-all.sh` 退出码 0 并输出 `ALL GREEN: build --check 零漂移，Python 与 Bash 全部套件通过，退出码 0。`

**Commit:** feat(coordinator): integrate on-demand ux design and final ux walkthrough
