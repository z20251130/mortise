# 工作产物落点与 Excalidraw 协作沉淀 — 设计规格

## 意图与缘由

将两件事统一收敛为一套约定：
1. 把用 Excalidraw 共同画图讨论的协作方式沉淀进 Mortise；
2. 统一约束非仓库正式交付物（画布、临时草稿、中间产物等）的产出位置，使临时物归于需求夹内专用临时夹且不被 Git 扫描入库。

现状问题：
- Mortise 无统一落点规则，仅在 `designing-ux` 与 `tracking-issues` 零散提及不要落仓／放临时目录，各会话各自建出 `/tmp/mortise-diff-preview/`、`/tmp/mortise-canvas/` 等目录，脱离需求夹管理；
- 需求夹（`docs/mortise/<YYYY-MM-DD>_<需求名>/`）目前只有留档目录 `assets/`，缺少自带 Git 忽略机制的临时文件夹；
- Excalidraw 协作技能仅停留在统筹官本机私有目录（本需求夹 `assets/excalidraw-canvas/` 存有其副本，其中 `assets/excalidraw-canvas/lib.py` 为本次 `scripts/lib.py` 的清理基线），未进 `src/`，且直接入共享层会触犯仓库两项硬守卫（`src/skills/` 禁场景名 `orca`、非统筹官 8 岗禁 R6 词 `docs/mortise/` 与「统筹官」）；
- 在 Orca 中用扩展打开不在任何已登记项目目录里的文件时，Orca 会把该目录永久登记为项目（且无 CLI 移除）。

## 目标、非目标与反目标

### 目标

1. **统一落点规则写一处、全岗生效**：在 `src/harness/using-mortise.md.tmpl` 新增一节「工作产物落点」（3–4 行），按「留档 vs 临时」定需求夹内两类落点：随需求留档的材料（含画布、原型、截图）→ 需求夹 `assets/`；用完即弃的草稿与中间物 → 需求夹 `tmp/`（自带 `tmp/.gitignore` 含 `*` 与 `!/.gitignore`，被 Git 忽略），不散落到需求夹外或仓库其他位置。
2. **需求建档自带自忽略临时夹**：更新 `src/skills/tracking-requirements/scripts/requirement-track`（`cmd_init` 同步创建 `tmp/` 与 `tmp/.gitignore`）及 `src/skills/tracking-requirements/SKILL.md`（目录树与建档说明），保证 `git add <需求夹>` 与 `review-package --uncommitted` 仅纳入 `tmp/.gitignore` 而绝不带入临时物。
3. **对齐既有零散措辞（改写合并，不叠补丁）**：收口 `src/skills/designing-ux/SKILL.md:120` 与 `src/skills/tracking-issues/SKILL.md:104` 中重复或冲突的临时目录表述，使落点规则全仓只写一处。
4. **沉淀 `excalidraw-canvas` 技能（通用层 + Orca 场景叠加）**：
   - `src/skills/excalidraw-canvas/SKILL.md`：平台无关的共同画图协作契约与 Excalidraw 0.18 格式铁律，落点直接引用章程规则不重写；
   - `src/skills/excalidraw-canvas/scripts/lib.py`：以需求夹原副本为基线整理去重、无全局状态的零依赖 Python 标准库原语模块；
   - `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`：Orca 专属的 `stablyai.orca-excalidraw` 打开/自检截图命令、仓库外目录自动登记项目警告、禁止对临时夹文件运行 `orca plugin open` 及其真实理由、保存不唤醒约定。
5. **配岗与边界口径自洽**：`src/roles.json` 为统筹官 `coordinator`、需求梳理师 `analyst`、架构师 `architect`、UX 设计师 `ux-designer` 4 岗加入 `excalidraw-canvas`，原地改写 `analyst`、`architect`、`ux-designer` 边界句，并放宽 `analyst` 过严的排他与探路限制（允许按需交付梳理材料，以及自行写落需求夹 `tmp/` 的抛弃式探路代码，不设同意前提），同步改写 `analyst` 两份随附技能与对应测试锚点；`coordinator` 探路禁令与「经人类同意后委派」不动。
6. **构建与测试全绿**：更新测试矩阵、场景叠加校验、需求建档临时夹忽略/改名测试与新技能测试，重建 `seats/`，确保 `scripts/build.py --check`（默认 `orca` 及临时夹具 `standalone` 均无漂移/污染）与 `bash tests/run-all.sh` 全绿。

### 非目标

- **不挂需求的解释性画布、跨需求固定可见目录（`~/桌面/canvas/`）以及无需求夹上下文的临时物**：本期明示留白，不写进落点规则，不新开第三类目录，也不留 `/tmp` 兜底。
- **不改 `scripts/build.py`、`scripts/install.py`、`scripts/update.py`、`README.md`、`src/bot-charters.json`、`viewing-ledger-board`**（复用现有场景叠加机制；卡片 `README.md` schema 不变，看板解析器与页面零改动）。
- **不动 `orchestrating-plans` 的计划草稿夹**（`<repo>/.mortise/workspace/<plan-slug>/` 是由 `plan-workspace` 管理的 Git 忽略计划执行目录，与需求夹 `tmp/` 各自独立）。
- **不引入 `gen.py` 示例脚本**（原本地副本为特定历史泳道图示例，复制了全套 `lib.py` 且含 R6 禁词「统筹官」）。
- **不新建本地 HTML 预览服务或可视化伴侣**（红线 R5 禁止），也不修改其余 5 个未配岗角色的任何内容（`reviewer` 与 `auditor` 仍保持 100% 纯只读）。

