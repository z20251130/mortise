# 工作区支持修订轮 2 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪；每任务交付时全部改动保持未提交，不执行任何 git 写操作，入库时机与授权由调用方（统筹官）安排。执行顺序 Task 1 → 2 → 3 → 4 → 5；Task 2 是原子换引擎任务（迁移、成文、共享区改写、测试锚点必须同任务落地，中间态会双源或悬空）；Task 4 有并行线前置（见 Global Constraints 第 2 条）。

**Goal:** 工作区引擎从「git 脚本自建」换成「Orca 托管建删」，并补上按场景组装的打包机制：宿主命令可用且目标仓已登记为 Orca 项目时，worktree 由 `orca worktree create/rm` 建、删，侧栏可见；问询、`-C`、建档先问、收尾出口等宿主无关流程留在共享区，具体建法删法写进各场景自己的地盘 `src/scenarios/<场景>/skills/…/references/worktrees.md`；构建按 `--target`（缺省 `orca`）组装，别的场景的文件一个不进；上轮的 `references/worktrees.md` 与 `worktree-open`、`worktree-close` 迁入 `standalone` 地盘。

**Architecture:** 贴着现有构建器改：`scripts/build.py` 的渲染树从写死 `seats/orca/` 参数化为 `seats/<target>/`，装完共享技能后把 `src/scenarios/<target>/skills/<技能>/` 的文件按相对路径**新增**进每个带该技能的岗位包，双源（与共享区同路径或占用生成路径）与未知场景报错；构建与 `--check` 都只作用于 `seats/<target>/` 子树，别的场景目录不动也不算多余。内容侧一次原子替换：三文件迁入 `standalone` 地盘（`worktrees.md` 只改「不绑宿主」一句）、新增 Orca 版 `worktrees.md`（前置真机核对字段名）、共享区三处正文改为指向场景文件、顺手销账 BUG-005/006/007；BUG-002/003/004/008 随脚本迁入 `standalone`、账目不变（问题账本不动它们）。

**Tech Stack:** Python 3 标准库（构建器扩展与 unittest）、bash（编排脚本套件）、零第三方依赖；Orca CLI 既有子命令 `worktree create/rm/list` 与 `repo list`（均带 `--json`）。

**Spec:** `docs/mortise/2026-12-31_工作区支持/spec.md`（修订轮 2，业主已定稿；本计划的约束性权威，冲突以 spec 为准）。执行者两份都读；计划只补 spec 留给构建者的决定。

## Global Constraints

每个任务都隐含包含本节。

1. **基线与并行线在途改动**：登记仓 HEAD `5f1aedf`。工作树现存 `scripts/update.py`、`tests/test_update.py` 的未提交改动属并行需求线（Bot 标识与发现）：不触碰、不回退、不纳入本计划改动面，改动面核对时排除这两文件。
2. **并行线持有的文件（前置）**：`README.md` 与 `tests/test_readme.py` 由并行需求线（20261231115020）持有，其 T6 落库即交出——**Task 4 以统筹官确认并行线 T6 落库为前置，统筹官派发时把关**；除 Task 4 外任何任务不得改这两文件。
3. **并行线既有测试锁不得回退**：`tests/test_skill_wording.py` 与 `tests/test_planning_and_coord_skills.py` 现行基线含并行线 T2/T3 已入库的锁（章程寻路节 needles、五种停下情形、FORBIDDEN 净化锁）——只按 spec〈各处改动〉节调整 worktree 相关锚点，这些既有断言一律保留。
4. **红线与守卫不放松**：`REDLINE_GROUPS` 的组数、词表与作用域不变（BUG-005 只把 R4b 的匹配改为大小写不敏感，不改词表、不改作用域）；不为让新测试通过而放松任何红线或会话路由词守卫。R4 全树禁 `using-git-worktrees`、`EnterWorktree`、`WorktreeCreate`、`.worktrees`；R4b 仅禁 8 个非统筹官岗位包出现 worktree 字样；红线扫描天然覆盖 `src/scenarios/**`（它就是 `src/` 扫描根的一部分）。
5. **共享区纯净**：`src/skills/`、`src/harness/` 不得出现任何场景名（`src/scenarios/*` 的目录名，词边界、忽略大小写）与平台专有词（`关联项目`、`SOUL.md`、`岗位包`、`seats/orca`）；场景专属规则只进 `src/scenarios/<场景>/skills/<技能>/<相对路径>`。
6. **生成路径禁占**：`.agents/skills/using-mortise/SKILL.md`、`.agents/skills/orchestrating-plans/references/role-roster.md`、`manifest.json` 是构建器生成路径，场景地盘文件占用即报错。
7. **占位路径纪律**：共享区三处改写后，指向已迁走文件的指针一律**不用** `<…技能目录>/…` 占位语法（`references/worktrees.md` 已不在共享技能目录，R7 存在性检查会红），用散文或相对链接点名「orchestrating-plans 的 references/worktrees.md（本包所属场景提供）」。
8. **不改清单**：章程（`src/harness/`、`src/bot-charters.json`）、卡片 schema、8 个非统筹官岗位包内容、`scripts/install.py`、`scripts/update.py`、`install.py` 登记路径、Orca 的 worktree 路径与分支约定、问题账本 `docs/mortise/issues.md`（BUG-002/003/004/008 账目不变）——全部零改动。
9. **用语**：技能文档一律写英文 worktree；「主目录」＝仓库主工作树；`.mortise/workspace/<计划名>/` 叫计划草稿夹。
10. **修改与验证流程**：只改 `scripts/build.py`、`src/`、`tests/`、`.gitignore`、`README.md`、`AGENTS.md` 与本需求夹内 plan.md；每任务改完 `src/` 先 `python3 scripts/build.py` 重建再跑该任务验证命令，绝不手改 `seats/**`；最终 `bash tests/run-all.sh` 全绿（退出 0、stdout 含 `ALL GREEN`）。缺省 target 的构建器成功消息逐字不变（`构建完成：9 个岗位包 → …/seats/orca`、`check 通过：产物与 src/ 完全同步`）——安装器/更新器消费该输出形态。
11. **Orca 命令契约（精确值只在 Task 2 正文）**：判定、建、删、找四条命令、字段名与失败语义以 spec〈契约〉节为准；Task 2 成文前先真机核对字段名（不可用时按 spec 契约字段名成文并在报告注明，验收 5 兜底）。
12. **TDD**：每任务先写/改失败测试（RED）再最小实现（GREEN）；`tests/` 无 `__init__.py`，一律 `python3 -m unittest discover -s tests -p "<文件>" -v` 形态调用。

