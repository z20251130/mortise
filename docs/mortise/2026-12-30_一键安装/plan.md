# Mortise 一键安装 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪；每个任务交付时全部改动保持未提交状态，不执行任何 `git commit`，入库由统筹官统一按台账提交模式执行。执行顺序 Task 1 → 2 → 3 → 4 → 5，同一时间只允许一个执行角色改仓内文件（Task 3 依赖 Task 1 的探路结论与 Task 2 的清单产物；Task 4 依赖 Task 2 的真源文件）。

**Goal:** 为 Mortise 提供「一键安装」：README 给出一段可复制的提示词，发给任一 Orca Bot 后由其克隆或更新本仓并运行新增的 `scripts/install.py`——脚本依次完成构建、把未登记的岗位包登记为 Orca 项目、给未建的岗位出填好名称与负责内容的建 Bot 卡片（人点 Create bot，「关联项目」保持手动）、打印每个岗位的状态与剩余手动步骤。负责内容真源从「README 表格 + 测试常量」两处手抄收敛为新增的 `src/bot-charters.json` 一处；构建器多产出机器可读清单 `seats/orca/manifest.json`；README「在 Orca 里安装」改为新流程（原手动流程压缩为备选小节）、AGENTS.md「不给它加模板或安装命令」改为新规定，相关测试同步；`bash tests/run-all.sh` 全绿、`python3 scripts/build.py --check` 零漂移。重复运行安全：已登记的跳过、已建的跳过、不改任何已有 Bot 的设置；`git pull` 后再跑一次即为「补装新岗位」。

**Architecture:** 先用一次探路（Spike）实测 `orca repo add --json` 的成功返回形态与重复执行行为，两种结论都收敛为同一条成功判定规则写进安装器；随后 TDD 落地「真源 + 清单」：新增 `src/bot-charters.json`（9 条负责内容逐字取自 README 表格），`scripts/build.py` 在 `render_expected_tree` 中读取校验并多渲染 `seats/orca/manifest.json`（`--check` 的缺失/漂移/多余反扫自动覆盖新产物）；再 TDD 实现确定性安装器 `scripts/install.py`（四阶段状态机：预检 → 构建 → 登记 → 出卡 → 汇总；只依赖四条 `orca` 命令；测试全程用桩替身，绝不触真 Orca）；然后改写 `README.md`（三步新流程 + 提示词代码块 + 「备选：手动安装」小节）与 `AGENTS.md`（章程真源新规定），`tests/test_readme.py` 的负责内容比对改为对 `src/bot-charters.json` 并新增提示词锚点；最后撤销 UX 夹 spec 中已失效的「不新增安装脚本」非目标并做全量回归与交付卫生检查。岗位包内容（`seats/orca/<岗位id>/`）一字不动。

**Tech Stack:** JSON、Markdown、Python 3 标准库（`argparse`、`subprocess`、`pathlib`、`json`、`unittest`、`shutil`）、Bash（`tests/run-all.sh`）、`orca` CLI 1.4.327（仅约束 3 的四条命令）。

**Spec:** `docs/mortise/2026-12-30_一键安装/spec.md`（业主已定稿，本计划的约束性权威；计划与 spec 冲突时以 spec 为准）

## Global Constraints

