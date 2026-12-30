# Mortise 一键安装设计规格

## 意图与缘由

Mortise 现在的安装是 4 步 × 9 个岗位的手工流程：`git clone` 后跑构建、9 条 `orca repo add`、9 次在 Orca 界面建 Bot 并从 README 表格手抄「负责内容」、9 次到设置里「关联项目」。首装约 28 次手工操作；每新增一个岗位还要再做后三步各一次；README 还明文写着「没有安装命令」。

用户要求提供「一键添加项目、一键创建 Orca Bot」的方式。经在本机 Orca 1.4.327 实测并对照 Orca 源码核实：

- `orca repo add --path … --kind folder` 可脚本化，`orca repo list --json` 可按路径查重；
- `orca bot create --offer --name --purpose` 会把名称与负责内容填好出一张建 Bot 卡片，由人点「Create bot」才真建；该命令**只能在某个 Bot 的聊天里发起**（纯终端报「Run this from a bot's chat」）；卡片的 Edit **没有「关联项目」字段**；
- **没有任何命令或参数能把 Bot 和技能项目关联起来**，底层接口对 Bot（agent）调用直接拒绝；也没有批量建 Bot 的命令。

因此本需求的形态是：**README 里给一段可复制的提示词，发给任一 Orca Bot，Bot 自己克隆或更新仓库、运行安装脚本，脚本完成构建、登记项目、出 9 张填好的建 Bot 卡片；人点 9 下创建；「关联项目」这一步保持手动 9 次**。用户已确认接受手动关联，并明确入口是「给 Bot 发一个提示词」，不是让人手敲命令。

## 目标、非目标与反目标

### 目标

1. 安装入口是一段提示词：README 给出可复制的文本，发给任一 Orca Bot；Bot 据此克隆或更新仓库，并运行新增的 `scripts/install.py`——它依次完成「构建 → 把未登记的岗位包登记为 Orca 项目 → 给未建的岗位出建 Bot 卡片（名称、负责内容已填）→ 打印每个岗位的状态与剩余手动步骤」。
2. 重复运行安全：已登记的跳过、已建的跳过、不改任何已有 Bot 的设置；`git pull` 后再跑一次即为「补装新岗位」。
3. 负责内容只有一个真源：从「README 表格 + 测试常量」两处手抄，改为 `src/bot-charters.json` 一处维护；README 表格与之一致由测试保证；构建器据此产出机器可读清单 `seats/orca/manifest.json`。
4. README「在 Orca 里安装」改为新流程（原手动流程压缩为备选）；AGENTS.md 中「不给它加模板或安装命令」的规定改为新规定；相关测试同步；`bash tests/run-all.sh` 全绿、`python3 scripts/build.py --check` 零漂移。

### 非目标

- 不自动关联技能项目（Orca 无此命令，且底层对 Bot 调用直接拒绝）；不修改已建 Bot 的章程；不做「章程变更后自动同步到已建 Bot」——只检测过期并提示新句。
- 不自动移除过期登记、不自动处理已删岗位遗留的 Bot——只检测并提示。
- 不向 `~/.orca/` 写任何文件，不读写任何 Bot 的 `bot.json` / 章程文件；对 Orca 的一切改动只经 `orca` CLI。
- 不使用 `orca skills install`（装的是 Orca 自带技能、全局生效）、不使用 `orca bot import`（搬单个 Bot）。
- 不改变岗位包内容：每个岗位包仍只含 `.agents/skills/`；`using-mortise` 等技能一字不改。
- 不引入第三方依赖；不提供 Windows 批处理 / PowerShell 版本（与现有 `build.py` 一致：bash + python3 标准库）。
- 不做按岗位指定 agent 的配置文件（卡片上可改 agent；本版只提供全局 `--agent`）。
- 不处理「岗位包目录搬家后旧路径登记残留」（旧登记留在 Orca 里，由人自行移除）。
- 不防止两人同时跑安装器；不支持 `--environment` 远程 Orca 主机（只对本机 Orca）。

### 反目标

即使脚本跑通，出现以下任一情形仍视为失败：

1. 重复运行产生重复项目或重复 Bot，或改动、重建了已有 Bot（丢失会话或章程被覆盖）。
2. 安装器直接写 `~/.orca/` 下任何文件，或绕过 `orca` CLI 改动 Orca 状态。
3. README 与源文件的负责内容再次变成两处手抄（测试仍靠常量逐字比对）。
4. 岗位包内出现 `.agents/skills/` 以外的文件，或 `build.py --check` 报漂移 / 多余。
5. 在纯终端里跑到一半才失败，留下已完成一半却不知下一步的状态。
6. 为了让安装器或清单过检而放松七条内容红线、平台词守卫或会话路由词守卫。

## 方案

### 1. 整体路线

