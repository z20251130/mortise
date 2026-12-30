# Orca 统筹官跨岗位派活会话路由提示（短篇设计）

## 意图与缘由

在 Orca 环境下，`统筹官` 通过 `orca orchestration send --to bot:<name>` 向其他岗位 Bot 派活时，若不显式指定 `--chat`，消息会默认落入对方 Home Chat，造成跨任务上下文污染；但若一律盲目新开会话，同一任务的续轮、答疑或修复循环又会丢失上下文。

由于 Mortise 后续将支持多平台，本提示属于 Orca 宿主专属行为，仅落于 Orca 产出物中 `统筹官` 的「负责内容」一句话里，不污染跨平台 `src/` 技能源。

## 目标、非目标与反目标

- **目标**：在 `README.md` 的「负责内容（建 Bot 时原样填入）」表中，仅为 `统筹官` 追加一句 Orca 会话路由提示（区分新开 `--chat new` 与同任务复用 `--chat <id>`、避免默落 Home Chat），并同步更新 `tests/test_readme.py` 校验该差异，保持 `bash tests/run-all.sh` 全绿。
- **非目标**：不修改 `src/skills/`、`src/harness/`、`src/roles.json`、`scripts/build.py` 或 `seats/**`；不修改其他专业岗位 Bot 的负责内容；不新增安装或配置脚本。
- **反目标**：把 `orca` / `--chat` 等平台专有词写进 `src/skills/` 或 `src/harness/`；把所有派活一刀切写成「一律 `--chat new`」而忽略同任务复用场景；漏改 `tests/test_readme.py` 导致测试失败。

## 方案

- **采用方案（仅改 `README.md` 中 Orca 统筹官「负责内容」一句 + `tests/test_readme.py`）**：严格限定在 Orca 平台侧的统筹官负责内容格内，为未来多平台留净 `src/` 技能层，同时清晰区分新开（`--chat new`）与同任务复用（`--chat <id>`）。
- **否决方案**：
  - *分层双写（同步改 `src/skills/` + `role-roster.md`）*：因项目后续要做多平台，本期不把会话路由逻辑耦合进跨平台技能源与构建器。
  - *仅改 `src/skills/` 平台中立措辞*：无法给出 Orca 精确参数 `--chat new` / `--chat <id>`，不能直接防错。

## 约束

- `src/**` 与 `seats/**` 零改动，`python3 scripts/build.py --check` 保持零漂移。
- 仅 `统筹官` 一行的负责内容追加会话路由句；其余全部岗位保持原统一模板 `PURPOSE` 不变。
- `tests/test_readme.py` 保持既有正向/负向断言不缩水，并精确断言 `统筹官` 行含新开（`--chat new`）、复用（`--chat <id>`）与避免默落 Home Chat 的完整文案，其余岗位行严格等于原 `PURPOSE`。

## 改动内容

1. **`README.md`**：将「负责内容（建 Bot 时原样填入）」表中 `统筹官` 一行更新为：
   > 你是**统筹官**岗位。开始任何回应或行动之前，先调用 `using-mortise` 技能读你的岗位章程，并照它行事；整个会话期间你就是这个岗位。向其他岗位 Bot 派活时按任务隔离会话：新任务、盲审、终审、换人复修或原会话已关/不可达时加 `--chat new` 新开会话，同任务续轮、答疑或常规修复复用原会话 `--chat <id>`，避免默落对方 Home Chat。
2. **`tests/test_readme.py`**：保留统一常量 `PURPOSE` 校验全部非统筹官岗位，新增 `COORDINATOR_PURPOSE`（在 `PURPOSE` 后拼接上述精确单句）专检 `role["id"] == "coordinator"` 行。

## 留给构建者的部分

- `tests/test_readme.py` 中辅助分支写法与具体断言提示文案由实现者按代码库风格决定。

## 验收判据

- 运行 `bash tests/run-all.sh`，退出码 0，输出 `ALL GREEN`（含 `scripts/build.py --check` 零漂移与 `test_readme.py` 通过）。

## 定稿核对单

- **走查**：新建 Orca 统筹官 Bot 的人类按 `README.md` 复制负责内容 → 统筹官在新任务/盲审/终审时用 `--chat new`，同任务续轮/答疑/修复时复用 `--chat <id>`，不默落 Home Chat；新建其他专业岗位 Bot 的人类复制对应行 → 负责内容无多余统筹官指令；未来新增其他平台产出物 → `src/` 零 Orca 残留。
- **对照**：目标、非目标、反目标逐条与正文一致；无越界触碰 `src/` 或 `seats/`。
- **边界**：`README.md` 表格行数严格等于 `src/roles.json` 角色数；仅 `id == "coordinator"` 追加该句，单句落于同一 Markdown 表格单元格内无换行破坏表格结构；违背即被 `test_readme.py` 拦截失败。
