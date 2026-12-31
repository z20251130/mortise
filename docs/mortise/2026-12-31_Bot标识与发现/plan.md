# Mortise Bot 标识与发现 Implementation Plan

> **给执行者：** 按统筹官切分的任务简报逐任务实现本计划。步骤使用复选框（`- [ ]`）语法跟踪；每个任务交付时全部改动保持未提交状态，不执行任何 `git commit`，入库由统筹官统一按台账提交模式执行。执行顺序 Task 1 → 7，同一时间只允许一个执行角色改仓内文件（Task 2 消费 Task 1 的模板变量；Task 4 消费 Task 1 的清单名形态；Task 5 消费 Task 4 的 JSON 三键与话术常量；Task 7 在全部任务交付后收口）。

**Goal:** 9 个岗位 Bot 名统一为 `Mortise·<岗位中文名>`（间隔号 U+00B7，大写 M，前缀真源是 `build.py` 的一个常量）；9 岗共享章程新增「向其他岗位派活」寻路节（按名找 → 认签名 → 借外部先问 → 起 worker）；安装器四档判定防重复出卡（旧名待改名、名字拼写不符、重名三新档只提示不出卡、退出码不变）；更新器「要你动手」增「待改名」「重名」两类；README 速查表带前缀并新增「旧版已装怎么改名」。岗位 id、`zhName`、章程文本一字不动。

**Architecture:** 标识只落在名字前缀，单一真源——`src/roles.json` 的 `zhName` 加 `scripts/build.py` 的前缀常量，manifest `name` 带前缀、`purpose` 逐字不变（Task 1）；寻路规则经 `src/harness/using-mortise.md.tmpl` 新节渲染进每个岗位包，模板变量由构建器注入（Task 2）；统筹官执行计划的技能补一条停下情形（Task 3）；安装器阶段 3 由「字典逐名比对」改为「按名单岗位四档判定」，新档只记列表与话术，不动出卡主流程与退出码（Task 4）；更新器读三个新列表转成两类动手事项（Task 5）；README 与文档测试收口（Task 6）；全量回归（Task 7）。

**Tech Stack:** Python 3 标准库（`argparse`、`subprocess`、`pathlib`、`json`、`re`、`unicodedata`、`unittest`）、Bash（`tests/run-all.sh`）、`orca` CLI 1.4.327 既有四条子命令（测试经假 orca 桩，不触真机）。

**Spec:** `docs/mortise/2026-12-31_Bot标识与发现/spec.md`（业主已批瘦身版，8281bc9；本计划的约束性权威；计划与 spec 冲突时以 spec 为准）

## Global Constraints

- **仓库规范与手写区：** 本需求只改 `scripts/build.py`、`scripts/install.py`、`scripts/update.py`、`src/harness/using-mortise.md.tmpl`、`src/skills/orchestrating-plans/SKILL.md`、`README.md`、`tests/test_build.py`、`tests/test_install.py`、`tests/test_update.py`、`tests/test_readme.py`、`tests/test_isolation_and_harnesses.py`、`tests/test_planning_and_coord_skills.py`，外加本需求夹内文档与 `python3 scripts/build.py` 再生成的 `seats/**`。严禁手改 `seats/**`（构建产物只能由构建器生成）；`src/roles.json`、`src/bot-charters.json`、其余 `src/skills/**`、`tests/_shared.py`、`tests/run-all.sh` 零 diff。
- **前缀常量：** `BOT_NAME_PREFIX = "Mortise·"`（8 字符，间隔号 U+00B7，大写 M）。`build.py` 与 `install.py` 各自定义同名模块级常量，测试 importlib 双模块锁两值相等；去前缀函数形状归构建者，但「清单名不以常量开头或剥后为空 → 阶段 3 `InstallError`」是硬边界（spec 边界表）。
- **文本红线照旧（现有测试锁）：** `src/harness` 模板不得出现独立词 `orca`、`关联项目`、`SOUL.md`、`seats/orca`、`插件`，不得踩 R1–R5 禁词（`git worktree`、飞书、子代理、模型档位等）；`orchestrating-plans` 沿用 `FORBIDDEN_PURIFICATION`；渲染进非统筹官座席的章程文件在 R6 扫描中豁免（Task 2 落测试）。
- **退出码与基线不动：** 安装器退出码规则（0/1/2）不受新档影响；`.install-state.json` 结构不改；`_write_baseline`、`repo add`/`bot create` 调用形态、`--dry-run` 只读语义照旧。
- **Orca 事实边界：** `bot list --json` 字段 `agent, chats, id, linked, name, paused, specialty`；允许重名；`bot set` 无改名项——所有「改名」动作都只是提示业主去 Orca 界面操作。
- **TDD 与交付纪律：** 每任务先写失败测试（RED）再最小实现（GREEN）；验证命令与期望输出按各任务步骤执行；交付报告带新鲜证据。

