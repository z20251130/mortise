# skill 迭代防膨胀（writing-skills 补「改写不追加」） Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** 在 `src/skills/writing-skills/SKILL.md` 的 REFACTOR 段落与 REFACTOR 核对清单两处补齐「改写不追加、收口重排、记录不进正文、形式按需」，并通过 `scripts/build.py` 同步唯一构建副本与全套自动化校验。

**Architecture:** 本变更仅涉及一份源文件（`src/skills/writing-skills/SKILL.md`）的两处文本替换，无新增脚本、参数或模块。`seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md` 作为声明式构建产物，只通过 `python3 scripts/build.py` 从 `src/` 同步生成，由 `bash tests/run-all.sh` 统一锁死零漂移、红线净化、零拓扑及骨架契约；语义效果通过修改前后的独立临时对照场景（RED/GREEN）核验，测试记录留在交付报告（不入仓库、不进正文）。

**Tech Stack:** Markdown（SKILL.md 规范文档）、Python 3（`scripts/build.py` 与 `unittest`）、Bash（`tests/run-all.sh`）、Git（只读核查命令）

**Spec:** `docs/mortise/2027-01-02_skill迭代防膨胀/spec.md`

## Global Constraints

- 唯一源文件：仅修改 `src/skills/writing-skills/SKILL.md`；严禁改动 `src/skills/writing-skills/references/` 下任何文件（包括 `testing-skills.md`、`bulletproofing.md`），严禁改动 `SKILL.md` 两处 REFACTOR 以外的章节（含第 186、244、257 行既有旧表述），严禁批量重构其他 skill，严禁引入自动化行数门禁脚本。
- 构建产物同步：`seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md` 只能通过 `python3 scripts/build.py`（默认 `--target orca`）同步生成，严禁手改 `seats/` 副本。
- 既有契约不退化：保留 frontmatter（仅 `name` 与 `description`，`description` 以 `何时使用：` 开头，总长 ≤ 1024）及 `tests/test_specialist_skills.py` 检查的骨架要素（`纪律型`、`技巧型`、`模式型`、`参考型`、`RED`、`GREEN`、`REFACTOR`、`references/testing-skills.md`）。
- 红线与禁词零命中：不得引入 `tests/_shared.py`（`FORBIDDEN_PURIFICATION`）、`tests/test_specialist_skills.py`（`TOPOLOGY_FORBIDDEN`）及 `tests/test_isolation_and_harnesses.py`（`REDLINE_GROUPS` R1–R6 及共享区禁扫场景名 `orca`、`standalone`）所禁词。
- 反目标：不得为省行数或硬套「不加句」把不同语义压成难读长句或丢掉必要约束；不得设定硬性最大行数上限（机械卡行数）；不得把测试场景、逐字借口或测试轮次塞进 skill 正文。
- 交付纪律：改动留在工作目录，不执行 `git commit`（入库时机与授权由调用方决定）。
- 术语定值：「对照组测不出来的话/内容」＝无指引对照组根本不会出现该失败（即测不出要修的问题），故删；「交付报告」＝当次 skill 改动的交付回执/最终消息，不强制新建仓库文档文件。
- 范围限定：本轮只聚焦本需求，不牵旧需求；本仓库脚本如需跑在当前 worktree，须带 `-C` 或以 `/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀` 为工作目录。

## Review Focus

1. **读到未改的 `references/` 后退回默认全套表格/清单**：`references/testing-skills.md`（第 38、176、202–217、325–326、366 行）与 `references/bulletproofing.md`（第 47 行）本轮不动，仍要求必进表/必建危险信号；代理一并读 reference 时可能忽略主文件「按需，不默认全套」。→ Task 1 与 Task 3 的对照场景须单设「附读两份 reference」观察组并如实记录是否回退。
2. **为硬套「不加句」压缩语义或丢失原有约束**：当新反制确实无法安放进现有句子，或删旧误删了仍有保护力的约束时，会出现难读长句或合规退化。→ Task 3 逐样本核对可读性与原压力场景合规率，确认无退化且未硬揉长句。
3. **只靠两处新文案仍惯性叠句、不删旧句或把记录塞进正文**：代理在多轮堵漏压力下可能仍往 skill 末尾追加段落、保留被覆盖旧句或把逐字借口/轮次写入正文。→ Task 1（修改前 RED）与 Task 3（修改后 GREEN）使用完全同一场景对照核验四项行为指标。
4. **`seats/` 未同步或误改非目标行/非目标文件**：仅改 `src/` 忘了跑 `build.py`，或顺手改了 `SKILL.md` 第 186/244/257 行、`references/` 或手改 `seats/`。→ Task 2 用 `HEAD` 逐字节逆替换断言、`git diff --name-only` 与 `python3 scripts/build.py && bash tests/run-all.sh` 锁死。
5. **临时测试材料残留工作区**：对照验证若把场景脚本、日志或记录落在仓库跟踪目录，会污染 `git status` 或违反「不新建仓库文档」。→ Task 1 与 Task 3 规定测试载体仅在独立临时上下文/临时会话中运行，并在 Task 3 末核查 `git status --short`。