### 反目标

即使测试全绿，出现以下任一仍视为失败：

1. 任一新增或改写文件命中七条内容红线（R1–R6、R4b）、`tests/_shared.py` 净化红线（含整词禁词）或 `test_skill_wording.py` 遗留词表与占位符规则；`src/skills/` 或 `src/harness/` 出现任何场景名（`orca`、`standalone`）或平台专有词；`seats/standalone/` 出现 `orca` 字样或 `references/editor.md`。
2. `src/` 中残留 `/tmp/mortise`、`~/桌面/canvas/`、跨需求固定目录或 `/tmp` 兜底规则。
3. 自忽略细则（`*` 与 `!/.gitignore`）在 `src/harness/using-mortise.md.tmpl` 与 `requirement-track` 脚本之外的技能正文里重复重写，或在既有技能/角色边界里以补丁句（「……除外」）叠加而非原地改写。
4. `git add <需求夹>` 或 `review-package --uncommitted` 将 `tmp/` 下的临时文件或子目录带进提交/审查包，或 `tmp/.gitignore` 本身未被 Git 跟踪。
5. `excalidraw-canvas/SKILL.md` 出现无信息量的通用范围句、领域枚举或多余研发框架词。
6. `lib.py` 保留 `E`、`step_box`、固定随机种子、历史对话注释或 `Orca` 注释，或带入第三方依赖。
7. 手改 `seats/**`。

## 方案

### 1. 落点规则归属

- **采用：写入 `src/harness/using-mortise.md.tmpl`（「工作产物落点」一节，3–4 行）**。全仓唯一规则出处，9 岗每次开场必读，不新建流程、技能或文档类型；通用措辞（`需求夹 assets/`、`需求夹 tmp/`）不触碰场景名红线与非统筹官 R6 红线（不硬编码 `docs/mortise/`）。
- **否决：另建独立共享技能（如 `workspace-outputs`）配给 9 岗**。仅为两行规则造一个新技能违背精简原则，且日常生成临时截图或 payload 时容易漏触发。
- **否决：只放进 `tracking-requirements` 由其他技能引用**。`tracking-requirements` 仅统筹官可见，非统筹官 8 岗受 R6 禁止引用它。

### 2. 临时夹落点与忽略机制

- **采用：`<需求夹>/tmp/` 配合目录内自忽略文件 `<需求夹>/tmp/.gitignore`（内容恰为两行 `*\n!/.gitignore\n`），由 `requirement-track init` 建档时创建、写入方缺时按需补齐**。临时物随需求聚合管理；`*` 忽略 `tmp/` 下全部文件与子目录（`git add <需求夹>`、`git status`、`review-package --uncommitted` 均不扫入）；`!/.gitignore` 使忽略文件本身随需求夹提交，重新克隆或检出后 `tmp/` 目录与忽略规则天然在位，且无需修改夹根或仓库根的 `.gitignore`。
- **否决：系统临时根 `/tmp/mortise/`**。临时物脱离需求夹散落到系统临时目录，与需求工作目录割裂。
- **否决：需求夹根 `.gitignore`（写 `tmp/`）**。Git 不跟踪空目录，检出后 `tmp/` 目录会消失；按需补建时还要处理夹根可能已有 `.gitignore` 的合并冲突。
- **否决：`tmp/.gitignore` 只写 `*`（同 `plan-workspace`）**。`.gitignore` 本身被忽略而无法随需求夹提交，检出后忽略规则丢失。

### 3. Excalidraw 场景分层

- **采用：共享技能 + `orca` 场景叠加（`src/skills/excalidraw-canvas/` + `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`）**。完全复用 `scripts/build.py` 现有场景叠加机制（与 `orchestrating-plans/references/worktrees.md` 同构），零改构建器；`standalone` 构建产物保留标准 `.excalidraw` 读写能力且零 `orca` 污染；引用文件名用中性名 `references/editor.md`，避免在 `src/skills/` 正文写出 `orca`。
- **否决：改造 `scripts/build.py` 支持纯 `orca` 独有技能**。需扩 schema 与叠加校验，而 `.excalidraw` JSON 协作契约本身并非 Orca 专有，只有打开与截图命令属 Orca。

### 4. 随附代码取舍

