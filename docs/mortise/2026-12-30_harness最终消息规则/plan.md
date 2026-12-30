# harness 最终消息规则 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。执行顺序 Task 1 → 2 → 3 → 4：Task 1 写出的两个守测方法分别是 Task 2 与 Task 3 的红绿基线，不得先改源文。每次改动 `src/` 后必须先 `python3 scripts/build.py` 重建再跑验证（`tests/run-all.sh` 第一步就是 `build --check`，不重建必红）。每个任务交付时全部改动保持未提交，不执行任何 `git commit`、切分支、合并或推送，入库由统筹官统一按台账提交模式执行。本计划与需求 20261230173439（一键安装）无文件交集、互不依赖；两份计划不并发改仓、由统筹官统一串行派工，本计划不为此设计任何机制——一键安装是否已入库不影响本计划任何步骤。

**Goal:** 在 9 个岗位章程的唯一模板 `src/harness/using-mortise.md.tmpl` 加两条「最终消息」纪律（「流程优先铁律」段末一句 + 「危险信号」表末一行），并同步 `src/skills/verification-before-completion/SKILL.md` 闸门函数的证据措辞；重建后 9 个岗位包同步生效，新增守测钉死落位，`bash tests/run-all.sh` 全绿、`python3 scripts/build.py --check` 零漂移。已开的会话不受影响，下一个新会话起按新规矩走。

**Architecture:** 岗位章程由单模板 `using-mortise.md.tmpl` 按 `src/roles.json` 渲染进每个 `seats/orca/<岗位id>/.agents/skills/using-mortise/SKILL.md`，`verification-before-completion` 以逐字节副本随 9 个岗位分发——所以只改 `src/` 两个文本文件加一个测试文件，声明式构建器把改动带到全部岗位包；`build --check`（内存重渲染与磁盘逐字节比对）与既有守卫测试保证零漂移、零禁词、frontmatter 不动。新增措辞逐字取 spec，用「宿主」「业主」，不出现平台名。

**Tech Stack:** Markdown（模板与技能文档）、Python 3 标准库 `unittest`、`scripts/build.py` 声明式构建、Bash（`tests/run-all.sh`）。

**Spec:** `docs/mortise/2026-12-30_harness最终消息规则/spec.md`（业主已批准定稿，本计划的约束性权威；计划与 spec 冲突时以 spec 为准）

## Global Constraints

- **改动面恰为三个源文件：** `src/harness/using-mortise.md.tmpl`、`src/skills/verification-before-completion/SKILL.md`、`tests/test_isolation_and_harnesses.py`。`seats/**` 一律严禁手改，只能由 `python3 scripts/build.py` 重生成（spec 反目标 3）；不新增、不删除、不改名任何文件；`src/roles.json` 与其余 `src/`、`scripts/` 零 diff。
- **模板改动恰两处、文字逐字取 spec：**
  1. 「流程优先铁律」节末（「完工宣称之前必须先过 `verification-before-completion` 的五步验证闸门：……携带证据陈述。」行之后、「## 危险信号」之前）新起一段（与上下各空一行）：`回答、提问与证据一律写进最终消息：工具调用之前写的文字会被宿主折叠，业主只看得到最后一条消息。`
  2. 「危险信号」表末行（「验证就算了，我看一眼没问题」行之后）追加：`| 「正文写在工具调用前面，最后一句带过就行」 | 宿主会折叠工具调用前的文字，业主只看得到最后一条消息；回答、提问与证据一律写进最终消息。 |`

  除这两处外，frontmatter（第 1–4 行：`---` / `name` / `description` / `---`）与所有既有行一字不动。锚点按内容定位，行号仅供参考（32 / 45），插入第一处后第二处行号顺移。
- **技能正文改动恰两行、锚点已核实：** 「闸门函数」代码块中
  ```markdown
     - 若否：带着证据陈述真实状态
     - 若是：带着证据作出宣称
  ```
  两行各加「在最终消息里」五字，变为「在最终消息里带着证据陈述真实状态」「在最终消息里带着证据作出宣称」。spec 所引原文「第五步『携带证据陈述』」逐字不存在于本技能——该原文在模板第 32 行的闸门五步链里，而 spec 边界限定模板只加两句，故模板该行不改；技能全文携带证据措辞的仅这两条分支行（已核实），无其他可同步位置，故如本行钉死。该技能无 `references/` 目录，spec「如有 references 同步」不适用。
