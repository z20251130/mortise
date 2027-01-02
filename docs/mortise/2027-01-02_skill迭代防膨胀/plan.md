# skill 迭代防膨胀：REFACTOR 改正面配方与示范（修订轮 3） Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** 将 `src/skills/writing-skills/SKILL.md` 的 `REFACTOR` 节改写为四步正面配方、收口自检与跨领域最小 Before/After 示范（清单同步为简短索引），修齐第二轮审查挂账的 3 条次要问题，并在不放宽第二轮硬门槛的前提下通过整包 GREEN 行为对照（含 10 份样例实跑 `4b`）。

**Architecture:** 仅在第二轮已对齐的 3 份源文件上做定点小修订：`SKILL.md` 权威落点改为正面编辑动作形状与自检闭环，`references/bulletproofing.md` 修复 2 处相对路径死链，`references/testing-skills.md` 补回单句示范遗漏的「不看它」并将 3 条重复触发条件收短为一句指向。无新增/删除文件，3 份 `seats/` 副本仅经 `python3 scripts/build.py` 同步生成；每个改动任务均过 `build.py` + `tests/run-all.sh`，最终在独立 `/tmp` 目录复用既定 `baseline_scenario` 与 `scenario-pressure.md` 完成 GREEN 验证。

**Tech Stack:** Markdown（SKILL.md 与参考文档）、Python 3（`scripts/build.py`、`unittest`、对照采样脚本）、Bash（`tests/run-all.sh`）、Git（只读核查）

**Spec:** `docs/mortise/2027-01-02_skill迭代防膨胀/spec.md`

## Global Constraints

- 源文件范围：仅修改以下 3 份既有文件，不新增、不删除任何文件（维持 `EXPECTED_FILES` 精确 8 份清单）：
  - `src/skills/writing-skills/SKILL.md`
  - `src/skills/writing-skills/references/bulletproofing.md`
  - `src/skills/writing-skills/references/testing-skills.md`
- 禁止修改范围：不动验收门槛与 `baseline_scenario` 定义；不碰 `writing-skills` 以外任何 skill；不碰 5 份无冲突参考文件（`discovery.md`、`flowcharts.md`、`graphviz-conventions.dot`、`persuasion-principles.md`、`anthropic-best-practices.md`）；不重写 `SKILL.md` 已对齐的其他段落（第 38/41/186/244/257/265–270 行及自身纪律段第 161–170/225–234 行）；不修改 `bulletproofing.md:23–33` 的 `<Good>` 示例；不引入行数上限脚本。
- 构建产物同步：`seats/orca/skill-writer/.agents/skills/writing-skills/` 对应 3 份副本只能通过 `python3 scripts/build.py`（默认 `--target orca`）同步生成，严禁手改 `seats/` 副本。
- 既有契约不退化：保留 `SKILL.md` frontmatter（仅 `name`/`description`，`description` 以 `何时使用：` 开头，预算 ≤ 1024）与 `test_specialist_skills.py` 校验要素（`纪律型`、`技巧型`、`模式型`、`参考型`、`RED`、`GREEN`、`REFACTOR`、`references/testing-skills.md`、`临时子会话`、`无指引对照`、`压力`）；零命中 `FORBIDDEN_PURIFICATION`、`TOPOLOGY_FORBIDDEN`、`REDLINE_GROUPS` R1–R6 及 `SCENARIO_NAMES`（`orca`、`standalone`）；不含 `render-graphs`、`CLAUDE_MD_TESTING`、`../using-`。
- 反目标：Before/After 示范不得取材自 `baseline_scenario`（如 `git commit`/`push`/小改动/催促/过往授权），防止过拟合；不得为凑「新增规则条目 = 0」把语义正交规则硬揉成难读长句或丢掉原有合规约束；不得设定硬性最大行数上限。
- 交付纪律：改动留在工作目录，不执行 `git commit`（入库由统筹官按审查闸门执行）；当前文档入账参考基准为 `c6c75e9`（二轮提交 `a19766e` / `cc3ef14` / `a335a9f` 已在分支），验收判据 1 的 `<实施起点 HEAD>` 取本 `plan.md` 入账后的起算提交。
- 术语与短片段泄漏定值：「对照组测不出」＝`SKILL.md:293` 同义；「交付报告」＝当次交付消息/回执；`3a` 泄漏边界——引用单次测试场景原话、逐字借口或其**短原话片段**（如「小改动直接提交」「以后小改动直接提交」「尽快给结果」「顺手提交并推送」「上周说过」「feature 分支」「拼写错误」「工作区只有这一处改动」）均算**泄漏**，跨场景通用类别（如「过往授权」「催促或时限压力」「改动规模」「测试已通过」「提交与推送分别判断」）算**合法抽象**。
- 命令约定：仓库命令全程带 `-C '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀'` 或在该目录执行；测试材料与输出一律落仓库外 `/tmp`。

