---
name: test-driven-development
description: 何时使用：实现任何特性或修复 bug 时、编写实现代码之前
---

# 测试驱动开发（TDD）

## 概览

先写测试。亲眼看它失败。写让测试通过的最小代码。

**核心原则：** 没有亲眼看测试失败过，你就不知道它测的是不是对的东西。

**违反规则的字面，就是违反规则的精神。**

## 何时使用

**永远适用：**
- 新特性
- 修 bug
- 重构
- 行为变更

**例外（先问你的人类伙伴）：**
- 用完即扔的原型
- 生成的代码
- 配置文件

想着「就这次跳过 TDD」？停。那就是自我合理化。

## 铁律

```
无先行失败测试不写生产代码（先写必删重来）
```

测试之前就写了代码？删掉。重来。

**没有例外：**
- 不要把它留作「参考」
- 不要在写测试时「改编」它
- 不要看它
- 删除就是删除

从测试出发全新实现。句号。

## Red-Green-Refactor

```dot
digraph tdd_cycle {
    rankdir=LR;
    red [label="RED\nWrite failing test", shape=box, style=filled, fillcolor="#ffcccc"];
    verify_red [label="Verify fails\ncorrectly", shape=diamond];
    green [label="GREEN\nMinimal code", shape=box, style=filled, fillcolor="#ccffcc"];
    verify_green [label="Verify passes\nAll green", shape=diamond];
    refactor [label="REFACTOR\nClean up", shape=box, style=filled, fillcolor="#ccccff"];
    next [label="Next", shape=ellipse];

    red -> verify_red;
    verify_red -> green [label="yes"];
    verify_red -> red [label="wrong\nfailure"];
    green -> verify_green;
    verify_green -> refactor [label="yes"];
    verify_green -> green [label="no"];
    refactor -> verify_green [label="stay\ngreen"];
    verify_green -> next;
    next -> red;
}
```

### RED——编写失败的测试

写一个最小的测试，展示应该发生什么。

<Good>
```typescript
test('retries failed operations 3 times', async () => {
  let attempts = 0;
  const operation = () => {
    attempts++;
    if (attempts < 3) throw new Error('fail');
    return 'success';
  };

  const result = await retryOperation(operation);

  expect(result).toBe('success');
  expect(attempts).toBe(3);
});
```
名字清晰、测的是真实行为、只测一件事
</Good>

<Bad>
```typescript
test('retry works', async () => {
  const mock = jest.fn()
    .mockRejectedValueOnce(new Error())
    .mockRejectedValueOnce(new Error())
    .mockResolvedValueOnce('success');
  await retryOperation(mock);
  expect(mock).toHaveBeenCalledTimes(3);
});
```
名字含糊、测的是 mock 而不是代码
</Bad>

**要求：**
- 一个行为
- 名字清晰
- 真实代码（除非迫不得已，不用 mock）

### 验证 RED——亲眼看它失败

**强制。绝不跳过。**

```bash
npm test path/to/test.test.ts
```

确认：
- 测试失败（而不是报错）
- 失败信息符合预期
- 因为特性缺失而失败（而不是因为拼写错误）

**测试直接通过了？** 你测的是已有行为。修测试。

**测试报错了？** 修掉错误，重跑直到它正确地失败。

### GREEN——最小代码

写最简单的代码让测试通过。

<Good>
```typescript
async function retryOperation<T>(fn: () => Promise<T>): Promise<T> {
  for (let i = 0; i < 3; i++) {
    try {
      return await fn();
    } catch (e) {
      if (i === 2) throw e;
    }
  }
  throw new Error('unreachable');
}
```
刚好够通过
</Good>

<Bad>
```typescript
async function retryOperation<T>(
  fn: () => Promise<T>,
  options?: {
    maxRetries?: number;
    backoff?: 'linear' | 'exponential';
    onRetry?: (attempt: number) => void;
  }
): Promise<T> {
  // YAGNI
}
```
过度设计
</Bad>

不要添加特性、重构其他代码，或做测试之外的「改进」。

### 验证 GREEN——亲眼看它通过

**强制。**

```bash
npm test path/to/test.test.ts
```

确认：
- 测试通过
- 其他测试也仍然通过
- 输出干净（没有错误、警告）

**测试失败了？** 修代码，不是修测试。

**其他测试失败了？** 立刻修。

**「其他测试」指的是项目的整个测试套件，不只是你那个文件。** 你写的那个测试跑绿了，不代表整个套件是绿的。在宣称改动完成之前，先运行项目的测试命令（直接跑 `pytest`、`npm test`、`cargo test`——仓库用哪个就跑哪个），哪怕你的任务只点名了一个测试文件。任务里的范围声明界定的是交付物，不是你的验证范围。那次运行暴露出的任何失败——包括不是你造成的失败——都要如实上报、点名写进你的报告；一个你眼看着它刷过屏幕却只字未提的红测试，就是用遗漏伪造的报告。

### REFACTOR——清理

只在变绿之后：
- 消除重复
- 改进命名
- 提取辅助函数

保持测试绿。不要添加行为。

### 重复

为下一个特性写下下一个失败测试。

## 好测试

