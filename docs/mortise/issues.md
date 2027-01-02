- 水位：BUG-023

## BUG-001 src/harness 平台词守卫缺「岗位包」而模板存量正文恰含该词——规格与守卫口径差

- 定级：次要
- 定级依据：存量一致性债：非本区间引入（基点 a399f22 即存在）、合并不加深风险、守卫仅比规格松一格且新增内容未踩词，不阻塞合入，择期统一口径即可
- 类型：测试、卫生
- 端：后端
- 位置：
  - src/harness/using-mortise.md.tmpl:20
  - tests/test_isolation_and_harnesses.py:435
- 现象与机制：
  1. spec 反目标 1 将「岗位包」列为 src/harness/ 禁词，但守卫 test_skills_carry_no_platform_specific_wording 的 src/harness 分支词表未含该词（仅 src/skills 分支含，见 :427）
  2. 模板存量正文（能力红线首段「越权改动会绕过审查与入库闸门」段）恰含「岗位包」，因守卫缺口而长期未被扫描拦截
  3. 未来任何人向 src/harness 新增含「岗位包」的内容也不会被拦截，与规格口径逐渐背离
- 影响面：仅规格一致性与守卫覆盖面；无用户可见表现，现有构建与测试全绿
- 修法：单开小需求一次处理：src/harness 分支守卫词表补「岗位包」＋模板 :20 存量正文换词＋重建 9 岗位包＋全量回归转绿
- 核验：git show a399f22:src/harness/using-mortise.md.tmpl 第 20 行含「岗位包」（基点即存在）；tests/test_isolation_and_harnesses.py:427（src/skills 分支含「岗位包」）对照 :435（src/harness 分支词表缺）；需求 20261230190912 终审报告分诊结论「挂账，不合入前必修」
- 需求引用：[2026-12-30_harness最终消息规则](docs/mortise/2026-12-30_harness最终消息规则/README.md)

## BUG-002 worktree-open 两类 exit-3 的 stderr 为合成消息，未贴 git 原始输出

- 定级：次要
- 定级依据：诊断信息仍可行动、两场景均为罕见显式路径误用，不阻塞合入；但退出码政策的「stderr 贴 git 原始输出」字面未达
- 类型：契约
- 端：脚本
- 位置：
  - src/skills/orchestrating-plans/scripts/worktree-open:194-197
  - src/skills/orchestrating-plans/scripts/worktree-open:199-203
- 现象与机制：
  1. 统筹官对已存在目录跑 --path 且该目录非本仓 worktree，或复用 worktree 时给的 --branch 与实际检出不一致，脚本以退出码 3 拒绝
  2. stderr 打的是脚本合成的中文消息而非失败 git 命令的原始输出（后者场景客观无失败命令可贴）
- 影响面：仅两类显式参数误用场景；Task 2 场景组已锁退出码与目录不动行为
- 修法：有真实 git 失败输出处透传原文；确无原文的场景维持合成消息并在 worktrees.md 标注
- 核验：终审报告 final-audit-report.md 分级发现 1（worktree-open:199-203、:194-197 逐行核实）；Task 2 审查次要-1 同源
- 需求引用：[2026-12-31_工作区支持](docs/mortise/2026-12-31_工作区支持/README.md)

## BUG-003 复用 detached-HEAD worktree 且不给 --branch 时 stdout branch 行为空值

- 定级：次要
- 定级依据：简报未定义该边界、无 Mortise 自身流程触发（收尾一律带 --delete-branch），仅影响输出契约完整性
- 类型：契约
- 端：脚本
- 位置：
  - src/skills/orchestrating-plans/scripts/worktree-open:198
- 现象与机制：
  1. 统筹官以 --path 复用一个处于 detached HEAD 的 worktree 且不给 --branch
  2. stdout branch 行值为空、无 ahead/behind 行、退出 0
  3. 下游按 branch 值做字符串处理的调用方拿到空串（/tmp 沙盒已实证复现）
- 影响面：仅显式复用 detached worktree 场景；现有测试未覆盖
- 修法：branch 空时打 branch-none<TAB>-（对齐 worktree-close 惯例）；worktrees.md 失败处置节补 detached 复用语义（终审建议一行触补）
- 核验：终审报告分级发现 2（worktree-open:198＋task-2-report.md:231-243，终审沙盒复现）
- 需求引用：[2026-12-31_工作区支持](docs/mortise/2026-12-31_工作区支持/README.md)