## Review Focus

规格暗示了、但没有任务测试直接覆盖、最容易咬到普通人的五类输入或失败模式。每一类都已把钉死它的测试写进拥有该代码的任务。

1. **场景互串**（反目标 3）：Orca 包里出现 git 脚本、standalone 包里出现 orca 字样、别的场景文件混进产物——钉死：Task 1 组合测试（夹具自造场景文件）＋ Task 2 真实场景互证断言＋ Task 5 验收 2 两条 grep。
2. **双源静默覆盖**（反目标 3）：场景文件悄悄盖掉共享区或生成文件（章程、花名册、manifest 被换）——钉死：Task 1 双源与生成路径占用报错测试（含「双源」消息断言）。
3. **共享区指针悬空**：三处正文仍指向已迁走的脚本/文档，统筹官照旧文档找不到命令——钉死：Task 2 锚点断言（速查表指引行、建档节指针）＋ 既有占位路径解析守卫对 `src/skills/**` 自动红。
4. **建档先问段回归**（反目标 1）：问询段丢三选一、跑到建档块之后、或场景文件缺失时仍发问——钉死：Task 2 tracking-requirements 顺序测试（`str.index` 比较）＋「没有就不问」断言。
5. **R4b 混合大小写漏扫**（BUG-005）：非统筹官岗位包写入 `WorkTree` 等形态绕过守卫——钉死：Task 3 合成文本命中用例。

---

## Task 1: build.py 场景组装机制（`--target`、叠加、双源与未知场景报错、子树替换与子树比对）＋ `.gitignore`

**Files:**
- Modify: `scripts/build.py`
- Modify: `tests/test_build.py`（新增测试，不改动既有测试的断言）
- Modify: `.gitignore`
- Create: `src/scenarios/orca/.gitkeep`、`src/scenarios/standalone/.gitkeep`（占位骨架，Task 2 落入真实场景文件时删除）

**Interfaces:**
- Consumes: 现有构建器（`render_expected_tree`/`build_project`/`check_project`/`seat_prefix`，全部写死 `seats/orca/`；原子替换 `seats/` 整树）。
- Produces（Task 2/5 消费）：
  - CLI：`python3 scripts/build.py [--root DIR] [--target <场景>] [--check]`；`--target` 缺省 `"orca"`。
  - API：`render_expected_tree(root, target="orca")`、`build_project(root, target="orca")`、`check_project(root, target="orca")`、`seat_prefix(role, target="orca")`——既有无参调用形态保持可用（缺省 orca），既有测试零改动仍绿。
  - 合法场景＝`src/scenarios/` 下的目录名；场景根缺失或目标不在其中 → `ValueError`，消息含「未知场景」并点名目标名；CLI 退出 1。
  - 叠加规则：`src/scenarios/<target>/skills/<技能>/<相对路径>` → `seats/<target>/<岗位id>/.agents/skills/<技能>/<相对路径>`，只加进 `roles.json` 里带该技能的岗位包；只新增、不覆盖；场景目录内 `skills/` 以外的内容不参与。
  - 双源报错：目标键已在共享树中、或属于该岗位的生成路径集合（`.agents/skills/using-mortise/SKILL.md`；任何岗位的 `.agents/skills/orchestrating-plans/references/role-roster.md`——即使该岗位不生成花名册也保留禁占；目标根 `manifest.json`）→ `ValueError`，消息含「双源」并点名场景源路径与被占路径。
  - manifest 生成条件：仅 `target == "orca"` 时生成 `seats/orca/manifest.json`（字节格式与内容不变，`path` 值仍 `seats/orca/<id>`）；其余目标不生成。
  - 构建原子性：只整体替换 `seats/<target>/` 子树（`seats/` 根不存在时先创建；旧子树先改名腾位、失败回滚）；`seats/` 根目录本身与别的场景目录不动。
  - check 范围：缺失/漂移/权限/软链/字节码缓存检查与 `LEGACY_PRODUCT_PATHS` 不变，「多余」扫描限定在 `seats/<target>/`——别的场景目录不算多余；`seats/` 根目录模式检查保留。