- **守卫零放松、零触发：** `tests/test_skill_wording.py`、`tests/_shared.py`、`tests/test_readme.py` 等守卫测试文件保持零 diff；新增文字不得命中 R1–R6 红线词（含会随渲染进 8 个非统筹官席位包的 R6 词，如 `统筹官`、`requirement-track`、`docs/mortise/`）、平台专有词（`orca`、`关联项目`、`SOUL.md`、`seats/orca`；`src/skills` 另禁 `岗位包`）、会话路由词（`--chat`、`home chat`）与 LEGACY_WORDS（`插件根` 等）。spec 给出的文案已审为干净，照抄即可，不得为「好读」自行润色。
- **frontmatter 不变：** `name` + `description` 逐字节不动；`build.py` 的 frontmatter 解析（description 须以「何时使用：」开头、name+description ≤ 1024）与既有席位测试自动把关。
- **TDD：** 先守测后源文（Task 1 全 RED → Task 2 / Task 3 各自转绿）；每个任务的最后一个复选框步骤是「运行验证并确认通过」。
- **交付纪律：** 默认不 commit；任务交付时全部改动保持未提交；除只读 git 查看（`status` / `diff`）外不执行任何 Git 写操作。

## Review Focus

- **手改 `seats/**`（spec 反目标 3，最易咬人）：** Task 1 的守测读的是席位包里的章程，直接手改席位文件能让测试变绿但属反目标——席位文件必须经构建器重生成。钉死它的测试：既有 `test_build_check_passes_with_zero_drift` 与 `test_seat_skills_are_byte_identical_to_sources`；外加 Task 4 的 `git diff --stat` 面核对——席位侧只允许出现 18 个构建重生成的 SKILL.md。
- **frontmatter / description 漂移（spec 反目标 2）：** 改模板时误触第 1–4 行，或顺手「优化」description。钉死它的测试：既有 `test_charter_skill_in_each_seat_names_its_role`（description 以「何时使用：」开头）与构建器 frontmatter 预算（≤ 1024）；外加 Task 2 的 diff 核对——模板改动不触及前 4 行。
- **新增措辞触发守卫（spec 反目标 1）：** 自行润色可能引入 R6 词、平台词或路由词，且会随渲染进全部 9 个席位包与 `src/` 全树扫描。钉死它的测试：既有 `test_six_purification_redlines_across_all_src_and_built_roles`、`test_skills_carry_no_platform_specific_wording`、`test_session_routing_tokens_stay_out_of_cross_platform_src`（在 `tests/test_readme.py`）、`test_charter_template_has_no_plugin_wording`（在 `tests/test_skill_wording.py`），Task 2 与 Task 4 都会跑到。预期行为：新增文字与 spec 逐字一致。
- **锚点扑空：** spec 所引「第五步『携带证据陈述』」在技能正文里不存在，按字面全文搜索会扑空、进而改错段落或改到模板第三处。预期行为：只按 Global Constraints 钉死的两条分支行改；模板保持恰两处新增。
- **半途状态（源文已改、席位未重建）：** `run-all.sh` 第一步 `build --check` 会先红（内存重渲染含新句、磁盘没有）。预期行为：每次验证前先重建；「单测绿但 `--check` 红」或「只跑单测不跑全量」都不算完成。

## File Structure

- Modify `src/harness/using-mortise.md.tmpl`：9 岗位章程唯一模板——「流程优先铁律」段末加最终消息纪律一句，「危险信号」表末加一行同义警示。
- Modify `src/skills/verification-before-completion/SKILL.md`：完工闸门技能——闸门函数两条证据分支行加「在最终消息里」。
- Modify `tests/test_isolation_and_harnesses.py`：新增两个守测方法（席位章程落位 + 完工闸门落位）。
- Modify（仅构建重生成，严禁手改）`seats/orca/<9 个岗位id>/.agents/skills/using-mortise/SKILL.md` 与 `seats/orca/<9 个岗位id>/.agents/skills/verification-before-completion/SKILL.md`：构建把两处源文改动带到 9 个岗位包，共 18 个文件。

---

### Task 1: 守测先行——两个落位断言（RED）

**Files:**
- Modify: `tests/test_isolation_and_harnesses.py`
- Test: `tests/test_isolation_and_harnesses.py`

