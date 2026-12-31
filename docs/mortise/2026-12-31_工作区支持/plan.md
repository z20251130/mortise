# 工作区支持 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** Mortise 接新需求时先问业主在哪里做（主目录 / 新开 worktree / 指定已有目录或分支），整条需求（文档＋代码）住进选定的 git worktree，交付后随收尾清理；红线 4 拆两层放行统筹官侧的 worktree 规则。

**Architecture:** 全部改动贴着现有流程：问询挂在 `tracking-requirements` 建档节之前，建/删 worktree 的两个新脚本与 `plan-workspace` 并列放在 `orchestrating-plans/scripts/`（同款 `-C DIR` 约定），清理挂在 `finishing-a-development-branch` 的既有四个出口；`requirement-track` 加可选首参 `-C DIR` 让建档与按 ID 定位指向 worktree；生命周期说明写成 `orchestrating-plans/references/worktrees.md`。`src/` 是唯一真源，改完必须 `python3 scripts/build.py` 重建 `seats/` 再跑测试——红线扫描同时扫 `src/` 与 `seats/`。

**Tech Stack:** bash（`set -euo pipefail`，只用 git、bash 内建与 python3 标准库）+ Python unittest + Bash 场景套件；零第三方依赖。

**Spec:** `docs/mortise/2026-12-31_工作区支持/spec.md`（已定稿，业主已批）。执行者两份都读；规格是论证起点，计划只补它留给构建者的决定。

## Global Constraints

每个任务都隐含包含本节。

- **用语**：技能文档一律写英文 worktree；「主目录」＝仓库的主工作树；`.mortise/workspace/<计划名>/` 改称「计划草稿夹」（只改叫法，路径、脚本、行为全不变）。统筹官三份文档（见 Task 4/6/7）中「工作区」一词清零。
- **红线 R4（全树 `src/`＋`seats/`）**：禁 `using-git-worktrees`、`EnterWorktree`、`WorktreeCreate`、`.worktrees`（旧的 `git worktree` 字面从 R4 移除——统筹官脚本与文档要用它）。**R4b（仅 8 个非统筹官岗位包）**：禁 `worktree`、`Worktree`。`references/worktrees.md` 正文不得出现 R4 词表的字面（红线测试会逐字扫）。
- **平台专有词（`src/skills/` 全树）**：不得出现 `orca`（忽略大小写、词边界）、`关联项目`、`SOUL.md`、`岗位包`、`seats/orca`。Orca 侧边栏可见性说明只进 `README.md`（手写文档不在扫描范围）。
- **技能文档调用随附脚本**：必须带显式 `bash ` / `python3 ` 前缀（围栏内与含调用动词/表格行都查）；占位路径只许 `<本技能目录>` 或 `<真实技能名> 技能目录>`，且必须解析到真实文件（`worktrees.md` 与两脚本落盘前，占位引用会红）。
- **脚本依赖**：只用 git、bash 内建与 python3 标准库；夹名日历校验与 `requirement-track init` 同款（`python3 -c 'import datetime, sys; datetime.date.fromisoformat(sys.argv[1])'`）；脚本经 `bash <script>` 调用，不依赖可执行位。
- **退出码政策（两脚本一致）**：`2`＝命令拼不成合法请求（参数错、`-C` 目录不存在、非 git 仓、夹名/分支名非法、`--path` 在仓库内或指主工作树、close 目标非本仓 worktree 或是主工作树）；`3`＝git 事实拒绝（起点解析失败、空仓、分支已在别处检出、显式路径已存在但非本仓 worktree、复用 worktree 与 `--branch` 不一致、脏 worktree 未给 `--force`、未合并分支保留），stderr 贴 git 原始输出。`requirement-track` 沿用自身 `die` 约定（`-C` 目录不存在退出 1）。
- **失败不留半成品**：两脚本先做完全部分析与校验，再动手建/删；open 在解析全部通过后才 `mkdir -p` 父目录＋`git worktree add`；close 在校验（目标合法性、脏检查）全部通过后才移除。
- **修改与验证流程**：只改 `src/`、`tests/`、`README.md`、`AGENTS.md`；每任务改完 `src/` 后先 `python3 scripts/build.py` 重建，再跑该任务的验证命令；绝不手改 `seats/**`；最终 `bash tests/run-all.sh` 必须全绿。提交不在任务步骤里——入库时机与授权由调用方安排。
- **基线**：登记仓 HEAD `8281bc9`（排计划时的最新提交；相对派单时点的 `8024caa` 只多入账了另一需求「Bot标识与发现」的卡夹，与本计划改动的文件零交集）。执行从干净工作树开始：除本计划文档 `docs/mortise/2026-12-31_工作区支持/plan.md`（未跟踪，入库由调用方安排）外，工作树不应有其他未提交改动。
- **README 纪律**：新增句子不得引入 `--chat` 或 `Home Chat`（`test_readme.py` 对这两个串做全篇计数断言）。

