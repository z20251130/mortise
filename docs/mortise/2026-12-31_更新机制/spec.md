# Mortise 更新机制设计规格

## 意图与缘由

Mortise 目前的「更新」是把 README 里的安装提示词原样再发一次：Bot 按提示词 `git pull` 后重跑 `scripts/install.py`。这条路上有三个缺口：

1. **提示词把目录写死为 `~/mortise`，README 只用一句括注叫人「想装到别处自己改」。** 检出不在这个目录的人把提示词原样再发一次，Bot 会再克隆一份到 `~/mortise`、拉那份、跑那份的安装器：Orca 里多出 9 条登记，Bot 关联的仍是旧目录那份，而旧目录的登记**不会被标为过期**（安装器只查当前根目录 `seats/orca/` 之下的路径）。
2. **没有安装基线。** 安装器只能现场比对「Bot 的章程」与「清单负责内容」；哪些岗位包的技能文件这次改过、哪些岗位被移除，一概说不出。
3. **没有专门的更新入口。** 每次更新都要发一整段安装提示词；「有没有新版本」得自己想起来去查。

业主要求提供正式的更新机制，并决定：安装目录固定为 `~/mortise`（README 现状目录，可见；不做自定义目录，也不改为隐藏目录）；更新走**一条固定命令**，由脚本自己拉取；定时检查提醒暂不进本需求。

## 目标、非目标与反目标

### 目标

1. **安装目录固定为 `~/mortise`**（README 现状目录，可见、不改）。README 删去「想装到别处，把其中的 `~/mortise` 改成你的目录」的括注；备选手动安装、本地台账看板里的 `<Mortise 目录>` 统一写 `~/mortise`。
2. **一条固定命令完成更新**：`python3 ~/mortise/scripts/update.py` 依次完成「`git fetch` → 远端有更新才 `git pull --ff-only` → 调用现有安装器（构建、登记新岗位、出卡）→ 按安装基线比对 → 打印『Mortise 更新结果』」。README「更新」节改为这一条命令。
3. **安装基线**：安装器每次成功运行后在检出根目录写 `.install-state.json`（记下装到哪个提交、当时有哪些岗位、时间与根路径）；更新器据此列出每个岗位包本次变更的技能文件，分成「已自动生效」与「要你动手」两堆。
4. **「要你动手」逐条编号**，覆盖六类人工事项：章程是旧版的 Bot（话术如实：负责内容只在建 Bot 时写入一次、没有修改界面，要核对一致只能删除该 Bot 后重跑、会丢聊天记录，忽略不影响章程生效）、本次出卡的新增岗位（点卡 + 关联项目）、待出卡的新增岗位（到 Bot 聊天里补出卡）、被移除的岗位（其 Bot 手动处理）、指向别处的旧位置登记（提示移除）、当前目录下的过期登记（提示移除）。
5. **安装器扩大旧登记识别范围**：除现有「当前根目录 `seats/orca/` 下、目录名不在清单」的过期登记外，把「指向其他目录下 `…/seats/orca/<清单内岗位id>`」的登记也列为**旧位置登记**（只提示，不动）。对装过旧版的人，这就是迁移提示。
6. 相关测试同步；`bash tests/run-all.sh` 全绿、`python3 scripts/build.py --check` 零漂移。

### 非目标

- **不做自定义安装目录**（业主决定）：不提供 `--dir` 之类的目录参数；`--root` 仍是脚本缺省取自身所在仓根的内部参数，README 不宣传。
- **不做定时检查 / Orca 自动化提醒**：不创建自动化、不调用 `orca automations`；将来要做时另立需求。
- 不自动修改已建 Bot 的章程（Orca 对已建 Bot 的负责内容没有任何修改路径：无界面、无 CLI 参数；本仓也不写 `~/.orca/` 下的章程文件）；不自动移除任何登记；不自动处理被移除岗位遗留的 Bot——与「一键安装」一致，只检测并提示。
- **不自动迁移已有安装**：把旧检出搬到 `~/mortise`、移除旧登记、给每个 Bot 重新关联项目，都是人手做一次；脚本只负责把旧登记标出来。
- 不写 `~/.orca/` 下任何路径；Orca 仍只用「一键安装」约定的四条子命令（`repo list` / `repo add` / `bot list` / `bot create --offer`），不新增。
- **安装器 `scripts/install.py` 仍不执行任何 git 写操作**；拉取只发生在更新器里。
- 不处理非 git 检出的更新（无法 pull）；非 git 检出仍可安装，安装器行为不变。
- 不引入第三方依赖；不提供 Windows 脚本（与 `build.py`、`install.py` 一致：bash + python3 标准库）。
- 不改变岗位包内容：`using-mortise` 等技能一字不改；`src/` 不动。

### 反目标

即使脚本跑通，出现以下任一情形仍视为失败：

1. 更新后 Orca 里出现重复登记或重复 Bot，或改动、重建了已有 Bot。
2. 更新器在 `fetch` 或 `pull` 失败后仍继续安装，或把 git 的报错吞掉不给人看。
3. `.install-state.json` 被提交进仓库，或被写到检出目录以外。
4. 「Mortise 更新结果」漏掉任一需要人工处理的事项（章程过期、本次出卡、待出卡、被移除岗位、旧位置登记、过期登记）。
5. 机器上同时存在两份 Mortise 检出（`~/mortise` 之外又多出一份）且 Orca 里两套登记并存而结果表不提示。
6. README 里还残留 `~/.mortise`、「想装到别处」或 `<Mortise 目录>`。
7. 为了让新测试过而放松七条内容红线、平台词守卫或会话路由词守卫。
8. 任一提示话术指向 Orca 里不存在的操作路径（如「到该 Bot 设置里把第一段改成…」「在 Bot 的设置里改章程」）。

## 方案

### 1. 整体路线

- **采用 B：专门更新入口 + 安装基线。** 新增 `scripts/update.py`，安装器补写基线；更新器拉取后调用安装器，再按基线比对出报告。目录固定后脚本知道自己在哪，一条命令可以走完全程。
- **否决 A「只改提示词，安装器加变更摘要」**：每次更新仍要发一整段提示词；「有没有新版本」没有入口；Bot 临场执行提示词不如脚本确定性。
- **否决 C「B + 定时检查」**：需要人手建一个 Orca 自动化（Mortise 不碰 Orca 自动化接口），时间一长提醒变成噪音；业主要求暂不进本需求。

### 2. 安装目录

- **采用 `~/mortise`**（README 现状目录）：可见，在文件管理器与「选择目录」对话框里都好找；提示词正文一字不改。
- **否决隐藏目录 `~/.mortise`**：业主试过后否决——隐藏目录不利于选择目录（文件管理器与对话框里默认不显示，`ls -a` 才看得到）。
- **否决 `~/.local/share/mortise`、`~/mortise/mortise`**：路径长，提示词与手动命令难写；没有额外收益。
- **否决「保留自定义目录」**：业主决定不做。脚本里**不写死** `~/mortise`——`install.py` 与 `update.py` 的 `--root` 缺省都是脚本所在仓根（沿用现有做法），固定目录只是 README 的约定；这样测试、开发检出都不需要特判。

