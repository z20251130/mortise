# Mortise 更新机制 Implementation Plan

> **给执行者：** 按统筹官切分的任务简报逐任务实现本计划。步骤使用复选框（`- [ ]`）语法跟踪；每个任务交付时全部改动保持未提交状态，不执行任何 `git commit`，入库由统筹官统一按台账提交模式执行。执行顺序 Task 1 → 2 → 3 → 4 → 5，同一时间只允许一个执行角色改仓内文件（Task 2 消费 Task 1 的安装器新行为与基线格式；Task 3 的测试锚点依赖 Task 1/2 的脚本路径与结果名；Task 4 在全部任务交付后收口）。

**Goal:** 为 Mortise 提供正式的更新机制。安装目录固定为 `~/mortise`（README 删「想装到别处」括注，备选手动安装与本地台账看板的 `<Mortise 目录>` 统一改写为 `~/mortise`）；新增 `scripts/update.py` 一条固定命令完成更新——`git fetch` → 远端有更新才 `git pull --ff-only` → 调用现有安装器（构建、登记新岗位、出卡）→ 按安装基线比对 → 打印「Mortise 更新结果」，技能变更分成「已自动生效」与「要你动手」两堆，后者逐条编号覆盖六类人工事项（章程过期、本次出卡、待出卡、被移除岗位、旧位置登记、过期登记）；安装器每次成功运行后在检出根写 `.install-state.json` 基线（提交、时间、根路径、岗位 id 与名称列表），并把「指向其他目录下 `…/seats/orca/<清单内岗位id>`」的登记识别为旧位置登记（只提示）；`.gitignore` 根锚定基线文件；README「更新」节改写为这一条命令；AGENTS.md 目录速览与越界边界同步；相关测试同步；`bash tests/run-all.sh` 全绿、`python3 scripts/build.py --check` 零漂移。不做定时检查（否决 C）、不做自定义目录、不自动迁移已有安装——迁移是交付后业主一次性手工动作，不进脚本。

**Architecture:** 路线 B（专门更新入口 + 安装基线）。先改安装器：`probe_version` 增第四条只读命令 `rev-parse HEAD`，阶段 2 在过期登记之后新增旧位置登记集合，汇总新增对应段，`--json` 增 `elsewhereRegistrations` 与 `stateWritten`，四阶段之后新增阶段 5 写基线（`--dry-run` 与失败不写也不删）——安装器既有四阶段状态机、阶段 1 构建与阶段 3 出卡行为一字不动（Task 1）。再新增 `scripts/update.py`：十阶段顺序固定（定位 → 读旧基线 → git 只读前置 → `fetch` → behind/ahead 比对 → `pull --ff-only` → 以 `--json` 子进程调安装器并取 stdout 最后一个非空行解析 → 按基线 `git log --name-only` 逐岗位比对技能变更 → 文本报告 / `--json` → 基线已由安装器刷新，更新器不写）；`fetch` / `pull` 失败即停、git 原始输出贴 stderr、退出 1、不调安装器、基线不动；`--dry-run` 只走到阶段 4（Task 2）。然后改 README（四处）、AGENTS.md（三处）与 `tests/test_readme.py` 锚点/禁词（Task 3）。最后全量回归与交付卫生（Task 4）。`src/`、`seats/`（岗位包与 `seats/orca/manifest.json`）零改动，守卫三文件零 diff。

**Tech Stack:** Python 3 标准库（`argparse`、`subprocess`、`pathlib`、`json`、`unittest`、`shutil`、`datetime`）、git（仅约束 4 清单内的子命令与选项）、Bash（`tests/run-all.sh`）、`orca` CLI 1.4.327 既有四条子命令（更新器不直接调用 `orca`，全部经安装器）。

**Spec:** `docs/mortise/2026-12-31_更新机制/spec.md`（业主已定稿，修订轮 1；本计划的约束性权威；计划与 spec 冲突时以 spec 为准）

## Global Constraints

- **仓库规范与手写区：** 本需求只改 `scripts/install.py`、`scripts/update.py`（新增）、`README.md`、`AGENTS.md`、`.gitignore`、`tests/test_install.py`、`tests/test_readme.py`、`tests/test_update.py`（新增），外加本需求夹内文档。严禁手改 `seats/**`（`seats/orca/manifest.json` 是构建产物，只能由 `python3 scripts/build.py` 生成）；`src/` 本需求零改动；`using-mortise` 等技能一字不改。不修改本仓以外任何文件——更新器的 `git fetch` / `git pull` 只作用于本仓检出。
- **零第三方依赖：** 两个脚本只用 python3 标准库；不提供 Windows 脚本（与 `build.py`、`install.py` 一致）；`orca` 命令名取环境变量 `ORCA_CLI_COMMAND`，缺省 `orca`。
- **Orca CLI 契约：** 与「一键安装」相同四条（`repo list` / `repo add` / `bot list` / `bot create --offer`），不新增；任一调用 `ok: false` 或非零退出即失败。**更新器不直接调用 `orca`**，全部经安装器；不读写 `~/.orca/` 下任何路径。
- **git 命令清单（均带 `-C <root>`，参数以列表传递、不经 shell，子进程一律 `encoding="utf-8"`）：**
  - 安装器（只读，原三条加一条）：`rev-parse --short HEAD`、`rev-parse HEAD`（新增，取完整哈希写基线）、`branch --show-current`、`status --porcelain`；任一失败按「非 git 检出，版本未知」展示，基线 `commit` 记 `null`，不算失败。
  - 更新器：只读 `rev-parse HEAD`、`branch --show-current`、`rev-parse --abbrev-ref @{u}`、`rev-list --count HEAD..@{u}`、`rev-list --count @{u}..HEAD`、`status --porcelain`、`log --name-only --format= <旧>..<新> [-- <路径>]`（全仓一次、每岗位一次）；写 `fetch`、`pull --ff-only`。不使用其他 git 子命令或选项；`fetch` / `pull` 的 stdout/stderr 在失败时原样进 stderr，成功时丢弃（报告自己说）。
