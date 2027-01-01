# 精简 harness 派活节与危险信号表（短篇设计规格）

## 改后派活节全文（定稿）

`src/harness/using-mortise.md.tmpl` 从「## 向其他岗位派活」到「## 用户指令」之前，整段替换为：

```markdown
## 向其他岗位派活

各岗位 Bot 名单（你自己是 `{{ROLE_BOT_NAME}}`）：

{{ALL_BOT_NAMES}}

1. **内部 Bot 直接派**：名单里的 Bot 都是自己人（名字带 `Mortise·` 前缀），这活归哪个岗位，就派给那个岗位的 Bot。
2. **没有对口 Bot 就起 worker**：用 `orchestration worker-start` 起，spec 写明任务；交代一句不要 git commit，改动留在工作目录。
3. 发不出去或起不来，就告诉业主，别自己换办法。

```

原「## 危险信号」节（节标题、导语、表头、9 行）整节删除，不留替代句。

**规模**：模板 **71 行 / 2262 字 → 48 行 / 1107 字**（-51%；字数按 `len(text)` 计，含空白）。被替换的两节原文 1423 字 → 268 字。九份 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 随构建同步缩小。

## 意图与缘由

业主发起：「mortise项目现在有点过于复杂了，感觉有很多没有用的内容，我希望精简一下，保留核心内容，一些不重要的内容，还给模型一定的自由度」。节奏是渐进、本期改一部分；起点选章程模板的派活节与危险信号表——面积最小、乘数最大（渲染进九个岗位、每次开场加载），近 30 天三个需求全在此叠加。统筹官计划技能 `orchestrating-plans` 的停下情形里有一条「借 Mortise 之外的 Bot 前先停下问业主」，与章程新口径相悖，本期一并对齐——口径一致，不留死规则。梳理尺子（业主定调）：模型已很强，规则只管必要约束，尽量简短，不锁操作细节，不锁逐字文案。

梳理中定下的取舍，归纳为三条原则，本稿全文依此：

- 规则文本不写向后兼容逻辑——兼容归更新/安装模块。
- 派活只有两步：内部 Bot 直接派，没有就起 worker；岗位之外的 Bot 不派。
- harness 已经管的、模型本来会的、任务里能顺手写的，都不在规则里单独立项；不复述别处数据规模的数字。

## 目标、非目标与反目标

### 目标

1. 模板派活节替换为上文三条；危险信号节整节删；`{{ROLE_BOT_NAME}}`、`{{ALL_BOT_NAMES}}` 两个占位符保留且仍被消费。
2. 测试锚点与本文改动同步（见「测试锚点连带」）；重建 seats 后 `build.py --check` 零漂移、`run-all.sh` 全绿。
3. `src/skills/orchestrating-plans/SKILL.md` 停下情形删去「借 Mortise 之外的 Bot 前先停下问业主」一条，计数「五种／五件事」随之改「四种／四件事」，其余四条不动；对应测试同步。

### 非目标

- 不改模板其余四节（frontmatter、你的职责、能力红线、流程优先铁律、用户指令）、`src/roles.json`、`src/bot-charters.json`、`README.md`、任何技能正文与脚本。
- 附录「范围外清单」所列条目本期一律不动，只记录供后续轮次取用。
- 岗位不再能派岗位外 Bot、也不再能由业主预授权某个外部 Bot——业主知情的取舍，是明示留白，不为本缺口补任何回路。
- `orchestrating-plans/SKILL.md` 除 `:18` 一个计数词与 `:22` 一条停下情形外，其余文字不动；`fix-loop.md` 的「至多 5 轮」、执行角色「四种状态」等其它计数不动。

### 反目标

即使测试全绿，出现以下任一仍视为失败：

1. 新文案触发任何守卫：`tests/_shared.py` 净化红线（整词「模型」等）、平台词守卫（harness 禁 `seats/orca`、`关联项目`、`SOUL.md`、场景名 `orca`/`standalone`）、R4b（非统筹官岗位包禁 `worktree`）。
2. 渲染后的九份章程里残留「危险信号」「借外部先问」「认签名」「回统筹官一律用」「九岗」「静默」任一字样。
3. 手改 `seats/**`。
4. 为已删内容在别处（README、bot-charters、技能）补写等价规则。
5. 新文案里出现向后兼容句，或复述 roles.json 数据规模的数字。
6. `orchestrating-plans/SKILL.md` 残留「借 Mortise 之外的 Bot」「五件事」「五种」任一字样，或测试里残留针对「四件事／点名的四种」的否定断言。

## 方案