## Review Focus

- **中文名含空白/元字符：** 现行「UX 设计师」自带空格——第 3 档正则必须 `re.escape(X)`，否则把中文名当模式会误配；漏内部空格的 `Mortise·UX设计师` 不得命中第 3 档（Task 4 钉死）。
- **重名 + 首条章程为空：** 两条精确 `Mortise·X` 且首条 specialty 为空——取首条判「无法核对」并记重名，不得掷到第 4 档出第二张卡（Task 4 钉死）。
- **间隔号变体两侧：** `Mortise・ 统筹官`（分隔符两侧空白）命中第 3 档；`Mortise··统筹官`（两个分隔符）不命中、落出卡（Task 4 钉死）。
- **新旧脚本次序颠倒：** 新更新器读旧安装器输出（无三新键）——缺键按 `[]`，不报错、不记事项（Task 5 钉死）。
- **README 新节踩既有锁定：** `--chat`×2、`Home Chat`×1 计数与 gone 清单（含「设置里改」「SOUL.md」）不得被新节触碰——test_readme 全量跑即覆盖（Task 6 验证步钉死）。

---

### Task 1: build.py 前缀常量与渲染

**Files:**
- Modify: `scripts/build.py`（模块 docstring、常量区、`_render_charter` 映射、`_render_roster`）
- Modify（再生成）: `seats/orca/manifest.json`、各岗位包（只经 `python3 scripts/build.py`）
- Test: `tests/test_build.py`

**Interfaces:**
- Produces: 模块级 `BOT_NAME_PREFIX = "Mortise·"`；manifest 每条 `name == BOT_NAME_PREFIX + zhName`（`purpose` 仍逐字取 bot-charters.json）；charter 渲染映射新增 `ROLE_BOT_NAME`（本岗 Bot 名）与 `ALL_BOT_NAMES`（九行，每行 `` - `Mortise·<岗位中文名>` ``，顺序同 roles.json）；roster「Bot 名」行带前缀并指向 using-mortise「向其他岗位派活」节。

- [x] **Step 1: 写失败测试**——test_build 增断言：内存渲染 manifest 九条 name == 前缀+zhName 且 purpose 与章程逐字相同；roster 每行 Bot 名带前缀且含「向其他岗位派活」指路；渲染映射含两个新键（模板未用前渲染不报错）。
- [x] **Step 2: 跑一遍确认失败**

Run: `python3 -m unittest tests.test_build -v`
Expected: 新断言 FAIL（manifest name 仍是无前缀中文名）

- [x] **Step 3: 实现**——常量、manifest name 拼装、roster 行改写、charter 映射加 `ROLE_BOT_NAME`/`ALL_BOT_NAMES`、docstring 同步（「留给构建者的部分」点名）。
- [x] **Step 4: 运行验证并确认通过**

Run: `python3 scripts/build.py && python3 scripts/build.py --check && python3 -m unittest tests.test_build -v`
Expected: 构建成功、check「完全同步」、全部 PASS

**验收：** 验收 1 的 manifest 与 roster 部分。

**Commit:** feat(build): Bot 名统一 Mortise· 前缀，章程模板增寻址变量

### Task 2: 章程新节「向其他岗位派活」+ 危险信号两行 + R6 豁免