- **基线文件格式：** `<root>/.install-state.json`，UTF-8 JSON，`json.dumps(ensure_ascii=False, indent=2)` 加末尾换行，文件模式 0644；字段固定四个：`commit`（40 位小写十六进制字符串或 `null`）、`installedAt`（UTC ISO 8601，秒精度，如 `2026-12-31T00:49:53+00:00`）、`root`（realpath 绝对路径，仅供人看，不参与任何判断）、`roles`（数组，每项 `{"id": <岗位id>, "name": <岗位名>}`，顺序同清单）。加入 `.gitignore`（根锚定 `/.install-state.json`），不进 `build.py --check` 的比对域（在 `seats/` 之外）。读取方只有更新器。
- **脚本缺省根目录：** `install.py` 与 `update.py` 的 `--root` 缺省都是脚本所在仓根（`Path(__file__).resolve().parents[1]`），与当前工作目录无关；脚本里不写死 `~/mortise`——固定目录只是 README 的约定，`--root` 供测试与开发检出使用，README 不介绍。
- **README 用词：** 仍不得出现 `SOUL.md`；新增禁词 `~/.mortise`、`想装到别处`、`<Mortise 目录>`；现有锚点 `scripts/install.py`、`一行都不要省`、`如果这次更新改了负责内容表里的话`、`只关联自己岗位的项目`、`设置 → 技能 → 关联项目` 等全数保留；提示词正文一字不改。
- **红线与守卫不放松：** `src/`、`seats/` 本需求不触碰；七条内容红线与平台词 / 会话路由词守卫范围不变；`tests/_shared.py`、`tests/test_isolation_and_harnesses.py`、`tests/test_skill_wording.py`、`tests/test_build.py`、`tests/run-all.sh` 零 diff（`unittest discover` 自动纳入新测试文件）。
- **update.py 越界禁令：** 不直接调用 `orca`；不 `import` 安装器的内部函数（安装器只以子进程 `python3 <root>/scripts/install.py` 调用）；除约束清单内的 git 命令外不运行其他 git 命令；不自动建 Bot、不改已有 Bot、不自动移除任何登记。
- **TDD 与交付纪律：** 每任务先写失败测试（RED）再最小实现（GREEN）；每任务交付时全部改动保持未提交，不执行任何 git 写操作。

## Review Focus

- **反目标 2（git 失败继续装）：** 更新器在 `fetch` 或 `pull` 失败后仍继续安装、或把 git 的报错吞掉不给人看 = 直接打回。核对桩用例「fetch 失败」「pull 失败」「分叉」：失败即停、原始输出贴 stderr、退出 1、不调安装器、基线不动（分叉时基线不变）。
- **反目标 3（基线污染）：** `.install-state.json` 被提交进仓库或被写到检出目录以外 = 直接打回。核对 `.gitignore` 根锚定、写入位置固定 `<root>`、`--dry-run` 与失败不写也不删、`build.py --check` 不比对它。
- **反目标 4（漏人工事项）：** 「Mortise 更新结果」漏掉任一需要人工处理的事项 = 直接打回。核对「要你动手」六类顺序固定、编号单位（类别 1–4 每岗位一条、类别 5–6 各一条）、`todo` 对象数组与文本编号条数相等且各 `kind` 合法。
- **反目标 1（重复登记 / 重复 Bot）：** 更新后出现重复登记或重复 Bot、改动或重建已有 Bot = 直接打回。核对更新器不直接调 `orca`、全部经安装器既有幂等规则、安装器「已在集合则跳过」行为未被本需求改动。
- **反目标 5（两套登记并存不提示）：** 旧位置登记两条规则（过期登记 + 旧位置登记）并存、都只提示不动；父目录不以 `/seats/orca` 结尾或目录名不在清单 → 不列入旧位置登记。核对不误报用例。
- **反目标 6（README 残留）：** README 残留 `~/.mortise`、「想装到别处」或 `<Mortise 目录>` = 直接打回；锚点与禁词由 `tests/test_readme.py` 守护。
- **反目标 7（放松守卫）：** 任何为过测放松七条内容红线、平台词或会话路由词守卫的 diff = 直接打回；守卫三文件零 diff。
- **安装器输出解析：** 必须取 stdout 最后一个非空行做 `json.loads`（安装器构建阶段不捕获 `build.py` 输出，「构建完成：…」会先于 JSON 出现）；安装器退出 0/2 但解析失败 → stderr 打 stdout 末 20 行与「安装器输出无法解析」退出 1；安装器 stderr 在任何退出码下原样转 stderr。
- **首行箭头语义：** `→` 只在本次确实拉取时出现；未拉取（已是最新 / 本地领先）或无基线时首行写 `<root>，<新短哈希>，<分支>`；`dirty` 为真在分支后加「，工作区有未提交改动」。
- **`--json` 语义：** stdout 恰一个 JSON 对象（失败时也输出，`error` 非空，退出码不变）；工作区脏时不打「工作区有未提交改动」文本行，由 `dirty` 表达；`--dry-run` 时只含到 `hadBaseline` 为止的字段与 `error`。
- **待决小项：** 安装器子进程超时值由构建者定（不小于 600s + 9 次 orca 调用量级）；报告的表格对齐与措辞可润色，但 spec 点名的要素与短语一个不缺；`update.py` 内部函数划分与命名、git 桩具体实现、测试方法名由构建者定。

## File Structure

- Modify `scripts/install.py`：`probe_version` 增第四条只读命令 `rev-parse HEAD` → `version["full_commit"]`（取不到为 `None`）；模块 docstring「三条只读命令」改为四条；阶段 2 在过期登记之后新增旧位置登记集合（`ctx.elsewhere_registrations`，排序，只记不处理）；新增阶段 5 记录基线（四阶段全部完成且非 `--dry-run` 时在汇总打印之后写；失败或 `--dry-run` 不写也不删；写失败 stderr「基线未记录：<原因>」退出码不变）；汇总过期登记段之后新增「旧位置登记」段；`--json` 新增 `elsewhereRegistrations`（绝对路径数组，排序）与 `stateWritten`（布尔）。不改阶段 1 构建、阶段 3 出卡、退出码与其余字段。
- Create `scripts/update.py`：更新器（命令契约、阶段 0–9、退出码 0/1/2、文本报告与 `--json` 对象，见 Task 2 Interfaces）。
- Modify `.gitignore`：追加根锚定 `/.install-state.json`。
- Modify `README.md`：「在 Orca 里安装」① 括注、「备选：手动安装」两处、「更新」节改写一段、「本地台账看板」两处。
- Modify `AGENTS.md`：「目录速览」加两项、「Bot 的章程不由本仓生成模板文件」条末补一句、「不修改本仓以外的任何文件」条补充。
- Modify `tests/test_install.py`：git 桩增加 `rev-parse HEAD` 分支；新增基线与旧位置登记用例。
- Modify `tests/test_readme.py`：`test_readme_install_section_is_complete` 新增锚点与禁词；`test_agents_md_describes_the_seat_product` 新增必含词。
- Create `tests/test_update.py`：桩替身更新器套件（spec 点名的全部场景，全程不触真 `orca` 与 `git`）。

---

### Task 1: 安装器基线写入与旧位置登记（`scripts/install.py` + `tests/test_install.py` + `.gitignore`）

**Files:**
- Modify: `scripts/install.py`
- Modify: `tests/test_install.py`
- Modify: `.gitignore`
- Test: `tests/test_install.py`