- **仓库规范与手写区：** 只改 `src/`、`scripts/`、`tests/`、`README.md`、`AGENTS.md`，外加两处需求文档（本需求夹内文件；`docs/mortise/2026-12-29_新增UX设计师岗位/spec.md` 的一处撤销标注）。严禁手改 `seats/**`；`seats/orca/manifest.json` 是构建产物，只能由 `python3 scripts/build.py` 生成，不得手改。不恢复旧插件外壳（`roles/`、`.claude-plugin/`、`.agents/plugins/`、`src/project.json`）。
- **零第三方依赖：** 构建器与安装器只用 Python 3 标准库；不提供 Windows 批处理 / PowerShell 版本。安装器调用的 `orca` 命令名取环境变量 `ORCA_CLI_COMMAND`，缺省 `orca`。
- **Orca CLI 契约（安装器只依赖这四条）：** `orca repo list --json` → `result.repos[]`（每项含 `id`、`path`、`displayName`、`kind`）；`orca repo add --path <绝对路径> --kind folder --json`；`orca bot list --json` → `result.bots[]`（每项含 `id`、`name`、`agent`、`specialty`）；`orca bot create --offer --name <名> --purpose <负责内容> [--agent <id>] --json` → `ok: true` 且 `result.offered: true`。
- **Orca 调用成功判定（统一规则，兼容 Task 1 两种探路结论）：** 退出码 0 且（输出无法解析为 JSON，或解析出的顶层 `ok` 不为字面 `false`）⇔ 成功；退出码非 0 或顶层 `ok` 为 `false` ⇔ 失败。安装器的行为绝不依赖「对已登记路径重复执行 `repo add` 会成功」——登记前永远先比对 `repo list`，已登记路径不重复调用。
- **Bot 聊天判定：** 环境变量 `ORCA_AGENT_SESSION_ID` 非空视为在 Bot 聊天里；若预检判定在 Bot 聊天里而 `bot create` 返回 `invalid_argument` 且消息含 `bot's chat`，同样按「不在 Bot 聊天里」降级处理（记「待出卡」、`offersSkipped = true`），不算失败。
- **负责内容形态：** 每条单行、`1 <= len <= 200` 字符、不得含换行符（统筹官现句 190 字符，其余 74–77）。
- **红线与守卫不放松：** `tests/test_isolation_and_harnesses.py`、`tests/test_skill_wording.py`、`tests/_shared.py` 保持零 diff。R1–R5 扫 `src/` 与 `seats/` 全树文本文件（`.json` 在内），R6 只扫 `seats/orca/<岗位id>/` 下文件（`seats/orca/manifest.json` 不在其内）；`src/skills/`、`src/harness/`、`src/roles.json` 仍禁会话路由词（`--chat`、`home chat`）与平台词（`orca`、`关联项目`、`SOUL.md`、`岗位包`、`seats/orca`）；`src/bot-charters.json` 与 `seats/orca/manifest.json` 不在这两条守卫的扫描范围内，本需求无需改动任何守卫测试。
- **README 用词：** README 仍不得出现 `SOUL.md`；既有测试锚点全部保留：`orca repo add --path <Mortise 目录>/seats/orca/<岗位id> --kind folder`、`关联项目`、`只关联自己岗位的项目`、`设置 → 技能 → 关联项目`、`点名目标仓库目录`、`seats/orca/coordinator/.agents/skills/viewing-ledger-board/board/serve.py`、`如果这次更新改了负责内容表里的话`、`9 个岗位`、`九个岗位`、`九个角色速查`、`除统筹官外的各专业岗位 Bot 均可直接对话独立使用`，以及 9 个岗位 id 的反引号形态。
- **install.py 越界禁令：** 不读写 `~/.orca/` 下任何路径，不读写任何 Bot 的 `bot.json` / 章程文件；不调用四条以外的 `orca` 子命令，不用 `orca skills install`、不用 `orca bot import`；git 只用三条只读命令（`rev-parse --short HEAD`、`branch --show-current`、`status --porcelain`，均带 `-C <root>`），任一失败不致命、版本信息记为未知；严禁 `import` 构建器内部函数，`scripts/build.py` 只以子进程方式调用；子进程一律参数列表传递（不经 shell）+ `encoding="utf-8"`，命令行里的负责内容作为单个 argv 传入。
- **TDD 与交付纪律：** 每任务先写失败测试（RED）再最小实现（GREEN）；不动 `seats/orca/<岗位id>/` 下任何文件、不动守卫三文件；任务交付时全部改动保持未提交。

## Review Focus

- **反目标 1（幂等）：** 重复运行产生重复项目或重复 Bot、改动或重建已有 Bot（丢会话/章程被覆盖）= 直接打回。核对阶段 2/3 的「已在集合/名单则跳过」规则与桩用例「重跑」「补装」「同名 Bot 已存在视为已建不动」。
- **反目标 2（越界写）：** 安装器出现任何 `~/.orca/` 写路径、四条以外的 `orca` 子命令、非列表传参或非 utf-8 子进程、`import build.py` 内部函数 = 直接打回。
- **反目标 3（双源手抄回归）：** `tests/test_readme.py` 的负责内容比对必须指向 `src/bot-charters.json`，不得残留 `PURPOSE` / `COORDINATOR_PURPOSE` 常量逐字比对。
- **反目标 4（岗位包不变量）：** `seats/orca/<id>/` 仍只含 `.agents/skills/`；`seats/orca/manifest.json` 在 `seats/orca/` 顶层（岗位包之外）；`--check` 对清单缺失/漂移/多余的三个用例齐全。
- **反目标 5（半途状态）：** 失败路径必须停在前一阶段边界、stderr 贴出失败阶段名 + 完整命令 + Orca 错误原文、stdout 保留已完成部分、末尾带「修复后重新运行同一命令即可从断点继续」；纯终端里确有未建岗位时退出 2 并在末尾单独打印「在任一 Orca Bot 的聊天里让 Bot 运行：python3 <root 绝对路径>/scripts/install.py」。
- **反目标 6（守卫放松）：** 任何对 `REDLINE_GROUPS`、`LEGACY_WORDS`、会话路由词守卫的改动，或为过检而放宽既有断言的 diff，直接打回。
- **待决小项：** Task 1 的两种探路结论（`repo add` 成功输出含或不含 `ok: true`；重复执行成功或报错）都必须被 Global Constraints 的统一成功判定规则吸收；若探路发现重复 `repo add` 报错，安装器行为不得依赖重复 add 成功（现设计已满足，审查时核实实现确实先查 `repo list` 再 add）。

