# 精简 harness 派活节与危险信号表 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** 章程模板「向其他岗位派活」节换成三条契约、「危险信号」节整节删；`orchestrating-plans` 停下情形同步五改四；测试锚点与 seats 重建随之对齐。

**Architecture:** 纯文案与测试锚点改动，零新逻辑。只改两个源头文件（模板 + 技能），锚点测试随各自源头进任务；`seats/**` 一律由 `scripts/build.py` 重建，不手改。

**Tech Stack:** Python unittest、`scripts/build.py`（声明式构建 + `--check` 零漂移）、`tests/run-all.sh`。

**Spec:** `docs/mortise/2027-01-01_精简harness派活节与危险信号表/spec.md`（168 行，业主四轮批注定稿；计划与 spec 冲突以 spec 为准。执行者两份都读。）

## Global Constraints

- 改动面恰为：`src/harness/using-mortise.md.tmpl`、`src/skills/orchestrating-plans/SKILL.md`（`:18` 一词、`:22` 一条）、`tests/test_skill_wording.py`、`tests/test_isolation_and_harnesses.py`、`tests/test_planning_and_coord_skills.py`，以及构建重建的 `seats/**`；此外零改动。
- `seats/**` 禁手改，一切差异由 `python3 scripts/build.py` 复现。
- 模板其余四节逐字不动；`orchestrating-plans/SKILL.md` 其余文字不动（含 fix-loop「至多 5 轮」、`:249-250` 测试锚点）；README、`roles.json`、`bot-charters.json`、任何技能正文与脚本不动；范围外附录（spec 附录 A/B）一律不碰。
- 模板替换文本以 spec「改后派活节全文（定稿）」代码块逐字为准（含末尾一个空行）；`{{ROLE_BOT_NAME}}`、`{{ALL_BOT_NAMES}}` 两占位符必须保留。
- 规则文本不写向后兼容句，不复述 roles.json 数据规模的数字。
- 新文案须过既有守卫：净化红线（整词「模型」等）、平台词守卫（禁 `seats/orca`、`关联项目`、`SOUL.md`、场景名 `orca`/`standalone`）、R4b（非统筹官岗位包禁 `worktree`——用「工作目录」表述）。
- 渲染后九份章程不得残留：「危险信号」「借外部先问」「认签名」「回统筹官一律用」「九岗」「静默」（下称**六旧词**）。
- `orchestrating-plans/SKILL.md` 改后不得残留：「借 Mortise 之外的 Bot」「五件事」「五种」（下称**三旧词**）。
- 环境：worktree umask 002 可能让 `build.py --check` 报权限漂移（664/775 vs 644/755）——重跑一次 `build.py`、必要时 `chmod 755 seats` 即可，不是内容问题；不改 `build.py`。

## Review Focus

- 渲染章程残留六旧词——Task 1 Step 3 的整组 `assertNotIn` 钉死。
- `orchestrating-plans` 残留三旧词——Task 2 Step 2 的三条 `assertNotIn` 钉死。
- 新派活文案误用守卫禁词（如写成 `worktree`、「模型」bigram）——既有守卫套件钉死，Task 3 `run-all.sh` 全量把关。
- 计数口径失配（模板已简、技能仍「五」，或反向）——Task 2 的正向断言「四件事／点名的四种」与 Task 3 验收 7 grep 钉死。
- 占位符失活（模板丢 `{{ROLE_BOT_NAME}}`/`{{ALL_BOT_NAMES}}`，或渲染残留 `{{`）——Task 1 Step 2 保留的正向断言与既有 `assertNotIn("{{", charter)` 钉死。

---

### Task 1: 模板派活节三条契约 + 删危险信号节 + 锚点对齐 + 重建 seats

**Files:**
- Modify: `src/harness/using-mortise.md.tmpl:36-68`
- Test: `tests/test_skill_wording.py:128-145`
- Test: `tests/test_isolation_and_harnesses.py:184-187`（R6 豁免注释）、`:537-548`
- Rebuild: `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` ×9（由 `scripts/build.py` 生成）

**Interfaces:**
- Produces: 渲染章程含「内部 Bot 直接派」「orchestration worker-start」「不要 git commit」「别自己换办法」，不含六旧词；模板 48 行 / `len(text)` 1107——Task 3 验收 3/4 依赖。

- [x] **Step 1: 整段替换模板**

