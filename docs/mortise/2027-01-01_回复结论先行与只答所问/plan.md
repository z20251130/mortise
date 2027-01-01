# 回复结论先行与只答所问 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** 把 harness 模板与验证技能的回答口径改为「结论先行、默认一行、证据只引命令与退出码」，重建九岗 seats 后全套验证绿。

**Architecture:** 一句换一句：模板最终消息句换成「默认一行、先给结论」；验证闸门证据口径从「携带证据（整段复贴）」改为「引命令与退出码」；测试锚点先改锁新关键词（红），文案落地后转绿。seats 由 `scripts/build.py` 声明式重建，零手改。

**Tech Stack:** Python 3（`scripts/build.py`、unittest）、Bash（`tests/run-all.sh`）。

**Spec:** `docs/mortise/2027-01-01_回复结论先行与只答所问/spec.md`（已定稿；计划以它为论证起点，两份都读）。

## Global Constraints

- **开发起点＝需求 20270101001347（精简派活节与危险信号表）分支 `z20251130/2027-01-01_精简harness派活节与危险信号表` 合入后的 main**（基线模板 48 行）。本计划行号按该基线标注；合入前执行时按引文内容定位文件位置（基线文件可 `git show z20251130/2027-01-01_精简harness派活节与危险信号表:<路径>` 只读查看），不要 checkout、不改任何基线文件。
- 改动面恰为：`src/harness/using-mortise.md.tmpl` 2 行（基线 `:32`、`:34`）、`src/skills/verification-before-completion/SKILL.md` 4 行（基线 `:10`、`:31`、`:32`、`:33`）、`tests/test_isolation_and_harnesses.py` 1 处（基线 `:549-555` 测试函数）；`seats/**` 只由 `python3 scripts/build.py` 重建，严禁手改。
- 不动：模板其余文字、`src/roles.json`、`README.md`、任何 SOUL.md、`orchestrating-plans/references/final-review.md`、旧需求 20261230190912 的 spec/plan。
- 模板 `:32` 只把第五步末词「携带证据陈述」换成「引命令与退出码陈述」，前四步逐字不动（反目标 3）；技能的铁律、`:20`、`:29` 逐字不动。
- 新最终消息句必须含关键词「默认一行」（Task 1 断言与验收 2 共同锁定）；其余措辞可改写，不锁逐字。
- 新文案不得含守卫禁词：R1–R5 红线词（`飞书`、`lark-cli`、子代理/模型干预词、`worktree` 系、可视化伴侣词等）与 `src/scenarios/*` 场景名；守卫随 `bash tests/run-all.sh` 运行，红即反目标 1。
- 不做 Git 提交；入库时机与授权由调用方安排。

## Review Focus

规格暗示、测试不自动覆盖、最易咬到使用者的五类（每类注明钉死手段）：

1. 有阻塞的事第一行不给结论与阻塞（反目标 2）——无法自动化：验收 4 由调用方在 seats 重建并安装后人工抽查（问一个是/否问题 + 一件有阻塞的事）。
2. 新句改写后丢了「默认一行」——Task 1 的 `assertIn("默认一行")` 钉死。
3. 「携带证据」残留在章程或技能——Task 2 Step 5 的 grep（验收 2）钉死。
4. 闸门前四步被顺带改写（反目标 3）——Task 2 Step 5 的 `git diff` 改动面核对钉死。
5. 手改 `seats/**`（反目标 4）——Task 2 Step 4 的 `build.py --check` 零漂移钉死。

---

### Task 1: 换测试锚点（先红）

**Files:**
- Modify: `tests/test_isolation_and_harnesses.py:549-555`（基线行号；按内容定位：函数 `test_charter_skill_in_each_seat_demands_final_message_answers`，类 `IsolationAndHarnessIntegrationTests`）

**Interfaces:**
- Consumes: 无。
- Produces: 测试 `test_charter_skill_in_each_seat_leads_with_conclusion_by_default`，锁两个关键词——九岗章程含「默认一行」、不含「一律写进最终消息」。Task 2 的新模板句必须同时满足。

- [x] **Step 1: 改写锚点测试**

测试名与 docstring 如实改，`assertIn("写进最终消息")` 整句断言换成新句关键词：