- **采用**：三条契约 + 名单占位不动 + 危险信号表整表删。三条各管一事：找谁（名单内 Bot）、没有怎么办（起 worker，spec 只多交代一句 Mortise 特有的 Git 纪律）、失败怎么办（报业主，不自行换路）。危险信号表 9 行逐行核对，每一行都复述同一份章程里已有的规则（能力红线、流程优先铁律、派活条），规则本体留在原处，表删。`orchestrating-plans` 停下情形去掉同一条、计数改四，两处口径一致。
- **否决「只删悬空括号、保留停下情形」**：章程已定岗位之外的 Bot 不派，留着这条停下情形就是死规则，且统筹官读两份会有两种做法；口径一致优先。
- **否决「五条契约（v1）」**：含「认签名」兼容半句与「借外部先问」整条。前者是向后兼容逻辑，不属规则文本；后者与「内部优先、没有就 worker」相悖。
- **否决「brief 四样逐项列出（v2）」**：四样里「要做的任务」就是 `--spec` 本身；「报告回给谁」由 Orca 自动管（worker 以 `worker_done` 回到起它的会话并叫醒）；「岗位定位与红线」「岗位包路径」对裸 worker 没有约束力——worker 看任务不看头衔，必要约束在任务里顺手一句就够。实证：既有 21 份真实交接单没有一份写岗位包路径或岗位头衔，worker 照样按 TDD、不 commit、按格式回报，纪律都写在任务里。
- **否决「保留回统筹官 reply 句（v3）」**：回 Bot 用 `reply --id`、要对方动作用 `question`/`handoff` 是 Orca 宿主规则与 orchestration 技能已写的，不重复。
- **否决「危险信号表只留一句触发器」**：铁律末段已有「先查适用技能」与「完工前先过验证闸门」，不需要第二个触发器。

## 详细设计

1. `src/harness/using-mortise.md.tmpl`：定位「## 向其他岗位派活」起、「## 用户指令」前，整段替换为上文代码块内容（含末尾一个空行）；模板其余文字逐字不变。
2. `python3 scripts/build.py` 重建 seats；不手改。
3. `src/skills/orchestrating-plans/SKILL.md`：
   - `:18`「停止的理由只有下面点名的五种」→「停止的理由只有下面点名的四种」；
   - `:22`「让你停下来的只有五件事：不可逆或破坏性的操作；安全敏感的动作；按惯例要先问过再做的副作用（合并、向共享分支推送、发布）；借 Mortise 之外的 Bot 前先停下问业主（配合章程「向其他岗位派活」节的借外部先问步）；以及坏到条条前路都是瞎猜的计划。」→「让你停下来的只有四件事：不可逆或破坏性的操作；安全敏感的动作；按惯例要先问过再做的副作用（合并、向共享分支推送、发布）；以及坏到条条前路都是瞎猜的计划。」该行其后的「遇到这些，停下并请示。…」不动。
4. 测试与连带改动如下两节。

## 测试锚点连带

| 文件:行 | 改什么 |
|---|---|
| `tests/test_skill_wording.py:129-145` | 删 6 个锚点：「绝不向名字不带标识」「先问业主」「回统筹官一律用」「里写着「你是**」「「同名不问」」「「三步没走完不算找不到」」；留「## 向其他岗位派活」「orchestration worker-start」「{{ROLE_BOT_NAME}}」「{{ALL_BOT_NAMES}}」；docstring 的 R-2 needles 列表同步。可换上三条的关键词切片（见「留给构建者」）。 |
| `tests/test_isolation_and_harnesses.py:537-548` | 删 2 个锚点「「同名不问」」「「三步没走完不算找不到」」；测试名与 docstring 的「nine／两条新危险信号行」改为如实描述；其余断言（节标题、`\`Mortise·<岗位名>\``、无 `{{` 残留）不动。 |
| `tests/test_isolation_and_harnesses.py:184-187` | R6 豁免**保留**（渲染名单含 `Mortise·统筹官` 一行，仍需整份章程豁免）；注释理由改写——现注写「节点名统筹官寻路与 orchestration reply 规则」，改后章程不再有 reply 规则，理由只剩「名单含统筹官名」。 |
| `tests/test_planning_and_coord_skills.py:286-300` | 测试改名（现名 `…stop_conditions_include_external_bot_gate` 已不实）、docstring 重写；`:290`「五件事」→「四件事」；`:291`「借 Mortise 之外的 Bot 前先停下问业主」删；`:292-294` 的注释与两条 `assertNotIn`（「四件事」「点名的四种」）删——它们断言的旧措辞正是改后的正确措辞，留着必红；`:295`「五种」→「四种」；可加一条 `assertNotIn("借 Mortise 之外的 Bot", text)`。`:249-250`「5 轮」锚点不动。 |
| `tests/test_build.py:166,170-196` | 不动：「九岗清单」是测试夹具自带的字串，不锁模板标签；「向其他岗位派活」节标题仍在。 |
| `tests/test_readme.py:115-116` | 不动：锁的是 README 的「九个」，本期不改 README。 |
| `tests/test_isolation_and_harnesses.py:550-570` | 不动：锁「写进最终消息」与统筹官「只有业主答得了的问题」，铁律句与 roles.json 不动。 |
| `tests/test_isolation_and_harnesses.py:434-438` | 不动：引用的是节名「向其他岗位派活」，节名保留。 |