## BUG-004 .. 拼出且原始前缀匹配 toplevel 的仓外路径被保守拒绝

- 定级：次要
- 定级依据：拒绝方向安全（宁可拒不放行）、无数据风险、触发需刻意构造 .. 路径
- 类型：体验
- 端：脚本
- 位置：
  - src/skills/orchestrating-plans/scripts/worktree-open:112-129
  - src/skills/orchestrating-plans/scripts/worktree-close:80-96
- 现象与机制：
  1. 用户传含 .. 的路径且物理归一化后落在仓库外、但原始字符串前缀匹配 toplevel
  2. abs_physical 归一化后与 toplevel 比对判为仓外，exit 2 拒绝
  3. 实际语义可两读，当前取保守拒绝
- 影响面：仅刻意构造 .. 的调用；两版实现行为一致
- 修法：可维持现状；如放宽需同步回归场景
- 核验：终审报告分级发现 3（两脚本 abs_physical 逐行核实）
- 需求引用：[2026-12-31_工作区支持](docs/mortise/2026-12-31_工作区支持/README.md)

## BUG-005 R4b 红线词表仅两形态，WorkTree 等混合大小写漏扫

- 定级：次要
- 定级依据：与全部红线组同为逐字扫描的一致设计、属守卫加固缺口而非漏放行事实；8 岗位包当前零命中
- 类型：测试
- 端：测试
- 位置：
  - tests/test_isolation_and_harnesses.py:150-154
- 现象与机制：
  1. 非统筹官岗位包若写入 WorkTree 等混合大小写形态
  2. R4b 词表 (worktree, Worktree) 逐字比对不命中
  3. 违规字样漏过守卫进入岗位包
- 影响面：守卫完整性；当前仓库无实际命中
- 修法：词表补常见混合形态或该组扫描改大小写不敏感
- 核验：终审报告分级发现 4（tests/test_isolation_and_harnesses.py:150-154）
- 需求引用：[2026-12-31_工作区支持](docs/mortise/2026-12-31_工作区支持/README.md)

## BUG-008 worktree-open 在 add 失败时残留空父目录

- 定级：次要
- 定级依据：仅空目录残留、无功能影响、触发需 add 失败这一罕见路径
- 类型：卫生
- 端：脚本
- 位置：
  - src/skills/orchestrating-plans/scripts/worktree-open:253
  - src/skills/orchestrating-plans/scripts/worktree-open:257
  - src/skills/orchestrating-plans/scripts/worktree-open:263
- 现象与机制：
  1. worktree-open 解析全部通过后先 mkdir -p 缺省父目录再 git worktree add
  2. add 因外因失败（如 git 钩子拒绝）
  3. 留下空的 <主目录父目录>/<仓库名>-worktrees/ 目录，下次运行不受影响
- 影响面：文件系统卫生
- 修法：add 失败分支清理空父目录（终审新增发现）
- 核验：终审报告分级发现 7（worktree-open:253、:257、:263 顺序核实）
- 需求引用：[2026-12-31_工作区支持](docs/mortise/2026-12-31_工作区支持/README.md)

## BUG-014 build 对 seats/ 根（非目标子树）有效软链缺专属测试用例

- 定级：次要
- 定级依据：仅维护者把 seats/ 根本身做成软链这一罕见前提触发；构建行为已有软链探针守卫，缺的只是该分支的专属断言，无运行时缺陷
- 类型：测试
- 端：后端
- 位置：
  - tests/test_build.py:676
- 现象与机制：
  1. 修复波 1 为 seats 软链穿透加了拒绝探针与用例，但简报测试要求仅点名 seats/orca（目标子树）形态
  2. seats/ 根本身为有效软链、目标子树正常的分支无专属断言，未来重构探针时可能回归而无测试报警
