# 工作产物落点与 Excalidraw 协作沉淀 — 设计规格

## 意图与缘由

业主把两件事合为一件事统一收敛：
1. 把当前用 Excalidraw 共同画图讨论的方式沉淀进 Mortise；
2. 统一约束非仓库工作产物（临时文件、草稿、画布等）的产出位置。

现状问题：
- Mortise 无统一落点规则，仅在 `designing-ux` 与 `tracking-issues` 零散提及不要落仓／放临时目录，各会话各自建出 `/tmp/mortise-diff-preview/`、`/tmp/mortise-canvas/` 等目录；
- Excalidraw 协作技能仅停留在统筹官本机私有目录（本需求夹 `assets/excalidraw-canvas/` 存有其副本，其中 `assets/excalidraw-canvas/lib.py` 为本次 `scripts/lib.py` 的清理基线），未进 `src/`，且直接入共享层会触犯仓库两项硬守卫（`src/skills/` 禁场景名 `orca`、非统筹官 8 岗禁 R6 词 `docs/mortise/` 与「统筹官」）；
- 在 Orca 中用扩展打开不在任何已登记项目目录里的文件时，Orca 会把该目录永久登记为项目（且无 CLI 移除）。

## 目标、非目标与反目标

### 目标

1. **统一落点规则写一处、全岗生效**：在 `src/harness/using-mortise.md.tmpl` 新增一节「工作产物落点」（3–4 行），按「留档 vs 临时」定两类落点：随需求留档的材料（含画布、原型、截图）→ 需求夹 `assets/`；用完即弃的一次性草稿与中间物 → `/tmp/mortise/`，绝不落进目标仓库。
2. **对齐既有零散措辞（改写合并，不叠补丁）**：收口 `src/skills/designing-ux/SKILL.md` 与 `src/skills/tracking-issues/SKILL.md` 中重复的临时目录表述，使落点规则与 `/tmp/mortise/` 字面全仓只写一处。
3. **沉淀 `excalidraw-canvas` 技能（通用层 + Orca 场景叠加）**：
   - `src/skills/excalidraw-canvas/SKILL.md`：平台无关的共同画图协作契约与 Excalidraw 0.18 格式铁律，落点直接引用章程规则不重写；
   - `src/skills/excalidraw-canvas/scripts/lib.py`：整理去重、无全局状态的零依赖 Python 标准库原语模块；
   - `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`：Orca 专属的 `stablyai.orca-excalidraw` 打开/自检截图命令、非项目目录自动登记项目红线、以及保存不唤醒约定。
4. **配岗与边界口径自洽**：`src/roles.json` 为统筹官 `coordinator`、需求梳理师 `analyst`、架构师 `architect`、UX 设计师 `ux-designer` 4 岗加入 `excalidraw-canvas`，并原地改写 `analyst`、`architect`、`ux-designer` 边界句中与画布冲突的字面，使角色边界与随附技能无矛盾且不叠补丁句。
5. **构建与测试全绿**：更新测试矩阵、场景叠加校验与新技能测试，重建 `seats/`，确保 `scripts/build.py --check`（默认 `orca` 与 `standalone` 均无漂移/污染）与 `bash tests/run-all.sh` 全绿。

### 非目标

- **不挂需求的解释性画布与跨需求固定可见目录**：本期明示留白，不写进落点规则（`~/桌面/canvas/` 不进规则；也不把这类画布归入 `/tmp/mortise/`）。
- **不改 `scripts/build.py`、`scripts/install.py`、`scripts/update.py`、`README.md`、`src/bot-charters.json`**（复用现有场景叠加机制，零构建器改动）。
- **不动 `orchestrating-plans` 的计划草稿夹**（`<repo>/.mortise/workspace/<plan-slug>/` 是由 `plan-workspace` 管理的 git 忽略计划执行目录，不属于通用临时物）。
- **不引入 `gen.py` 示例脚本**（原本地副本为特定历史泳道图示例，复制了全套 `lib.py` 且含 R6 禁词「统筹官」）。
- **不新建本地 HTML 预览服务或可视化伴侣**（红线 R5 禁止），也不修改其余 5 个未配岗角色的任何内容。

### 反目标

即使测试全绿，出现以下任一仍视为失败：