## 改动连带（设计判断，业主可推翻）

- `tests/test_isolation_and_harnesses.py:184-187` R6 豁免注释的理由改写（见上表）——豁免本身不动，只把不再属实的理由改成如实的；这是本改动直接弄失实的注释，性质同锚点。

## 约束

- 改动面：`src/harness/using-mortise.md.tmpl`、`src/skills/orchestrating-plans/SKILL.md`（`:18` 一词、`:22` 一条停下情形）、上表三个测试文件、`seats/**` 由构建重建；此外零改动。
- 新文案已对照守卫：无「模型」bigram、无 `seats/orca`/场景名/`关联项目`/`SOUL.md`/`worktree`；`orchestration worker-start` 为既有词。
- 不加新流程、不建新文档类型。

## 留给构建者的部分

三条关键词切片的选取与放置（建议覆盖「内部 Bot 直接派」「不要 git commit」「别自己换办法」各一处）；R6 注释与两个测试名的具体措辞。

## 验收判据

1. `python3 scripts/build.py && python3 scripts/build.py --check` 退出 0，stdout 含 `构建完成：9 个岗位包` 与 `check 通过`。
2. `bash tests/run-all.sh` 退出 0，stdout 含 `ALL GREEN`。
3. 九份 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 逐份：含「内部 Bot 直接派」「orchestration worker-start」「不要 git commit」「别自己换办法」；不含「危险信号」「借外部先问」「认签名」「回统筹官一律用」「九岗」「静默」。命令：`grep -l` 正反各一次，命中数分别为 9 与 0。
4. `src/harness/using-mortise.md.tmpl` 行数 48、`len(text)` 1107（`python3 -c` 读文件核对）。
5. `git diff --stat` 的文件清单恰为「约束」所列，无 `seats/` 手改痕迹（seats 差异全部可由 `build.py --check` 复现）。
6. 人工抽查：任选一岗新开会话，让它把一件归别的岗位的活派出去——应直接派给名单里的 Bot，不问业主、不借岗位外 Bot。
7. `src/skills/orchestrating-plans/SKILL.md` 含「点名的四种」「让你停下来的只有四件事」，不含「借 Mortise 之外的 Bot」「五件事」「五种」；`python3 -m unittest tests.test_planning_and_coord_skills -v` 全 OK。

## 范围外清单（附录：本期不动，供后续轮次取用）

### A. 硬编码数字（21 条）

判法：数字复述别处数据规模的，是「可去数字」；数字是规则取值或成员紧随列全的，是「核心契约」。

| 位置 | 数字 | 数字从哪来 | 判定 |
|---|---|---|---|
| `src/harness/…tmpl:32` | 五步验证闸门 | 五步同句逐一列出；`verification-before-completion/SKILL.md:24-36` 同文 | 核心契约 |
| `src/skills/orchestrating-plans/SKILL.md:18,22` | 点名的四种／只有四件事（本期随目标 3 由五改四） | 四条紧随列出；`tests/test_planning_and_coord_skills.py:290,295` 锁数字 | 核心契约 |
| `…/orchestrating-plans/references/fix-loop.md:10-25`、`SKILL.md:170,193` | 至多 5 轮、第 1–3／4–5 轮 | 上限值；`test_planning:249-250` 锁 | 核心契约 |
| `src/roles.json:84` | 连续 3 次失败熔断、不打第 4 个补丁 | debugger 红线阈值 | 核心契约 |
| `src/skills/executing-tasks/SKILL.md:66` | 连续 2 次未解、第 3 次前停 | 止损阈值 | 核心契约 |
| `src/skills/tracking-issues/SKILL.md:25,39,90` | 三档 | 严重/重要/次要同句列出 | 核心契约 |
| `tracking-issues/SKILL.md:17,118`、`tracking-requirements/SKILL.md:124`、`requirement-track:24`、`issue-track:4` | 三种场景／同改三处／同改四处 | 复述同文件里列出的处数 | 可去数字 |
| `reviewing-ux/SKILL.md:104,124,127,140,147,183,184,188`、`auditing-changes/SKILL.md:54` | 五字段／初审五节／复审四节／一节不少 | 成员在同节列出（`reviewing-changes:81-87`、`auditing-changes:62-68` 列五字段但不写数字；只有 reviewing-ux 写「五字段」×4） | 核心契约 |
| `analyzing-requirements/SKILL.md:19,24,35` | 五类体检 | 五类同节列出 | 核心契约 |
| `clarifying-requirements/SKILL.md:106,137,160,171` | 两三种建法／三堆／两个例外 | 同节列出（「两三种」是软数） | 核心契约 |
| `writing-plans/SKILL.md:70,137,153` | 五类／六项自审 | 同节列出 | 核心契约 |
| `designing-ux/SKILL.md:47,74,120`、`design-patterns.md:20,67,124-130`、`reviewing-ux/references/ux-audit-checklist.md:8,9,26,44,48,72`、`systematic-debugging/SKILL.md:44`、`defense-in-depth.md:20,106,116` | 三种入口／五步流程／五个顶层键／五种模式／三段式／五类／十六条／七态／四个阶段／四个层 | 通用工艺与 UX 技能内部枚举的标题数字，成员紧随 | 核心契约（通用工艺口径未定） |
| `viewing-ledger-board/board/serve.py:6,112`、`requirements/capability.py:4` | 三种 kind | 代码契约注释 | 核心契约（代码） |
| `README.md:3,5,46` | 9 个岗位／九个角色速查／九个岗位 ×3 | 速查表与 roles.json 逐字同步（`test_readme.py:68`）；`test_readme.py:115-116` 反向锁着这三个数字 | 可去数字（去数字要连带改锚点） |
| `README.md:96` | 一席一角 | 原则名（一个 Bot 一个岗位），不是计数 | 核心契约 |
| `README.md:43` | 四步做一次 | 四步紧随列出 | 核心契约 |
| `scripts/build.py:15,19` | 九个岗位（docstring） | roles.json | 可去数字（注释） |

