---
name: orchestrating-plans
description: 何时使用：在当前会话中统筹执行一份含独立任务的实现计划时——逐任务切简报交给执行角色、先审后提、修复熔断、全分支终审与分支收尾
---

# 统筹执行计划

执行计划的方式：每个任务由你切出任务简报，交给对应的专业执行角色实现；改动以未提交态留在工作目录，你打包成审查包送 reviewer 审查；过审后翻勾、入库；收尾做全分支终审与分支收尾。

**为什么用角色分工：** 你把任务委托给上下文隔离的专业角色。精心构造它们的简报与上下文，确保它们保持专注并成功完成任务。它们绝不应继承你会话的上下文或历史——你精确构造它们所需的一切。这也保住你自己的上下文去做协调工作。

**核心原则：** 每任务独立执行角色 + 先审后提（规格符合性 + 代码质量）+ 全分支终审 = 高质量、快迭代。

**铁律：协调者绝不亲自改业务代码、测试代码或探路（Spike）代码。** 你的职责是定位、裁定、打包、送审、入库；动手改代码就跳过了角色分工与审查，也越过了 coordinator 的角色红线。发现要改代码，就把发现与裁定交给对应执行角色（developer / debugger / skill-writer，按 `references/role-roster.md` 选择）重做。

**旁白：** 工具调用之间至多旁白一行短句——台账和工具结果承载记录。

**连续执行：** 任务之间不要停下来向人类伙伴确认。不间断地推进计划里的全部任务。停止的理由只有下面点名的五种，或全部任务完成。「要继续吗？」式的提问和进度汇总浪费他们的时间——他们要你推进计划，那就推进。唯一的例外是他们自己装的闸门：台账提交模式选了 `ask` 时，每到入库点就停下来问——那是他们要的停顿，不是进度请示。

**要裁定，不要停摆。** 运转中的计划不等人类。冲突、歧义、计划缺陷、一个你本想请示才能突破的上限——由你裁定。规格说明是约束性权威，计划是它的论证，两者都没回答的由你的判断敲定。每个决定都按 `Ruling: <决定> — <理由> — <错了损失什么>` 记进台账，然后继续。错误的裁定损失的是返工，人类伙伴看得见、能撤销；停在一个问题上等回复的会话赔进他们一整天，什么也换不回来。

让你停下来的只有五件事：不可逆或破坏性的操作；安全敏感的动作；按惯例要先问过再做的副作用（合并、向共享分支推送、发布）；借 Mortise 之外的 Bot 前先停下问业主（配合章程「向其他岗位派活」节的借外部先问步）；以及坏到条条前路都是瞎猜的计划。遇到这些，停下并请示。之外只有一道人类伙伴主动装的闸门（见上，`ask` 提交模式）。

## 何时使用

```dot
digraph when_to_use {
    "Have implementation plan?" [shape=diamond];
    "Tasks mostly independent?" [shape=diamond];
    "Coordinator driving this session?" [shape=diamond];
    "orchestrating-plans" [shape=box];
    "Single executor: plan chapters in order (executing-tasks)" [shape=box];
    "需求梳理先行（建档→梳理→spec 定稿）" [shape=box];

    "Have implementation plan?" -> "Tasks mostly independent?" [label="yes"];
    "Have implementation plan?" -> "需求梳理先行（建档→梳理→spec 定稿）" [label="no"];
    "Tasks mostly independent?" -> "Coordinator driving this session?" [label="yes"];
    "Tasks mostly independent?" -> "Single executor: plan chapters in order (executing-tasks)" [label="no - tightly coupled"];
    "Coordinator driving this session?" -> "orchestrating-plans" [label="yes"];
    "Coordinator driving this session?" -> "Single executor: plan chapters in order (executing-tasks)" [label="no"];
}
```

**对比单角色连续实现：** 本 skill 每任务换一份全新上下文（无上下文污染），且每个任务之后都有审查（规格符合性 + 代码质量），代价是每任务、每审查各耗一份全新上下文；紧耦合的计划交单个 developer 按章节连续实现更省。两者任务之间都从不停顿。

## 流程