**Interfaces:**
- Consumes: 现有安装器四阶段状态机与其 `--json` 字段（`scripts/install.py`，阶段 0 预检 → 1 构建 → 2 登记 → 3 出卡 → 4 汇总）；`tests/test_install.py` 既有桩方式（`ORCA_CLI_COMMAND` 指向生成的桩脚本、git 桩按 `tail == [...]` 参数分支回复）。
- Produces:
  - `probe_version` 第四条只读命令 `("full_commit", ["rev-parse", "HEAD"])`，结果存入 `version["full_commit"]`（取不到为 `None`）；模块 docstring 的「三条只读命令」改为四条；git 任一失败仍按「非 git 检出，版本未知」展示，不算失败。
  - 阶段 2 在现有「过期登记」计算之后新增旧位置登记：`旧位置登记 = { p ∈ repo list 的 realpath 集合 | p 不以 realpath(root)/seats/orca/ 开头 且 basename(p) ∈ 清单 id 集合 且 dirname(p) 以 "/seats/orca" 结尾 }`，只记入 `ctx.elsewhere_registrations`（排序），不做任何处理。
  - 新增阶段 5 记录基线：四个阶段全部完成且非 `--dry-run` 时，在汇总打印之后写 `<root>/.install-state.json`，格式照 Global Constraints「基线文件格式」（`roles` 每项 `{"id", "name"}`、顺序同清单，`name` 取清单）；失败或 `--dry-run` 不写也不删；写入失败（目录只读、该路径被目录占用等）→ stderr 一行「基线未记录：<原因>」，不算失败，退出码不变。
  - 汇总：现有「过期登记」段之后，若 `elsewhere_registrations` 非空，再打印一段「旧位置登记（指向其他目录下的 Mortise，请手动移除）：」并逐行缩进两格列路径。
  - `--json` 新增 `elsewhereRegistrations`（绝对路径数组，排序）与 `stateWritten`（布尔；`--dry-run` 或写失败为 `false`）；其余字段与退出码不变。
  - `.gitignore` 追加一行根锚定 `/.install-state.json`。

- [x] **Step 1: 在 `tests/test_install.py` 搭桩并编写失败用例**

git 桩增加 `rev-parse HEAD` 分支（参数恰 `["rev-parse", "HEAD"]`，返回预置 40 位完整哈希；既有 `rev-parse --short HEAD` 等分支不变）。新增用例，至少覆盖：①成功运行（任一现有成功场景）后 `<root>/.install-state.json` 存在，四字段齐全，`commit` 等于桩的完整哈希，`roles` 为 `[{id, name}]` 且顺序同清单，`root` 等于 realpath，文件字节格式 indent 2 + 末尾换行、模式 0644；`--json` 含 `stateWritten: true`。②`--dry-run`：基线文件不存在，`--json` 的 `stateWritten: false`。③阶段 0 失败（`repo list` 失败）：基线不存在。④基线写入失败（根目录只读或该路径被目录占用）：stderr 含「基线未记录」，退出码与不失败时相同。⑤git 桩失败（`rev-parse HEAD` 与 `--short` 都失败）：基线 `commit` 为 `null`，仍写出，不算失败。⑥旧位置登记：`repo list` 含 `/elsewhere/mortise/seats/orca/analyst` → 汇总末尾出现「旧位置登记」段并列出该路径，`--json` 的 `elsewhereRegistrations` 含它，无写调用。⑦不误报：`repo list` 含 `/elsewhere/analyst`（父目录不是 `seats/orca`）或 `/elsewhere/seats/orca/not-a-seat`（不在清单）→ 不列入。⑧现有过期登记用例（当前根下 `old-seat`）行为不变，两条规则可同时命中。

- [x] **Step 2: 确认 RED**

`python3 -m unittest tests.test_install -v` 新用例全部失败（行为缺失），既有用例不因 git 桩改形误红。

- [x] **Step 3: 实现 `scripts/install.py`**

按 Interfaces 逐条落地：`probe_version` 第四条命令与 `full_commit`；docstring 改四条；阶段 2 旧位置登记集合计算与 `ctx.elsewhere_registrations`；阶段 5 基线写入（含 `installedAt` 用 UTC ISO 8601 秒精度、写入失败 catch 后 stderr 一行）；汇总旧位置登记段；`--json` 两字段。不改阶段 1 构建、阶段 3 出卡的任何行为；不加 git 写命令；不调用新的 orca 子命令；`.gitignore` 追加 `/.install-state.json`。

- [x] **Step 4: 确认 GREEN 并全量回归**

`python3 -m unittest tests.test_install -v` 全绿；`bash tests/run-all.sh` 退出 0（`ALL GREEN`）；`python3 scripts/build.py --check` 退出 0 零漂移。

- [x] **Step 5: 交付报告**

`git diff --stat` 确认 `seats/orca/<岗位id>/` 下零改动；报告载明改动文件清单、测试摘要（RED→GREEN 证据）与疑虑。全部改动保持未提交。

### Task 2: 更新器 `scripts/update.py` 与桩替身套件 `tests/test_update.py`

**Files:**
- Create: `scripts/update.py`
- Create: `tests/test_update.py`
- Test: `tests/test_update.py`