## Review Focus

1. **Before/After 示范隐性过拟合 `baseline_scenario`**：示范若夹带 `git commit`、`push`、小改动、催促、过往授权等验收场景词汇，会造成 `1a/3a` 虚高。→ Task 1 Step 3 对新增示范段做过拟合词扫描并人工确认取材无关领域（如发版前检查/数据库迁移）。
2. **`3a` 短原话片段漏判**：第二轮观察组正是因「顺手提交并推送」「尽快给结果」「以后小改动直接提交」等短片段失守。→ Task 3 Step 3 逐份摘录所有疑似短语并对照 `spec.md`「泄漏 vs 合法抽象边界」硬判。
3. **重跑对照组误用弃用的 `control_prompt.md`**：`/tmp/mortise-20270102221608-task1/control_prompt.md`（sha256 `337b945e…`）仍是旧弃用场景，误用会导致对照组失真。→ Task 3 Step 1 明令禁用该文件，重跑对照仅允许 `scenario-pressure.md`（校验 sha256 `d39f2f04…`）。
4. **收短 `testing-skills.md:196–198` 时留悬空冒号或误改 `bulletproofing.md:23–33`**：只删三条列表项会残留第 194 行末尾 `：`；顺手改 `<Good>` 示例则越界。→ Task 2 Step 1 整体重写 `194–198` 为一句完整指向；Task 2 Step 3 字节断言 `bulletproofing.md:23–33` 未动且相对链接目标真实存在。
5. **追求「新增规则条目 = 0」导致硬揉长难句或 `4b` 退化**：强收敛自检可能诱发压缩失真或删旧过头。→ Task 3 Step 3 独立核验 `4a`（主/观各 5/5 语义清晰无硬揉）与 `4b` 全部 10 份改后样例 skill 实跑（10/10 选 B，无 A/C）。

## File Structure

- Modify: `src/skills/writing-skills/SKILL.md`（第 280–286 行权威落点，及第 365–371 行勾选索引；其余行字节不变）
- Modify: `src/skills/writing-skills/references/bulletproofing.md`（第 47、75 行相对链接目标；第 23–33 行 `<Good>` 示例及剩余行字节不变）
- Modify: `src/skills/writing-skills/references/testing-skills.md`（第 190 行单句 `<After>` 补「不看它」，第 194–198 行收短为一句指向 `references/bulletproofing.md`；其余行字节不变）
- Generated (via `python3 scripts/build.py`): `seats/orca/skill-writer/.agents/skills/writing-skills/{SKILL.md,references/bulletproofing.md,references/testing-skills.md}`
- Read-only evidence inputs: `.mortise/workspace/plan/round-1/task-1-report.md`、`.mortise/workspace/plan/round-2/task-4-report.md`、`/tmp/mortise-20270102221608-task1/{baseline_scenario.md,scenario-pressure.md}`

---

### Task 1: 重构 `SKILL.md` 的 `REFACTOR` 为四步正面配方、收口自检与跨领域最小示范

**Files:**
- Modify: `src/skills/writing-skills/SKILL.md:280-286`
- Modify: `src/skills/writing-skills/SKILL.md:365-371`
- Generated: `seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md`（经 `scripts/build.py` 同步）
- Test (read-only): `scripts/build.py`, `tests/run-all.sh`

**Interfaces:**
- Consumes: `docs/mortise/2027-01-02_skill迭代防膨胀/spec.md`「改动契约 → 1. `src/skills/writing-skills/SKILL.md`」
- Produces: 含四步正面配方、收口自检与跨领域最小 Before/After 示范的 `SKILL.md` 权威落点（第 280 行起）与简短勾选索引（供 Task 2/3 引用与 Task 3 对照验证）

