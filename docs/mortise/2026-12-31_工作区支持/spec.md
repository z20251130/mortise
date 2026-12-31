# Mortise 工作区支持设计规格

## 意图与缘由

Mortise 派活只有一份检出：统筹官、开发、审查、入库全在目标仓库主目录里，几个需求同时做就互相踩。业主要求**工作区（＝git worktree）**：开新需求时统筹官先问用户在哪里工作，选定后整条需求（文档＋代码）都在那里发生，交付合并后顺手清理。做法贴着现有流程：问询挂在接单建档，建、删 worktree 的脚本与编排脚本并列，清理挂在既有收尾菜单；不新增技能、不改章程、不动安装器与更新器。

用语：**工作区**＝git worktree（技能文档里写英文 worktree）；**主目录**＝仓库的主工作树；`.mortise/workspace/<计划名>/` 改称**计划草稿夹**。

## 目标、非目标与反目标

### 目标

1. **接单先问在哪儿做**：目标仓是 git 仓时，统筹官接新需求的第一动作是问三选一——主目录直接做 / 新开一个 worktree / 用一个指定的已有目录或分支——得到答复后才建档；非 git 仓不问，照旧。修订轮开场同样问。
2. **整条需求住进 worktree**：选 2 或 3 后，建档、spec、计划、开发、审查、入库都在该目录；统筹官的编排、记账脚本以它为 `-C` 目标，交接给其他岗位的路径是它下面的绝对路径。
3. **交付清理**：沿用现有收尾三选一——本地合并后移除 worktree 并删已合并分支；PR 合并后同样清理；「保持原样」连 worktree 一起保留；业主明确丢弃时强制移除并强制删分支。
4. **红线 4 改写**为「worktree 只归统筹官」：建、删、检出 worktree 的规则与命令只在统筹官岗位包；其余 8 个岗位包不提 worktree；任何岗位都不得出现宿主专有的 worktree 工具词与隐藏目录 `.worktrees`。
5. 测试同步；`bash tests/run-all.sh` 全绿、`python3 scripts/build.py --check` 零漂移；章程不改，已安装用户更新后无需「要你动手」。

### 非目标

- 不做「默认一律开 worktree」（业主要的是「询问」）；不做「进开发才问」。
- 不绑定 Orca：技能与脚本只用 git；不调 `orca worktree create`、不改 Orca 设置。
- 不改卡片 schema、`docs/mortise/` 目录约定、计划草稿夹的路径与脚本名；不改 8 个非统筹官岗位包；不改安装器与更新器。
- 不处理非 git 仓的隔离，不处理子模块、LFS；不把主目录的未提交改动带进 worktree。
- 不引入第三方依赖，不提供 Windows 脚本。

### 反目标

即使脚本跑通，出现以下任一情形仍视为失败：

1. git 仓，统筹官没问就在主目录开工，或没问就自作主张开了 worktree。
2. 未经业主经第 3 项点名，覆盖、复用或删除了不是本需求建立的目录或分支；缺省名撞上旧的不是新开而是接上旧的。
3. 清理删掉了未合并的分支，或移除了还有未提交改动的 worktree，而业主没说丢弃。
4. 8 个非统筹官岗位包出现 worktree 字样；任何岗位包出现 `EnterWorktree`、`WorktreeCreate`、`using-git-worktrees`、`.worktrees`。
5. 为了让新测试过而放松其余六条红线、平台词守卫或会话路由词守卫。
6. 需求在 worktree 里时统筹官把脚本跑在主目录上，卡片、计划或审查包写错位置。
7. 章程要改写，或已安装用户更新后要删 Bot 重建。

## 方案

