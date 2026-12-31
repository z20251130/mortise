---
name: finishing-a-development-branch
description: 何时使用：实现已完成、所有测试通过、需要决定如何集成这项工作时
---

# 收尾开发分支

## 概览

**核心原则：** 验证测试 → 检查分支状态 → 给出选项 → 执行选择 → 清理。

**开始时宣告：**「我正在使用 finishing-a-development-branch skill 来收尾这项工作。」

起手先看这项工作是否属于某个需求夹（从对话、计划或分支上游能定位到），属于就记下定位——**起手不记账**：待交付、交付都落在菜单选定之后（见步骤 5）。

## 步骤 1：验证测试

运行项目的完整测试套件（`npm test` / `cargo test` / `pytest` / `go test ./...`）——集成前必须跑全套测试验绿。

**如果测试失败**，报告失败并停止——菜单要等测试全绿之后才出现：

```
测试失败（<N> 处失败）。必须先修复才能收尾：

[查看失败]
```

**如果测试通过：** 继续到步骤 2。

## 步骤 2：检查分支状态

```bash
CURRENT_BRANCH=$(git branch --show-current)
```

同时判断本工作是否住在 worktree 里：`git rev-parse --show-toplevel` 的输出与 `git worktree list` 第一行的路径不同，就是住在 worktree 里——记下 worktree 目录（`show-toplevel` 的输出）与主目录（清单第一行的路径），下文命令里的 DIR 指主目录、WORKTREE 指这个 worktree 目录；两者相同则不在 worktree 里，步骤 5 的四个出口全部照旧。

这一步决定显示哪个菜单：

| 状态 | 菜单 |
|-------|------|
| 具名分支（当前在特性分支上） | 标准 3 个选项 |
| 游离 HEAD（detached HEAD） | 缩减为 2 个选项（无合并） |

## 步骤 3：确定基分支

基分支是这项工作从哪个分支分出来的——通常写在计划、对话或该分支的上游里。如果它还不明确，就问：「这个分支是从 <你的最佳猜测> 分出来的——对吗？」合并之前先确认：合进错误的基分支，撤销起来代价很高。

## 步骤 4：给出选项

**具名分支——原样给出这 3 个选项：**

```
实现完成。你想怎么做？

1. 本地合并回 <base-branch>（合并后验绿，删除已合并的特性分支）
2. 推送并创建 Pull Request
3. 保持分支原样（我稍后自行处理）

选哪一项？
```

**游离 HEAD（detached HEAD）——原样给出这 2 个选项：**

```
实现完成。你正处于游离 HEAD（detached HEAD）。

1. 推送为新分支并创建 Pull Request
2. 保持原样（我稍后自行处理）

选哪一项？
```

菜单必须原样呈现——简洁，每个选项都来自上面的清单。只有你的人类伙伴明确要求丢弃工作时，才会丢弃（见下方「如果你的人类伙伴要求丢弃工作」）。等待对方的回答；集成的决定权在他们。

## 步骤 5：执行选择

### 选项 1：本地合并

你选「本地合并」＝验收通过。先记交付账再合并，卡片变更随合并提交进主线：用绝对路径运行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 交付`——一笔直达已交付（开发中→已交付，中间没有真实的待交付时段）；随后按「卡片入账」（见 `tracking-requirements` skill：有车搭车，没车当场提一笔只含卡片变更的入账提交）。

然后合并。不在 worktree 里时在当前目录执行：

```bash
git checkout <base-branch>
git pull
git merge <feature-branch>

# Verify tests on merged result
<test command>
```

住在 worktree 里时，这几条改在主目录执行（worktree 目录与特性分支原位不动）：

```bash
git -C DIR checkout <base-branch>
git -C DIR pull
git -C DIR merge <feature-branch>

# Verify tests on merged result（在主目录运行）
<test command>
```

如果合并冲突或合并结果上测试失败：停下，把卡片翻回待交付——用绝对路径运行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 待交付`（入账同上）——特性分支保持原位，然后排查；修复后重走验收。什么都没推送过，合并仍在本地、可以恢复。

合并结果变绿之后，删除已合并的特性分支。不在 worktree 里时照旧：

```bash
git branch -d <feature-branch>
```

住在 worktree 里时，改用 worktree-close 收掉 worktree 并删已合并分支（代替 `git branch -d`）：用绝对路径运行 `bash <orchestrating-plans 技能目录>/scripts/worktree-close -C DIR WORKTREE --delete-branch`。

### 选项 2：推送并创建 PR

选定即记待交付账并就地入账：用绝对路径运行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 待交付`，随后按「卡片入账」提一笔入账提交。

```bash
git push -u origin <feature-branch>
# 从游离 HEAD 推送为远端新分支：
# git push origin HEAD:refs/heads/<new-branch>
```

然后用托管平台的工具针对 <base-branch> 创建 pull/merge request——有 CLI 就用它，或者用多数平台在推送时打印的创建 URL——仓库里有 PR 模板与惯例就照着做，并把 URL 报告给你的人类伙伴。

PR 被平台合并后，交付账也要记：经你的人类伙伴确认、或你查证平台（API/页面）合并已发生，把基分支检出拉到合并结果（`git pull`），再记交付账——用绝对路径运行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 交付`——并按「卡片入账」提一笔入账提交。