- **采用：以需求夹 `assets/excalidraw-canvas/lib.py` 为基线迁移清理为纯标准库 `scripts/lib.py`，删去 `step_box` 与全局列表 `E`，弃用 `gen.py`**。Excalidraw 元素有 20 余项必填字段、双向箭头绑定与 CJK 字宽估算，无原语库手拼 JSON 极易漏字段错位；清理全局状态与历史示例函数后 `lib.py` 体量极小且零依赖。`gen.py` 仅是一次性历史样例且含 R6 禁词，剔除。
- **否决：纯文档零脚本**。每次画图都要重写同一套 JSON 骨架与字宽估算，易错且低效。
- **否决：保留 `step_box`（或改写为无状态版本）**。`step_box` 仅为特定编号泳道图服务，属具体图型模板而非通用原语；删去可保持 `lib.py` 精简通用。
- **绑定职责（设计判断）：采用「`arrow` 写箭头侧 + `bind` 幂等写图形侧」**。`arrow` 仅接收图形元素 ID 字符串，保持纯构造无入参就地变异副作用；`bind(box, ar)` 专注图形侧 `boundElements` 幂等追加，两步协同完成双向绑定。否决「`arrow` 接收图形 `dict` 并就地改写图形」或「扩展 `bind` 接管两端」，避免构造原语夹带隐式副作用或改变既有签名习惯。

### 5. 配岗与留白范围

- **配岗**：配给统筹官、需求梳理师、架构师、UX 设计师 4 岗；否决全 9 岗共享，避免 5 个很少画图的执行与审查岗徒增会话上下文及只读边界字面摩擦。
- **留白范围**：仅覆盖需求夹内的留档（`assets/`）与临时（`tmp/`）两类；否决新增跨需求固定可见目录或 `/tmp` 兜底，不挂需求的画布与无需求夹上下文的临时物本期明示留白。

## 详细设计

### 1. 统一落点规则（`src/harness/using-mortise.md.tmpl`）

在 `src/harness/using-mortise.md.tmpl` 增加简短一节「工作产物落点」（3–4 行），表达两项契约：
- 随需求留档的材料（含画布、原型、截图等）落需求夹 `assets/`；
- 用完即弃的草稿与中间物（自检截图、临时预览页、临时脚本、payload 等）落需求夹 `tmp/`（写前确保 `tmp/.gitignore` 含 `*` 与 `!/.gitignore` 使其被 git 忽略），不散落到需求夹外或仓库其他位置。

不在模板中提及 `docs/mortise/`、`orca`、`standalone`、`worktree`、`/tmp/mortise`、`~/桌面/canvas/`，不出现「插件」字样，也不用「绝不落进目标仓库」这种与需求夹内 `tmp/` 矛盾的表述。

### 2. 需求建档同步（`src/skills/tracking-requirements/`）

- `src/skills/tracking-requirements/scripts/requirement-track`：
  - `cmd_init` 在创建 `docs/mortise/$name` 与 `docs/mortise/$name/assets` 时同步创建 `docs/mortise/$name/tmp`，并写入 `docs/mortise/$name/tmp/.gitignore`，内容固定为两行 `*\n!/.gitignore\n`（仅在新建目录时写，失败同样走 `die` 非零退出）；
  - 文件头部注释中 `init` 说明同步提及 `tmp/` 与自忽略 `.gitignore`；
  - 其余子命令（`改名`、`产物`、`恢复`、卡片 `README.md` schema）不变（`git mv` 整夹迁移时 `tmp/.gitignore` 随夹移动，忽略文件不阻断迁移）。
- `src/skills/tracking-requirements/SKILL.md`：
  - 目录树示意（`:22-28`）在 `assets/` 后补一行 `└── tmp/               # 临时物（自带 .gitignore，git 忽略）`；
  - 「建档」段（`:93`）同步改写为「建夹、建卡片（状态待梳理、优先级 P2）、`assets/` 与带自忽略 `.gitignore` 的 `tmp/`」。

### 3. 既有技能对齐收口（改写合并，不叠补丁）

- `src/skills/designing-ux/SKILL.md:120`：删去末尾重复且与需求夹 `tmp/` 冲突的「；不把任何工作用脚本或临时文件落进调用方仓库」，该句只保留 UX 交付物三类与工作过程去向。
- `src/skills/tracking-issues/SKILL.md:104`：将「payload 文件用完即弃（放临时目录，别留在账本旁）」改写为「payload 文件用完即弃，落点从章程（不留在账本旁）」。

### 4. 共享技能 `src/skills/excalidraw-canvas/`