1. **整体路线：接单时问，整条需求住进 worktree（业主选定）。** 否决「进开发才问、只代码进 worktree」：文档与代码分两处提交，问的时机也比业主要求的晚；否决「不问默认一律开」：违背「询问」的要求。
2. **先问后建档。** `init` 建的是未跟踪文件，worktree 从提交分出带不上；先建 worktree 再在里面建档，卡片与 spec 从第一笔起就在分支上。
3. **落点与命名**：目录 `<主目录的父目录>/<仓库名>-worktrees/<需求夹名>`（可见目录，业主否决过隐藏目录），分支 `req/<需求夹名>`，从主目录当前提交分出；问的时候把目录、分支、起点三个实际值亮给业主。否决仓库内 `.worktrees/`（隐藏、在红线词表）、`~/orca/workspaces/`（Orca 自管目录，绑宿主）、用需求 ID 命名（ID 在建档时才生成，顺序反了）。
4. **撞名自动加后缀**：缺省分支或目录已被上一轮留下（或被不相干目录占着）时，脚本自动改用 `-2`、`-3`，沿 `plan-workspace` 处理同名计划的做法——选 2 永远是新开，旧的一个字不碰；显式给的目录或分支才精确接上或复用。需求夹改名不回头改 worktree 目录与分支名。
5. **脚本与归属**：新增 `orchestrating-plans/scripts/worktree-open` 与 `worktree-close`，与 `plan-workspace` 同款 `-C DIR`、只用 git 与 python3 标准库（不绑宿主）。问询与建档顺序写进 `tracking-requirements` 建档节；脚本契约进 `orchestrating-plans` 速查表，生命周期与失败处置写成它的 `references/worktrees.md`；清理写进 `finishing-a-development-branch` 的四个出口。否决新建技能（多一份开场负担）；否决放进 `tracking-requirements/scripts/`（收尾在编排侧）。`requirement-track` 加可选首参 `-C DIR`，`init` 与按 ID 定位才能指向 worktree。
6. **红线 4 拆两层**：R4「零宿主 worktree 工具词」全树禁 `using-git-worktrees`、`EnterWorktree`、`WorktreeCreate`、`.worktrees`；R4b「零 worktree 规则」仅 8 个非统筹官岗位包禁 `worktree`、`Worktree`（与 R6 同款 `only_roles`）。`tests/_shared.py` 删去 worktree 三组净化片段。AGENTS.md 第 4 条改为：「worktree 只归统筹官：建、删、检出 worktree 的规则与命令只出现在统筹官岗位包；其余 8 个岗位包不提 worktree；任何岗位都不得出现宿主专有的 worktree 工具词或隐藏目录 `.worktrees`。」否决整条删除 R4（8 个岗位包仍不该自己开 worktree）。
7. **「工作区」一词**：技能文档一律写英文 worktree；`.mortise/workspace/<计划名>/` 改叫「计划草稿夹」（只改叫法，路径、脚本不变），免得同一个技能里两个「工作区」打架。`update.py` 结果里的「工作区有未提交改动」指 git 工作目录，不改。
8. **Orca 侧边栏**：只在 README 说一句——Orca 只显示它自己建的 worktree，要让 Mortise 建的也显示，把该项目的外部 worktree 可见性设为显示一次即可（`orca repo set --repo <项目> --external-worktree-visibility show`）。否决脚本调 `orca worktree create` 或替业主改设置。
9. **台账看板与并行**：看板按启动目录解析，需求在 worktree 里时从那个目录启动才看得到它的卡（业主已接受）；两个需求各开各的 worktree，若同改 `docs/mortise/issues.md`，合并冲突由现有收尾菜单暴露并停下。统筹官丢了上下文时按 `req/<需求夹名>` 前缀在 `git worktree list` 里找回（编号最大的是最新一轮）。

## 契约

`bash <本技能目录>/scripts/worktree-open [-C DIR] <需求夹名> [--path <目录>] [--branch <分支>] [--base <起点>] [--dry-run]`；`bash <本技能目录>/scripts/worktree-close [-C DIR] <worktree 目录> [--delete-branch] [--force]`。

- **worktree-open 语义**：显式给的 `--path` / `--branch` 精确匹配——存在就复用 / 接上（接上时打 `ahead`、`behind`），不存在就新建；没给的用缺省值，撞名自动加后缀。`--path` 指向主工作树 → 不建、提示等同选 1；在仓库内（主工作树除外）→ 拒绝；已存在但不是本仓 worktree → 拒绝；复用的 worktree 与同时给的 `--branch` 不一致 → 拒绝。`--dry-run` 做全部解析与校验、不建。
- **worktree-close 语义**：只移除本仓的非主 worktree；`--force` 才动有未提交改动的；`--delete-branch` 用 `-d`（`--force` 时 `-D`），未合并则保留分支并报出。
- **退出码**（两脚本一致）：0 成功；2 参数错、非 git 仓、夹名或分支名非法、目录在仓库内、目标不是本仓 worktree 或是主工作树；3 被 git 拒绝（分支已在别处检出、起点解析失败、空仓、有未提交改动、分支未合并等），stderr 贴 git 原始输出。失败不留半成品。
- **输出**（stdout，每行 `键<TAB>值`）：open 打 `worktree`、`branch`、`base`（接已有分支时加 `ahead`、`behind`；`--dry-run` 多一行 `dry-run<TAB>1`）；close 打 `closed` 与 `branch-deleted` / `branch-kept` / `branch-none` 之一。
- 夹名校验与 `requirement-track init` 同款；脚本只用 git、bash 内建与 python3 标准库（日历校验同 `requirement-track`）。