「## 向其他岗位派活」起、「## 用户指令」前整段替换为下文（spec 定稿逐字；替换范围覆盖危险信号节，整节随之消失，不留替代句；「别自己换办法。」后保留一个空行再接「## 用户指令」）。模板其余文字逐字不动：

```markdown
## 向其他岗位派活

各岗位 Bot 名单（你自己是 `{{ROLE_BOT_NAME}}`）：

{{ALL_BOT_NAMES}}

1. **内部 Bot 直接派**：名单里的 Bot 都是自己人（名字带 `Mortise·` 前缀），这活归哪个岗位，就派给那个岗位的 Bot。
2. **没有对口 Bot 就起 worker**：用 `orchestration worker-start` 起，spec 写明任务；交代一句不要 git commit，改动留在工作目录。
3. 发不出去或起不来，就告诉业主，别自己换办法。

```

- [x] **Step 2: 对齐 `tests/test_skill_wording.py` 的 `test_charter_template_carries_dispatch_routing_contract`**

docstring 重写为如实描述（R-2 needles 列表同步）。断言集合改为——
保留 4 个 `assertIn`：「## 向其他岗位派活」「orchestration worker-start」「{{ROLE_BOT_NAME}}」「{{ALL_BOT_NAMES}}」；
删 6 个 `assertIn`：「绝不向名字不带标识」「先问业主」「回统筹官一律用」「里写着「你是**」「「同名不问」」「「三步没走完不算找不到」」；
新增 3 个 `assertIn`：「内部 Bot 直接派」「不要 git commit」「别自己换办法」（spec「留给构建者」建议的切片，取此定稿）。

- [x] **Step 3: 对齐 `tests/test_isolation_and_harnesses.py:537-548`**

测试名保留（`test_all_nine_charters_carry_dispatch_routing_section` 仍属实：章程仍九份、节仍在）；docstring 重写——删「两条新危险信号行」与旧需求号，如实描述「九份渲染章程含派活节、寻址变量已替换、无残留占位符、无旧派活词残留」。
删 2 个 `assertIn`：「「同名不问」」「「三步没走完不算找不到」」；
保留既有断言：节标题、`` f"`Mortise·{ROLE_ZH_NAMES[rid]}`" ``、`assertNotIn("{{", charter)`；
新增整组 `assertNotIn`（钉 Review Focus 第 1 条 / spec 反目标 2）：「危险信号」「借外部先问」「认签名」「回统筹官一律用」「九岗」「静默」，每条带 `rid` 参数。

- [x] **Step 4: 改写 R6 豁免注释（`tests/test_isolation_and_harnesses.py:184-187`）**

豁免本体（`R6_EXEMPT_CHARTERS` frozenset）不动；注释理由改写——删「节点名统筹官寻路与 orchestration reply 规则」，改为如实的「渲染名单含 `Mortise·统筹官` 一行，整份章程文件豁免 R6；R1–R5 仍直接覆盖 seats 下的渲染章程」。

- [x] **Step 5: 重建 seats 并核零漂移**

Run: `python3 scripts/build.py && python3 scripts/build.py --check`
Expected: 退出 0，stdout 含「构建完成：9 个岗位包」「check 通过：产物与 src/ 完全同步」。若报权限漂移，按 Global Constraints 环境条处理（重跑 build / `chmod 755 seats`），不改 `build.py`。

- [x] **Step 6: 跑本任务两个测试模块**

Run: `python3 -m unittest tests.test_skill_wording tests.test_isolation_and_harnesses -v`
Expected: OK（须在 Step 5 之后跑——isolation 模块读 seats 渲染产物）。

**Commit:** refactor(harness): 派活节改三条契约，删危险信号表（锚点与 R6 注释同步）

### Task 2: orchestrating-plans 停下情形五改四

**Files:**
- Modify: `src/skills/orchestrating-plans/SKILL.md:18,22`
- Test: `tests/test_planning_and_coord_skills.py:286-300`

**Interfaces:**
- Produces: SKILL.md 含「停止的理由只有下面点名的四种」（`:18`）、「让你停下来的只有四件事」「点名的四种」（`:22`），不含三旧词——Task 3 验收 7 依赖。

- [ ] **Step 1: 改 `src/skills/orchestrating-plans/SKILL.md`**

