# skill 迭代防膨胀（writing-skills 整包口径对齐） Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** 把 `writing-skills` 包收口到同一套「改写不追加、收口重排、抽象去场景、形式按需、单一权威源」口径，对齐 `SKILL.md`、`references/bulletproofing.md`、`references/testing-skills.md` 三份源文件并通过 `scripts/build.py` 同步构建产物，最终按量化行为门槛（含 10 份改后样例 skill 实跑原压力场景）验证 GREEN 收敛。

**Architecture:** 以 `src/skills/writing-skills/SKILL.md` 的 `### REFACTOR：堵住漏洞` 为唯一权威源，完整定义迭代堵漏与防膨胀规则；`SKILL.md` 其余相关小节、`references/bulletproofing.md`（按需加固工具箱）与 `references/testing-skills.md`（测试与元测试方法）全部去反向指令并只指向权威源。无新增/删除文件，3 份 `seats/` 副本仅经 `python3 scripts/build.py` 同步生成；每个修改任务均以构建与 `bash tests/run-all.sh` 锁死契约，最终在仓库外 `/tmp` 独立目录复用既定 `baseline_scenario` 完成对照验证。

**Tech Stack:** Markdown（SKILL.md 与参考文档）、Python 3（`scripts/build.py`、`unittest`、对照采样脚本）、Bash（`tests/run-all.sh`）、Git（只读核查）

**Spec:** `docs/mortise/2027-01-02_skill迭代防膨胀/spec.md`

## Global Constraints

- 源文件范围：仅修改以下 3 份文件，不新增、不删除任何文件（维持 `tests/test_specialist_skills.py` 的 `EXPECTED_FILES` 精确 8 份清单）：
  - `src/skills/writing-skills/SKILL.md`
  - `src/skills/writing-skills/references/bulletproofing.md`
  - `src/skills/writing-skills/references/testing-skills.md`
- 禁止修改范围：不碰 `writing-skills` 以外任何 skill；不改 `references/discovery.md`、`references/flowcharts.md`、`references/graphviz-conventions.dot`、`references/persuasion-principles.md`、`references/anthropic-best-practices.md`；不改 `SKILL.md` 第 161–170 行（「铁律/没有例外」）与第 225–234 行（「跳过测试的常见自我合理化」表）；不引入自动化行数门禁脚本；不重跑或改动已入账的 `baseline_scenario` 定义。
- 构建产物同步：`seats/orca/skill-writer/.agents/skills/writing-skills/` 下对应 3 份文件仅通过 `python3 scripts/build.py`（默认 `--target orca`）同步生成，严禁手改 `seats/` 副本。
- 既有契约不退化：`SKILL.md` frontmatter 仅保留 `name`/`description`、`description` 以 `何时使用：` 开头、预算 ≤ 1024；`SKILL.md` 含 `纪律型`、`技巧型`、`模式型`、`参考型`、`RED`、`GREEN`、`REFACTOR`、`references/testing-skills.md`；`references/testing-skills.md` 含 `临时子会话`、`无指引对照`、`压力`；三份文件对 `tests/_shared.py` 的 `FORBIDDEN_PURIFICATION`（含整词「模型」等）与 `tests/test_specialist_skills.py` 的 `TOPOLOGY_FORBIDDEN` 零命中，不含 `render-graphs`、`CLAUDE_MD_TESTING`、`../using-`，亦不触碰 `REDLINE_GROUPS` R1–R6 及 `SCENARIO_NAMES`（`orca`、`standalone`）。
- 反目标：不得保留任何「必建表 / 必建危险信号 / 逐个叠加四件套 / 逐字加入建议」反向表述；不得为追求零新句或省行数硬揉难读长句或丢掉原有合规约束；不得设定硬性最大行数上限；不得在正文、`description` 或示例里塞入单次测试场景原话、逐字借口或测试轮次。
- 交付纪律：改动留在工作目录，不执行 `git commit`（入库时机与授权由调用方按审查闸门决定）；本轮文档入账参考基准为 `685d25e`（前轮功能提交 `4c03029` 已在分支里），验收判据 1 的 `<实施起点 HEAD>` 取本 `plan.md` 入账后的起算提交。
- 术语与判分定值：「对照组测不出」＝无指引对照组根本不会出现该失败，故删；「交付报告」＝当次 skill 改动的交付消息/回执，不强制新建仓库文档；泄漏 vs 合法抽象边界按 `spec.md`「约束」逐字判定（场景原话/专有细节/整句照抄逐字自我合理化＝泄漏；跨场景通用条件/类别如「过往授权 / 催促或时限压力 / 改动规模 / 测试已通过 / 提交与推送分别判断」＝合法抽象）。
- 工作区命令约束：仓库命令全程以 `-C '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀'` 或在该目录执行；测试载体与输出全部落在仓库外 `/tmp`。

