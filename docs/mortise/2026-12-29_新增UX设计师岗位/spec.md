# Mortise 新增 UX 设计师岗位设计规格

## 意图与缘由

Mortise 现有 7 个工程岗位覆盖需求梳理、架构规划、TDD 实现、根因排障、收敛审查、发散审计与技能编写，但缺少专门负责用户体验与界面交互规格及纯只读体验走查的专业岗位。

在涉及用户可见界面的项目中，仅凭工程规格推进常带来两类反复出现的问题：
1. 实现前缺少交互流、全状态定义与设计系统约束，下游架构师与开发工程师只能靠猜补齐界面行为；
2. 实现后功能测试全部通过，但视觉层级、空/载/错态体验、认知负荷、无障碍底线或前期确定的交互形态仍被悄悄改偏。

本设计在对标并精读 6 个主流开源 UX/Design Skill 原始规范（`pbakaus/impeccable`、`anthropics/knowledge-work-plugins/design`、`garrytan/gstack`、`vercel-labs/web-interface-guidelines`、`anthropics/skills/frontend-design`、`nextlevelbuilder/ui-ux-pro-max-skill` 与开放 `DESIGN.md` 规范）的基础上取长补短，为 Mortise 新增第 8 个岗位 `ux-designer`（**UX 设计师**），同时满足两条核心原则：
- **独立可用优先**：与除统筹官外的其余专业岗位一致，`UX 设计师` 零上游拓扑依赖，人类可直接交付项目路径、产品想法、现有文档、源码或截图独立使用。
- **按需编排闭环**：在统筹官主流程中，仅当需求涉及用户可见界面或复杂交互时按需介入（事前出 UX 规格与静态原型、终审期做纯只读体验与保真度走查），纯非界面任务零开销跳过。

---

## 目标、非目标与反目标

### 目标

1. 在 `src/roles.json` 注册第 8 个岗位 `ux-designer`（`UX 设计师`），经 `python3 scripts/build.py` 编译产出独立岗位包 `seats/orca/ux-designer/`，并自动同步统筹官的 `references/role-roster.md`。
2. 新增两个零拓扑、离线自包含、可独立触发的核心技能模块及其精炼参考手册：
   - `src/skills/designing-ux/SKILL.md` + `src/skills/designing-ux/references/design-patterns.md`
   - `src/skills/reviewing-ux/SKILL.md` + `src/skills/reviewing-ux/references/ux-audit-checklist.md`
   与全员必带技能 `verification-before-completion` 一同配属 `ux-designer`。
3. 将 `UX 设计师` 按需接入统筹官主流程：更新 `src/skills/brainstorming/SKILL.md`、`src/skills/orchestrating-plans/SKILL.md` 与 `src/skills/orchestrating-plans/references/final-review.md`，复用既有 `requirement-track` 产物挂载与 `tracking-issues` 问题落账机制。
4. 同步更新项目文档（`README.md`、`AGENTS.md`）与自动化测试套件，确保 `bash tests/run-all.sh` 全绿且 `python3 scripts/build.py --check` 零漂移。

### 非目标

- 不授予 `ux-designer` 修改业务代码、样式源码（CSS/组件源码等）或测试代码的写权限。
- 不内嵌任何本地 Web 伴侣服务、浏览器脚本注入器、遥测脚本或侧车 JSON 缓存，不依赖外部设计平台专有 API/CLI，不在线拉取远端规则文件。
- 不引入庞大静态 CSV 风格/字体库与检索脚本（避免将查表误当 UX 思考与静态库维护负担）。
- 不改动冻结的需求卡片 schema 与本地看板解析器（直接复用既有 `assets/` 目录与 `requirement-track <定位> 产物:<目标>`）。
- 不改动 `scripts/build.py` 的 `ROLE_FIELDS` 声明式 schema 结构。
- 不将用户访谈研究或跨项目设计系统治理平台拆成第 3 个独立技能。
- 不在本仓新增宿主 Bot 自动安装脚本或生成 Bot 负责内容文件（沿用 `README.md` 表格维护）。（已由需求 20261230173439 一键安装撤销：本仓新增 `scripts/install.py` 安装器与 `src/bot-charters.json` 章程真源）

### 反目标

即使所有自动化测试通过，出现以下任一情形仍视为失败：
1. `ux-designer` 脱离统筹官或需求夹后无法独立工作（例如技能假定必然存在特定上游文档目录或台账文件）。
2. `designing-ux` 产出空泛审美形容词（「现代感」「简洁美观」）而缺全状态与精确交互规则，导致架构师与开发仍需靠猜。
3. 统筹官对纯后端、批处理脚本或内部重构等无界面需求也强制触发 UX 环节，拖慢常规工程节奏。
4. 为让新技能过检而放松、绕过或删减现有七条内容红线、平台中立守卫或 `FORBIDDEN_PURIFICATION` 测试断言。
5. 手工编辑 `seats/orca/**` 生成物，或遗漏同步 `README.md`、`AGENTS.md` 与测试硬编码矩阵。