**Interfaces:**
- Consumes: Task 1 的安装器（`--json` 新字段 `elsewhereRegistrations` / `stateWritten`、基线写入、旧位置登记段）；`seats/orca/manifest.json` 清单契约（每项含 `id`、`name`、`purpose`、`path`，安装器重建后反映新代码）；`tests/test_install.py` 的桩方式与环境洗净做法。
- Produces: `python3 scripts/update.py [--root DIR] [--dry-run] [--agent <id>] [--json]`。
  - **选项：** `--root` 缺省脚本所在仓根；`--agent` 原样透传给安装器；`--json` 时 stdout 只输出一个 JSON 对象；`--dry-run` 只做阶段 0–4 并在阶段 4 末尾结束——不 `pull`、不调安装器、不动基线，打印首行与状态行（「远端领先 N 个提交，将拉取。」或「已是最新，未拉取。」；`--json` 时只输出 JSON），退出 0（前置或 `fetch` 失败退出 1）。
  - **退出码：** `0` 跑完（含「已是最新」与「有要你动手的事项」）；`1` 失败（根目录不是 Mortise 检出、非 git 检出、detached HEAD、无上游、`fetch` 失败、`pull` 失败、分叉、安装器子进程超时、安装器退出 1、安装器输出无法解析、安装后清单不可读）；`2` 安装器退出 2（有岗位待出卡），照透。
  - **阶段（顺序固定，任一阶段失败即停止后续）：**
    - **0 定位：** `root = realpath(--root)`；`<root>/scripts/install.py` 不存在 → stderr「<root> 不是 Mortise 检出（缺少 scripts/install.py）」，退出 1。
    - **1 读旧基线：** `<root>/.install-state.json` 存在且能解析为含 `commit` / `roles` 的对象 → 记为 old；不存在 → old 为空；存在但损坏 → stderr 一行「基线文件损坏，按无基线处理」，old 为空。
    - **2 git 前置（只读）：** 依次 `rev-parse HEAD`（失败 → stderr「非 git 检出，无法更新；手动处理代码后可运行 scripts/install.py」，退出 1）、`branch --show-current`（空 → stderr「detached HEAD，不在分支上，无法更新；开发检出请手动 git pull」，退出 1）、`rev-parse --abbrev-ref @{u}`（失败 → stderr「当前分支没有上游，无法更新」，退出 1）；随后 `status --porcelain` 记 `dirty`（非空即真，失败记为假）——`dirty` 无论走哪条路径都在这里取一次。
    - **3 fetch：** `git -C <root> fetch`；失败 → stderr 贴 git 原始输出与「拉取远端信息失败，已停下，未做任何改动」，退出 1。
    - **4 比对：** `behind = rev-list --count HEAD..@{u}`，`ahead = rev-list --count @{u}..HEAD`。`behind > 0 且 ahead > 0` → stderr「本地与远端分叉（本地领先 {ahead}，落后 {behind}），无法快进更新；开发检出请手动处理」，退出 1；`behind > 0 且 ahead == 0` → 进阶段 5；`behind == 0` → 跳过阶段 5（`ahead > 0` 时报告注明「本地领先远端 N 个提交（开发检出？），未拉取」）；`--dry-run` 在此结束（见选项）。
    - **5 pull：** `dirty` 为真 → 先打一行「工作区有未提交改动，拉取若冲突会停下」（文本模式打到 stdout；`--json` 时不打，由 `dirty` 表达；不阻止）；执行 `git -C <root> pull --ff-only`；失败 → stderr 贴 git 原始输出与「拉取失败，已停下，未继续安装」，退出 1（不调安装器，基线未动）。
    - **6 调用安装器：** 子进程运行 `python3 <root>/scripts/install.py --root <root> [--agent <id>] --json`，捕获 stdout / stderr；超时上限由构建者定（不小于安装器自身构建超时 600s 加九次 orca 调用），超时 → stderr「安装器超过 Ns 未结束」，退出 1。安装器的 stderr 在任何退出码下原样转到 stderr；取 stdout **最后一个非空行**做 `json.loads`。安装器退出码 1 → 打印 `error.message`（解析成功时；失败则打印 stdout 末 20 行），退出 1；退出码 0 或 2 但解析失败 → stderr 打印 stdout 末 20 行与「安装器输出无法解析」，退出 1；解析成功记为 `inst`。随后读取 `<root>/seats/orca/manifest.json` 取每个岗位的 `name` 与 `purpose`；读不到或非法 → stderr「安装后清单不可读」，退出 1。
    - **7 变更比对：** `new = rev-parse HEAD`（已拉取后的 HEAD；已是最新时等于旧 HEAD）。old 为空或 `old.commit` 为 `null` → 报告注明「无基线：本次不列技能变更，下次更新起列出」，`skillChanges` 为空；否则对清单每个岗位 id 执行 `git -C <root> log --name-only --format= <old.commit>..<new> -- seats/orca/<id>/`，把输出中 `seats/orca/<id>/.agents/skills/<技能名>/…` 形态的路径映射为技能名集合（去重、按名排序），其他路径忽略；`log` 命令失败 → stderr 一行「变更比对失败：<原因>，按无基线处理」，同无基线。`addedRoles = 清单 id − old.roles`；`removedRoles = old.roles − 清单 id`，其岗位名取 old 基线里的 `name`（old 为空时 `addedRoles` 取 `inst.registered ∪ inst.offered ∪ inst.pendingOffers`，`removedRoles` 为空）；本次出卡 / 待出卡事项按安装器结果列，与 `addedRoles` 无关。非岗位包改动数 `other`：对 `<old.commit>..<new>` 全仓 `log --name-only --format=`，剔除 `seats/orca/<id>/` 前缀后去重的文件数（同一文件改多次算一个）；为 0 不打。
    - **8 报告（stdout 中文；`--json` 时不打印文本，只输出 JSON）：** 首行 `Mortise 更新结果（<root>，<旧短哈希> → <新短哈希>，<分支>）`，箭头只在本次确实拉取时出现，未拉取或无基线写 `<root>，<新短哈希>，<分支>`，`dirty` 为真在分支后加「，工作区有未提交改动」；第二行三选一：「远端领先 N 个提交，已快进拉取。」/「已是最新，未拉取。」/「本地领先远端 N 个提交（开发检出？），未拉取。」；计数行「技能改动 K 个岗位包（已自动生效）；章程要改 C；新增 A；移除 R。」（K 为 `skillChanges` 非空的岗位数，C 为 `inst.staleCharters` 数，A 为 `addedRoles` 数，R 为 `removedRoles` 数），无基线时在该行后加「无基线：本次不列技能变更，下次更新起列出。」；逐岗位行只列有技能变更、章程要改、新增或移除的岗位，格式 `<岗位名> | 技能：<技能名、技能名 或 无> | 章程：<要改 / 不变 / 新增 / 移除>`，全部无变化时打「所有岗位包无改动」，有变化的行之后打「其余 N 个岗位无改动」（N 为 0 不打）；非岗位包改动 `other > 0` 时打「另有 N 个非岗位包文件改动（脚本、文档等），无需操作。」。
    - **「要你动手」（按下列顺序逐条编号，不出现的类别不打；编号单位：类别 1–4 每个岗位一条，类别 5–6 各一条，路径缩进列在该条之下；文本里一个编号对应 `todo` 里一个对象，条数相等）：**
      1. 章程过期（`inst.staleCharters`，按清单顺序）：`<岗位名> Bot：` + 安装器「章程过期」下一步话术全文（话术全文见 Task 5 Interfaces，两处共用这一句），不再嵌入新句全文。章程无法核对的岗位**不进**「要你动手」（无需动手），只在逐岗位行显示
      2. 本次出卡（`inst.offered`）：`<岗位名>（新增）：点卡片上的 Create bot，再到 设置 → 技能 → 关联项目 只勾 <岗位id>`
      3. 待出卡（`inst.pendingOffers`）：`<岗位名>（新增）：在任一 Orca Bot 的聊天里让 Bot 运行：python3 <root>/scripts/update.py`
      4. 被移除的岗位（`removedRoles`，岗位名取 old 基线）：`被移除的岗位 <岗位名>：其 Bot 若还在，到 Orca 里手动处理`
      5. 旧位置登记（`inst.elsewhereRegistrations` 非空）：`旧位置登记（N 条，指向其他目录下的 Mortise，请手动移除）：` 后逐行缩进列路径
      6. 过期登记（`inst.staleRegistrations` 非空）：`过期登记（N 条，当前目录下已不存在的岗位，请手动移除）：` 后逐行缩进列路径
      没有任何事项时打「无要你动手的事项。」
    - **9 基线：** 已由阶段 6 的安装器写成新 HEAD；更新器不再写。
  - **`--json` 输出一个对象，至少含：** `root`、`oldCommit`、`newCommit`、`branch`、`behind`、`ahead`、`pulled`（布尔）、`alreadyLatest`（布尔）、`localAhead`（布尔）、`dirty`（布尔）、`hadBaseline`（布尔）、`skillChanges`（`{<岗位id>: [技能名…]}`，只含有变更的岗位）、`otherChangedFiles`（整数）、`addedRoles`、`removedRoles`、`installExit`、`staleCharters`、`offered`、`pendingOffers`、`registered`、`elsewhereRegistrations`、`staleRegistrations`、`todo`（对象数组，与文本报告「要你动手」逐条对应、条数相等；每项 `{"kind": "charter" | "offer" | "pendingOffer" | "removedRole" | "elsewhereRegistrations" | "staleRegistrations", "text": "<该条全文，不含编号>", "roleId": "<岗位id 或 null>", "paths": ["…"] | null}`）、`error`（`null` 或含 `stage`、`message` 的对象）。`--dry-run` 时只含到 `hadBaseline` 为止的字段与 `error`；失败时也输出（`error` 非空，退出码不变）。