## File Structure

- Create `src/bot-charters.json`：9 岗位负责内容的唯一真源（顶层恰 `{"charters": {<岗位id>: <负责内容>}}`，值逐字取自 README 表格）。
- Modify `scripts/build.py`：新增 `bot-charters.json` 读取与校验（报错点名岗位与字段）；`render_expected_tree` 多产出 `seats/orca/manifest.json`；`check_project` / `build_project` / `validate_config` / `ROLE_FIELDS` 零逻辑改动。
- Create（构建产物，Task 2 交付后由构建生成，不手写）`seats/orca/manifest.json`：机器可读岗位清单。
- Create `scripts/install.py`：确定性安装器（`[--root DIR] [--dry-run] [--agent <id>] [--json]`，退出码 0 / 1 / 2，四阶段状态机）。
- Modify `tests/test_build.py`：`seats/orca` 条目集断言改形 + 清单渲染 / `--check` 覆盖 / charter 校验用例。
- Create `tests/test_install.py`：桩替身安装器套件（spec 点名的 ≥16 组场景，全程不触真 `orca`）。
- Modify `README.md`：「在 Orca 里安装」改三步新流程 + 提示词代码块；删「没有安装命令」句；新增「备选：手动安装」；「更新」节改写；负责内容表保留不动。
- Modify `AGENTS.md`：章程真源新规定、orca CLI 补充、目录速览三项、提示词锚点守护句。
- Modify `tests/test_readme.py`：删两常量、比对源改 `src/bot-charters.json`、新增提示词锚点。
- Modify `docs/mortise/2026-12-29_新增UX设计师岗位/spec.md`：一处非目标撤销标注（仅此一处）。

---

### Task 1: 探路核实 `orca repo add --json` 返回形态与幂等性（Spike，零仓内改动）

**Files:**
- Create: 无（本任务严禁改动仓内任何文件；结论写入任务交付报告）
- Test: 本机 Orca（1.4.327）实测

**Interfaces:**
- Produces: 任务交付报告（Task 1 报告）载明的两条结论——①`repo add --json` 成功输出的逐字形态（含或不含顶层 `ok` 字段及其值、`result` 内容）；②对同一路径重复执行 `repo add` 的行为（成功或报错原文）——以及它们到 Global Constraints「统一成功判定规则」的映射确认。

- [x] **Step 1: 确认命令面与现状**

在普通终端（无需 Bot 聊天）运行 `orca repo --help`（必要时 `orca repo list --help`），记录子命令面：是否存在移除登记的命令（`remove` / `rm` / `unlink` 等拼写）及其参数形态；再跑 `orca repo list --json`，逐字记录输出结构（`result.repos[]` 各字段）。本任务绝不调用 `orca bot create`（避免残留建 Bot 卡片）。

- [x] **Step 2: 实测 `repo add` 成功形态**

`tmp=$(mktemp -d)` 后运行 `orca repo add --path "$tmp" --kind folder --json`，用 `tee` 把 stdout、stderr 与退出码逐字记入报告。重点记录：成功输出是否含顶层 `ok` 字段及其值；`result` 里有什么。

- [x] **Step 3: 实测重复执行幂等性**

对同一 `$tmp` 原样重跑同一条 `repo add` 命令，逐字记录第二次的 stdout、stderr 与退出码（成功输出或报错原文）。

- [x] **Step 4: 清理探测登记**

若 Step 1 找到移除命令：移除该探测登记，并复跑 `orca repo list --json` 复核列表不再含 `$tmp`。若不存在移除命令：在报告里明记「探测登记残留：<$tmp 绝对路径>，请业主在 Orca 里手动移除」。

- [x] **Step 5: 写结论与实现映射**

报告必须载明：①成功判定规则的确认——两种探路结论下，「退出码 0 且（输出无法解析为 JSON，或顶层 `ok` 不为字面 `false`）⇔ 成功」均成立；②幂等性结论——重复 add 成功则无影响；重复 add 报错也无影响，因为安装器先比对 `repo list`、已登记路径绝不重复 add（与 Task 3 实现各约定一次核对点）。

- [x] **Step 6: 验证零仓内改动并交付报告**

`git status --porcelain` 确认仓内零改动（探测目录在系统临时目录）；完整报告（命令、逐字输出、两条结论、映射确认）写入任务交付报告。

### Task 2: 真源 `src/bot-charters.json`、构建器校验与 `seats/orca/manifest.json` 渲染

**Files:**
- Create: `src/bot-charters.json`
- Modify: `scripts/build.py`
- Modify: `tests/test_build.py`
- Test: `tests/test_build.py`

