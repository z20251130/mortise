# 生命周期：worktree

orchestrating-plans 的一部分。接单问询选中 worktree 方案的需求，全部任务住在专门新开（或接上）的 git worktree 里：开工 open，收尾 close。选了主目录（仓库的主工作树）则一切照旧，本文件用不上。

**生命周期。** 接单问询选中后先 open：按绝对路径运行 `bash <本技能目录>/scripts/worktree-open <需求夹名>`，把 stdout 打出的 `worktree` 目录记为本条需求的固定工作目录——此后整条需求的 plan-workspace、task-brief、task-tick、review-package 一律带 `-C DIR` 运行（DIR 即该 worktree 目录），requirement-track 的定位与交接给其他岗位的需求夹路径都用该 worktree 下的绝对路径。全部任务入库、终审收尾后 close：`bash <本技能目录>/scripts/worktree-close [-C DIR] WORKTREE [--delete-branch] [--force]` 删除 worktree 并按需删分支；需求中途改选主目录，同样用 close 收掉。

**两脚本用法与 stdout 键集。**

- open 的 CLI 全形：`bash <本技能目录>/scripts/worktree-open [-C DIR] <需求夹名> [--path DIR] [--branch <分支>] [--base <起点>] [--dry-run]`。stdout 按固定顺序打 key<TAB>value 行：`worktree`、`branch`、`base` 三行常在；接上已有分支时加 `ahead`、`behind`；`--dry-run` 只预演不落地，末行加 `dry-run`。
- close 的 CLI 全形：`bash <本技能目录>/scripts/worktree-close [-C DIR] WORKTREE [--delete-branch] [--force]`。stdout 打 `closed` 与 `branch-deleted`、`branch-kept`、`branch-none` 之一：git 删掉了分支是 branch-deleted；分支保留（未给 `--delete-branch`，或 git 拒删未合并分支）是 branch-kept；游离 HEAD 是 branch-none。

**退出码 2/3 对照。** 两脚本同约定。exit 2＝请求无法成形：参数错、`-C` 目录缺失、不在 git 仓库内、需求夹名或分支名不合法，以及 open 的 `--path` 指进仓库内部或指到主目录、close 的 WORKTREE 不是本仓库的 worktree 或指到主目录；stderr 是一行说明，改对参数重跑即可。exit 3＝git 事实拒绝，git 原话贴在 stderr 上：open 侧有 base 解析不到、分支已被别处检出、既有 `--path` 不是本仓库的 worktree、复用与 `--branch` 不一致；close 侧有未提交改动而未给 `--force`、`--delete-branch` 撞上未合并分支。

**撞名后缀。** 缺省运行（不带 `--path` 与 `--branch`）时，目录落在 `<repo>-worktrees/<需求夹名>`、分支为 `req/<需求夹名>`、起点为仓库当前 HEAD；名字撞了就自动接 `-2`、`-3` 后缀，直到目录与分支都空着——缺省名永远新开一个干净的 worktree，绝不悄悄复用别人的。显式给出 `--path` 或 `--branch` 才精确匹配、精确接上（接上已有分支时 stdout 加打 ahead/behind）。同一需求重开优先显式接上，不再攒一个带后缀的新目录。

**失败处置。** 非零退出码逐类处置：exit 2 修参数重跑；exit 3 先读 stderr 的 git 原话——base 不对换 `--base`，分支被占换 `--branch` 或先释放别处，复用分歧换 `--path` 改开新的；close 被未提交改动挡住时，确认改动确实可弃才加 `--force`（它同时把删分支升级为强制删）。需要丢弃才 `--force`，别把逃生门当习惯。

**恢复方法。** 上下文丢了先恢复台账与位置，再动任何东西：跑 `git worktree list`，按 `req/<需求夹名>` 前缀找分支，带 `-2`、`-3` 后缀的编号最大就是最新一轮，其对应目录就是接着干的 `-C` 目标。台账与 `git log` 里有它的踪迹；对不上时以 git 为准。上轮 git 脚本建的在途 worktree 不经本文件流程，用 `git worktree remove` 与 `git branch -d` 手工收尾一次即可，不做自动迁移。

**standalone 场景专属。** 本文件属 standalone 场景，只随该场景的包分发；两脚本只用 git、bash 内建与 python3 标准库，不依赖任何宿主工具——git 在的地方它们就能跑。

**并行需求各开各的。** 并行的多条需求各开各的 worktree（目录与 `req/` 分支互不相干），互不读写——别的需求的 worktree 永远轮不到你动手；每份计划的计划草稿夹仍各自放在各自仓库的 `.mortise/workspace/<计划名>/` 下，与 worktree 互不掺和。