**Interfaces:**
- Consumes: `ROLE_IDS` 与 `MORTISE_ROOT`（该文件既有 import / 常量）；既有测试类 `IsolationAndHarnessIntegrationTests`。
- Produces: 两个公开测试方法（方法名由构建者定，以下为建议名）——`test_final_message_rule_reaches_every_seat_charter`：9 个 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 均含「写进最终消息」（spec 详细设计 4、验收 3）；`test_completion_gate_carries_evidence_in_final_message`：`src/skills/verification-before-completion/SKILL.md` 含「在最终消息里带着证据」（spec 目标 2）。

- [ ] **Step 1: 在 `IsolationAndHarnessIntegrationTests` 末尾追加两个测试方法**

```python
    def test_final_message_rule_reaches_every_seat_charter(self):
        for rid in ROLE_IDS:
            charter = (
                MORTISE_ROOT / "seats/orca" / rid / ".agents/skills/using-mortise/SKILL.md"
            ).read_text(encoding="utf-8")
            self.assertIn("写进最终消息", charter, rid)

    def test_completion_gate_carries_evidence_in_final_message(self):
        gate = (
            MORTISE_ROOT / "src/skills/verification-before-completion/SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("在最终消息里带着证据", gate)
```

- [ ] **Step 2: 确认 RED**

Run: `python3 -m unittest discover -s tests -p "test_isolation_and_harnesses.py" -v`
Expected: 两个新方法 FAIL（席位章程与闸门技能尚无目标字样），既有方法全 PASS。

- [ ] **Step 3: 验证其余测试面未误红**

Run: `python3 -m unittest discover -s tests -p "test_*.py" 2>&1 | tail -3`
Expected: 失败恰为上述两个新方法（`FAILED (failures=2)` 形态），无其他新失败。

**Commit:** test(harness): assert final-message rule lands in every seat charter and completion gate

### Task 2: 模板加两句并重建（九章程落位，GREEN）

**Files:**
- Modify: `src/harness/using-mortise.md.tmpl`
- Test: `tests/test_isolation_and_harnesses.py`（Task 1 方法一转绿；方法二仍红属预期）

**Interfaces:**
- Consumes: spec「详细设计」1、2 的逐字文案。
- Produces: 模板新增恰两处；重建后 9 个席位章程经构建器同步，席位文件零手改。

- [ ] **Step 1: 「流程优先铁律」节末加一段**

在「完工宣称之前必须先过 `verification-before-completion` 的五步验证闸门：……携带证据陈述。」行之后、「## 危险信号」之前，新起一段插入（逐字）：

> 回答、提问与证据一律写进最终消息：工具调用之前写的文字会被宿主折叠，业主只看得到最后一条消息。

- [ ] **Step 2: 「危险信号」表末加一行**

在表末行 `| 「验证就算了，我看一眼没问题」 | 完工宣称之前先跑 \`verification-before-completion\`。 |` 之后追加（逐字）：

> | 「正文写在工具调用前面，最后一句带过就行」 | 宿主会折叠工具调用前的文字，业主只看得到最后一条消息；回答、提问与证据一律写进最终消息。 |

- [ ] **Step 3: 核对 diff 只含这两处**

Run: `git diff src/harness/using-mortise.md.tmpl`
Expected: 仅两处新增（铁律段 + 表行）；frontmatter（第 1–4 行）与所有既有行零改动。

- [ ] **Step 4: 重建并确认方法一转绿**

Run: `python3 scripts/build.py && python3 -m unittest discover -s tests -p "test_isolation_and_harnesses.py" -v`
Expected: 构建成功（9 个席位章程被重生成）；`test_final_message_rule_reaches_every_seat_charter` PASS，`test_completion_gate_carries_evidence_in_final_message` 仍 FAIL（Task 3 处理），既有方法 PASS。

- [ ] **Step 5: 守卫验证——新句零禁词**

Run: `bash tests/run-all.sh 2>&1 | tail -5`（预期因方法二仍红而失败，失败数恰为 1）后核对其中 R1–R6 与平台词相关行；或直接运行 `python3 -m unittest discover -s tests -p "test_skill_wording.py"` 加上 `test_isolation_and_harnesses.py` 里的 `test_six_purification_redlines_across_all_src_and_built_roles`、`test_skills_carry_no_platform_specific_wording` 两例。
Expected: 守卫用例全 PASS（新句零禁词命中）；全量套件仅剩方法一外的 1 个失败（Task 3 处理）。