**Interfaces:**
- Consumes: `src/roles.json`（9 岗位 `id` / `zhName` 及其顺序）；`README.md`「负责内容（建 Bot 时原样填入）」表格（逐字搬运源）。
- Produces: `src/bot-charters.json`——顶层恰为 `{"charters": {<岗位id>: <负责内容>}}`，键集合恰等于 `src/roles.json` 的 9 个岗位 id（不缺、不多），每值为非空单行字符串、长度 1–200。`scripts/build.py` 新增 charter 读取与校验（在 `render_expected_tree` 中与 `roles.json` 一同加载；违规以现有 `_fail` 风格报错到 stderr 并使构建以非零退出，消息点名岗位与字段）。`render_expected_tree` 多产出 `seats/orca/manifest.json`，内容契约：UTF-8 JSON，`json.dumps(ensure_ascii=False, indent=2)` 加末尾换行，文件模式 0644（随 `PRODUCT_FILE_MODE`）；顶层 `{"roles": [...]}`，数组顺序与 `src/roles.json` 一致；每项恰四字段：

```json
{
  "roles": [
    {
      "id": "coordinator",
      "name": "统筹官",
      "purpose": "你是**统筹官**岗位。……（bot-charters.json 中该 id 的值，逐字）",
      "path": "seats/orca/coordinator"
    }
  ]
}
```

- `check_project` 零逻辑改动：期望树多出清单一项后，缺失 / 漂移 / 多余由既有比对与反扫自动覆盖。

- [ ] **Step 1: 在 `tests/test_build.py` 编写失败契约测试**

①`seats/orca` 条目集断言改形：构建后 `seats/orca/` 顶层 = 9 个岗位目录 + `manifest.json`（目录集恰等于 `ROLE_IDS`，清单为文件）；既有「岗位包顶层只含 `.agents/skills/`」断言保持。②新增清单渲染用例：manifest 存在、恰 9 项、顺序与 `roles.json` 一致、每项恰四字段、`purpose` 与 `src/bot-charters.json` 对应值逐字相同、字节级格式为 indent 2 + 末尾换行、mode 0644。③新增 `--check` 覆盖用例各一：手删 `seats/orca/manifest.json` → 报缺失；改动其一个字节 → 报漂移；在 `seats/orca/` 放清单以外的多余文件 → 报多余。④新增 charter 校验用例：缺文件、顶层结构不是 `{"charters": ...}`、缺岗位、含未知岗位、空串、长度 201、含换行——各自失败且报错消息点名岗位与字段。

- [ ] **Step 2: 确认 RED**

`python3 -m unittest tests.test_build -v` 新用例全部失败（文件缺失 / 行为缺失），既有用例不因改形断言误红。

- [ ] **Step 3: 写 `src/bot-charters.json`**

顶层恰 `{"charters": {...}}`；键集合恰为 `coordinator`、`analyst`、`architect`、`developer`、`debugger`、`reviewer`、`auditor`、`skill-writer`、`ux-designer`；值从 `README.md`「负责内容（建 Bot 时原样填入）」表格逐字搬运（单行、1–200 字符；统筹官那条含 `--chat new` 与 `--chat <id>`，190 字符，逐字含反引号与星标）。不进 `ROLE_FIELDS`，`validate_config` 不改。

- [ ] **Step 4: 改 `scripts/build.py`**

新增读取与校验 `src/bot-charters.json` 的函数（命名由构建者定），在 `render_expected_tree` 中与 `roles.json` 一同加载、校验；错误消息按 spec 点名，形如：缺文件 / 非法 JSON / 顶层结构错按现有 `_fail` 风格点名文件与问题；`岗位「<id>」的负责内容长度 <N> 越界（须为 1–200 字符）`；`岗位「<id>」的负责内容不得含换行`；`bot-charters.json 缺少岗位: <id>`；`bot-charters.json 含未知岗位: <id>`。`render_expected_tree` 增产 `seats/orca/manifest.json`（契约见 Interfaces；`path` 为相对仓根的 POSIX 路径 `seats/orca/<id>`）。`check_project`、`build_project`、`validate_config`、`ROLE_FIELDS`、控制台成功输出 `构建完成：9 个岗位包 → <路径>` 均不改。

- [ ] **Step 5: 确认 GREEN 并全量回归**

`python3 scripts/build.py && python3 scripts/build.py --check` 退出 0，stdout 含 `构建完成：9 个岗位包` 与 `check 通过`；真实仓 `seats/orca/manifest.json` 由构建生成（预期新增的产物）；`bash tests/run-all.sh` 退出 0（`ALL GREEN`）。

- [ ] **Step 6: 交付报告**

`git diff --stat` 确认 `seats/orca/<岗位id>/` 下零改动、只有 `seats/orca/manifest.json` 新增；报告载明改动文件清单、测试摘要（含 RED→GREEN 证据）与疑虑。