## 各处改动

- **`tracking-requirements/SKILL.md`** 建档节前加「先问在哪儿做」：git 仓才问；目录、分支、起点取 `worktree-open --dry-run` 的输出亮给业主；选 2 跑去掉 `--dry-run` 的同一命令，选 3 按业主给的加 `--path` / `--branch`，非零就把 stderr 转告业主重试；建好后本需求的建档与之后所有脚本一律带 `-C <worktree 目录>`，交接单里的需求夹路径是 worktree 下的绝对路径；修订轮开场同样问，原 worktree 仍在时第 3 项直接列它。
- **`orchestrating-plans`**：准备节加「工作目录」一条（所有脚本带 `-C <worktree 目录>`，交接路径是它下面的绝对路径）；「工作区」改「计划草稿夹」（`SKILL.md` 5 处、`final-review.md` 2 处、`resuming.md` 1 处）；速查表加两行；新增 `references/worktrees.md`（生命周期、两脚本用法与退出码、撞名后缀、失败处置、恢复方法、只用 git 不绑 Orca、并行各开各的；正文不含 R4 词表的字面）。
- **`finishing-a-development-branch/SKILL.md`**：先看在不在 worktree 里（`git rev-parse --show-toplevel` 与 `git worktree list` 第一条不同）；在 worktree 里时合并命令在主目录执行，四个出口各加清理——本地合并后 `worktree-close … --delete-branch` 代替 `git branch -d`；PR 合并后同样；「保持原样」连 worktree 一起保留并报出目录；业主明确丢弃时 `worktree-close … --force --delete-branch` 代替 `branch -D`。
- **`requirement-track`**：加可选首参 `-C DIR`（先 `cd DIR` 再解析，目录不存在退出 1）。
- **`README.md`**：「日常使用」加两句（接新需求先问在哪儿做、目录与分支约定、交付后自动清理；Orca 侧边栏可见性一句话）；「本地台账看板」加一句（需求在 worktree 里时从那个目录启动看板）。
- **`AGENTS.md`**：七条红线第 4 条改为方案 6 的文本。
- **测试同步**（要点）：`_shared.py` 删 worktree 三片段；`test_isolation_and_harnesses.py` R4 拆两组；`test_planning_and_coord_skills.py` 的收尾测试改为断言含 `worktree-close`，新增「建档先问再建档」「三个统筹技能不含「工作区」、含计划草稿夹与两脚本」两测试，`ORCH_REFS` 加 `worktrees`；`test_skill_wording.py` 加两脚本的占位路径断言；`test_orchestration_scripts.sh` 加两脚本场景（新建、dry-run、复用、接上、撞名后缀、仓库内拒绝、主树等同选 1、删除、脏拒绝、未合并保留、游离、`--force`）；`test_ledgers_and_board.py` 加 `-C` 用例；`test_readme.py` 必含加 `worktree` 与可见性两句的锚点。

## 留给构建者的部分

1. 问询措辞与建档节的行文（要素：三选一、目录/分支/起点实际值、问完再建档）。
2. 两个脚本的内部结构、参数解析细节与注释；`references/worktrees.md` 的行文。
3. README 新增句子的措辞。
4. 测试方法名、场景编号与断言的具体写法。
5. `requirement-track` 用法说明里 `-C` 的措辞。

## 验收判据