### 3. 更新入口的形态

- **采用独立脚本 `scripts/update.py`**：职责单一（拉取 → 调安装器 → 比对 → 报告），README 里一条命令；首装与更新语义不同，分开更清楚；安装器的四阶段状态机不动。
- **否决 `install.py --update`**：首装（可能刚克隆）与更新（必须已有检出、要在分支上、要有上游）的前置条件不同，塞进一个文件会多出一堆分叉；命令也不如 `update.py` 直观。
- **否决「只改提示词」**：即路线 A。

### 4. 安装基线怎么记、谁来写

- **采用 `<检出根>/.install-state.json`，由安装器在每次成功运行后写。** 只记四样：完整提交哈希、写入时间、根目录、当时的岗位 id 与名称列表（被移除岗位的名称只能从这里取——新清单里已没有它）。技能文件的变更由 `git log --name-only <旧>..<新> -- seats/orca/<岗位id>/` 现算，不给每个文件算哈希。
- **否决「git tag `mortise-installed`」**：在开发检出里会随 `git push --tags` 推出去；不如文件直观可查。
- **否决「每岗位每文件哈希」**：重复 git 已经有的信息；唯一需要它的场景（非 git 检出）本来就不更新。
- **否决「只由更新器写基线」**：有人仍会用旧提示词路径（Bot `git pull` + 重跑安装器）更新，那条路不刷新基线，下一次更新会把已生效的变更再报一遍。
- 基线文件加入 `.gitignore`（根锚定 `/.install-state.json`），不进 `build.py --check` 的比对域（它在 `seats/` 之外）。

### 5. 「脚本自己执行 git pull」的裁决

- **采用：在更新器里推翻「一键安装」的否决，范围只在更新器。** 缓解措施与原来 Bot 临场所做的一致：只 `--ff-only`；本地有未提交改动先打一行提醒；`fetch` / `pull` 任一失败就把 git 的原始输出贴到 stderr 并停下（退出 1），不调安装器、不动基线。
- **保留：安装器不执行 git 写操作。** 安装器可在非 git 检出、detached HEAD、无上游的情况下运行，这些场景下的安装需求与更新无关。
- 否决「本地与远端分叉时也强行 pull」：分叉只可能出现在开发检出或被人动过的检出，要人看。

### 6. 更新结果的形态

- **采用：更新器以 `install.py --json` 调安装器并捕获输出，合并成一份「Mortise 更新结果」。** 技能变更来自 git，其余事项来自安装器的 JSON（`staleCharters` / `unverifiableCharters` / `offered` / `pendingOffers` / `registered` / `staleRegistrations` / `elsewhereRegistrations`），统一进「要你动手」编号列表（`unverifiableCharters` 例外：只进逐岗位行，见方案 9）。
- **否决「透传安装器的『Mortise 安装结果』表，再追加变更清单」**：两份表，「要你动手」的内容在两处重复；没变更时还要看 9 行「无变化」。

### 7. 旧登记的识别范围

- **采用两条规则并存，都只提示**：
  - **过期登记**（现有）：`repo list` 路径的 realpath 在 `realpath(root)/seats/orca/` 之下，且目录名不在清单 id 集合——即当前安装位置下已不存在的岗位。
  - **旧位置登记**（新增）：realpath **不在** `realpath(root)/seats/orca/` 之下，但目录名在清单 id 集合、且父目录以 `/seats/orca` 结尾——即另一份 Mortise 检出登记的同一岗位。
- **否决「把两条合并成一条『过期登记』」**：两类事项给用户的话不同（前者「岗位没了」，后者「你搬过家」），分开列更清楚。
- **否决「自动移除旧登记」**：`orca repo remove` 不在四条命令内，且移除登记是 owner 的决定。

### 8. 既有安装的迁移

- **采用：一次性手工迁移，不进脚本。** 把现有检出整个 `mv` 到 `~/mortise`，重跑安装器登记新路径，到 Orca 里手动移除旧登记（仓根 + 9 个岗位包；安装器只会标出 9 条岗位包路径，仓根那条不以 `seats/orca` 为父，要自己记得移除），每个 Bot 重新关联项目；开发就在 `~/mortise` 继续。
- **否决「保留开发检出，另克隆一份到 `~/mortise` 当安装副本」**：改了代码想在本机 Bot 里试，得先 push 再 pull；两份检出要同步。
- **否决「`~/mortise` 做成指向开发检出的软链」**：安装器按 realpath 登记与查重，登记下来的还是开发检出的路径，固定目录名存实亡。

### 9. 章程核对怎么比、话术怎么说

- **采用：按 Orca 应用记录层的同一条截断规则比，三种结果各配如实话术。** 已核实：Orca 对已建 Bot 的「负责内容」（`bot list` 的 `specialty`）没有任何修改路径——无界面、无 CLI 参数，`--purpose` 只在建卡时写入一次并成为该 Bot 章程文件的首段；应用读出的 `specialty` 一律经过「归一化 → 截前 120 码点 → 去尾空白」。统筹官的负责内容有 190 码点，按原规则「两边 `strip()` 后精确比较」永远不等，「已建·章程过期」永远消不掉，且话术「到该 Bot 设置里把第一段改成…」指向一条不存在的路。改为：两边各按应用规则归一化并截到 120 码点后比较（规则全文见详细设计 3）——相等 → 「已建」（档案字段存不下全文属正常）；不等且负责内容超过 120 码点 → 归入既有「已建·章程无法核对」，注明「字段只保留前 120 字，无法完整核对」；不等且负责内容不超过 120 码点 → 仍判「已建·章程过期」，话术改如实：该字段只在建 Bot 时写入一次、没有修改界面，要核对一致只能删除该 Bot 后重跑（会重新出卡并填入新句，会丢该 Bot 的聊天记录，建好后要重新关联项目），忽略也不影响章程生效（章程本体在 SOUL.md 与岗位技能里，照常生效）。更新器把「无法核对」显示在逐岗位行，不进「要你动手」（无需动手）。
- **否决「只改话术、比对不变」**：统筹官一行永远报过期，话术再如实也是假警报。
- **否决「新增『章程超长』状态」**：不加新状态；既有「已建·章程无法核对」语义吻合，只是多一种成因、多一句成因说明。
- **否决「脚本直接改写 Bot 的章程文件」**：违反「不写 `~/.orca/` 下任何路径」；且 `specialty` 字段仍不会变，核对结果不会变。
- **否决「话术继续建议到设置里改 / 直接对它说」**：前者无此界面；后者改不了 `specialty` 字段、核对结果不会变，是否落到章程文件取决于各 Bot 临场判断，不是确定性路径。