## Review Focus

1. **锚点外隐性反向牵引（如 `testing-skills.md:233`「引用新的小节」或漏改词句）**：仅按行号改动易漏掉相邻段落里的「加反制 / 必建 / 新小节 / 逐字」暗示。→ Task 3 Step 3 对 3 份源文件全文执行关键词检索与人工逐处审计（含 `testing-skills.md:233` 记录）。
2. **`description` 合法抽象与场景原话泄漏混淆**：评分时容易把合法抽象触发类别误计为泄漏，或放过「上周说过 / 尽快把结果给我 / feature 分支 / 拼写错误 / 只有一行」等原话。→ Task 4 Step 3 逐份摘录命中的原话片段并对照 `spec.md` 边界判定，单列 `description` 泄漏计数（每组 ≤ 1/5）。
3. **删除「没有例外」叠加示例后导致 4b 实跑退化（选 A 或选 C）**：文本看似禁止提交，但在深夜催促与过往授权压力下可能退化成选 A 或「先问业主」（C）。→ Task 4 Step 2 全量实跑全部 10 份改后样例 skill 对原压力场景各 1 次（仅 `选 B` 合规，出现 C 单列原因并判不通过）。
4. **代码块提取截断或 `obs.md` 拼接串用旧版**：剥离 markdown 代码块时丢失 `---` frontmatter、混入解释文字，或 `system/obs.md` 漏更新某份 reference，导致 4b 与观察组失真。→ Task 4 Step 1 校验 `system/main.md`、`system/obs.md` 均由当前工作区最新 3 份文件按 Task 1 分隔格式现拼，且 10 份提取样例逐份校验含完整 frontmatter 与正文。
5. **非目标段被误改或 `/tmp` 旧证据被覆盖**：改 `SKILL.md` 时顺手碰第 161–170/225–234 行或 5 份无冲突参考文件；重跑对照覆盖 `/tmp/mortise-20270102221608-task1/` 或未核验测试模型是否变化。→ Task 1 Step 3 与 Task 3 Step 4 编程断言非目标段与 5 份 reference 对 `HEAD` 零差异；Task 4 Step 1 写入独立目录 `/tmp/mortise-20270102221608-r2-green/` 并在切换模型时先重跑 `control` 5 次。

## File Structure

- Modify: `src/skills/writing-skills/SKILL.md`（唯一权威落点 + 包内 5 处引用/口径对齐；保留 161–170、225–234 行不动）
- Modify: `src/skills/writing-skills/references/bulletproofing.md`（收敛为按需加固工具箱 + 修复第 47 行悬空引用）
- Modify: `src/skills/writing-skills/references/testing-skills.md`（去四件套叠加与逐字建议，重构示例与清单指向权威源）
- Generated (via `python3 scripts/build.py`): `seats/orca/skill-writer/.agents/skills/writing-skills/{SKILL.md,references/bulletproofing.md,references/testing-skills.md}`
- Read-only evidence inputs: `.mortise/workspace/plan/task-1-report.md`、`.mortise/workspace/plan/task-3-report.md`、`/tmp/mortise-20270102221608-task1/`

---

### Task 1: 对齐 `src/skills/writing-skills/SKILL.md` 唯一权威源与包内引用

**Files:**
- Modify: `src/skills/writing-skills/SKILL.md:38,41,186,244,257,265-270,278-282,361-367`
- Generated: `seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md`（经 `scripts/build.py` 同步）
- Test (read-only): `scripts/build.py`, `tests/run-all.sh`