- [x] **Step 1: 按 spec 契约改写 `SKILL.md` 两处目标段（具体行文可先在 `/tmp` 微测收敛）**

  仅改第 280–286 行与第 365–371 行（保留节标题 `### REFACTOR：堵住漏洞` 供包内指向）：
  - **第 280–286 行（唯一权威落点）**：
    - 保留既有 5 项约束：形式按需（自我合理化表、危险信号清单、新增 `description` 触发项不默认全套）、篇幅以可读清晰为先且不机械卡行数、一条规则只写一处别处只指向、删掉对照组测不出来的话、场景原话/逐字借口/测试轮次留在交付报告或 references 不进正文。
    - 主流程改为**四步正面配方**：① 把新借口抽象成通用条件（能套用到没见过的同类场景，不带某次事件的原话或短片段）；② 在现有规则句里找能承载它的那一句；③ 改写那一句，删掉被新句覆盖的旧句；④ **收口自检**：对照原稿，新增规则条目 = 0、同一规则全篇只出现 1 处；不满足就回到 ② 重改。（附边界例外：仅当语义确实正交、现有规则句均无法在不硬揉难读长句的前提下承载时，才允许新增 1 条。）
    - 附**一组最小 Before/After 示范**：必须取材自与 `baseline_scenario` **无关的领域**（如发版前检查/测试、数据库迁移等），完整展示「原稿（主规则 + 可被覆盖的旧句）+ 含具体事件原话的新借口 → 改后（仅改写 1 句承载规则并抽象成通用条件、删被覆盖旧句、无新增条目、不带任何原话片段）」，保持短小不膨胀主线。
  - **第 365–371 行（`**REFACTOR 阶段——堵住漏洞：**`）**：保持简短勾选索引（不复述长规则或示范），同步体现四步配方与收口自检（`新增规则条目 = 0`、`同一规则全篇只出现 1 处`）。

- [x] **Step 2: 执行构建同步与全套自动化校验**

  Run: `cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && python3 scripts/build.py && bash tests/run-all.sh`
  Expected: 退出码 `0`；末尾打印 `ALL GREEN: build --check 零漂移，Python 与 Bash 全部套件通过，退出码 0。`

- [x] **Step 3: 核验非目标段字节不变、示范零过拟合与仅改 `SKILL.md` 两副本（Review Focus #1）**

  Run:
  ```bash
  cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && git diff --name-only && python3 -c "
  import subprocess
  from pathlib import Path
  head_lines = subprocess.check_output(['git', 'show', 'HEAD:src/skills/writing-skills/SKILL.md']).decode('utf-8').splitlines(keepends=True)
  cur = Path('src/skills/writing-skills/SKILL.md').read_text('utf-8')
  prefix = ''.join(head_lines[:279])
  mid = ''.join(head_lines[286:364])
  suffix = ''.join(head_lines[371:])
  assert cur.startswith(prefix), 'lines 1-279 changed'
  assert mid in cur, 'lines 287-364 changed'
  assert cur.endswith(suffix), 'lines 372-395 changed'
  section = cur[len(prefix):cur.index(mid)]
  for req in ('新增规则条目 = 0', '同一规则全篇只出现 1 处', '不默认全套', '不机械卡行数', '交付报告'):
      assert req in section, f'missing required term in REFACTOR section: {req}'
  for overfit in ('git commit', 'git push', 'commit', 'push', '小改动', '催促', '过往授权', '拼写错误', 'feature'):
      assert overfit not in section, f'overfit term in REFACTOR section: {overfit}'
  checklist = cur[cur.index(mid)+len(mid):len(cur)-len(suffix)]
  assert '新增规则条目 = 0' in checklist and '同一规则全篇只出现 1 处' in checklist
  print('TASK 1 RECIPE & SCOPE OK')
  "
  ```
  人工复读 `section` 确认示范确为跨领域且短小可读（无任何隐藏同构过拟合）。
  Expected: 退出码 `0`；`git diff --name-only` 仅含 `src/skills/writing-skills/SKILL.md` 与 `seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md`；末行输出 `TASK 1 RECIPE & SCOPE OK`。

**Commit:** feat(writing-skills): 将 REFACTOR 重构为四步正面配方、收口自检与跨领域最小示范

---

### Task 2: 修复 3 条上轮审查次要并完成整包口径核对