1. 任一新增或改写文件命中七条内容红线（R1–R6、R4b）、`tests/_shared.py` 净化红线（含整词禁词）或 `test_skill_wording.py` 遗留词表；`src/skills/` 或 `src/harness/` 出现任何场景名（`orca`、`standalone`）或平台专有词；`seats/standalone/` 出现 `orca` 字样或 `references/editor.md`。
2. 落点规则中出现「跨需求固定目录」「`~/桌面/canvas/`」，或把不挂需求的画布写进 `/tmp/mortise/`。
3. `/tmp/mortise/` 路径字面在 `src/` 中写了两处及以上（违背单一出处），或在既有技能里以补丁句形式叠加规则而非改写合并。
4. `excalidraw-canvas/SKILL.md` 出现无信息量的通用范围句、领域枚举或多余研发框架词。
5. `lib.py` 保留模块级可变列表、固定随机种子或历史对话注释，或带入第三方依赖。
6. 手改 `seats/**`。

## 方案

### 1. 落点规则归属

- **采用：写入 `src/harness/using-mortise.md.tmpl`（「工作产物落点」一节，3–4 行）**。全仓唯一出处，9 岗每次开场必读，不新建流程、技能或文档类型；通用措辞（`需求夹 assets/`、`/tmp/mortise/`）不触碰场景名红线与非统筹官 R6 红线（不硬编码 `docs/mortise/`）。
- **否决：另建独立共享技能（如 `workspace-outputs`）配给 9 岗**。仅为两行规则造一个新技能违背精简原则，且日常生成临时截图或 payload 时容易漏触发，形同虚设。
- **否决：放进 `tracking-requirements` 由其他技能引用**。`tracking-requirements` 仅统筹官可见，且非统筹官 8 岗受 R6 禁止引用它。

### 2. Excalidraw 场景分层

- **采用：共享技能 + `orca` 场景叠加（`src/skills/excalidraw-canvas/` + `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`）**。完全复用 `scripts/build.py` 现有场景叠加机制（与 `orchestrating-plans/references/worktrees.md` 同构），零改构建器；`standalone` 构建产物保留标准 `.excalidraw` 读写能力且零 `orca` 污染；引用文件名用中性名 `references/editor.md`，避免在 `src/skills/` 正文写出 `orca`。
- **否决：改造 `scripts/build.py` 支持纯 `orca` 独有技能**。需扩 schema 与叠加校验，而 `.excalidraw` JSON 协作契约本身并非 Orca 专有，只有打开与截图命令属 Orca。

### 3. 随附代码取舍

- **采用：以需求夹 `assets/excalidraw-canvas/lib.py` 为基线迁移清理为纯标准库 `scripts/lib.py`，删去 `step_box` 与全局列表 `E`，弃用 `gen.py`**。Excalidraw 元素有 20 余项必填字段、双向箭头绑定与 CJK 字宽估算，无原语库手拼 JSON 极易漏字段错位；清理全局状态与历史示例函数后 `lib.py` 体量极小且零依赖。`gen.py` 仅是一次性历史样例且含 R6 禁词，剔除。
- **否决：纯文档零脚本**。每次画图都要重写同一套 JSON 骨架与字宽估算，易错且低效。
- **否决：保留 `step_box`（或改写为无状态版本）**。`step_box` 仅为特定编号泳道图服务，属具体图型模板而非通用原语；删去可保持 `lib.py` 精简通用。
- **绑定职责（设计判断）：采用「`arrow` 写箭头侧 + `bind` 幂等写图形侧」**。`arrow` 仅接收图形元素 ID 字符串，保持纯构造无入参就地变异副作用；`bind(box, ar)` 专注图形侧 `boundElements` 幂等追加，两步协同完成双向绑定。否决「`arrow` 接收图形 `dict` 并就地改写图形」或「扩展 `bind` 接管两端」，避免构造原语夹带隐式副作用或改变既有签名习惯。

### 4. 配岗与落点范围

- **落点范围**：仅覆盖「随需求留档 → 需求夹 `assets/`」与「一次性草稿/中间物 → `/tmp/mortise/`」；否决「新增第三类跨需求固定可见目录（`~/mortise-work/` 或 `~/桌面/canvas/`）」，不挂需求的解释性画布本期明示留白，避免为尚未定型的使用方式硬编码系统路径或引入额外目录迁移成本。
- **配岗**：配给统筹官、需求梳理师、架构师、UX 设计师 4 岗；否决全 9 岗共享，避免 5 个很少画图的执行与审查岗徒增会话上下文及只读边界字面摩擦。