#### `SKILL.md`
- **Frontmatter**：仅 `name: excalidraw-canvas` 与 `description: 何时使用：...`（精准触发条件：要在一张可共同涂改的图上讨论流程、架构、方案对比或结构布局时；`len(name) + len(description) <= 1024`）。
- **正文契约**（精简，只定思路、流程与格式坑，不写废话范围句与领域枚举）：
  1. **协作回路**：写标准 `.excalidraw`（JSON v2）→ 对方在画布直接编辑保存 → 读回同一文件识别改动（元素 `text`、新增元素、`isDeleted`）。具体编辑器打开、自检与宿主交互提示见 `references/editor.md`（相对路径写法，不写 `<本技能目录>/references/editor.md`；当前场景未提供时直接交付文件路径）。
  2. **落点引用**：随需求的画布落需求夹 `assets/<主题>.excalidraw`（目录不存在先建；已有同名文件视为续改）；临时生成脚本与自检截图按章程落需求夹 `tmp/`，用完即弃（不重复写出 `.gitignore` 规则细则）。
  3. **Excalidraw 0.18 格式铁律**：
     - 顶层骨架字段：`type: "excalidraw"`、`version: 2`、`source`、`elements`、`appState`（含 `gridSize: null`、`viewBackgroundColor`、`currentItemFontFamily`）、`files`；
     - 元素 `type` 必须是 `rectangle` / `ellipse` / `text` / `arrow` / `line` / `freedraw` / `frame`（禁用 `rect`，写了会静默消失无报错）；
     - 圆角 `roundness` 按元素类型取值：直角均取 `null`，`rectangle` 圆角取 `{"type": 3}`（自适应圆角），`arrow` 圆角取 `{"type": 2}`；多点箭头 `points` 相对起点 `(x, y)` 可为负；
     - 箭头与图形双向绑定须同时写两端：箭头侧设 `startBinding`/`endBinding`（含 `elementId`、`focus`、`gap`），图形侧 `boundElements` 追加 `{"id": 箭头id, "type": "arrow"}`（使用 `lib.py` 时 `arrow(..., start_box=..., end_box=...)` 与 `bind(box, ar)` 两步均须调用）；
     - 文本用自由文本（`containerId: null`）+ 相同 `groupIds` 与图形成组，不做容器绑定（防字宽估算偏差裁字）；
     - 字体与 CJK 宽：`fontFamily: 5`（手写中文回退）、`2`（无衬线）；全角 CJK 字宽约等于 `fontSize`，行高 `1.25`。
  4. **原语库指引**：原语库位于 `<本技能目录>/scripts/lib.py`（提及语境不触发内联调用前缀报错；若正文带 bash 围栏示例，调用须显式带 `python3 ` 前缀）。
  5. **读回失败处理**：目标 `.excalidraw` 非合法 JSON 或缺 `elements` 列表时，停止并把路径与错误转告对方，不覆写损坏文件。

#### `scripts/lib.py`
以需求夹 `assets/excalidraw-canvas/lib.py` 为基线迁移清理（纯 Python 3 标准库，import 零副作用，删除模块级 `E = []`、`step_box`、全局 `random.seed()` 以及注释中的历史对话内容与场景名 `Orca`）。公开接口契约如下（签名基线沿用原副本，以下明确补齐处标为设计判断）：
- `tw(s, size)`：单行文本宽度估算（空串返 `0.0`；`east_asian_width` 为 `W`/`F` 计 `size`，空格 `0.3 * size`，窄标点集合 `"·.,:;'|!()[]-"` 计 `0.36 * size`，其余 `0.56 * size`）；
- `uid()` / `sid()`：生成不重复的元素 id 与正整数 seed；
- `base(t, x, y, w, h, stroke=INK, bg="transparent", sw=2, style="solid", rough=1, fill="solid", group=None, round_=None, opacity=100)`：构造通用 Excalidraw v2 元素 dict，`group` 映射为 `groupIds: [group] if group else []`，`boundElements` 初始为 `[]`，`updated` 在构造时实时取当前毫秒时间戳；
- `rect(x, y, w, h, stroke=INK, bg="transparent", sw=2, style="solid", rough=1, group=None, sharp=False, opacity=100)`：恒产出 `type == "rectangle"`，`sharp=False` 取圆角 `{"type": 3}`、`sharp=True` 取直角 `None`；
- `ellipse(cx, cy, d, stroke=INK, bg="transparent", group=None)`（设计判断：沿用原副本圆心 `(cx, cy)` 与直径 `d` 的正圆签名，为 `stroke`/`bg` 补默认值）：产出 `type == "ellipse"`；
- `text(x, y, s, size=16, color=INK, align="left", group=None, valign="top", family=5)`：恒产出 `containerId is None` 的自由文本，按 `\n` 拆行计算 `w`/`h`（`lineHeight=1.25`）；
- `arrow(start, points, color=INK, sw=2, style="solid", group=None, start_box=None, end_box=None, start_focus=0.0, end_focus=0.0, start_head=None, end_head="arrow", sharp=True)`（设计判断：沿用 `start=(x, y)` 元组；补 `sharp=True` 开关，默认直角 `roundness=None`，`sharp=False` 圆角 `{"type": 2}`；`start_box`/`end_box` 收图形元素 ID 字符串且不修改图形 `dict`）：`len(points) < 2` 时抛 `ValueError`；
- `bind(box, ar)`（设计判断：专注图形侧，与 `arrow` 协同完成双向绑定）：将 `{"id": ar["id"], "type": "arrow"}` 写入 `box["boundElements"]`，同箭头 id 幂等不重复追加；
- `scene(elements, *, font_family=5, bg="#ffffff")`（设计判断：纯组装函数，不修改入参 `elements`）：组装完整 Excalidraw v2 顶层 dict，将 `font_family` 写入 `appState["currentItemFontFamily"]`（同 `gridSize: None`、`viewBackgroundColor: bg`），便于 `json.dump(..., ensure_ascii=False)` 落盘。

