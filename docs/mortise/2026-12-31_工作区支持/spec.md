# Mortise 工作区支持设计规格（修订轮 2：改用 Orca 创建方式，按场景组装）

## 意图与缘由

上一轮把「工作区」做成了纯 git worktree（脚本建、脚本删）。业主常驻 Orca，看完「Orca 侧栏默认不显示非 Orca 建的 worktree」后改方向：**在 Orca 里，就用 Orca 的创建方式**——侧栏天然可见、Orca 全托管。同时定下两条原则：**按产出环境组装**——每个场景的专属规则写在自己的地盘，只装进对应场景的包；**各环境各用各的**——没有全局回退，Orca 包只装 Orca 建法，git 脚本就是非 Orca 场景的专属规则。本轮只换「引擎」并补打包机制；上轮的问询、`-C`、建档先问、收尾出口都保留。

用语：**场景**＝产出环境（目前 `orca` 与 `standalone` 两个）；**工作区**＝git worktree（技能文档里写英文 worktree）；**主目录**＝仓库的主工作树；`.mortise/workspace/<计划名>/` 叫**计划草稿夹**。

## 目标、非目标与反目标

### 目标

1. **Orca 里用 Orca 建**：宿主命令可用且目标仓已登记为 Orca 项目时，worktree 由 `worktree create` 建、`worktree rm` 删，侧栏可见、名字＝需求夹名、父级挂在仓库主检出下。
2. **接单先问在哪儿做**（沿用，共享）：git 仓才问三选一——主目录直接做 / 新开一个 worktree / 用一个已有的 worktree；问完再建档；非 git 仓不问；修订轮开场同样问；包里没有场景的 `references/worktrees.md` 就不问，照旧在主目录做；Orca 包里仓未登记为项目时也不问，照旧在主目录做并告诉业主「登记为 Orca 项目后就能用 worktree」。
3. **整条需求住进 worktree**（沿用）：建档、spec、计划、开发、审查、入库都在该目录；编排、记账脚本以它为 `-C` 目标，交接路径是它下面的绝对路径。
4. **交付清理**（沿用出口，各场景用自己的命令）：本地合并后删 worktree 并删已合并分支；PR 合并后同样；「保持原样」连 worktree 一起保留；业主明确丢弃时才强制。
5. **按场景组装打包**：共享区只放宿主无关内容；场景专属规则写在自己的地盘 `src/scenarios/<场景>/`；构建按 `--target` 组装，别的场景的文件一个都不进；上轮的 git 脚本迁入 `standalone` 地盘，Orca 包里不再有它。
6. **红线 4 保留**「worktree 只归统筹官」；共享区继续禁场景名（现有平台词守卫推广为按场景名扫描）。
7. 测试同步；`bash tests/run-all.sh` 全绿、`python3 scripts/build.py --check` 零漂移；章程不改，已安装用户更新后无需「要你动手」。

### 非目标

- 不改 Orca 的 worktree 路径与分支约定（由 Orca 定：`~/orca/workspaces/<项目>/<名>`、带前缀分支、撞名自动数字后缀）。
- 不在 worktree 里起 agent（不传 `--agent`）；不用 Orca 的会话、终端集成派活——派活仍走章程既有路径。
- 不为 `standalone` 场景提供安装器或安装流程（它的包能用 `--target standalone` 构建，登记与安装另立）；不把章程派活节与 `bot-charters.json` 迁进场景地盘（后续另立）。
- 不改卡片 schema、`docs/mortise/` 约定、计划草稿夹；不改 8 个非统筹官岗位包；不改安装器与更新器。
- 不处理非 git 仓的隔离，不处理子模块、LFS；不引入第三方依赖，不提供 Windows 脚本。

### 反目标

即使脚本跑通，出现以下任一情形仍视为失败：

1. Orca 模式判定成立却没问就开工，或自作主张开了 worktree；在 Orca 包里用了 Orca 之外的建法。
2. 未经业主经第 3 项点名，复用或删除了不是本需求的 worktree；清理删掉了不能证明已合并的分支，或移除了还有未提交改动的 worktree，而业主没说丢弃。
3. 任何场景专属规则出现在共享区（`src/skills/`、`src/harness/`），或出现在别的场景的产物里（Orca 包里有 git 脚本、`standalone` 包里有 `orca` 字样）；场景地盘里放了覆盖共享区同路径文件的双源。
4. 8 个非统筹官岗位包出现 worktree 字样；任何岗位包出现 `EnterWorktree`、`WorktreeCreate`、`using-git-worktrees`、`.worktrees`。
5. 为了让新测试过而放松其余六条红线或会话路由词守卫。
6. 需求在 worktree 里时统筹官把脚本跑在主目录上，卡片、计划或审查包写错位置。
7. 章程要改写，或已安装用户更新后要删 Bot 重建。