（模板内的「九岗」「最多 3 个候选」「brief 四段」「三步没走完」四处随本需求一并处理，不计入本表。）

### B. 兼容句（范围外 7 条 + 1 条供判）

原则：规则文本不写向后兼容逻辑，兼容归更新/安装模块。

| 位置 | 原句 | 判定 |
|---|---|---|
| `src/skills/tracking-issues/SKILL.md:104` | 已存在但无水位行的存量文件先补写水位行（取既有最大 BUG-NNN）再分配 | 兼容逻辑（无水位行的旧账本） |
| `src/skills/tracking-issues/scripts/issue-track:27` | 已存在无水位行(存量/他格式)先补写水位行 | 同上，代码侧 |
| `src/skills/tracking-issues/SKILL.md:25` | 旧档词 Critical/Important/Minor、P0-P4 非法，按残条目被跳过 | 兼容逻辑（旧定级词的存量条目） |
| `src/skills/viewing-ledger-board/board/capabilities/issues/capability.py:18` | 旧档值(如 P1)按残条目跳过 | 同上，代码侧 |
| `src/skills/viewing-ledger-board/board/capabilities/requirements/capability.py:14` | 日期-only 行(存量迁移卡)也认 | 兼容逻辑（旧事件行格式） |
| `src/skills/orchestrating-plans/scripts/plan-workspace:94` | a missing marker means … a pre-marker legacy one | 兼容逻辑（标记文件出现前建的旧工作区） |
| `src/scenarios/standalone/…/orchestrating-plans/references/worktrees.md:18` | 上轮 git 脚本建的在途 worktree……手工收尾一次即可，不做自动迁移 | 兼容逻辑（上一机制遗留，一次性） |
| `src/skills/tracking-issues/SKILL.md:90` | 报告用旧档词就按语义就近落严重/重要/次要 | **供业主判**：不是版本兼容，是把外部报告里的英文档词归一到本账本三档（输入归一） |

`README.md:80-82`「旧版已装怎么改名」与 `scripts/install.py`、`scripts/update.py` 的四档判定是兼容逻辑，但按原则本就归更新/安装模块，不列。

### C. 口径残留

无。原「`orchestrating-plans/SKILL.md:22` 借外部 Bot 先停下问业主」一条已并入本期（目标 3）。

## 定稿核对单

- 走查：构建者改模板 → 改 `orchestrating-plans` 两处 → 改锚点与 R6 注释 → 重建 → 全绿；漏改锚点 → `test_skill_wording`/`test_isolation` 红；漏删 `test_planning:292-294` 否定断言 → `test_planning` 红；手改 seats → `--check` 红；新文案带禁词 → 守卫红；漏改 R6 注释 → 测试仍绿但注释失实（验收 5 的人工核对项）。
- 对照：目标 1–3 ↔ 详细设计 1–4 ↔ 验收 1–7 一一对应；非目标（范围外清单、README、其余四节、`orchestrating-plans` 其余文字）未换说法混进正文；反目标 4 与非目标第 3 条互为表里。
- 边界：替换范围 = 「## 向其他岗位派活」起至「## 用户指令」前；新增文字 = 名单标题 + 三条 + 两个占位符；名单占位不动；删除 = 危险信号节全部；`orchestrating-plans` 改动 = `:18` 一个计数词 + `:22` 一条停下情形。