## 约束

1. **仓库规范**（AGENTS.md）：手写区只有 `src/`、`scripts/`、`tests/`、`README.md`、`AGENTS.md`、`.gitignore`；绝不手改 `seats/**`；不修改本仓以外任何文件——更新器的 `git fetch` / `git pull` 只作用于本仓检出。
2. **零第三方依赖**：两个脚本只用 python3 标准库；`orca` 命令名取环境变量 `ORCA_CLI_COMMAND`，缺省 `orca`。
3. **Orca CLI 契约**：与「一键安装」相同四条，不新增；任一调用 `ok: false` 或非零退出即失败。
4. **git 命令清单**（均带 `-C <root>`，参数以列表传递、不经 shell）：
   - 安装器（只读，原三条加一条）：`rev-parse --short HEAD`、`rev-parse HEAD`（新增，取完整哈希写基线）、`branch --show-current`、`status --porcelain`；任一失败按「非 git 检出，版本未知」展示，基线 `commit` 记 `null`，不算失败。
   - 更新器：只读 `rev-parse HEAD`、`branch --show-current`、`rev-parse --abbrev-ref @{u}`、`rev-list --count HEAD..@{u}`、`rev-list --count @{u}..HEAD`、`status --porcelain`、`log --name-only --format= <旧>..<新> [-- <路径>]`（全仓一次、每岗位一次）；写 `fetch`、`pull --ff-only`。不使用其他 git 子命令或选项。
5. **基线文件格式**：`<root>/.install-state.json`，UTF-8 JSON，`json.dumps(ensure_ascii=False, indent=2)` 加末尾换行，文件模式 0644；字段固定四个：`commit`（40 位小写十六进制字符串或 `null`）、`installedAt`（UTC ISO 8601，秒精度，如 `2026-12-31T00:49:53+00:00`）、`root`（realpath 绝对路径）、`roles`（数组，每项 `{"id": <岗位id>, "name": <岗位名>}`，顺序同清单）。`root` 仅供人看，不参与任何判断。
6. **README 用词**：仍不得出现 `SOUL.md`；新增禁词 `~/.mortise`（`~/mortise` 不是它的子串——少了 `/` 后那个 `.`，断言安全）、`想装到别处`、`<Mortise 目录>`；现有锚点 `scripts/install.py`、`一行都不要省`、`如果这次更新改了负责内容表里的话`、`只关联自己岗位的项目`、`设置 → 技能 → 关联项目` 等保留；本轮修订新增必含锚点 `只在建 Bot 时填一次`、禁词 `设置里改`（一句盖住旧文「在 Bot 的设置里改章程」与「到它的设置里改第一段」）。
7. **红线与守卫**：`src/`、`seats/` 本需求不触碰；七条内容红线与平台词 / 会话路由词守卫范围不变。

## 详细设计

### 1. 目录约定

- 固定安装目录 `~/mortise`。README 一切出现安装路径之处都写 `~/mortise`。
- 脚本缺省根目录 = 脚本所在仓根（`Path(__file__).resolve().parents[1]`），两个脚本一致；`--root` 可覆盖，供测试与开发检出使用，README 不介绍。

### 2. `.install-state.json`（新增，安装器写）

- 内容按约束 5。
- **写入时机**：安装器四个阶段全部完成且非 `--dry-run` 时，在汇总打印之后写；失败或 `--dry-run` 不写也不删。写入失败（目录只读等）→ stderr 一行「基线未记录：<原因>」，不算失败，退出码不变，`--json` 里 `stateWritten` 为 `false`。
- 读取方只有更新器。

### 3. `scripts/install.py`（修改）

- **阶段 0 预检**不变；`probe_version` 增加第四条只读命令 `rev-parse HEAD`，结果存入 `version["full_commit"]`（取不到为 `None`）。模块 docstring 的「三条只读命令」改为四条。
- **阶段 2 登记**：在现有「过期登记」计算之后，新增「旧位置登记」：
  ```
  旧位置登记 = { p ∈ repo list 的 realpath 集合 |
                 p 不以 realpath(root)/seats/orca/ 开头
                 且 basename(p) ∈ 清单 id 集合
                 且 dirname(p) 以 "/seats/orca" 结尾 }
  ```
  只记入 `ctx.elsewhere_registrations`（排序），不做任何处理。
- **新增阶段 5 记录基线**：如 §2。
- **汇总**：现有「过期登记」段之后，若 `elsewhere_registrations` 非空，再打印一段「旧位置登记（指向其他目录下的 Mortise，请手动移除）：」逐行缩进两格列路径。
- **`--json`** 新增 `elsewhereRegistrations`（绝对路径数组，排序）、`stateWritten`（布尔）与 `unverifiableCharters`（对象数组，按清单顺序，每项 `{"id": <岗位id>, "reason": "empty" | "tooLong"}`）；`staleCharters` 只含「章程过期」的岗位；其余字段与退出码不变。
- **阶段 3 出卡的已建核对（本轮修订，出卡动作不变）**：已建 Bot（`name ∈ N`）的 `specialty` 与清单 `purpose` 各先过一遍**应用截断规则** `app120(t)`，再比较：
  - `app120(t)`（镜像 Orca 记录层；ANSI 转义清洗从略——负责内容与读到的 `specialty` 都不含 ESC）：① 去掉所有 U+FEFF；② 连续空白（JS `\s` 与 U+0085）折成一个空格；③ 去掉 Unicode 类别为 Cc、Cf、Cs、Zl、Zp 的字符，但保留 U+200C、U+200D；④ 两端去空白；⑤ 码点数 > 120 → 取前 120 码点，再去尾空白。现有九条负责内容经 ①–④ 均不变，实际起作用的只有 ⑤。
  - 结果三选一（`specialty` 缺失、或 `app120` 后为空 → 既有「已建·章程无法核对」，成因记 `empty`）；`app120(specialty) == app120(purpose)` → 「已建」；不等且 `purpose` 经 ①–④ 后码点数 > 120 → 「已建·章程无法核对」，成因记 `tooLong`；不等且 ≤ 120 → 「已建·章程过期」（进 `staleCharters`，语义收窄为「短章程且确实不同」）。「无法核对」的岗位按清单顺序连同成因记入新列表 `unverifiable_charters`，不进 `stale_charters`。三种结果都不影响退出码、都不产生写调用。
  - 「下一步」话术（`_next_step`）：「章程过期」→ `章程是旧版：这句负责内容只在建 Bot 时写入一次，Orca 没有修改界面；要核对一致只能删除该 Bot 后重跑（会重新出卡并填入新句，会丢该 Bot 的聊天记录，建好后要重新关联项目）；忽略也不影响章程生效（章程本体在 SOUL.md 与岗位技能里，照常生效）`（更新器「要你动手」类别 1 在句前加 `<岗位名> Bot：`，两处共用这一句，不再嵌入新句全文）；「无法核对」且成因为 `tooLong` → `已建但章程无法完整核对：负责内容超过 120 字，Orca 的负责内容字段只保留前 120 字；这句只在建 Bot 时写入一次、没有修改界面，忽略不影响章程生效（章程本体在 SOUL.md 与岗位技能里，照常生效）`；成因为 `empty` → 既有「已建但未读到章程（specialty 为空），暂无法核对」不变。