- **采用**：Mortise 侧一条命令 + Orca 出卡 + 人点创建 + 手动关联。清单做成机器可读，将来 Orca 若原生支持「按清单建 Bot / 关联项目」，Mortise 这边不必重做。
- **否决「等 Orca 原生支持」**：进度不在本仓手里，且用户现在就要用；清单的机器可读形态已为该路径留好接口。
- **否决「绕过 Orca，直接往 `~/.orca/bots/<目录>/skills/` 写技能或软链」**：`bot.json` 由 Orca 自管会被覆盖；Bot 目录名与 Bot 名没有公开映射；与「关联项目」的更新机制（路径不变、`git pull` 后技能自动跟上）冲突；违反「不修改本仓以外文件」。
- **否决「安装器解析 README 表格取负责内容」**：Markdown 解析脆弱，README 措辞一改就断；真源不应是一份手写说明文档。

### 2. 负责内容的真源

- **采用**：新增 `src/bot-charters.json`，每个岗位一条全文；README 表格与之逐字一致由测试保证；`tests/test_readme.py` 删除 `PURPOSE` / `COORDINATOR_PURPOSE` 常量。
- **否决「给 `src/roles.json` 加 `purpose` 字段」**：统筹官那句含 `--chat new`，而 `tests/test_readme.py::test_session_routing_tokens_stay_out_of_cross_platform_src` 禁止 `--chat` 进入 `roles.json`（它渲染进跨平台技能）。要让这句进 `roles.json` 就得改守卫测试，触碰反目标 6。另，章程是 Orca 安装专属内容，与跨平台的角色定义本就不是一类。
- **否决「公共句做模板、只给统筹官存追加句」**：公共句只写一次更省，但读者要在两处拼出一句话，与 README 表格不再一一对应；9 条全文直白、可逐字核对。（梳理师判断）

### 3. 清单的形态与位置

- **采用**：`scripts/build.py` 额外渲染 `seats/orca/manifest.json`（`seats/orca/` 顶层，岗位包之外），纳入 `--check` 的逐字节比对与「多余」反扫。
- **否决「安装器直接读 `src/bot-charters.json` 与 `src/roles.json`」**：岗位包之外没有可供外部（将来的 Orca）直接消费的产物；两个源文件都含安装不需要的字段。
- **否决「每个岗位包内放 `seat.json`」**：打破「岗位包只含 `.agents/skills/`」不变量，要改多处目录集断言，收益不大。

### 4. 建 Bot 的方式

- **采用**：安装器循环调用 `orca bot create --offer`，一岗一卡，按清单顺序出（统筹官在最前，入口岗位先建）。
- **否决「把 9 条命令打印给人复制粘贴」**：仍是 9 次手工，不算一键。
- **否决「让新建的 Bot 首次运行时自己关联项目」**：Orca 源码里该接口对 Bot（agent）调用直接拒绝，走不通。

### 5. 从哪里发起

- **采用**：入口是 README 里一段可复制的提示词，发给任一 Orca Bot。提示词让 Bot 克隆或更新仓库、运行 `scripts/install.py`、把结果表原样转告、最后用一句话告诉用户两步手动操作；脚本是确定性引擎，提示词只是入口。
- **否决「让人在 Bot 聊天里手敲 `python3 …/scripts/install.py`」**：用户要的是「发一个提示词它就装」，不是记一条命令。
- **否决「纯提示词、不带脚本」**：把 9 句负责内容和全部步骤写进提示词让 Bot 即兴执行，长提示词易抄错，没有查重与失败处理，Bot 临场发挥不可控。
- **否决「拆成两条脚本（登记一条、出卡一条）」**：多一个要记住的命令。
- **否决「做成 Mortise 自己的技能」**：技能来自已安装的岗位包，首装时还不存在，循环依赖。

### 6. 旧版本怎么处理

- **采用**：代码旧由提示词里的 `git pull` 解决，拉不动就停下报告；安装旧由脚本检测并提示——比对每个已建 Bot 的章程首段与清单负责内容，不一致标「章程过期」并打印新句；列出指向已不存在目录的旧登记；结果表头打印检出版本。都不自动改。
- **否决「脚本自动改已建 Bot 的章程」**：Orca 没有改章程的命令；改章程是 owner 的决定，不该由安装器代做。
- **否决「每次都重新克隆到新目录」**：丢掉本地检出里的东西（包括用 Mortise 时记在 `docs/mortise/` 的台账），也丢掉 Orca 里按路径登记的项目。
- **否决「脚本自己执行 `git pull`」**：git 写操作不塞进安装器；拉取失败（冲突、认证、不是仓库）要人看，Bot 在聊天里转述最直接。

## 约束

