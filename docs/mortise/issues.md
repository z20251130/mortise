- 水位：BUG-001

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