- 不改阶段 1 构建与阶段 3 的出卡动作（`bot create --offer` 的调用与判定不变）；不加 git 写命令；不调用新的 orca 子命令。

### 4. `scripts/update.py`（新增）

**命令契约**：

```
python3 scripts/update.py [--root DIR] [--dry-run] [--agent <id>] [--json]
```

- `--root` 缺省脚本所在仓根。`--agent` 原样透传给安装器。`--json`：stdout 只输出一个 JSON 对象（见下）。`--dry-run`：只做阶段 0–4 并在阶段 4 末尾结束：不 `pull`、不调安装器、不动基线；打印首行与状态行（「远端领先 N 个提交，将拉取。」或「已是最新，未拉取。」；`--json` 时只输出 JSON），退出 0（前置或 `fetch` 失败退出 1）。
- **退出码**：`0` 跑完（含「已是最新」与「有要你动手的事项」）；`1` 失败（根目录不是 Mortise 检出、非 git 检出、detached HEAD、无上游、`fetch` 失败、`pull` 失败、分叉、安装器子进程超时、安装器退出 1、安装器输出无法解析、安装后清单不可读）；`2` 安装器退出 2（有岗位待出卡），照透。

**阶段（顺序固定，任一阶段失败即停止后续）**：

0. **定位**：`root = realpath(--root)`；`<root>/scripts/install.py` 不存在 → stderr「<root> 不是 Mortise 检出（缺少 scripts/install.py）」，退出 1。
1. **读旧基线**：`<root>/.install-state.json` 存在且能解析为含 `commit` / `roles` 的对象 → 记为 old；不存在 → old 为空；存在但损坏 → stderr 一行「基线文件损坏，按无基线处理」，old 为空。
2. **git 前置（只读）**：依次 `rev-parse HEAD`（失败 → stderr「非 git 检出，无法更新；手动处理代码后可运行 scripts/install.py」，退出 1）、`branch --show-current`（空 → 「detached HEAD，不在分支上，无法更新；开发检出请手动 git pull」，退出 1）、`rev-parse --abbrev-ref @{u}`（失败 → 「当前分支没有上游，无法更新」，退出 1）；随后 `status --porcelain` 记 `dirty`（非空即真，失败记为假）——`dirty` 供阶段 5 的提醒行与阶段 8 的首行后缀使用，无论走哪条路径都在这里取一次。
3. **fetch**：`git -C <root> fetch`；失败 → stderr 贴 git 原始输出与「拉取远端信息失败，已停下，未做任何改动」，退出 1。
4. **比对**：`behind = rev-list --count HEAD..@{u}`，`ahead = rev-list --count @{u}..HEAD`。
   - `behind > 0` 且 `ahead > 0` → stderr「本地与远端分叉（本地领先 {ahead}，落后 {behind}），无法快进更新；开发检出请手动处理」，退出 1。
   - `behind > 0` 且 `ahead == 0` → 进阶段 5。
   - `behind == 0` → 跳过阶段 5（`ahead > 0` 时报告里注明「本地领先远端 N 个提交（开发检出？），未拉取」）。
   - `--dry-run` 在此结束：打印首行与状态行（`--json` 时输出对象），退出 0。
5. **pull**：`dirty` 为真 → 先打一行「工作区有未提交改动，拉取若冲突会停下」（文本模式打到 stdout；`--json` 时不打，由 JSON 的 `dirty` 表达；不阻止）；执行 `git -C <root> pull --ff-only`；失败 → stderr 贴 git 原始输出与「拉取失败，已停下，未继续安装」，退出 1（不调安装器，基线未动）。
6. **调用安装器**：以子进程运行 `python3 <root>/scripts/install.py --root <root> [--agent <id>] --json`，捕获 stdout / stderr；超时上限由构建者定（不小于安装器自身构建超时 600s 加九次 orca 调用），超时 → stderr「安装器超过 Ns 未结束」，退出 1。安装器的 stderr 在任何退出码下原样转到 stderr。安装器 `--json` 模式自己只向 stdout 打一个 JSON 对象，但其构建阶段不捕获 `build.py` 的输出，「构建完成：…」等文案会先于 JSON 出现在 stdout——因此**取 stdout 最后一个非空行**做 `json.loads`（梳理师判断；不改安装器阶段 1 的透传行为）。退出码 1 → 打印 `error.message`（解析成功时；失败则打印 stdout 末 20 行），退出 1。退出码 0 或 2 但解析失败 → stderr 打印 stdout 末 20 行与「安装器输出无法解析」，退出 1。解析成功记为 `inst`。随后读取 `<root>/seats/orca/manifest.json`（安装器刚重建过，反映新代码）取每个岗位的 `name`（「要你动手」的章程条目不再嵌入新句全文，`purpose` 用不到）；读不到或非法 → stderr「安装后清单不可读」，退出 1。
7. **变更比对**：`new = rev-parse HEAD`（此时已拉取后的 HEAD；已是最新时等于旧 HEAD）。
   - old 为空或 `old.commit` 为 `null` → 报告注明「无基线：本次不列技能变更，下次更新起列出」，`skillChanges` 为空。
   - 否则对清单每个岗位 id 执行 `git -C <root> log --name-only --format= <old.commit>..<new> -- seats/orca/<id>/`，把输出中的路径 `seats/orca/<id>/.agents/skills/<技能名>/…` 映射为技能名集合（去重、按名排序）；其他路径忽略。`log` 命令失败（基线提交对象不存在等）→ stderr 一行「变更比对失败：<原因>，按无基线处理」，同上。
   - `addedRoles = 清单 id − old.roles`；`removedRoles = old.roles − 清单 id`，其岗位名取 old 基线里的 `name`（old 为空时 `addedRoles` 取 `inst.registered ∪ inst.offered ∪ inst.pendingOffers`，`removedRoles` 为空）。本次出卡 / 待出卡事项按安装器结果列，与 `addedRoles` 无关（卡片没点过的新岗位会再次出卡，不计入「新增」但仍在「要你动手」里）。
   - 非岗位包改动数：对 `<old.commit>..<new>` 全仓 `log --name-only --format=`，剔除 `seats/orca/<id>/` 前缀后**去重**的文件数 `other`（同一文件改多次算一个）；为 0 不打。