### 5. Orca 场景叠加 `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`

仅承载 Orca 专属交互（不进入 `seats/standalone/`；且因为会落入非统筹官岗位包，全文不得含 R1–R6、R4b 禁词、`LEGACY_WORDS` 及 `<…目录>` 形态占位符，点名扩展时用 `stablyai.orca-excalidraw` 或「扩展」，不重复写出 `.gitignore` 规则细则）：
1. `stablyai.orca-excalidraw` 只提供编辑器，不提供 Bot 工具——直接读写磁盘 `.excalidraw`，画布实时反映文件变化。
2. 打开命令：`orca plugin open stablyai.orca-excalidraw --editor '<绝对路径>'`。
   - **项目登记提醒**：打开不在任何已登记 Orca 项目里的文件时，Orca 会把其所在位置永久登记为项目（`orca repo list` 可见，无 CLI 移除）；挂需求的画布落需求夹 `assets/`（位于已登记仓库内）不会触发新登记。
   - **不打开临时夹文件**：**绝不对需求夹 `tmp/` 里的文件运行 `orca plugin open`**——`tmp/` 存的是用完即弃的临时物，不是供双方共同涂改并留档的画布；要共同涂改的画布一律落 `assets/` 再打开。
3. 自检截图：`orca plugin shot stablyai.orca-excalidraw --editor '<绝对路径>' --width 2400 --height 2000 --out '<临时截图路径>'`（输出按章程落需求夹 `tmp/`，看完即弃）。已知行为：视口聚焦内容中部，底部元素需另截或按坐标核对；字体加载报错（`Failed to load font`）可忽略。
4. 保存不唤醒：提醒对方改完按 Ctrl+S（或开启 Editor Auto Save）后在对话里告知，再读回文件。

### 6. 配岗与边界一致性（`src/roles.json`）

- 为 `coordinator`、`analyst`、`architect`、`ux-designer` 4 岗的 `skills` 追加 `"excalidraw-canvas"`（不改 `description`，以免牵动 `README.md` 速查表）。
- 原地改写 `analyst.positioning`（`:29`）末句及 4 处边界句（改写而非叠补丁，零红线词；`coordinator` 的探路禁令与其余 5 岗不变，`reviewer`/`auditor` 仍 100% 纯只读；现有测试无针对 `analyst` `positioning`/边界句的断言锚点）：
  - `analyst.positioning`（逐字）：`只做一件事：把用户的需求梳理清楚——面客澄清对话，起草并修订 spec.md 至用户点头定稿；跨条目体检矛盾、歧义与隐含假设。软件内外皆然，不绑定软件研发线：软件需求把定稿前的规格交可用的审查角色盲审并按三堆分流修订；非软件需求同卡同稿，至定稿即止。你不建档记账、不执行任何 Git 操作、不交付业务代码与单元测试（可自行写抛弃式探路代码，用完即弃）。`
  - `analyst` 第 1 条（逐字）：`不交付业务代码与单元测试（归各自岗位）；抛弃式探路（Spike）代码跳过计划/实现/审查流程，按章程落需求夹 tmp/，用完即弃、不算交付物（需交执行角色时写探路简报素材）`；
  - `analyst` 第 2 条（逐字）：`spec.md 是你唯一的规格交付物，梳理所用的讨论画布、分析脚本、原型与临时物等可按需交付（落点按章程）；plan.md、ux-spec.md、DESIGN.md 等归各自岗位`；
  - `architect` 第 2 条：将「仅允许创建或修改目标实施计划文档（.md）」改写为「仅允许创建或修改目标实施计划文档（.md），以及按章程落需求夹 assets/ 的讨论画布与 tmp/ 的临时物」；
  - `ux-designer` 第 2 条：设计模式允许列表顺畅并入「以及按章程落需求夹 assets/ 的讨论画布与 tmp/ 的临时物」，评审模式仍保持 100% 纯只读。

#### 随附技能探路口径同步（`analyst`）

两份技能属 `analyst` 包，改后仍须零命中 R6（不得含 `统筹官`、`docs/mortise/`、`requirement-track` 等）与 `_shared.py` 净化词表（含整词禁词）；保留「探路简报素材交调用流程派发」为可选路径（需执行环境或交执行角色跑时用）：

