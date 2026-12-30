# harness 最终消息规则 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪；每个任务交付时全部改动保持未提交状态，不执行任何 `git commit`，入库由统筹官统一按台账提交模式执行。执行顺序 Task 1 → 2 → 3（Task 2 依赖 Task 1 的 RED 证据；Task 3 依赖 Task 1–2 的改动），同一时间只允许一个执行角色改仓内文件。

**Goal:** 把「回答、提问与证据一律写进最终消息」写进所有岗位的开场模板与完工闸门技能：`src/harness/using-mortise.md.tmpl`「流程优先铁律」段末加一句、「危险信号」表末加一行（两句逐字取自 spec 详细设计 1–2）；`src/skills/verification-before-completion/SKILL.md` 闸门第五步改为「在最终消息里携带证据陈述」并同步正文对应处；`tests/test_isolation_and_harnesses.py` 新增断言守护 9 个岗位包的 `using-mortise` 都含「写进最终消息」。重建后 9 个岗位包同步，`bash tests/run-all.sh` 全绿，`python3 scripts/build.py --check` 零漂移。

**Architecture:** 单一真源改动——开场纪律在 harness 模板一处（构建时经 `{{ROLE_*}}` 占位符渲染进 9 个岗位包，全岗位同时生效），完工闸门措辞在技能源一处（随构建逐字节分发到 9 个岗位包），测试断言在集成套件一处（直接扫真实构建产物）。不改任何岗位章程、不碰宿主折叠行为、不动 frontmatter、不改构建器。三处均为文本与测试改动，无逻辑代码。

**Tech Stack:** Markdown（模板与技能文档）、Python 3 标准库（`unittest`，仅新增一个测试方法）、Bash（`tests/run-all.sh`）、`scripts/build.py`（仅以命令行重建，零改动）。

**Spec:** `docs/mortise/2026-12-30_harness最终消息规则/spec.md`（业主已定稿，本计划的约束性权威；计划与 spec 冲突时以 spec 为准）

## Global Constraints

- **改动面（spec 约束逐字）：** 只改 `src/`，不手改 `seats/`。仓内改动恰为三个文件：`src/harness/using-mortise.md.tmpl`、`src/skills/verification-before-completion/SKILL.md`、`tests/test_isolation_and_harnesses.py`（`tests/` 的这一处是 spec 详细设计 4 点名的）；外加需求夹内本 `plan.md`。`seats/**` 只能由 `python3 scripts/build.py` 重建产生（9 个 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 与 9 个 `seats/orca/<id>/.agents/skills/verification-before-completion/SKILL.md` 随构建更新），任何对 `seats/**` 的手改 = 直接打回。
- **frontmatter 不动（spec 约束逐字）：** `using-mortise` frontmatter 不变；`name + description` 仍 ≤ 1024。两个源文件的 frontmatter（`---` 围栏内的 `name`、`description`）一字不改；现有守卫（`scripts/build.py` `SKILL_FRONTMATTER_MAX`、`tests/_shared.py` `FRONTMATTER_BUDGET`）继续覆盖，本计划不新增也不放宽任何守卫。
- **守卫禁词（spec 反目标 1 逐字）：** 即使测试全绿，新增措辞触发平台词守卫（`src/harness/` 禁 `orca`、`关联项目`、`SOUL.md`、`岗位包`、`seats/orca`）、会话路由词守卫（禁 `--chat`、`home chat`）或净化词表（`模型`、`档`、`hone`、`worktree`、子代理词等）仍视为失败。权威词表以 `tests/_shared.py` `FORBIDDEN_FRAGMENTS`、`tests/test_isolation_and_harnesses.py` 的 `REDLINE_GROUPS` 与平台词测试为准；新增与改写的每一行由 reviewer 逐行对表核查（注意：本计划的新增行会渲染进全部 9 个岗位包，非统筹官的 8 个岗位包还受 R6 上行身份词扫描约束，新增文字同样不得含 `统筹官`、`requirement-track`、`docs/mortise/` 等 R6 词）。
- **新增文字逐字定案：** 模板两句逐字取自 spec 详细设计 1–2（见 Task 2，禁止任何改写、增删标点或改变段落形态）；技能文件四处改写逐字取自 Task 3 对照表；测试断言串恰为「写进最终消息」。
- **位置固定（spec 定稿核对单逐字）：** 新增文字 = 2 句（铁律句 + 表格行）；长度无上限但不得含禁词；位置固定在铁律段末与表末。模板其余内容（含「完工宣称之前必须先过 `verification-before-completion` 的五步验证闸门：识别证明命令 → 本轮完整运行 → 读完整输出与退出码 → 核实是否证成宣称 → 携带证据陈述。」这一行）一字不动。
- **验收判据（spec 逐字引用）：**
  1. `python3 scripts/build.py && python3 scripts/build.py --check` 退出 0，stdout 含 `构建完成：9 个岗位包` 与 `check 通过`。
  2. `bash tests/run-all.sh` 退出 0，stdout 含 `ALL GREEN`。
  3. 9 个 `seats/orca/*/.agents/skills/using-mortise/SKILL.md` 均含「写进最终消息」，且全文不含 `orca`（大小写不敏感）。
  4. 人工抽查：任选一个岗位新开会话提一个问题，回答正文出现在最终消息里，而非只在「工作了 X 秒」折叠区。（判据 4 为交付后业主抽查，见文末「交付后验收」，不是开发任务。）