8. **报告**（stdout，中文；`--json` 时不打印，只输出 JSON）：

   ```
   Mortise 更新结果（/home/me/mortise，abc1234 → def5678，main）
   远端领先 12 个提交，已快进拉取。
   技能改动 2 个岗位包（已自动生效）；章程要改 1；新增 0；移除 0。
   统筹官     | 技能：orchestrating-plans、tracking-issues | 章程：无法核对（字段限 120 字）
   需求梳理师 | 技能：clarifying-requirements                 | 章程：要改
   其余 7 个岗位无改动
   另有 5 个非岗位包文件改动（脚本、文档等），无需操作。
   要你动手：
   1. 需求梳理师 Bot：章程是旧版：这句负责内容只在建 Bot 时写入一次，Orca 没有修改界面；要核对一致只能删除该 Bot 后重跑本命令（会重新出卡并填入新句，会丢该 Bot 的聊天记录，建好后要重新关联项目）；忽略也不影响章程生效（章程本体在 SOUL.md 与岗位技能里，照常生效）
   2. 旧位置登记（9 条，指向其他目录下的 Mortise，请手动移除）：
      /home/me/mortise/seats/orca/analyst
      …
   ```

   - **首行**：`Mortise 更新结果（<root>，<旧短哈希> → <新短哈希>，<分支>）`，箭头只在本次确实拉取时出现；未拉取（已是最新 / 本地领先）或无基线时写 `<root>，<新短哈希>，<分支>`；`dirty` 为真时在分支后加「，工作区有未提交改动」。`--dry-run` 只打首行与状态行。
   - **第二行**三选一：「远端领先 N 个提交，已快进拉取。」/「已是最新，未拉取。」/「本地领先远端 N 个提交（开发检出？），未拉取。」
   - **计数行**：「技能改动 K 个岗位包（已自动生效）；章程要改 C；新增 A；移除 R。」K 为 `skillChanges` 非空的岗位数，C 为 `inst.staleCharters` 数，A 为 `addedRoles` 数，R 为 `removedRoles` 数。无基线时在该行后加「无基线：本次不列技能变更，下次更新起列出。」
   - **逐岗位行**：只列有技能变更、章程要改、章程无法核对、新增或移除的岗位；格式 `<岗位名> | 技能：<技能名、技能名 或 无> | 章程：<要改 / 无法核对（字段限 120 字）/ 无法核对（未读到章程）/ 不变 / 新增 / 移除>`（两种「无法核对」按安装器 `unverifiableCharters` 的 `reason` 选：`tooLong` / `empty`；安装器 JSON 缺该键时按空数组）；全部无变化时打「所有岗位包无改动」，有变化的行之后打「其余 N 个岗位无改动」（N 为 0 不打）。
   - **「要你动手」**：按下列顺序逐条编号，不出现的类别不打。**编号单位**：类别 1–4 每个岗位一条，类别 5–6 各一条（路径缩进列在该条之下）；文本里一个编号对应 `todo` 里一个对象，条数相等：
     1. 章程过期（`inst.staleCharters`，按清单顺序）：`<岗位名> Bot：` + 安装器「章程过期」下一步话术全文（见详细设计 3），不再嵌入新句全文。章程无法核对的岗位**不进**「要你动手」（无需动手），只在逐岗位行显示
     2. 本次出卡（`inst.offered`）：`<岗位名>（新增）：点卡片上的 Create bot，再到 设置 → 技能 → 关联项目 只勾 <岗位id>`
     3. 待出卡（`inst.pendingOffers`）：`<岗位名>（新增）：在任一 Orca Bot 的聊天里让 Bot 运行：python3 <root>/scripts/update.py`
     4. 被移除的岗位（`removedRoles`，岗位名取 old 基线）：`被移除的岗位 <岗位名>：其 Bot 若还在，到 Orca 里手动处理`
     5. 旧位置登记（`inst.elsewhereRegistrations` 非空）：`旧位置登记（N 条，指向其他目录下的 Mortise，请手动移除）：` 后逐行缩进列路径
     6. 过期登记（`inst.staleRegistrations` 非空）：`过期登记（N 条，当前目录下已不存在的岗位，请手动移除）：` 后逐行缩进列路径
     没有任何事项时打「无要你动手的事项。」
9. **基线**：已由阶段 6 的安装器写成新 HEAD；更新器不再写。
10. **`--json`** 输出一个对象，至少含：`root`、`oldCommit`、`newCommit`、`branch`、`behind`、`ahead`、`pulled`（布尔）、`alreadyLatest`（布尔）、`localAhead`（布尔）、`dirty`（布尔）、`hadBaseline`（布尔）、`skillChanges`（`{<岗位id>: [技能名…]}`，只含有变更的岗位）、`otherChangedFiles`（整数）、`addedRoles`、`removedRoles`、`installExit`、`staleCharters`、`unverifiableCharters`（原样透传安装器）、`offered`、`pendingOffers`、`registered`、`elsewhereRegistrations`、`staleRegistrations`、`todo`（对象数组，与文本报告「要你动手」逐条对应、条数相等；每项 `{"kind": "charter" | "offer" | "pendingOffer" | "removedRole" | "elsewhereRegistrations" | "staleRegistrations", "text": "<该条全文，不含编号>", "roleId": "<岗位id 或 null>", "paths": ["…"] | null}`）、`error`（`null` 或含 `stage`、`message` 的对象）。`--dry-run` 时只含到 `hadBaseline` 为止的字段与 `error`。失败时也输出（`error` 非空，退出码不变）。

**实现约束**：

- 子进程一律 `encoding="utf-8"`、参数以列表传递（不经 shell）。
- 不读写 `~/.orca/` 下任何路径；不直接调用 `orca`（全部经安装器）；不 `import` 安装器的内部函数。
- 除约束 4 列出的 git 命令外不运行其他 git 命令；`fetch` / `pull` 的 stdout/stderr 在失败时原样进 stderr，成功时丢弃（报告自己说）。

### 5. `README.md`（修改）

- **「在 Orca 里安装」①**：括注改为「安装目录固定为 `~/mortise`」；提示词正文一字不改（已是 `~/mortise`，含 `git clone https://github.com/z20251130/mortise.git` 与「拉取失败就把 git 的输出发给我并停下」）。
- **「备选：手动安装」**：开头「`<Mortise 目录>` 都指…换成真实路径」一句改为「目录固定为 `~/mortise`」；第 1 步「把本仓库拉到 `~/mortise`」；第 2 步命令改为 `orca repo add --path ~/mortise/seats/orca/<岗位id> --kind folder`。
- **「在 Orca 里安装」③ 建 Bot**：负责内容表之后那句「以后要改这句话，在 Bot 的设置里改章程，或者直接告诉它。」改为「这句话只在建 Bot 时填一次，Orca 没有事后修改它的界面；以后负责内容表里的话改了，按下面「更新」跑一条命令，照它列的「要你动手」处理。」；提示词与表格不动。
- **「更新」节**改写为一段（要素不得缺）：让任一 Orca Bot 跑 `python3 ~/mortise/scripts/update.py`；把它打印的「Mortise 更新结果」原样转给你，一行都不要省；它会检查远端、有更新才拉取（只快进，拉不动就停下并把 git 的输出发给你）、重建并登记新岗位、出卡，最后列出哪些岗位包的技能有更新（已自动生效）、哪些要你动手——章程是旧版的 Bot（这句负责内容只在建 Bot 时填一次、没有修改界面；要核对一致只能删除该 Bot 后重跑，会丢它的聊天记录；忽略也不影响章程生效）、新增岗位的建卡与关联项目、指向别处的旧登记；**如果这次更新改了负责内容表里的话**，照「要你动手」的提示处理；提示找不到文件就先按上面「在 Orca 里安装」装一次。
- **「本地台账看板」**：两处 `<Mortise 目录>` 改为 `~/mortise`。
- 「日常使用」「一席一角」「维护与开发」不动。

