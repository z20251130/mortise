# 基于条件的等待

## 概览

flaky 测试常常用拍脑袋的延时去猜时序。这制造出竞态条件：测试在快机器上通过，在负载下或 CI 里却失败。

**核心原则：** 等你真正关心的那个条件，而不是猜它要花多久。

## 何时使用

```dot
digraph when_to_use {
    "Test uses setTimeout/sleep?" [shape=diamond];
    "Testing timing behavior?" [shape=diamond];
    "Document WHY timeout needed" [shape=box];
    "Use condition-based waiting" [shape=box];

    "Test uses setTimeout/sleep?" -> "Testing timing behavior?" [label="yes"];
    "Testing timing behavior?" -> "Document WHY timeout needed" [label="yes"];
    "Testing timing behavior?" -> "Use condition-based waiting" [label="no"];
}
```

**以下情况使用：**
- 测试里有拍脑袋的延时（`setTimeout`、`sleep`、`time.sleep()`）
- 测试 flaky（有时通过，负载下失败）
- 测试并行跑时超时
- 等异步操作完成

**以下情况不要用：**
- 测的就是真实时序行为（防抖、节流间隔）
- 确实要用拍脑袋的超时，务必记录 WHY

## 核心模式

```typescript
// ❌ BEFORE: Guessing at timing
await new Promise(r => setTimeout(r, 50));
const result = getResult();
expect(result).toBeDefined();

// ✅ AFTER: Waiting for condition
await waitFor(() => getResult() !== undefined);
const result = getResult();
expect(result).toBeDefined();
```

## 常用模式

| 场景 | 模式 |
|----------|---------|
| 等事件 | `waitFor(() => events.find(e => e.type === 'DONE'))` |
| 等状态 | `waitFor(() => machine.state === 'ready')` |
| 等数量 | `waitFor(() => items.length >= 5)` |
| 等文件 | `waitFor(() => fs.existsSync(path))` |
| 复杂条件 | `waitFor(() => obj.ready && obj.value > 10)` |

## 实现

通用轮询函数：
```typescript
async function waitFor<T>(
  condition: () => T | undefined | null | false,
  description: string,
  timeoutMs = 5000
): Promise<T> {
  const startTime = Date.now();

  while (true) {
    const result = condition();
    if (result) return result;

    if (Date.now() - startTime > timeoutMs) {
      throw new Error(`Timeout waiting for ${description} after ${timeoutMs}ms`);
    }

    await new Promise(r => setTimeout(r, 10)); // Poll every 10ms
  }
}
```

完整实现及领域专属辅助函数（`waitForEvent`、`waitForEventCount`、`waitForEventMatch`）见本目录下的 `condition-based-waiting-example.ts`，来自一次真实调试会话。

## 常见错误

**❌ 轮询太快：** `setTimeout(check, 1)`——浪费 CPU
**✅ 修正：** 每 10ms 轮询一次

**❌ 没有超时：** 条件永远不满足就永远循环
**✅ 修正：** 总是带上超时和清晰的错误

**❌ 数据过期：** 在循环之前缓存状态
**✅ 修正：** 在循环内调 getter 拿新鲜数据

## 什么时候拍脑袋的超时才是对的

```typescript
// Tool ticks every 100ms - need 2 ticks to verify partial output
await waitForEvent(manager, 'TOOL_STARTED'); // First: wait for condition
await new Promise(r => setTimeout(r, 200));   // Then: wait for timed behavior
// 200ms = 2 ticks at 100ms intervals - documented and justified
```

**要求：**
1. 先等触发条件
2. 基于已知的时序（不是猜）
3. 注释说明 WHY

## 实战效果

来自一次调试会话（2025-10-03）：
- 修好了 3 个文件里的 15 个 flaky 测试
- 通过率：60% → 100%
- 执行时间：快了 40%
- 不再有竞态条件