## 详细设计

### 1. 统一落点规则（`src/harness/using-mortise.md.tmpl`）

在 `src/harness/using-mortise.md.tmpl` 增加简短一节「工作产物落点」（置于「流程优先铁律」与「向其他岗位派活」之间，或「用户指令」之前），表达两项契约：
- 随需求留档的材料（含画布、原型、截图等）→ 需求夹 `assets/`；
- 用完即弃的一次性草稿与中间物（自检截图、临时预览页、临时脚本、payload 等）→ `/tmp/mortise/`，绝不落进目标仓库。

不在模板中提及 `docs/mortise/`、`orca`、`standalone`、`worktree`、跨需求画布或 `~/桌面/canvas/`，不出现「插件」字样。

### 2. 既有技能对齐收口（改写合并，不叠补丁）

- `src/skills/designing-ux/SKILL.md:120`：删去末尾与章程重复的「；不把任何工作用脚本或临时文件落进调用方仓库」，该句只保留 UX 交付物三类与工作过程去向。
- `src/skills/tracking-issues/SKILL.md:104`：将「payload 文件用完即弃（放临时目录，别留在账本旁）」改写为按章程落临时根、用完即弃，不重复写出 `/tmp/mortise/` 字面。

### 3. 共享技能 `src/skills/excalidraw-canvas/`

#### `SKILL.md`
- **Frontmatter**：仅 `name: excalidraw-canvas` 与 `description: 何时使用：...`（精准触发条件：要在一张可共同涂改的图上讨论流程、架构、方案对比或结构布局时；`len(name) + len(description) <= 1024`）。
- **正文契约**（精简，只定思路、流程与格式坑，不写废话范围句与领域枚举）：
  1. **协作回路**：写标准 `.excalidraw`（JSON v2）→ 对方在画布直接编辑保存 → 读回同一文件识别改动（元素 `text`、新增元素、`isDeleted`）。具体编辑器打开、自检与宿主交互提示见 `references/editor.md`（相对路径写法，不写 `<本技能目录>/references/editor.md`；当前场景未提供时直接交付文件路径）。
  2. **落点引用**：随需求的画布落需求夹 `assets/<主题>.excalidraw`（目录不存在先建；已有同名文件视为续改）；临时生成脚本与自检截图按章程落临时根，用完即弃（不重复写出 `/tmp/mortise/` 字面）。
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

### 4. Orca 场景叠加 `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`

仅承载 Orca 专属交互（不进入 `seats/standalone/`；且因为会落入非统筹官岗位包，全文不得含 R1–R6、R4b 禁词及 `LEGACY_WORDS`，点名扩展时用 `stablyai.orca-excalidraw` 或「扩展」，不用「插件目录/插件包/插件根」等遗留词；临时路径用占位与「章程临时根」，不重复写出 `/tmp/mortise/` 字面）：
1. `stablyai.orca-excalidraw` 只提供编辑器，不提供 Bot 工具——直接读写磁盘 `.excalidraw`，画布实时反映文件变化。
2. 打开命令：`orca plugin open stablyai.orca-excalidraw --editor '<绝对路径>'`。
   - **项目登记红线**：打开不在任何已登记 Orca 项目目录里的文件时，Orca 会把其所在目录永久登记为项目（`orca repo list` 可见，无 CLI 移除）。挂需求的画布位于已登记仓库的需求夹 `assets/` 内，不会触发新登记；**绝不对章程临时根里的文件运行 `orca plugin open`**。
3. 自检截图：`orca plugin shot stablyai.orca-excalidraw --editor '<绝对路径>' --width 2400 --height 2000 --out '<临时截图路径>'`（输出落章程临时根，看完即弃）。已知行为：视口聚焦内容中部，底部元素需另截或按坐标核对；字体加载报错（`Failed to load font`）可忽略。
4. 保存不唤醒：提醒对方改完按 Ctrl+S（或开启 Editor Auto Save）后在对话里告知，再读回文件。

### 5. 配岗与边界一致性（`src/roles.json`）

