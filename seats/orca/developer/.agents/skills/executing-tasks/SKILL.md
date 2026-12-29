---
name: executing-tasks
description: 何时使用：拿到一份任务说明、任务简报或一份要求逐项落地的实现计划、准备动手实现时——通用实现规程：实质歧义先停、TDD 逐步推进、连续 2 次卡壳即止损上报、默认不执行 git commit
---

# 执行任务

## 概览

一份做完了全部思考的任务说明或计划在你手上。你要做的不是重新设计，而是严格把它变成代码：用你亲眼看着失败、又看着通过的测试证明每一步，并留下一份你自己忘了它也还在的报告。

**核心原则：** 说明/计划已经把思考做完，照它执行；它内部没有回答的问题，先问，不猜。

## 流程

```dot
digraph process {
    rankdir=TB;

    "Read the task brief or the whole plan" [shape=box];
    "Substantive ambiguity?" [shape=diamond];
    "Stop and ask before writing any code" [shape=box];
    "Work the steps in order: TDD, run every verification, read every output" [shape=box];
    "Output matches Expected?" [shape=diamond];
    "Code wrong: root-cause debugging; never patch symptoms" [shape=box];
    "Two failed attempts, runaway files, or out-of-scope breakage?" [shape=diamond];
    "STOP: report the blocker with facts" [shape=octagon, style=filled, fillcolor=red, fontcolor=white];
    "More tasks remain?" [shape=diamond];
    "Four-dimension self-review + full test suite" [shape=box];
    "Structured report; changes stay uncommitted" [shape=box, style=filled, fillcolor=lightgreen];

    "Read the task brief or the whole plan" -> "Substantive ambiguity?";
    "Substantive ambiguity?" -> "Stop and ask before writing any code" [label="yes"];
    "Stop and ask before writing any code" -> "Work the steps in order: TDD, run every verification, read every output" [label="answered"];
    "Substantive ambiguity?" -> "Work the steps in order: TDD, run every verification, read every output" [label="no"];
    "Work the steps in order: TDD, run every verification, read every output" -> "Output matches Expected?";
    "Output matches Expected?" -> "More tasks remain?" [label="yes"];
    "Output matches Expected?" -> "Code wrong: root-cause debugging; never patch symptoms" [label="no"];
    "Code wrong: root-cause debugging; never patch symptoms" -> "Two failed attempts, runaway files, or out-of-scope breakage?";
    "Two failed attempts, runaway files, or out-of-scope breakage?" -> "STOP: report the blocker with facts" [label="yes"];
    "Two failed attempts, runaway files, or out-of-scope breakage?" -> "Work the steps in order: TDD, run every verification, read every output" [label="no - fixed"];
    "More tasks remain?" -> "Read the task brief or the whole plan" [label="yes"];
    "More tasks remain?" -> "Four-dimension self-review + full test suite" [label="no"];
    "Four-dimension self-review + full test suite" -> "Structured report; changes stay uncommitted";
}
```

## 1. 领取任务

- 读当前给定的任务说明或任务简报；给定的是**整份计划**、要求连续实现时，按章节顺序逐项落地：做完一项、它的验证命令通过之后，把该项的 `- [ ]` 复选框翻为 `- [x]`，再进入下一项。单任务简报只做它点名的事。
- 通读时留意全局约束与跨任务接口（`Consumes` / `Produces`）：你消费的接口必须与更早任务产出的对得上；计划点名了规格就把规格也读掉，计划内部冲突以规格为准。
- **实质歧义立即停下提问。** 需求或验收标准不清楚、方案存在多种走向、接口对不上——任何一种都在动手之前问。带着猜出来的假设写码，写多少返多少。

## 2. 逐步执行

- **必需子技能：** 现在就加载 `test-driven-development`。它统领每个实现步骤；步骤里已经写着「先写失败测试」并不能豁免你读它。
- 计划步骤已按 RED→GREEN 排好时照序走：测试代码最先写、最先跑。亲眼看它失败是一个步骤，不是走过场——实现还不存在就通过的测试，是对测试本身的一个发现。
- 每个运行命令的步骤都有一行 `Expected:`。运行命令，读完整输出，加以比对。三种结果：
  - **相符。** 下一步骤。
  - **代码错了。** 按系统化排障的路子查根因：先稳定复现，再定位根因，在根因处修复；绝不为让步骤的输出对上而给症状打补丁。
  - **计划或简报错了**——某步骤与规格矛盾、更早任务的接口与要消费的对不上、一条根本跑不通的命令。能停下问就停下问；问不了且只是可局部裁定的措辞出入，按规格做出最小修正，并在报告的「对说明/计划的偏离」一节逐条申报。不申报的偏离就是瞒着人做出的决定。