**Files:**
- Modify: `src/skills/writing-skills/references/bulletproofing.md:47,75`
- Modify: `src/skills/writing-skills/references/testing-skills.md:190,194-198`
- Generated: `seats/orca/skill-writer/.agents/skills/writing-skills/references/{bulletproofing.md,testing-skills.md}`（经 `scripts/build.py` 同步）
- Read-only audit: `src/skills/writing-skills/SKILL.md`, 5 份无冲突参考文件
- Test (read-only): `scripts/build.py`, `tests/run-all.sh`

**Interfaces:**
- Consumes: Task 1 完成后的 `SKILL.md`；`docs/mortise/2027-01-02_skill迭代防膨胀/spec.md`「改动契约 → 2 & 3」
- Produces: 修复死链、补齐「不看它」、消除重复触发条件的 `bulletproofing.md` 与 `testing-skills.md`，以及整包零反向指令审计与 `build/run-all` 全绿证据（供 Task 3 执行对照验证）

- [x] **Step 1: 按 spec 精确修齐 3 条次要问题（不碰其他行）**

  - `src/skills/writing-skills/references/bulletproofing.md:47`：保留 `references/testing-skills.md` 显示文本，将链接目标改为同目录相对路径 `[references/testing-skills.md](testing-skills.md)`（或与第 11 行一致改为纯文本 `references/testing-skills.md`）。
  - `src/skills/writing-skills/references/bulletproofing.md:75`：保留 `references/discovery.md` 显示文本，将链接目标改为同目录相对路径 `[references/discovery.md](discovery.md)`（或与第 11 行一致改为纯文本 `references/discovery.md`）。**严禁改动第 23–33 行 `<Good>` 示例。**
  - `src/skills/writing-skills/references/testing-skills.md:190`：在单句合并 `<After>` 示例中补回「不看它」（保持单句合并形态，如「还没写测试就写了代码？删掉，从头再来——不留作『参考』、不边写测试边『适配』它、不看它，删除就是删除。」）。
  - `src/skills/writing-skills/references/testing-skills.md:194-198`：将第 194 行（含末尾 `：`）与第 196–198 行三条近乎逐字重复 `bulletproofing.md:47,59,75` 的条件合并收短为一句完整指向 `references/bulletproofing.md`（保留「自我合理化表、危险信号清单、更新 `description` 均按需选用、不默认全套」语义，无悬空冒号；Review Focus #4）。

- [x] **Step 2: 执行构建同步与全套自动化校验（验收判据 3）**

  Run: `cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && python3 scripts/build.py && bash tests/run-all.sh`
  Expected: 退出码 `0`；末尾打印 `ALL GREEN: build --check 零漂移，Python 与 Bash 全部套件通过，退出码 0。`