```python
    def test_charter_skill_in_each_seat_leads_with_conclusion_by_default(self):
        """每个岗位章程都要求回复默认一行、结论先行（需求 20270101023434）。"""
        for rid in ROLE_IDS:
            charter = (
                MORTISE_ROOT / "seats/orca" / rid / ".agents/skills/using-mortise/SKILL.md"
            ).read_text(encoding="utf-8")
            self.assertIn("默认一行", charter, rid)
            self.assertNotIn("一律写进最终消息", charter, rid)
```

- [x] **Step 2: 跑测试确认红（章程仍是旧文案）**

Run: `cd tests && python3 -m unittest test_isolation_and_harnesses.IsolationAndHarnessIntegrationTests.test_charter_skill_in_each_seat_leads_with_conclusion_by_default`
Expected: FAIL——现有章程含「一律写进最终消息」且不含「默认一行」，两条断言都红。

**Commit:** test: 章程锚点改锁「默认一行、无一律写进最终消息」

### Task 2: 换模板与技能文案，重建 seats，全套绿

**Files:**
- Modify: `src/harness/using-mortise.md.tmpl:32`（第五步末词）、`:34`（最终消息句）
- Modify: `src/skills/verification-before-completion/SKILL.md:10`、`:31-32`、`:33`
- Rebuild（禁手改）: `seats/orca/<九岗 id>/.agents/skills/using-mortise/SKILL.md` 与 `.../verification-before-completion/SKILL.md`

**Interfaces:**
- Consumes: Task 1 的两个关键词断言（新模板句必须含「默认一行」、不得含「一律写进最终消息」）。
- Produces: 无下游任务；本任务产出即终态。

- [ ] **Step 1: 模板两行**

基线 `:34` 整句换成（spec 示例，可改写但须含「默认一行」，与原句等长）：

> 工具调用前的文字会被宿主折叠，业主只看得到最后一条消息。这条默认一行：先给结论；业主要细节再多给。

基线 `:32` 末词「携带证据陈述」→「引命令与退出码陈述」，整行其余逐字不动。

- [ ] **Step 2: 技能四行（`src/skills/verification-before-completion/SKILL.md`）**

- `:10`：「宣称与证据一律写进最终消息」→「宣称带一行证据」（如 `**核心原则：** 先证据，后宣称，永远如此；宣称带一行证据。`）
- `:31`：`- 若否：在最终消息里引命令与退出码陈述真实状态`
- `:32`：`- 若是：在最终消息里引命令与退出码作出宣称`
- `:33`：`5. 只有这时：在最终消息第一行作出宣称`

铁律、`:20`、`:29` 及其余各行逐字不动。

- [ ] **Step 3: 重建 seats**

Run: `python3 scripts/build.py && python3 scripts/build.py --check`
Expected: 两次都 exit 0（重建九岗章程与技能副本，零漂移）。

- [ ] **Step 4: 锚点转绿 + 守卫随全套跑绿**

Run: `cd tests && python3 -m unittest test_isolation_and_harnesses.IsolationAndHarnessIntegrationTests.test_charter_skill_in_each_seat_leads_with_conclusion_by_default`
Expected: PASS

Run: `bash tests/run-all.sh`
Expected: exit 0、打印 `ALL GREEN`（`[1/3]` 即 `--check` 零漂移；Python 套件含 R1–R5 红线与场景名守卫——红即反目标 1）。

- [ ] **Step 5: 验收 2/3 只读抽查（不新增测试代码）**

Run: `grep -L '默认一行' seats/orca/*/.agents/skills/using-mortise/SKILL.md; grep -rl '一律写进最终消息' seats/orca/; grep -rl '携带证据' seats/orca/; grep -L '退出码' seats/orca/*/.agents/skills/verification-before-completion/SKILL.md`
Expected: 四条均空输出（九岗章程含「默认一行」；全 seats 无「一律写进最终消息」「携带证据」；九岗验证技能含「退出码」）。

Run: `git diff --stat`
Expected: 改动恰为 `src/harness/using-mortise.md.tmpl`（2 行）、`src/skills/verification-before-completion/SKILL.md`（4 行）、`tests/test_isolation_and_harnesses.py`（1 个测试函数）与九岗×2 个 seats SKILL.md，无其他文件（验收 3）。

验收 4 是人工抽查，由调用方在安装后执行，不在本计划自动化范围。

**Commit:** feat: 回复默认一行结论先行，验证证据改引命令与退出码