## 方案

1. **路线：Orca 包用 Orca 建，规则放场景地盘（业主选定）。** 否决「继续纯 git」：侧栏不显示、Orca 不托管。上轮的 `-C`、建档先问、收尾出口、计划草稿夹改称全部保留。
2. **先问后建档**（沿用）：`init` 建的是未跟踪文件，worktree 从提交分出带不上；先建 worktree 再在里面建档。
3. **Orca 建法**：`worktree create --repo path:<仓库根> --name <需求夹名> --parent-worktree path:<仓库根> --json`。不传 `--base-branch`（用项目默认基线）、不传 `--branch`（用 Orca 的前缀分支，撞名 Orca 自己加数字后缀）。目录与分支由 Orca 定，建好后把路径报给业主；问询第 2 项只报名字，不预告目录与分支。否决沿用 `req/<需求夹名>` 与同级目录：那是自建时的约定，托管就得用托管的约定。
4. **第 3 项**：用一个已有的 Orca worktree——`worktree list --json` 按名字或路径找到，直接用它的 `path`，不再 create。
5. **Orca 删法**：`worktree rm --worktree path:<目录> --delete-branch --json`；Orca 拒绝（有未提交改动、不能证明已合并、会话未退出）就把原话转告业主；`--force` 只在业主明确说丢弃时用。不用 `current` / `active` 选择器。
6. **各环境各用各的，没有全局回退（业主定）**：问询、`-C`、建档先问、收尾出口是共享的；具体建法、删法、问询第 2 项亮什么，由本包所属场景的 `orchestrating-plans/references/worktrees.md` 提供——Orca 包里是 Orca 建法，`standalone` 包里是上轮的 git 脚本。否决「Orca 优先、不在 Orca 回退 git」：那是全局 fallback 叙事，Orca 包里会混进两套，与「场景专属规则只进对应场景的包」相悖。
7. **打包机制**：场景地盘 `src/scenarios/<场景>/skills/<技能>/<相对路径>`，文件按相对路径**新增**进每个带该技能的岗位包；与共享区同路径的文件、或占用构建器生成路径（`using-mortise/SKILL.md`、`orchestrating-plans/references/role-roster.md`、`manifest.json`）的文件视为双源，构建报错。构建 `python3 scripts/build.py [--target <场景>]`，缺省 `orca`，产物 `seats/<场景>/<id>/`（现有 `seats/orca/` 路径不变）；构建只原子替换 `seats/<target>/`，别的场景目录不动；`--check [--target]` 只比对 `seats/<target>/` 子树，别的场景目录不算多余。`standalone` 的产物不入库（`.gitignore` 加 `/seats/standalone/`），没有安装器消费它。目标 X 的产物＝共享区＋`scenarios/X`；`scenarios/Y≠X` 的文件一个都不进——用现有两个真场景互证：`seats/orca/` 没有 `worktree-open`，`seats/standalone/` 没有 `orca` 字样。否决「整 seats/ 替换」：构建一个场景会删光另一个；否决「覆盖式叠加」：双源难查、改共享区时会忘了场景副本。
8. **共享区禁场景名**：`test_skills_carry_no_platform_specific_wording` 的 `\borca\b` 改为按 `src/scenarios/*` 的目录名生成，扫描范围不变（`src/skills/`、`src/harness/`）。R4「零宿主 worktree 工具词」与 R4b「仅非统筹官岗位包禁 worktree」不动。
9. **技能正文改法**：共享区三处（`tracking-requirements` 建档节、`orchestrating-plans` 准备节与速查表、`finishing-a-development-branch` 四出口）改成指向「`references/worktrees.md`（本包所属场景提供；没有就不问、照旧）」，不再写具体命令。上轮的 `references/worktrees.md` 与 `scripts/worktree-open`、`worktree-close` 从共享区**迁入** `src/scenarios/standalone/skills/orchestrating-plans/`（内容只改「不绑宿主」一句），BUG-002/003/004/008 随脚本归 `standalone`，账目不变；`src/scenarios/orca/skills/orchestrating-plans/references/worktrees.md`（新增）：Orca 模式判定（不成立就不问、主目录、告知原因）、create / rm / list 命令与规则、问询第 2 项只报名字、恢复方法（按名字 `worktree list`）、「不在 worktree 里起 agent」。升级时若还有上轮 git 脚本建的在途 worktree（本机现无），收尾用 `git worktree remove` 与 `git branch -d` 手工做一次，不做自动迁移。
10. **「工作区」一词与红线 4**（沿用）：技能文档一律写英文 worktree；红线 4 文本不变。
11. **README**：是 Orca 安装文档，只写 Orca 建法——「在 Orca 里，worktree 由 Orca 建、侧栏可见」；上轮的目录约定与「外部 worktree 可见性」两句删掉。
12. **台账看板与并行**（沿用）：需求在 worktree 里时从那个目录启动看板；两个需求各开各的 worktree，`docs/mortise/issues.md` 冲突由现有收尾菜单暴露并停下。