- 影响面：仅测试覆盖缺口；现行探针行为正确（复审已核）
- 修法：补一条 seats/ 根有效软链、seats/orca 正常的专属用例（API＋CLI 双断言）
- 核验：fix-wave-1-review.md 范围外 deferred minor：简报测试要求仅点名 seats/orca；tests/test_build.py 现仅 test_build_rejects_valid_symlink_at_target_subtree（:676-698）覆盖目标子树形态
- 需求引用：[2026-12-31_工作区支持](docs/mortise/2026-12-31_工作区支持/README.md)

## BUG-015 安装器①+③档组合（精确名已建+拼写变体并存）时拼写条目仍建议改名，照做与已建 Bot 撞重名

- 定级：次要
- 定级依据：与 BUG-009 同机制、触发前提更窄（需同时存在精确名与拼写变体）、自愈路径存在（后续重名提醒），无数据风险
- 类型：体验、文案
- 端：后端
- 位置：
  - scripts/install.py:440-456
  - scripts/install.py:368-375
- 现象与机制：
  1. 某岗位既有精确名 Mortise·X（已建）又有拼写变体旧名时，第③档拼写不符条目的话术仍建议改名为 Mortise·X
  2. 业主照做即与已建精确名撞重名（Orca 允许重名），要等下次安装的重名提醒才自愈
  3. 架构师修订轮 2 排计划时深读发现，spec 边界表只收了①+②档组合，①+③档未设计
- 影响面：并存精确名+拼写变体的机器；本轮不扩范围，随下批顺手修
- 修法：该组合下拼写条目话术改指「删到只剩一个」或并注意重名提醒
- 核验：架构师 plan 深读报告（msg_c6dc4675491c）与 install.py:440-456 话术逻辑；同 BUG-009 机制（BUG-009 证据链 install.py:440-501、update.py:275-285）
- 需求引用：[2026-12-31_Bot标识与发现](docs/mortise/2026-12-31_Bot标识与发现/README.md)

## BUG-016 更新器 duplicates 空 dict 条目仍渲染 None（BUG-011 兜底残余边缘）

- 定级：次要
- 定级依据：触发前提需未来写入方违约（现行安装器恒写 id/name/count 三键、update 每次当次子进程取 inst），spec 点名的缺 id/缺 count 两形态已兜住，仅全空 dict 极端残余
- 类型：契约、卫生
- 端：后端
- 位置：
  - scripts/update.py:324
  - scripts/update.py:319-330
- 现象与机制：
  1. duplicates 条目 id 与 name 双缺（如空 dict {}）时，name_by_id.get(rid) 与 dup_name 两侧皆 None
  2. 话术前缀与 NOTICE.format 双双渲染出「None」，如「None：重名：叫「None」的 Bot 有 2 个…」
  3. 审计官内存探针实证；已钉形态（缺 id/count 有 name）与真实管道形态（齐三键）均无 None
- 影响面：无现行用户可见表现；对未来写入方违约的健壮性残余
- 修法：下批一行可修：全空条目跳过或占位名「未知 Bot」
- 核验：审计官终审 build_todo 直调三形态对照探针＋install.py:465-468、update.py:139-154、:490 读码；报告 msg_533f86cc727b
- 需求引用：[2026-12-31_Bot标识与发现](docs/mortise/2026-12-31_Bot标识与发现/README.md)

## BUG-017 test_readme _section docstring 写 AssertionError 实抛 StopIteration

- 定级：次要
- 定级依据：模块私有助手、无用户可见表现；唯一调用点先 assertIn 标题，正常缺失节路径 AssertionError 先红；仅标题子串在而整行不精确匹配才触 StopIteration（unittest 报 ERROR 非干净断言消息）——plan Task 5 Produces 措辞缺陷 plan-mandated，实现逐字照抄合规
- 类型：测试、卫生
- 端：后端、测试
- 位置：
  - tests/test_readme.py:57
  - tests/test_readme.py:59
- 现象与机制：
  1. _section docstring 写「标题缺失抛 AssertionError」
  2. 实现 next(...) 无缺省值，标题整行不精确匹配时实际抛 StopIteration
  3. 锁定强度与变红有效性已实证（挪出节体 0/5 命中），仅异常路径类型与文档不符