**Files:**
- Modify: `src/harness/using-mortise.md.tmpl`
- Modify（再生成）: 九个岗位包 `using-mortise/SKILL.md`（只经构建器）
- Test: `tests/test_isolation_and_harnesses.py`

**Interfaces:**
- Consumes: Task 1 的 `ROLE_BOT_NAME`、`ALL_BOT_NAMES`。
- Produces: 渲染后每个章程含「向其他岗位派活」节；R6 扫描对 `seats/orca/<非统筹官id>/.agents/skills/using-mortise/SKILL.md` 豁免（仅 R6；R1–R5 与平台词扫描照旧全覆盖）。

新节内容契约（措辞由构建者定；顺序、条件、禁止项不得变）：

1. 按名找：九岗寻址清单（两个模板变量）；暂停中也算在；重名取列表第一个并提醒业主；清单读取失败把失败报给业主，不静默跳过。
2. 认签名：名字不带前缀、但 specialty 含「你是**<岗位中文名>**岗位」且含 `using-mortise` 的 Bot，当自己人直接派。
3. 借外部先问：按职责挑 ≤3 个候选各附一句理由，在业主正在读的聊天里一句话问清（用哪个 Bot、让它做什么），结束本轮等答复；点头才派；不点头或无候选起 worker；业主说「以后这个 Bot 直接用」记 MEMORY.md，下次不问。
4. 起 worker：用 `orchestration worker-start`，brief 四段——岗位定位与红线／座席技能路径（安装目录下岗位包内 `.agents/skills/<技能>/SKILL.md`，先读照做）／任务／报告回派活 Bot；起不来把阻塞点报业主，不静默换人。

禁止项：绝不向不带标识也不带签名的 Bot 不问就派；带标识 Bot 发送失败回第 3 步。回统筹官一律 `orchestration reply` 按消息 id，不按名新开会话；只有手头没有它的消息可回时才按名派。危险信号表加两行：「同名不问」「三步没走完不算找不到」。

- [x] **Step 1: 写失败测试**——R6 扫描跳过渲染章程文件；新增断言：九个渲染章程均含新节标题与两条新危险信号行。
- [x] **Step 2: 跑一遍确认失败**

Run: `python3 -m unittest tests.test_isolation_and_harnesses -v`
Expected: 新节断言 FAIL（渲染产物还没有该节）

- [x] **Step 3: 实现**——模板新节（消费两个变量）与危险信号两行；R6 豁免同步落地。
- [x] **Step 4: 运行验证并确认通过**

Run: `python3 scripts/build.py && python3 scripts/build.py --check && python3 -m unittest tests.test_isolation_and_harnesses tests.test_skill_wording -v`
Expected: check 零漂移（渲染无残留 `{{` 由构建器保证）、全部 PASS（平台词与净化红线不命中）

**验收：** 验收 1 的「9 个 harness 均含新节、变量已替换、无残留 `{{`」。

**Commit:** feat(harness): 章程新增向其他岗位派活寻路节

### Task 3: orchestrating-plans 停下情形加一条

**Files:**
- Modify: `src/skills/orchestrating-plans/SKILL.md`（「连续执行」与「让你停下来的只有四件事」段）
- Modify（再生成）: 统筹官座席副本（只经构建器）
- Test: `tests/test_planning_and_coord_skills.py`

- [ ] **Step 1: 写失败测试**——断言停下情形含「借 Mortise 之外的 Bot 前先停下问业主」一条，且 `FORBIDDEN_PURIFICATION` 仍零命中。
- [ ] **Step 2: 跑一遍确认失败**

Run: `python3 -m unittest tests.test_planning_and_coord_skills -v`
Expected: 新断言 FAIL

- [ ] **Step 3: 实现**——停下情形四种改五种并加新条；「四种」计数文案同步。
- [ ] **Step 4: 运行验证并确认通过**

Run: `python3 scripts/build.py && python3 scripts/build.py --check && python3 -m unittest tests.test_planning_and_coord_skills -v`
Expected: 全部 PASS

**Commit:** feat(skills): 借外部 Bot 前先问业主列入停下情形

