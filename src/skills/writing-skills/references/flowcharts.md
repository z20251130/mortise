# skill 中的流程图

属 writing-skills 的参考之一。

## 流程图的用法

```dot
digraph when_flowchart {
    "Need to show information?" [shape=diamond];
    "Decision where I might go wrong?" [shape=diamond];
    "Use markdown" [shape=box];
    "Small inline flowchart" [shape=box];

    "Need to show information?" -> "Decision where I might go wrong?" [label="yes"];
    "Decision where I might go wrong?" -> "Small inline flowchart" [label="yes"];
    "Decision where I might go wrong?" -> "Use markdown" [label="no"];
}
```

**流程图只用于：**
- 非显而易见的决策点
- 你可能过早停下的过程循环
- 「该用 A 还是 B」的决策

**绝不把流程图用于：**
- 参考材料 → 用表格、列表
- 代码示例 → 用 Markdown 代码块
- 线性指令 → 用编号列表
- 没有语义的标签（step1、helper2）

graphviz 风格规则见本目录的 `graphviz-conventions.dot`。