- **需求间独立（spec 约束逐字）：** 与需求 20261230173439（一键安装）互不依赖：那个加 `seats/orca/manifest.json`，这个改各岗位包内的 `using-mortise`，先后顺序不限。若两需求并行在同一工作树，改动面审计以本计划点名的文件为准，其余属其他计划。
- **TDD 与交付纪律：** Task 1 先立 RED（新断言在改动落地前必须失败）；Task 2、Task 3 各自最小改动转 GREEN 或保持全绿。每个任务交付时全部改动保持未提交，不执行任何 git 写操作。

## Review Focus

- **反目标 1（禁词命中，spec 逐字）：** 即使测试全绿，新增措辞触发任何守卫词 = 失败。核对范围：模板新增两句、表格行、SKILL.md 四处改写行、测试方法体字符串。
- **反目标 2（frontmatter 漂移，spec 逐字）：** 技能 frontmatter 的 `description` 发生变化 = 失败。两个源文件 frontmatter 一字不动。
- **反目标 3（手改 seats，spec 逐字）：** diff 中 `seats/` 下出现构建再建（上述 18 个 `SKILL.md`）以外的任何改动 = 失败；18 个文件必须由 `python3 scripts/build.py` 生成。
- **规格符合性：** 模板两句与 spec 详细设计 1–2 逐字一致、位置正确（铁律段末独立段、表格最后一行）；第五步四处改写与 Task 3 对照表逐字一致；测试方法名、方法体、断言串与本计划定案逐字一致。
- **范围外扩散：** 模板五步箭头行未保持原样、SKILL.md 的铁律围栏／常见失败／危险信号／防止自我合理化／关键模式／何时应用各段出现 diff、`scripts/build.py`、`tests/run-all.sh`、`tests/_shared.py` 或其他测试文件出现 diff = 打回。

## 定案（spec「留给构建者的部分」，架构师裁定）

- **Ruling 1 —— spec 详细设计 3「第五步『携带证据陈述』」的落点。** 现文件闸门围栏第五步原文是 `5. 只有这时：才作出宣称`，字面「携带证据陈述」不存在于该文件（它只出现在 harness 模板五步箭头线里）。定案：闸门围栏第 4 步两个分支与第 5 步都加「在最终消息里」、动词统一为「携带证据」——第 4 步若否分支由此含连续字串「在最终消息里携带证据陈述」，与 spec 引文逐字相接；harness 模板的五步箭头行保持原样（spec 定稿核对单限定模板新增恰为 2 句、位置固定，第三处模板改动即越界）。错了损失什么：若按「整行替换为『在最终消息里携带证据陈述』」审查，会把 4a/4b/5 的最小改写误判为不符合规格。
- **Ruling 2 —— 测试方法名（spec 留给构建者）：** `test_charter_skill_in_each_seat_demands_final_message_answers`，置于 `IsolationAndHarnessIntegrationTests` 类内、紧随 `test_charter_skill_in_each_seat_names_its_role` 之后；遍历 9 个岗位，断言串恰为「写进最终消息」。方法体逐字见 Task 1 Step 2。
- **Ruling 3 —— verification-before-completion 正文同步位置（spec 留给构建者）：** 同步恰两处——「概览」核心原则行（加「宣称与证据一律写进最终消息」）与闸门围栏三行（4 若否／4 若是／第 5 步）。「常见失败」「危险信号——STOP」「防止自我合理化」「关键模式」「何时应用」各段不动；该技能目录下无 `references/`（已核实），spec「如有 references 同步」无可同步项。

## File Structure

- Modify `src/harness/using-mortise.md.tmpl`：恰两处新增（铁律段末句、危险信号表末行），其余一字不动。
- Modify `src/skills/verification-before-completion/SKILL.md`：恰四处改写（概览核心原则行 + 闸门围栏 4a/4b/5），其余一字不动。
- Modify `tests/test_isolation_and_harnesses.py`：恰新增一个测试方法（定案见 Task 1），其余一字不动。
- Generated（构建再建，严禁手写）`seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` ×9 与 `seats/orca/<id>/.agents/skills/verification-before-completion/SKILL.md` ×9。