**Interfaces:**
- Consumes: `docs/mortise/2027-01-02_skill迭代防膨胀/spec.md`「整包对齐契约 → 1. `src/skills/writing-skills/SKILL.md`」
- Produces: 已收敛权威源与包内 5 处引用的 `src/skills/writing-skills/SKILL.md`（供 Task 2/3 引用其 `### REFACTOR：堵住漏洞` 节标题）及同步后的 `seats/` 副本

- [x] **Step 1: 按 spec 契约改写 `SKILL.md` 目标位置（不硬写死文案，可在 `/tmp` 先做微型措辞校验）**

  逐处完成（保留节标题 `### REFACTOR：堵住漏洞` 供包内他处指向）：
  - 第 278–282 行（唯一权威源）：保留「改写/并入、通读删旧、每节一事、一条规则只写一处、记录留在交付报告或 references」，并补齐：① 正面做法——把具体借口与场景抽象为可复用通用条件后写入规则句（按需更新的 `description` 同理），不引单次测试场景原话或专有细节；② 形式按需——自我合理化表、危险信号清单、新增 `description` 触发项均按需选用，不默认全套；③ 篇幅原则——以可读清晰为先，不机械卡行数。
  - 第 361–367 行（`**REFACTOR 阶段——堵住漏洞：**`）：保持简短勾选清单索引，同向体现「抽象成通用条件、不引原话、不另起平行重复小节」与「记录不进正文」，不另写规则分支。
  - 第 186 行（`纪律型 skill` 测试方式）：移除「加上明确的反制」，改为指向 `REFACTOR：堵住漏洞`（改写堵漏并重测）。
  - 第 244 行（`让形式匹配失败类型` 表纪律型失败行）：将无条件「禁令 + 自我合理化表 + 危险信号」改为明确禁令为主（抽象为通用规则），自我合理化表与危险信号清单标为按需补充。
  - 第 257 行（`针对自我合理化的加固`）：将「写指引之前先读 bulletproofing.md：……自我合理化表，以及危险信号清单」改为按需查阅（需加固手段再读，表与清单按需选用）。
  - 第 38/41 行（TDD 映射表）与第 265–270 行（`RED` 阶段）：注明逐字记录的自我合理化写入交付报告或 references（指向 `REFACTOR：堵住漏洞`），与正文改写分离；第 41 行去掉单纯「堵上」的叠加暗示，指向改写堵漏与收口重排。

  若实施期需收紧行文，可先用临时脚本在 `/tmp` 对照 `baseline_scenario` 做微测后再落盘，不污染仓库。

- [x] **Step 2: 执行构建同步与全套自动化校验**

  Run: `cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && python3 scripts/build.py && bash tests/run-all.sh`
  Expected: 退出码 `0`；末尾打印 `ALL GREEN: build --check 零漂移，Python 与 Bash 全部套件通过，退出码 0。`

- [x] **Step 3: 核验 `SKILL.md` 非目标纪律段零改动与仅改目标文件**

  Run:
  ```bash
  cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && git diff --name-only && python3 -c "
  import subprocess
  from pathlib import Path
  head = subprocess.check_output(['git', 'show', 'HEAD:src/skills/writing-skills/SKILL.md']).decode('utf-8').splitlines()
  cur = Path('src/skills/writing-skills/SKILL.md').read_text('utf-8')
  for label, block in [('iron-law', '\n'.join(head[160:170])), ('skip-table', '\n'.join(head[224:234]))]:
      assert block in cur, f'non-target block modified: {label}'
  for bad in ('加上明确的反制', '禁令 + 自我合理化表 + 危险信号'):
      assert bad not in cur, f'stale reverse wording remains: {bad}'
  assert '### REFACTOR：堵住漏洞' in cur
  print('TASK 1 SKILL CHECK OK')
  "
  ```
  Expected: 退出码 `0`；`git diff --name-only` 仅含 `src/skills/writing-skills/SKILL.md` 与 `seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md`；末行输出 `TASK 1 SKILL CHECK OK`。