### 6. `AGENTS.md`（修改）

- 「目录速览」加 `scripts/update.py`（更新器：fetch → ff-only pull → 调安装器 → 比对基线 → 报告）与 `.install-state.json`（`[运行时]` 安装基线，git 忽略）。
- 「Bot 的章程不由本仓生成模板文件」一条末尾补一句：更新入口是 `scripts/update.py`，其 README 要素同由 `tests/test_readme.py` 锚点守护。
- 「不修改本仓以外的任何文件」一条补充：更新器只在本仓检出内执行 `git fetch` 与 `git pull --ff-only`，失败即停并把 git 输出贴给用户。
- 「修改与验证流程」「七条内容红线」「测试卫生」不动。

### 7. `.gitignore`（修改）

- 追加一行 `/.install-state.json`。

### 8. 测试同步

- **`tests/test_readme.py`**：
  - `test_readme_install_section_is_complete` 必含新增 `scripts/update.py`、`Mortise 更新结果`、`orca repo add --path ~/mortise/seats/orca/<岗位id> --kind folder`（替换原 `<Mortise 目录>` 版锚点）、`安装目录固定为`、`只在建 Bot 时填一次`（本轮修订）；禁词新增 `~/.mortise`、`想装到别处`、`<Mortise 目录>`、`设置里改`（本轮修订）；其余锚点与禁词不变。
  - `test_agents_md_describes_the_seat_product` 必含新增 `scripts/update.py`、`.install-state.json`。
- **`tests/test_install.py`**（git 桩增加 `rev-parse HEAD` 分支，返回预置完整哈希）新增用例：
  - 成功运行（任一现有成功场景）后 `<root>/.install-state.json` 存在，四字段齐全，`commit` 等于桩的完整哈希，`roles` 为 `[{id, name}]` 且顺序同清单，`root` 等于 realpath；`--json` 含 `stateWritten: true`。
  - `--dry-run`：基线文件不存在，`stateWritten: false`。
  - 阶段 0 失败（`repo list` 失败）：基线不存在。
  - 基线写入失败（根目录只读或该路径被目录占用）：stderr 含「基线未记录」，退出码与不失败时相同。
  - git 桩失败：基线 `commit` 为 `null`，仍写出，不算失败。
  - 旧位置登记：`repo list` 含 `/elsewhere/mortise/seats/orca/analyst` → 汇总末尾出现「旧位置登记」段并列出该路径，`--json` 的 `elsewhereRegistrations` 含它，无写调用。
  - 不误报：`repo list` 含 `/elsewhere/analyst`（父目录不是 `seats/orca`）或 `/elsewhere/seats/orca/not-a-seat`（不在清单）→ 不列入。
  - 现有过期登记用例（当前根下 `old-seat`）行为不变，两条规则可同时命中。
  - 章程核对（本轮修订；夹具给某一岗位一条 ≥121 码点的长负责内容，既有「章程过期与无法核对」用例改写）：
    - 长章程岗位的 `specialty` 恰为该负责内容的前 120 码点 → 「已建」，不进 `staleCharters` / `unverifiableCharters`。
    - 长章程岗位的 `specialty` 为其他文本（如带「…」的 84 字显示截断文）→ 「已建·章程无法核对」，「下一步」含「无法完整核对」「前 120 字」「忽略不影响章程生效」，不含「章程是旧版」「设置里」；`unverifiableCharters` 含 `{id, reason: tooLong}`，`staleCharters` 不含它。
    - 短章程（≤ 120）岗位 `specialty` 不同 → 「已建·章程过期」，「下一步」为新话术（含「只在建 Bot 时写入一次」「删除该 Bot 后重跑」「忽略也不影响章程生效」），不含「设置里」与该岗位 purpose 全文；`staleCharters` 含它。
    - `specialty` 为空 → 既有「未读到章程」话术不变，`unverifiableCharters` 含 `{id, reason: empty}`。
    - 归一化：短章程岗位 `specialty` 带首尾空白、连续空格或 U+3000 → 按应用规则归一化后相等即「已建」。
    - 以上均无写调用、退出码不变。
