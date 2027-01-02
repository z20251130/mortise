# 派单必带回路句：统筹官收发一体转达纪律（短篇设计规格）

## 意图与缘由

隔离派工后，专业岗位无法替统筹官挂决定卡（跨 Bot 修改卡片状态被宿主拒绝），唯一走得通的回程是岗位把只有业主答得了的问题随回件交回统筹官，再由统筹官转成业主看得见的决定请求。

此前需求 20261231203726（#48）只补了统筹官的收件半句，未规定派单写法；实测中，同一岗位、同一章程下，派单写「请与业主确认」会在派工会话里直接发问（业主看不见，#71），派单写明回件转达则走通回路（#73）。本需求把统筹官的收发纪律改写成一条短句，一处管住所有被派岗位与所有统筹官会话，同时保持改写合一、不叠补丁。

## 目标、非目标与反目标

### 目标

1. 将 `src/roles.json` 中 `coordinator` 的 `positioning` 末句（原 #48 收件单句）原地改写为收发一体的单句（见「详细设计」），随统筹官章程渲染生效。
2. 更新 `tests/test_isolation_and_harnesses.py:558-574` 既有统筹官章程隔离测试：在保留「只有业主答得了的问题」探针基础上补验派单半句关键词（只验关键词，不锁整句），并继续确认其余八份章程、`manifest.json`、`README.md`、`role-roster.md` 均不含这些探针词。
3. 重建后：`seats/orca/coordinator/.agents/skills/using-mortise/SKILL.md` 同步更新，其余八岗及产物不变；`python3 scripts/build.py --check` 零漂移，`bash tests/run-all.sh` 全绿。

### 非目标

- 不改九岗共用模板 `src/harness/using-mortise.md.tmpl`、`src/bot-charters.json`、`README.md`、任何技能文档（`tracking-requirements`、`orchestrating-plans` 等）及其他八个岗位定义。
- 不在 `src/roles.json` 写入宿主专属词（如 `needs-you`、`orca`、`--chat`、`home chat`）。
- 不修改旧需求 20261231203726（#48）的 `spec.md`/`plan.md`；其「非目标 1 / 反目标 3（路 B 留白）」与「详细设计 1（原收件单句）」由本稿取代。
- 在途需求 #71（20270102035609）、#73（20270102031237）同动 `roles.json`/章程，其合入与变基排序不在本稿裁定。

### 反目标

即使测试全绿，出现以下任一仍视为失败：

1. 在原 #48 句子后叠写第二条规则，或把同条规则复制进技能文档／模板。
2. 写入「不写也知道」的非契约废话（如「自己能答能裁的照旧」、括号举例）或逐字话术模板。
3. 触发任何守卫（七条净化红线、会话路由词守卫、`standalone` 产物零 `orca` 守卫）。
4. 新句出现在统筹官 `using-mortise/SKILL.md` 之外的任何构建产物里（其余八份章程、`manifest.json`、`README.md`、`role-roster.md`）。
5. 测试锁死整句逐字文案，或手改 `seats/**`。

## 方案

- **采用（B · 派单必带回路句，落点 `src/roles.json` 统筹官 `positioning` 末句改写合一）**：一条规则只写一处，将原 #48 收件单句原地改写为收发一体（69 字 → 64 字），一处管所有被派岗位与所有统筹官会话。「业主看得见的决定请求」保持平台中立：在 Orca 上由宿主内置规则落成 `needs-you` 决定卡，在 `standalone` 等其他场景同样自洽；「业主要直接聊时明示」覆盖直聊例外；删去括号举例与「自己能答能裁的照旧」这类不写也知道的非契约内容。下一个新开的统筹官会话起生效，已开会话需 `/clear` 或新开重读。
- **否决「A · 保留现状」**：全靠每个统筹官会话临场写对交接单，已反复发生漏写走偏（#71）。
- **否决「C · 梳理师章程加一句」**：只管需求梳理师一个岗位，覆盖不了架构师、UX 设计师、开发等其他岗位，且扩大非统筹官改动面。
- **否决「D · 专业岗位自建卡挂决定请求」**：业主需分散看多处卡片，且迫使专业岗位新增记账动作、违背职责边界。
- **否决「E · 宿主支持跨 Bot 挂卡或派工会话可见」**：属宿主产品能力，超出 Mortise 仓库范围。
- **否决「写入共用模板 / `bot-charters.json` / 统筹官工作流技能」**：`using-mortise.md.tmpl` 为九岗共用模板，不应混入统筹官专属派单纪律；`bot-charters.json` 统筹官已 190/200 字，改后需逐台手改 Bot 卡片并同步 README；写入 `tracking-requirements` 或 `orchestrating-plans` 会分散多处、遗漏临时派活并违背「一条规则只写一处」。