```dot
digraph process {
    rankdir=TB;

    subgraph cluster_per_task {
        label="Per Task";
        "Record BASE, cut brief (task-brief)" [shape=box];
        "Hand brief to executor role" [shape=box];
        "Executor asks questions?" [shape=diamond];
        "Answer, provide context" [shape=box];
        "Executor implements and tests, changes stay uncommitted" [shape=box];
        "review-package --uncommitted snapshot, hand to reviewer" [shape=box];
        "Spec OK and quality approved?" [shape=diamond];
        "Fix loop: read references/fix-loop.md before every round" [shape=box];
        "task-tick, then commit per ledger mode" [shape=box];
    }

    "Setup: plan-workspace, ledger, roster, preflight, 进开发" [shape=box];
    "More tasks remain?" [shape=diamond];
    "Whole-branch review: read references/final-review.md" [shape=box];
    "Archive rulings, file unresolved, delete workspace" [shape=box];
    "finishing-a-development-branch" [shape=box style=filled fillcolor=lightgreen];

    "Setup: plan-workspace, ledger, roster, preflight, 进开发" -> "Record BASE, cut brief (task-brief)";
    "Record BASE, cut brief (task-brief)" -> "Hand brief to executor role";
    "Hand brief to executor role" -> "Executor asks questions?";
    "Executor asks questions?" -> "Answer, provide context" [label="yes"];
    "Answer, provide context" -> "Hand brief to executor role" [label="no"];
    "Executor implements and tests, changes stay uncommitted" -> "review-package --uncommitted snapshot, hand to reviewer";
    "review-package --uncommitted snapshot, hand to reviewer" -> "Spec OK and quality approved?";
    "Spec OK and quality approved?" -> "task-tick, then commit per ledger mode" [label="yes"];
    "Spec OK and quality approved?" -> "Fix loop: read references/fix-loop.md before every round" [label="no"];
    "Fix loop: read references/fix-loop.md before every round" -> "task-tick, then commit per ledger mode" [label="addressed, or parked at the cap"];
    "task-tick, then commit per ledger mode" -> "More tasks remain?";
    "More tasks remain?" -> "Record BASE, cut brief (task-brief)" [label="yes"];
    "More tasks remain?" -> "Whole-branch review: read references/final-review.md" [label="no"];
    "Whole-branch review: read references/final-review.md" -> "Archive rulings, file unresolved, delete workspace";
    "Archive rulings, file unresolved, delete workspace" -> "finishing-a-development-branch";
}
```

## 准备

会话记忆熬不过上下文压缩。真实会话里，丢了位置的统筹者曾把整段已完成的任务序列重新交工一遍——这是观察到过的最贵失败。进度记在台账文件里，不能只记在待办清单里。

- **每个计划拥有一个计划草稿夹：** 在你的仓库内按绝对路径运行 `bash <本技能目录>/scripts/plan-workspace PLAN_FILE`——它打印 `<repo>/.mortise/workspace/<plan-slug>/`，本计划的全部工件都以它为家：台账、简报、报告、审查包（该目录自带 git 忽略）。别的计划的目录永远轮不到你读写。
- **工作目录：** 需求住在 worktree 里时，plan-workspace/task-brief/task-tick/review-package 一律带 `-C DIR` 运行（DIR 为该需求的 worktree 目录），requirement-track 的定位与交接给其他岗位的需求夹路径都用该 worktree 下的绝对路径；选了主目录则一切照旧。worktree 的生命周期见 [references/worktrees.md](references/worktrees.md)。
- 到 `<workspace>/progress.md` 查这个计划的台账。若已存在，先读 [references/resuming.md](references/resuming.md) 再做任何其他事：它会告诉你这是谁的台账、从哪里恢复。
- 创建台账，首行写明身份：`# Plan ledger — plan: <plan file path>`。
- 把 Task 1 交给执行角色之前，先把提交方式写进台账：`Commit mode: auto`（过审后直接提交）或 `Commit mode: ask`（每笔都问过人类伙伴再提交）。交接时没定，就先问一句，记下来再开工。
- 记下全分支起点：`git rev-parse HEAD` 存为 MERGE_BASE——终审审查包以它为区间起点。
- 台账是你的恢复地图：它点名的 commit 就算你的上下文已不记得创建过，也仍存在于 git 里。压缩之后，信台账和 `git log`，别信你自己的回忆。
- `git clean -fdx` 会毁掉计划草稿夹（它是被 git 忽略的临时目录）；真发生了，从 `git log` 恢复。

通读一遍计划，记下它的背景与 Global Constraints，并为每个任务建一个待办。计划点名了 Spec 就把规格也读了：规格是计划据以论证的权威，计划内部的冲突以它为准。够不着规格的计划要在台账里注明这一点——没有规格支撑的裁定只是暂定的。

**读取 `references/role-roster.md`**（构建器按 `src/roles.json` 自动生成）：它列出当前注册的每个角色、职责与红线——实现找 developer、排障找 debugger、技能文档找 skill-writer、需求梳理与 spec 盲审往返找需求梳理师、规格盲审找 architect、审查找 reviewer、终审找 auditor、界面与交互规格及纯只读 UX 走查找 UX 设计师。委派时按职责选角色，以 roster 为当前可用角色的权威清单，不假设清单之外的角色在场。