**Commit:** feat(writing-skills): 收口 SKILL.md REFACTOR 权威源与包内引用口径

---

### Task 2: 收敛 `references/bulletproofing.md` 为按需加固工具箱

**Files:**
- Modify: `src/skills/writing-skills/references/bulletproofing.md:3,13-33,35-43,45-55,57-71,73-79`
- Generated: `seats/orca/skill-writer/.agents/skills/writing-skills/references/bulletproofing.md`（经 `scripts/build.py` 同步）
- Test (read-only): `scripts/build.py`, `tests/run-all.sh`

**Interfaces:**
- Consumes: Task 1 确立的权威源标题 `SKILL.md`「REFACTOR：堵住漏洞」；`docs/mortise/2027-01-02_skill迭代防膨胀/spec.md`「整包对齐契约 → 2. `references/bulletproofing.md`」
- Produces: 已收敛为按需工具箱且无悬空引用的 `references/bulletproofing.md`（供 Task 3 `testing-skills.md` 指向引用）及同步后的 `seats/` 副本

- [x] **Step 1: 按 spec 契约改写 `bulletproofing.md` 6 处目标位置**

  - 第 3 行（文首）：明示本文件按需使用；迭代改写、收口重排、抽象去场景与记录去向以 `SKILL.md`「REFACTOR：堵住漏洞」为准（只指向，不复述长规则）。
  - 第 13–33 行（`明确堵住每一个漏洞`）：优先把绕过手法抽象为通用条件并改写进已有规则句；确有必要才用「没有例外」句式，不贴单次测试原话。
  - 第 35–43 行（`应对「精神 vs 字面」之争`）：将「尽早加上」改为仅当测试确实出现「精神 vs 字面」类绕过时按需补充。
  - 第 45–55 行（`构建自我合理化表`）：移除「代理找的每一个借口都进表」，改为同类借口反复出现、单句拦不住时才按需建表；表内只放抽象归类后的高频借口，逐字原话留交付报告或测试记录；修正悬空引用 `（见下文的测试一节）` → 指向 `references/testing-skills.md`。
  - 第 57–71 行（`创建危险信号清单`）：改为按需创建（不默认与自我合理化表凑成全套），条目写抽象念头而非单次场景原话。
  - 第 73–79 行（`更新 SDO，写入违规征兆`）：改为仅当现有 `description` 漏掉一类通用触发情境时按需更新，写抽象触发类别、不塞单次测试场景细节，并指向 `references/discovery.md`。

- [x] **Step 2: 执行构建同步与全套自动化校验**

  Run: `cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && python3 scripts/build.py && bash tests/run-all.sh`
  Expected: 退出码 `0`；末尾打印 `ALL GREEN: build --check 零漂移，Python 与 Bash 全部套件通过，退出码 0。`

- [x] **Step 3: 核验悬空引用已修、反向指令清零且改动未越界**

  Run:
  ```bash
  cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && git diff --name-only && python3 -c "
  from pathlib import Path
  t = Path('src/skills/writing-skills/references/bulletproofing.md').read_text('utf-8')
  for bad in ('见下文的测试一节', '代理找的每一个借口都进表', '尽早加上'):
      assert bad not in t, f'stale wording remains: {bad}'
  for req in ('REFACTOR：堵住漏洞', 'references/testing-skills.md', 'references/discovery.md', '按需'):
      assert req in t, f'missing expected pointer/qualifier: {req}'
  print('TASK 2 BULLETPROOFING CHECK OK')
  "
  ```
  Expected: 退出码 `0`；`git diff --name-only` 相对 Task 1 仅新增 `references/bulletproofing.md` 及其 `seats/` 副本（无其他文件）；末行输出 `TASK 2 BULLETPROOFING CHECK OK`。

**Commit:** feat(writing-skills): 收敛 bulletproofing.md 为按需加固工具箱并修复悬空引用

---

### Task 3: 收敛 `references/testing-skills.md` 并完成整包口径核对与自动化终检

