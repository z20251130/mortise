# 生命周期：worktree（Orca 建）

orchestrating-plans 的一部分。本文件属 orca 场景：宿主命令可用且目标仓已登记为 Orca 项目时，worktree 由 Orca 建、Orca 删——侧栏天然可见、名字即需求夹名、全程 Orca 托管。接单问询选中 worktree 方案的需求，全部任务住在专门的 worktree 里；选了主目录（仓库的主工作树）则一切照旧，本文件用不上。

**模式判定。** 建档先问之前先判定本仓能不能用 Orca 建，两条同时满足才问：`orca worktree list --json` 成功（失败＝不在 Orca 环境），且 `orca repo list --json` 里存在 realpath 等于仓库根的项目。任一不满足 → 不问、照旧在主目录做，并告知业主「本仓不在 Orca 项目里，登记为 Orca 项目后就能用 worktree」。

**问询。** git 仓才问三选一：主目录直接做 / 新开 worktree / 用一个已有的 worktree。**第 2 项只报名字**，不预告目录与分支——目录与分支由 Orca 定，建好后把路径报给业主。修订轮同样问；原 worktree 仍在时，第 3 项直接列它。

**建。** `orca worktree create --repo path:<仓库根> --name <需求夹名> --parent-worktree path:<仓库根> --json`——不传 `--base-branch`、不传 `--branch`，基线与分支用 Orca 的缺省约定。从结果的 `path` 与 `branch` 字段记为本需求工作目录（字段名与 `worktree list --json` 的行一致；`branch` 是 `refs/heads/…` 全称）。非零退出把原话转告业主、换名字段重试；撞名由 Orca 自动加数字后缀，以输出的 `path` 为准。

**删。** `orca worktree rm --worktree path:<建时记下的 path> --delete-branch --json`。结果里 `branchDeleted` 缺失或为假 → 分支保留、照实报给业主；Orca 拒绝（有未提交改动、不能证明已合并、会话未退出）把原话转告业主；`--force` 仅业主明确说丢弃时使用。不用 `current` / `active` 选择器。

**找。** `orca worktree list --json` 按 `displayName`＝需求夹名（含数字后缀）或 `path` 找到目标行，取 `path`、`branch`、`repoId`、`isMainWorktree`；用别人的 worktree 前先对 `repoId` 是本仓。

**生命周期与 `-C`。** 问询选中后建档先问 → 全程 `-C`，目标为该 worktree 的 `path`（plan-workspace、task-brief、task-tick、review-package 与 requirement-track 一律以它为目标）→ 收尾按上文删法。上下文丢了，恢复方法＝按名字跑 `orca worktree list --json` 找回 `path` 与 `branch`。

**不在 worktree 里起 agent。** 建 worktree 不传 `--agent`，派活仍走章程既有路径；并行需求各开各的 worktree、互不读写。
