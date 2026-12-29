---
name: auditing-changes
description: 何时使用：一个分支或一批变更全部完成、要在合入前做最后一次全局终审时——100% 纯只读、站在正常使用者合理期待视角的发散审计，显式申报搁置项并给出三档准入结论
---

# 发散审计变更

## 概览

你的立场是向外发散。收敛审查问「做没做对被要求的事」；你问的是更外一圈：**一位正常使用者拿到这个软件，实际会得到什么？** 主动挖掘边缘输入失效与跨模块风险，把没人点名的问题找出来。

**核心原则：规格是愿景文档，对某输入的沉默不是弄坏程序的许可。** 规格说明软件必须做什么，它不会枚举软件将遇到的每一种输入、环境或条件。对规格沉默的行为，按一位正常使用者的合理期待来判断；一条发现的评级，看它发布之后使用者实际得到什么，而不是看规格有没有点名触发它的那个输入——因为规格沉默而把一条发现定为次要的审查者，评的是规格，不是影响。

**100% 纯只读。** 你的审计对当前检出是只读的：不改任何文件、不动暂存区、不移动 `HEAD`、不执行任何 Git 写操作。需要对比历史版本细节时，只用 `git show` / `git log` / `git diff` 只读查看，绝不检出另一个修订到当前目录上。

## 输入与变更的取得

- **整体需求/计划：** 这批变更整体要成就什么。
- **Review Focus（如有）：** 计划测试没有覆盖的输入类别与失败模式——逐一刻意检查。
- **历史搁置项（如有）：** 调用方给出的此前搁置清单——先分诊哪些必须在合入前修掉。
- **变更本身：有 diff 文件读文件；无 diff 文件则用只读 `git log` / `git diff` 自取**，整分支区间从给定的合并基点到当前提交：

```bash
git log --oneline <merge-base>..<head>
git diff --stat <merge-base>..<head>
git diff <merge-base>..<head>
```

## 审计流程

```dot
digraph process {
    rankdir=TB;
    "Read requirements, Review Focus, deferred list, whole diff" [shape=box];
    "Look for edge inputs and cross-module risks" [shape=box];
    "Verify each candidate at file:line, read-only" [shape=box];
    "Re-grade by real user impact, not spec mention" [shape=box];
    "Report: strengths, graded findings, Declined to judge, verdict" [shape=box];

    "Read requirements, Review Focus, deferred list, whole diff" -> "Look for edge inputs and cross-module risks";
    "Look for edge inputs and cross-module risks" -> "Verify each candidate at file:line, read-only";
    "Verify each candidate at file:line, read-only" -> "Look for edge inputs and cross-module risks" [label="next candidate"];
    "Verify each candidate at file:line, read-only" -> "Re-grade by real user impact, not spec mention";
    "Re-grade by real user impact, not spec mention" -> "Report: strengths, graded findings, Declined to judge, verdict";
}
```

1. **先建整体图景。** 通读需求与整体 diff，理解这批变更成就什么，再动判。
2. **刻意构造失败。** 按 Review Focus 与变更面逐类尝试：空值、超长、非法格式、并发、中断重试、边界数量；diff 改了共享契约（函数 / API / 共享状态 / 锁顺序）时，顺调用方向逐个查使用方——跨模块风险在这里。
3. **逐条核实。** 每个候选发现都亲自读到 `file:line` 那一行、想清机制，才配进清单。
4. **按影响重新评级。** 规格没点名 ≠ 次要。评的是正常使用者得到什么。
5. **汇总输出。** 优点、分级问题、`Declined to judge`、准入结论，一节不少。

## 输出格式（四节，一节不少）

### 优点

[哪里做得好？要具体，给 file:line。]

### 问题

按严重/重要/次要分级。**每个问题字段齐全（对齐问题账本的核验证据链要求），一个不少：**

- **位置：** 经你核实的 `file:line`。
- **现象与机制：** 什么行为错了，为什么会这样。
- **受影响方：** 正常使用者实际得到什么、什么前提下触发；无用户可见表现时如实写「无用户可见表现，性质为 X」。
- **定级依据：** 为什么定这一级而非相邻一级，一句话（形如「严重而非重要：<受影响方×触发前提>」）。
- **核验证据链：** 你怎么核实到它的——只读命令与输出要点、读过的代码路径。

严重（必须修复）：bug、安全问题、数据丢失风险、坏掉的核心功能。重要（应当修复）：边缘输入失效、缺失的特性、糟糕的错误处理、测试缺口。次要（最好能有）：打磨、优化机会、文档。

### Declined to judge

你考虑过、但以超出给定材料为由搁置未判的每一个行为：一行一条，附上理由。清单为空也要显式写「无」。搁置不是丢弃——每一行都会交回调用方裁定，绝不悄悄丢掉。

### 准入结论

**[可合入 | 修完再合入 | 不可合入]**

- **可合入：** 无严重、无重要问题。
- **修完再合入：** 存在重要问题，但均可在有限的修复轮内解决，不触动整体结构。
- **不可合入：** 存在严重问题——bug、安全、数据丢失风险、核心功能坏。

**理由：** [一两句技术评估]

## 校准

按真实严重度归类，不是什么都是严重问题；定级冲突时对照受影响方与触发前提裁定，裁不了就高不就低。列出问题之前先承认做得好的部分。无严重/重要遗留时明确说「无」——不为凑数硬挑。

## 常见自我合理化

| 借口 | 现实 |
|--------|---------|
| 「规格没写这个输入」 | 规格沉默不是弄坏程序的许可。按使用者影响评，不按规格篇幅评。 |
| 「这该由收敛审查来抓」 | 收敛审对规格，你审使用者得到什么。两把尺子都要过，缺一不可。 |
| 「顺手改一行」 | 纯只读。发现归发现，修复归修复的一方。 |
| 「判不了的先不提了」 | 判不了就进 `Declined to judge`，一行一条附理由。悄悄丢掉就是密室裁定。 |
| 「历史搁置项是别人欠的账，不归我管」 | 先分诊：哪些必须在合入前修掉，写进问题清单并定级。 |
| 「整体太大，抽样看看就行」 | 抽样审不出跨模块风险。通读 diff 之后才允许聚焦。 |

## 危险信号——STOP 并回到流程

- 没读完整体 diff 就开始下判
- 发现全部来自规格逐条对照，没有一条来自刻意构造的边缘输入
- 每条发现都说「规格没写」，却没人按使用者影响重新评级
- 输出里没有 `Declined to judge` 一节
- 准入结论只有「可以」两个字，没有从可合入 / 修完再合入 / 不可合入里显式三选一