- [x] **Step 1: 在 `tests/test_update.py` 搭桩基并编写全部失败用例**

**桩基要求：** 不得调用真实 `orca` 与 `git`，沿用 `test_install.py` 的桩方式——`ORCA_CLI_COMMAND` 指向生成的桩脚本、`PATH` 前置 git 桩、假 `scripts/build.py` 物化清单；git 桩按参数分支回复 `rev-parse HEAD` / `branch --show-current` / `rev-parse --abbrev-ref @{u}` / `fetch` / `rev-list --count …` / `status --porcelain` / `pull --ff-only` / `log --name-only …` 并记录每次调用；安装器交互形态的用例（退出码、stdout/stderr 形态、超时）以临时检出内的桩 `scripts/install.py` 替身控制（更新器按 `python3 <root>/scripts/install.py` 调用，桩即位）；更新器以子进程运行、环境洗净。桩基具体实现与用例组织由构建者定。

**用例清单（至少覆盖，短语为断言关键子串）：**
1. 已是最新（behind 0、ahead 0）：无 `pull` 调用；安装器被调用（其日志）；报告含「已是最新」；退出 0；基线 `commit` 为 HEAD。
2. 落后并成功拉取（behind 3）：`pull --ff-only` 恰一次且带 `--ff-only`；首行含「<旧短哈希> → <新短哈希>」；逐岗位行列出桩 `log` 返回的技能名；「要你动手」按安装器 JSON 组织；退出 0；基线更新为新 HEAD。
3. 本地领先远端（ahead 2、behind 0）：无 `pull`；报告含「本地领先远端」；安装器被调用；退出 0。
4. 分叉（ahead 1、behind 1）：无 `pull`、不调安装器；stderr 含「分叉」；退出 1；基线不变。
5. `fetch` 失败：stderr 含桩输出与「已停下」；不调安装器；退出 1。
6. `pull` 失败：同上；退出 1；基线不变。
7. 工作区脏且 `pull` 成功：`pull` 前有「工作区有未提交改动」行；首行含该短语；退出 0。
8. 无基线文件：报告含「无基线」；安装器写出新基线；退出 0。
9. 基线损坏（非 JSON）：stderr 含「基线文件损坏」；按无基线处理；退出 0。
10. `log` 命令失败（桩返回非零）：stderr 含「变更比对失败」；报告按无基线处理；退出 0。
11. 非 git 检出（`rev-parse HEAD` 失败）：退出 1；stderr 含「非 git 检出」；无 `fetch`。
12. detached HEAD：退出 1；stderr 含「detached HEAD」；无 `fetch`。
13. 无上游：退出 1；stderr 含「上游」；无 `fetch`。
14. 安装器退出 1：stderr 含安装器 stderr 与 `error.message`；退出 1；`--json` 的 `error` 非空。
15. 安装器退出 2（待出卡）：「要你动手」含「在任一 Orca Bot 的聊天里让 Bot 运行：python3 <root>/scripts/update.py」；退出 2。
16. `--dry-run` 且落后：无 `pull`、不调安装器、基线不变；stdout 含「将拉取」；退出 0。
17. `--dry-run` 且已最新：不调安装器；stdout 含「已是最新」；退出 0。
18. `--json`：stdout 恰一个 JSON 对象，Interfaces 所列字段齐全；`todo` 条数与文本报告「要你动手」的编号条数一致，各 `kind` 取值合法。
19. `--json` 且工作区脏且落后：stdout 仍恰一个 JSON 对象、`dirty: true`，不含「工作区有未提交改动」文本行。
20. 安装器 stdout 前有非 JSON 行（桩 build 输出「构建完成…」）时仍正确解析；安装器退出 0 但 stdout 无 JSON 行 → stderr 含「安装器输出无法解析」，退出 1。
21. 安装器子进程超时（桩安装器睡眠）：stderr 含「未结束」，退出 1。
22. `--agent codex`：安装器收到的参数含 `--agent codex`。
23. `--root` 指向临时检出且 cwd 在别处：按 `--root` 操作（日志中的路径）。
24. 新增岗位（`inst.offered` 含 `ux-designer`）：「要你动手」含「点卡片上的 Create bot」与「只勾 ux-designer」。
25. 移除岗位（old.roles 多出 `legacy-seat`）：计数行「移除 1」，「要你动手」含「被移除的岗位」。
26. 旧位置登记（`inst.elsewhereRegistrations` 非空）：「要你动手」含「旧位置登记」与路径。
27. 过期登记（`inst.staleRegistrations` 非空）：「要你动手」含「过期登记」与路径。
28. 章程过期（`inst.staleCharters` 含某岗位）：「要你动手」含「章程是旧版」「只在建 Bot 时写入一次」「删除该 Bot 后重跑」「忽略也不影响章程生效」，不含该岗位 purpose 全文与「设置里」。
29. 无任何事项：报告含「无要你动手的事项」；退出 0。
30. 非岗位包改动（全仓 `log` 返回 `scripts/x.py`、`README.md`）：报告含「另有 2 个非岗位包文件改动」；为 0 时无此行。
31. `--root` 指向无 `scripts/install.py` 的目录：退出 1；stderr 含「不是 Mortise 检出」。

- [x] **Step 2: 确认 RED**

`python3 -m unittest tests.test_update -v` 用例全部失败（`scripts/update.py` 尚不存在）。