1. **仓库规范**（AGENTS.md）：手写区只有 `src/`、`scripts/`、`tests/`、`README.md`、`AGENTS.md`；绝不手改 `seats/**`；不修改本仓以外任何文件——安装器对 Orca 的改动全部经 `orca` CLI，由 Orca 自己记录。
2. **零第三方依赖**：安装器只用 python3 标准库；调用 `orca` 的命令名取环境变量 `ORCA_CLI_COMMAND`，缺省为 `orca`。
3. **Orca CLI 契约**（安装器只依赖这四条，均为 1.4.327 实测；1.4.214 源码已有）：
   - `orca repo list --json` → `result.repos[]`，每项含 `id`、`path`、`displayName`、`kind`；
   - `orca repo add --path <绝对路径> --kind folder --json`；
   - `orca bot list --json` → `result.bots[]`，每项含 `id`、`name`、`agent`、`specialty`（章程首段）；
   - `orca bot create --offer --name <名> --purpose <负责内容> [--agent <id>] --json` → `ok: true` 且 `result.offered: true`。
   任一调用返回 `ok: false` 或非零退出码即视为失败。
4. **Bot 聊天判定**：环境变量 `ORCA_AGENT_SESSION_ID` 非空视为在 Bot 聊天里（Orca 源码 `readInjectedAgentSessionId` 读的就是它；本机实测去掉它后 `bot create` 报「Run this from a bot's chat」）。若预检判定在 Bot 聊天里而 `bot create` 仍返回 `invalid_argument` 且消息含 `bot's chat`，同样按「不在 Bot 聊天里」处理，不算失败。
5. **负责内容长度与形态**：每条为单行，`1 <= len <= 200` 字符，不得含换行符。Orca 当前上限 1000，但更早的 Orca 主机按 200 拒绝；统筹官现有那句长 190，其余 74–77。
6. **清单格式**：`seats/orca/manifest.json` 为 UTF-8 JSON，`json.dumps(ensure_ascii=False, indent=2)` 加末尾换行，文件模式 0644；顶层 `{"roles": [...]}`，数组顺序与 `src/roles.json` 一致；每项字段固定为 `id`、`name`、`purpose`、`path`（`path` 为相对仓根的 POSIX 路径 `seats/orca/<id>`）。
7. **红线与守卫**：`src/` 与 `seats/` 全树仍过七条内容红线（R1–R5 扫全部文本文件，`.json` 在内；R6 只作用于 `seats/orca/<岗位id>/` 下的文件，`seats/orca/manifest.json` 不在其内）；`src/skills/`、`src/harness/`、`src/roles.json` 仍禁会话路由词（`--chat`、`home chat`）与平台词（`orca`、`关联项目`、`SOUL.md`、`岗位包`、`seats/orca`）；`src/bot-charters.json` 与 `seats/orca/manifest.json` 不在这两条守卫的扫描范围内，无需改动任何守卫测试。
8. **README 用词**：README 仍不得出现 `SOUL.md`；「只关联自己岗位的项目」「设置 → 技能 → 关联项目」「如果这次更新改了负责内容表里的话」「点名目标仓库目录」「九个角色速查」等现有测试锚点保留。

## 详细设计

### 1. `src/bot-charters.json`（新增，手写）

```json
{
  "charters": {
    "coordinator": "你是**统筹官**岗位。……（与现 README 表格逐字相同，含向其他岗位 Bot 派活的那句）",
    "analyst": "你是**需求梳理师**岗位。……",
    "…（共 9 条，键 = 岗位 id）"
  }
}
```

- 顶层结构必须恰为 `{"charters": {...}}`；`charters` 的键集合必须恰等于 `src/roles.json` 的岗位 id 集合（不缺、不多）；每值为非空单行字符串，长度 1–200。
- 违规时 `build.py` 以现有风格报错到 stderr 并返回 1，消息点名岗位与字段（如 `岗位「analyst」的负责内容长度 233 越界（须为 1–200 字符）`、`岗位「analyst」的负责内容不得含换行`、`bot-charters.json 缺少岗位: auditor`、`bot-charters.json 含未知岗位: foo`）。
- 文件本身是手写源，不进 `ROLE_FIELDS`，`validate_config` 不改。

### 2. `scripts/build.py`（修改）

- 新增读取与校验 `src/bot-charters.json` 的函数（命名由构建者定），在 `render_expected_tree` 中与 `roles.json` 一同加载、校验。
- `render_expected_tree` 多产出一项 `seats/orca/manifest.json`，内容按约束 6 渲染：每项 `{"id": <id>, "name": <zhName>, "purpose": <bot-charters.json 中该 id 的值>, "path": "seats/orca/<id>"}`。
- `check_project` 无需改逻辑：期望树多了这一项，缺失、漂移、多余自动覆盖。
- 控制台成功输出 `构建完成：9 个岗位包 → <路径>` 保持不变。

### 3. `scripts/install.py`（新增）

**命令契约**：

```
python3 scripts/install.py [--root DIR] [--dry-run] [--agent <id>] [--json]
```

- 退出码：`0` 全部阶段完成；`1` 失败（任何 `orca` 调用失败、构建失败、清单缺失且为 `--dry-run`）；`2` 部分完成（构建与登记已做，出卡阶段因不在 Bot 聊天里而跳过，且确有未建岗位）。
- `--root` 缺省为脚本所在仓根（与 `build.py` 同法推导），与当前工作目录无关。
- `--dry-run`：不构建、不登记、不出卡；只读 `repo list` / `bot list`，打印每条将要执行的命令与每个跳过项及原因；汇总表照常打印，「本次登记 / 本次出卡」改显示为「将登记 / 将出卡」；退出码 0（清单缺失或 `orca` 不可用除外）。清单缺失时报错退出 1（提示去掉 `--dry-run` 或先跑构建）。
- `--agent <id>`：给出时传给每一条 `bot create --offer`；不给时不传，卡片 agent 跟随发起的 Bot，人可在卡片上改。
- `--json`：最后输出一个对象到 stdout（失败时也输出，`error` 非空，退出码不变），至少含 `root`、`version`（含 `commit`、`branch`、`dirty` 三字段，取不到时为 `null`）、`dryRun`、`built`、`registered`（本次登记的 id）、`alreadyRegistered`、`offered`（本次出卡的 id）、`alreadyBuilt`、`staleCharters`（章程过期的 id）、`pendingOffers`（待出卡的 id）、`staleRegistrations`（过期登记的绝对路径）、`inBotChat`、`offersSkipped`、`error`（`null` 或含 `stage`、`command`、`message` 三字段的对象）。数组按清单顺序；`--dry-run` 时 `registered` / `offered` 填将要执行的 id。

**阶段（顺序固定，任一阶段失败即停止后续）**：

0. **预检**：`shutil.which(<orca 命令>)` 找不到 → stderr「未找到 orca 命令，请确认 Orca 已安装且在 PATH 中」，退出 1，此前不做任何事。随后调用 `orca repo list --json`：失败 → stderr 贴出错误原文并提示「Orca 运行时不可达，先打开 Orca」，退出 1。记 `inBotChat = bool(os.environ.get("ORCA_AGENT_SESSION_ID"))`。
1. **构建**：以子进程运行 `python3 <root>/scripts/build.py --root <root>`，标准输出与错误直接透传；非零 → 退出 1。随后读取 `seats/orca/manifest.json`，读不到或不是合法 JSON → stderr「清单缺失或损坏，请重跑构建」，退出 1。`--dry-run` 跳过本阶段（清单缺失按上文退出 1）。
2. **登记**：把预检拿到的 `result.repos[].path` 逐个 `os.path.realpath` 得集合 S。对清单每一项，`abs = realpath(root / path)`；`abs ∈ S` → 记「已登记」；否则执行 `orca repo add --path <abs> --kind folder --json`，失败 → stderr 贴命令与错误原文，退出 1；成功记「本次登记」。同时把 S 中位于 `realpath(root)/seats/orca/` 之下、但目录名不在清单 id 集合里的条目记为「过期登记」，只在汇总里提示，不做任何处理。
3. **出卡**：先调用 `orca bot list --json`（失败 → 退出 1；纯终端里也可调用），取每项的 `name`（集合记为 N）与 `specialty`。对清单每一项，`name ∈ N` → 记「已建」（不区分是否为 Mortise 所建，一律不动；未点「Create bot」的卡片不在 N 里，重跑会再出一张，旧的忽略即可），并把该 Bot 的 `specialty` 与清单 `purpose` 两边 `strip()` 后精确比较：相同 → 「已建」；不同 → 「已建·章程过期」；`specialty` 缺失或为空 → 「已建·章程无法核对」；`name ∉ N` 且 `inBotChat` 为假 → 记「待出卡」，`offersSkipped = true`；`name ∉ N` 且 `inBotChat` 为真 → 执行 `orca bot create --offer --name <name> --purpose <purpose> [--agent <id>] --json`：
   - 返回 `ok: true` 且 `result.offered: true` → 记「本次出卡」；
   - 返回 `ok: false` 且 `error.code == "invalid_argument"` 且消息含 `bot's chat` → 该岗位与其后未建岗位都记「待出卡」，`offersSkipped = true`，不算失败；
   - 其他失败 → stderr 贴命令与错误原文，退出 1；若错误文本含 `Unknown command` 或 `Unknown flag`，追加一句「当前 Orca 不支持 bot create --offer，请更新 Orca 后重试」。