## 详细设计

1. `src/roles.json` → `roles[]` 中 `id == "coordinator"` 的 `positioning`：将末尾原 #48 句子（`隔离派工的回件里，只有业主答得了的问题（选型、口径、拍板）收到当次就转成业主看得见的决定请求，不停在派工会话里等；你自己能答、能裁的照旧。`，69 字）原地替换为（同一段、不换行，64 字）：

   > 隔离派工时，派单默认写明只有业主答得了的问题随回件交回、不在派工会话里问，业主要直接聊时明示；收到当次转成业主看得见的决定请求。

   `positioning` 前文、其余字段及另外八个岗位逐字不变。
2. `tests/test_isolation_and_harnesses.py:558-574`（`test_coordinator_charter_alone_carries_decision_request_discipline`）：更新 docstring 为收发一体纪律口径；在现有探针 `"只有业主答得了的问题"` 之外增加 1–2 个派单半句关键词探针（只验关键词，不锁整句），同样断言仅统筹官章程命中，其余八份章程与 `seats/orca/manifest.json`、`README.md`、`role-roster.md` 均不含。
3. 运行 `python3 scripts/build.py` 重建 `seats/`。

## 约束

- 代码与构建产物改动面恰为 `src/roles.json`、`tests/test_isolation_and_harnesses.py`、`seats/orca/coordinator/.agents/skills/using-mortise/SKILL.md`（由构建生成，不手改）；此外零代码改动。
- 新句 64 字，不含任何守卫禁词（七条净化红线、`--chat`/`home chat`、`orca`/`standalone`、`needs-you` 均零命中）。
- 仅此一句替代原句，不增第二句、不改技能与模板。

## 留给构建者的部分

派单半句探针关键词的具体选取（建议如 `"随回件"` 或 `"不在派工会话里问"`）、测试方法名与 docstring 措辞；与在途 #71/#73 涉及 `src/roles.json` 时的合入或变基排序。

## 验收判据

1. `python3 scripts/build.py && python3 scripts/build.py --check` 退出 0，stdout 含 `构建完成：9 个岗位包` 与 `check 通过`。
2. `bash tests/run-all.sh` 退出 0，stdout 含 `ALL GREEN`。
3. `seats/orca/coordinator/.agents/skills/using-mortise/SKILL.md` 含定稿句，不含旧尾句「自己能答、能裁的照旧」与「选型、口径、拍板」；其余八份 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 以及 `seats/orca/manifest.json`、`README.md`、`role-roster.md` 均不含「只有业主答得了的问题」与派单探针关键词。
4. 代码与构建产物 diff 文件清单恰为「约束」所列三文件，无手改 `seats/` 痕迹。
5. 人工抽查：新开统筹官会话派发一次常规任务——派单带回件转达说明，岗位回件带业主问题时统筹官当次转成业主看得见的决定请求；另抽查业主明示直聊的场景——派单改为明示直聊。

## 定稿核对单

- **走查**：查过，结论完备——维护者改写 `src/roles.json` 末句 → 更新隔离测试关键词 → `build.py` 重建 → `run-all.sh` 全绿；若误带禁词或 `orca` → 守卫红；若误改模板 → 其余八份章程含探针词 → 隔离测试红；若手改 `seats/` 或漏重建 → `--check` 红；若误改 `description` → `test_readme.py` 红。运行时两条路径（默认随回件转达、业主明示直聊例外）均有明确规定。
- **对照**：查过，结论一致——目标 1–3 ↔ 详细设计 1–3 ↔ 验收判据 1–4 一一对应；非目标（模板、`bot-charters.json`、README、工作流技能、其余八岗、旧 #48 文档）未换说法混入正文；反目标 1–5 与约束互为闭环。
- **边界**：查过，结论清晰——替换范围 = `src/roles.json` 统筹官 `positioning` 末句（69 字 → 64 字，同段不换行）；`positioning` 无长度硬上限（`build.py` 仅校非空字符串，120 字截断只作用于 `bot-charters.json` 的 `purpose`）；测试探针只锁关键词、不锁整句；生效边界为改后新开或 `/clear` 的统筹官会话。