## Review Focus

规格暗示了、但没有任务的测试直接覆盖、最容易咬到普通人的五类输入或失败模式。每一类都已把钉死它的测试写进拥有该代码的任务。

1. **git 仓里没问就开工，或没问就擅自开 worktree**（反目标 1）——钉死：Task 6 的顺序测试断言「先问」文本位于「建档——新需求开场的第一动作」之前。
2. **缺省名撞上一轮留下的目录/分支时接上旧的而不是新开**（反目标 2）——钉死：Task 2 撞名场景断言新建的是 `-2` 后缀且旧目录、旧分支一字未动。
3. **没有业主「丢弃」指令却删了未合并分支、或移除了带未提交改动的 worktree**（反目标 3）——钉死：Task 3 的脏拒绝与未合并保留场景（退出 3、原物仍在）。
4. **8 个非统筹官岗位包出现 worktree 字样，或任何角落出现宿主专有工具词**（反目标 4）——钉死：Task 1 的 R4/R4b 词表拆层（构建同步后对 `src/`＋`seats/` 全树逐字扫描）。
5. **需求住 worktree 时脚本跑在主目录、卡片写错位置**（反目标 6）——钉死：Task 5 的 `-C` 用例断言卡片只落在 worktree 的 `docs/mortise/`、主目录无该夹、看板按启动目录分别看得到/看不到。

---

### Task 1: 红线词表拆层（R4 → R4 ＋ R4b，删 worktree 净化片段）

**Files:**
- Modify: `tests/_shared.py`（`FORBIDDEN_FRAGMENTS`）
- Modify: `tests/test_isolation_and_harnesses.py`（`REDLINE_GROUPS`，约 145-147 行；相关注释与失败消息）

**Interfaces:**
- Consumes: 无（第一个任务）。
- Produces: `REDLINE_GROUPS` 含 `("R4 …工具词", ("using-git-worktrees", "EnterWorktree", "WorktreeCreate", ".worktrees"), None)` 与 `("R4b …规则", ("worktree", "Worktree"), frozenset(ROLE_IDS) - {"coordinator"})`；`FORBIDDEN_PURIFICATION` 不再含 worktree/Worktree/工作树 三词——后续任务往统筹官文档里写 worktree 不会再红。

- [x] **Step 1: 拆 REDLINE_GROUPS。** R4 元组删去 `"git worktree"`，标签改为「R4 零宿主 Worktree 工具词」，其余四词不动、作用域仍 `None`；紧随其后新增 R4b 元组，词表 `("worktree", "Worktree")`、作用域与 R6 同款 `frozenset(ROLE_IDS) - {"coordinator"}`（扫描函数的 `only_roles` 机制现成支持，不改扫描逻辑）。
- [x] **Step 2: 删净化片段。** `tests/_shared.py` 的 `FORBIDDEN_FRAGMENTS` 删去 `("work", "tree")`、`("Work", "tree")`、`("工作", "树")` 三组（其余片段全部保留）。
- [x] **Step 3: 同步注释与消息字样。** `test_isolation_and_harnesses.py` 中「Six purification redlines」「第六条（R6）」等计数描述、该测试的 docstring 与失败消息「六条内容红线扫描命中」改为与七组词表一致的表述（不改任何断言逻辑）。
- [x] **Step 4: 运行验证并确认通过。** 本任务只动守卫、不动内容，验证是「守卫仍全绿、无回归」：

Run: `python3 scripts/build.py --check && python3 -m unittest discover -s tests -p "test_isolation_and_harnesses.py" -v && python3 -m unittest discover -s tests -p "test_planning_and_coord_skills.py" -v && python3 -m unittest discover -s tests -p "test_specialist_skills.py" -v`
Expected: build 零漂移；三个套件 0 失败（R4b 对现有 8 个岗位包零命中，删片段不产生新红）。

**Commit:** test: 拆红线 4 为 R4/R4b 两层，删 worktree 净化片段

### Task 2: `worktree-open` 脚本（新建/复用/接上/撞名后缀/dry-run）

**Files:**
- Create: `src/skills/orchestrating-plans/scripts/worktree-open`
- Modify: `tests/test_orchestration_scripts.sh`（RED 守卫清单 ＋ 新增场景组）

**Interfaces:**
- Consumes: 无外部依赖（Task 1 的词表放行 `git worktree` 字面）。
- Produces（Task 4/6/7/9 消费）：CLI 契约 `bash <本技能目录>/scripts/worktree-open [-C DIR] <需求夹名> [--path <目录>] [--branch <分支>] [--base <起点>] [--dry-run]`；stdout 每行 `键<TAB>值`，固定顺序 `worktree`、`branch`、`base`，接已有分支时追加 `ahead`、`behind`，`--dry-run` 追加 `dry-run<TAB>1`；缺省目录 `<主目录父目录>/<仓库名>-worktrees/<需求夹名>`、缺省分支 `req/<需求夹名>`、缺省起点 `-C` 仓的 HEAD；撞名自动 `-2`、`-3`。

