# AGENTS.md — Mortise 仓库维护规范

面向维护本仓的代理与人类。核心一句话：**只改 `src/`，绝不手改生成物。**

## 唯一真源与生成物

- **`src/` 是唯一手工维护区**：角色注册表（`src/roles.json`）、技能模块（`src/skills/`，含统筹官的看板技能 `viewing-ledger-board` 及其 `board/` 服务）、开场技能模板（`src/harness/using-mortise.md.tmpl`）。
- **生成物绝不手改**：`seats/orca/<id>/`（每岗位一个岗位包，里面是 `.agents/skills/` 技能）全部由构建器输出，手工改动会在下一次 `build --check` 中报漂移、缺失或多余文件。
- **Bot 的章程不由本仓生成模板文件**：它是建 Bot 时填的负责内容，真源在 `src/bot-charters.json`，README 表格与之一致由测试守护；`scripts/install.py` 经 Orca 出卡时自动填入。安装入口是 README「在 Orca 里安装」里的提示词，其要素由 `tests/test_readme.py` 锚点守护——改提示词先改锚点。更新入口是 `scripts/update.py`，其 README 要素同由 `tests/test_readme.py` 锚点守护。
- **旧插件外壳不得回来**：`roles/`、`.claude-plugin/`、`.agents/plugins/` 与 `src/project.json` 是已删除的插件外壳，任何改动都不得把它们带回来。
- **增删角色只走 `src/roles.json`**：加一段角色声明（或删一段），其余全由构建器处理；被删岗位的包会在下一次构建时随 `seats/` 整体换掉，不残留。
- **场景专属规则只进 `src/scenarios/<场景>/`**：构建按 `--target` 组装进对应场景产物（别的场景的文件一个不进；与共享区同路径或占用生成路径的双源文件报错）。

## 修改与验证流程

1. 改 `src/` 下的对应文件。
2. 重建：`python3 scripts/build.py`（先校验 schema 与被引用技能，再临时目录渲染、原子替换 `seats/`，旧岗位不残留）。
3. 一键验证：`bash tests/run-all.sh` —— 依次跑 `scripts/build.py --check`（零漂移）、全部 Python 测试（单测 + 集成测试）、编排脚本 Bash 套件；任何一步失败立即非零退出，全绿以 0 退出。
4. 提交前确认 `python3 scripts/build.py --check` 仍为零漂移（改了 `src/` 忘了重建时它会抓住你）。

集成测试（`tests/test_isolation_and_harnesses.py`）核验的是真实构建产物，需要 `seats/` 在位；改完 `src/` 先构建再跑测试。

## 禁止事项

- 不手改 `seats/**`（见上）。
- 旧插件外壳 `roles/`、`.claude-plugin/`、`.agents/plugins/`、`src/project.json` 不得回来（见上）。
- 不修改本仓以外的任何文件。安装器对 Orca 的改动全部经 `orca` CLI，不直接写 `~/.orca/`。更新器只在本仓检出内执行 `git fetch` 与 `git pull --ff-only`，失败即停并把 git 输出贴给用户。

## 七条内容红线

`src/` 与生成的 `seats/` 全树受七条自动化扫描守护的红线约束，违规测试直接红：

1. 零外部文档平台残留（外部协同办公平台的 CLI 名称、中文品牌名、文档载体技能名与旧记账脚本名一律不得出现）。
2. 零上级会话干预词（宿主专有的委派/等待/截断机制词汇及对应中文短语一律不得出现）。
3. 零模型档位路由（不得按模型强弱分档写提示词或路由规则）。
4. worktree 只归统筹官：建、删、检出 worktree 的规则与命令只出现在统筹官岗位包；其余 8 个岗位包不提 worktree；任何岗位都不得出现宿主专有的 worktree 工具词或隐藏目录 `.worktrees`。
5. 零浏览器可视化伴侣服务（不内嵌任何本地网页伴侣服务）。
6. 零跨角色上行引用（除统筹官外的 8 个岗位包不得提及统筹官岗位名、其专属技能名或其台账路径）。
7. 零插件时代指路词（不得出现旧版按插件定位路径与插件归属的措辞；技能文档指路随附脚本统一用 `<本技能目录>` / `<X 技能目录>` 占位写法）。

**词表的唯一权威定义在测试里（逐字扫描）**——第 1–6 条在 `tests/test_isolation_and_harnesses.py` 的 `REDLINE_GROUPS`（第 4 条为两层：R4 全树禁宿主 worktree 工具词，R4b 仅约束除统筹官外的 8 个岗位包），第 7 条在 `tests/test_skill_wording.py` 的 `LEGACY_WORDS`；本文件只描述类别，不罗列禁词原文。新增禁词先改测试词表，再清理内容。

另有一条调用纪律：技能文档中调用随附脚本必须显式带解释器前缀（`bash <脚本>` / `python3 <脚本>`），严禁依赖文件可执行位（打包/解压会剥掉）。

## 测试卫生

`scripts/build.py --check` 仅比对生成物域（`seats/`），不会被本地单独跑 `python3 -m unittest` 产生的 `tests/__pycache__` 误锁；`tests/run-all.sh` 默认设 `PYTHONDONTWRITEBYTECODE=1` 保持工作区整洁。

## 目录速览

```text
mortise/
├── README.md / AGENTS.md / LICENSE     # 手写文档与许可证
├── scripts/build.py                    # 声明式构建器（--check 校验零漂移）
├── scripts/install.py                  # 一键安装器（构建→登记→出卡→汇总）
├── scripts/update.py                   # 更新器（fetch → ff-only pull → 调安装器 → 比对基线 → 报告）
├── .install-state.json                 # [运行时] 安装基线（git 忽略）
├── src/                                # [唯一真源] roles.json + bot-charters.json + skills/ + harness/
├── src/scenarios/<场景>/          # [唯一真源·按场景] 场景专属规则（build --target 组装）
├── seats/orca/<id>/                    # [生成] 9 个 Orca 岗位包（只有 .agents/skills/）
├── seats/orca/manifest.json            # [生成] 岗位清单（安装器的数据输入）
└── tests/                              # Python 套件 + 编排脚本 Bash 套件 + run-all.sh
```