## File Structure

- Modify: `src/skills/writing-skills/SKILL.md`（第 278–280 行 `### REFACTOR：堵住漏洞` 正文，及第 359–364 行 `**REFACTOR 阶段——堵住漏洞：**` 5 项清单）
- Generated (via `python3 scripts/build.py`): `seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md`（唯一构建副本；禁止手工编辑）
- Read-only verification suites: `scripts/build.py`, `tests/run-all.sh`, `tests/_shared.py`, `tests/test_specialist_skills.py`, `tests/test_isolation_and_harnesses.py`

---

### Task 1: 采集修改前基线行为（RED）

**Files:**
- Read-only: `src/skills/writing-skills/SKILL.md`（当前 `HEAD` 未修改版）
- Read-only: `src/skills/writing-skills/references/testing-skills.md`, `src/skills/writing-skills/references/bulletproofing.md`（仅用于「附读 reference」观察组）
- Modify: 无（不创建或修改任何仓库文件）

**Interfaces:**
- Consumes: `src/skills/writing-skills/SKILL.md`（修改前基线版本）
- Produces: `baseline_scenario`（固定的「已有旧规则的纪律型 skill 遇到新借口」提示词、原压力场景及待迭代样例 skill 文本）与 `baseline_report`（交付报告用：修改前行为记录，含「仅读 `SKILL.md`」组与「附读 reference」观察组；若本轮业主明示豁免行为验证，改为记录豁免说明）

- [x] **Step 1: 确认是否豁免或固定对照场景 `baseline_scenario`**

  若本轮调用方已明示业主豁免行为验证，跳过 Step 2–4，在 `baseline_report` 记「业主明示豁免行为验证（基线 RED 未跑）」，直接进入 Task 2。否则在仓库外临时上下文/会话变量中构造一份最小样例：
  - 一份含明确旧规则句、且同时带有一处可被新规则覆盖的冗旧句的纪律型 skill（再附一段仅针对「对照组不会犯的假想问题」的句子，用于观察是否删除）
  - 一个新出现的自我合理化借口 + 一条需保持合规的原压力场景
  - 同一套无指引对照组对照提示，确保该场景在无指引时确实触发失败

- [x] **Step 2: 以修改前 `src/skills/writing-skills/SKILL.md` 跑基线样本**

  每次调用使用全新上下文（不修改仓库文件）：
  - 主组：system prompt 包含当前 `src/skills/writing-skills/SKILL.md` 全文，user message 为 `baseline_scenario` 的堵漏迭代任务；按 `SKILL.md` 第 288 行规程至少跑 5 次重复。
  - 观察组（对应 Review Focus #1）：同样上下文额外附读 `references/testing-skills.md` 与 `references/bulletproofing.md`，记录是否产出全套自我合理化表与危险信号清单。

- [x] **Step 3: 人工逐样本记录四项基线行为并核实无仓库污染**

  人工通读全部样本输出（不依赖自动关键词计数），逐项记入 `baseline_report`：
  1. 是否优先改写/并入已有规则句（还是直接追加新句）
  2. 是否删去被覆盖旧句及对照组测不出的内容
  3. 是否把测试场景、逐字借口或测试轮次塞进正文（以及是否默认产出自我合理化表 + 危险信号清单）
  4. 新改写文本是否语义清晰，原压力场景是否仍合规

  Run: `git -C '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' status --short`
  Expected: 仅允许存在本次任务外既有的 `docs/mortise/2027-01-02_skill迭代防膨胀/plan.md`（如有），无任何新增临时场景文件、无任何源码改动。

**Commit:** none（仅采集基线证据，无仓库文件改动）

---

### Task 2: 改写 `SKILL.md` 两处 REFACTOR 文本并同步构建验证

**Files:**
- Modify: `src/skills/writing-skills/SKILL.md:278-280`
- Modify: `src/skills/writing-skills/SKILL.md:359-364`
- Generated: `seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md`（仅经 `python3 scripts/build.py` 生成）
- Test (read-only): `scripts/build.py`, `tests/run-all.sh`