- `src/skills/clarifying-requirements/SKILL.md`（以下各行逐字替换；`:75`、`:162`、`:172` 已无同意前提，保持不变）：
  - `:32`：`有两件事不算实现：一次抛弃式 spike（快速试验构建）（见「用 Spike 摸清情况」），以及在他们选择跳过提问之后，照他们要求的去做。`
  - `:75`：`**做侦察。** 一旦有了一点底子、再深入看看会有帮助，就去看：更深入他们的代码库或项目、他们自己的文件和数据、或互联网。说明你查了什么、找到了什么。侦察是读与跑分析，不改仓库正式代码——需写抛弃式代码验证时见「用 Spike 摸清情况」。`
  - `:87`：``**用 Spike 摸清情况。** 代理式工作是瀑布式的，只是非常、非常快。一次快速的抛弃式构建，往往是弄清他们要什么、或某样东西行不行得通的最便宜方式。有帮助时就主动提出。当他们只想做个 spike 时，让开路。spike 不配测试或只配最少的测试，不追求无懈可击，跳过计划、实现和审查流程。**可自行写抛弃式探路代码**（按章程落需求夹 `tmp/`，用完即弃，不算交付物）；需交执行角色跑时（如缺执行环境），把目标与问题写成探路简报素材放进定稿回执，由调用流程派发 developer（开发工程师）或 debugger（排障师）。把 Spike 教给你的东西带回对话。``
  - `:160`：``两个例外。如果他们已选择跳过提问，本 skill 即告完成，这道闸门随之失效。一次抛弃式 spike 不算实现，可以直接走：自行写在需求夹 `tmp/`（用完即弃，不算交付物），或写成探路素材交调用流程派发执行角色；它保持「一次性」标记，保留其产物是一个新请求，须重新过这道闸门。``
  - `:162`：`设计文档获批即定稿：按「定稿回执」向调用流程回执四件事；后续计划、按需探路派发与实现环节由调用流程接续，本技能不做任何正式实现动作，也不执行任何 Git 操作。`
  - `:172`：`4. **探路简报素材**（需派发执行角色时）：探路目标与要回答的问题，交调用流程派发执行角色，结论转回下一轮修订；已亲自完成的探路只带结论。`
  - `:186`：``| 「这个 spike 代码不大，我顺手放进仓库目录」 | 抛弃式探路代码落需求夹 `tmp/`，用完即弃、不算交付物。 |``
- `src/skills/analyzing-requirements/SKILL.md`（以下各行逐字替换）：
  - `:47`：``从「交付物面世后最刁钻的使用者问题」反推：这份 spec 默认了什么？挑最危险的 1-3 个假设，提议**一次有既定通过与失败判据的小验证**——验证什么、怎么算通过、怎么算失败，各写一句。这就是探路（Spike）：可自行写抛弃式探路代码（按章程落需求夹 `tmp/`，用完即弃，不算交付物）；需交执行角色跑时，把目标与问题写成探路简报素材放进定稿回执，交调用流程派发 developer（开发工程师）或 debugger（排障师），结论转回下一轮修订。``
  - `:80`：``| 「这个假设我顺手写代码验证一下」 | 抛弃式探路落需求夹 `tmp/`，用完即弃、不算交付物；需派发时写探路简报素材。 |``

### 7. 测试连带与新增校验

- `tests/test_isolation_and_harnesses.py`：
  - `EXPECTED_SKILLS` 为上述 4 岗加入 `"excalidraw-canvas"`；
  - `test_seat_skills_are_byte_identical_to_sources` 将原硬编码的 `orchestrating-plans` 场景叠加比对推广为通用逻辑：对任意岗位、任意技能，只要 `src/scenarios/orca/skills/<skill>` 存在即按相对路径并入期望树；
  - 断言九份 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 均含统一落点规则要素（`assets/`、`tmp/`、`tmp/.gitignore`），且不含 `/tmp/mortise` 与 `桌面/canvas`。
- `tests/test_ledgers_and_board.py`：
  - 校验 `requirement-track init` 同步建出 `docs/mortise/<夹名>/tmp/` 与 `docs/mortise/<夹名>/tmp/.gitignore`（内容字节等于 `*\n!/.gitignore\n`）；
  - 在临时 Git 仓库实测：往 `tmp/` 写入普通文件与嵌套子目录文件后分别验证 `git add docs/mortise/<夹名>` 与 `git add -A`（镜像 `review-package --uncommitted` 行为），均仅暂存 `README.md` 与 `tmp/.gitignore`，临时文件与子目录全部被忽略；提交后 `git status --porcelain` 为空；带着 `tmp/` 里的被忽略文件执行 `requirement-track <id> 改名:<新名>`（`git mv` 路径）照常成功且 `tmp/.gitignore` 随夹迁移。
- `tests/test_planning_and_coord_skills.py`：
  - `:122-135`（`test_clarifying_requirements_allows_throwaway_spike_non_git_tolerance_and_no_visual_server`）：同步 `:127` 注释（去掉「经同意」，改为「可自行写抛弃式探路代码落 tmp/」）；既有断言（`"Spike"`、`"developer"`、`"抛弃式探路代码"`、`"tmp/"`、`"不算交付物"`、`assertNotIn("绝不亲自写", text)`）均保留，并补 `assertNotIn("经人类伙伴同意后", text)`、`assertNotIn("点头同意的一次 spike", text)`、`assertNotIn("他们同意的 spike", text)`；
  - `:151-162`（`test_analyzing_requirements_cross_item_health_check`）：同步 `:156` 注释（去掉「经同意」）；保留既有断言，并补 `assertNotIn("经人类伙伴同意后", text)` 与 `assertNotIn("须先获", text)`。