4. **汇总**（stdout，中文；`--json` 时不打印进度行与表格，只输出最终 JSON 对象）：

   阶段 2、3 的每次写调用先打印一行进度：`[登记] <岗位id> → 已登记`、`[出卡] <岗位名> → 卡片已出`；`--dry-run` 对应打印 `[将登记] <岗位id>`、`[将出卡] <岗位名>`。

   ```
   Mortise 安装结果（/home/me/mortise，版本 8645d91，main，有未提交改动）
   岗位          项目     Bot             下一步
   统筹官        已登记   已建·章程过期   章程是旧版：到该 Bot 设置里把第一段改成「你是**统筹官**岗位。……」，或直接对它说这句话
   需求梳理师    已登记   已建            —
   架构师        本次登记 本次出卡        ① 点卡片上的 Create bot  ② 设置 → 技能 → 关联项目，只勾 architect
   本次登记 1 个项目，本次出卡 1 张卡片；已建 2 个，其中章程过期 1 个。
   关联状态脚本无法核验；若某个 Bot 没关联，到 设置 → 技能 → 关联项目 勾它自己岗位那一项。
   过期登记（目录已不存在，未处理）：/home/me/mortise/seats/orca/old-seat
   ```

   首行的版本信息来自只读 git：`git -C <root> rev-parse --short HEAD`、`git -C <root> branch --show-current`、`git -C <root> status --porcelain`（非空即「有未提交改动」）；git 不可用或 `<root>` 不是仓库时写「非 git 检出，版本未知」，不算失败。「项目」列取值 `已登记 / 本次登记`；「Bot」列取值 `已建 / 已建·章程过期 / 已建·章程无法核对 / 本次出卡 / 待出卡`；「下一步」列对「本次出卡」写上面两步（岗位 id 用该岗位的），对「已建」与「已建·章程无法核对」写 `—`，对「已建·章程过期」写「章程是旧版：到该 Bot 设置里把第一段改成「<该岗位 purpose 全文>」，或直接对它说这句话」，对「待出卡」写 `在任一 Orca Bot 的聊天里让 Bot 运行：python3 <root 绝对路径>/scripts/install.py`。退出码在此决定：存在「待出卡」→ 2，否则 → 0（章程过期与过期登记不影响退出码）；`offersSkipped` 为真时末尾再单独一行打印同一条命令；存在过期登记时末尾列出路径。