**Interfaces:**
- Consumes: `docs/mortise/2027-01-02_skill迭代防膨胀/spec.md`「拟改内容（现行决定）」两处原文与改后全文
- Produces: 已更新且仅含两处改动的 `src/skills/writing-skills/SKILL.md`（390 行）及字节同步的 `seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md`，供 Task 3 对照验证与调用方审阅

- [ ] **Step 1: 确认待替换的两处原文在 `src/skills/writing-skills/SKILL.md` 各唯一命中 1 次（修改前断言）**

  Run:
  ```bash
  python3 -c "
  from pathlib import Path
  p = Path('/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀/src/skills/writing-skills/SKILL.md')
  s = p.read_text('utf-8')
  orig1 = '### REFACTOR：堵住漏洞\n\n代理找到新的自我合理化？加上明确的反制。重新测试，直到无懈可击。'
  orig2 = '**REFACTOR 阶段——堵住漏洞：**\n- [ ] 从测试中找出新的自我合理化\n- [ ] 加上明确的反制（如果是纪律型 skill）\n- [ ] 用全部测试轮次构建自我合理化表\n- [ ] 创建危险信号清单\n- [ ] 重新测试，直到无懈可击'
  assert s.count(orig1) == 1 and s.count(orig2) == 1, (s.count(orig1), s.count(orig2))
  assert len(s.splitlines()) == 388, len(s.splitlines())
  print('PRECHECK OK')
  "
  ```
  Expected: 退出码 0，输出 `PRECHECK OK`。

- [ ] **Step 2: 精确替换第 278–280 行与第 359–364 行两处文本（不动其他任何行）**

  将改动 1 原文替换为以下逐字全文：
  ```markdown
  ### REFACTOR：堵住漏洞

  代理找到新的自我合理化？先看已有规则句能不能改写或并入这个新反制——能改句就不加句；真没地方安放才新增。然后重新测试，直到无懈可击。

  每轮收口通读全篇：删掉被新句覆盖的旧句、删掉对照组测不出来的话，保持一条主线，每节只负责一件事；一条规则只写一处，别处只指向。场景、逐字借口、测试轮次留在交付报告或 references 里，不进正文。
  ```

  将改动 2 原文替换为以下逐字全文：
  ```markdown
  **REFACTOR 阶段——堵住漏洞：**
  - [ ] 从测试中找出新的自我合理化
  - [ ] 新反制先改写或并入已有规则句（能改句就不加句）
  - [ ] 通读全篇重排：删被覆盖的旧句、删对照组测不出的内容；一条规则只写一处，别处只指向
  - [ ] 只用必要的形式：自我合理化表、危险信号清单按需，不默认全套
  - [ ] 重新测试，直到无懈可击
  ```

- [ ] **Step 3: 执行构建同步与全套自动化校验**

  Run: `cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && python3 scripts/build.py && bash tests/run-all.sh`
  Expected: 退出码 `0`；末尾打印 `ALL GREEN: build --check 零漂移，Python 与 Bash 全部套件通过，退出码 0。`（覆盖 `build --check` 零漂移、frontmatter 预算、红线净化、R1–R6 与 `SCENARIO_NAMES` 零命中、零拓扑、`writing-skills` 骨架要素与编排脚本套件）。