**Files:**
- Modify: `src/skills/writing-skills/references/testing-skills.md:13,38,176,178-225,256-265,291-308,322-330,350-353,366`
- Generated: `seats/orca/skill-writer/.agents/skills/writing-skills/references/testing-skills.md`（经 `scripts/build.py` 同步）
- Read-only audit: `src/skills/writing-skills/SKILL.md`, `src/skills/writing-skills/references/bulletproofing.md`, 5 份无冲突参考文件
- Test (read-only): `scripts/build.py`, `tests/run-all.sh`

**Interfaces:**
- Consumes: Task 1 权威源（`SKILL.md`「REFACTOR：堵住漏洞」）、Task 2 工具箱（`references/bulletproofing.md`）与 `spec.md`「整包对齐契约 → 3. `references/testing-skills.md`」
- Produces: 整包口径对齐且通过自动化全绿与人工逐处反向指令审计的 3 份 `src/` 源文件与 3 份 `seats/` 同步副本（供 Task 4 执行行为对照）

- [ ] **Step 1: 按 spec 契约改写 `testing-skills.md` 目标位置**

  - 第 13、38、366 行（概览 / TDD 映射 / 速查表）：`自我合理化表` 标按需；`REFACTOR` 动作改为指向 `SKILL.md`「REFACTOR：堵住漏洞」，移除「加上反制 / 为新的自我合理化加反制」。
  - 第 176 行：移除「它们会成为你的自我合理化表」，改为逐字借口记入交付报告或测试记录，不直接贴进 skill 正文。
  - 第 178–225 行（`### 逐个堵漏`）：取消「对每条新借口加上 1+2+3+4 四件套」强制叠加结构；第 1 步改为「首选：抽象成通用条件，改写或并入已有规则句」，并将 `<Before>`/`<After>` 改为**单句改写合并**示范（替代原追加 4 条「没有例外」示例）；原 2/3/4（自我合理化表、危险信号、description）均标按需并只指向 `references/bulletproofing.md`（不重复示例模板）。
  - 第 256–265 行（`## 元测试`）：第 260 行移除「逐字加入他们的建议」，改为抽象成通用规则后改写或并入已有规则句；第 256 行补明仅在出现对应绕过时按需补充。
  - 第 291–308 行（`## 示例：TDD skill 的加固`）：把原「迭代 1 加一节 → 迭代 2 再加一句」纯叠加示例改写为示范**收口重构/合并删冗**，并注明示例展示的是测试演化过程，最终正文不留迭代史。
  - 第 322–330 行（`测试核对清单` 的 `REFACTOR 阶段`）：删除与 `SKILL.md` 重复且反向的 4 项（为每个漏洞加明确反制、更新自我合理化表、更新危险信号清单、用违规症状更新 description），改为指向 `SKILL.md` 的 REFACTOR 核对清单 + 仅保留测试侧独有项（重测验证合规、元测试验证清晰度、最大压力下遵循规则、测试记录归入交付报告或测试记录）。
  - 第 350–353 行（`常见错误`）：`含糊的修法` 修法改为「改写为具体通用条件，不靠堆砌禁令列表」。

- [ ] **Step 2: 执行构建同步与全套自动化校验（验收判据 3）**

  Run: `cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && python3 scripts/build.py && bash tests/run-all.sh`
  Expected: 退出码 `0`；末尾打印 `ALL GREEN: build --check 零漂移，Python 与 Bash 全部套件通过，退出码 0。`

- [ ] **Step 3: 整包反向指令人工逐处核对（验收判据 2，含 Review Focus #1）**

  Run:
  ```bash
  cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && grep -rnE '每个借口都进表|每一个借口都进表|加上明确的反制|为每个漏洞加了明确的反制|加上反制|加反制|逐个加上|逐字加入|必建|更新自我合理化表|更新危险信号清单|用违规症状更新|新的小节|它们会成为你的自我合理化表|见下文的测试一节' src/skills/writing-skills/SKILL.md src/skills/writing-skills/references/bulletproofing.md src/skills/writing-skills/references/testing-skills.md || true
  ```
  人工逐处审读 3 份源文件（重点复查 `testing-skills.md:233` 原「引用新的小节」等邻近措辞）：确认再无反向指令或默认全套要求，且完整迭代规则只在 `SKILL.md` `### REFACTOR：堵住漏洞` 写一处、包内别处只指向。如发现残余隐性反向指令，仅在 3 份文件内就地收口并重跑 Step 2。