- [x] **Step 1: 写失败测试（`tests/test_build.py` 新增，全部在 fixture 内自造场景夹具，不依赖真实场景内容）**

夹具方式：`make_fixture_root` 已拷贝真实 `src/`（含 Task 1 建的空场景骨架），测试再按需往 fixture 的 `src/scenarios/<t>/skills/<技能>/` 写夹具文件。新增用例至少覆盖：
①叠加进位——fixture 写 `src/scenarios/orca/skills/finishing-a-development-branch/references/extra.md`（内容 `"X"`）后 `build_project(root, "orca")`：coordinator 包（有该技能）含该文件、reviewer 包（无该技能）不含；写 `src/scenarios/standalone/skills/verification-before-completion/NOTE.md` 后 `build_project(root, "standalone")`：九个岗位包都含它。
②双源——`src/scenarios/orca/skills/tracking-requirements/SKILL.md`（与共享同路径）、`src/scenarios/orca/skills/using-mortise/SKILL.md`（生成路径）、`src/scenarios/orca/skills/orchestrating-plans/references/role-roster.md`（生成路径）逐一触发 `ValueError`，消息含「双源」并点名两侧路径。
③未知场景——`build_project(root, "no-such")` 抛 `ValueError` 含「未知场景」；CLI 子进程 `--target no-such` 退出 1 且 stderr 含「未知场景」。
④manifest 与子树——`build_project(root, "standalone")` 后 `seats/standalone/` 无 `manifest.json` 且目录清单恰为九岗位；随后 `build_project(root)`（缺省 orca）后 `seats/standalone/` 原样未动、`seats/orca/manifest.json` 在。
⑤check 范围——先 build standalone 再 build orca：`check_project(root)` == []（缺省只比对 orca）；在 `seats/standalone/` 塞 `STRAY.txt` 后 `check_project(root)` 仍 == []，`check_project(root, "standalone")` 报该多余；CLI 子进程 `--target standalone` build 后再 `--target standalone --check` 退出 0。
⑥权限——standalone 产物目录 0755、文件 0644（沿用既有钉模式断言的写法）。

- [x] **Step 2: 跑一遍，确认它失败**

Run: `python3 -m unittest discover -s tests -p "test_build.py" -v`
Expected: FAIL——新用例全红（`--target` 不被识别／无叠加行为／无报错分支）；既有用例零回归。

- [x] **Step 3: 实现 `scripts/build.py` 场景组装**

按 Interfaces 逐条落地：`--target` 参数与场景校验（消息含「未知场景」）；渲染树按 `seats/<target>/` 前缀生成；共享技能装完后叠加 `src/scenarios/<target>/skills/**`（排序确定、跳过 `skills/` 以外内容）；双源与生成路径占用检查（消息含「双源」）；manifest 仅 orca 目标；`build_project` 只原子替换 `seats/<target>/` 子树（含失败回滚，逻辑照现 `seats/` 整树换装的形状缩小到子树）；`check_project` 的「多余」扫描限定目标子树、其余检查不变；缺省 target 的两条成功消息逐字不变。`.gitignore` 追加一行 `/seats/standalone/`。

- [x] **Step 4: 运行验证并确认通过**

Run: `python3 scripts/build.py && python3 scripts/build.py --check && python3 -m unittest discover -s tests -p "test_build.py" -v`
Expected: PASS——真实仓构建零漂移（真实场景尚无内容，期望树不变）；test_build 全绿（新用例＋既有零回归）。

**Commit:** feat(build): 按场景组装——--target 叠加场景地盘、双源与未知场景报错、子树替换与子树比对

## Task 2: 换引擎（原子）：三文件迁入 standalone 地盘＋Orca 版 worktrees.md＋共享区三处正文改指向＋BUG-006/007 销账

**Files:**
- Create: `src/scenarios/standalone/skills/orchestrating-plans/references/worktrees.md`（自 `src/skills/orchestrating-plans/references/worktrees.md` 迁入）
- Create: `src/scenarios/standalone/skills/orchestrating-plans/scripts/worktree-open`、`scripts/worktree-close`（自共享区原样迁入）
- Delete: `src/skills/orchestrating-plans/references/worktrees.md`、`src/skills/orchestrating-plans/scripts/worktree-open`、`src/skills/orchestrating-plans/scripts/worktree-close`
- Create: `src/scenarios/orca/skills/orchestrating-plans/references/worktrees.md`（新增 Orca 场景文件）
- Delete: `src/scenarios/orca/.gitkeep`、`src/scenarios/standalone/.gitkeep`
- Modify: `src/skills/tracking-requirements/SKILL.md`（建档节，85–91 行区域）
- Modify: `src/skills/orchestrating-plans/SKILL.md`（准备节「工作目录」条目、记账三连句、速查表两行）
- Modify: `src/skills/finishing-a-development-branch/SKILL.md`（四出口与速查表）
- Modify: `tests/test_planning_and_coord_skills.py`、`tests/test_skill_wording.py`、`tests/test_isolation_and_harnesses.py`、`tests/test_orchestration_scripts.sh`、`tests/test_build.py`（锚点与断言同步）