- `tests/test_build.py`（或独立单测）：
  - 校验 `orca` 目标下恰有 4 岗含 `excalidraw-canvas/references/editor.md`，`standalone` 目标不含 `references/editor.md` 且全树零 `\borca\b`；
  - 校验 `excalidraw-canvas/SKILL.md` 满足 frontmatter 契约、`_shared.py` 净化红线与零拓扑约束；
  - 校验 `scripts/lib.py`：生成合法 Excalidraw v2 结构（含 `scene` 只写 `appState["currentItemFontFamily"]` 且不改入参 `elements`）、`rect` 产出 `rectangle` 且圆角 `{"type": 3}` / 直角 `None`、`arrow` 默认直角 `None` / 圆角 `{"type": 2}` 且 `len(points) < 2` 抛 `ValueError`、`arrow` 与 `bind` 协同完成双向绑定且 `bind` 幂等（且 `arrow` 不就地修改图形）、`text` 自由文本与多行尺寸、`tw` CJK/ASCII/窄标点/空串宽度、无 `E`/`step_box` 等全局可变状态。

## 约束

- **改动面**：`src/harness/using-mortise.md.tmpl`、`src/roles.json`、`src/skills/tracking-requirements/scripts/requirement-track`、`src/skills/tracking-requirements/SKILL.md`、`src/skills/designing-ux/SKILL.md`、`src/skills/tracking-issues/SKILL.md`、`src/skills/clarifying-requirements/SKILL.md`、`src/skills/analyzing-requirements/SKILL.md`、新建 `src/skills/excalidraw-canvas/{SKILL.md,scripts/lib.py}`、新建 `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`、对应测试文件（含 `tests/test_planning_and_coord_skills.py`）、`seats/**`（由构建器生成，禁止手改）。此外零改动。
- **零第三方依赖**：`scripts/lib.py` 仅使用 Python 3 标准库；`requirement-track` 仅使用 bash 与既有标准工具。
- **所有红线零命中**：R1–R6、R4b、`_shared.py` 净化词表、平台词守卫、`LEGACY_WORDS`、占位路径（`src/` 不使用 `<…目录>` 形态占位符）与脚本解释器前缀守卫。
- **规则精简与唯一出处**：`using-mortise.md.tmpl` 新增落点节控制在 3–4 行；忽略规则细则（`!/.gitignore`）在技能文档中不重复重写；文案不加补丁句、不写领域枚举。

## 留给构建者的部分

- `using-mortise.md.tmpl`「工作产物落点」一节的具体位置（插在「流程优先铁律」后或「用户指令」前）与措辞打磨；
- `excalidraw-canvas/SKILL.md` 与 `references/editor.md` 的最终精简措辞；
- `scripts/lib.py` 的颜色常量定义（如 `INK` 与调色板）及新增测试放在既有测试文件还是新建独立 `tests/test_excalidraw_canvas.py`。

## 验收判据

1. `python3 scripts/build.py && python3 scripts/build.py --check` 退出 0；`tests/test_build.py` 在临时夹具中以 `--target standalone` 构建并校验 `check_project(root, "standalone") == []`、零 `\borca\b`、无 `excalidraw-canvas/references/editor.md`，且 4 个配岗均含 `excalidraw-canvas/{SKILL.md,scripts/lib.py}`。
2. `bash tests/run-all.sh` 退出 0，stdout 含 `ALL GREEN`。
3. 九份 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 全部包含 `assets/`、`tmp/` 与 `tmp/.gitignore`；`src/` 全树 `grep -rnE '/tmp/mortise|桌面/canvas' src/` 零命中；`grep -rlF '!/.gitignore' src/` 仅命中 `src/harness/using-mortise.md.tmpl` 与 `src/skills/tracking-requirements/scripts/requirement-track` 两份文件（文档规则唯一出处＋建档脚本实现）。
4. `tests/test_ledgers_and_board.py` 实测通过：`requirement-track init` 生成 `tmp/.gitignore`（`*\n!/.gitignore\n`），向 `tmp/` 写文件与子目录后 `git add <需求夹>` 与 `git add -A` 均仅暂存 `README.md` 与 `tmp/.gitignore`、忽略全部临时物，提交后 `git status --porcelain` 为空，且 `git mv` 改名通过。
5. `seats/orca/{coordinator,analyst,architect,ux-designer}/.agents/skills/excalidraw-canvas/` 均包含 `SKILL.md`、`scripts/lib.py`、`references/editor.md`；其余 5 岗不含 `excalidraw-canvas/`。
6. `python3` 导入 `src/skills/excalidraw-canvas/scripts/lib.py` 构造含矩形、文本、双向绑定箭头的场景并 `json.dumps`，结果通过 Excalidraw v2 骨架与字段单测（`rect` 为 `rectangle` 且圆角 `{"type": 3}`、`arrow` 圆角 `{"type": 2}` 且 `len(points) < 2` 抛 `ValueError`、`arrow`＋`bind` 协同双向绑定且 `bind` 幂等、`text` 的 `containerId is None`、`scene` 仅写 `appState` 不改入参 `elements`）。
7. `git diff --stat` 文件清单落在「约束」改动面内，无 `seats/` 手改漂移。
8. `src/roles.json` 的 `analyst`、`src/skills/clarifying-requirements/SKILL.md`、`src/skills/analyzing-requirements/SKILL.md` 均含「抛弃式探路代码」且不含「绝不亲自写」「经人类伙伴同意后」「须经人类伙伴同意」「须先获同意」「点头同意的一次 spike」「他们同意的 spike」；`src/roles.json` 中 `coordinator` 的探路禁令与「经人类同意后委派」未改动；`python3 -m unittest tests.test_planning_and_coord_skills -v` 退出 0。

