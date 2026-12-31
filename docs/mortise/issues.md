- 水位：BUG-015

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

## BUG-012 test_readme 新节 needle 未切片节体，锁可能空转

- 定级：次要
- 定级依据：测试锁定强度缺口而非行为缺陷：当前节体与 needle 实际全部匹配，仅未来节体走样时测试可能仍绿
- 类型：测试
- 端：后端、测试
- 位置：
  - tests/test_readme.py:124-137
- 现象与机制：
  1. 新节「旧版已装怎么改名」的 needle 对 README 全文 assertIn，未切片到该节与下一节之间
  2. 标题断言只保证节存在，不保证内容在节内；needle 理论上在 README 别处出现也会绿
- 影响面：无即时影响
- 修法：取节体切片后逐 needle 断言
- 核验：tests/test_readme.py:124-137 与 README.md:78-81 逐 needle 对照；审查包 7f7dbc4..d1bc4fb
- 需求引用：[2026-12-31_Bot标识与发现](docs/mortise/2026-12-31_Bot标识与发现/README.md)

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