**Interfaces:**
- Consumes: Task 1 的构建器（缺省 orca 叠加、standalone 组装）。
- Produces（Task 3/4/5 消费）：
  - 两个场景文件路径固定：`src/scenarios/<场景>/skills/orchestrating-plans/references/worktrees.md`（orca 与 standalone 各一份）；两脚本只在 `src/scenarios/standalone/skills/orchestrating-plans/scripts/` 存在。
  - 共享区统一指针措辞：三处正文都以「orchestrating-plans 的 references/worktrees.md（本包所属场景提供；没有就不问、照旧在主目录做）」指向场景文件，不含占位路径语法。
  - standalone 版 `worktrees.md`＝原文除两处外逐字不动：①「**只用 git，不绑定宿主。**…」整段改为 standalone 场景归属声明（要素：本文件属 standalone 场景；两脚本只用 git、bash 内建与 python3 标准库；不依赖任何宿主工具；精确措辞归构建者）；②「恢复方法」节末加一句：上轮 git 脚本建的在途 worktree 不经本文件流程，用 `git worktree remove` 与 `git branch -d` 手工收尾一次即可，不做自动迁移。
  - Orca 版 `worktrees.md` 内容要素（缺一不可，行文归构建者；房式照现有 references：首行 `#` 标题、第二行「orchestrating-plans 的一部分。」；全文不得出现 R4 词表字面）：
    1. **模式判定**：`orca worktree list --json` 成功（失败＝不在 Orca 环境）且 `orca repo list --json` 里存在 realpath 等于仓库根的项目；任一不满足 → 不问、照旧在主目录做，并告知业主「本仓不在 Orca 项目里，登记为 Orca 项目后就能用 worktree」。
    2. **问询**：git 仓才问三选一（主目录直接做 / 新开 worktree / 用一个已有的 worktree）；**第 2 项只报名字**，不预告目录与分支；目录与分支由 Orca 定，建好后把路径报给业主；修订轮同样问，原 worktree 仍在时第 3 项直接列它。
    3. **建**：`orca worktree create --repo path:<仓库根> --name <需求夹名> --parent-worktree path:<仓库根> --json`——不传 `--base-branch`、不传 `--branch`；从结果取 `path` 与 `branch` 记为本需求工作目录；非零退出把原话转告业主、换名字段重试；撞名由 Orca 自动加数字后缀。
    4. **删**：`orca worktree rm --worktree path:<目录> --delete-branch --json`；结果里 `branchDeleted` 缺失或为假 → 分支保留、照实报给业主；Orca 拒绝（有未提交改动、不能证明已合并、会话未退出）把原话转告；`--force` 仅业主明确说丢弃；不用 `current` / `active` 选择器。
    5. **找**：`orca worktree list --json` 按 `displayName`＝需求夹名（含数字后缀）或 `path` 取 `path`、`branch`、`repoId`、`isMainWorktree`；用别人的 worktree 前先对 `repoId` 是本仓。
    6. **生命周期与 `-C`**：问询选中后建档先问→全程 `-C <worktree 目录>`→收尾按本文件删法；恢复方法＝按名字 `orca worktree list --json` 找回。
    7. **不在 worktree 里起 agent**（不传 `--agent`），派活仍走章程既有路径；并行需求各开各的 worktree、互不读写。
  - 共享区三处改写要素：
    - **tracking-requirements 建档节**：开场先判定——orchestrating-plans 的 references/worktrees.md（本包所属场景提供）在不在；不在＝本包场景没提供 worktree，不问、照旧在主目录建档、全程不带 `-C`；在＝按该文件问三选一（保留：git 仓才问、非 git 仓不问；命令非零把 stderr 原文转告业主并重试；选 worktree 后建档与之后所有脚本一律带 `-C DIR`、建档跑 `bash <本技能目录>/scripts/requirement-track -C DIR init <需求夹名>`、交接路径写 worktree 下绝对路径；修订轮开场同样问、原 worktree 仍在时第 ③ 项直接列它）；具体命令与第 2 项亮什么不再写进本文件。
    - **orchestrating-plans SKILL.md**：「工作目录」条目的 worktrees.md 链接补「（本包所属场景提供；没有就不问、照旧在主目录做）」；速查表 worktree-open/close 两行替换为一行指引行（如 `| worktree 开与关 | 见 references/worktrees.md（本包所属场景提供；没有就不问、照旧在主目录做） | 命令与失败语义由场景文件载明 |`，行内不得用占位路径语法）；**BUG-006 销账**：准备节记账三连句（计划就绪／产物:plan.md／进开发）补一句——需求住 worktree 时这些 requirement-track 调用带 `-C DIR` 前缀。
    - **finishing-a-development-branch**：四个出口的 worktree-close 命令行改为「收尾删法见 orchestrating-plans 的 references/worktrees.md（本包所属场景提供）」，不在 worktree 里时照旧 `git branch -d` / `-D` / 原生命令的表述全部保留；**BUG-007 销账**：丢弃确认清单在住在 worktree 里时加一行「- worktree 目录 <路径> 及其中未提交的改动」；速查表「worktree 清理」列不再出现 worktree-close 字面，改为按场景文件删法的表述（选项 1＝按 worktrees.md 删法收掉并删已合并分支；选项 2＝平台合并后同样；选项 3＝连 worktree 一起保留并报目录；丢弃＝按 worktrees.md 强制收掉）。