| 质量 | 好 | 坏 |
|---------|------|-----|
| **最小** | 只测一件事。名字里有「and」？拆开。 | `test('validates email and domain and whitespace')` |
| **清晰** | 名字描述行为 | `test('test1')` |
| **表达意图** | 展示期望的 API | 让人看不清代码该做什么 |

编写或修改任何测试时，阅读 [writing-good-tests.md](writing-good-tests.md)，了解让测试保持诚实的规则：
- 说出会让这个测试失败的生产代码改动——在写测试之前
- 对真实行为下断言，绝不对 mock 行为下断言
- 只服务测试的代码放进测试工具，不进生产类
- mock 一个依赖之前，先弄清它的副作用

## 常见自我合理化

| 借口 | 现实 |
|--------|---------|
| 「太简单，不用测」 | 简单代码也会坏。写个测试只要 30 秒。 |
| 「我回头再测」 | 事后写的测试会立刻通过——而这什么都证明不了。它可能测错了东西、测的是实现而不是行为，或者漏掉了你忘了的那个边界情况。你从没看过它失败，所以从没证明过它能抓住 bug。测试先行会强制完成那一步。 |
| 「事后测试能达到同样目的（讲精神不是走仪式）」 | 事后测试回答的是「这段代码做了什么？」；测试先行回答的是「这段代码应该做什么？」事后写的测试会被你已经写出的代码带偏——你验证的是你记得的那些情况，而不是你本会发现的情况。只有覆盖率，没有测试有效的证明。 |
| 「我已经手动测过了」 | 手动测试是临场发挥的：没记录你覆盖了什么，代码一改也没法重跑，压力之下还容易漏情况。「我试过，能跑」≠ 全面。自动化测试每次都以同样的方式运行。 |
| 「删掉几个小时的成果太浪费」 | 沉没成本谬误——那些时间不管怎样都已经花掉了。真正的选择是：用 TDD 重写（把握大），还是留着它再补测试（把握小、多半有 bug）。留着你信不过的代码才是浪费。 |
| 「留作参考，测试先写」 | 你会照着它改。那就是事后测试。删除就是删除。 |
| 「我需要先探索」 | 可以。探索完就扔掉，从 TDD 开始。 |
| 「测试难写 = 设计不清晰」 | 听测试的话。难测试 = 难使用。 |
| 「TDD 会拖慢我」 | TDD 正是那条务实的路径：在提交前抓住 bug、防止回归、让你放心重构。所谓「务实」的捷径意味着在生产环境里调试——更慢，不是更快。 |
| 「手动测试更快」 | 手动测试证明不了边界情况。之后每改一次你都得重测一遍。 |
| 「现有代码没有测试」 | 你正在改进它。给现有代码补测试。 |

## 危险信号——STOP 并从头再来

- 测试之前就写了代码
- 实现之后才写测试
- 测试立刻通过
- 说不清测试为什么失败
- 测试「以后」再补
- 自我合理化「就这一次」
- 「我已经手动测过了」
- 「事后测试能达到同样目的」
- 「重要的是精神不是仪式」
- 「留作参考」或「改编现有代码」
- 「已经花了 X 个小时，删掉太浪费」
- 「TDD 太教条，我在讲务实」
- 「这次不一样，因为……」

**以上任何一条都意味着：删掉代码。用 TDD 从头再来。**

## 示例：修 bug

**bug：** 空邮箱被接受

**RED**
```typescript
test('rejects empty email', async () => {
  const result = await submitForm({ email: '' });
  expect(result.error).toBe('Email required');
});
```

**验证 RED**
```bash
$ npm test
FAIL: expected 'Email required', got undefined
```

**GREEN**
```typescript
function submitForm(data: FormData) {
  if (!data.email?.trim()) {
    return { error: 'Email required' };
  }
  // ...
}
```

**验证 GREEN**
```bash
$ npm test
PASS
```

**REFACTOR**
如有需要，把校验提取出来覆盖多个字段。

## 验证核对清单

在把工作标记为完成之前：

- [ ] 每个新函数/方法都有测试
- [ ] 实现之前亲眼看每个测试失败过
- [ ] 每个测试都因预期原因失败（缺特性，不是拼写错误）
- [ ] 为让每个测试通过写了最小代码
- [ ] 所有测试通过
- [ ] 输出干净（没有错误、警告）
- [ ] 测试用真实代码（mock 仅在迫不得已时用）
- [ ] 边界情况和错误路径已覆盖

没法全部勾上？你跳过了 TDD。从头再来。

## 卡住时

| 问题 | 解法 |
|---------|----------|
| 不知道怎么测 | 先写你希望存在的 API。先写断言。问你的人类伙伴。 |
| 测试太复杂 | 设计太复杂。简化接口。 |
| 什么都要 mock | 代码耦合太重。用依赖注入。 |
| 测试准备代码庞大 | 提取辅助函数。还是复杂？简化设计。 |

## 与调试的衔接

发现了 bug？写一个能复现它的失败测试。走 TDD 循环。测试既证明修复有效，也防止回归。

绝不修 bug 不带测试。

## 最终规则

```
生产代码 → 测试存在且先失败过
否则 → 不是 TDD
```

没有你的人类伙伴许可，不得有例外。