### Task 3: 安装器 `scripts/install.py` 与桩替身套件 `tests/test_install.py`

**Files:**
- Create: `scripts/install.py`
- Create: `tests/test_install.py`
- Test: `tests/test_install.py`

**Interfaces:**
- Consumes: Task 2 的 `seats/orca/manifest.json`（清单契约，安装器唯一数据输入）；Task 1 报告的成功判定规则；`scripts/build.py`（仅以子进程 `python3 <root>/scripts/build.py --root <root>` 调用，标准输出与错误透传，严禁 import 其内部函数）。
- Produces: `python3 scripts/install.py [--root DIR] [--dry-run] [--agent <id>] [--json]`。退出码：`0` 全部阶段完成；`1` 失败（任何 `orca` 调用失败、构建失败、清单缺失且为 `--dry-run`）；`2` 部分完成（构建与登记已做，出卡阶段因不在 Bot 聊天里而跳过，且确有未建岗位）。`--root` 缺省为脚本所在仓根（与 `build.py` 同法推导），与当前工作目录无关。`--dry-run`：不构建、不登记、不出卡，只读 `repo list` / `bot list`，打印每条将执行的命令与每个跳过项及原因，汇总「本次登记 / 本次出卡」改显示「将登记 / 将出卡」，退出码 0（清单缺失或 `orca` 不可用除外；清单缺失报错退出 1，提示去掉 `--dry-run` 或先跑构建）。`--agent <id>` 给出时透传给每一条 `bot create --offer`，不给时不传。`--json` 最后输出一个对象到 stdout（失败时也输出，`error` 非空，退出码不变），字段固定为：`root`、`version`（含 `commit`、`branch`、`dirty` 三字段，取不到时为 `null`）、`dryRun`、`built`、`registered`、`alreadyRegistered`、`offered`、`alreadyBuilt`、`staleCharters`、`pendingOffers`、`staleRegistrations`、`inBotChat`、`offersSkipped`、`error`（`null` 或含 `stage`、`command`、`message` 三字段的对象）；数组字段按清单顺序，`--dry-run` 时 `registered` / `offered` 填将要执行的 id。

- [ ] **Step 1: 在 `tests/test_install.py` 搭桩基并编写失败用例**

桩方式由构建者二选一：经 `ORCA_CLI_COMMAND` 指向临时目录里的桩脚本，或向入口函数注入命令路径；桩按参数返回预置的 `repo list` / `bot list` / `repo add` / `bot create` 结果并记录每次调用；全套件不得调用真实 `orca`。至少覆盖 spec 点名的场景：①全新机器（登记 0、Bot 0，在 Bot 聊天里）：9 次 `repo add`、9 次 `bot create --offer`，参数逐项正确（绝对路径、`--kind folder`、名称、负责内容、无 `--agent`），stdout 含 9 行 `[登记]` 与 9 行 `[出卡]` 进度，退出 0；②重跑（登记 9、Bot 9）：0 次写调用，退出 0；③补装（登记 9、Bot 8）：恰 1 次 `bot create`，退出 0；④纯终端（无 `ORCA_AGENT_SESSION_ID`，有未建岗位）：0 次 `bot create`，退出 2，stdout 含「在任一 Orca Bot 的聊天里」；⑤纯终端且无未建岗位：退出 0；⑥`--dry-run`：0 次写调用，输出含将执行的命令；⑦`--agent codex`：每条 `bot create` 含 `--agent codex`；⑧`orca` 不在 PATH：退出 1 且桩未被调用；⑨`repo list` 失败：退出 1 且构建桩未被调用；⑩第 3 个 `repo add` 失败：退出 1，其后的 `repo add` 与全部 `bot create` 未被调用，stdout 含前 2 个「本次登记」；⑪`bot create` 返回 `bot's chat` 拒绝：剩余记「待出卡」，退出 2；⑫`bot create` 返回 `Unknown flag`：退出 1，stderr 含「请更新 Orca」；⑬清单损坏（非 JSON）：退出 1；⑭章程过期（某已建 Bot `specialty` 与清单 `purpose` 不同）：汇总标「已建·章程过期」、「下一步」含该岗位 purpose 全文、`staleCharters` 含该 id、无写调用、退出 0；`specialty` 为空 → 标「已建·章程无法核对」；⑮过期登记（`repo list` 含 `<root>/seats/orca/old-seat`）：汇总末尾列出该路径、`staleRegistrations` 含它、无写调用；⑯版本行：git 桩可用时含短哈希，git 不可用时含「版本未知」且不算失败。

- [ ] **Step 2: 确认 RED**

`python3 -m unittest tests.test_install -v` 新用例全部失败（`scripts/install.py` 尚不存在）。