- [x] **Step 1: 真机核对 `orca worktree create --json` 结果字段名（成文前置，best-effort）**

本机运行：`orca repo list --json` 取一个已登记仓的根路径 → `orca worktree create --repo path:<仓库根> --name mortise-field-check --parent-worktree path:<仓库根> --json` → 记录结果里 path／branch 等字段的实际名字（撞名时 Orca 自动数字后缀，以输出 path 为准）→ 立即 `orca worktree rm --worktree path:<输出path> --delete-branch --json` 清理（`branchDeleted` 为假或缺失时在报告注明）。**兜底**：若无已登记仓或命令不可用，不编造字段名——按 Interfaces 第 Orca 文件要素所列 spec 契约字段名（`path`、`branch`、`displayName`、`repoId`、`isMainWorktree`、`branchDeleted`）成文，并在任务报告写明「真机核对未做，验收 5 兜底」。核对结论写进报告（后续真机验收 5 复用）。

- [x] **Step 2: 写失败测试（锚点同步，先红）**

- `tests/test_planning_and_coord_skills.py`：`ORCH_REFS` 去掉 `"worktrees"`（文件头 docstring 的「eight orchestrating-plans references」同步改 seven）；`test_orchestrating_plans_worktree_docs_and_draft_folder_wording` 改造——删速查表两脚本断言，改断言 SKILL.md 含 `references/worktrees.md` 与「本包所属场景提供」；worktrees 关键词断言改读两份场景文件（新助手按 `src/scenarios/<t>/skills/orchestrating-plans/references/worktrees.md` 读取）：standalone 版含「退出码」「撞名」「恢复」「standalone 场景」、orca 版含「repo list」「displayName」「branchDeleted」「--parent-worktree」「登记为 Orca 项目」「只报名字」「起 agent」「侧栏」；`test_tracking_requirements_asks_where_to_work_before_filing` 锚点改为（`references/worktrees.md`、`本包所属场景提供`、`主目录直接做`、`新开`、`修订轮`、`-C`），顺序断言保留（`先问在哪儿做` 的下标小于 `**建档——新需求开场的第一动作`），并新增断言：含「不问、照旧」（场景文件缺失时的行为）；finishing 测试删 `worktree-close`、`--force`、`--delete-branch` 三条断言，加 `references/worktrees.md` 与「本包所属场景提供」，其余断言（菜单、discard、`branch -d`、`branch -D`、全套测试、requirement-track 联动、主目录 pull／交付翻卡／合入主线／废弃翻卡／不带 \`-C\`、宿主工具词反向断言）全部保留，并新增 BUG-007 断言：含「worktree 目录」与「未提交」于丢弃确认语境。
- `tests/test_skill_wording.py`：`test_coordinator_docs_point_at_skill_directories` 删 `<本技能目录>/scripts/worktree-open`、`worktree-close` 两条断言，加 ops 含 `references/worktrees.md` 断言；其余断言（含并行线既有锁）零改动。
- `tests/test_isolation_and_harnesses.py`：`test_seat_skills_are_byte_identical_to_sources` 对 coordinator／orchestrating-plans 的期望树叠加 `src/scenarios/orca/skills/orchestrating-plans/**`（按相对路径并入 expected；其余岗位与技能的比对逻辑不变）。
- `tests/test_orchestration_scripts.sh`：新增 `WT_SCRIPTS="$MORTISE_ROOT/src/scenarios/standalone/skills/orchestrating-plans/scripts"`；RED 守卫拆两清单（共享 `plan-repo plan-workspace task-brief task-tick review-package` 查 `$SCRIPTS`，`worktree-open worktree-close` 查 `$WT_SCRIPTS`）；场景 6/7 全部 `$SCRIPTS/worktree-` 调用改指 `$WT_SCRIPTS/worktree-`；头部注释同步。
- `tests/test_build.py`：新增两条真实场景互证——fixture（拷贝真实 `src/`）build target orca 后 coordinator 包含 `.agents/skills/orchestrating-plans/references/worktrees.md` 且无 `scripts/worktree-open`；build target standalone 后 coordinator 包含两脚本且 `seats/standalone/` 全部文本文件不匹配 `re.search(r"\borca\b", text, re.IGNORECASE)`。

- [x] **Step 3: 跑一遍，确认它失败**

Run: `python3 -m unittest discover -s tests -p "test_planning_and_coord_skills.py" -v && python3 -m unittest discover -s tests -p "test_skill_wording.py" -v && python3 -m unittest discover -s tests -p "test_build.py" -v`
Expected: FAIL——共享 worktrees.md 还在（场景文件缺失、新锚点不存在、双源未触发因共享与场景尚未同路径冲突的情形按实际红点呈现）；既有保留断言不误红。

- [x] **Step 4: 迁移三文件并写 Orca 版 worktrees.md**

`git mv` 语义（执行角色用文件系统操作，不跑 git 写命令）：三文件自共享区移入 `src/scenarios/standalone/skills/orchestrating-plans/`（目录结构照 Interfaces）；standalone `worktrees.md` 按 Interfaces 改两处、其余逐字保留；两脚本字节原样；两脚本迁入后按 BUG-002/003/004/008 现状随迁，**不修**、不动 `docs/mortise/issues.md`。新增 `src/scenarios/orca/skills/orchestrating-plans/references/worktrees.md` 按 Interfaces 要素成文（用 Step 1 核对到的字段名）。删两个 `.gitkeep`。

- [x] **Step 5: 共享区三处正文改写（含 BUG-006/007 销账）**

按 Interfaces「共享区三处改写要素」落地 tracking-requirements／orchestrating-plans／finishing；全部指针措辞遵守 Global Constraints 第 7 条；共享区不出现任何场景名与平台词（守卫会扫）。

- [x] **Step 6: 运行验证并确认通过**

Run: `python3 scripts/build.py && python3 scripts/build.py --check && python3 -m unittest discover -s tests -p "test_build.py" -v && python3 -m unittest discover -s tests -p "test_planning_and_coord_skills.py" -v && python3 -m unittest discover -s tests -p "test_skill_wording.py" -v && python3 -m unittest discover -s tests -p "test_isolation_and_harnesses.py" -v && bash tests/test_orchestration_scripts.sh`
Expected: PASS——重建后零漂移；五个套件全绿（含场景互证新断言、byte-identical 叠加、脚本场景组全绿零回归）；`ls src/skills/orchestrating-plans/references/` 无 `worktrees.md`、`src/skills/orchestrating-plans/scripts/` 无 worktree 脚本（验收 3 预演）。

**Commit:** feat(scenarios): 引擎换 Orca 建——三文件迁 standalone、新增 Orca worktrees.md、共享区三处改指向（销账 BUG-006/007）

## Task 3: 守卫升级：平台词按场景名生成＋R4b 大小写不敏感（BUG-005 销账）

**Files:**
- Modify: `tests/test_isolation_and_harnesses.py`（平台词守卫、红线扫描提函数、R4b 匹配、销账用例）

**Interfaces:**
- Consumes: Task 1 的 `src/scenarios/{orca,standalone}/` 真实目录（Task 2 后含场景文件）。
- Produces: `test_skills_carry_no_platform_specific_wording` 的禁扫词表由 `src/scenarios/*` 目录名动态生成（当前为 `orca`、`standalone`）；红线扫描逻辑收敛为模块级函数 `redline_hits(rel: str, text: str) -> list[str]`（逐组逐词，R4b 组大小写不敏感、其余组字节精确；`only_roles` 与 R6 豁免语义原样保留），主扫描测试与新增合成用例都经它。

- [ ] **Step 1: 写失败测试**

①平台词守卫：词表改为 `SCENARIO_NAMES = sorted(p.name for p in (MORTISE_ROOT / "src/scenarios").iterdir() if p.is_dir())`，断言非空，对每个名字 `re.search(rf"\b{re.escape(name)}\b", text, flags=re.IGNORECASE)` 命中即违规（其余专有词 token 与扫描范围 `src/skills`、`src/harness` 不变）；加一条自检：生成的词表恰含 `orca` 与 `standalone`（锁「按场景名生成」本身）。②R4b 销账：新增合成用例——`redline_hits("seats/orca/analyst/x.md", "混合形态 WorkTree 出现")` 命中 R4b；含小写 `worktree` 命中 R4b；`redline_hits("seats/orca/coordinator/x.md", "worktree WorkTree")` 对 R4b 无命中（作用域不变）；scope-None 组仍字节精确（如小写 `orca` 不属任何红线组、不命中）；R6 豁免名单语义不变（章程路径对 R6 跳过）。主红线扫描测试改走 `redline_hits`，对真实树零命中断言不变。

- [ ] **Step 2: 跑一遍，确认它失败**

Run: `python3 -m unittest discover -s tests -p "test_isolation_and_harnesses.py" -v`
Expected: FAIL——`redline_hits` 不存在／词表生成未实现／合成用例红；真实树扫描不误红。

- [ ] **Step 3: 实现守卫改造**

提取 `redline_hits(rel, text)`（组、词、作用域、R6 豁免全按现表；R4b 分支用 `word.lower() in text.lower()`，其余组 `word in text`）；主扫描测试循环改调它，违规消息格式不变；平台词守卫按 Step 1 ① 落地。不改 `REDLINE_GROUPS` 词表与组数，不改任何 `src/` 内容。

- [ ] **Step 4: 运行验证并确认通过**

Run: `python3 scripts/build.py --check && python3 -m unittest discover -s tests -p "test_isolation_and_harnesses.py" -v`
Expected: PASS——真实树扫描零命中；合成用例全绿；平台词守卫绿（共享区无任何场景名）。

**Commit:** test(guards): 平台词按场景名生成；R4b 大小写不敏感（销账 BUG-005）

## Task 4: README／AGENTS 措辞＋`tests/test_readme.py` 锚点（前置：并行线 T6 落库）

**Files:**
- Modify: `README.md`（「日常使用」worktree 句改写；「维护与开发」加一句）
- Modify: `AGENTS.md`（「唯一真源」加场景地盘句；「目录速览」加一行）
- Modify: `tests/test_readme.py`（锚点增删）

**Interfaces:**
- Consumes: Task 2 确立的指针措辞与场景地盘路径字面。
- Produces: README 只写 Orca 建法；AGENTS 载明场景组装规则；test_readme 锚点同步。**执行前置：统筹官确认并行线 T6 已落库、`README.md` 与 `tests/test_readme.py` 已交回**；开工先 `git log --oneline -3 -- README.md tests/test_readme.py` 确认基线新鲜，并重读现行文件再动锚点。

- [ ] **Step 1: 写失败锚点（`tests/test_readme.py`）**

`test_readme_install_section_is_complete` 必含清单删两条 `<主目录父目录>/<仓库名>-worktrees/<需求夹名>`、`--external-worktree-visibility show`，加两条 `worktree 由 Orca 建`、`侧栏可见`；禁词清单不动（`--chat`／`Home Chat` 计数断言等全部保留，含并行线既有锚点）。`test_agents_md_describes_the_seat_product` 必含清单加 `src/scenarios/`。

- [ ] **Step 2: 跑一遍，确认它失败**

Run: `python3 -m unittest discover -s tests -p "test_readme.py" -v`
Expected: FAIL——新锚点不在 README／AGENTS。

- [ ] **Step 3: 改 README 与 AGENTS.md**

README「日常使用」：worktree 句保留「接新需求时目标仓库是 git 仓的话统筹官先问在哪里做（主目录直接做 / 新开一个 worktree / 用一个已有的 worktree）」的结构，后接 Orca 建法——在 Orca 里，worktree 由 Orca 建、侧栏可见（名字＝需求夹名），整条需求（文档＋代码）都在该 worktree 里，交付合并后由 Orca 收尾清理；**删掉**目录约定句（`<主目录父目录>/<仓库名>-worktrees/…`）与「外部 worktree 可见性」句（`--external-worktree-visibility show`）。README「维护与开发」加一句：场景专属规则只进 `src/scenarios/<场景>/`，其它场景用 `python3 scripts/build.py --target <场景>` 构建。AGENTS「唯一真源」节加一句：场景专属规则只进 `src/scenarios/<场景>/`，构建按 `--target` 组装进对应场景产物（别的场景的文件一个不进；与共享区同路径或占用生成路径的双源文件报错）。「目录速览」在 `src/` 行后加 `├── src/scenarios/<场景>/          # [唯一真源·按场景] 场景专属规则（build --target 组装）`。措辞可在要素齐的前提下润色；README 不得引入 `--chat`、`Home Chat`、`SOUL.md`、`~/.mortise` 等既有禁词。

- [ ] **Step 4: 运行验证并确认通过**

Run: `python3 -m unittest discover -s tests -p "test_readme.py" -v`
Expected: PASS——全部锚点、禁词与计数断言绿。

**Commit:** docs: README 只写 Orca 建法、AGENTS 载明场景组装规则（README 锚点同步）

## Task 5: 全量验收（spec 验收 1–4、7）＋改动面核对

**Files:**
- Modify: 无新改动；只验证与修红（缺陷记回对应任务修复后重跑）。

**Interfaces:**
- Consumes: Task 1–4 全部产物。

- [ ] **Step 1: 一键全绿（验收 1）**

Run: `bash tests/run-all.sh`
Expected: 退出 0，stdout 含 `ALL GREEN`。

- [ ] **Step 2: 验收 1 的 seats 口径**

Run: `git diff --stat -- seats/orca/`
Expected: 改动只出现在 `seats/orca/coordinator/` 下（其余八包字节不变；并行线两文件的未提交改动不在 seats/ 内，与本判据无关）。

- [ ] **Step 3: 验收 2 场景隔离（注意顺序：先构建再比对）**

Run: `python3 scripts/build.py --check && python3 scripts/build.py --target standalone && python3 scripts/build.py --target standalone --check && grep -rl 'worktree-open' seats/orca; echo "e1=$?"; grep -rliE '\borca\b' seats/standalone; echo "e2=$?"`
Expected: 零漂移；standalone 构建与比对均通过；两条 grep 无输出（退出码 1）。

- [ ] **Step 4: 验收 3 共享区纯净**

Run: `grep -rliE '\borca\b' src/skills src/harness; echo "e1=$?"; ls src/skills/orchestrating-plans/references/ src/skills/orchestrating-plans/scripts/`
Expected: grep 无输出；references 下无 `worktrees.md`，scripts 下无 `worktree-open`、`worktree-close`。

- [ ] **Step 5: 验收 4 红线重扫**

Run: `grep -rlE 'worktree|Worktree' seats/orca --exclude-dir=coordinator; echo "e1=$?"; grep -rlE 'EnterWorktree|WorktreeCreate|using-git-worktrees|\.worktrees' src seats; echo "e2=$?"`
Expected: 两条 grep 均无输出（含 `src/scenarios/**`）。

- [ ] **Step 6: 验收 7 README 守卫与改动面核对**

Run: `python3 -m unittest discover -s tests -p "test_readme.py" -v && git status --porcelain`
Expected: README 套件全过；改动面恰为 `scripts/build.py`、`src/`（含新增 `src/scenarios/**`）、`tests/` 六文件、`.gitignore`、`README.md`、`AGENTS.md` 与本 plan.md；`scripts/update.py`、`tests/test_update.py` 的在途改动属并行线，不计入。全部改动保持未提交。

**Commit:** test: 工作区支持修订轮 2 全量验收通过（随最后一个功能任务入库或由调用方单独入库）

## 交付后验收（业主／统筹官执行，非开发任务）

对应 spec 验收 5、6，需真机 Orca 与已登记仓，开发交付、过审入库后由统筹官组织业主执行；Task 2 Step 1 的字段名核对结论随任务报告交接，供本节复用。

- [ ] **验收 5 Orca 真机**：统筹官接一个试做需求（任一已登记仓）：问询第 2 项只报名字；选「新开」后 `orca worktree ps` 列出名为需求夹名的 worktree、父级为仓库主检出；`requirement-track -C <其路径> init <需求夹名>` 成功且主目录无该夹；收尾 `orca worktree rm --worktree path:<路径> --delete-branch --json` 后侧栏消失、已合并分支消失。
- [ ] **验收 6 拒绝路径**：worktree 有未提交改动不加 `--force` → Orca 拒绝、目录与改动仍在（原话转告）；未合并分支 `--delete-branch` → 分支保留且 `branchDeleted` 缺失/为假如实报出。

---

## 自审记录（计划写完后对照规格跑毕）

1. **规格覆盖**：目标 1（Orca 建）→Task 2（Orca worktrees.md＋共享区改指向）＋验收 5；目标 2（先问）→Task 2 建档节改写＋顺序测试；目标 3（整条住 worktree、`-C`）→Task 2 保留的 `-C` 约定与上轮已交付行为；目标 4（交付清理各场景各用各的）→Task 2 finishing 改写＋Orca/standalone 删法；目标 5（按场景组装）→Task 1＋Task 2 迁移；目标 6（红线 4 保留＋共享区禁场景名）→Task 3＋验收 3/4；目标 7（测试同步、全绿、零漂移、章程不改、更新无需动手）→各任务测试＋Task 5。非目标逐条核对：不改 Orca 约定（Task 2 只调用）、不起 agent（Orca 文件要素 7）、无 standalone 安装器（不改 install）、不迁章程与 bot-charters、卡片 schema／计划草稿夹／8 岗位包／安装器更新器零改动（Global Constraints 8）、非 git 隔离与第三方依赖不做。反目标逐条：1↔Task 2 问询判定与顺序测试；2↔Orca 文件要素 4/5（`--force`、repoId、拒绝转告）；3↔Task 1 双源＋Task 2 场景互证＋验收 2/3；4↔Task 3＋验收 4；5↔Global Constraints 4；6↔上轮已交付的 `-C` 约定保留（Task 2 不回退）；7↔章程零改动＋缺省消息逐字不变。
2. **步骤扫描**：每个代码步骤只带精确签名/路径/消息关键词/测试断言；两份场景文件与三处正文的「要素清单」是 spec 钉死的值，行文归构建者；无 TBD 行，无函数体誊本。
3. **类型一致性**：场景文件路径、指针措辞（「本包所属场景提供；没有就不问、照旧在主目录做」）、`--target` 缺省 `orca`、`seats/<target>/` 前缀、消息关键词「双源」「未知场景」、字段名集合在任务间与 Review Focus 间逐字一致。
4. **Review Focus**：五类各有 owning 测试（Task 1/1/2/2/3）。
5. **比例**：spec 123 行，本计划 268 行，无整文件誊本（standalone worktrees.md 迁移以「逐字＋两处改动」表达，Orca 文件以要素清单表达）。
6. **终态**：全文只写现行决定（引擎＝Orca 建法、场景组装、manifest 仅 orca、速查表指引行均为拍板后的最终形态），无沿革注记。