## 契约

- **Orca 模式判定**：宿主命令可用（`worktree list --json` 成功）且 `repo list --json` 里有 realpath 等于仓库根的项目。任一不满足，Orca 包里不建 worktree，照实告诉业主「本仓不在 Orca 项目里」，不自作主张改用别的建法。
- **建**：`worktree create --repo path:<仓库根> --name <需求夹名> --parent-worktree path:<仓库根> --json` → 从结果取 `path` 与 `branch`（字段名同 `worktree list --json` 的行）记为本需求工作目录；非零则原文转告业主、换名字段重试。
- **删**：`worktree rm --worktree path:<目录> --delete-branch --json`；结果里 `branchDeleted` 缺失或为假（Orca 不能证明已合并，旧版宿主还会省略该字段）时分支保留，照实报给业主；`--force` 仅业主明确丢弃。
- **找**：`worktree list --json` 按 `displayName`＝需求夹名（含数字后缀）或 `path` 取 `path`、`branch`、`repoId`、`isMainWorktree`；用别人的 worktree 前先对 `repoId` 是本仓。
- **构建**：`python3 scripts/build.py [--target <场景>]` 与 `--check [--target <场景>]`；只替换、只比对 `seats/<target>/`；场景地盘出现与共享区同路径或占用生成路径的文件 → 构建失败；`--target` 指向不存在的场景 → 构建失败。

## 各处改动

- **`scripts/build.py`**：`--target`（缺省 `orca`）；产物根 `seats/<target>/`，只原子替换该子树；装技能时叠加 `src/scenarios/<target>/skills/<技能>/`；双源（含生成路径）与未知场景报错；`--check` 只比对目标子树；manifest、roster 逻辑不变。`/.gitignore` 加 `/seats/standalone/`。
- **`src/scenarios/orca/skills/orchestrating-plans/references/worktrees.md`**（新增）：方案 9 的 Orca 内容。
- **`src/scenarios/standalone/skills/orchestrating-plans/`**（迁入）：`references/worktrees.md`、`scripts/worktree-open`、`scripts/worktree-close` 从 `src/skills/orchestrating-plans/` 原样迁入，只改「不绑宿主」一句。
- **共享区三处技能正文**：改为指向场景文件（方案 9）；顺手销账 BUG-006（准备节记账句带 `-C`）与 BUG-007（丢弃确认清单列 worktree 目录及未提交内容）。
- **`tests/`**：`test_build.py` 加「`--target orca` 产物含 Orca 版 `worktrees.md`、不含 `worktree-open`」「`--target standalone` 产物含两脚本、全文无 `orca` 字样」「双源报错」「未知场景报错」；`test_isolation_and_harnesses.py` 平台词守卫按场景名生成并把其余禁词扫描覆盖 `src/scenarios/**`，顺手销账 BUG-005（R4b 词表大小写）；`test_orchestration_scripts.sh` 的脚本路径改指 `standalone` 地盘；`test_planning_and_coord_skills.py`、`test_skill_wording.py`、`test_readme.py` 按新措辞调整锚点。
- **`README.md`**：「日常使用」改为 Orca 建、侧栏可见；「维护与开发」加一句「场景专属规则只进 `src/scenarios/<场景>/`，其它场景用 `--target` 构建」。
- **`AGENTS.md`**：「唯一真源」加场景地盘与组装规则一句；「目录速览」加 `src/scenarios/<场景>/`。
- 安装器、更新器、`install.py` 登记路径不变。

## 留给构建者的部分

1. Orca 版 `worktrees.md` 与共享区三处的行文（要素见方案 9）。
2. `build.py` 叠加的实现与报错文案。
3. README、AGENTS 新增句子的措辞。
4. 测试方法名与断言写法。
5. 计划把「真机核对 `worktree create --json` 结果字段名」列为 Orca 建法任务的前置步骤（帮助未写结果字段，验收 5 兑底）。

## 验收判据