1. **全绿**：`bash tests/run-all.sh` 退出 0 且 stdout 含 `ALL GREEN`；`git diff --stat -- seats/orca/` 只出现 `seats/orca/coordinator/` 下的改动。
2. **红线重扫**：`grep -rlE 'worktree|Worktree' seats/orca --exclude-dir=coordinator` 与 `grep -rlE 'EnterWorktree|WorktreeCreate|using-git-worktrees|\.worktrees' src seats` 均无输出。
3. **建档先问**：统筹官岗位包的 `tracking-requirements/SKILL.md` 在「建档——新需求开场的第一动作」之前写有先问三选一与 `worktree-open --dry-run`。
4. **脚本真机（临时 git 仓）**：`worktree-open -C <仓根> 2099-01-01_试做 --dry-run` 不建目录；去掉 `--dry-run` 后目录在 `<父>/<仓库名>-worktrees/2099-01-01_试做`、分支 `req/2099-01-01_试做`；`requirement-track -C <该目录> init 2099-01-01_试做` 成功且主目录无该夹；提交一笔后回主目录合并，`worktree-close -C <主目录> <目录> --delete-branch` 后目录与分支都消失。
5. **拒绝与撞名**：已存在且非 worktree 的目录 → 3 且未动；分支已在别处检出 → 3；脏 worktree 不加 `--force` → 3；未合并分支 `--delete-branch` → 3 且分支仍在；缺省分支已存在时再跑一次 → 新建的是 `-2`，旧的未动。
6. **看板口径**：需求在 worktree 里时，主目录启动的看板不含该卡，从 worktree 目录启动的含。
7. **README 守卫**：`python3 -m unittest discover -s tests -p "test_readme.py" -v` 全过。
8. **真机（可选）**：更新后的统筹官接下一个真实需求时第一句就是三选一；对 mortise 项目设外部 worktree 可见性为显示后，Mortise 建的 worktree 出现在 `orca worktree ps`。

## 定稿核对单

### 1. 走查

| 角色 | 正常 | 失败 / 极端 | 结论 |
| --- | --- | --- | --- |
| 业主（git 仓） | 被问三选一 → 建档 → … → 收尾清理 | 脚本非零 → 转告重试；选 3 给了别仓目录 → 3；改名不回改分支；并行两个需求 → 两个 worktree | 有答案 |
| 业主（非 git 仓） | 不问，照旧 | — | 有答案 |
| 统筹官 | 编排、记账脚本带 `-C <worktree>`；收尾合并与清理带 `-C <主目录>` | 丢上下文 → `worktree list` 按前缀找回；修订轮：原 worktree 在则第 3 项复用，选 2 自动 `-2` | 有答案 |
| 其他 8 个岗位 | 照简报里的绝对路径干活 | — | 有答案（岗位包不改） |
| 已安装用户 | 更新后技能自动生效 | — | 有答案 |

### 2. 对照

- 目标 1 → 方案 1、2、3 与各处改动首条、验收 3、8；目标 2 → 方案 4、5、9 与契约、验收 4、6；目标 3 → 各处改动收尾条、验收 4、5；目标 4 → 方案 6、验收 1、2；目标 5 → 验收 1、7。
- 非目标逐条核对：正文无默认一律开、进开发才问、`orca worktree create`、改 Orca 设置、改卡片 schema、改 8 个岗位包、改安装器或更新器、非 git 隔离、带入未提交改动、第三方依赖。
- 反目标逐条核对：1 ↔ 方案 1「先问」；2 ↔ 方案 4 撞名新开 ＋ 契约「显式才复用」；3 ↔ 契约 `--force` / `-d` 规则；4 ↔ 方案 6 ＋ 验收 2；5 ↔ 验收 1；6 ↔ 各处改动「一律带 -C」＋ `requirement-track -C`；7 ↔ 非目标「章程不改」。

### 3. 边界

| 功能项 | 输入 | 必填 / 缺省 | 非法处理 |
| --- | --- | --- | --- |
| `worktree-open <需求夹名>` | `YYYY-MM-DD_需求名`，无空白、无 `/` `\` | 必填 | 格式错 → 2 |
| `--path` / `--branch` / `--base` | 目录 / 分支名 / 分支或提交 | 选填；缺省见方案 3，撞名加后缀 | 显式值按契约精确匹配；非法 → 2 或 3 |
| `--dry-run` | 开关 | 选填 | 校验照常 |
| `worktree-close <目录>` | worktree 目录 | 必填 | 非本仓 worktree / 主树 → 2 |
| `--delete-branch` / `--force` | 开关 | 选填 | 未合并 `-d` → 3；`--force` 仅业主说丢弃时用 |
| `requirement-track -C DIR` | 目录 | 选填首参 | 不存在 → 1 |