- [x] **Step 1: 写失败场景。** 在 `test_orchestration_scripts.sh` 的 RED 守卫循环清单（`for s in plan-repo …`）加入 `worktree-open`、`worktree-close`，并新增场景组（每组独立临时仓）：①`--dry-run` 不建目录且 stdout 含 `dry-run<TAB>1` 与 `worktree`/`branch`/`base` 三行（值为缺省目录、`req/<夹名>`、HEAD SHA）；②去掉 `--dry-run` 后目录落在 `<父>/<仓库名>-worktrees/<夹名>`、`git worktree list` 含它、分支 `req/<夹名>` 存在；③撞名后缀——预建分支 `req/<夹名>` 再跑缺省命令，断言新建的是 `<夹名>-2` 目录与 `req/<夹名>-2` 分支、旧分支与旧物未动；④显式 `--path`/`--branch` 精确匹配——分支已存在（未检出）时接上并打印 `ahead`/`behind` 两行（先在分支上提交一笔制造差值，用 `git rev-list --left-right --count "$base"..."$branch"` 取数：第一列进 `behind`、第二列进 `ahead`）；⑤`--path` 指仓库内子目录 → 退出 2；`--path` 指主工作树 → 退出 2 且 stderr 含「等同选 1」提示；⑥显式 `--path` 已存在但是普通目录（非本仓 worktree）→ 退出 3 且该目录未动；⑦复用的 worktree 与同时给的 `--branch` 不一致 → 退出 3；⑧夹名格式非法（缺日期段、含空白、含 `/`）→ 退出 2；`-C` 目录不存在 / 非 git 目录 → 退出 2；`--base` 解析失败 → 退出 3。断言风格沿用现有 `run`/`grep_ok`/`fail` 助手。
- [x] **Step 2: 跑一遍，确认它失败。**

Run: `bash tests/test_orchestration_scripts.sh`
Expected: FAIL——守卫报 `missing file: …/worktree-open`，新场景全红；既有场景仍绿。