**按需 UX 规格环节**（界面类需求才做，先于下段的记账联动）：计划涉及用户可见图形界面（Web/移动/桌面页面、交互组件、可视化看板）或复杂交互式界面（多步 CLI/TUI 流程）时触发；纯后端 API、批处理脚本、内部重构、纯配置或纯文档需求自动跳过；人类明确要求跳过时同样跳过，并在 `spec.md` 注明。需求梳理师回执定稿、卡片处「待排计划」后，先委派 `UX 设计师`（传入业务目标与目标仓库路径），指定规格落于 `<需求夹>/ux-spec.md`、静态原型落于 `<需求夹>/assets/`（非 Git 仓库跳过建档时落于 `spec.md` 同级目录）；把 `ux-spec.md`（及静态原型）带回人类确认，有修改发回 `UX 设计师` 原地修订；确认后在 Git 仓库内执行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 产物:ux-spec.md`（有静态原型则执行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 产物:assets/<文件名>`），并确认 `spec.md` 显式引用 `ux-spec.md` 而不重复誊抄，随后把 `spec.md` 与 `ux-spec.md` 一并交给 `architect` 写实施计划。

把 Task 1 交给执行角色之前，先读 [references/preflight.md](references/preflight.md) 并执行它描述的冲突扫描。扫描的表格和裁定都进台账。然后联动记账：需求夹仍处「待排计划」态时，先按绝对路径运行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 计划就绪`（夹根已有 plan.md 就顺手自动挂载）；若需求夹已处「待开发」但夹根的 `plan.md` 尚未挂入卡片产物段，先补跑一次 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 产物:plan.md`；再运行 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 进开发`。用户自带的存量计划（无需求夹、无卡片）不记账，台账记一行说明即可，不视作失败。

## 脚本速查

`<本技能目录>` 指本技能（orchestrating-plans）的目录；`<X 技能目录>` 指本岗位 `X` 技能的目录。技能目录的位置以你拿到的技能清单为准。

| 用途 | 调用 | 失败语义 |
| --- | --- | --- |
| 仓库根 | `bash <本技能目录>/scripts/plan-repo [--with-commit]` → 打印仓库顶层路径 | 非仓库/无提交 exit 2 |
| 计划草稿夹 | `bash <本技能目录>/scripts/plan-workspace [-C DIR] PLAN_FILE` → 打印 `<repo>/.mortise/workspace/<slug>` | 文件缺失或 URL exit 2 |
| 新开/接上 worktree | `bash <本技能目录>/scripts/worktree-open [-C DIR] <需求夹名> [--path DIR] [--branch <分支>] [--base <起点>] [--dry-run]` → stdout 打 worktree、branch、base（接上时加 ahead、behind） | 参数/环境错 exit 2，git 拒绝 exit 3 |
| 关闭并清理 worktree | `bash <本技能目录>/scripts/worktree-close [-C DIR] WORKTREE [--delete-branch] [--force]` → stdout 打 closed 与 branch-deleted/branch-kept/branch-none 之一 | 同上 |
| 任务切片 | `bash <本技能目录>/scripts/task-brief [-C DIR] PLAN_FILE TASK_ID [OUTFILE]` | 参数错 exit 2 / 无该任务 exit 3 / 未闭合围栏 exit 4 |
| 计划翻勾 | `bash <本技能目录>/scripts/task-tick [-C DIR] PLAN_FILE TASK_ID` | 参数/文件错 exit 2 / 未命中 exit 3（不改文件） |
| 未提交审查包 | `bash <本技能目录>/scripts/review-package [-C DIR] --uncommitted PLAN_FILE BASE_REF [OUTFILE]` → stdout 打印 `snapshot: <40位TreeSHA>` | 参数/引用错 exit 2 / 零差异 exit 3 |
| 区间审查包 | `bash <本技能目录>/scripts/review-package [-C DIR] PLAN_FILE BASE_SHA HEAD_SHA [OUTFILE]` | 非祖先/空区间 exit 3 |
| 需求记账 | `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> <事件>` | 中文 stderr、exit 1 |
| 问题沉淀 | `bash <tracking-issues 技能目录>/scripts/issue-track add <payload.json>` / `resolve <BUG-NNN>` | 中文 stderr、exit 2 |

`review-package --uncommitted` 的 `BASE_REF` 既可为任务起点的 commit SHA（首轮初审），也可为上一轮打印的快照 Tree SHA（修复轮复审，产出纯增量 diff）。它检测到相对基准零改动时以 exit 3 拒绝生成空包——执行角色干完活却没有任何改动，这道闸门会拦住你：照实处理（把状态退回执行角色问清楚），绝不硬造包送审。

## 任务循环

**同形小活：** 当计划列出多个跨文件的同类小修改时，交接之前先读 [references/batching.md](references/batching.md)。

**工件以文件交接。** 你粘进交接内容的一切都会常驻你的上下文直到会话结束，并在之后每个回合被重读。简报、报告、审查包全部走文件；一份交接描述一个任务，绝不是会话历史——先前任务攒下的摘要绝不粘进后面的交接。

### 1. 把任务交给执行角色

交接之前先记录 BASE（`git rev-parse HEAD`）——首轮审查包以它为基准。

- **任务简报：** 按绝对路径运行 `bash <本技能目录>/scripts/task-brief PLAN_FILE TASK_ID [OUTFILE]`——它把任务全文（含从属子任务）切到计划草稿夹里的唯一命名文件并打印路径。组织交接内容时，让简报保持为需求的唯一来源。精确取值（数字、magic string、签名、测试用例）只出现在简报里。绝不让执行角色去读整份计划文件。
- **交接内容**（交给对应专业角色，通常按 role-roster 选 developer；不干预宿主用何种机制运行角色）应包含：(1) 一行话说明本任务在项目中的位置；(2) 简报路径，并交代「先读这个——它就是你的需求，其中的精确取值要逐字使用」；(3) 简报无从知晓的、来自先前任务的接口与决定；(4) 你对简报中发现的任何歧义的裁定；(5) 报告文件路径与报告契约。
- **报告文件：** 按简报命名（简报 `…/task-N-brief.md` → 报告 `…/task-N-report.md`），写进交接内容。执行角色把完整报告写到那里，只返回状态、改动文件清单、一行测试摘要和疑虑。
- **提交指令写明：** 「跑完测试把全部改动留在工作目录，不要运行 git commit——报告里列出改动文件」。入库由你在过审后按台账提交模式（`auto` 直接提交 / `ask` 问过人类伙伴再提交）执行。
- 先前任务在本任务要碰的区域搁置过某个发现，就在交接里带上指向那条台账记录的指针。
- 记下接活的角色——修复循环头几轮要把发现交回给它。
- **同一时间只让一个执行角色改仓库文件**（并发改动会互相冲突）。探路（Spike）类任务交 developer 或 debugger，同样不提交、结论带回、试验改动清理干净。

### 2. 处理报告

执行角色会以四种状态之一报告。DONE 之外的每种状态，收到时都读 [references/handling-reports.md](references/handling-reports.md) 并照它执行：

- **DONE：** 实现完成、测试全绿、改动留在工作目录。生成审查包送审（见下）。
- **DONE_WITH_CONCERNS / NEEDS_CONTEXT / BLOCKED：** 见 references/handling-reports.md。

执行角色提问——开工前或任务中途——都清楚、完整地回答，需要时补充上下文，不要催它赶着实现。

### 3. 审查任务

逐任务审查是任务范围内的闸门。全面审查只发生一次，在最终的全分支终审。绝不跳过任务审查，也绝不接受缺了任一判定的报告——规格符合性与任务质量两者都要。执行角色的自审永远替代不了任务审查。

- **审查包：** 按绝对路径运行 `bash <本技能目录>/scripts/review-package --uncommitted PLAN_FILE BASE [OUTFILE]`——BASE 是你交接前记录的那个 commit。它在 stdout 打印 `snapshot: <40位TreeSHA>`（记下来，修复轮的基准）并写出一个唯一命名的审查包文件：状态摘要、diff 统计与带 10 行上下文的完整未提交 diff（含新增未跟踪文件）。输出永不进你自己的上下文；reviewer 一次读取就看到全貌。没有 diff 文件绝不送审。
- **reviewer 的输入：** 三份文件——同一份简报、执行角色报告、审查包——外加约束本任务的全局约束块。从计划的 Global Constraints 节或规格里逐字抄录约束性要求：精确取值、精确格式，以及写明的组件间关系（「与 X 同布局」「匹配 Y」）。reviewer 自己的 `reviewing-changes` skill 载有完整审查规程与流程规则；你的约束块是它的注意力透镜，装的是本项目规格点名要的东西。
- 没有具体、针对本任务的理由，不要加开放式指令（「检查所有用法」「有用就跑竞态测试」）。
- 不要让 reviewer 重跑执行角色已在同一代码上跑过的测试——报告带着测试证据。
- 不要预判发现——绝不指示 reviewer 忽略某个具体问题或不要标记它。你认为某个发现会是误报，也让它提出来，在审查循环里裁定。
- **⚠️ Cannot verify from diff 条目：** reviewer 报出这类条目时，标记任务完成之前先读 [references/cannot-verify.md](references/cannot-verify.md)——逐条由你亲自核查，审查者没有你的计划与跨任务上下文。

### 4. 修复循环

审查报告规格 ❌、任何严重或重要发现、或你确认为真实缺口的 ⚠️ 条目时，循环触发。

触发时，读 [references/fix-loop.md](references/fix-loop.md) 并照它执行。每一轮之前都重读一遍，哪怕本会话早些时候读过：它载有每任务至多 5 轮的上限、断路器与每轮写入的台账行，而你对它的记忆熬不过上下文压缩。修复轮的增量审查包以 `review-package --uncommitted PLAN_FILE <上轮快照 Tree SHA>` 生成——送审的永远只是纯增量。**第 5 轮仍未收敛时触发断路器**：停止交修，由你按规格权威对每个未决发现作出 `Ruling: <决定> — <理由> — <错了损失什么>` 的裁定——搁置，或裁定出让下游解锁的最小改动——绝不亲自下场改代码。

### 5. 完成任务

审查干净返回时——或每个未决发现都已按裁定在上限处搁置时——按这个顺序收尾：

1. **先翻勾：** 按绝对路径运行 `bash <本技能目录>/scripts/task-tick PLAN_FILE TASK_ID`，把计划里该任务的 `- [ ]` 原子翻为 `- [x]`（零耗时，不执行任何测试命令）。
2. **再入库——按台账提交模式（`auto` 直接提交 / `ask` 问过人类伙伴再提交）：** `auto`＝你直接提交（一并带上的翻勾变更）；`ask`＝先问「任务 N 通过审查，入库吗」，批准后提交。提交人始终是你——执行角色从不提交。
3. **记账：** 台账追加 `Task <N>: complete (commits <base7>..<head7>, review clean)`；经断路器搁置后收尾的用 `Task <N>: complete (commits <base7>..<head7>, <K> parked)`。
4. 下一个任务的 BASE 就是这笔提交后的 HEAD。

台账里还有未决的严重/重要问题、既未修复也未按裁定搁置时，绝不进入下一个任务。

## 全分支终审与收尾

全部任务入库后，读 [references/final-review.md](references/final-review.md) 并照它执行。它覆盖：`review-package PLAN_FILE MERGE_BASE HEAD` 生成全分支审查包连同 Review Focus 与台账搁置项交 auditor 终审；严重/重要问题至多一轮集中修复与范围复审；以及收尾四步——穷尽列出全部 `Rulings I made` 与 `Deferred minors`、把确认未修的问题用 `tracking-issues` 的 `issue-track add` 落账、删除本计划草稿夹、衔接 `finishing-a-development-branch`。

## 常见自我合理化

| 借口 | 现实 |
|--------|---------|
| 「规格符合性差不多了」 | 审查找出规格缺口 = 没完成。修复，或撞到上限再裁定——出口只有这两个。 |
| 「小改动我自己顺手改了更快」 | 协调者动手改代码越过角色红线、跳过审查。把发现交给执行角色重做。 |
| 「再来一轮就收敛了」 | 过了 5 轮上限，轮次不会收敛——失败是结构性的。裁定并分流。 |
| 「反正审查总会找出新东西」 | 范围受限复审验证的是修复，走不野。范围外的新发现进台账，不进循环。 |
| 「这个发现明显是错的，我把它丢掉」 | 你只能在上限处裁定，且每条裁定都是一条台账记录。静默丢弃被禁止。 |
| 「修复很小，跳过复审吧」 | 不经审查的修复正是回归混进来的方式。每轮都以范围受限复审收尾。 |
| 「审查拖慢循环」 | 没有审查的循环只是未经验证的空转。审查是循环的刹车与方向盘。 |
| 「台账簿记是开销」 | 熬过压缩的就是台账。没有台账的统筹者曾把整段已完成任务重新交工。 |
| 「先提交再问也不迟」 | `ask` 的闸门在入库之前。提交发生在问之前，闸门就失效了。 |
| 「先交 Task 1 再说」 | 起手而进开发未记，不许交出首个任务——当次跑 `bash <tracking-requirements 技能目录>/scripts/requirement-track <定位> 进开发`。 |
| 「diff 是空的，包一个意思一下」 | `review-package --uncommitted` 零差异 exit 3。空包送审是把审查变成橡皮图章。 |