`:18`：「点名的五种」→「点名的四种」，该行其余文字不动。
`:22`：改为「让你停下来的只有四件事：不可逆或破坏性的操作；安全敏感的动作；按惯例要先问过再做的副作用（合并、向共享分支推送、发布）；以及坏到条条前路都是瞎猜的计划。」——删去「借 Mortise 之外的 Bot 前先停下问业主（配合章程「向其他岗位派活」节的借外部先问步）；」分句；其后「遇到这些，停下并请示。…」不动；文件其余文字不动。

- [ ] **Step 2: 对齐 `tests/test_planning_and_coord_skills.py:286-300`**

测试改名（现名 `…stop_conditions_include_external_bot_gate` 已不实）：建议 `test_orchestrating_plans_stop_conditions_are_four`；docstring 重写，删借外部 Bot 语境。断言集合改为——
`:290` `assertIn("让你停下来的只有五件事", text)` → `assertIn("让你停下来的只有四件事", text)`；
`:291` `assertIn("借 Mortise 之外的 Bot 前先停下问业主", text)` 删；
`:292-294` 注释与两条 `assertNotIn`（「让你停下来的只有四件事」「点名的四种」）删——它们断言的旧措辞正是改后的正确措辞；
`:295` `assertIn("点名的五种", text)` → `assertIn("点名的四种", text)`；
新增 3 条 `assertNotIn`：「借 Mortise 之外的 Bot」「五件事」「五种」（已核 SKILL.md 全文仅 `:18/:22` 含旧词，改后零命中，断言安全；钉 Review Focus 第 2 条 / spec 反目标 6）；
净化红线循环与 `:249-250`「5 轮」锚点不动。

- [ ] **Step 3: 跑测试**

Run: `python3 -m unittest tests.test_planning_and_coord_skills -v`
Expected: OK。

**Commit:** refactor(skills): orchestrating-plans 停下情形五改四，删借外部 Bot 死规则

### Task 3: 全量验收（spec 验收判据 1–5、7）

**Files:** 无新改动——只跑验证。验收 6（人工派活抽查：任选一岗新开会话派一件归别岗的活，应直接派名单内 Bot、不问业主、不借岗位外 Bot）留业主执行。

**Interfaces:**
- Consumes: Task 1/2 全部产出。

- [ ] **Step 1: 构建零漂移（验收 1）**

Run: `python3 scripts/build.py && python3 scripts/build.py --check`
Expected: 退出 0，stdout 含「构建完成：9 个岗位包」「check 通过」。

- [ ] **Step 2: 全套件（验收 2）**

Run: `bash tests/run-all.sh`
Expected: 退出 0，stdout 含 `ALL GREEN`。

- [ ] **Step 3: 九份渲染章程正反 grep（验收 3）**

```bash
for w in '内部 Bot 直接派' 'orchestration worker-start' '不要 git commit' '别自己换办法'; do
  echo "$w: $(grep -rl "$w" seats/orca/*/.agents/skills/using-mortise/SKILL.md | wc -l)"
done
for w in '危险信号' '借外部先问' '认签名' '回统筹官一律用' '九岗' '静默'; do
  echo "$w: $(grep -rl "$w" seats/orca/*/.agents/skills/using-mortise/SKILL.md | wc -l)"
done
```
Expected: 前四个均为 `9`，后六个均为 `0`。

- [ ] **Step 4: 模板规模（验收 4）**

Run: `wc -l src/harness/using-mortise.md.tmpl && python3 -c "print(len(open('src/harness/using-mortise.md.tmpl',encoding='utf-8').read()))"`
Expected: `48` 行与 `1107` 字。

- [ ] **Step 5: 改动面与 seats 无手改（验收 5）**

Run: `git diff --stat && python3 scripts/build.py --check`
Expected: diff 文件清单恰为 Global Constraints 第一条所列（两个源文件、三个测试文件、`seats/**`）；`--check` 再次退出 0（seats 差异全部可由构建复现，即无手改痕迹）。

- [ ] **Step 6: 技能词面（验收 7）**

Run: `grep -c '点名的四种\|让你停下来的只有四件事' src/skills/orchestrating-plans/SKILL.md; grep -c '借 Mortise 之外的 Bot\|五件事\|五种' src/skills/orchestrating-plans/SKILL.md`
Expected: 第一条为 `2`（`:18`、`:22` 各一），第二条为 `0`（grep 无命中时退出码非零属预期）。

**Commit:** 无（纯验证任务，不产生改动）