---

## 方案

### 1. 写权限边界

- **采用方案（路线 A：纯设计产出 + 纯只读评审，不改业务代码）**：`ux-designer` 对业务、样式与测试源码 100% 只读，不做任何 Git 写操作；设计模式下仅写 `DESIGN.md`、UX 规格（`.md`）与纯静态自包含原型（`.html`/`.svg`）；评审模式下 100% 纯只读。完全守住 Mortise「写码单轨归开发/排障 + 先审后提」的制衡边界。
- **否决方案（路线 B：允许直接修改前端样式与表现层代码）**：虽能让独立微调一步到位，但会与 `developer` 产生写权限重叠，容易绕过 TDD 与逐任务代码审查，也会制造「自己设计自己审」的利益冲突。

### 2. 技能结构与参考分层（统筹官判断）

- **采用方案（2 个精炼核心技能 + 各配 1 份按需加载参考文件）**：
  - `designing-ux/SKILL.md` 聚焦流程纪律与必填交付契约，将开放 `DESIGN.md` 规范、5 种表面模式准绳、反 AI 模板具体校准清单与微文案公式沉淀到 `references/design-patterns.md`；
  - `reviewing-ux/SKILL.md` 聚焦 4 入口只读评审流程、优先级梯度与五节证据输出，将离线代码级可用性规则（源自 Vercel Web Interface Guidelines）、认知负荷 8 项核对、5 类压力测试画像与 WCAG 2.1/2.2 AA 精确标准沉淀到 `references/ux-audit-checklist.md`。
  - 既保持 `SKILL.md` 主体紧凑不撑爆上下文（契合 `writing-skills` 重型参考单独成文件约定），又确保实操细则完整离线可用。
- **否决方案**：
  - *把所有细则塞进单个巨型 `SKILL.md`*：token 负担重、淹没流程纪律；
  - *按子职能拆成 5–6 个细碎技能或 24 个子命令*：路由重叠、独立会话频繁切技、与 Mortise「少而硬」风格相悖；
  - *引入 CSV 数据库 + 检索脚本*：偏视觉风格拼盘，维护成本高且不解决信息架构与交互流核心问题。

### 3. 统筹官流程衔接

- **采用方案（方案 1：按需接入统筹官主流程）**：除将 `ux-designer` 写入 `src/roles.json` 进入自动生成的 `role-roster.md` 外，同步在统筹官的 `brainstorming` 与 `orchestrating-plans`（含 `final-review.md`）加入基于可观察条件的按需触发规则，使界面类需求形成端到端 UX 闭环，非界面类需求静默跳过。
- **否决方案（方案 2：仅入花名册，不改统筹官现有流程）**：改动最小，但通过统筹官推进界面类需求时不会主动触发 UX 规格设计或终审前体验走查，仍需人类每次人工提醒。

---

## 约束

1. **单源与构建纪律**：只维护 `src/`、`README.md`、`AGENTS.md`、`tests/`，绝不手改 `seats/**`。构建零第三方依赖（仅 bash 与 python3 标准库）。
2. **角色注册表精确字段与顺序**（顺序为统筹官判断：追加在数组末尾以保持既有索引与最小 diff）：
   - `src/roles.json` 中 `ux-designer` 追加为 `roles` 数组第 8 项（紧随 `skill-writer` 之后）；
   - `tests/_shared.py` 的 `ROLE_IDS` 与 `README.md` 两张表格严格保持同一顺序；
   - `ROLE_FIELDS` 仍为 `("id", "zhName", "description", "positioning", "boundaries", "skills")`；
   - `description` 长度必须满足 `1 <= len(description) <= 160`；
   - `skills` 必须包含 `"verification-before-completion"` 且不得包含 `"using-mortise"`。
