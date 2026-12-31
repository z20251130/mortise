# 全分支终审与收尾

orchestrating-plans 的一部分。计划里的每个任务都已完成入库。

终审同样有审查包：按绝对路径运行 `bash <本技能目录>/scripts/review-package PLAN_FILE MERGE_BASE HEAD`（MERGE_BASE = 开工前记录的起点提交——绝不是 `git merge-base main HEAD`，工作发生在当前分支上时它等于 HEAD，区间为空，审查包会拒绝生成），把打印出的路径连同计划的 `Review Focus` 与台账里全部 `minor (deferred)` 与搁置行一起交 auditor 终审（其 `auditing-changes` skill 载有终审规程），让它分诊哪些必须在合并前修掉。用户要求高强度多席位盲审时，汇总多份独立审计报告去重，并按最保守结论裁定。

终审返回严重/重要发现时，组织恰好一轮集中修复：把完整的发现清单交给一个执行角色——不是一个发现一个。逐发现的修复各自重建上下文、各自重跑套件，真实会话里这样花的开销比全部任务加起来还多。无论台账提交模式是 `auto` 还是 `ask`，集中修复期间改动一律**保持未提交态**留在工作目录，绝不先提交再复审。修复报告回来后，先对未提交修复跑恰好一次范围受限复审（`review-package --uncommitted PLAN_FILE HEAD`——以修复前的当前 `HEAD` 为基准生成纯修复段快照）；残余发现的裁定按修复循环断路器（references/fix-loop.md）的办法处理：带裁定搁置，或对承重的作出裁定并把你决定的事记进台账。复审通过（或残余项完成断路器裁定）后，再按台账提交模式（`auto` 直接提交 / `ask` 问过人类伙伴批准后提交）统一入库。没有第二次修复波——残余的承重发现，会在 finishing-a-development-branch 摆出选项时浮给你的人类伙伴。

**按需 UX 终审走查**（满足任一条件即触发：(a) 需求夹已挂载 `ux-spec.md`；(b) 本分支改动触及用户可见界面/前端/交互层文件且仓库存在 `DESIGN.md`；(c) 人类明确要求 UX 走查；其余纯非界面分支静默跳过）：生成全分支区间审查包后，除交 auditor 终审外，同时（或先行）把该审查包路径连同 `ux-spec.md` / `DESIGN.md`（及可用渲染截图/预览材料）交 `UX 设计师` 执行一轮纯只读 `reviewing-ux` 走查。把 `UX 设计师` 的严重/重要发现与 auditor 终审发现**去重合并**，归入既有**恰好一轮集中修复**（交执行角色，改动一律**保持未提交态**，不增加第二波修复）；修复完成后分流跑范围受限复审——代码项交 `reviewer`，UX 项交 `UX 设计师` 复审 UX 发现——复审通过或断路器裁定后，再按台账提交模式统一入库。人类确认挂账的次要与搁置 UX 发现，同样按绝对路径运行 `bash <tracking-issues 技能目录>/scripts/issue-track add <payload.json>` 落入问题账本。

## 收尾

1. **穷尽列出裁定。** 把台账里每一行含 `Ruling:` 的记录——预检裁定、搁置的发现、断路器裁定，全部——按你作出的顺序收进最终消息的 "Rulings I made" 名下，每条都带上错了的代价。这份清单是穷尽的：台账里有一条裁定，清单里就有它。这份清单是代表人类伙伴拍板的决定唯一能到达他们的地方——他们读它，把你弄错的重做。随计划草稿夹死掉的裁定就是一次密室决定。同一份清单里列全 `Deferred minors`（台账里全部 `minor (deferred)` 行）。
2. **未修项落账。** 人类确认挂账的未修发现——deferred minors 与搁置项——逐条转入问题账本：按 `tracking-issues` skill 的转写规则构造 payload（核验证据链直接复用审查/审计报告里已核实的 file:line），按绝对路径运行 `bash <tracking-issues 技能目录>/scripts/issue-track add <payload.json>`。
3. **清理计划草稿夹。** 全部收尾确认之后，删除本计划的计划草稿夹（`rm -rf <workspace>`）——git 历史就是记录了。同级目录属于别的计划；不要碰。
4. **分支收尾。** 使用 finishing-a-development-branch。