---

### Task 1: 新增 RED 断言——9 个岗位包的 using-mortise 含「写进最终消息」

**Files:**
- Modify: `tests/test_isolation_and_harnesses.py`
- Test: `tests/test_isolation_and_harnesses.py`

**Interfaces:**
- Consumes: 现有构建产物 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md`（已在工作树，由既有构建生成）。
- Produces: 新测试方法 `test_charter_skill_in_each_seat_demands_final_message_answers`（方法体逐字定案，见 Step 2）及其 RED 证据（改动前失败、失败信息点名岗位）。

- [x] **Step 1: 预检产物在位**

`python3 scripts/build.py --check` 退出 0（若产物缺失先跑 `python3 scripts/build.py`）。这是新断言读取真实产物的前提，也是本任务零改动基线。

- [x] **Step 2: 写入定案方法体（RED）**

在 `IsolationAndHarnessIntegrationTests` 类内、`test_charter_skill_in_each_seat_names_its_role` 方法之后，逐字加入（缩进与该类既有方法一致，4 空格）：

```python
    def test_charter_skill_in_each_seat_demands_final_message_answers(self):
        """每个岗位章程都要求把回答、提问与证据写进最终消息（需求 20261230190912 验收 3）。"""
        for rid in ROLE_IDS:
            charter = (
                MORTISE_ROOT / "seats/orca" / rid / ".agents/skills/using-mortise/SKILL.md"
            ).read_text(encoding="utf-8")
            self.assertIn("写进最终消息", charter, rid)