1. **全绿**：`bash tests/run-all.sh` 退出 0 且 stdout 含 `ALL GREEN`；`git diff --stat -- seats/orca/` 只出现 `seats/orca/coordinator/` 下的改动。
2. **场景隔离**：`python3 scripts/build.py --check` 零漂移；`python3 scripts/build.py --target standalone` 后再 `--target standalone --check` 通过；`grep -rl 'worktree-open' seats/orca` 无输出；`grep -rliE '\borca\b' seats/standalone` 无输出。
3. **共享区纯净**：`grep -rliE '\borca\b' src/skills src/harness` 无输出；`src/skills/orchestrating-plans/` 下不再有 `worktree-open`、`worktree-close`、`references/worktrees.md`。
4. **红线重扫**：`grep -rlE 'worktree|Worktree' seats/orca --exclude-dir=coordinator` 与 `grep -rlE 'EnterWorktree|WorktreeCreate|using-git-worktrees|\.worktrees' src seats` 均无输出。
5. **Orca 真机（业主本机，任一已登记仓）**：统筹官接一个试做需求，问询第 2 项只报名字；选 2 后 `orca worktree ps` 列出名为需求夹名的 worktree、父级为仓库主检出，`requirement-track -C <其路径> init <需求夹名>` 成功且主目录无该夹；收尾 `worktree rm --worktree path:<路径> --delete-branch --json` 后侧栏消失、已合并分支消失。
6. **拒绝路径**：有未提交改动不加 `--force` → Orca 拒绝、目录与改动仍在；未合并分支 `--delete-branch` → 分支保留且结果如实报出。
7. **README 守卫**：`python3 -m unittest discover -s tests -p "test_readme.py" -v` 全过。

## 定稿核对单

### 1. 走查

| 角色 | 正常 | 失败 / 极端 | 结论 |
| --- | --- | --- | --- |
| 业主（Orca 环境，git 仓） | 被问三选一 → Orca 建 → 建档 → … → 收尾 `worktree rm` | create / rm 被拒 → 原文转告；选 3 给了别仓 worktree → 用前先对 `repoId`；改名不回改 Orca 名字 | 有答案 |
| 业主（`standalone` 包，git 仓） | 被问三选一 → git 脚本建（上轮流程） | 脚本非零 → 转告重试 | 有答案（上轮已交付） |
| 业主（Orca 包但仓未登记 / 非 git 仓） | 不问，照旧在主目录做，并告知原因 | — | 有答案 |
| 升级时还有旧引擎在途 worktree 的用户 | 用 git 原生命令手工收尾一次（本机现无） | — | 有答案 |
| 统筹官 | 按本包的 `worktrees.md` 建 → 所有脚本带 `-C <worktree>` → 收尾按同一文件删 | 丢上下文 → Orca 按 `worktree list` 名字找回 / standalone 按 `req/` 前缀找回；并行两个需求 → 两个 worktree | 有答案 |
| 其他 8 个岗位 | 照简报里的绝对路径干活 | — | 有答案（岗位包不改） |
| 维护者 | 在场景地盘写专属规则，`build.py --target` 组装 | 双源 → 构建失败；未知场景 → 构建失败 | 有答案 |
| 已安装用户 | 更新后技能自动生效，Orca 建的 worktree 侧栏可见 | — | 有答案 |

### 2. 对照

- 目标 1 → 方案 3、5、契约、验收 5、6；目标 2、3 → 方案 2、6、验收 5；目标 4 → 方案 5、6、验收 6；目标 5 → 方案 6、7、9、契约「构建」、验收 2、3；目标 6 → 方案 8、10、验收 3、4；目标 7 → 验收 1、7。
- 非目标逐条核对：正文无改 Orca 约定、起 agent、standalone 安装器、迁章程、改卡片 schema、改 8 个岗位包、改安装器、非 git 隔离、第三方依赖。
- 反目标逐条核对：1 ↔ 方案 1、2、6；2 ↔ 方案 4、5 与 `--force` 规则；3 ↔ 方案 7「只新增」+ 方案 6「git 脚本迁出共享区」+ 验收 2、3；4 ↔ 方案 8 + 验收 4；5 ↔ 验收 1；6 ↔ 沿用的 `-C` 约定；7 ↔ 非目标「章程不改」。

### 3. 边界

| 功能项 | 输入 | 必填 / 缺省 | 非法处理 |
| --- | --- | --- | --- |
| `worktree create` | `--repo path:<仓库根>`、`--name <需求夹名>`、`--parent-worktree path:<仓库根>` | 三者必填；基线与分支用 Orca 缺省 | 非零 → 原文转告，换名重试 |
| `worktree rm` | `--worktree path:<目录>` | 必填；`--delete-branch` 收尾时给 | 被拒 → 原文转告；`--force` 仅业主说丢弃 |
| `worktree list` | 无参 | — | 失败 → 视为不在 Orca 环境 |
| `build.py --target` | 场景名（`orca` / `standalone`） | 选填，缺省 `orca` | 未知场景 / 双源 → 构建失败 |
| 场景地盘文件 | `src/scenarios/<场景>/skills/<技能>/…` | — | 与共享区同路径 → 构建失败 |
| 需求夹名 | `YYYY-MM-DD_需求名` | 必填 | 沿用 `init` 校验 |