- 为 `coordinator`、`analyst`、`architect`、`ux-designer` 4 岗的 `skills` 追加 `"excalidraw-canvas"`（不改 `description`，以免牵动 `README.md` 速查表）。
- 原地改写 4 处边界句（明确作用域为「目标仓库」，改写而非叠补丁，零红线词，确保使用 `excalidraw-canvas` 与章程临时根时无字面矛盾）：
  - `analyst` 第 1 条：将「严禁编写或修改任何代码：……」改写为「严禁编写或修改目标仓库的任何代码（业务、测试、探路、脚本与原型）；……」；
  - `analyst` 第 2 条：将「spec.md 是你唯一的成文交付物：……」改写为「spec.md 是你唯一的规格交付物（讨论画布等过程材料落需求夹 assets/）；不新建流程或文档类型，……」；
  - `architect` 第 2 条：将「仅允许创建或修改目标实施计划文档（.md）」改写为「目标仓库内仅允许创建或修改实施计划文档（.md）及需求夹 assets/ 下的讨论画布」；
  - `ux-designer` 第 2 条：设计模式明确作用域为「目标仓库内」并顺畅并入「及需求夹 assets/ 下的讨论画布」，评审模式仍保持 100% 纯只读。

### 6. 测试连带与新增校验

- `tests/test_isolation_and_harnesses.py`：
  - `EXPECTED_SKILLS` 为上述 4 岗加入 `"excalidraw-canvas"`；
  - `test_seat_skills_are_byte_identical_to_sources` 将原硬编码的 `orchestrating-plans` 场景叠加比对推广为通用逻辑：对任意岗位、任意技能，只要 `src/scenarios/orca/skills/<skill>` 存在即按相对路径并入期望树；
  - 断言九份 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 均含统一落点规则要素（`assets/` 与 `/tmp/mortise/`），且不含 `~/桌面/canvas/`。
- `tests/test_build.py`（或独立单测）：
  - 校验 `orca` 目标下恰有 4 岗含 `excalidraw-canvas/references/editor.md`，`standalone` 目标不含 `references/editor.md` 且全树零 `\borca\b`；
  - 校验 `excalidraw-canvas/SKILL.md` 满足 frontmatter 契约、`_shared.py` 净化红线与零拓扑约束；
  - 校验 `scripts/lib.py`：生成合法 Excalidraw v2 结构（含 `scene` 只写 `appState["currentItemFontFamily"]` 且不改入参 `elements`）、`rect` 产出 `rectangle` 且圆角 `{"type": 3}` / 直角 `None`、`arrow` 默认直角 `None` / 圆角 `{"type": 2}` 且 `len(points) < 2` 抛 `ValueError`、`arrow` 与 `bind` 协同完成双向绑定且 `bind` 幂等（且 `arrow` 不就地修改图形）、`text` 自由文本与多行尺寸、`tw` CJK/ASCII/窄标点/空串宽度、无 `E`/`step_box` 等全局可变状态。

## 约束

- **改动面**：`src/harness/using-mortise.md.tmpl`、`src/roles.json`、`src/skills/designing-ux/SKILL.md`、`src/skills/tracking-issues/SKILL.md`、新建 `src/skills/excalidraw-canvas/{SKILL.md,scripts/lib.py}`、新建 `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`、对应测试文件、`seats/**`（由构建器生成，禁止手改）。此外零改动。
- **零第三方依赖**：`scripts/lib.py` 仅使用 Python 3 标准库。
- **所有红线零命中**：R1–R6、R4b、`_shared.py` 净化词表、平台词守卫、`LEGACY_WORDS`、占位路径与脚本解释器前缀守卫。
- **规则精简**：`using-mortise.md.tmpl` 新增落点节控制在 3–4 行；`/tmp/mortise/` 字面全 `src/` 仅此一处；文案不加补丁句、不写领域枚举。

## 留给构建者的部分

- `using-mortise.md.tmpl`「工作产物落点」一节的具体位置（插在「流程优先铁律」后或「用户指令」前）与措辞打磨；
- `excalidraw-canvas/SKILL.md` 与 `references/editor.md` 的最终精简措辞；
- `scripts/lib.py` 的颜色常量定义（如 `INK` 与调色板）及新增测试放在既有测试文件还是新建独立 `tests/test_excalidraw_canvas.py`。

## 验收判据