- [x] **Step 3: 实现脚本。** 照 `plan-workspace` 的房式：`set -euo pipefail`；头部注释写清契约；`-C` 处理同款（`[ -d "$2" ] || exit 2` 后 `cd "$2" shift 2`）。解析顺序：参数表 → `-C` 仓合法性（`git rev-parse --show-toplevel`，失败退出 2）→ 夹名校验（与 `requirement-track init` 逐字同款：`^[0-9]{4}-[0-9]{2}-[0-9]{2}_.+$`、无空白/控制字符、无 `/` `\`、日期段 python3 日历校验，违者退出 2）→ `--branch` 用 `git check-ref-format --branch` 校验（违者退出 2）→ 解析起点（`git rev-parse --verify "$base^{commit}"`，失败或空仓退出 3）→ 缺省名撞名循环：候选目录与候选分支都空闲才采用，否则 `n=$((n+1))` 取 `<夹名>-$n`（显式给的 `--path`/`--branch` 不参与后缀，精确匹配）→ 显式路径分类（主树 → 2＋提示；仓库内非主树 → 2；已存在且 `git -C <路径> rev-parse --git-common-dir` 指向本仓 → 复用，与 `--branch` 不一致退出 3；已存在非本仓 → 3；不存在 → 新建）。全部解析通过后：`--dry-run` 只打印（含 `dry-run<TAB>1`）；否则 `mkdir -p` 缺省父目录、`git worktree add`（新分支 `-b`、已有分支直接检出；分支被别处检出时 git 非零 → 按 3 退出并透传 stderr）。输出用 `pwd -P`（有 `cygpath` 时 `cygpath -m`，同 `plan-workspace` 的拼写约定）。分支已存在（无论显式还是解析结果）时补打 `ahead`/`behind`。
- [x] **Step 4: 运行验证并确认通过。**

Run: `python3 scripts/build.py && bash tests/test_orchestration_scripts.sh`
Expected: PASS——全部场景绿（含既有 plan-repo/plan-workspace/task-brief/task-tick/review-package 场景零回归）；rebuild 后 seats 同步。

**Commit:** feat: worktree-open 脚本（新建/复用/接上/撞名后缀/dry-run）

### Task 3: `worktree-close` 脚本（移除/删分支/--force/未合并保留/游离）

**Files:**
- Create: `src/skills/orchestrating-plans/scripts/worktree-close`
- Modify: `tests/test_orchestration_scripts.sh`（新增场景组）

**Interfaces:**
- Consumes: Task 2 的退出码政策与输出房式（同款 `键<TAB>值`、2/3 语义）。
- Produces（Task 7/9 消费）：CLI 契约 `bash <本技能目录>/scripts/worktree-close [-C DIR] <worktree 目录> [--delete-branch] [--force]`；stdout 固定两行——`closed<TAB><被移除的绝对路径>` ＋ `branch-deleted<TAB><分支名>` / `branch-kept<TAB><分支名>` / `branch-none<TAB>-` 之一。

- [x] **Step 1: 写失败场景。** 新增场景组（临时仓，先用 Task 2 的 `worktree-open` 造 worktree）：①正常关闭——进 worktree 提交一笔、回主目录合并，`worktree-close -C <主目录> <目录> --delete-branch` → 退出 0，目录消失、分支消失，stdout 含 `closed` 与 `branch-deleted`；②脏拒绝——worktree 有未提交改动、不加 `--force` → 退出 3 且目录仍在；③`--force` 移除脏 worktree → 退出 0 且目录消失；④未合并保留——分支上有主目录没有的提交，`--delete-branch` 不加 `--force` → 退出 3、分支仍在，stdout 含 `branch-kept`，stderr 含 git 原始输出；⑤`--force --delete-branch` → 分支强制删除（`branch-deleted`）；⑥游离 HEAD——在 worktree 里 `git checkout --detach` 后关闭 → 退出 0、stdout 含 `branch-none`；⑦目标不是本仓 worktree（普通目录/主工作树/别仓路径）→ 退出 2。
- [x] **Step 2: 跑一遍，确认它失败。**

Run: `bash tests/test_orchestration_scripts.sh`
Expected: FAIL——新场景全红（脚本缺失）；既有场景仍绿。

- [x] **Step 3: 实现脚本。** `-C` 处理、仓合法性、房式同 Task 2。校验顺序（全部通过才动手）：参数齐备（缺 `<worktree 目录>` 退出 2）→ 目标解析为绝对路径 → 属于 `-C` 仓的 worktree 清单且非主工作树（否则退出 2）→ 脏检查 `git -C <目录> status --porcelain` 非空且未给 `--force` → 退出 3。动手：先 `git -C <目录> branch --show-current` 记下分支名（空＝游离）→ `git -C <主目录> worktree remove <目录>`（给了 `--force` 则加 `--force`）→ 打 `closed` 行 → 分支行：无分支打 `branch-none<TAB>-`；有分支且给了 `--delete-branch` 时用 `git branch -d`（`--force` 时 `-D`）删，删除成功打 `branch-deleted<TAB><分支名>`，未合并被拒打 `branch-kept<TAB><分支名>`、stderr 透传 git 输出、退出 3；未给 `--delete-branch` 打 `branch-kept<TAB><分支名>`、退出 0。分支保留是安全方向的落空，不算半成品（校验都在移除之前完成）。
- [x] **Step 4: 运行验证并确认通过。**

Run: `python3 scripts/build.py && bash tests/test_orchestration_scripts.sh`
Expected: PASS——全部场景绿，零回归。

**Commit:** feat: worktree-close 脚本（移除/删分支/--force/未合并保留）

### Task 4: `references/worktrees.md` ＋ orchestrating-plans 三份文档改称与速查表

**Files:**
- Create: `src/skills/orchestrating-plans/references/worktrees.md`
- Modify: `src/skills/orchestrating-plans/SKILL.md`（准备节、速查表、5 处「工作区」）
- Modify: `src/skills/orchestrating-plans/references/final-review.md`（2 处）、`references/resuming.md`（1 处）
- Modify: `tests/test_planning_and_coord_skills.py`（`ORCH_REFS` ＋ 新测试）、`tests/test_skill_wording.py`（占位路径断言）

**Interfaces:**
- Consumes: Task 2/3 的两脚本契约（速查表两行照抄 CLI 与退出码语义）；占位路径守卫要求文件已存在。
- Produces: `ORCH_REFS` 含 `worktrees`（该文件从此进净化扫描与存在性断言）；orchestrating-plans 文档族「工作区」清零、「计划草稿夹」就位；速查表含 `worktree-open`、`worktree-close` 两行。

- [x] **Step 1: 写失败测试。** `test_planning_and_coord_skills.py`：`ORCH_REFS` 追加 `"worktrees"`（文件头 docstring 里「seven orchestrating-plans references」同步改 eight）；新增一个测试方法，断言——orchestrating-plans/SKILL.md 不含「工作区」、含「计划草稿夹」、含 `<本技能目录>/scripts/worktree-open` 与 `<本技能目录>/scripts/worktree-close`；`final-review.md` 与 `resuming.md` 不含「工作区」、含「计划草稿夹」；`worktrees.md` 含「退出码」「撞名」「恢复」关键词。`test_skill_wording.py` 的 `test_coordinator_docs_point_at_skill_directories` 追加：ops 含两个新脚本占位路径断言。
- [x] **Step 2: 跑一遍，确认它失败。**

Run: `python3 -m unittest discover -s tests -p "test_planning_and_coord_skills.py" -v && python3 -m unittest discover -s tests -p "test_skill_wording.py" -v`
Expected: FAIL——`worktrees.md` 不存在（ORCH_REFS 存在性断言红）、三处「工作区」仍在、速查表无两脚本。

- [x] **Step 3: 写 `references/worktrees.md`。** 房式照现有 references：首行 `# 生命周期：worktree`（标题措辞归构建者），第二行「orchestrating-plans 的一部分。」。小节覆盖七件事：生命周期（接单问询选中后 open → 整条需求以它为 `-C` 目标 → 收尾 close）；两脚本用法（CLI 全形、stdout 键集、退出码 2/3 对照）；撞名后缀（缺省名永远新开，显式路径/分支才精确接上）；失败处置（非零退出码逐类：转告 stderr、改 `--path` 重试、需要丢弃才 `--force`）；恢复方法（上下文丢失时按 `req/<需求夹名>` 前缀在 `git worktree list` 里找回，编号最大是最新一轮）；只用 git、不绑定任何宿主；并行需求各开各的 worktree、互不读写。**正文不得出现 R4 词表字面与平台专有词**（Global Constraints 清单逐字自查一遍）。
- [x] **Step 4: 改 SKILL.md 与两份 references。** 准备节在「每个计划拥有一个工作区」条目之后新增「**工作目录**」条目：需求住在 worktree 里时，plan-workspace/task-brief/task-tick/review-package 与 requirement-track 一律带 `-C <worktree 目录>` 运行，交接给其他岗位的需求夹路径是该 worktree 下的绝对路径；选了主目录则一切照旧。五处「工作区」改「计划草稿夹」（工作区条目句、`git clean -fdx` 警告句、速查表行首标签、任务简报句、终审收尾句）；`final-review.md` 两处、`resuming.md` 一处同样改名。速查表在「计划工作区」行后加两行：`| 新开/接上 worktree | bash <本技能目录>/scripts/worktree-open [-C DIR] <需求夹名> [--path <目录>] [--branch <分支>] [--base <起点>] [--dry-run] → stdout 打 worktree、branch、base（接上时加 ahead、behind） | 参数/环境错 exit 2，git 拒绝 exit 3 |` 与 `| 关闭并清理 worktree | bash <本技能目录>/scripts/worktree-close [-C DIR] <worktree 目录> [--delete-branch] [--force] → stdout 打 closed 与 branch-deleted/branch-kept/branch-none 之一 | 同上 |`。
- [x] **Step 5: 运行验证并确认通过。**

