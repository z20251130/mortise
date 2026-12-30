# harness 模板加「最终消息」规则（所有岗位生效）— 短篇设计规格

## 意图与缘由

宿主（Orca）会把工具调用之前写的正文折叠进「工作了 X 秒」，业主只看得到每个回合的最后一条消息。2026-12-30 需求梳理师因此连续多轮「答非所问」——回答、提问、证据都写在了业主看不到的地方。Mortise 的 9 个岗位都以 `using-mortise` 开场，它由单一模板 `src/harness/using-mortise.md.tmpl` 渲染；在模板里加一条纪律，全岗位同时生效。

## 目标、非目标与反目标

### 目标

1. `src/harness/using-mortise.md.tmpl` 加入规则：「流程优先铁律」段末尾一句 + 「危险信号」表一行，要求回答、提问与证据一律写进最终消息。
2. `src/skills/verification-before-completion/SKILL.md` 第五步「携带证据陈述」改为「在最终消息里携带证据陈述」，与模板呼应。
3. 重建后 9 个岗位包的 `using-mortise` 同步；`bash tests/run-all.sh` 全绿，`python3 scripts/build.py --check` 零漂移。

### 非目标

- 不改任何岗位章程（负责内容是 Orca 专属内容，200 字上限，统筹官已 190）。
- 不碰宿主的折叠行为，不为不属于 Mortise 的 Bot 做任何事。
- 不改 `using-mortise` 的 frontmatter（`name`、`description` 不变）与其他段落。

### 反目标

即使测试全绿，出现以下任一仍视为失败：

1. 新增措辞触发平台词守卫（`src/harness/` 禁 `orca`、`关联项目`、`SOUL.md`、`岗位包`、`seats/orca`）、会话路由词守卫（禁 `--chat`、`home chat`）或净化词表（`模型`、`档`、`hone`、`worktree`、子代理词等）。
2. 技能 frontmatter 的 `description` 发生变化（技能检索描述漂移）。
3. 手改 `seats/**`。

## 方案

- **采用**：改 harness 模板一处 + 完工闸门技能一句；构建后全岗位生效，下一个新会话起按新规矩走（已开着的会话要 `/clear` 或新开才重读）。
- **否决「改 9 个岗位章程」**：章程是 Orca 专属、有 200 字上限、统筹官已 190 加不下；且章程不是技能守卫的扫描范围，容易写出平台词。
- **否决「只改 `verification-before-completion`」**：它是完工前的闸门，不是开场必读，覆盖不到「回答与提问写在哪」。

## 详细设计

1. `src/harness/using-mortise.md.tmpl`「流程优先铁律」段末尾加一句：

   > 回答、提问与证据一律写进最终消息：工具调用之前写的文字会被宿主折叠，业主只看得到最后一条消息。

2. 同文件「危险信号」表末尾加一行：

   | 念头 | 现实 |
   |---|---|
   | 「正文写在工具调用前面，最后一句带过就行」 | 宿主会折叠工具调用前的文字，业主只看得到最后一条消息；回答、提问与证据一律写进最终消息。 |

3. `src/skills/verification-before-completion/SKILL.md`：第五步「携带证据陈述」改为「在最终消息里携带证据陈述」，正文对应处同步（如有 references 同步）。
4. 测试：`tests/test_isolation_and_harnesses.py` 新增断言——9 个 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 都含「写进最终消息」；平台词、净化词与 frontmatter 预算由现有守卫覆盖。

## 约束

- 只改 `src/`，不手改 `seats/`；新增文字两句，不含任何守卫禁词。
- `using-mortise` frontmatter 不变；`name + description` 仍 ≤ 1024。
- 与需求 20261230173439（一键安装）互不依赖：那个加 `seats/orca/manifest.json`，这个改各岗位包内的 `using-mortise`，先后顺序不限。

## 留给构建者的部分

测试方法名；`verification-before-completion` 正文里同步措辞的位置。

## 验收判据

1. `python3 scripts/build.py && python3 scripts/build.py --check` 退出 0，stdout 含 `构建完成：9 个岗位包` 与 `check 通过`。
2. `bash tests/run-all.sh` 退出 0，stdout 含 `ALL GREEN`。
3. 9 个 `seats/orca/*/.agents/skills/using-mortise/SKILL.md` 均含「写进最终消息」，且全文不含 `orca`（大小写不敏感）。
4. 人工抽查：任选一个岗位新开会话提一个问题，回答正文出现在最终消息里，而非只在「工作了 X 秒」折叠区。

## 定稿核对单

- 走查：维护者改模板 → 构建 → 测试绿；含禁词 → 守卫红；改了 frontmatter → 预算/描述测试红；忘了重建 → `--check` 红。各岔路有答案。
- 对照：目标 1–3 均在详细设计 1–4 与验收 1–4 有落点；正文未出现改章程、改宿主、改 frontmatter。
- 边界：新增文字 = 2 句（铁律句 + 表格行）；长度无上限但不得含禁词；位置固定在铁律段末与表末。