- [ ] **Step 3: 实现 `scripts/install.py`**

四阶段状态机，顺序固定，任一阶段失败即停止后续：**阶段 0 预检**——`shutil.which(<orca 命令>)` 找不到 → stderr「未找到 orca 命令，请确认 Orca 已安装且在 PATH 中」退出 1（此前不做任何事）；`orca repo list --json` 失败 → stderr 贴错误原文并提示「Orca 运行时不可达，先打开 Orca」退出 1；记 `inBotChat = bool(os.environ.get("ORCA_AGENT_SESSION_ID"))`。**阶段 1 构建**——子进程运行 `python3 <root>/scripts/build.py --root <root>` 透传输出，非零退出 1；读 `seats/orca/manifest.json`，读不到或非合法 JSON → stderr「清单缺失或损坏，请重跑构建」退出 1；`--dry-run` 跳过本阶段（清单缺失按前句退出 1）。**阶段 2 登记**——`result.repos[].path` 逐个 `os.path.realpath` 得集合 S；清单每项 `abs = realpath(root / path)`，`abs ∈ S` 记「已登记」；否则 `orca repo add --path <abs> --kind folder --json`（成功判定按 Global Constraints 统一规则），失败 → stderr 贴命令与错误原文退出 1；S 中位于 `realpath(root)/seats/orca/` 之下但目录名不在清单 id 集合的条目记「过期登记」，只在汇总提示。**阶段 3 出卡**——先 `orca bot list --json`（失败退出 1；纯终端亦可调用），取 `name` 集合 N 与 `specialty`；清单每项：`name ∈ N` 记「已建」不动（未点 Create bot 的卡片不在 N，重跑再出一张旧的忽略），并 `strip()` 后精确比对 `specialty` 与清单 `purpose`——相同「已建」、不同「已建·章程过期」、缺失或空「已建·章程无法核对」；`name ∉ N` 且不在 Bot 聊天 → 记「待出卡」、`offersSkipped = true`；`name ∉ N` 且在 Bot 聊天 → `orca bot create --offer --name <name> --purpose <purpose> [--agent <id>] --json`：`ok: true` 且 `result.offered: true` 记「本次出卡」；`ok: false` 且 `error.code == "invalid_argument"` 且消息含 `bot's chat` → 该岗位与其后未建岗位记「待出卡」、`offersSkipped = true`、不算失败；其他失败 → stderr 贴命令与错误原文退出 1，错误文本含 `Unknown command` 或 `Unknown flag` 时追加「当前 Orca 不支持 bot create --offer，请更新 Orca 后重试」。**阶段 4 汇总**——中文 stdout（`--json` 时不打印进度行与表格只输出 JSON）：阶段 2/3 每次写调用先打印进度行 `[登记] <岗位id> → 已登记` / `[出卡] <岗位名> → 卡片已出`（`--dry-run` 为 `[将登记]` / `[将出卡]`）；表格首行含 root、版本短哈希、分支、dirty 标记（git 三只读命令任一失败写「非 git 检出，版本未知」不算失败）；「项目」列 `已登记 / 本次登记`，「Bot」列 `已建 / 已建·章程过期 / 已建·章程无法核对 / 本次出卡 / 待出卡`，「下一步」列按 spec（「本次出卡」写点 Create bot 与关联项目两步，「已建·章程过期」写改章程指引并给该岗位 purpose 全文，「待出卡」写在 Bot 聊天里运行的命令，其余 `—`）；退出码在此裁定：存在「待出卡」→ 2，否则 0（章程过期与过期登记不影响退出码）；`offersSkipped` 为真末尾单独一行打印同一条命令；存在过期登记末尾列出路径。失败输出：stderr 贴失败阶段名、完整命令、Orca 错误原文；stdout 打印已完成部分；末尾「修复后重新运行同一命令即可从断点继续」。实现约束照 Global Constraints（列表传参 + utf-8、`ORCA_CLI_COMMAND` 缺省 `orca`、不读写 `~/.orca/`、只用四条子命令、git 三条只读命令、不 import 构建器）。

- [ ] **Step 4: 确认 GREEN 并全量回归**

`python3 -m unittest tests.test_install -v` 全绿；`bash tests/run-all.sh` 退出 0（`ALL GREEN`）。

- [ ] **Step 5: 真机只读冒烟并交付报告**

本机真机跑 `python3 scripts/install.py --dry-run --json`：退出 0、JSON 字段齐全、零写调用（9 岗已登记、9 Bot 已建应全显「已登记 / 已建」，统筹官按其旧版章程预期显示「已建·章程过期」——此观察记入报告供交付后验收比对，不作为本任务判据）。完整报告写入任务交付报告（改动文件、测试摘要、冒烟输出摘要、疑虑）。