- **新增 `tests/test_update.py`**：**不得调用真实 `orca` 与 `git`**，沿用 `test_install.py` 的桩方式（`ORCA_CLI_COMMAND` 指向桩、`PATH` 前置 git 桩、假 `scripts/build.py` 物化清单）；git 桩按参数回复 `rev-parse HEAD` / `branch --show-current` / `rev-parse --abbrev-ref @{u}` / `fetch` / `rev-list --count …` / `status --porcelain` / `pull --ff-only` / `log --name-only …` 并记录每次调用；更新器以子进程运行、环境洗净。至少覆盖：
  - 已是最新（behind 0、ahead 0）：无 `pull` 调用；安装器被调用（其日志）；报告含「已是最新」；退出 0；基线 `commit` 为 HEAD。
  - 落后并成功拉取（behind 3）：`pull --ff-only` 恰一次且带 `--ff-only`；首行含「<旧短哈希> → <新短哈希>」；逐岗位行列出桩 `log` 返回的技能名；「要你动手」按安装器 JSON 组织；退出 0；基线更新为新 HEAD。
  - 本地领先远端（ahead 2、behind 0）：无 `pull`；报告含「本地领先远端」；安装器被调用；退出 0。
  - 分叉（ahead 1、behind 1）：无 `pull`、不调安装器；stderr 含「分叉」；退出 1；基线不变。
  - `fetch` 失败：stderr 含桩输出与「已停下」；不调安装器；退出 1。
  - `pull` 失败：同上；退出 1；基线不变。
  - 工作区脏且 `pull` 成功：`pull` 前有「工作区有未提交改动」行；首行含该短语；退出 0。
  - 无基线文件：报告含「无基线」；安装器写出新基线；退出 0。
  - 基线损坏（非 JSON）：stderr 含「基线文件损坏」；按无基线处理；退出 0。
  - `log` 命令失败（桩返回非零）：stderr 含「变更比对失败」；报告按无基线处理；退出 0。
  - 非 git 检出（`rev-parse HEAD` 失败）：退出 1；stderr 含「非 git 检出」；无 `fetch`。
  - detached HEAD：退出 1；stderr 含「detached HEAD」；无 `fetch`。
  - 无上游：退出 1；stderr 含「上游」；无 `fetch`。
  - 安装器退出 1：stderr 含安装器 stderr 与 `error.message`；退出 1；`--json` 的 `error` 非空。
  - 安装器退出 2（待出卡）：「要你动手」含「在任一 Orca Bot 的聊天里让 Bot 运行：python3 <root>/scripts/update.py」；退出 2。
  - `--dry-run` 且落后：无 `pull`、不调安装器、基线不变；stdout 含「将拉取」；退出 0。
  - `--dry-run` 且已最新：不调安装器；stdout 含「已是最新」；退出 0。
  - `--json`：stdout 恰一个 JSON 对象，§4 第 10 条字段齐全；`todo` 条数与文本报告「要你动手」的编号条数一致，各 `kind` 取值合法。
  - `--json` 且工作区脏且落后：stdout 仍恰一个 JSON 对象、`dirty: true`，不含「工作区有未提交改动」文本行。
  - 安装器 stdout 前有非 JSON 行（桩 build 输出「构建完成…」）时仍正确解析；安装器退出 0 但 stdout 无 JSON 行 → stderr 含「安装器输出无法解析」，退出 1。
  - 安装器子进程超时（桩安装器睡眠）：stderr 含「未结束」，退出 1。
  - `--agent codex`：安装器收到的参数含 `--agent codex`。
  - `--root` 指向临时检出且 cwd 在别处：按 `--root` 操作（日志中的路径）。
  - 新增岗位（`inst.offered` 含 `ux-designer`）：「要你动手」含「点卡片上的 Create bot」与「只勾 ux-designer」。
  - 移除岗位（old.roles 多出 `legacy-seat`）：计数行「移除 1」，「要你动手」含「被移除的岗位」。
  - 旧位置登记（`inst.elsewhereRegistrations` 非空）：「要你动手」含「旧位置登记」与路径。
  - 过期登记（`inst.staleRegistrations` 非空）：「要你动手」含「过期登记」与路径。
  - 章程过期（`inst.staleCharters` 含某岗位）：「要你动手」含「章程是旧版」「只在建 Bot 时写入一次」「删除该 Bot 后重跑」「忽略也不影响章程生效」，不含该岗位 purpose 全文与「设置里」。
  - 章程无法核对（`inst.unverifiableCharters` 含 `{"id": "coordinator", "reason": "tooLong"}`）：逐岗位行为「统筹官 | 技能：… | 章程：无法核对（字段限 120 字）」；「要你动手」无该岗位条目；计数行「章程要改」不计它；`reason` 为 `empty` 时显示「无法核对（未读到章程）」；`--json` 原样透传 `unverifiableCharters`。
  - 无任何事项：报告含「无要你动手的事项」；退出 0。
  - 非岗位包改动（全仓 `log` 返回 `scripts/x.py`、`README.md`）：报告含「另有 2 个非岗位包文件改动」；为 0 时无此行。
  - `--root` 指向无 `scripts/install.py` 的目录：退出 1；stderr 含「不是 Mortise 检出」。
- `tests/_shared.py`、`test_isolation_and_harnesses.py`、`test_skill_wording.py`、`test_build.py`、`run-all.sh` 不改（`unittest discover` 自动纳入新文件）。

## 留给构建者的部分

1. `update.py` 的内部函数划分与命名、git 桩的具体实现、安装器子进程超时值。
2. 报告的表格对齐与精确措辞（须含本文点名的要素与短语）。
3. README 各处说明文字的润色（要素不变）。
4. 测试方法名与组织方式。
5. 应用截断规则 `app120` 的 Python 写法（`re` + `unicodedata`，零依赖）与 `unverifiable_charters` 的内部表示。

## 验收判据

1. **零漂移与全绿**：`bash tests/run-all.sh` 退出 0，stdout 含 `ALL GREEN`；`git diff --stat` 中不出现 `seats/orca/<岗位id>/` 下任何改动。
2. **README 守卫**：`python3 -m unittest discover -s tests -p "test_readme.py" -v` 全过（与 `tests/run-all.sh` 同款 discover 形态；`tests/` 无 `__init__.py`，不能写成 `tests.test_readme`）；`grep -n '~/.mortise' README.md` 无输出；`grep -c 'scripts/update.py' README.md` ≥ 1。
3. **基线不污染**：在临时克隆里 `python3 scripts/build.py && python3 scripts/install.py --dry-run` 后无 `.install-state.json`（`--dry-run` 不向 Orca 登记，临时路径不会残留）；基线的实际写入在验收 5 里于 `~/mortise` 验证——不拿临时路径真跑安装器，免得在 Orca 里登记 9 条临时项目。
4. **旧登记识别**：在本机（Orca 里仍有指向桌面旧检出 `seats/orca/` 下 9 条岗位包登记）对 `~/mortise` 运行安装器，汇总末尾列出 9 条「旧位置登记」；桌面检出的仓根路径不以 `seats/orca` 为父，不列入。
5. **更新器（业主本机，迁移后做）**：`python3 ~/mortise/scripts/update.py` 在已是最新时打印「已是最新，未拉取」、退出 0；远端有新提交时打印「Mortise 更新结果」，首行含「→」与两个短哈希，逐岗位行里统筹官为「章程：无法核对（字段限 120 字）」（其负责内容 190 码点，现存 specialty 是带「…」的 84 字显示截断文），其余 8 个短章程岗位不出现「章程：要改」或「无法核对」，「要你动手」列出旧位置登记、不含「章程是旧版」，全文不含「设置里」；`orca repo list --json` 条目数除新增岗位外不变；`~/mortise/.install-state.json` 存在、`commit` 等于 `git -C ~/mortise rev-parse HEAD`、`git status --porcelain` 不显示它。
6. **提示词闭环**：在未安装的机器（或先把 `~/mortise` 改名）上从 README 复制首装提示词发给任一 Bot → Bot 克隆到 `~/mortise`、跑安装器、转告「Mortise 安装结果」表；再发一次同一提示词 → `ls -d ~/mortise` 唯一、`orca repo list` 条目不变、无第二份检出。
7. **变更比对正确性**：手工把 `.install-state.json` 的 `commit` 改成上游任一旧提交后运行更新器，逐岗位行列出的技能名与 `git log --name-only <旧>..HEAD -- seats/orca/<岗位id>/` 的结果一致。
8. **失败路径**：断网后运行 `python3 ~/mortise/scripts/update.py` → stderr 含 git 输出与「已停下」，退出 1，`git reflog` 无新记录，基线文件内容不变。
9. **章程核对真机（本轮修订）**：`python3 ~/mortise/scripts/install.py --dry-run` 的「Mortise 安装结果」表里，统筹官一行 Bot 列为「已建·章程无法核对」、「下一步」含「无法完整核对」与「前 120 字」且不含「章程是旧版」；其余 8 行为「已建」、下一步为「—」；全文不含「设置里把第一段改成」；`--json` 的 `staleCharters` 为空、`unverifiableCharters` 恰为统筹官一项且 `reason` 为 `tooLong`。