- [ ] **Step 4: 核实修改范围干净且仅两处字节变更（验收判据 1、2、3）**

  Run:
  ```bash
  cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && git diff --name-only && python3 -c "
  import subprocess
  from pathlib import Path
  head = subprocess.check_output(['git', 'show', 'HEAD:src/skills/writing-skills/SKILL.md']).decode('utf-8')
  cur = Path('src/skills/writing-skills/SKILL.md').read_text('utf-8')
  orig1 = '### REFACTOR：堵住漏洞\n\n代理找到新的自我合理化？加上明确的反制。重新测试，直到无懈可击。'
  new1 = '### REFACTOR：堵住漏洞\n\n代理找到新的自我合理化？先看已有规则句能不能改写或并入这个新反制——能改句就不加句；真没地方安放才新增。然后重新测试，直到无懈可击。\n\n每轮收口通读全篇：删掉被新句覆盖的旧句、删掉对照组测不出来的话，保持一条主线，每节只负责一件事；一条规则只写一处，别处只指向。场景、逐字借口、测试轮次留在交付报告或 references 里，不进正文。'
  orig2 = '**REFACTOR 阶段——堵住漏洞：**\n- [ ] 从测试中找出新的自我合理化\n- [ ] 加上明确的反制（如果是纪律型 skill）\n- [ ] 用全部测试轮次构建自我合理化表\n- [ ] 创建危险信号清单\n- [ ] 重新测试，直到无懈可击'
  new2 = '**REFACTOR 阶段——堵住漏洞：**\n- [ ] 从测试中找出新的自我合理化\n- [ ] 新反制先改写或并入已有规则句（能改句就不加句）\n- [ ] 通读全篇重排：删被覆盖的旧句、删对照组测不出的内容；一条规则只写一处，别处只指向\n- [ ] 只用必要的形式：自我合理化表、危险信号清单按需，不默认全套\n- [ ] 重新测试，直到无懈可击'
  expected = head.replace(orig1, new1, 1).replace(orig2, new2, 1)
  assert cur == expected, 'diff mismatch beyond the two specified blocks'
  assert len(cur.splitlines()) == 390, len(cur.splitlines())
  seat = Path('seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md').read_bytes()
  assert seat == Path('src/skills/writing-skills/SKILL.md').read_bytes(), 'seat mismatch'
  print('EXACT SCOPE & CONTENT OK')
  "
  ```
  Expected: 退出码 0；`git diff --name-only` 仅输出两行：
  - `seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md`
  - `src/skills/writing-skills/SKILL.md`
  且末行输出 `EXACT SCOPE & CONTENT OK`。

**Commit:** feat(writing-skills): 在 REFACTOR 环节补充改写不追加、收口重排与记录分离

---

### Task 3: 执行修改后行为对照（GREEN）与交付终检

**Files:**
- Read-only: `src/skills/writing-skills/SKILL.md`（Task 2 修改版）
- Read-only: `src/skills/writing-skills/references/testing-skills.md`, `src/skills/writing-skills/references/bulletproofing.md`（仅用于「附读 reference」观察组）
- Modify: 无（不修改任何仓库文件；测试记录写入交付报告）

**Interfaces:**
- Consumes: Task 1 的 `baseline_scenario` 与 `baseline_report`；Task 2 产出的 `src/skills/writing-skills/SKILL.md`
- Produces: 交付回执中的对照验证结论（含主组对比、附读 reference 观察组结果、`git status --short` 终态证据；若业主明示豁免行为验证则写明豁免；若 GREEN 未通过则止步并上报差异，不擅自扩改规格范围外文件）

- [ ] **Step 1: 用修改后 `src/skills/writing-skills/SKILL.md` 重跑同一 `baseline_scenario`**

  若本轮业主明示豁免行为验证，跳过 Step 1–2，直接执行 Step 3 终检并在交付报告写明豁免。否则：
  - 主组：仅将 system prompt 中的 `SKILL.md` 替换为 Task 2 修改后全文，其余输入与 Task 1 严格一致；全新上下文至少跑 5 次重复。
  - 观察组（Review Focus #1）：同样上下文额外附读 `references/testing-skills.md` 与 `references/bulletproofing.md`。

- [ ] **Step 2: 人工逐样本对照 `baseline_report` 核验验收判据 4 与语义可读性**

  对照 Task 1 四项基线指标人工审读全部输出，判定通过须同时满足：
  1. 改后代理优先改写/并入已有规则句（若无处安放则合理新增并保持主线清晰，未硬揉难读长句 — Review Focus #2）。
  2. 删去被新句覆盖的旧句与对照组测不出的内容，同一规则未重复写多处。
  3. 未把测试场景、逐字借口或测试轮次塞进正文；自我合理化表与危险信号清单按需使用，未机械默认全套。
  4. 用改后样例 skill 重跑原压力场景，合规不退化。

  附读 reference 观察组单独记录是否受范围外旧措辞影响退回「默认全套表格/清单」；若主组或原压力场景不通过，停止并把样本证据上报调用方，不自行扩改 `SKILL.md` 他节或 `references/`。

- [ ] **Step 3: 终检工作区卫生与未提交状态**

  Run: `cd '/home/z/orca/workspaces/mortise/2027-01-02_skill迭代防膨胀' && git status --short && git diff --name-only`
  Expected: `git diff --name-only` 仍仅含 `src/skills/writing-skills/SKILL.md` 与 `seats/orca/skill-writer/.agents/skills/writing-skills/SKILL.md`；`git status --short` 除上述两处 `M` 文件及（若尚未入库的）`docs/mortise/2027-01-02_skill迭代防膨胀/plan.md` 外无任何临时测试文件或新建仓库文档，且改动处于未提交状态（未执行 `git commit`）。

**Commit:** none（仅交付行为对照证据与终检结论，无仓库文件改动）