### Task 4: 安装器四档判定与新状态

**Files:**
- Modify: `scripts/install.py`
- Test: `tests/test_install.py`

**Interfaces:**
- Consumes: manifest `name == BOT_NAME_PREFIX + zhName`（Task 1）。
- Produces: `has_mortise_signature(specialty, zh_name) -> bool`（specialty 为 str、含 `你是**{zh_name}**岗位` 且含 `using-mortise`）；JSON 新键 `legacyNamed: [{id, name, charterStale}]`、`misspelledNames: [{id, name}]`、`duplicates: [{id, name, count}]`，无则 `[]`；状态字面值「旧名待改名」「名字拼写不符」；四个话术模块级常量 `RENAME_NEXT_STEP`（旧名、章程一致）、`RENAME_STALE_NEXT_STEP`（旧名、章程是旧句）、`MISSPELLED_NAME_NEXT_STEP`（拼写不符）、`DUPLICATE_NAME_NOTICE`（重名）——Task 5 逐字复用，两文件各存一份、测试锁相等。

- [ ] **Step 1: 写失败测试**——
  - 常量一致：importlib 载入 `build.py` 与 `install.py`，断言 `BOT_NAME_PREFIX` 相等。
  - 夹具：`MANIFEST` 与 `bots_fixture` 名称改为用同一常量前缀拼装；既有各场景（三档判定、待出卡、拒绝、长短章程、空白归一化）语义不变地迁移。
  - 验收 2 各形态逐一成测（`--dry-run --json`）：带标识名在（已建/章程过期/无法核对三档不变）；旧名带签名（待改名；统筹官旧句夹具——带签名、与 purpose 归一化后不等——`charterStale=true`）；旧名无签名（出卡）；拼写变体 `Mortise•统筹官`、`mortise· 统筹官`、`Mortise・UX 设计师`（不出卡、提示正确写法）与 `Mortise··统筹官`、`Mortise·UX设计师`（落出卡）；新旧同在（已建）；各档重名（取首条、`count` 对）；重名首条 specialty 空（无法核对 + 重名，不出卡）；仅新档时普通终端退出码 0；JSON 三键形态与缺省 `[]`。
  - dry-run 逐档行提示与汇总重名提醒段；`_write_baseline` 与既有键零变化。
- [ ] **Step 2: 跑一遍确认失败**

Run: `python3 -m unittest tests.test_install -v`
Expected: 新场景 FAIL、迁移后既有场景仍 PASS

- [ ] **Step 3: 实现**——
  - 常量与去前缀：清单名不以 `BOT_NAME_PREFIX` 开头或剥后为空 → 阶段 3 `InstallError`。
  - `specialty_by_name` 首条优先（现后者覆盖）。
  - 阶段 3 每岗位按序判四档，每档按 `bot list` 顺序取第一条命中，每岗位每档至多记一条：① 精确 == 前缀+X（不 strip）→ 现有三档判定不变，同名精确命中 ≥2 另记 `duplicates`；② `name.strip() == X` 且带签名 → 「旧名待改名」，不计已建、不出卡、退出码不受影响，`charterStale = app120(specialty) != app120(purpose)`；③ `re.match(r"^\s*mortise\s*\W{0,1}\s*" + re.escape(X) + r"\s*$", name, re.IGNORECASE)` → 「名字拼写不符」，不出卡；④ 否则现有出卡流程不变（新旧同在按①算已建）。
  - 话术四条常量：每条说清要做什么、为什么、什么不受影响（聊天、记忆、关联项目）、兜底（界面改不了名也不影响使用）；拼写不符句给正确写法 `Mortise·X`，重名句给条数。dry-run 与汇总表入新状态；`duplicates` 非空时汇总追加重名提醒段（样式同过期登记段）。
- [ ] **Step 4: 运行验证并确认通过**

Run: `python3 -m unittest tests.test_install -v`
Expected: 全部 PASS

**验收：** 验收 2 全条。

**Commit:** feat(install): 四档判定防重复出卡，旧名与拼写不符只提示

### Task 5: 更新器「要你动手」两类