Run: `python3 scripts/build.py && python3 scripts/build.py --check && python3 -m unittest discover -s tests -p "test_planning_and_coord_skills.py" -v && python3 -m unittest discover -s tests -p "test_skill_wording.py" -v && python3 -m unittest discover -s tests -p "test_isolation_and_harnesses.py" -v`
Expected: PASS——两轮 build 通过（重建＋零漂移）；三个套件 0 失败（占位路径解析到真实文件、围栏内前缀合规、红线扫描对统筹官包放行 worktree）。

**Commit:** docs: orchestrating-plans 接入 worktree 生命周期（worktrees.md＋速查表＋计划草稿夹改称）

### Task 5: `requirement-track` 可选首参 `-C DIR` ＋ 台账/看板用例

**Files:**
- Modify: `src/skills/tracking-requirements/scripts/requirement-track`（头部注释、`usage()`、`main()`）
- Modify: `tests/test_ledgers_and_board.py`（新增 `-C` 用例）

**Interfaces:**
- Consumes: Task 2 的 worktree-open 场景造仓方式（测试里直接 `git worktree add` 亦可）。
- Produces（Task 6/9 消费）：`requirement-track [-C DIR] init <夹名>` 与 `requirement-track [-C DIR] <定位> <事件>`；`-C DIR` 先 `cd DIR` 再解析，目录不存在退出 1；按 ID 定位扫描的是 `-C` 目标仓的 `docs/mortise/`。

- [x] **Step 1: 写失败用例。** 在 `test_ledgers_and_board.py` 的 requirement-track 区块加：临时仓里 `git worktree add` 出一个 worktree；`run_track("-C", str(wt), "init", <夹名>)` 成功且卡片落在 `<wt>/docs/mortise/<夹名>/README.md`；`run_track("-C", str(wt), "<14位ID>", "梳理开始")` 按 ID 命中并翻状态；断言主目录 `docs/mortise/` 下没有该夹；用现有能力加载助手分别以主目录与 worktree 目录为 cwd 解析需求看板数据——主目录视角不含该卡、worktree 视角含（验收 6 的看板口径）；`run_track("-C", "<不存在的目录>", "init", …)` 退出 1。
- [x] **Step 2: 跑一遍，确认它失败。**