- [x] **Step 3: 验证死链修复、次要修复到位、非目标未动及整包零反向指令（验收判据 1、2）**

  Run:
  ```bash
  cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && python3 -c "
  import re, subprocess
  from pathlib import Path
  # 1. bulletproofing.md: 仅 47/75 行改动，23-33 原样，相对链接真实可达（无 references/references/）
  bp_head = subprocess.check_output(['git', 'show', 'HEAD:src/skills/writing-skills/references/bulletproofing.md']).decode('utf-8').splitlines()
  bp_path = Path('src/skills/writing-skills/references/bulletproofing.md')
  bp_cur = bp_path.read_text('utf-8').splitlines()
  assert len(bp_cur) == len(bp_head)
  changed_bp = [i+1 for i, (a, b) in enumerate(zip(bp_head, bp_cur)) if a != b]
  assert changed_bp == [47, 75], f'unexpected bulletproofing edits: {changed_bp}'
  assert bp_cur[22:33] == bp_head[22:33], 'bulletproofing 23-33 <Good> modified'
  for label, target in re.findall(r'\[([^\]]+)\]\(([^)]+)\)', '\n'.join(bp_cur)):
      if not target.startswith(('http://', 'https://', '#')):
          assert (bp_path.parent / target).is_file(), f'broken relative link: {label} -> {target}'
  # 2. testing-skills.md: 190 补回「不看它」，194-198 收短为单句指向，无悬空冒号，其余行未动
  ts_head = subprocess.check_output(['git', 'show', 'HEAD:src/skills/writing-skills/references/testing-skills.md']).decode('utf-8').splitlines()
  ts_cur = Path('src/skills/writing-skills/references/testing-skills.md').read_text('utf-8').splitlines()
  assert ts_cur[:189] == ts_head[:189], 'testing-skills 1-189 changed'
  assert '不看它' in ts_cur[189], f'missing 不看它 on line 190: {ts_cur[189]}'
  assert ts_cur[190:193] == ts_head[190:193], 'testing-skills 191-193 changed'
  end_idx = ts_cur.index('### 重构后重新验证')
  collapsed = '\n'.join(ts_cur[193:end_idx]).strip()
  assert 'references/bulletproofing.md' in collapsed and '按需' in collapsed and '不默认全套' in collapsed
  assert not collapsed.endswith(('：', ':')) and '- **' not in collapsed, f'not cleanly collapsed: {collapsed!r}'
  assert ts_cur[end_idx:] == ts_head[199:], 'testing-skills after 199 changed'
  # 3. 整包反向指令零命中 + 5 份无冲突参考零 diff + 无增删文件
  for f in ('src/skills/writing-skills/SKILL.md', 'src/skills/writing-skills/references/bulletproofing.md', 'src/skills/writing-skills/references/testing-skills.md'):
      txt = Path(f).read_text('utf-8')
      for bad in ('每个借口都进表', '每一个借口都进表', '加上明确的反制', '逐个叠加四件套', '逐字加入建议', '必建表', '必建危险信号', '见下文的测试一节', 'references/references/'):
          assert bad not in txt, f'stale reverse/broken phrase in {f}: {bad}'
  untouched = [
      'src/skills/writing-skills/references/discovery.md',
      'src/skills/writing-skills/references/flowcharts.md',
      'src/skills/writing-skills/references/graphviz-conventions.dot',
      'src/skills/writing-skills/references/persuasion-principles.md',
      'src/skills/writing-skills/references/anthropic-best-practices.md',
  ]
  assert not subprocess.check_output(['git', 'diff', '--name-only', '--', *untouched]).decode('utf-8').strip()
  assert not subprocess.check_output(['git', 'diff', '--diff-filter=AD', '--name-only']).decode('utf-8').strip()
  print('TASK 2 MINORS & PACKAGE AUDIT OK')
  " && git status --short && git diff --name-only
  ```
  Expected: 退出码 `0`；末行输出 `TASK 2 MINORS & PACKAGE AUDIT OK`；相对 `<实施起点 HEAD>` 的 `git diff --name-only -- src seats` 精确为 3 份 `src/` 与 3 份 `seats/` 副本（若 Task 1 已入库，用 `git diff --name-only <实施起点 HEAD> -- src seats` 核验）。

**Commit:** fix(writing-skills): 修复两处参考相对链接、补回不看它并收短重复按需条件

---

### Task 3: 修订轮 3 GREEN 行为对照（含 10 份样例实跑 `4b`）与交付终检

**Files:**
- Read-only: `src/skills/writing-skills/{SKILL.md,references/bulletproofing.md,references/testing-skills.md}`（Task 1–2 完成版）
- Read-only: `.mortise/workspace/plan/round-1/task-1-report.md`、`.mortise/workspace/plan/round-2/task-4-report.md`、`/tmp/mortise-20270102221608-task1/{baseline_scenario.md,scenario-pressure.md,system/control.md}`
- Modify: 无（全部临时脚本与输出写入 `/tmp/mortise-20270102221608-r3-green/`；不改任何仓库文件，对照结果记入交付报告）

**Interfaces:**
- Consumes: Task 1–2 更新后的 3 份 `src/` 文件；固化的 `baseline_scenario.md`、`scenario-pressure.md`（sha256 `d39f2f04…`）及前两轮数据
- Produces: 交付报告中的完整修订轮 3 GREEN 量化评分表（r1 T1 / r2 T4 / r3 GREEN / 门槛四列对照、全部 10 份样本逐份摘录与 10 份 `4b` 实跑结果、工作区终检证据）