**Files:**
- Modify: `scripts/update.py`
- Test: `tests/test_update.py`

**Interfaces:**
- Consumes: Task 4 的 `legacyNamed`/`misspelledNames`/`duplicates`（缺键或含非 dict 项按 `[]` 过滤）与四个话术常量（逐字同源）。

- [ ] **Step 1: 写失败测试**——
  - `set_inst_json(legacyNamed=…, misspelledNames=…, duplicates=…)`：「要你动手」顺序 charter → rename → duplicate → offer → 其余不变，各一条；首行计数含「待改名 M；重名 D」且数对（M = 两档条数之和）。
  - 岗位行「章程」列：rename 岗位显示「待改名」、duplicate 岗位显示「重名」；既有优先级（要改/无法核对/新增/移除）在前；`listed_ids` 含新档岗位。
  - 缺三键（旧安装器输出）→ 无新事项、不报错。
  - rename/duplicate 话术常量与 `install.py` 对应常量逐字相等（importlib 双模块比对）。
  - 夹具 manifest 名称同步带前缀。
- [ ] **Step 2: 跑一遍确认失败**

Run: `python3 -m unittest tests.test_update -v`
Expected: 新断言 FAIL、既有场景仍 PASS

- [ ] **Step 3: 实现**——读三列表；`build_todo` 增 `rename`、`duplicate` 两类按序插入；首行计数与岗位行同步；话术常量两边同文。
- [ ] **Step 4: 运行验证并确认通过**

Run: `python3 -m unittest tests.test_update -v`
Expected: 全部 PASS

**验收：** 验收 3。

**Commit:** feat(update): 待改名与重名两类动手事项

### Task 6: README 标识与改名指引

**Files:**
- Modify: `README.md`
- Test: `tests/test_readme.py`

**Interfaces:**
- Consumes: `build.BOT_NAME_PREFIX`（测试经 importlib 取常量拼装期望值，验收 4 的「与 manifest 一致」）。

- [ ] **Step 1: 写失败测试**——速查表行断言「Bot 名称」列 == `BOT_NAME_PREFIX + zhName`；新增新节 needle（Orca 界面改名、什么都不丢、须与速查表完全一致、间隔号 U+00B7、首尾不带空格、拼不一致会提示、界面改不了名也不影响使用）；手动安装第 3 步锚点更新；既有 `--chat`/`Home Chat` 计数与 gone 清单断言原样保留。
- [ ] **Step 2: 跑一遍确认失败**

Run: `python3 -m unittest tests.test_readme -v`
Expected: 新断言 FAIL

- [ ] **Step 3: 实现**——速查表「Bot 名称」列带前缀；手动安装第 3 步改填速查表 Bot 名称（含间隔号）；新增「旧版已装怎么改名」一节（要点如 Step 1 needle；正文岗位中文名指代不动）。
- [ ] **Step 4: 运行验证并确认通过**

Run: `python3 -m unittest tests.test_readme -v`
Expected: 全部 PASS

**验收：** 验收 4。

**Commit:** docs(readme): 速查表带 Mortise· 前缀，新增旧版改名指引

### Task 7: 全量收口

- [ ] **Step 1: 全量构建与零漂移**

Run: `python3 scripts/build.py && python3 scripts/build.py --check`
Expected: 构建成功、check「产物与 src/ 完全同步」

- [ ] **Step 2: 全套件**

Run: `bash tests/run-all.sh`
Expected: 末行 `ALL GREEN`（验收 5）

- [ ] **Step 3: 对照验收逐条复核并在交付报告带证据**——验收 1（manifest/roster/harness）、2（安装器各形态）、3（更新器两类）、4（README）对应各任务验证步的输出。验收 6（业主改名后本机实证：`install.py --dry-run` 对 9 岗打印「跳过出卡（已建）」、统筹官旧句「章程过期」、`orca orchestration send --to 'bot:Mortise·架构师'` 送达）属业主侧实证，不在构建者范围，交付时注明待调用方安排。

**Commit:**（无独立改动则随 Task 6 一并入库；有收口修正用）chore: 全量回归收口