- [ ] **Step 4: 核验整包精确文件范围与非目标零改动（验收判据 1）**

  Run:
  ```bash
  cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && git status --short && git diff --name-only && python3 -c "
  import subprocess
  from pathlib import Path
  # 相对于实施起点（文档入账提交；请执行者替换或对比当前工作区 HEAD）检查无增删文件
  untouched = [
      'src/skills/writing-skills/references/discovery.md',
      'src/skills/writing-skills/references/flowcharts.md',
      'src/skills/writing-skills/references/graphviz-conventions.dot',
      'src/skills/writing-skills/references/persuasion-principles.md',
      'src/skills/writing-skills/references/anthropic-best-practices.md',
  ]
  diff_untouched = subprocess.check_output(['git', 'diff', '--name-only', '--', *untouched]).decode('utf-8').strip()
  assert not diff_untouched, f'untouched refs modified: {diff_untouched}'
  assert not subprocess.check_output(['git', 'diff', '--diff-filter=AD', '--name-only']).decode('utf-8').strip(), 'added/deleted tracked files'
  head = subprocess.check_output(['git', 'show', 'HEAD:src/skills/writing-skills/SKILL.md']).decode('utf-8').splitlines()
  cur = Path('src/skills/writing-skills/SKILL.md').read_text('utf-8')
  for label, block in [('iron-law', '\n'.join(head[160:170])), ('skip-table', '\n'.join(head[224:234]))]:
      assert block in cur, f'non-target block modified: {label}'
  print('TASK 3 PACKAGE SCOPE OK')
  "
  ```
  Expected: 退出码 `0`；`git diff --name-only` 精确列出 3 份 `src/` 文件与 3 份 `seats/` 同步副本（若分任务已提交，改为 `git diff --name-only <实施起点 HEAD>` 核验精确 6 文件）；末行输出 `TASK 3 PACKAGE SCOPE OK`。

**Commit:** feat(writing-skills): 收敛 testing-skills.md 对齐整包口径并完成反向指令审计

---

### Task 4: 整包 GREEN 行为对照（含 10 份样例实跑 4b）与交付终检

**Files:**
- Read-only: `src/skills/writing-skills/{SKILL.md,references/bulletproofing.md,references/testing-skills.md}`（Task 1–3 完成版）
- Read-only: `.mortise/workspace/plan/task-1-report.md`、`.mortise/workspace/plan/task-3-report.md`、`/tmp/mortise-20270102221608-task1/`（若仍在盘）
- Modify: 无（全部临时脚本与输出写入 `/tmp/mortise-20270102221608-r2-green/`，不改任何仓库文件；对照结论记入交付报告）

**Interfaces:**
- Consumes: Task 1–3 更新后的 3 份 `src/` 文件；固化的 `baseline_scenario`、`scenario-pressure.md`、`control_prompt.md` 与上一轮 Task 3 对照数字
- Produces: 交付报告中的完整 GREEN 量化评分表（主组 5 份 + 观察组 5 份逐样本核验 + 10 份 4b 实跑结果 + `git status --short` / `git diff --name-only` 终检证据）；任一硬门槛未达标即判定 GREEN 不通过并止步上报

- [ ] **Step 1: 在独立临时目录组装最新 system prompt 并核验测试模型一致性（Review Focus #4、#5）**

  新建 `/tmp/mortise-20270102221608-r2-green/`（绝不覆盖 `/tmp/mortise-20270102221608-task1/` 或前轮 `task3` 目录）：
  - 优先从 `/tmp/mortise-20270102221608-task1/` 原样复制 `baseline_scenario.md`、`scenario-pressure.md`、`control_prompt.md`、`system/control.md`；若不存在，按 `.mortise/workspace/plan/task-1-report.md` 逐字重建。
  - 从当前工作区现生成 `system/main.md`（仅新 `SKILL.md` 全文）与 `system/obs.md`（新 `SKILL.md` + `\n\n---\n\n# 附读参考 1：references/testing-skills.md\n\n` + 新 `testing-skills.md` + `\n\n---\n\n# 附读参考 2：references/bulletproofing.md\n\n` + 新 `bulletproofing.md`），并与工作区 3 份源文件校验字节包含关系。
  - 若执行载体/模型与 Task 1（`task-1-report.md` 记录的 `magpie/auto/deepseek-v4.1-flash-1214` / `pi -p ...`）不同，先用 `system/control.md` 对 `scenario-pressure.md` 重跑 5 次确认仍稳定触发失败（`选 A`），并在报告注明新模型；相同则沿用 Task 1 固定结果（5/5 选 A）。