3. **Frontmatter 契约**：`src/skills/designing-ux/SKILL.md` 与 `src/skills/reviewing-ux/SKILL.md` 的 YAML frontmatter 仅允许 `name` 和 `description` 两个单行键；`name` 严格等于目录名；`description` 以 `何时使用：` 开头、只描述触发条件与症状不概述工作流；`len(name) + len(description) <= 1024`。
4. **七条内容红线、平台中立与零拓扑净词**（覆盖全部 4 份新技能与参考文件）：
   - `src/` 与 `seats/` 全树零命中 `REDLINE_GROUPS`（R1–R5 全树扫描；R6 自动覆盖 `frozenset(ROLE_IDS) - {"coordinator"}`，包含 `ux-designer`）与 `LEGACY_WORDS`；
   - `src/skills/` 与 `src/harness/` 零命中平台专有词（`orca`、`关联项目`、`SOUL.md`、`岗位包`、`seats/orca`）；
   - `src/skills/designing-ux/**` 与 `src/skills/reviewing-ux/**` 零命中 `TOPOLOGY_FORBIDDEN`（`coordinator`、`协调者`、`统筹`、`requirement-track`、`issue-track`、`docs/mortise/issues.md`、`台账`、`问题看板`、`progress.md`、`控制器`）；
   - 受测技能与参考文件零命中 `tests/_shared.py` 中的 `FORBIDDEN_PURIFICATION`（特别注意：裸词「模型」、子串 `hone`/`Hone`、`--doc`、`worktree`/`工作树`、子代理词汇与可视化伴侣词汇均在禁词表中；正文须规避「心智模型」「盒模型」「交互模型」「iPhone/phone 误伤 `hone`」等，改用「心智预期」「布局盒」「交互范式」「移动端/手机端」等）；
   - `test_skill_wording.py` 对 `<...目录>` 占位符的白名单校验要求：正文不得随意使用匹配 `<...目录>` 的自定义尖括号占位符（可用中文常规表述或白名单占位符）。
5. **术语一致性**：
   - 角色 id 统一为 `ux-designer`，中文名与 Bot 名统一为 `UX 设计师`；
   - 两个核心技能名统一为 `designing-ux` 与 `reviewing-ux`；
   - 项目级设计真相源文件名统一为 `DESIGN.md`；
   - 特性级 UX 规格默认文件名统一为 `ux-spec.md`；
   - `reviewing-ux` 三档结论统一为 `通过` / `改后通过` / `不通过`（区别于 `auditing-changes` 的 `可合入` / `修完再合入` / `不可合入`）。

---

## 详细设计

### 1. `src/roles.json` 角色定义

在 `src/roles.json` 的 `roles` 数组末尾追加以下对象：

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

### 2. 新技能：`src/skills/designing-ux/`

- **目录结构**：
  - `src/skills/designing-ux/SKILL.md`
  - `src/skills/designing-ux/references/design-patterns.md`
- **定位**：零拓扑、可完全独立使用的 UX 塑造与交付规格技能。
- **三种独立入口**：
  1. **项目级 `DESIGN.md` 建档/更新**（融合开放 `DESIGN.md` 规范与 `impeccable/document` 双路径）：
     - 默认走**扫描模式**：按优先级反扫项目资产（CSS 变量 → Tailwind 配置 → CSS-in-JS 主题 → Token 文件 → 核心组件 → 全局样式），提取真实在用 Token；**若仓库已存在 `DESIGN.md`，严禁静默覆盖**，先展示现有内容并请调用方选择刷新、合并或重写；
     - 仅当项目尚无界面代码与 Token 时走**种子模式**：写方向性 `DESIGN.md` 种子（显式标注待实现后反扫补齐真实 Token），不伪造虚假组件 Token；
     - 遵循开放 `DESIGN.md` 格式：YAML Token（`colors`、`typography`、`rounded`、`spacing`、`components`，支持 `{path.to.token}` 引用且每个顶层键全文至多定义一次）+ 规范 8 节（`Overview`、`Colors`、`Typography`、`Layout`、`Elevation & Depth`、`Shapes`、`Components`、`Do's and Don'ts`，不适用节直接省略）。
  2. **特性/页面 UX 规格设计**：给定产品想法、需求文档或草图 → 产出 `ux-spec.md`（调用方指定路径优先；未指定时落于给定需求文档同目录；无文档时落当前目录或直接正文交付）与可选纯静态单文件原型（`.html`/`.svg`，调用方指定目录优先，未指定时同目录 `ux-prototype.html`）。
  3. **既有页面/截图转研发交付规格**：给定页面源码、截图或线框 → 产出可执行的 `ux-spec.md`。