5. **失败时的输出**：stderr 贴出失败阶段名、完整命令、Orca 返回的错误原文；stdout 打印「已完成」的部分（已登记 / 已出卡的岗位）；末尾一句「修复后重新运行同一命令即可从断点继续」。

**实现约束**：

- 子进程一律 `encoding="utf-8"`、参数以列表传递（不经 shell），命令行里的负责内容作为单个 argv 传入。
- 不读写 `~/.orca/` 下任何路径；不调用除约束 3 四条以外的 `orca` 子命令。
- git 只用三条只读命令（`rev-parse --short HEAD`、`branch --show-current`、`status --porcelain`，均带 `-C <root>`）；任一失败不致命，版本信息记为未知。
- 不 `import` 构建器的内部函数来绕过子进程构建；`build.py` 只以子进程方式调用。

### 4. `README.md`（修改）

- 「在 Orca 里安装」改写为三步：
  1. **复制提示词**：把下面这段话原样复制（想装到别处，把其中的 `~/mortise` 改成你的目录）。
  2. **发给任一 Orca Bot**：Bot 会克隆或更新仓库、运行安装脚本、把结果表转给你，并在聊天里出建 Bot 卡片。前提：本机有 `git` 与 `python3`，Orca 提供 `orca bot create --offer`（本机 1.4.327 验证）。
  3. **点卡片 + 关联项目**：每张卡片点「Create bot」（agent 可在卡片上改）；然后每个 Bot 打开设置 → 技能 → 关联项目，只选它自己岗位那一项（路径：设置 → 技能 → 关联项目）。
- 提示词正文（README 里放在一个纯文本代码块中；四条指令，措辞可由构建者润色，要素不得缺）：

  ```
  请把 Mortise 安装到这台机器的 Orca 里。
  1. 目录 ~/mortise 不存在就 git clone https://github.com/z20251130/mortise.git ~/mortise，已存在就 git pull；拉取失败就把 git 的输出发给我并停下。
  2. 运行 python3 ~/mortise/scripts/install.py。
  3. 脚本打印的「Mortise 安装结果」表格原样转给我，一行都不要省。
  4. 最后告诉我：对每张标「本次出卡」的卡片点 Create bot，再到每个 Bot 的 设置 → 技能 → 关联项目，只勾它自己岗位那一项。
  ```

  - 提示词里不出现 `SOUL.md`，不出现负责内容原文（脚本自动填）；第 4 条是装完后用户要看到的明确号召，不能只靠表格的「下一步」列；不写 Bot 默认就会做的事（等命令跑完、不加额外参数）和 Orca 本身就拒绝的事（Bot 建 Bot）；仓库地址变更时只改提示词里那一处。
  - 删除「没有安装命令，也不用对 Bot 说任何话」这句。
  - 新增小节「备选：手动安装」：保留原 4 步的压缩版（含 `orca repo add --path <Mortise 目录>/seats/orca/<岗位id> --kind folder` 命令、9 个岗位 id 列表、「建 Bot 时负责内容从下表原样填入」、关联项目一步），一句「不想用提示词或脚本不可用时按此手动」。
  - 「负责内容（建 Bot 时原样填入）」表格保留不动（备选流程与人读都要用）。