```

除这个方法外，该文件其余内容一字不动。

- [x] **Step 3: 确认 RED**

`python3 -m unittest tests.test_isolation_and_harnesses.IsolationAndHarnessIntegrationTests.test_charter_skill_in_each_seat_demands_final_message_answers -v` 退出非 0，报 `AssertionError: coordinator : '写进最终消息' not found in …`（首个岗位即失败，属预期 RED——当前 9 个章程均不含该串）。再跑 `python3 -m unittest tests.test_isolation_and_harnesses -v`：除新方法外既有用例全部通过，确认没有误伤。

- [x] **Step 4: 交付报告**

报告载明：改动文件（恰 1 个）、新方法名、RED 输出关键行、既有用例不受影响的证据、疑虑。全部改动保持未提交。

### Task 2: harness 模板两句新增，重建 9 岗位包转 GREEN

**Files:**
- Modify: `src/harness/using-mortise.md.tmpl`
- Generated: `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` ×9（构建再建，不手改）
- Test: `tests/test_isolation_and_harnesses.py`（Task 1 的新方法）

**Interfaces:**
- Consumes: Task 1 的 RED 断言。
- Produces: 模板恰两处新增（逐字、位置定案见 Step 1–2）；重建后 9 个岗位章程各含「写进最终消息」两次（铁律句、表格行各一次）；本模块测试全绿。

- [ ] **Step 1: 铁律段末句（逐字）**

在「## 流程优先铁律」段内、「完工宣称之前必须先过 `verification-before-completion` 的五步验证闸门：识别证明命令 → 本轮完整运行 → 读完整输出与退出码 → 核实是否证成宣称 → 携带证据陈述。」段之后、「## 危险信号」标题之前，插入一个独立段落（前后各留一个空行），文字逐字为：

```text
回答、提问与证据一律写进最终消息：工具调用之前写的文字会被宿主折叠，业主只看得到最后一条消息。
```

该段以外的模板内容（含上述五步箭头行与 frontmatter）一字不动。

- [ ] **Step 2: 危险信号表末行（逐字）**

在表格最后一行 `| 「验证就算了，我看一眼没问题」 | 完工宣称之前先跑 `verification-before-completion`。 |` 之后追加一行，逐字为：

```text
| 「正文写在工具调用前面，最后一句带过就行」 | 宿主会折叠工具调用前的文字，业主只看得到最后一条消息；回答、提问与证据一律写进最终消息。 |
```

- [ ] **Step 3: 禁词自查后重建**

对照 Global Constraints 禁词表逐行自查 diff 中的新增文字（应全部干净）；然后 `python3 scripts/build.py`（stdout 含 `构建完成：9 个岗位包`）——9 个 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 由此再建；再跑 `python3 scripts/build.py --check` 退出 0（stdout 含 `check 通过`）。

- [ ] **Step 4: 确认 GREEN 与守卫全绿**

`python3 -m unittest tests.test_isolation_and_harnesses -v` 退出 0：Task 1 新方法转 GREEN（RED→GREEN 证据链闭合）；同模块的平台词守卫 `test_skills_carry_no_platform_specific_wording` 与六条红线扫描全绿，即模板新增行未触禁词。

- [ ] **Step 5: 交付报告**

报告载明：模板 diff（应恰两处新增）、重建与 `--check` 输出关键行、测试摘要（RED→GREEN）、疑虑。全部改动保持未提交。

### Task 3: verification-before-completion 第五步措辞，全量回归与验收证据

**Files:**
- Modify: `src/skills/verification-before-completion/SKILL.md`
- Generated: `seats/orca/<id>/.agents/skills/verification-before-completion/SKILL.md` ×9（构建再建，不手改）
- Test: 全量套件（`bash tests/run-all.sh`）

**Interfaces:**
- Consumes: Task 2 完成后的全绿基线。
- Produces: 技能恰四处改写（对照表逐字，见 Step 1）；重建后逐字节分发到 9 个岗位包；spec 验收判据 1–3 的新鲜证据。

- [ ] **Step 1: 四处改写（逐字对照表）**

| # | 位置 | 原文（逐字） | 改为（逐字） |
|---|---|---|---|
| 1 | 「## 概览」核心原则行 | `**核心原则：** 先证据，后宣称，永远如此。` | `**核心原则：** 先证据，后宣称，永远如此；宣称与证据一律写进最终消息。` |
| 2 | 「闸门函数」围栏第 4 步若否分支 | `   - 若否：带着证据陈述真实状态` | `   - 若否：在最终消息里携带证据陈述真实状态` |
| 3 | 「闸门函数」围栏第 4 步若是分支 | `   - 若是：带着证据作出宣称` | `   - 若是：在最终消息里携带证据作出宣称` |
| 4 | 「闸门函数」围栏第 5 步 | `5. 只有这时：才作出宣称` | `5. 只有这时：在最终消息里作出宣称` |

围栏内三空格缩进保持原样；该文件其余内容（铁律围栏、常见失败、危险信号——STOP、防止自我合理化、关键模式、何时应用各段）与 frontmatter 一字不动；该技能无 `references/` 目录，spec「如有 references 同步」无可同步项。

- [ ] **Step 2: 禁词自查后重建**

对照禁词表自查 diff 新增行（尤其 `岗位包`——`src/skills/` 的平台词守卫禁它）；然后 `python3 scripts/build.py && python3 scripts/build.py --check` 退出 0，stdout 含 `构建完成：9 个岗位包` 与 `check 通过`（技能源改动后必须重建，否则 `--check` 报漂移）——此步即验收判据 1 的证据。

- [ ] **Step 3: 全量回归**

`bash tests/run-all.sh` 退出 0，stdout 含 `ALL GREEN`（三段依次：`--check` 零漂移 → Python 全套件 → Bash 编排套件）——此步即验收判据 2 的证据。

- [ ] **Step 4: 改动面审计与验收判据 3 证据**

`git status --porcelain` 与 `git diff --stat` 核对改动面恰为：`src/harness/using-mortise.md.tmpl`、`src/skills/verification-before-completion/SKILL.md`、`tests/test_isolation_and_harnesses.py`、18 个构建再建的 `seats/orca/<id>/.agents/skills/{using-mortise,verification-before-completion}/SKILL.md`，以及需求夹内文档与本需求卡片（统筹官记账产生）；工作树里若有其他需求的未提交改动，不属本计划、单独列出即可。`seats/**` 无手改痕迹。判据 3 证据：`grep -l "写进最终消息" seats/orca/*/.agents/skills/using-mortise/SKILL.md | wc -l` 输出 `9`；`grep -ic orca seats/orca/*/.agents/skills/using-mortise/SKILL.md` 每个文件输出 `0`。

- [ ] **Step 5: 交付报告**

报告载明：改动文件清单、四处改写 diff、全量测试摘要、验收判据 1–3 证据（命令 + 退出码 + 输出关键行）、疑虑。全部改动保持未提交，不执行任何 git 写操作。

---

## 交付后验收（业主 / 统筹官执行，非开发任务）

- [ ] **最终消息落位（spec 验收 4）：** 业主任选一个岗位 Bot 新开会话（已开着的会话要 `/clear` 或新开才重读模板），提一个问题：回答正文出现在最终消息里，而非只在「工作了 X 秒」折叠区；顺带观察该 Bot 的提问与证据也不再遗留在折叠区。抽查通过后由统筹官按 `tracking-requirements` 记交付流转。