1. `python3 scripts/build.py && python3 scripts/build.py --check` 退出 0；`tests/test_build.py` 在临时夹具中以 `--target standalone` 构建并校验 `check_project(root, "standalone") == []`、零 `\borca\b`、无 `excalidraw-canvas/references/editor.md`，且 4 个配岗均含 `excalidraw-canvas/{SKILL.md,scripts/lib.py}`。
2. `bash tests/run-all.sh` 退出 0，stdout 含 `ALL GREEN`。
3. 九份 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 全部包含 `assets/` 与 `/tmp/mortise/`，且 `grep -rn '/tmp/mortise' src/` 仅命中 `src/harness/using-mortise.md.tmpl` 一处；`src/` 全树 `grep -rn '桌面/canvas' src/` 零命中。
4. `seats/orca/{coordinator,analyst,architect,ux-designer}/.agents/skills/excalidraw-canvas/` 均包含 `SKILL.md`、`scripts/lib.py`、`references/editor.md`；其余 5 岗不含 `excalidraw-canvas/`。
5. `python3` 导入 `src/skills/excalidraw-canvas/scripts/lib.py` 构造含矩形、文本、双向绑定箭头的场景并 `json.dumps`，结果通过 Excalidraw v2 骨架与字段单测（`rect` 为 `rectangle` 且圆角 `{"type": 3}`、`arrow` 圆角 `{"type": 2}` 且 `len(points) < 2` 抛 `ValueError`、`arrow`＋`bind` 协同双向绑定且 `bind` 幂等、`text` 的 `containerId is None`、`scene` 仅写 `appState` 不改入参 `elements`）。
6. `git diff --stat` 文件清单落在「约束」改动面内，无 `seats/` 手改漂移。

## 定稿核对单

- **走查**：
  - 挂需求的画布（4 岗）：读章程落点 → 用 `lib.py` 写临时脚本至 `/tmp/mortise/` → 生成 `<需求夹>/assets/<主题>.excalidraw`（目录不存在先建；已有同名文件视为续改）→ Orca 场景按 `references/editor.md` 执行 `orca plugin open`（在已登记仓库内不新添项目）与 `orca plugin shot` 到 `/tmp/mortise/` 自检 → 提醒对方保存后告知 → 读回文件识别改动；读回损坏 JSON 时停止并报路径与错误，不覆写。
  - 纯草稿/中间物（全部 9 岗）：截图、临时预览页、脚本、`issue-track` payload 统一写 `/tmp/mortise/`（不可写时报错停下，不退回写入目标仓），绝不对其执行 `orca plugin open`。
  - 独立（standalone）场景：构建产物不含 `references/editor.md` 与 `orca` 字样；`excalidraw-canvas/SKILL.md` 注明无场景编辑器文件时直接交付 `.excalidraw` 路径。
  - 不挂需求的解释性画布：非目标明示留白，规则不作规定。
- **对照**：目标 1–5 ↔ 详细设计 1–6 ↔ 验收 1–6 一一对应；非目标（跨需求固定目录、`~/桌面/canvas/`、不挂需求画布、构建/安装/更新脚本、README、`.mortise/workspace/`、`gen.py`、HTML 预览服务、其余 5 岗）均未混入正文；反目标 1–6 均有对应约束或验收核验。
- **边界**：
  - 落点规则长度：3–4 行；`/tmp/mortise/` 在 `src/` 出现次数上限 = 1；
  - `SKILL.md` frontmatter：仅 `name` 与 `description` 两键，`name == "excalidraw-canvas"`，`description` 以 `何时使用：` 开头，总长 ≤ 1024；
  - `.excalidraw` 写入路径：需求夹 `assets/<主题>.excalidraw`（目录不存在先创建；不可写报错停下不退回写仓根）；读回非法 JSON 或缺 `elements` 报错停下不覆写；
  - `/tmp/mortise/`：不存在先创建；不可写或被非目录占用时报错停下不退回写目标仓；禁对其执行 `orca plugin open`；
  - `lib.py`：`tw("", size) == 0.0`（窄标点集 `"·.,:;'|!()[]-"`）；`rect` 圆角 `{"type": 3}` / 直角 `None`；`arrow` 默认直角 `None` / 圆角 `{"type": 2}`、`len(points) < 2` 抛 `ValueError`、不修改图形入参；`bind` 专注图形侧且同箭头 id 幂等；`scene` 仅写 `appState` 不改入参 `elements`；已删 `E` 与 `step_box`，无模块级可变全局状态、不写死随机种子。