**Commit:** feat(harness): require answers, questions and evidence in the final message

### Task 3: 完工闸门技能措辞同步（GREEN）

**Files:**
- Modify: `src/skills/verification-before-completion/SKILL.md`
- Test: `tests/test_isolation_and_harnesses.py`（Task 1 方法二转绿）

**Interfaces:**
- Consumes: Global Constraints「技能正文改动恰两行」钉死的新旧文案。
- Produces: 闸门函数两条证据分支行携带「在最终消息里」；重建后 9 个席位包内的逐字节副本同步。

- [ ] **Step 1: 改闸门函数两条分支行**

把「闸门函数」代码块中的

```markdown
   - 若否：带着证据陈述真实状态
   - 若是：带着证据作出宣称
```

改为

```markdown
   - 若否：在最终消息里带着证据陈述真实状态
   - 若是：在最终消息里带着证据作出宣称
```

除这两行外，正文（含 frontmatter）一字不动；无 `references/` 目录，无需同步。

- [ ] **Step 2: 核对 diff 只含这两行**

Run: `git diff src/skills/verification-before-completion/SKILL.md`
Expected: 恰两处、各加「在最终消息里」，无其他改动。

- [ ] **Step 3: 重建并验证转绿**

Run: `python3 scripts/build.py && python3 -m unittest discover -s tests -p "test_isolation_and_harnesses.py" -v`
Expected: 9 个席位包的 `verification-before-completion/SKILL.md` 副本重生成；该文件全部测试 PASS（两个新守测方法全绿，既有方法绿）。

**Commit:** docs(skills): completion gate carries evidence statements in the final message

### Task 4: 全量回归与交付卫生

**Files:**
- Test: 全量套件（`tests/run-all.sh`）与只读 git 核对

**Interfaces:**
- Consumes: Task 1–3 全部改动。
- Produces: spec 验收判据 1–3 的新鲜证据与改动面核对结论（交付报告）。

- [ ] **Step 1: 构建与零漂移（spec 验收 1）**

Run: `python3 scripts/build.py && python3 scripts/build.py --check`
Expected: 两者退出码 0；第一个 stdout 含 `构建完成：9 个岗位包`，第二个 stdout 含 `check 通过`。

- [ ] **Step 2: 全量回归（spec 验收 2）**

Run: `bash tests/run-all.sh`
Expected: 退出码 0，末行 `ALL GREEN: build --check 零漂移，Python 与 Bash 全部套件通过，退出码 0。`

- [ ] **Step 3: 席位落位与平台词复核（spec 验收 3）**

Run: `grep -L '写进最终消息' seats/orca/*/.agents/skills/using-mortise/SKILL.md; grep -ril 'orca' seats/orca/*/.agents/skills/using-mortise/SKILL.md`
Expected: 两条命令均无输出（9 个章程全含「写进最终消息」且全不含 `orca`，大小写不敏感）。

- [ ] **Step 4: 改动面核对与交付报告**

Run: `git status --porcelain` 与 `git diff --stat`
Expected: 属本计划的已跟踪改动恰为 `src/harness/using-mortise.md.tmpl`、`src/skills/verification-before-completion/SKILL.md`、`tests/test_isolation_and_harnesses.py`、`seats/orca/<id>/.agents/skills/using-mortise/SKILL.md`（×9，构建重生成）、`seats/orca/<id>/.agents/skills/verification-before-completion/SKILL.md`（×9，构建重生成）；如见清单外的 diff，先分辨是否需求 20261230173439 的在途改动（串行派工下可能同仓未入库），守卫测试文件（`tests/test_skill_wording.py`、`tests/_shared.py`、`tests/test_readme.py` 等）必须零 diff，席位包内其余文件零 diff；未跟踪条目只允许是 `docs/mortise/` 下的需求夹。全部改动保持未提交。交付报告载明：改动文件清单、Task 1 RED 与 Task 2/3 GREEN 证据、本任务 Step 1–3 的输出关键行、疑虑。

---

## 交付后验收（业主 / 统筹官执行，非开发任务）

对应 spec 验收判据 4，需真机会话，在开发交付、过审入库后执行：

- [ ] **人工抽查：** 任选一个岗位 Bot 新开会话（已开的会话要 `/clear` 或新开才会重读章程），提一个问题——回答正文出现在最终消息里，而非只在「工作了 X 秒」折叠区；提问与证据同样落在最终消息。