住在 worktree 里时：先在主目录 pull（`git -C DIR pull`），把基分支检出拉到合并结果；交付翻卡改在主目录执行——在主目录不带 `-C` 运行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 交付`（<定位> 写主目录检出下该需求夹的路径）并按「卡片入账」提交；卡已在主线、分支合并态完整之后，才用 `bash <orchestrating-plans 技能目录>/scripts/worktree-close -C DIR WORKTREE --delete-branch` 收掉 worktree。

### 选项 3：保持原样

先记待交付账并就地入账：用绝对路径运行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 待交付`，随后按「卡片入账」提一笔入账提交。

报告：「保留分支 <name>。」住在 worktree 里时连 worktree 一起保留，报告改为：「保留分支 <name> 与 worktree <路径>。」（<路径> 为步骤 2 记下的 worktree 目录）

### 如果你的人类伙伴要求丢弃工作

这条路径只作为对「扔掉这些工作」这一明确请求的回应而存在。先确认：

```
这将永久删除：
- 分支 <name>
- 全部提交：<commit-list>

输入 'discard' 确认。
```

等待一字不差的这个确认。收到后，先切回基分支——废弃账记在基分支检出上，不能记进待删分支：

```bash
git checkout <base-branch>
```

住在 worktree 里时，基分支检出就是主目录：切回在主目录执行（`git -C DIR checkout <base-branch>`）。

若这个分支属于起手定位到的需求夹、且你的人类伙伴确认这个需求不再做，记废弃账——用绝对路径运行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 废弃`——并按「卡片入账」提一笔入账提交。不在 worktree 里时这样做即可。

住在 worktree 里时，废弃翻卡不能只落在 worktree——worktree-close `--force` 会连需求夹一起删除，状态记录会灭失：先在主目录把需求夹变更合入主线（docs-only，如 `git -C DIR checkout <feature-branch> -- docs/mortise/<需求夹名>`，只搬需求夹、不带代码），再在主目录不带 `-C` 运行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 废弃`（<定位> 写主目录检出下该需求夹的路径）并按「卡片入账」提交；废弃账落主目录并提交之后，才允许强制移除 worktree。

然后强制删除分支。不在 worktree 里时照旧：

```bash
git branch -D <feature-branch>
```

住在 worktree 里时，改用 worktree-close 强制移除 worktree 并强制删分支（代替 `git branch -D`）：用绝对路径运行 `bash <orchestrating-plans 技能目录>/scripts/worktree-close -C DIR WORKTREE --force --delete-branch`。

## 步骤 6：清理

仅在选项 1 与已确认的丢弃时删除特性分支；选项 2 与 3 始终保留分支原样。住在 worktree 里时，选项 1、已确认的丢弃、以及选项 2 的平台合并确认后，改由 worktree-close 连整个 worktree 一起收掉（见速查表「worktree 清理」列）；选项 3 连 worktree 一起保留。除此之外没有任何额外清理——本收尾只处理分支本身，不触碰检出里的其他东西。

## 速查表

| 选项 | 合并 | 推送 | 删除分支 | worktree 清理 |
|--------|-------|------|---------------|------|
| 1. 本地合并 | 是 | - | 是（`-d`） | `worktree-close … --delete-branch` |
| 2. 创建 PR | - | 是 | - | 平台合并后同样 |
| 3. 保持原样 | - | - | - | 保留并报目录 |
| 丢弃（仅限明确请求） | - | - | 是（`-D`） | `worktree-close … --force --delete-branch` |

不在 worktree 里时不发生 worktree 清理，各行照旧（`-d` / `-D`）。

## 常见自我合理化

| 借口 | 现实 |
|--------|---------|
| 「这个会话早些时候测试已经过了」 | 在你即将集成的代码树上跑一遍套件。一次绿灯只证明它运行时的那棵树。 |
| 「他们显然想合并」 | 集成是你的人类伙伴的决定。给出菜单，然后等待。 |
| 「这个特性他们看起来已经弄完了——我来主动提出丢弃」 | 菜单原样写就已是全部。丢弃只发生在你的人类伙伴明确亲口提出时。 |
| 「『好吧，把它扔了』也算确认」 | 只有键入的 `discard` 一词才能授权删除。 |
| 「PR 已经提了，分支现在是杂物了」 | PR 反馈还要在这个分支上修，合并发生之前它一直保留。 |
| 「合并结果的失败多半是 flaky」 | 合并结果失败会叫停一切。排查期间分支原地不动，卡片停在待交付。 |
| 「基分支显然是 main」 | 确认分叉点，或者去问。合进错误的基分支，撤销代价很高。 |
| 「推送被拒了——force-push 一下就好」 | 推送被拒意味着远端前进了。先排查；只有你的人类伙伴明确要求才 force-push。 |

## 危险信号

| 念头 | 现实 |
|---------|---------|
| 「合并完成，可以报告收尾了」 | 交付账没记或没入账，不许报告收尾——本地合并路的交付账记在合并之前（选项 1），PR 路记在平台合并确认后。 |
| 「丢弃都确认了，直接删就行」 | 废弃账没记或没入账不许删——账要记在基分支检出上，删除才可执行。 |
| 「顺手把周边的旧分支也清一清」 | 只处理本次收尾点名的特性分支；别的分支不在菜单里，一个都不碰。 |