- 影响面：无行为影响；异常路径报错样式
- 修法：下批改 docstring 为 StopIteration，或 :59 显式 try/except 转 AssertionError（取前者更简）
- 核验：审计官终审探针实测异常类型＋:57 docstring 与 :59 next 逐字比对；报告 msg_533f86cc727b
- 需求引用：[2026-12-31_Bot标识与发现](docs/mortise/2026-12-31_Bot标识与发现/README.md)

## BUG-019 seats/ 为他人属主目录时 build 的无条件 chmod 0755 新增 PermissionError 失败路径

- 定级：次要
- 定级依据：触发前提是多用户共享检出且 seats/ 他人属有，单用户 Orca worktree／主仓流程不可达；失败发生在任何写盘前、形态干净，不阻塞合入
- 类型：稳定
- 端：脚本
- 位置：
  - scripts/build.py:492
  - scripts/build.py:617-620
- 现象与机制：
  1. 多用户共享检出中 seats/ 目录属他人且本用户无写权，跑 python3 scripts/build.py
  2. build_project 对已存在 seats/ 根无条件 chmod 0755，chmod 抛 PermissionError
  3. main 的 OSError 兜底打印「build: 文件系统错误」并 exit 1；staging 全在临时目录、finally 清理，无部分状态无数据风险
- 影响面：仅多用户共享检出场景；单用户流程（Orca worktree、主仓）不可达；测试未覆盖多用户属主形态
- 修法：chmod 前探测写权或 try/except 转为更可读的报错信息；维持现状亦可接受（失败干净、方向与规格「执法在写出时刻」一致）
- 核验：审计官终审亲核：scripts/build.py:492 无条件 chmod、:617-620 main OSError 兜底打印并 exit 1、staging 在临时目录且 finally 清理，失败先于一切写盘
- 需求引用：[2027-01-02_权限体检口径修正](docs/mortise/2027-01-02_权限体检口径修正/README.md)

## BUG-020 seats/ 为普通文件的病态输入下 build 先 chmod 再失败，残留模式位

- 定级：次要
- 定级依据：输入病态不可达（seats/ 由构建器与检出产生、恒为目录），新旧实现失败结局一致，唯一差异是病态文件残留模式位，无现实用户可见表现
- 类型：缺陷、卫生
- 端：脚本
- 位置：
  - scripts/build.py:490-492
  - scripts/build.py:617-620
- 现象与机制：
  1. 病态构造 seats/ 为普通文件后跑 python3 scripts/build.py
  2. build_project 对已存在 seats/ 无条件 chmod 成功（普通文件得 0755），随后子树换入 rename 抛 NotADirectoryError [Errno 20]
  3. main 捕 OSError 打印「build: 文件系统错误」并 exit 1；新旧实现在同一点同异常同退出码，用户可见结局一致
- 影响面：仅病态手工构造可达；正常流程（构建器写出、git 检出）seats/ 恒为目录
- 修法：可加 is_dir() 判定；统筹官裁定维持搁置（计划简报为权威、真实流程输入不可达、加判定偏离计划），终审复核裁定成立维持搁置
- 核验：审计官终审沙盒微实验：chmod 普通文件得 0755；非目录父节点下 seats/orca 的 exists()/is_symlink() 均 False；rename 抛 NotADirectoryError [Errno 20] → main 捕 OSError exit 1；新旧实现同点同异常同退出码（Task 3 审查次要发现同源）
- 需求引用：[2027-01-02_权限体检口径修正](docs/mortise/2027-01-02_权限体检口径修正/README.md)

## BUG-021 writing-skills 参考 testing-skills.md:11「对方」无先行词，指代不明

- 定级：次要
- 定级依据：单处代词歧义，上下文仍可推知步骤目标，无功能或产物影响，不影响守卫与测试，不阻断合入
- 类型：体验
- 端：技能文档
- 位置：
  - src/skills/writing-skills/references/testing-skills.md:11
- 现象与机制：
  1. 技能编写师按 testing-skills.md 做有无指引对照试验时，读到「记下具体的失败与对方当时的说法」
  2. 「对方」此前未引入：无先行词说明它指被测执行者、任务提出者还是使用者，读者需猜测
  3. 猜错所指会弱化「记下当时的说法」这条要求；无运行时表现