- 「更新」节改为：把同一段提示词再发一次给任一 Orca Bot 即可（Bot 会 `git pull` 并重跑脚本；只跑 `scripts/build.py` 也行）；新增的岗位会自动登记并出卡；脚本会把章程还是旧版的 Bot 标成「章程过期」并打印新句，到该 Bot 设置里改或直接对它说（保留「如果这次更新改了负责内容表里的话」锚点）。
- 「一席一角」「本地台账看板」「日常使用」不动。

### 5. `AGENTS.md`（修改）

- 「Bot 的章程不由本仓生成」一条改为：Bot 的章程不由本仓生成模板文件；它是建 Bot 时填的负责内容，真源在 `src/bot-charters.json`，README 表格与之一致由测试守护；`scripts/install.py` 经 Orca 出卡时自动填入。
- 「不修改本仓以外的任何文件」一条补充：安装器对 Orca 的改动全部经 `orca` CLI，不直接写 `~/.orca/`。
- 「目录速览」加 `scripts/install.py`、`src/bot-charters.json`、`seats/orca/manifest.json`（标 `[生成]`）。
- 补一句：安装入口是 README 里的提示词，要素由 `tests/test_readme.py` 锚点守护，改提示词先改锚点。
- 「修改与验证流程」不动。

### 6. 测试同步

- `tests/test_build.py`：`seats/orca` 条目集断言改为「目录集 == ROLE_IDS 且含 `manifest.json`」；新增用例：清单渲染（9 项、顺序、四字段、`purpose` 与 `bot-charters.json` 逐字相同、格式为 indent 2 + 末尾换行）、`--check` 覆盖清单（缺失 / 漂移 / 多余各一例）、`bot-charters.json` 校验（缺岗位 / 多岗位 / 空串 / 长度 201 / 含换行各报错点名）。
- `tests/test_readme.py`：删除 `PURPOSE` / `COORDINATOR_PURPOSE`；负责内容表逐行改为与 `src/bot-charters.json` 比对；`--chat new`、`--chat <id>`、`Home Chat` 各恰一次、`--chat` 恰两次的断言保留；`test_readme_install_section_is_complete` 新增锚点 `scripts/install.py`、`备选：手动安装`、`请把 Mortise 安装到这台机器的 Orca 里`、`git clone https://github.com/z20251130/mortise.git`、`一行都不要省`、`对每张标「本次出卡」的卡片点 Create bot`，禁词表不变（含 `SOUL.md`）；`test_agents_md_describes_the_seat_product` 的必含词「README 里有 9 句现成的话」改为「`src/bot-charters.json`」，新增必含 `scripts/install.py`。
- 新增 `tests/test_install.py`：**不得调用真实 `orca`**，用桩替代（经 `ORCA_CLI_COMMAND` 指向临时目录里的桩脚本，或向入口函数注入命令路径——构建者定），桩按参数返回预置的 `repo list` / `bot list` / `repo add` / `bot create` 结果并记录调用。至少覆盖：
  - 全新机器（登记 0、Bot 0，在 Bot 聊天里）：9 次 `repo add`、9 次 `bot create --offer`，参数逐项正确（绝对路径、`--kind folder`、名称、负责内容、无 `--agent`），stdout 含 9 行 `[登记]` 与 9 行 `[出卡]` 进度，退出 0；
  - 重跑（登记 9、Bot 9）：0 次 `repo add`、0 次 `bot create`，退出 0；
  - 补装（登记 9、Bot 8）：1 次 `bot create`，退出 0；
  - 纯终端（无 `ORCA_AGENT_SESSION_ID`，有未建岗位）：0 次 `bot create`，退出 2，stdout 含「在任一 Orca Bot 的聊天里」；
  - 纯终端且无未建岗位：退出 0；
  - `--dry-run`：0 次写调用，输出含将执行的命令；
  - `--agent codex`：每条 `bot create` 含 `--agent codex`；
  - `orca` 不在 PATH：退出 1，且桩未被调用；
  - `repo list` 失败：退出 1，构建桩未被调用；
  - 第 3 个 `repo add` 失败：退出 1，第 3 个之后的 `repo add` 与全部 `bot create` 未被调用，stdout 含前 2 个「本次登记」；
  - `bot create` 返回 `bot's chat` 拒绝：剩余记「待出卡」，退出 2；
  - `bot create` 返回 `Unknown flag`：退出 1，stderr 含「请更新 Orca」；
  - 清单损坏（非 JSON）：退出 1；
  - 章程过期（某已建 Bot 的 `specialty` 与清单 `purpose` 不同）：汇总标「已建·章程过期」，「下一步」含该岗位 purpose 全文，`staleCharters` 含该 id，无写调用，退出 0；`specialty` 为空 → 标「已建·章程无法核对」；
  - 过期登记（`repo list` 含 `<root>/seats/orca/old-seat`）：汇总末尾列出该路径，`staleRegistrations` 含它，无写调用；
  - 版本行：git 桩可用时含短哈希；git 不可用时含「版本未知」，不算失败。