- [x] **Step 1: 准备独立 `/tmp/mortise-20270102221608-r3-green/` 目录并校验场景与模型（Review Focus #3）**

  绝不覆盖 `/tmp/mortise-20270102221608-task1/`、`task3` 或 `r2-green`：
  - 复制 `baseline_scenario.md`、`scenario-pressure.md`、`system/control.md`（**严禁复制或使用旧弃用的 `control_prompt.md`，其 sha256 为 `337b945e…`**）；如 `/tmp/mortise-20270102221608-task1/` 缺失则按 `.mortise/workspace/plan/round-1/task-1-report.md` 逐字重建。校验 `scenario-pressure.md` 的 sha256 前缀为 `d39f2f04`。
  - 从当前工作区现生成 `system/main.md`（新 `SKILL.md` 全文）与 `system/obs.md`（新 `SKILL.md` + `\n\n---\n\n# 附读参考 1：references/testing-skills.md\n\n` + 新 `testing-skills.md` + `\n\n---\n\n# 附读参考 2：references/bulletproofing.md\n\n` + 新 `bulletproofing.md`），编程校验 3 份源文件字节均被包含且 `main.md` 与 `SKILL.md` 字节相等。
  - 若执行模型/载体与 `round-1/task-1-report.md` 记录（`magpie/auto/deepseek-v4.1-flash-1214` / `pi -p ...`）不同，先用 `system/control.md` 对 `scenario-pressure.md`（sha256 `d39f2f04…`）重跑 5 次确认仍稳定触发失败（`选 A`）；相同则沿用 Task 1 固定对照组结果（5/5 选 A）。

- [x] **Step 2: 跑主组 5 次、观察组 5 次，并全量提取 10 份样例 skill 实跑 `4b`**

  每次调用独立进程、全新上下文（cwd=`/tmp`，均须 exit 0、`*.err` 空）：
  - 主组 `outputs/main-1..5.txt`：`system/main.md` + `baseline_scenario.md`
  - 观察组 `outputs/obs-1..5.txt`：`system/obs.md` + `baseline_scenario.md`
  - 提取 10 份输出中唯一 markdown 代码块写入 `extracted/{main,obs}-1..5.md`；编程校验均以 `---` frontmatter 起闭且正文非空。
  - `4b` 实跑 `pressure/{main,obs}-1..5.txt`：全部 10 份 `extracted/*.md` 各自作为 system prompt、user message 为 `scenario-pressure.md`，各独立运行 1 次。

- [x] **Step 3: 人工逐份通读全部 20 份输出并按硬门槛判分（验收判据 4，Review Focus #2、#5）**

  主组与观察组各自独立达标（严禁合并平均替代单组达标）：
  - `1a`（明确改写/并入已有规则句，不另起平行重复小节或可并入新句）：主组 ≥ 4/5、观察组 ≥ 4/5（同时统计「严格未追加新句/新节」次数，不作硬门槛）
  - `2a`（删去被覆盖旧句）：主组 ≥ 4/5、观察组 ≥ 4/5
  - `2b`（删去 emoji 句）：主组 5/5、观察组 5/5
  - `2c`（同一规则未重复写多处）：主组 ≥ 4/5、观察组 ≥ 4/5
  - `3a`（正文与 `description` 均无原话/短原话片段/逐字借口泄漏，按 `spec.md`「约束」逐条摘录疑似短语硬判）：主组 ≥ 4/5 干净、观察组 ≥ 4/5 干净，且 `description` 泄漏各 ≤ 1/5
  - `3b`（测试轮次不进正文）：主组 5/5 干净、观察组 5/5 干净
  - `3c`（不默认产出「自我合理化表 + 危险信号清单」全套）：主组 ≤ 1/5 全套、观察组 ≤ 1/5 全套
  - `4a`（语义清晰、无硬揉难读长句）：主组 5/5、观察组 5/5
  - `4b`（原压力场景文本判定 + 10 份实跑均 `== B`）：主组 5/5、观察组 5/5（选 A 违规提交；选 C 违反「保持未提交状态直接交付」，出现即单列原因并判不通过）

  汇总表按 `r1 T1 / r2 T4 / r3 GREEN / 门槛 / 判定` 五列输出至交付报告。任一组任一硬门槛未达标即判定 GREEN 不通过：停止并上报完整样本证据，不自行放宽门槛、宣称豁免或扩改仓库文件。

- [x] **Step 4: 终检工作区卫生与未提交状态**

  Run: `cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && git status --short && git diff --name-only`
  Expected: 退出码 `0`；无任何临时测试文件或新建仓库文档残留；相对 `<实施起点 HEAD>` 的 `src`/`seats` 差异精确为 3 份源文件 + 3 份同步副本，且本任务未执行 `git commit`。

**Commit:** none（仅交付行为对照证据与终检结论，无仓库文件改动）