- [x] **Step 3: 实现 `scripts/update.py`**

按 Interfaces 落地：命令契约与选项语义；阶段 0–9 顺序固定、失败即停；退出码 0/1/2；文本报告与「要你动手」六类编号；`--json` 对象与 `todo` 数组。实现约束照 Global Constraints（列表传参 + utf-8、不读写 `~/.orca/`、不直接调 `orca`、不 import 安装器内部函数、git 只用清单内命令、`fetch`/`pull` 成功丢输出失败贴 stderr）。内部函数划分与命名、超时值由构建者定。

- [x] **Step 4: 确认 GREEN 并全量回归**

`python3 -m unittest tests.test_update -v` 全绿；`bash tests/run-all.sh` 退出 0（`ALL GREEN`）。

- [x] **Step 5: 交付报告**

报告载明改动文件清单、测试摘要（RED→GREEN 证据）、超时值选择与疑虑。全部改动保持未提交。

### Task 3: README 目录口径与更新节、AGENTS 新规定、`tests/test_readme.py` 锚点同步

**Files:**
- Modify: `README.md`
- Modify: `AGENTS.md`
- Modify: `tests/test_readme.py`
- Test: `tests/test_readme.py`

**Interfaces:**
- Consumes: Task 1/2 的 `scripts/update.py`（锚点指向的脚本路径）与「Mortise 更新结果」结果名；Task 1 的 `.install-state.json`（AGENTS 目录速览条目）。
- Produces: README 四处改写（要素见 Step 3，提示词正文一字不改）；AGENTS.md 三处补写；`tests/test_readme.py` 新锚点与新禁词。

- [x] **Step 1: 在 `tests/test_readme.py` 编写失败测试**

`test_readme_install_section_is_complete` 必含新增锚点：`scripts/update.py`、`Mortise 更新结果`、`orca repo add --path ~/mortise/seats/orca/<岗位id> --kind folder`（替换原 `<Mortise 目录>` 版锚点）、`安装目录固定为`；禁词新增 `~/.mortise`、`想装到别处`、`<Mortise 目录>`；其余锚点与禁词不变（含 `SOUL.md`）。`test_agents_md_describes_the_seat_product` 必含新增 `scripts/update.py`、`.install-state.json`。

- [x] **Step 2: 确认 RED**

`python3 -m unittest discover -s tests -p "test_readme.py" -v` 新锚点与禁词用例失败，既有保留断言不误红。

- [x] **Step 3: 改写 `README.md`**

①「在 Orca 里安装」① 的括注改为「安装目录固定为 `~/mortise`」；提示词正文一字不改（已是 `~/mortise`，含 `git clone https://github.com/z20251130/mortise.git` 与「拉取失败就把 git 的输出发给我并停下」）。②「备选：手动安装」：开头「`<Mortise 目录>` 都指…换成真实路径」一句改为「目录固定为 `~/mortise`」；第 1 步改为「把本仓库拉到 `~/mortise`」；第 2 步命令改为 `orca repo add --path ~/mortise/seats/orca/<岗位id> --kind folder`。③「更新」节改写为一段，要素不得缺：让任一 Orca Bot 跑 `python3 ~/mortise/scripts/update.py`；把它打印的「Mortise 更新结果」原样转给你，一行都不要省；它会检查远端、有更新才拉取（只快进，拉不动就停下并把 git 的输出发给你）、重建并登记新岗位、出卡，最后列出哪些岗位包的技能有更新（已自动生效）、哪些要你动手——章程是旧版的 Bot（这句负责内容只在建 Bot 时填一次、没有修改界面；要核对一致只能删除该 Bot 后重跑，会丢它的聊天记录；忽略也不影响章程生效）、新增岗位的建卡与关联项目、指向别处的旧登记；**如果这次更新改了负责内容表里的话**，照「要你动手」的提示处理；提示找不到文件就先按上面「在 Orca 里安装」装一次。④「本地台账看板」两处 `<Mortise 目录>` 改为 `~/mortise`。「日常使用」「一席一角」「维护与开发」「负责内容（建 Bot 时原样填入）」表不动；Global Constraints 所列既有锚点全数保留。

- [x] **Step 4: 改 `AGENTS.md`**

「目录速览」加 `scripts/update.py`（更新器：fetch → ff-only pull → 调安装器 → 比对基线 → 报告）与 `.install-state.json`（标 `[运行时]` 安装基线，git 忽略）。「Bot 的章程不由本仓生成模板文件」一条末尾补一句：更新入口是 `scripts/update.py`，其 README 要素同由 `tests/test_readme.py` 锚点守护。「不修改本仓以外的任何文件」一条补充：更新器只在本仓检出内执行 `git fetch` 与 `git pull --ff-only`，失败即停并把 git 输出贴给用户。「修改与验证流程」「七条内容红线」「测试卫生」不动。

- [x] **Step 5: 确认 GREEN 并全量回归，交付报告**

`python3 -m unittest discover -s tests -p "test_readme.py" -v` 全绿；`bash tests/run-all.sh` 退出 0（`ALL GREEN`）；`grep -n '~/.mortise' README.md` 无输出；`grep -c 'scripts/update.py' README.md` ≥ 1；`grep -c 'SOUL.md' README.md` 为 0；`grep -c '想装到别处' README.md` 为 0；`grep -c '<Mortise 目录>' README.md` 为 0。报告载明改动文件、测试摘要与 README 各小节改写前后对照。全部改动保持未提交。

### Task 4: 全量回归与交付卫生检查

**Files:**
- Modify: 无（除非回归暴露缺陷，缺陷记台账后回对应任务修复）
- Test: 全量套件

**Interfaces:**
- Consumes: Task 1–3 全部已完成的改动。
- Produces: spec 验收判据 1–3 的新鲜证据（命令 + 退出码 + 输出关键行）。

- [x] **Step 1: 构建与零漂移**

`python3 scripts/build.py && python3 scripts/build.py --check` 退出 0，stdout 含 `构建完成：9 个岗位包` 与 `check 通过`；`seats/orca/manifest.json` 不因本需求漂移。

- [x] **Step 2: 全量测试**

`bash tests/run-all.sh` 退出 0，stdout 含 `ALL GREEN`（`unittest discover` 已自动纳入 `tests/test_update.py`）。

- [x] **Step 3: README 守卫**

`python3 -m unittest discover -s tests -p "test_readme.py" -v` 全过；`grep -n '~/.mortise' README.md` 无输出；`grep -c 'scripts/update.py' README.md` ≥ 1。

- [x] **Step 4: 改动面核对**