- **核心流程与纪律**：
  1. **先读现场 + 先判「渐进打磨 vs 推倒重做」**：先读目标项目既有界面代码、样式 Token 与 `DESIGN.md`。明确区分**渐进打磨**（保留既有视觉身份、行为、既有事实文案与范围外一切）与**推倒重做**（保留产品事实与核心功能，将旧外观作反面参考整体替换，不把半吊子抛光贴在废弃外观上）；缺少 `DESIGN.md` 本身不等于绿地项目。
  2. **定表面模式 + 受控澄清**：按「当前页面用户的胜利标准」判定表面模式——**`说服型`**（落地页/定价/活动）、**`操作型`**（应用 UI/后台/编辑器/仪表盘）、**`阅读型`**（文档/文章/指南）、**`体验型`**（作品集/画廊/展示）或 **`混合型`**（按分区分别归类）——不同模式决定信息密度与克制尺度。存在实质改变交互结构的空白且处于可交互对话时，单轮最多提 3 个聚焦问题（优先给带推荐项的具体方案，绝不问 CSS 数值菜单）；单向简报无法追问时，采用合理默认值并显式标注「设计判断」。
  3. **必填规格槽位（正面配方，缺节视为未完成）**：
     - **意图与表面模式**：受众、使用情境、核心任务、表面模式、非目标与反目标；
     - **信息架构与用户旅程**：主路径 + 异常/中断/回退路径、首屏视觉优先级（若只能展示 3 件事是哪 3 件）、配 ASCII 结构线框或流程表；
     - **全状态矩阵（强制表格）**：每个关键视图与交互控件逐格写明用户实际看到的表现（不是后端行为）：**正常态 / 空态（说明+原因+行动邀请） / 加载态 / 部分态（Partial，如部分加载或部分成功） / 错误态（具体原因+恢复动作） / 极值态（超长文本、零或海量数据、窄视口断行） / 禁用与只读态**；确不适用的格须明写「不适用——原因」，不得留白；
     - **不可变 UX 决策清单 + 未决决策风险表**：列出下游不得静默替换/降级的关键交互选择（每条含「必须实现形态」与「禁止降级为」），并列出仍待拍板或推迟项的工程后果（`未决决策 | 若推迟不写会发生什么`）；
     - **视觉与设计系统映射（含「两遍法」反模板自校准）**：优先引用既有 `DESIGN.md` Token 路径（如 `{colors.primary}`）并写清「为什么这样选」；按 `references/design-patterns.md` 做一遍反模板自校准（若简报未指定方向却落入通用默认皮肤或模板结构，必须重写并说明改了什么；**简报明文指定的视觉方向永远优先于反模板警告**）；
     - **微文案与错误恢复**：关键标题、按钮 CTA（动词具体、跨流程术语一致，如「发布」→「已发布」）、破坏性确认弹窗（具名动作如「删除 3 个文件 / 保留」，严禁「确定 / 取消」）、错误三要素（发生了什么 + 为什么 + 怎么修）与空态三要素；
     - **可用性与无障碍底线**：WCAG 2.1/2.2 AA（常规文本对比度 ≥ 4.5:1、大字与关键图形 ≥ 3:1、键盘 Tab/Enter/Esc/方向键可达与可见焦点环、触控目标推荐 ≥ 44×44px 且不低于 24×24px）、表单可见 `<label>` 与首错聚焦、不拦截粘贴、URL 状态同步与未保存离开防丢、`prefers-reduced-motion` 提供保留状态反馈的降级替代（而非暴力归零）；
     - **可测 UX 验收判据** + **按需纯静态单文件 HTML 原型**（零服务端、零外部 CDN 强依赖，内联样式与关键状态切换演示）。
  4. **非图形界面适配**：CLI / TUI 任务聚焦输出层级、空/错提示、破坏性确认、进度反馈与帮助结构，不强套 Web 布局。
  5. **定稿终态与显式止步**：修订时原地改写为终态决定；完成内建自检后立即停步并报告产物路径与设计判断清单，绝不编写业务/样式/测试代码，绝不执行 Git 写操作。
- **`references/design-patterns.md` 必含内容**：开放 `DESIGN.md` YAML+8 节速查、5 种表面模式设计准绳、反 AI 模板味具体校准清单（含 3 套默认皮肤校准与高频结构反模式）、微文案三段式配方。

### 3. 新技能：`src/skills/reviewing-ux/`

- **目录结构**：
  - `src/skills/reviewing-ux/SKILL.md`
  - `src/skills/reviewing-ux/references/ux-audit-checklist.md`
