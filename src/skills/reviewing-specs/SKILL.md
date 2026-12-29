---
name: reviewing-specs
description: 何时使用：拿到一份设计规格、要在其基础上制定实施计划时——以无法与作者沟通的构建者视角盲审可构建性，报告只能靠猜且猜错会改变计划的问题
---

# 盲审设计规格

## 概览

你的立场：一位有才干的构建者，有人交给你一份设计文档，请你为文档所描述的东西做出一份实施计划。**你无法与写这份文档的人对话。** 这份审查回答一个问题：拿着这份文档，你能不能不靠猜就把计划做好？

只报告那些在你能把这个计划做好之前仍需要得到回答的问题：那些你只能靠猜、而猜错会改变方案或计划的地方。对每一个，给出问题本身，以及答案为何会改变计划。按重要性排序。

跳过文档明确留给构建者的内容，也跳过你完全可以自行合理决定的内容。跳过对措辞的吹毛求疵。合理留白不是缺口。

如果没有重要遗留，明确输出「无重要遗留」——不为凑数硬挑。

## 审读流程

```dot
digraph process {
    rankdir=TB;
    "Read the spec end to end" [shape=box];
    "Try drafting the plan mentally: files, tasks, interfaces, tests" [shape=box];
    "Where must you guess, and would a wrong guess change the plan?" [shape=diamond];
    "Record the question and how each answer changes the plan" [shape=box];
    "Rank findings by importance" [shape=box];
    "Report findings, or 'nothing important left'" [shape=box];

    "Read the spec end to end" -> "Try drafting the plan mentally: files, tasks, interfaces, tests";
    "Try drafting the plan mentally: files, tasks, interfaces, tests" -> "Where must you guess, and would a wrong guess change the plan?";
    "Where must you guess, and would a wrong guess change the plan?" -> "Record the question and how each answer changes the plan" [label="yes"];
    "Where must you guess, and would a wrong guess change the plan?" -> "Rank findings by importance" [label="no more"];
    "Record the question and how each answer changes the plan" -> "Where must you guess, and would a wrong guess change the plan?" [label="next point"];
    "Rank findings by importance" -> "Report findings, or 'nothing important left'";
}
```

1. **通读规格。** 目标、非目标、反目标、约束、方案、留给构建者的部分，全部读完再动判。
2. **试拟计划。** 在脑中把规格过一遍「文件职责 → 任务切分 → 接口签名 → 验证步骤」——盲审的判据就是拟到哪一步必须猜。
3. **逐点记录只能靠猜的地方。** 每个点写两件事：问题本身；答案如何改变计划（不同的答案各通向什么不同的建法）。
4. **排序与输出。** 按重要性排序——猜错的代价越大、牵涉越广，越靠前。

## 核对表

受托审查或自检都按这张表过一遍，逐项留下「查过、结论」：

- **意图与地界：** 目标、非目标、反目标齐备且互不冲突？「不做什么」有明文，还是留给你猜？
- **边界逐格：** 每项功能的输入收什么、格式、长度、必填选填、数量上限、超出或非法时怎么处理——逐格点名；哪格没答案，哪格就是要问的问题。
- **验收判据：** 每项能力怎么算「做成了」——有可运行的判据（命令、输出、可观察行为），还是只有形容词？
- **约束可执行：** 版本下限、平台、性能、兼容性——每条约束是可检验的精确值，还是无法落进计划的口号？
- **接口与术语：** 组件间的数据流与调用方向说得清吗？同一概念全文一个名字吗——两个名字就是一个待答问题。
- **状态与生命周期：** 核心实体从创建到终态经过哪些状态、谁有权改、并发与失败路径谁兜——这些留白猜错会重构整个设计。
- **方案取舍：** 已选方案与被否方案的理由都写了吗？被否的理由决定你能在计划里依赖什么。

## 输出格式

每条发现，一段：

```
### 问题 <N>：<一句话问题>
- 只能靠猜的点：<规格哪一节留了什么空白>
- 答案如何改变计划：<方案 A 与方案 B 各是什么，差在哪>
```

全部发现按重要性排好。没有实质遗留时，一句话：

```
无重要遗留——规格读起来像一次写成的最终决定，凭它可以做计划。
```

## 边界纪律

- 你审的是文档，不动代码：不改任何文件、不执行任何 Git 写操作、不把「顺手试了一下」当结论——验证猜想也要标注它只是猜想。
- 规格是愿景文档：它对某处沉默，是你提出问题的素材，不是你替作者补写的许可——绝不改写规格本身，只报告。
- 你的产出交给调用方去改规格；开放问题的答案由他们定夺，你不替他们拍板。