- 影响面：仅技能编写师读参考时的措辞清晰度；不影响守卫、验收判据与运行产物
- 修法：把「对方」换成明确角色词（如「执行任务的一方」），或改成「记下具体的失败与当时的说法」
- 核验：读 src/skills/writing-skills/references/testing-skills.md:1-33 全文；包内无「代理/模型/执行者」等先行词；Task 1 审查次要-1 与终审次要 2 均核实；全量套件退出 0
- 需求引用：[2027-01-02_writing-skills重写为思路与契约](docs/mortise/2027-01-02_writing-skills重写为思路与契约/README.md)

## BUG-022 writing-skills 重写计划 plan.md 五处仍写会导入失败的 unittest 命令

- 定级：次要
- 定级依据：仅影响需求计划文档的命令可复现性，不改任何代码、技能、构建或产物行为；实际执行与验收已按台账裁定改用 discover/run-all 全绿，不阻断合入
- 类型：卫生
- 端：文档
- 位置：
  - docs/mortise/2027-01-02_writing-skills重写为思路与契约/plan.md:129
  - docs/mortise/2027-01-02_writing-skills重写为思路与契约/plan.md:180
  - docs/mortise/2027-01-02_writing-skills重写为思路与契约/plan.md:189
  - docs/mortise/2027-01-02_writing-skills重写为思路与契约/plan.md:196
  - docs/mortise/2027-01-02_writing-skills重写为思路与契约/plan.md:206
- 现象与机制：
  1. 按 plan.md 所写，在仓库根运行 python3 -B -m unittest tests.test_<名> -v
  2. tests/ 无 __init__.py 且测试用 from _shared import 引兄弟模块，导入即报 ModuleNotFoundError: No module named '_shared'
  3. 后续照计划复现命令的执行者或审查者会拿到失败命令；实际执行已按统筹官预检裁定改用 python3 -B -m unittest discover -s tests -p 'test_<名>.py'，但计划正文未同步
- 影响面：仅 docs 计划文档的命令可复现性；不影响任何代码、技能、构建与测试产物
- 修法：把 plan.md 五处命令改为 python3 -B -m unittest discover -s tests -p 'test_<名>.py' -v（与台账裁定一致）
- 核验：只读执行 python3 -B -m unittest tests.test_specialist_skills -v 退出 1、ModuleNotFoundError: No module named '_shared'；discover 形式退出 0、Ran 7 tests OK；grep -n unittest plan.md 命中 :129,:180,:189,:196,:206；终审次要 1 已核实
- 需求引用：[2027-01-02_writing-skills重写为思路与契约](docs/mortise/2027-01-02_writing-skills重写为思路与契约/README.md)

## BUG-023 writing-skills 标题负向断言只认 ATX，Setext 标题可绕过

- 定级：次要
- 定级依据：当前包经独立命令核验合规、全仓技能均用 ATX 标题，触发依赖罕见 Markdown 写法，属测试加固机会，不阻断合入
- 类型：测试
- 端：测试
- 位置：
  - tests/test_specialist_skills.py:316
  - tests/test_specialist_skills.py:320-322
- 现象与机制：
  1. 新测试的标题负向断言用正则 (?m)^#+\s+.*(?:借口|危险信号) 扫 writing-skills 全部文件
  2. 该正则只识别 # 式 ATX 标题；Setext 标题（正文下一行 ===/---）不会被识别
  3. references/ 另有 assertNotIn 兜底，但 SKILL.md 内非标题处若再出现「借口/危险信号」不会触发该断言，未来误改可能全绿漏过
- 影响面：测试守卫覆盖缺口；现有包经验收 4 命令核实全包「借口|危险信号」恰 1 处（SKILL.md:13），无当下影响
- 修法：把标题断言扩到 Setext 形态，或对 SKILL.md 补「借口|危险信号」全包出现次数恰 1 的断言
- 核验：读 tests/test_specialist_skills.py:314-322；grep -rnE '借口|危险信号' src/skills/writing-skills 恰 1 行命中 SKILL.md:13；全量套件退出 0；终审次要 3 已核实
- 需求引用：[2027-01-02_writing-skills重写为思路与契约](docs/mortise/2027-01-02_writing-skills重写为思路与契约/README.md)