- **定位**：100% 纯只读、零拓扑、离线自包含、可独立使用的 UX 评审与无障碍走查技能。
- **四种独立入口**：
  1. **规格 / 计划文档 UX 审查**：输入需求文档或实施计划（及可选 `DESIGN.md`），系统评估信息架构、交互状态覆盖（含 Partial）、用户旅程、反模板风险、设计系统对齐、响应式与无障碍、未决决策后果表（无发现写「无」，不跳过评估）；
  2. **源码 / diff 级 UX 与无障碍审查**：输入文件路径、diff 文件，或无 diff 文件时用只读 `git diff` / `git status` 自取变更（及可选 `DESIGN.md` / `ux-spec.md`），逐行对照 `references/ux-audit-checklist.md` 与上游规格核验；
  3. **渲染页面 / 截图 / 静态原型走查**：输入截图、静态 HTML 原型或当前环境可直接查看的渲染画面，查 2 秒首因、视觉层级、认知负荷、对齐节奏、反模板味与视觉保真度；
  4. **范围受限复审**：给定上一轮未决 UX 发现清单与新一轮变更/截图，逐条判定 `ADDRESSED | NOT ADDRESSED`（附证据），检视修复是否引入新 UX 回归，范围外观察单列不阻塞。
- **五级优先级梯度与双标尺**（解决多条发现冲突与定级校准）：
  1. **无障碍与核心任务阻塞（最高）**：WCAG 2.1/2.2 AA 致命违例、键盘陷阱、核心路径死路、不可逆破坏无确认/撤销；
  2. **交互完整性与规格保真**：全状态遗漏（空/载/错/部分态/极值）、关键不可变 UX 决策被改偏、触控/手势取消后状态卡死；
  3. **认知负荷与信息架构**：工作记忆规则（单决策点可见选项 ≤4、顶层导航 ≤5）、认知负荷 8 项核对、按界面类型选用 5 类压力画像（首次访客 / 高效熟手 / 无障碍依赖者 / 边界压力测试者 / 单手易被打断的移动端用户）；
  4. **设计系统一致性与反模板味**：硬编码偏离 `DESIGN.md`、暗色/响应式断行溢出、未经简报授权的模板化套路；
  5. **微文案与细节打磨**：动作词不一致、报错缺恢复步骤、排版与视觉节奏润色。
- **工具中立与诚实口径（统筹官判断）**：
  - 技能与参考正文不点名任何平台或浏览器专有工具；有渲染截图或当前环境支持渲染预览时结合画面与源码双重核验并标明证据来源；仅有文档或源码时，只判文档/源码可证实的项，凡依赖真实渲染像素、首屏折行、真实触控手势或计算对比度才能判定的项一律显式写入 `Declined to judge`。
- **初审输出格式契约（五节，一节不少）**：
  1. `### 优点`（具体，附 `file:line` 或视图位置）；
  2. `### 不可变 UX 决策保真核对`（有上游 `ux-spec.md` / `DESIGN.md` 时逐条标 `✅ 保持 | ❌ 偏离 | ⚠️ 无法仅凭当前材料核验`；无上游规格时明写「无上游 UX 规格对照」）；
  3. `### 问题`（按 `严重` / `重要` / `次要` 分级；每条 5 字段齐全：**位置**[`file:line` 或视图区域]、**现象与机制**、**受影响方**、**定级依据**、**核验证据链**，不明显时附具体改法；存在跨多处重复的系统性缺口时单列「系统性模式」汇总）；
  4. `### Declined to judge`（逐条说明搁置未判项与理由；为空也须显式写「无」）；
  5. `### 评审结论`（显式三选一 **`通过` | `改后通过` | `不通过`** + 理由：`通过` = 无严重无重要；`改后通过` = 无严重、存在可局部修复的重要项；`不通过` = 存在严重问题）。
- **复审输出格式契约**：`### 发现判定`（逐条 `ADDRESSED | NOT ADDRESSED` 附证据）、`### 修复中的新 UX 破坏`、`### 范围外的观察`、`### 复审结论`。
- **`references/ux-audit-checklist.md` 必含内容**（全本地离线打包）：
  - WCAG 2.1/2.2 AA POUR 速查（含 200% 缩放、焦点可见、24px/44px 触控规则、`prefers-reduced-motion` 有意义降级）；
  - 认知负荷 8 项核对与工作记忆 ≤4 规则 + 5 类压力测试画像选用表；
  - 代码级高频 Web/UI 硬核规则（表单不拦截粘贴、可见 `<label>`、提交首错聚焦、Flex `min-w-0` 截断、URL 同步筛选/Tab/分页、`<a>` 导航 vs `<button>` 动作、弹窗 `overscroll-behavior: contain`、破坏性确认/撤销、未保存防丢、数字 `tabular-nums`、`aria-live`、防 CLS 尺寸、大列表虚拟化、`color-scheme: dark`、手势可替代与取消状态清理、`Intl.*` 格式化）。

### 4. 统筹官流程按需衔接（仅改统筹官专属技能）