### Task 4: README 新安装流程、AGENTS 新规定与 `tests/test_readme.py` 锚点同步

**Files:**
- Modify: `README.md`
- Modify: `AGENTS.md`
- Modify: `tests/test_readme.py`
- Test: `tests/test_readme.py`

**Interfaces:**
- Consumes: Task 2 的 `src/bot-charters.json`（负责内容表比对真源）；Task 3 的 `scripts/install.py`（锚点指向的脚本路径）。
- Produces: README「在 Orca 里安装」三步新流程 + 提示词代码块 + 「备选：手动安装」小节；AGENTS.md 章程真源新规定（推翻「不给它加模板或安装命令」）；`tests/test_readme.py` 删 `PURPOSE` / `COORDINATOR_PURPOSE` 常量、比对源改 `src/bot-charters.json`、新增锚点。

- [ ] **Step 1: 在 `tests/test_readme.py` 编写失败测试**

删除 `PURPOSE` 与 `COORDINATOR_PURPOSE` 常量；「负责内容（建 Bot 时原样填入）」表逐行改为与 `src/bot-charters.json` 中该岗位值逐字比对（职责表断言不变）；`--chat new`、`--chat <id>`、`Home Chat` 各恰一次、`--chat` 恰两次的断言保留；`test_readme_install_section_is_complete` 新增必含锚点：`scripts/install.py`、`备选：手动安装`、`请把 Mortise 安装到这台机器的 Orca 里`、`git clone https://github.com/z20251130/mortise.git`、`一行都不要省`、`对每张标「本次出卡」的卡片点 Create bot`；禁词表不变（含 `SOUL.md`）；`test_agents_md_describes_the_seat_product` 的必含词「README 里有 9 句现成的话」改为「`src/bot-charters.json`」，并新增必含 `scripts/install.py`。

- [ ] **Step 2: 确认 RED**

`python3 -m unittest tests.test_readme -v` 新锚点与比对源用例失败，既有保留断言不误红。

- [ ] **Step 3: 改写 `README.md`**

「在 Orca 里安装」改为三步：①**复制提示词**（想装到别处把其中的 `~/mortise` 改成你的目录）；②**发给任一 Orca Bot**（Bot 克隆或更新仓库、运行安装脚本、把结果表转给你并在聊天里出建 Bot 卡片；前提：本机有 `git` 与 `python3`，Orca 提供 `orca bot create --offer`，本机 1.4.327 验证）；③**点卡片 + 关联项目**（每张卡片点「Create bot」，agent 可在卡片上改；每个 Bot 打开设置 → 技能 → 关联项目，只选它自己岗位那一项）。提示词放在纯文本代码块中，四条指令的要素不得缺（措辞可润色），以下为基线：

```text
请把 Mortise 安装到这台机器的 Orca 里。
1. 目录 ~/mortise 不存在就 git clone https://github.com/z20251130/mortise.git ~/mortise，已存在就 git pull；拉取失败就把 git 的输出发给我并停下。
2. 运行 python3 ~/mortise/scripts/install.py。
3. 脚本打印的「Mortise 安装结果」表格原样转给我，一行都不要省。
4. 最后告诉我：对每张标「本次出卡」的卡片点 Create bot，再到每个 Bot 的 设置 → 技能 → 关联项目，只勾它自己岗位那一项。
```

提示词里不出现 `SOUL.md`、不出现负责内容原文；删除「没有安装命令，也不用对 Bot 说任何话」句。新增小节「备选：手动安装」：压缩保留原 4 步（`orca repo add --path <Mortise 目录>/seats/orca/<岗位id> --kind folder` 命令、9 个岗位 id 列表、「建 Bot 时负责内容从下表原样填入」、关联项目一步），加一句「不想用提示词或脚本不可用时按此手动」。「负责内容（建 Bot 时原样填入）」表格保留不动。「更新」节改为：把同一段提示词再发一次给任一 Orca Bot 即可（Bot 会 `git pull` 并重跑脚本；只跑 `scripts/build.py` 也行）；新增岗位自动登记并出卡；章程还是旧版的 Bot 标「章程过期」并打印新句，到该 Bot 设置里改或直接对它说（保留锚点「如果这次更新改了负责内容表里的话」）。「一席一角」「本地台账看板」「日常使用」不动；Global Constraints 所列既有锚点全数保留。

- [ ] **Step 4: 改 `AGENTS.md`**

「Bot 的章程不由本仓生成」一条改为：Bot 的章程不由本仓生成模板文件；它是建 Bot 时填的负责内容，真源在 `src/bot-charters.json`，README 表格与之一致由测试守护；`scripts/install.py` 经 Orca 出卡时自动填入。「不修改本仓以外的任何文件」一条补充：安装器对 Orca 的改动全部经 `orca` CLI，不直接写 `~/.orca/`。「目录速览」加 `scripts/install.py`、`src/bot-charters.json`、`seats/orca/manifest.json`（标 `[生成]`）。补一句：安装入口是 README 里的提示词，要素由 `tests/test_readme.py` 锚点守护，改提示词先改锚点。「修改与验证流程」不动。