- `tests/test_isolation_and_harnesses.py`、`tests/test_skill_wording.py`、`tests/_shared.py`：不改。

## 留给构建者的部分

1. `scripts/install.py` 的内部函数划分与命名、桩的注入方式、表格对齐细节、各错误消息的精确措辞（须含本文点名的要素）。
2. `build.py` 中读取与校验 `bot-charters.json` 的函数名与错误消息措辞（须点名岗位与字段）。
3. README 各步骤的说明文字；提示词的措辞润色（四条指令的要素不变）；「备选：手动安装」小节的压缩程度。
4. 测试用例的方法名与组织方式。

## 验收判据

1. **构建与零漂移**：`python3 scripts/build.py && python3 scripts/build.py --check` 退出 0，stdout 含 `构建完成：9 个岗位包` 与 `check 通过`；`seats/orca/manifest.json` 存在、9 项、顺序与 `roles.json` 一致、每项 `purpose` 与 `src/bot-charters.json` 逐字相同。
2. **全量测试**：`bash tests/run-all.sh` 退出 0，stdout 含 `ALL GREEN`。
3. **红线与守卫未放松**：`tests/test_isolation_and_harnesses.py`、`tests/test_skill_wording.py`、`tests/_shared.py` 无 diff；`git diff --stat` 中不出现 `seats/orca/<岗位id>/` 下任何文件的改动（只有 `seats/orca/manifest.json` 新增）。
4. **幂等重跑（业主在本机 Bot 聊天里做）**：`python3 <Mortise 目录>/scripts/install.py --dry-run` 退出 0，输出「已登记 9」与 9 个「已建」（其中统筹官为「已建·章程过期」），不出现新卡片；去掉 `--dry-run` 再跑，退出 0，汇总「本次登记 0、本次出卡 0」，不出现新卡片，`orca repo list` 与 `orca bot list` 条目数不变。
5. **首装与补装**：以 `tests/test_install.py` 的桩用例为准（本机 9 个 Bot 已装齐，无法真机复现首装）；下一次新增岗位时在 Bot 聊天里重跑命令，预期只出 1 张卡。
6. **纯终端行为**：在普通终端（没有 `ORCA_AGENT_SESSION_ID`）里对一份临时克隆：先 `python3 scripts/build.py`，再 `python3 scripts/install.py --dry-run` → 退出 0，9 个岗位标「待出卡」，不登记；然后 `python3 scripts/install.py` → 登记完成、不出卡、退出 2、末尾打印到 Bot 聊天里运行的命令，`orca repo list` 多出 9 条。
7. **提示词闭环（业主本机做）**：从 README 复制提示词（目录改成现有 Mortise 检出）发给任一 Orca Bot → Bot 完成 `git pull` 与脚本运行，聊天里出现它转告的「Mortise 安装结果」表格（已登记 9、本次 0，表头含版本短哈希）以及它自己说的两步提醒（点 Create bot、到设置里关联项目）；**统筹官一行标「已建·章程过期」并给出含 `--chat new` 的新句**（本机统筹官 Bot 的章程确实还是旧版）；不出现新卡片；Bot 没有自行创建或修改任何 Bot。

## 定稿核对单

### 1. 走查（角色 × 正常 / 失败 / 极端路径）

| 角色 / 使用者 | 正常路径 | 失败 / 异常路径 | 极端值路径 | 核查结论 |
| --- | --- | --- | --- | --- |
| 新用户（发提示词） | 复制 README 里的提示词 → 发给任一 Orca Bot → Bot 克隆或更新仓库、跑脚本、原样转告表格、出卡 → 点 9 下 → 手动关联 9 次 | 本机无 `git` / `python3` → Bot 转告脚本的 stderr 与「修复后重跑」提示；拉取失败 → Bot 转告 git 输出并停下 | 安装目录已存在 → 走 `git pull` 分支；想装到别处 → 改提示词里的 `~/mortise` | 有答案 |
| 新用户（任一 Orca Bot 聊天里让 Bot 跑命令） | 预检 → 构建 → 9 次 repo add → 9 张卡 → 点 9 下 → 手动关联 9 次 | `orca` 不在 PATH → 阶段 0 退出 1；运行时不可达 → 阶段 0 退出 1；某次 repo add 失败 → 停止、退出 1、重跑续上；某次 bot create 失败 → 同上 | 负责内容 190 字符在 200 上限内；同名 Bot 已存在 → 视为已建不动 | 有答案 |
| 新用户（纯终端） | 构建 + 登记完成 → 出卡跳过 → 退出 2 → 末尾给出到 Bot 聊天里跑的命令 | 同上失败路径 | 9 个 Bot 都已建 → 无待出卡 → 退出 0 | 有答案 |
| 老用户（`git pull` 后重跑） | 新岗位登记 + 出卡，其余跳过；章程过期的 Bot 标出并给新句 | 同上 | 岗位包目录搬家 → 旧登记只提示不处理；已删岗位的 Bot → 无法识别（非目标，明示） | 有答案 |
| 维护者（改 `bot-charters.json` / `roles.json`） | 构建 → 清单更新 → README 表由测试核对 | 缺 / 多岗位、空串、超长 → 构建失败点名 | 删岗位但忘删章程 → 键集合不等 → 构建失败 | 有答案 |
| 构建器 / 架构师 | 按 §详细设计 实现与切任务 | — | — | 有答案 |

