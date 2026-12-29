# 纵深防御校验

## 概览

修一个由无效数据造成的 bug 时，在一个地方加校验感觉就够了。但那一处检查会被不同的代码路径、重构或 mock 绕过。

**核心原则：** 在数据经过的每一层都做校验。让 bug 在结构上不可能发生。

## 为什么要多层

单点校验：「我们把 bug 修好了」
多层校验：「我们让 bug 不可能发生」

不同的层抓不同的情况：
- 入口校验抓住大多数 bug
- 业务逻辑抓住边界情况
- 环境防护阻止特定上下文中的危险
- 调试日志在其他层失守时派上用场

## 四个层

### 层 1：入口点校验
**目的：** 在 API 边界拒绝明显无效的输入

```typescript
function createProject(name: string, workingDirectory: string) {
  if (!workingDirectory || workingDirectory.trim() === '') {
    throw new Error('workingDirectory cannot be empty');
  }
  if (!existsSync(workingDirectory)) {
    throw new Error(`workingDirectory does not exist: ${workingDirectory}`);
  }
  if (!statSync(workingDirectory).isDirectory()) {
    throw new Error(`workingDirectory is not a directory: ${workingDirectory}`);
  }
  // ... proceed
}
```

### 层 2：业务逻辑校验
**目的：** 确保数据对这个操作来说说得通

```typescript
function initializeWorkspace(projectDir: string, sessionId: string) {
  if (!projectDir) {
    throw new Error('projectDir required for workspace initialization');
  }
  // ... proceed
}
```

### 层 3：环境防护
**目的：** 阻止特定上下文中的危险操作

```typescript
async function gitInit(directory: string) {
  // In tests, refuse git init outside temp directories
  if (process.env.NODE_ENV === 'test') {
    const normalized = normalize(resolve(directory));
    const tmpDir = normalize(resolve(tmpdir()));

    if (!normalized.startsWith(tmpDir)) {
      throw new Error(
        `Refusing git init outside temp dir during tests: ${directory}`
      );
    }
  }
  // ... proceed
}
```

### 层 4：调试插桩
**目的：** 抓住上下文留作取证

```typescript
async function gitInit(directory: string) {
  const stack = new Error().stack;
  logger.debug('About to git init', {
    directory,
    cwd: process.cwd(),
    stack,
  });
  // ... proceed
}
```

## 应用这个模式

发现 bug 时：

1. **追踪数据流** - 坏值从哪里产生？在哪里被使用？
2. **画出所有检查点** - 列出数据经过的每一个点
3. **在每一层加校验** - 入口、业务、环境、调试
4. **测每一个层** - 试着绕过层 1，验证层 2 能抓住它

## 来自会话的例子

bug：空的 `projectDir` 导致 `git init` 跑进源代码目录

**数据流：**
1. 测试准备 → 空字符串
2. `Project.create(name, '')`
3. `WorkspaceManager.createWorkspace('')`
4. `git init` 跑在了 `process.cwd()`

**加的四个层：**
- 层 1：`Project.create()` 校验非空/存在/可写
- 层 2：`WorkspaceManager` 校验 projectDir 非空
- 层 3：`WorkspaceManager` 在测试中拒绝 tmpdir 之外的 git init
- 层 4：git init 之前记录堆栈跟踪

**结果：** 1847 个测试全部通过，bug 再也无法复现

## 关键洞见

四个层都不可少。测试期间，每一层都抓住了其他层漏掉的 bug：
- 不同的代码路径绕过了入口校验
- mock 绕过了业务逻辑检查
- 不同平台上的边界情况需要环境防护
- 调试日志定位出结构性的误用

**不要在一个校验点就止步。** 在每一层都加检查。