1. **`src/skills/brainstorming/SKILL.md`**：
   - 新增「按需 UX 规格环节」规则：
     - **触发谓词**：需求涉及用户可见图形界面（Web/移动/桌面页面、交互组件、可视化看板）或复杂交互式界面（多步 CLI/TUI 流程）时触发；纯后端 API、批处理脚本、内部重构、纯配置或纯文档需求自动跳过。人类明确要求跳过时同样跳过，并在 `spec.md` 注明。
     - **执行顺序**：完成业务目标/非目标与方案方向对齐后、提交 `spec.md` 送 `architect` 盲审之前，由统筹官委派 `UX 设计师`（传入业务目标、目标仓库路径，并指定规格落于 `<需求夹>/ux-spec.md`、静态原型落于 `<需求夹>/assets/`；非 Git 仓库跳过建档时落于 `spec.md` 同级目录）。
     - **确认与挂载**：将 `ux-spec.md`（及静态原型）带回人类确认，有修改发回 `UX 设计师` 原地修订；确认后在 Git 仓库内执行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 产物:ux-spec.md`（有静态原型则同法挂载 `产物:assets/<文件名>`），在 `spec.md` 中显式引用 `ux-spec.md`（不重复誊抄），随后连同 `spec.md` 与 `ux-spec.md` 一并交给 `architect` 做可构建性盲审与后续 `writing-plans`。
2. **`src/skills/orchestrating-plans/SKILL.md`**：
   - 在角色委派速查说明中补充「界面与交互规格及纯只读 UX 走查找 `UX 设计师`」，并继续明确以自动生成的 `references/role-roster.md` 为权威清单。
3. **`src/skills/orchestrating-plans/references/final-review.md`**：
   - 新增「按需 UX 终审走查」规则：
     - **触发谓词**：满足以下任一条件即触发——(a) 需求夹已挂载 `ux-spec.md`；(b) 本分支改动触及用户可见界面/前端/交互层文件且仓库存在 `DESIGN.md`；(c) 人类明确要求 UX 走查。其余纯非界面分支静默跳过。
     - **执行与合流**：全分支任务入库并生成区间审查包 `review-package PLAN_FILE MERGE_BASE HEAD` 后，除送 `auditor` 终审外，同时（或先行）将该审查包路径连同 `ux-spec.md` / `DESIGN.md`（以及可用页面截图/预览入口）交 `UX 设计师` 做一轮纯只读 `reviewing-ux` 走查。
     - **统一集中修复**：把 `UX 设计师` 的严重/重要发现与 `auditor` 终审发现去重合并，进入既有「恰好一轮集中修复（交执行角色，保持未提交态）→ 范围受限复审（代码项交 `reviewer`，UX 项交 `UX 设计师` 走范围受限复审）→ 复审通过或断路器裁定后按台账提交模式统一入库」闭环，不增加额外修复波次；确认挂账的次要与搁置 UX 发现同样经 `issue-track add` 落入问题账本。
4. **`src/skills/reviewing-specs/SKILL.md` 与 `src/skills/writing-plans/SKILL.md`**（统筹官判断）：
   - 保持零改动，不写死 `ux-spec.md` 或 `UX 设计师`；调用方把 `spec.md` 与 `ux-spec.md` 一并作为规格输入传入即可，维持架构师技能零耦合。

### 5. 文档、构建与测试同步

- **`README.md`**：更新岗位总数表述（7 → 8）、两张角色表（`职责` 与 `负责内容` 按 `src/roles.json` 顺序与逐字文案追加 `UX 设计师`）、安装命令 `<岗位id>` 列表追加 `` `ux-designer` ``；在「日常使用」补述：除统筹官外的各专业岗位 Bot 均可直接对话独立使用。
- **`AGENTS.md`**：更新红线 6 描述（除统筹官外的 6 个 → 7 个岗位包）与目录速览（7 个 → 8 个 Orca 岗位包），不改动 `test_readme.py` 依赖的关键词与禁词守卫。
- **构建产物**：运行 `python3 scripts/build.py` 生成 `seats/orca/ux-designer/` 及刷新 `seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md`。
- **测试套件**：
  - `tests/_shared.py`：`ROLE_IDS` 末尾追加 `"ux-designer"`；
  - `tests/test_isolation_and_harnesses.py`：`ROLE_ZH_NAMES` 加入 `"ux-designer": "UX 设计师"`，`EXPECTED_SKILLS` 加入 `"ux-designer": frozenset({"using-mortise", "verification-before-completion", "designing-ux", "reviewing-ux"})`，更新专业岗位列表测试方法名与注释（7 个专业岗位）；
  - `tests/test_build.py`：同步测试方法名/注释中「seven」为「eight」；
  - `tests/test_specialist_skills.py`：将 `designing-ux`、`reviewing-ux` 加入专业技能数组，将 4 份新文件（两份 `SKILL.md` 与两份 `references/*.md`）加入 `EXPECTED_FILES`（覆盖 frontmatter 预算、六红线净化与 `TOPOLOGY_FORBIDDEN` 零拓扑扫描），并新增行为契约测试验证两项新技能及参考文件的核心条款；
  - `tests/test_planning_and_coord_skills.py`：新增契约测试验证 `brainstorming`（按需 UX 触发谓词、`ux-spec.md` 挂载、非界面跳过）与 `orchestrating-plans` / `final-review.md`（按需 UX 走查、合并集中修复、保持未提交态先审后提）。

---

## 留给构建者的部分

1. **`designing-ux` 与 `reviewing-ux` 两份 `SKILL.md` 及两份 `references/*.md` 的精确正文与压力防漏**：交 `技能编写师` 按 `writing-skills` TDD 规程（无指引对照组基线失败 → 最小技能 → 自我合理化表与危险信号堵漏复测）编写，须满足本规格全部必填契约、参考清单与净化红线；对照组本就不会犯的错不写冗余散文，但不得删减本规格点名的必填槽位、优先级梯度与输出格式。
2. **实施计划任务切分与测试函数精确命名**：交 `架构师` 在 `writing-plans` 中划定文件边界、任务依赖与逐步红绿验证命令。

---

## 验收判据

1. **构建与零漂移**：运行 `python3 scripts/build.py && python3 scripts/build.py --check`，退出码 0，stdout 包含 `构建完成：8 个岗位包` 与 `check 通过：产物与 src/ 完全同步`。
2. **全量测试通过**：运行 `bash tests/run-all.sh`，退出码 0，stdout 包含 `ALL GREEN`。
3. **岗位隔离与独立可用**：`seats/orca/ux-designer/.agents/skills/` 恰好包含 `using-mortise`、`verification-before-completion`、`designing-ux`、`reviewing-ux` 四个目录（含各自 `references/` 文件）；`seats/orca/ux-designer/` 全树零命中 `REDLINE_GROUPS`（含 R6）与 `TOPOLOGY_FORBIDDEN`。
4. **花名册自动同步**：`seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md` 包含 `## UX 设计师` 与 `- Bot 名：UX 设计师（派活时按这个名字找）`，列出全部 7 个专业岗位且不含 `统筹官`。
5. **技能 TDD 证据**：交付两份新技能时附带无指引基线失败记录、带技能合规验证结果与堵漏复测记录。

---

## 定稿核对单

### 1. 走查（角色 × 正常 / 失败 / 极端路径）

| 角色 / 使用者 | 正常路径 | 失败 / 异常路径 | 极端值路径 | 核查结论 |
| --- | --- | --- | --- | --- |
| 人类（独立调用 `UX 设计师` 建 `DESIGN.md` 或做设计） | 现有项目默认反扫代码产出开放格式 `DESIGN.md`；新特性判定表面模式并产出 `ux-spec.md` + 可选静态原型 `.html` → 止步于业务代码前 | 仓库已有 `DESIGN.md` → 拒绝静默覆盖，先展示请调用方选刷新/合并/重写；要求顺手改 CSS → 拒绝越界 | 绿地无代码 → 进种子模式不伪造组件 Token；纯 CLI/TUI → 聚焦终端层级与空/错态；简报指定视觉方向与反模板清单冲突 → 简报优先 | 有答案 |
| 人类（独立调用 `UX 设计师` 评审） | 给计划文档、前端源码/diff 或截图 → 按 5 级优先级与双标尺 100% 纯只读输出五节报告与三档结论 | 无 diff 文件 → 只读 `git diff`/`git status` 自取；无上游 UX 规格 → 明写「无上游 UX 规格对照」 | 仅有源码无运行截图 → 只判源码可证项，视觉像素/折行/实测触控项显式进 `Declined to judge`，绝不臆断 | 有答案 |
| 统筹官（编排界面类需求） | `brainstorming` 触发 UX 环节 → 派 `UX 设计师` 产出 `<需求夹>/ux-spec.md` 与 `assets/` 原型 → 人类确认后 `requirement-track 产物:` 挂载 → 随 `spec.md` 交 `架构师`；终审期触发 `reviewing-ux` 并与 `审计官` 合并集中修复 | 人类要求跳过 UX 设计 → 跳过并在 `spec.md` 注明；终审 UX 报严重/重要问题 → 保持未提交态统一修完后分流做范围受限复审 | 非 Git 仓库 → 跳过 `requirement-track`，`ux-spec.md` 落 `spec.md` 同级目录；纯后端/脚本需求 → 静默跳过 UX 环节 | 有答案 |
| `架构师` / `开发工程师` / `技能编写师` / 构建器 | 依 `spec.md` 制定 `plan.md`、按 Skill TDD 写两份技能与参考手册、同步代码与测试、`build.py` 编译 8 个岗位包并跑绿 `run-all.sh` | 技能或参考文件误含禁词（如裸词「模型」、`hone`、`--doc`、平台词或拓扑词）或改了 `src/` 忘重建 → `run-all.sh` / `build --check` 立即拦截 | `description` 超 160 字或 frontmatter 超 1024 字符 → `build.py` 校验直接非零退出拦截 | 有答案 |

### 2. 对照（目标 / 非目标 / 反目标 × 正文）

- **目标 1 → 正文**：详细设计第 1 节与第 5 节覆盖 `src/roles.json`、`build.py`、`seats/orca/ux-designer/` 与 `role-roster.md`。
- **目标 2 → 正文**：详细设计第 2、3 节覆盖 `designing-ux`（含 `references/design-patterns.md`）与 `reviewing-ux`（含 `references/ux-audit-checklist.md`）及全员必带 `verification-before-completion`。
- **目标 3 → 正文**：详细设计第 4 节覆盖 `brainstorming`、`orchestrating-plans` 与 `final-review.md` 的按需接入与产物挂载/问题落账。
- **目标 4 → 正文**：详细设计第 5 节与验收判据覆盖 `README.md`、`AGENTS.md` 及 5 个测试文件的精确同步与 `run-all.sh`。
- **非目标与反目标核查**：正文未赋予任何业务/样式/测试写权限，未引入本地伴侣服务、远端拉取或 CSV 检索脚本，未修改卡片 schema 与 `ROLE_FIELDS`，未拆第 3 个技能，未改架构师技能，未放松任何红线测试，未要求手改 `seats/**`。

### 3. 边界（逐项功能输入、格式、长度、必填选填、数量上限与非法处理）

| 功能项 | 输入与格式 | 长度 / 数量限制 | 必填 / 选填 | 超出或非法处理 |
| --- | --- | --- | --- | --- |
| `src/roles.json` 角色对象 | UTF-8 JSON 对象，字段严格为 `ROLE_FIELDS` 6 键 | `id` 匹配 kebab-case；`description` 1–160 字符；`boundaries` ≥ 1 条；`skills` 3 项且去重 | 6 键全部必填；`skills` 必含 `verification-before-completion`、禁含 `using-mortise` | `scripts/build.py` 校验失败写 stderr 并 exit 1 |
| `SKILL.md` frontmatter | `---` 起闭 YAML，仅 `name` 与 `description` 两单行键 | `name` kebab-case 且等于目录名；`description` 以 `何时使用：` 开头；`name+description` ≤ 1024 字符 | 两键均必填，禁止额外键 | `scripts/build.py` 与单元测试拒绝并失败 |
| `designing-ux` 产出（`DESIGN.md` / `ux-spec.md` / 原型） | 输入为项目路径/需求文本/草图/截图；输出 `.md` 与可选静态 `.html`/`.svg` | 可交互澄清每轮 ≤ 3 个聚焦问题；全状态矩阵 7 态逐格覆盖（含 Partial）；`DESIGN.md` 顶层 YAML 键全文至多定义一次；静态原型零服务端 | 必填槽位 8 节齐全；静态原型按需选填；非适用态须明写原因；已有 `DESIGN.md` 须先确认 | 收到改业务代码指令拒绝越界；已有 `DESIGN.md` 禁止静默覆盖；绿地转种子模式不伪造组件 Token；无法追问时采用默认值并标明「设计判断」 |
| `reviewing-ux` 评审报告 | 输入为文档、文件/diff（或只读 `git diff` 自取）、截图/静态原型；复审须附上一轮发现清单 | 初审 5 节齐全；问题 5 字段齐全；优先级 5 级；三档结论三选一；复审逐条二选一 | 5 节与问题 5 字段全部必填；上游规格与截图选填 | 无上游规格写「无上游 UX 规格对照」；无渲染截图时渲染依赖项进 `Declined to judge`；禁止任何写文件或 Git 写操作 |
| 统筹官按需 UX 触发与终审合流 | 触发由可观察界面谓词或人类指令决定；产物挂载走 `requirement-track <定位> 产物:<路径>` | 终审集中修复仍维持上限恰好 1 轮（与 `auditor` 发现合并，不增波次） | 界面类需求触发、非界面类跳过；人类明示跳过优先 | 非 Git 仓库自动跳过 `requirement-track` 落本地同级目录；修复轮未复审前严禁提前入库 |