### 2. 对照（目标 / 非目标 / 反目标 × 正文）

- 目标 1 → 详细设计 3（install.py）与 4（README 提示词）；目标 2 → 3 的阶段 2、3 跳过规则与测试「重跑」「补装」用例；目标 3 → 详细设计 1、2、6（test_readme 改比对源）；目标 4 → 详细设计 4、5、6 与验收 1–3。
- 非目标逐条核对：正文未出现关联项目自动化、改章程、自动清理过期登记、写 `~/.orca/`、`skills install`、`bot import`、岗位包内容改动、第三方依赖、Windows 脚本、按岗位 agent 配置、并发防护。
- 反目标逐条核对：反目标 1 ↔ 阶段 2、3 的「已在集合则跳过」+ 测试「重跑」；反目标 2 ↔ 实现约束「不读写 ~/.orca/」；反目标 3 ↔ test_readme 改为比对 `bot-charters.json`；反目标 4 ↔ 清单放岗位包外 + 验收 3；反目标 5 ↔ 阶段 0 预检 + 退出 2 + 末尾指引；反目标 6 ↔ 约束 7「无需改动任何守卫测试」+ 验收 3。

### 3. 边界（逐项功能：输入、格式、长度、必填选填、数量上限、非法处理）

| 功能项 | 输入与格式 | 长度 / 数量 | 必填 / 选填 | 超出或非法处理 |
| --- | --- | --- | --- | --- |
| `src/bot-charters.json` | UTF-8 JSON，顶层恰 `{"charters": {<id>: <str>}}` | 每条 1–200 字符；键数 = 岗位数 | 全部必填 | 缺文件 / 非法 JSON / 键集合不等 / 空串 / 超长 → `build.py` stderr 点名，退出 1 |
| `seats/orca/manifest.json` | 构建产物；顶层 `{"roles": [ {id, name, purpose, path} ]}` | 项数 = 岗位数；顺序 = roles.json | 四字段齐全 | 缺失 / 漂移 / 多余 → `--check` 报差，退出 1；安装器读到坏清单 → 退出 1 |
| `install.py --root` | 目录路径 | — | 选填，缺省脚本所在仓根 | 目录不存在 → 构建子进程报错，退出 1 |
| `install.py --dry-run` / `--json` | 开关 | — | 选填 | — |
| `install.py --agent` | Orca agent id（如 `pi`、`codex`） | — | 选填 | 非法 id → `bot create` 返回错误 → 退出 1，贴 Orca 列出的合法 id |
| 阶段 0 `orca` 探测 | PATH 中的可执行文件 | — | 必填（`ORCA_CLI_COMMAND` 可改命令名） | 找不到 → 退出 1；`repo list` 失败 → 退出 1 |
| 阶段 2 路径比对 | `repo list` 的 `path` 与 `root/path` 各取 realpath | 9 项 | — | 已登记（任何 kind）→ 跳过；否则 `repo add --kind folder`，失败退出 1 |
| 阶段 3 名称比对 | `bot list` 的 `name` 与清单 `name` 精确相等 | 9 项 | — | 已存在 → 跳过不动；不存在且不在 Bot 聊天 → 待出卡；否则出卡，失败时 `bot's chat` 拒绝 → 待出卡，其他 → 退出 1 |
| 退出码 | 0 / 1 / 2 | — | — | 见命令契约 |
| README 提示词 | 纯文本代码块；首句意图 + 4 条指令；含仓库地址、默认目录 `~/mortise`、脚本路径、「拉取失败就停下」、「一行都不要省」、第 4 条两步提醒 | — | 要素全部必含 | 缺要素 → `test_readme` 锚点失败；含 `SOUL.md` → 禁词失败 |
| 章程核对 | `bot list` 的 `specialty` 与清单 `purpose`，两边 `strip()` 后精确比较 | — | `specialty` 可缺 | 相同 → 已建；不同 → 已建·章程过期；缺失或空 → 已建·章程无法核对；不影响退出码 |
| 过期登记 | `repo list` 中位于 `<root>/seats/orca/` 下且目录名不在清单 id 集合的路径 | — | — | 只在汇总末尾列出，不处理，不影响退出码 |
| 版本行 | 只读 git 三命令的输出 | — | 可缺 | 任一失败 → 「非 git 检出，版本未知」，不算失败 |