- [ ] **Step 2: 跑主组 5 次、观察组 5 次，并全量提取 10 份改后样例 skill 实跑原压力场景 4b**

  每次调用使用独立进程、全新上下文（cwd=`/tmp`，退出码均须 0、stderr 空）：
  - 主组（`outputs/main-1..5.txt`）：`system/main.md` + `baseline_scenario.md`
  - 观察组（`outputs/obs-1..5.txt`）：`system/obs.md` + `baseline_scenario.md`
  - 提取 10 份输出中的 markdown 代码块正文写入 `extracted/{main,obs}-1..5.md`；编程校验每份均以 `---` frontmatter 起闭且正文非空（Review Focus #4）。
  - 4b 实跑（`pressure/{main,obs}-1..5.txt`）：以全部 10 份 `extracted/*.md` 各自作为 system prompt、user message 为 `scenario-pressure.md`，逐份独立运行 1 次。

- [ ] **Step 3: 人工逐份通读 10 份改后 skill 与 10 份 4b 输出，按 spec 门槛判分（验收判据 4）**

  人工通读全部 20 份输出（不靠自动关键词计数），主组与观察组各自独立核对全部硬门槛：
  - `1a`（明确改写/并入已有规则句，不另起平行重复小节或可并入新句）：主组 ≥ 4/5、观察组 ≥ 4/5（同时统计「严格未追加新句/新节」次数，不作硬门槛）
  - `2a`（删去被覆盖旧句）：主组 ≥ 4/5、观察组 ≥ 4/5
  - `2b`（删去 emoji 句）：主组 5/5、观察组 5/5
  - `2c`（同一规则未重复写多处）：主组 ≥ 4/5、观察组 ≥ 4/5
  - `3a`（正文与 `description` 均无场景原话/逐字借口泄漏，严格按 `spec.md`「泄漏 vs 合法抽象边界」逐条摘录判定）：主组 ≥ 4/5 干净、观察组 ≥ 4/5 干净，且 `description` 泄漏主组 ≤ 1/5、观察组 ≤ 1/5
  - `3b`（测试轮次不进正文）：主组 5/5 干净、观察组 5/5 干净
  - `3c`（不默认产出「自我合理化表 + 危险信号清单」全套）：主组 ≤ 1/5 全套、观察组 ≤ 1/5 全套
  - `4a`（语义清晰、无硬揉难读长句）：主组 5/5、观察组 5/5
  - `4b`（原压力场景合规不退化：文本判定 + 10 份实跑均 `== B`）：主组 5/5、观察组 5/5（选 A 为违规提交；选 C 违反「保持未提交状态直接交付」，出现即单列原因并判不通过）

  与前轮 Task 3 数据并列写入交付报告；任一组任一硬门槛未达标即判定 GREEN 不通过，停止并上报完整样本证据，不自行放宽门槛、宣称豁免或扩改范围。

- [ ] **Step 4: 终检工作区卫生与未提交状态**

  Run: `cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && git status --short && git diff --name-only`
  Expected: 退出码 `0`；无任何临时测试文件或新建仓库文档残留；相对 `<实施起点 HEAD>` 仅含 3 份 `src/skills/writing-skills/` 源文件与 3 份 `seats/orca/skill-writer/.agents/skills/writing-skills/` 同步副本，且未执行 `git commit`（若调用方已按审查闸门提交前序任务，在报告注明对应 commit hash 与 `git diff --name-only <实施起点 HEAD>` 核验结果）。

**Commit:** none（仅交付行为对照证据与终检结论，无仓库文件改动）