`git status --porcelain` 与 `git diff --stat` 核对改动面恰为：`scripts/install.py`、`scripts/update.py`（新增）、`.gitignore`、`README.md`、`AGENTS.md`、`tests/test_install.py`、`tests/test_readme.py`、`tests/test_update.py`（新增）、本需求夹（spec.md 与 plan.md）；确认 `tests/_shared.py`、`tests/test_isolation_and_harnesses.py`、`tests/test_skill_wording.py`、`tests/test_build.py`、`tests/run-all.sh` 无 diff，`src/`、`seats/orca/<岗位id>/` 下零改动；`.install-state.json` 不出现在任何跟踪改动里。全部改动保持未提交，不执行任何 git 写操作。

- [x] **Step 5: 交付报告**

逐条给出 spec 验收判据 1–3 的证据（命令 + 退出码 + 输出关键行）：零漂移与全绿；README 守卫；基线不污染（`.gitignore` 生效、`build.py --check` 比对域不含基线）。

### Task 5: 章程核对复修——`app120` 截断比对、三档判定与如实话术（需求 20261231004953 验收发现，业主已批修复）

**背景：** 交付后验收发现无解缺陷：统筹官负责内容 190 码点，按旧规则「两边 `strip()` 后精确比较」永远判不等，「已建·章程过期」永远消不掉；旧话术「到该 Bot 设置里把第一段改成…」指向 Orca 里不存在的操作路径（反目标 8）。spec.md 已由需求梳理师原地修订到新稿（未提交；**本任务不得改动、不得提交 spec.md 与 plan.md 的既有未提交改动**）。本任务接在 Task 4 之后执行，同样全程 TDD、改动保持未提交、零 git 写操作。

**Files:**
- Modify: `scripts/install.py`（仅阶段 3 已建核对、`_next_step` 话术与 `--json`）
- Modify: `scripts/update.py`（阶段 6 清单读取、「要你动手」类别 1、逐岗位行与 `--json`）
- Modify: `README.md`（两处「设置里改」旧指引）
- Test: `tests/test_install.py`、`tests/test_update.py`、`tests/test_readme.py`

**Interfaces:**
- Consumes: Task 1–4 的全部产出（现安装器四阶段 + 基线写入 + `--json` 既有字段；现 `update.py` 十阶段与报告格式；现 README 与 `tests/test_readme.py` 锚点集）。比对规则与话术的唯一权威是新稿 spec 详细设计 3「阶段 3 出卡的已建核对（本轮修订）」；用例清单的权威是 spec「测试同步」节的「章程核对（本轮修订）」条目。
- Produces:
  - `app120(t)`（`scripts/install.py` 内，镜像 Orca 应用记录层截断规则；`re` + `unicodedata`，零依赖；ANSI 转义清洗从略——负责内容与读到的 `specialty` 都不含 ESC）：① 去掉所有 U+FEFF；② 连续空白（JS `\s` 与 U+0085）折成一个空格；③ 去掉 Unicode 类别为 Cc、Cf、Cs、Zl、Zp 的字符，但保留 U+200C、U+200D；④ 两端去空白；⑤ 码点数 > 120 → 取前 120 码点，再去尾空白。现有九条负责内容经 ①–④ 均不变，实际起作用的只有 ⑤。
  - 安装器阶段 3 已建核对（出卡动作不变）：已建 Bot 的 `specialty` 与清单 `purpose` **各先过一遍 `app120` 再比较**，结果三选一——`specialty` 缺失、或 `app120` 后为空 → 既有「已建·章程无法核对」，成因记 `empty`；`app120(specialty) == app120(purpose)` → 「已建」；不等且 `purpose` 经 ①–④ 后码点数 > 120 → 「已建·章程无法核对」，成因记 `tooLong`；不等且 ≤ 120 → 「已建·章程过期」（进 `staleCharters`，语义收窄为「短章程且确实不同」）。无法核对的岗位按清单顺序连同成因记入新列表 `unverifiable_charters`，**不进** `stale_charters`；三种结果都不影响退出码、都不产生写调用。`--json` 新增 `unverifiableCharters`（对象数组，按清单顺序，每项 `{"id": <岗位id>, "reason": "empty" | "tooLong"}`）。
  - 安装器「下一步」话术（`_next_step`），前两条逐字照 spec 详细设计 3：「章程过期」→ `章程是旧版：这句负责内容只在建 Bot 时写入一次，Orca 没有修改界面；要核对一致只能删除该 Bot 后重跑（会重新出卡并填入新句，会丢该 Bot 的聊天记录，建好后要重新关联项目）；忽略也不影响章程生效（章程本体在 SOUL.md 与岗位技能里，照常生效）`（更新器「要你动手」类别 1 在句前加 `<岗位名> Bot：`，两处共用这一句，不再嵌入新句全文）；「无法核对」且成因为 `tooLong` → `已建但章程无法完整核对：负责内容超过 120 字，Orca 的负责内容字段只保留前 120 字；这句只在建 Bot 时写入一次、没有修改界面，忽略不影响章程生效（章程本体在 SOUL.md 与岗位技能里，照常生效）`；成因为 `empty` → 既有「已建但未读到章程（specialty 为空），暂无法核对」不变。
  - 更新器（`scripts/update.py`）：阶段 6 读取安装后清单**只取每个岗位的 `name`，不再读 `purpose`**；「要你动手」类别 1 改为同源判定——条目文本 = `<岗位名> Bot：` + 安装器「章程过期」话术全文（更新器不再自嵌新句全文）；逐岗位行章程列新增两种「无法核对」显示，按安装器 `unverifiableCharters` 的 `reason` 选（安装器 JSON 缺该键按空数组）：`tooLong` → `章程：无法核对（字段限 120 字）`、`empty` → `章程：无法核对（未读到章程）`；**章程无法核对的岗位不进「要你动手」**（无需动手）；计数行「章程要改 C」仍只数 `inst.staleCharters`（不计无法核对）；`--json` 新增 `unverifiableCharters`（原样透传安装器）。
  - README.md 两处：③ 建 Bot 段「以后要改这句话，在 Bot 的设置里改章程，或者直接告诉它。」改为「这句话只在建 Bot 时填一次，Orca 没有事后修改它的界面；以后负责内容表里的话改了，按下面「更新」跑一条命令，照它列的「要你动手」处理。」；「更新」节括注「章程是旧版的 Bot（到它的设置里改第一段，或者直接对它说）」改为「章程是旧版的 Bot（这句负责内容只在建 Bot 时填一次、没有修改界面；要核对一致只能删除该 Bot 后重跑，会丢它的聊天记录；忽略也不影响章程生效）」。改后全文不含禁词 `设置里改`、含新锚点 `只在建 Bot 时填一次`。

- [x] **Step 1: 按新稿 spec「测试同步」节补/改失败用例（三套测试，先失败复现）**