- [ ] **Step 5: 确认 GREEN 并全量回归，交付报告**

`python3 -m unittest tests.test_readme -v` 全绿；`bash tests/run-all.sh` 退出 0（`ALL GREEN`）；`grep -c 'SOUL.md' README.md` 为 0。报告载明改动文件、测试摘要与 README 改写前后小节对照。

### Task 5: 撤销 UX 夹 spec 非目标 + 全量回归与交付卫生检查

**Files:**
- Modify: `docs/mortise/2026-12-29_新增UX设计师岗位/spec.md`（仅一处）
- Test: 全量套件

**Interfaces:**
- Consumes: Task 2–4 全部已完成的改动。
- Produces: UX 夹 spec 中已失效非目标的撤销标注；spec 验收判据 1–3 的新鲜证据。

- [ ] **Step 1: 撤销标注**

`docs/mortise/2026-12-29_新增UX设计师岗位/spec.md`「### 非目标」中的条目「不在本仓新增宿主 Bot 自动安装脚本或生成 Bot 负责内容文件（沿用 `README.md` 表格维护）。」在该条目内追加撤销标注：（已由需求 20261230173439 一键安装撤销：本仓新增 `scripts/install.py` 安装器与 `src/bot-charters.json` 章程真源）。只改这一条，该 spec 其余内容一字不动。

- [ ] **Step 2: 全量回归与交付卫生**

`python3 scripts/build.py && python3 scripts/build.py --check` 退出 0（stdout 含 `构建完成：9 个岗位包` 与 `check 通过`）；`bash tests/run-all.sh` 退出 0（`ALL GREEN`）；`git status --porcelain` 与 `git diff --stat` 核对改动面恰为：`src/bot-charters.json`（新增）、`scripts/build.py`、`scripts/install.py`（新增）、`README.md`、`AGENTS.md`、`tests/test_build.py`、`tests/test_install.py`（新增）、`tests/test_readme.py`、`docs/mortise/2026-12-30_一键安装/`（需求夹）、`docs/mortise/2026-12-29_新增UX设计师岗位/spec.md`（一处标注）、`seats/orca/manifest.json`（新增产物）；确认 `tests/test_isolation_and_harnesses.py`、`tests/test_skill_wording.py`、`tests/_shared.py` 无 diff，`seats/orca/<岗位id>/` 下零改动。全部改动保持未提交，不执行任何 git 写操作。

- [ ] **Step 3: 交付报告**

报告逐条给出 spec 验收判据 1–3 的证据（命令 + 退出码 + 输出关键行）：构建与零漂移；全量测试 `ALL GREEN`；红线与守卫未放松（三守卫文件零 diff、`git diff --stat` 无岗位包内文件）。

---

## 交付后验收（业主 / 统筹官执行，非开发任务）

以下对应 spec 验收判据 4–7，需真机 Orca，由统筹官在开发交付、过审入库后组织业主执行：

- [ ] **幂等重跑（spec 验收 4）：** 业主在本机 Bot 聊天里跑 `python3 <Mortise 目录>/scripts/install.py --dry-run` 退出 0，输出「已登记 9」与 9 个「已建」（统筹官标「已建·章程过期」），不出现新卡片；去掉 `--dry-run` 再跑退出 0，汇总「本次登记 0、本次出卡 0」，无新卡片，`orca repo list` 与 `orca bot list` 条目数不变。
- [ ] **纯终端行为（spec 验收 6）：** 普通终端对一份临时克隆先 `python3 scripts/build.py` 再 `python3 scripts/install.py --dry-run` → 退出 0、9 岗标「待出卡」、不登记；然后真跑 → 登记完成、不出卡、退出 2、末尾打印到 Bot 聊天里运行的命令，`orca repo list` 多出 9 条（验后请业主自行清理该临时克隆的登记或留作真机补装）。
- [ ] **提示词闭环（spec 验收 7）：** 从 README 复制提示词（目录改成现有 Mortise 检出）发给任一 Orca Bot → Bot 完成 `git pull` 与脚本运行，聊天里出现「Mortise 安装结果」表格（已登记 9、本次 0、表头含版本短哈希）与两步提醒；统筹官一行标「已建·章程过期」并给出含 `--chat new` 的新句；无新卡片；Bot 未自行创建或修改任何 Bot。
- [ ] **首装与补装（spec 验收 5）：** 以 `tests/test_install.py` 桩用例为准（本机 9 Bot 已装齐无法真机复现首装）；下一次新增岗位时在 Bot 聊天里重跑命令，预期只出 1 张卡。