Run: `python3 -m unittest discover -s tests -p "test_ledgers_and_board.py" -v`
Expected: FAIL——`-C` 被当未知参数拒绝（usage 退出 1）。

- [x] **Step 3: 实现 `-C DIR`。** `main()` 入口处在事件分派之前处理：`[[ ${1:-} == -C ]]` 时要求第二个参数存在且是目录（缺失 → `usage; exit 1`；不存在 → `die`，退出 1），`cd "$2" && shift 2` 后走原有分派（`$#` 判断逻辑不变）。`init` 的「须在仓库根运行」检查不用改——`cd` 进 worktree 根后 `pwd -P` 就是它自己的 toplevel。头部注释的用法块与 `usage()` 两行各补 `[-C DIR]` 形态与一句说明（先 cd 再解析；init 与按 ID 定位借此指向 worktree）。
- [x] **Step 4: 运行验证并确认通过。**

Run: `python3 scripts/build.py && python3 -m unittest discover -s tests -p "test_ledgers_and_board.py" -v`
Expected: PASS——新用例全绿，既有台账/看板用例零回归。

**Commit:** feat: requirement-track 支持可选首参 -C DIR

### Task 6: tracking-requirements 建档节「先问在哪儿做」

**Files:**
- Modify: `src/skills/tracking-requirements/SKILL.md`（「建档与流转」节，建档块之前）
- Modify: `tests/test_planning_and_coord_skills.py`（新增顺序测试）

**Interfaces:**
- Consumes: Task 2 的 worktree-open CLI（含 `--dry-run` 输出三键）、Task 5 的 `-C` 形态。
- Produces（验收 3）：SKILL.md 中「先问三选一」文本位于「**建档——新需求开场的第一动作**」之前；建档节含 `-C` 说明与修订轮问询规则。

- [x] **Step 1: 写失败测试。** 新增测试方法，断言 tracking-requirements/SKILL.md：含 `bash <orchestrating-plans 技能目录>/scripts/worktree-open`、`--dry-run`、`主目录直接做`、`新开`、`修订轮`、`-C`；并且「先问」段的位置在「建档——新需求开场的第一动作」之前（用 `str.index` 比较两锚点下标）。
- [x] **Step 2: 跑一遍，确认它失败。**

Run: `python3 -m unittest discover -s tests -p "test_planning_and_coord_skills.py" -v`
Expected: FAIL——问询段尚不存在。

- [x] **Step 3: 写「先问在哪儿做」小节。** 插在「**建档——**」块之前，要点逐条落进行文（问询措辞归构建者，要素不可缺）：目标仓是 git 仓（`git rev-parse` 探测）才问，非 git 仓不问、照旧建档；先定本需求的夹名（当日日期段＋简短名称段），按绝对路径跑 `bash <orchestrating-plans 技能目录>/scripts/worktree-open -C <主目录> <夹名> --dry-run`，把 stdout 里的目录、分支、起点三个实际值亮给业主，给三选一——①主目录直接做（照旧建档，全程不带 `-C`）②新开 worktree（跑去掉 `--dry-run` 的同一命令）③用一个指定的已有目录或分支（按业主给的加 `--path` / `--branch`）；命令非零退出就把 stderr 原文转告业主并重试；建好后（②③）本需求的建档与之后所有脚本一律带 `-C <worktree 目录>`，建档跑 `bash <本技能目录>/scripts/requirement-track -C <worktree 目录> init <夹名>`，交接单里的需求夹路径写 worktree 下的绝对路径；修订轮开场同样问，原 worktree 仍在时第 ③ 项直接列它（显式 `--path` 复用）。建档块本身补一句：需求住 worktree 时 init 带 `-C`，仓库根指 `-C` 目标的根。
- [x] **Step 4: 运行验证并确认通过。**

Run: `python3 scripts/build.py && python3 scripts/build.py --check && python3 -m unittest discover -s tests -p "test_planning_and_coord_skills.py" -v && python3 -m unittest discover -s tests -p "test_skill_wording.py" -v`
Expected: PASS——顺序测试绿；占位路径解析到 orchestrating-plans 真实脚本；调用行带 bash 前缀。

**Commit:** docs: 统筹官建档先问在哪儿做（三选一与 -C 约定）

### Task 7: finishing-a-development-branch 四出口 worktree 清理

**Files:**
- Modify: `src/skills/finishing-a-development-branch/SKILL.md`
- Modify: `tests/test_planning_and_coord_skills.py`（收尾测试改造）

**Interfaces:**
- Consumes: Task 3 的 worktree-close CLI；Task 6 确立的「需求夹路径是 worktree 下绝对路径」。
- Produces: 收尾技能在 worktree 场景下的四个出口各有清理动作；非 worktree 场景行为一字不变。

