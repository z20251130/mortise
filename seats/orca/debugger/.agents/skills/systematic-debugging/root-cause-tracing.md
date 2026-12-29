# 根因追溯

## 概览

bug 常常在调用栈深处才显形（git init 跑错了目录、文件创建到了错误的位置、数据库用错误的路径打开）。你的本能是在错误出现的地方修，但那是在治症状。

**核心原则：** 沿调用链反向追踪，直到找到最初的触发点，然后在源头修。

## 何时使用

```dot
digraph when_to_use {
    "Bug appears deep in stack?" [shape=diamond];
    "Can trace backwards?" [shape=diamond];
    "Fix at symptom point" [shape=box];
    "Trace to original trigger" [shape=box];
    "BETTER: Also add defense-in-depth" [shape=box];

    "Bug appears deep in stack?" -> "Can trace backwards?" [label="yes"];
    "Can trace backwards?" -> "Trace to original trigger" [label="yes"];
    "Can trace backwards?" -> "Fix at symptom point" [label="no - dead end"];
    "Trace to original trigger" -> "BETTER: Also add defense-in-depth";
}
```

**以下情况使用：**
- 错误发生在执行深处（不在入口点）
- 堆栈跟踪显示很长的调用链
- 不清楚无效数据从哪来
- 需要找出是哪个测试/代码触发了问题

## 追踪流程

### 1. 观察症状
```
Error: git init failed in ~/project/packages/core
```

### 2. 找到直接原因
**什么代码直接造成了这个？**
```typescript
await execFileAsync('git', ['init'], { cwd: projectDir });
```

### 3. 问：谁调用了它？
```typescript
WorkspaceManager.createSessionWorkspace(projectDir, sessionId)
  → called by Session.initializeWorkspace()
  → called by Session.create()
  → called by test at Project.create()
```

### 4. 继续向上追
**传进来的值是什么？**
- `projectDir = ''`（空字符串！）
- 空字符串作为 `cwd` 会解析成 `process.cwd()`
- 那是源代码目录！

### 5. 找到最初的触发点
**空字符串从哪来的？**
```typescript
const context = setupCoreTest(); // Returns { tempDir: '' }
Project.create('name', context.tempDir); // Accessed before beforeEach!
```

## 加堆栈跟踪

手动追不动时，加插桩：

```typescript
// Before the problematic operation
async function gitInit(directory: string) {
  const stack = new Error().stack;
  console.error('DEBUG git init:', {
    directory,
    cwd: process.cwd(),
    nodeEnv: process.env.NODE_ENV,
    stack,
  });

  await execFileAsync('git', ['init'], { cwd: directory });
}
```

**关键：** 在测试里用 `console.error()`（不要用 logger——可能不显示）

**运行并捕获：**
```bash
npm test 2>&1 | grep 'DEBUG git init'
```

**分析堆栈跟踪：**
- 找测试文件名
- 找到触发调用的行号
- 识别模式（同一个测试？同一个参数？）

## 找出造成污染的测试

如果某个东西在测试期间出现，但你不知道是哪个测试干的：

用本技能 `scripts/` 目录下的二分脚本 `find-polluter.sh`：

```bash
bash <本技能目录>/scripts/find-polluter.sh 'npm test' 'src/**/*.test.ts'
```

逐个跑测试，停在第一个污染源（第一个让工作区多出新文件的测试）。用法见脚本本身。

## 真实示例：空的 projectDir

**症状：** `.git` 被创建在了 `packages/core/`（源代码目录）

**追踪链：**
1. `git init` 跑在了 `process.cwd()` ← cwd 参数为空
2. WorkspaceManager 被调用时 projectDir 为空
3. Session.create() 传入了空字符串
4. 测试在 beforeEach 之前就访问了 `context.tempDir`
5. setupCoreTest() 起初返回 `{ tempDir: '' }`

**根因：** 顶层变量初始化时读到了空值

**修复：** 把 tempDir 改成 getter，在 beforeEach 之前被访问就抛错

**还加了纵深防御：**
- 层 1：Project.create() 校验目录
- 层 2：WorkspaceManager 校验非空
- 层 3：NODE_ENV 防护拒绝在 tmpdir 之外 git init
- 层 4：git init 之前记录堆栈跟踪

## 关键原则

```dot
digraph principle {
    "Found immediate cause" [shape=ellipse];
    "Can trace one level up?" [shape=diamond];
    "Trace backwards" [shape=box];
    "Is this the source?" [shape=diamond];
    "Fix at source" [shape=box];
    "Add validation at each layer" [shape=box];
    "Bug impossible" [shape=doublecircle];
    "NEVER fix just the symptom" [shape=octagon, style=filled, fillcolor=red, fontcolor=white];

    "Found immediate cause" -> "Can trace one level up?";
    "Can trace one level up?" -> "Trace backwards" [label="yes"];
    "Can trace one level up?" -> "NEVER fix just the symptom" [label="no"];
    "Trace backwards" -> "Is this the source?";
    "Is this the source?" -> "Trace backwards" [label="no - keeps going"];
    "Is this the source?" -> "Fix at source" [label="yes"];
    "Fix at source" -> "Add validation at each layer";
    "Add validation at each layer" -> "Bug impossible";
}
```

**绝不只修错误出现的地方。** 向上追溯，找到最初的触发点。

## 堆栈跟踪技巧

**在测试里：** 用 `console.error()` 不要用 logger——logger 可能被抑制
**在操作之前：** 在危险操作之前打日志，不要等它失败之后
**带上上下文：** 目录、cwd、环境变量、时间戳
**抓取堆栈：** `new Error().stack` 显示完整调用链

## 实战效果

来自一次调试会话（2025-10-03）：
- 通过 5 层追踪找到根因
- 在源头修复（getter 校验）
- 加了 4 层防御
- 1847 个测试通过，零污染