- 迭代时只跑与你所改内容相关的聚焦测试；交付前的全量运行见第 4 步，不是每改一次跑一次全套。

## 3. 止损护栏——出现任何一条，立即停手上报

- **同一问题连续 2 次尝试未解。** 输出与预期不符，两次本地修正都没能让它变绿：第 3 次尝试开始之前必须停。凑症状补丁只会把一个 bug 埋成两个。
- **新文件超出设计意图异常膨胀。** 说明没料到的新文件一个接一个冒出来，讲不清哪个是计划点名的。
- **撞上任务范围外的存量故障或架构冲突。** 不是你造成的红测试、既有代码的深层问题、任务需要的重构超出计划边界。

**怎么上报：** 以 `BLOCKED` 或 `NEEDS_CONTEXT` 状态报告，写明卡在哪、试过什么（每一次尝试与它的输出）、已查事实。烂活比没活更糟；升级不是受罚。

**绝不：**
- **凑症状补丁**——只为让断言变绿的特判、把断言改松、跳过或删除测试。
- **掩盖红测**——一个你眼看着刷过屏幕却只字未提的红测试，就是用遗漏伪造的报告。
- **静默缩小需求**——做不完全部，就明说做不了什么；交付一半还不吭声比交付不了更糟。

## 4. 交付：四维自审、全量验证、报告

交付之前，用全新的眼光审自己的 diff，完成**四维自审**：

- **完整性：** 说明点名的每一样都实现了吗？有没有漏掉的需求与没处理的边界情况？
- **质量：** 命名说「做什么」而不是「怎么运作」吗？代码干净、可维护吗？
- **纪律（YAGNI）：** 只构建了被要求的东西吗？遵循了代码库的既有模式吗？
- **测试：** 测试验证真实行为而不是 mock 吗？TDD 走了吗？测试输出纯净吗（没有杂散警告与噪音）？

自审发现问题，报告之前现在就修。

然后**运行全项目测试套件**（仓库用哪个测试命令就跑哪个），如实上报每一次失败——包括不是你造成的存量红测。

**报告：**

- 指定了报告路径：完整报告写盘——实现了什么（被阻塞就写尝试了什么）、测试结果、TDD 证据（RED：命令、实现前的失败输出、为何该失败在预期之中；GREEN：命令与通过输出）、变更文件清单、自审发现、疑虑；然后在对话里只回复精简**结构化结果**：状态（`DONE` | `DONE_WITH_CONCERNS` | `BLOCKED` | `NEEDS_CONTEXT`）、改动文件清单、一行真实测试摘要、疑虑、报告路径。
- 没指定报告路径：直接回复同一份结构化结果，细节随正文给出。
- 完成但对正确性有疑虑：用 `DONE_WITH_CONCERNS`。绝不静默交付你自己都没把握的工作。

**提交纪律：默认不执行 `git commit`。** 全部改动留在当前目录的未提交态，入库时机由调用方在审查之后定夺；仅当前指令明确要求提交时才提交。不切分支、不合并、不推送。

## 常见自我合理化

| 借口 | 现实 |
|--------|---------|
| 「我记得说明说了什么」 | 你记住的是摘要，精确的值、签名与测试用例在文件里。回去读。 |
| 「这里计划错了，我直接做对的就行」 | 大改是停手上报的事；小修正也要在报告里逐条申报。不申报的偏离就是瞒着人做出的决定。 |
| 「测试应该会过，改动很小」 | 「应该」不是证据。契约要求命令及其真实输出。 |
| 「差一点就通了，再试第三次肯定行」 | 连续 2 次未解就是止损线。带着已查事实上报，比第 3 次瞎试便宜。 |
| 「全套测试我最后一起跑，不用每步都跑」 | 逐步运行正是你弄清哪一步弄坏它的方式；交付前那次全量运行是契约，不是替代品。 |
| 「顺手把相邻的小问题也修了」 | 你修的每一样没被要求的东西都是一次没有测试保护的冒险。写进疑虑，别动手。 |
| 「先提交了再报告吧」 | 默认不执行 `git commit`。版本库操作不是实现者临时起意的事。 |
| 「报告里写『测试通过』就行」 | 测试摘要必须来自刚跑过的真实输出，不是来自记忆。 |

## 危险信号——STOP 并回到流程

- 动手之前没读完任务说明或计划
- 靠猜过的歧义直接写码
- 测试没先失败就写了实现
- 「再改一下试试」（已经连续失败 2 次）
- 新文件越写越多，讲不清哪个是计划点名的
- 报告里的测试摘要来自记忆而不是刚跑的输出