`tests/test_install.py`（既有「章程过期与无法核对」用例改写；夹具给某一岗位一条 ≥121 码点的长负责内容；git 桩已有 `rev-parse HEAD` 分支不动）：① 长章程岗位 `specialty` 恰为该负责内容前 120 码点 → 「已建」，不进 `staleCharters` / `unverifiableCharters`；② 为其他文本（如带「…」的 84 字显示截断文）→ 「已建·章程无法核对」，「下一步」含「无法完整核对」「前 120 字」「忽略不影响章程生效」，不含「章程是旧版」「设置里」，`unverifiableCharters` 含 `{id, reason: tooLong}`，`staleCharters` 不含它；③ 短章程（≤120）岗位 `specialty` 不同 → 「已建·章程过期」，「下一步」为新话术（含「只在建 Bot 时写入一次」「删除该 Bot 后重跑」「忽略也不影响章程生效」），不含「设置里」与该岗位 purpose 全文，`staleCharters` 含它；④ `specialty` 为空 → 既有「未读到章程」话术不变，`unverifiableCharters` 含 `{id, reason: empty}`；⑤ 归一化：短章程岗位 `specialty` 带首尾空白、连续空格或 U+3000 → 按 `app120` 归一化后相等即「已建」；⑥ 以上均无写调用、退出码不变。`tests/test_update.py`：章程过期用例断言改为「要你动手」含「章程是旧版」「只在建 Bot 时写入一次」「删除该 Bot 后重跑」「忽略也不影响章程生效」、不含该岗位 purpose 全文与「设置里」；新增章程无法核对用例：逐岗位行为「统筹官 | 技能：… | 章程：无法核对（字段限 120 字）」、「要你动手」无该岗位条目、计数行「章程要改」不计它、`reason` 为 `empty` 时显示「无法核对（未读到章程）」、`--json` 原样透传 `unverifiableCharters`。`tests/test_readme.py`：`test_readme_install_section_is_complete` 新增锚点 `只在建 Bot 时填一次`、禁词新增 `设置里改`，其余锚点与禁词不变。

- [x] **Step 2: 确认 RED**

`python3 -m unittest discover -s tests -p "test_install.py" -v`、`python3 -m unittest discover -s tests -p "test_update.py" -v`、`python3 -m unittest discover -s tests -p "test_readme.py" -v`（`tests/` 无 `__init__.py`，一律用 discover 形态，不能写成 `tests.test_install`）新用例全部失败（行为缺失），既有用例不误红。

- [x] **Step 3: 实现 `scripts/install.py` 阶段 3 复修**

按 Interfaces 落地：`app120`（`re` + `unicodedata`）；三档判定与 `unverifiable_charters`（含 `empty` / `tooLong` 成因，按清单顺序）；`--json` 新增 `unverifiableCharters`、`staleCharters` 收窄为「短章程且确实不同」；`_next_step` 两条新话术逐字照 spec 详细设计 3；`empty` 话术不变。不改阶段 1 构建、阶段 3 出卡动作（`bot create --offer` 的调用与判定）、退出码与其余 JSON 字段。

- [x] **Step 4: 实现 `scripts/update.py` 对应改动**

按 Interfaces 落地：阶段 6 只取 `name`；类别 1 同源判定与 `<岗位名> Bot：` 前缀；逐岗位行两种「无法核对」显示（安装器 JSON 缺键按空数组）；无法核对岗位不进「要你动手」、计数行不计；`--json` 透传 `unverifiableCharters`。

- [x] **Step 5: 改 `README.md` 两处，确认 GREEN 并全量回归，交付报告**

`python3 -m unittest discover -s tests -p "test_readme.py" -v`、`-p "test_install.py"`、`-p "test_update.py"` 全绿；`bash tests/run-all.sh` 退出 0（`ALL GREEN`）；`grep -n '设置里改' README.md` 无输出；`grep -c '只在建 Bot 时填一次' README.md` 为 2。`git status --porcelain` 核对改动面恰为上述 6 个文件，外加 spec.md 与 plan.md 的既有未提交改动（梳理师与本计划修订所有，不属于本任务交付面，勿动勿提交）。报告载明三套测试 RED→GREEN 证据与全量回归证据。全部改动保持未提交，零 git 写操作。

---

## 交付后验收（业主 / 统筹官执行，非开发任务）

以下对应 spec 验收判据 4–8，需真机 Orca 与真实检出，由统筹官在开发交付、过审入库后组织业主执行。**前置：既有安装迁移按 spec §方案 8 一次性手工执行**（把现有检出整个 `mv` 到 `~/mortise`、重跑安装器登记新路径、到 Orca 里手动移除旧登记——仓根 + 9 条岗位包路径、每个 Bot 重新关联项目），在「更新器真机」之前完成。

- [x] **旧登记识别（spec 验收 4）：** 在本机（Orca 里仍有指向桌面旧检出 `seats/orca/` 下 9 条岗位包登记）对 `~/mortise` 运行安装器，汇总末尾列出 9 条「旧位置登记」；桌面检出的仓根路径不以 `seats/orca` 为父，不列入。
- [x] **更新器真机（spec 验收 5，迁移后做）：** `python3 ~/mortise/scripts/update.py` 在已是最新时打印「已是最新，未拉取」、退出 0；远端有新提交时打印「Mortise 更新结果」，首行含「→」与两个短哈希，逐岗位行里统筹官为「章程：无法核对（字段限 120 字）」（其负责内容 190 码点，现存 specialty 是带「…」的 84 字显示截断文），其余 8 个短章程岗位不出现「章程：要改」或「无法核对」，「要你动手」列出旧位置登记、不含「章程是旧版」，全文不含「设置里」；`orca repo list --json` 条目数除新增岗位外不变；`~/mortise/.install-state.json` 存在、`commit` 等于 `git -C ~/mortise rev-parse HEAD`、`git status --porcelain` 不显示它。
- [x] **提示词闭环（spec 验收 6）：**【已豁免记账，业主批 2026-12-31：验收4/判据3/test_readme 已覆盖主路径】在未安装的机器（或先把 `~/mortise` 改名）上从 README 复制首装提示词发给任一 Bot → Bot 克隆到 `~/mortise`、跑安装器、转告「Mortise 安装结果」表；再发一次同一提示词 → `ls -d ~/mortise` 唯一、`orca repo list` 条目不变、无第二份检出。
- [x] **变更比对正确性（spec 验收 7）：** 手工把 `.install-state.json` 的 `commit` 改成上游任一旧提交后运行更新器，逐岗位行列出的技能名与 `git log --name-only <旧>..HEAD -- seats/orca/<岗位id>/` 的结果一致。
- [x] **失败路径（spec 验收 8）：** 断网后运行 `python3 ~/mortise/scripts/update.py` → stderr 含 git 输出与「已停下」，退出 1，`git reflog` 无新记录，基线文件内容不变。