## 定稿核对单

- **走查**：
  - 新建需求（统筹官）：`requirement-track init <夹名>` 自动建 `README.md`、`assets/`、`tmp/` 与 `tmp/.gitignore`（`*\n!/.gitignore\n`）→ `git add <需求夹>` 只提交卡片、文档、`assets/` 与 `tmp/.gitignore`，绝不带进 `tmp/` 临时物；`review-package --uncommitted` 同样忽略 `tmp/`；带临时物执行 `改名`（`git mv`）照常通过。
  - 挂需求的画布（4 岗）：读章程落点 → 写前确保 `<需求夹>/tmp/` 与 `tmp/.gitignore` 存在 → 用 `lib.py` 写临时脚本至 `<需求夹>/tmp/` → 生成 `<需求夹>/assets/<主题>.excalidraw`（目录不存在先建；已有同名文件视为续改）→ Orca 场景按 `references/editor.md` 对 `assets/` 下的画布执行 `orca plugin open`（在已登记仓库内不新添项目）与 `orca plugin shot` 输出到 `<需求夹>/tmp/` 自检（绝不对 `tmp/` 文件运行 `orca plugin open`）→ 提醒对方保存后告知 → 读回文件识别改动；读回损坏 JSON 时停止并报路径与错误，不覆写。
  - 临时草稿/中间物（需写临时物的岗位）：自检截图、临时预览页、临时脚本、`issue-track` payload 统一写 `<需求夹>/tmp/`（写前确保 `tmp/.gitignore` 含 `*` 与 `!/.gitignore`；不可写或被非目录占用时报错停下，不散落到需求夹外或仓库其他位置）；`reviewer`/`auditor` 保持 100% 纯只读不写任何文件。
  - `analyst` 探路（Spike）：可自行写抛弃式探路代码（按章程落需求夹 `tmp/`，跳过计划/实现/审查流程，用完即弃、不算交付物，不改仓库正式代码），或在缺执行环境等情况写探路简报素材交调用流程派发；结论带回对话；若要保留产物须作为新请求重新过闸门；仍不交付业务代码与单元测试。
  - 独立（standalone）场景：构建产物不含 `references/editor.md` 与 `orca` 字样；`excalidraw-canvas/SKILL.md` 注明无场景编辑器文件时直接交付 `.excalidraw` 路径。
  - 不挂需求的解释性画布与无需求夹上下文的临时物：非目标明示留白，规则不作规定。
- **对照**：目标 1–6 ↔ 详细设计 1–7 ↔ 验收 1–8 一一对应；非目标（跨需求固定目录、`~/桌面/canvas/`、不挂需求画布、无需求夹临时物、`/tmp` 兜底、构建/安装/更新脚本、README、看板、`bot-charters.json`、`.mortise/workspace/`、`gen.py`、HTML 预览服务、其余 5 岗、`coordinator` 探路禁令）均未混入正文；反目标 1–7 均有对应约束或验收核验。
- **边界**：
  - 落点规则长度：3–4 行；忽略规则正文出处 = 1（`using-mortise.md.tmpl`），脚本实现 = 1（`requirement-track`）；
  - `tmp/.gitignore`：位于 `<需求夹>/tmp/.gitignore`，精确内容为 `*\n!/.gitignore\n`（两行加末尾换行）；写入前不存在则创建；目标路径不可写或 `tmp` 被普通文件占用时报错停下，不退回写需求夹根或仓库其他位置；
  - `SKILL.md` frontmatter：仅 `name` 与 `description` 两键，`name == "excalidraw-canvas"`，`description` 以 `何时使用：` 开头，总长 ≤ 1024；
  - `.excalidraw` 写入路径：需求夹 `assets/<主题>.excalidraw`（目录不存在先创建；不可写报错停下不退回写仓根）；读回非法 JSON 或缺 `elements` 报错停下不覆写；
  - `lib.py`：`tw("", size) == 0.0`（窄标点集 `"·.,:;'|!()[]-"`）；`rect` 圆角 `{"type": 3}` / 直角 `None`；`arrow` 默认直角 `None` / 圆角 `{"type": 2}`、`len(points) < 2` 抛 `ValueError`、不修改图形入参；`bind` 专注图形侧且同箭头 id 幂等；`scene` 仅写 `appState` 不改入参 `elements`；已删 `E` 与 `step_box`，无模块级可变全局状态、不写死随机种子。