- [x] **Step 1: 改造收尾测试。** `test_finishing_branch_has_named_and_detached_menus_without_worktree_rules` 更名（如 `…_menus_and_worktree_cleanup`）：保留 3 选项/2 选项菜单、`discard`、`branch -D`、`branch -d`、全套测试、requirement-track 联动等既有断言；删去两条「零 worktree」`assertNotIn`（`_j("git work","tree")`、`_j("Work","tree")`），改为断言含 `worktree-close`、`git rev-parse --show-toplevel`、`git worktree list`、`--force`、`--delete-branch`；再加四条宿主工具词反向断言（`using-git-worktrees`、`EnterWorktree`、`WorktreeCreate`、`.worktrees` 不得出现）。
- [x] **Step 2: 跑一遍，确认它失败。**

Run: `python3 -m unittest discover -s tests -p "test_planning_and_coord_skills.py" -v`
Expected: FAIL——收尾技能还没有 worktree 内容。

- [x] **Step 3: 改收尾技能。** 步骤 2（检查分支状态）加一个前置判断：`git rev-parse --show-toplevel` 与 `git worktree list` 输出第一行的路径不同 → 本工作住在 worktree 里，记下 worktree 目录与主目录（清单第一行路径）。在 worktree 里时：选项 1 的 checkout/pull/merge 改在主目录执行，合并验绿后用 `bash <orchestrating-plans 技能目录>/scripts/worktree-close -C <主目录> <worktree 目录> --delete-branch` 代替 `git branch -d`；选项 2 平台合并确认后同样清理（pull 与 close 都带 `-C <主目录>`）；选项 3 报告改为「保留分支 <name> 与 worktree <目录>」、连 worktree 一起保留；丢弃路径确认后用 `bash <orchestrating-plans 技能目录>/scripts/worktree-close -C <主目录> <worktree 目录> --force --delete-branch` 代替 `git branch -D`。不在 worktree 里时四出口照旧（`git branch -d` / `-D` 路径保留）。速查表加一列「worktree 清理」：选项 1＝`worktree-close … --delete-branch`；选项 2＝平台合并后同样；选项 3＝保留并报目录；丢弃＝`--force --delete-branch`；非 worktree 场景各行照旧。
- [x] **Step 4: 运行验证并确认通过。**

Run: `python3 scripts/build.py && python3 scripts/build.py --check && python3 -m unittest discover -s tests -p "test_planning_and_coord_skills.py" -v`
Expected: PASS——收尾测试新断言全绿；R4b/R4 扫描不红（finishing 属统筹官包，可提 worktree，不得提宿主工具词）。

**Commit:** docs: 收尾技能按 worktree 场景清理四个出口

### Task 8: README 两句＋看板一句＋AGENTS.md 红线 4 改写＋README 锚点

**Files:**
- Modify: `README.md`（「日常使用」「本地台账看板」两节）
- Modify: `AGENTS.md`（七条内容红线第 4 条）
- Modify: `tests/test_readme.py`（必含清单加两个锚点）

**Interfaces:**
- Consumes: 无（引用 Task 2/3/6 确立的目录与分支约定字面）。
- Produces: README 含 worktree 约定句与可见性句；AGENTS.md 第 4 条为「worktree 只归统筹官」文本。

- [x] **Step 1: 写失败锚点。** `test_readme.py` 的 `test_readme_install_section_is_complete` 必含清单追加两个锚点：`<主目录父目录>/<仓库名>-worktrees/<需求夹名>`（目录与分支约定句）与 `--external-worktree-visibility show`（可见性句）。
- [x] **Step 2: 跑一遍，确认它失败。**

Run: `python3 -m unittest discover -s tests -p "test_readme.py" -v`
Expected: FAIL——两个锚点不在 README。

- [x] **Step 3: 改 README 与 AGENTS.md。** 「日常使用」段末加两句：接新需求时目标仓库是 git 仓的话统筹官先问在哪里做（主目录直接做 / 新开一个 worktree / 指定已有目录或分支），选后两者时整条需求（文档＋代码）都在该 worktree 里，目录 `<主目录父目录>/<仓库名>-worktrees/<需求夹名>`、分支 `req/<需求夹名>`，交付合并后自动清理；Orca 侧边栏只显示它自己建的 worktree，要让 Mortise 建的也显示，把该项目的外部 worktree 可见性设为显示一次即可（`orca repo set --repo <项目> --external-worktree-visibility show`）。「本地台账看板」节加一句：需求住在 worktree 里时，从那个目录启动看板才看得到它的卡。AGENTS.md 红线 4 整条替换为：「worktree 只归统筹官：建、删、检出 worktree 的规则与命令只出现在统筹官岗位包；其余 8 个岗位包不提 worktree；任何岗位都不得出现宿主专有的 worktree 工具词或隐藏目录 `.worktrees`。」（README/AGENTS 不在红线扫描范围，含字面安全；不得引入 `--chat`/`Home Chat` 字样。）
- [x] **Step 4: 运行验证并确认通过。**