## 定稿核对单

### 1. 走查（角色 × 正常 / 失败 / 极端路径）

| 角色 / 使用者 | 正常路径 | 失败 / 异常路径 | 极端值路径 | 核查结论 |
| --- | --- | --- | --- | --- |
| 新用户（发首装提示词） | 复制提示词 → 发给任一 Bot → 克隆到 `~/mortise` → 安装器 → 出卡 → 点卡 → 手动关联 | 无 git / python3 → Bot 转告 stderr；clone 失败 → Bot 转告并停下 | `~/mortise` 已存在 → 走 `git pull` 分支，不产生第二份检出 | 有答案 |
| 已安装用户（让 Bot 跑 `update.py`） | fetch → 落后则 ff-only pull → 安装器 → 报告 → 按「要你动手」处理 | fetch / pull 失败 → 贴输出停下，退出 1，基线不动；安装器退出 1 → 转告 | 已是最新；本地领先（开发检出）；分叉；detached；无上游；非 git；工作区脏；无基线；基线损坏；章程核对三态（一致 / 过期 / 无法核对，按应用截断规则，见方案 9） | 有答案 |
| 装在别处的用户（检出不在 `~/mortise`，如开发检出） | 发新提示词 → 克隆到 `~/mortise` → 安装器列出旧位置登记 → 手动移除旧登记、重新关联 | 忽略提示 → 两套登记并存，但结果表已提示（反目标 5 的边界） | 旧登记父目录不是 `seats/orca`（如仓根）→ 不列入旧位置登记（验收 4 点明） | 有答案 |
| 维护者（开发检出在 `~/mortise`） | 本地领先 → 不拉取 → 安装器重建登记 → 报告 | 分叉 → 退出 1 并说明；pull 冲突（生成的 `seats/` 脏）→ 停下 | `--root` 指向别处的临时检出 → 按该检出操作 | 有答案 |
| 被移除岗位的 Bot 持有者 | 报告列「被移除的岗位」，登记进「过期登记」 | — | 基线缺失时无法报移除（无基线注明） | 有答案 |
| 构建者 / 架构师 | 按 §详细设计 实现与切任务 | — | — | 有答案 |

### 2. 对照（目标 / 非目标 / 反目标 × 正文）

- 目标 1 → 详细设计 1、5、7（README、.gitignore）；目标 2 → 详细设计 4；目标 3 → 详细设计 2、3、4 第 7 条；目标 4 → 详细设计 3 阶段 3 核对规则与话术、详细设计 4 第 8 条「要你动手」六类；目标 5 → 详细设计 3 阶段 2；目标 6 → 详细设计 8 与验收 1–2。
- 非目标逐条核对：正文未出现自定义目录参数、自动化、改章程、自动移除登记、自动迁移、写 `~/.orca/`、新 orca 子命令、安装器 git 写、非 git 更新、第三方依赖、Windows 脚本、`src/` 改动。
- 反目标逐条核对：反目标 1 ↔ 安装器阶段 2「已在集合则跳过」+ 更新器不建 Bot；反目标 2 ↔ 阶段 3、5 失败即停 + 验收 8；反目标 3 ↔ `.gitignore` + 写入位置固定在 `<root>` + 验收 3、5；反目标 4 ↔ 「要你动手」六类顺序 + 测试逐类用例；反目标 5 ↔ 阶段 2 旧位置登记 + 验收 6；反目标 6 ↔ README 禁词 + 验收 2；反目标 7 ↔ 约束 7 + 验收 1；反目标 8 ↔ 方案 9 + 详细设计 3、4、5 话术 + 测试断言不含「设置里」+ 验收 5、9。

### 3. 边界（逐项功能：输入、格式、长度、必填选填、数量上限、非法处理）

| 功能项 | 输入与格式 | 长度 / 数量 | 必填 / 选填 | 超出或非法处理 |
| --- | --- | --- | --- | --- |
| `update.py --root` | 目录路径 | — | 选填，缺省脚本所在仓根 | 无 `scripts/install.py` → 退出 1 |
| `update.py --dry-run` / `--json` | 开关 | — | 选填 | — |
| `update.py --agent` | agent id | — | 选填 | 非法 id → 安装器 `bot create` 失败 → 退出 1 |
| git 前置 | `rev-parse HEAD` / `branch --show-current` / `rev-parse --abbrev-ref @{u}` | — | 必须全部成功 | 分别退出 1 并点名原因 |
| `fetch` / `pull --ff-only` | 无参数 | — | 必须成功 | 贴 git 输出，退出 1，不调安装器，基线不动 |
| behind / ahead | 非负整数 | — | — | 分叉 → 退出 1；behind 0 → 不拉取 |
| 安装器 stdout 解析 | 取最后一个非空行做 `json.loads` | — | — | 退出 0/2 但解析失败 → stderr 末 20 行，退出 1 |
| 安装器子进程超时 | 秒 | ≥ 600 + 9×120 | — | 超时 → 退出 1 |
| 安装后清单 | `seats/orca/manifest.json` | 9 项 | 安装器退出 0/2 后必读 | 不可读 → 退出 1 |
| `.install-state.json` | UTF-8 JSON，四字段 | `commit` 40 位或 `null` | 安装器写、更新器读 | 缺失 → 无基线；损坏 → stderr 提示，按无基线；写失败 → stderr 提示，不算失败 |
| 技能变更比对 | `log --name-only <旧>..<新> -- seats/orca/<id>/` | 每岗位一次 | 需有基线 | `log` 失败 → 按无基线 |
| 旧位置登记 | `repo list` realpath 集合 | 不限 | — | 只提示；父目录非 `/seats/orca` 或 id 不在清单 → 不列入 |
| 章程核对 | `bot list` 的 `specialty` 与清单 `purpose`，各按应用截断规则 `app120` 归一化并截到 120 码点 | 120 码点上限 | `specialty` 可缺 | 相等 → 已建；不等且 `purpose` 归一化后 > 120 码点 → 已建·章程无法核对（tooLong）；不等且 ≤ 120 → 已建·章程过期；缺失或空 → 已建·章程无法核对（empty）；均不影响退出码 |
| 「要你动手」 | 六类事项 | 不限，按类排序 | — | 无事项 → 「无要你动手的事项。」 |
| 退出码 | 0 / 1 / 2 | — | — | 见命令契约 |
| README 提示词 | 纯文本代码块；四条指令 | — | 要素全部必含 | 缺要素 → `test_readme` 锚点失败；含禁词 → 失败 |
