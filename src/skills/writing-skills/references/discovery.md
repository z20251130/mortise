# 为被发现而编写 SKILL.md

属 writing-skills 的参考之一：SKILL.md 模板，以及如何给 skill 命名、写描述、定体量，让代理找得到它、读得进它。

## SKILL.md 结构

**frontmatter（YAML）：**
- 两个必需字段：`name` 与 `description`（全部受支持的字段见 [agentskills.io/specification](https://agentskills.io/specification)）
- 总计最多 1024 字符
- `name`：只用字母、数字和连字符（不用括号、特殊字符）
- `description`：第三人称，只描述何时使用（不描述它做什么）
  - 以『何时使用：』开头，聚焦触发条件
  - 写入具体的症状、情形与语境
  - **绝不概括 skill 的过程或工作流**（为什么，见下文「skill 发现优化」）
  - 可能的话控制在 500 字符以内

```markdown
---
name: Skill-Name-With-Hyphens
description: 何时使用：[具体的触发条件与症状]
---

# Skill Name

## Overview
这是什么？用 1-2 句话给出核心原则。

## When to Use
[仅当决策非显而易见时，放一个小的内联流程图]

用要点清单列出症状与使用场景
何时不适用

## Core Pattern (for techniques/patterns)
修改前后的代码对比

## Quick Reference
供快速扫读常见操作的表格或要点

## Implementation
简单模式直接内联代码
重型参考或可复用工具链接到单独文件

## Common Mistakes
会出什么问题 + 怎么修

## Real-World Impact (optional)
具体成效
```


## skill 发现优化（SDO）

**对发现至关重要：**未来的代理需要找得到你的 skill

### 1. 充实的 description 字段

**目的：**代理读 description 来决定面对给定任务要加载哪些 skill。让它能回答：「我现在该不该读这个 skill？」

**格式：**以『何时使用：』开头，聚焦触发条件

**关键：description = 何时使用，不是 skill 做什么**

description 只应描述触发条件。不要在 description 里概括 skill 的过程或工作流。

**为什么这很重要：**测试发现，当 description 概括了 skill 的工作流时，代理可能照着 description 走，而不去读完整的 skill 内容。一条写着「任务之间做代码审查」的 description，让代理只做了一次审查——尽管 skill 的流程图明确画了两次审查（先规格合规、后代码质量）。

后来把 description 改成只写「何时使用：执行带独立任务的实现计划」（不含工作流概括），代理就正确读了流程图，走完了两阶段审查流程。

**陷阱：**概括工作流的 description 会造出一条代理必然抄的捷径。skill 本体沦为代理跳过不读的文档。

```yaml
# ❌ 反例：概括了工作流——代理可能照它走，而不去读 skill
description: 何时使用：执行计划——逐个任务实现，任务之间做代码审查

# ❌ 反例：过程细节太多
description: 用于 TDD——先写测试、看它失败、写最小实现、再重构

# ✅ 正例：只写触发条件，没有工作流概括
description: 何时使用：在当前会话中执行带独立任务的实现计划

# ✅ 正例：只写触发条件
description: 何时使用：实现任何特性或修复 bug 时、编写实现代码之前
```

**内容：**
- 用具体的触发器、症状和情形来表明本 skill 适用
- 描述*问题*（竞态条件、行为不稳定）而不是*语言专属的症状*（setTimeout、sleep）
- 触发条件保持技术中立，除非 skill 本身就是绑定某项技术的
- 如果 skill 绑定某项技术，就在触发条件里明说
- 用第三人称书写（会被注入 system prompt）
- **绝不概括 skill 的过程或工作流**

```yaml
# ❌ 反例：太抽象、含糊，没说何时使用
description: 用于异步测试

# ❌ 反例：第一人称
description: 当异步测试很 flaky 的时候我可以帮你

# ❌ 反例：提了技术，但 skill 并不专属于它
description: 何时使用：测试用了 setTimeout/sleep 且很 flaky 时

# ✅ 正例：以『何时使用：』开头，描述问题，不含工作流
description: 何时使用：测试有竞态条件、时序依赖，或通过/失败不稳定时

# ✅ 正例：绑定技术的 skill，触发条件里明说
description: 何时使用：使用 React Router 并处理认证重定向时
```

### 2. 关键词覆盖

用代理会搜索的词：
- 错误消息："Hook timed out"、"ENOTEMPTY"、"race condition"
- 症状："flaky"、"hanging"、"zombie"、"pollution"
- 同义词："timeout/hang/freeze"、"cleanup/teardown/afterEach"
- 工具：实际命令、库名、文件类型

### 3. 见名知义的命名

**用主动语态，动词开头：**
- ✅ `creating-skills` 而不是 `skill-creation`
- ✅ `condition-based-waiting` 而不是 `async-test-helpers`

### 4. token 效率（关键）

**问题：**getting-started 这类高频引用的 skill 会加载进每一次对话。每个 token 都得省。

**目标字数：**
- getting-started 工作流：每个 <150 字
- 高频加载的 skill：总共 <200 字
- 其他 skill：<500 字（仍要精炼）

**技巧：**

**把细节挪到工具帮助里：**
```bash
# ❌ BAD: Document all flags in SKILL.md
search-conversations supports --text, --both, --after DATE, --before DATE, --limit N

# ✅ GOOD: Reference --help
search-conversations supports multiple modes and filters. Run --help for details.
```

**用交叉引用：**
```markdown
# ❌ 反例：重复工作流细节
搜索时，先展开一整套检索流程……
[20 行重复的指引]

# ✅ 正例：引用其他 skill
具体工作流见 [other-skill-name]，本 skill 不复述。
```

**压缩示例：**
```markdown
# ❌ 反例：啰嗦的示例（42 字）
你的人类伙伴：「我们之前在 React Router 里是怎么处理认证错误的？」
你：我去搜一下 React Router 认证错误的处理模式，先列关键词再逐个候选文件看。
[展开检索计划 → 逐一看 → 汇总]

# ✅ 正例：极简示例（20 字）
伙伴：「React Router 的认证错误之前怎么处理的？」
你：搜索中……
[检索 → 综合]
```

**消灭冗余：**
- 不要重复交叉引用的 skill 里已有的内容
- 不要解释命令本身就能看明白的东西
- 同一个模式不要放多个示例

**验证：**
```bash
wc -w skills/path/SKILL.md
# getting-started workflows: aim for <150 each
# Other frequently-loaded: aim for <200 total
```

**按你做的事或核心洞见来命名：**
- ✅ `condition-based-waiting` 优于 `async-test-helpers`
- ✅ `using-skills` 而不是 `skill-usage`
- ✅ `flatten-with-flags` 优于 `data-structure-refactoring`
- ✅ `root-cause-tracing` 优于 `debugging-techniques`

**动名词（-ing）很适合过程类 skill：**
- `creating-skills`、`testing-skills`、`debugging-with-logs`
- 主动语态，描述你正在做的动作

### 5. 交叉引用其他 skill

**编写会引用其他 skill 的文档时：**

只写 skill 名，并带上明确的要求标记：
- ✅ 好：`**REQUIRED SUB-SKILL:** Use test-driven-development`
- ✅ 好：`**REQUIRED BACKGROUND:** You MUST understand systematic-debugging`
- ❌ 坏：`See skills/testing/test-driven-development`（看不出是不是必需）
- ❌ 坏：`@skills/testing/test-driven-development/SKILL.md`（强制加载，烧上下文）

**为什么不用 @ 链接：**`@` 语法会立刻强制加载文件，还没用到就先烧掉 200k+ 上下文。