Run: `python3 -m unittest discover -s tests -p "test_readme.py" -v`
Expected: PASS——README 全部锚点与计数断言绿。

**Commit:** docs: README 日常使用与看板的 worktree 说明；AGENTS.md 红线 4 改写

### Task 9: 全量验收（spec 验收判据 1–7）

**Files:**
- Modify: 无新改动；只验证与修红。

**Interfaces:**
- Consumes: 前 8 个任务的全部产物。

- [ ] **Step 1: 一键全绿。**

Run: `bash tests/run-all.sh`
Expected: 退出 0，stdout 末行含 `ALL GREEN`。

- [ ] **Step 2: 验收 1 的 seats 口径。**

Run: `git diff --stat -- seats/orca/`
Expected: 改动只出现在 `seats/orca/coordinator/` 下（其余八包字节不变）。

- [ ] **Step 3: 验收 2 红线重扫。**

Run: `grep -rlE 'worktree|Worktree' seats/orca --exclude-dir=coordinator; echo "exit1=$?"; grep -rlE 'EnterWorktree|WorktreeCreate|using-git-worktrees|\.worktrees' src seats; echo "exit2=$?"`
Expected: 两条 grep 均无输出（exit 码 1）。

- [ ] **Step 4: 验收 3 建档先问（生成物口径）。**

Run: `grep -n '先问\|dry-run' seats/orca/coordinator/.agents/skills/tracking-requirements/SKILL.md | head -5`
Expected: 问询与 `--dry-run` 字样出现在「建档——新需求开场的第一动作」行号之前。

- [ ] **Step 5: 验收 4/5 真机脚本循环（临时仓，跑完即删）。** 在 `mktemp -d` 下建临时 git 仓并提交一笔，依次：`bash <src>/orchestrating-plans/scripts/worktree-open -C <仓> 2099-01-01_试做 --dry-run`（断言不建目录）→ 去掉 `--dry-run` 重跑（断言目录 `<父>/<仓库名>-worktrees/2099-01-01_试做` 与分支 `req/2099-01-01_试做`）→ `bash <src>/tracking-requirements/scripts/requirement-track -C <worktree目录> init 2099-01-01_试做`（断言成功且主目录无该夹）→ 进 worktree 提交一笔 → 回主目录合并 → `worktree-close -C <主目录> <目录> --delete-branch`（断言目录与分支都消失）。判据 5 的拒绝/撞名场景已由 Task 2/3 场景组覆盖，此处不重复。
- [ ] **Step 6: 验收 7 README 守卫。**

Run: `python3 -m unittest discover -s tests -p "test_readme.py" -v`
Expected: 全过。验收 6（看板口径）与验收 8（真机接单）分别由 Task 5 用例与业主下次真实接单承载，不在本任务重复。

**Commit:** test: 工作区支持全量验收通过（随最后一个功能任务入库或由调用方单独入库）

## 自审记录（计划写完后对照规格跑毕）

1. **规格覆盖**：目标 1→Task 6；目标 2→Task 4＋5＋2；目标 3→Task 7＋3；目标 4→Task 1＋8；目标 5→Task 9。契约→Task 2/3；「各处改动」逐条→Task 4（orchestrating-plans）、6（tracking-requirements）、5（requirement-track）、7（finishing）、8（README/AGENTS）；「测试同步」要点→Task 1（_shared/isolation）、4（planning 的 ORCH_REFS 与改名测试、wording 占位断言）、2/3（Bash 场景组）、5（ledger `-C`）、8（readme 锚点）。方案 7 用语→Task 4；方案 8→Task 8；方案 9 看板与恢复→Task 5 用例＋Task 4 worktrees.md。无缺口。
2. **步骤扫描**：每个代码步骤只带签名、文件、规格钉死的值与算法要点（后缀循环、ahead/behind 取数、close 分支先记后删），函数体归执行者；无「TBD」行。
3. **类型一致性**：两脚本名、stdout 键集（worktree/branch/base/ahead/behind/dry-run；closed/branch-deleted/branch-kept/branch-none）、退出码 2/3、占位路径写法在各任务与 Review Focus 间逐字一致。
4. **Review Focus**：五类各有一个 owning 测试（Task 6/2/3/1/5）。
5. **比例**：规格 117 行；本计划以契约、真值表要点与验证命令为主，不含任何整脚本誊本。
6. **终态**：全文只写现行决定（「工作区」的改名、R4 拆层、退出码政策均按定稿 spec 落笔），无沿革注记。
