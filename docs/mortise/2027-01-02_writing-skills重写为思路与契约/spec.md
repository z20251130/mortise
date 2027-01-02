# writing-skills 重写为思路与契约 — 短篇设计规格

基准 `1330992`。需求 20270102035609。开发排在精简二轮（需求 20270102031237「一条规则只写一处」）之前：二轮在本文合入后的「内容契约」节追加一条立规句，本文的锚点只锁句子在场、不锁条数。

## 意图与缘由

业主原话：「写skill能力需要优化，写skill需要满足以下条件：用最简短的语言写出需要的效果；写的skill如果用户没有特别要求，skill内容应该是沉淀下来思路、契约，而不是具体的场景」「这个skill不只用于研发，要适用于所有场景」。现行 `src/skills/writing-skills/` 是一套研发向的 TDD 规程：SKILL.md 388 行 22 节，参考文档 2010 行，约 3/4 是 PDF/BigQuery/DOCX 场景示例与压力测试叙事，正文和参考里各带「借口表」「危险信号」模板。技能编写师照它写出来的，正是要去掉的那种技能。梳理尺子同前两轮：每句经得起「不写模型就不知道吗」，改写后的句子不比原句长。

## 目标

1. `src/skills/writing-skills/SKILL.md` 整篇换成「改后文案」1；参考文档按「改后文案」2 处置。
2. `src/roles.json` 技能编写师 description、positioning 换成「改后文案」3；`README.md` 职责表该行随 description 同步。
3. 测试锚随改；重建 seats 后 `build.py --check` 零漂移、`run-all.sh` 全绿。

## 非目标

- 其余 17 个技能的存量文本不动，含改后仍余 14 份文件的「危险信号」节——归后续精简轮次。
- 不碰精简二轮范围；「一条规则只写一处」立规句由二轮加。
- `references/flowcharts.md`、`references/graphviz-conventions.dot` 不动；技能编写师 boundaries 三条、skills 三个、`README.md` 负责内容表不动。
- 参考文档改后行数不锁，由技能编写师成文时定。
- 不 git commit，改动留在工作目录。

## 反目标

即使测试全绿，出现以下任一仍视为失败：

1. 新文案触发守卫：`tests/_shared.py` 净化红线（整词「模型」等）、拓扑词、R4b、R6。
2. 包内留有 TDD 术语（RED/GREEN/REFACTOR/TDD）、「压力」场景叙事、标题含「借口」「危险信号」的节——契约第二条提到这两个词不算。
3. 删掉的文件在 `src/` 任何地方仍被引用。
4. 手改 `seats/**`。

## 方案

- **采用以契约为骨架重写整包**：SKILL.md 44 行自包含；参考只留通用「怎么试」「怎么被找到」（流程图两份不动）。
- **否决「只在顶部加一节契约」**：388 行 TDD 规程与场景示例原样留着，契约被正文自己推翻。
- **否决「写进章程 boundaries、技能不动」**：技能编写师干活时读的是技能，红线管不住写法。
- **「内容契约」不单列「本来就会的不写」**：是否该写无法靠预设猜测，后文「先看没它时会怎样」第 2 步（「没出问题 → 停手，不写」）已给出可操作的停手标准，一条规则只写一处。
- **「模型」三处换词，守卫不动**（设计判断）：草稿 3 处「模型」撞净化红线，换成省略主语的更短句，意思不变。否决「放宽守卫」：改的是全部技能包与编排技能文件（38 份）的扫描口径，精简二轮的反目标也押在这条守卫上。
- **`anthropic-best-practices.md` 整删**：其核心原则（简洁、命名、description、渐进披露）已涵盖于新 SKILL.md 与 `discovery.md`，包内无文件链入。否决「只留两节」：删净示例后与正文和 `discovery.md` 重复，且沦为无链入的孤儿短文。

## 改后文案

**1. `src/skills/writing-skills/SKILL.md` 全文**（44 行；description 节、「先看没它时会怎样」第 1 步、表格表头三行按详细设计 1 换词，余逐字）：

```markdown
---
name: writing-skills
description: 何时使用：创建或修改 skill 时
---

# 编写 skill

## 内容契约

skill 是沉淀下来的思路与契约，不是操作手册。

- 用最简短的语言写约束与产出的形状。
- 场景、示例、反例、借口表、危险信号清单，任务明确要求才写；要求了只写要求的那一种。

## description

以「何时使用：」开头，写触发条件与症状。不概括工作流——读到概括就会照着概括走，不读本体。

## 先看没它时会怎样，再写

该不该成 skill：一次性方案、他处已有文档的标准做法、项目专属约定、能用校验自动化的机械约束——不成 skill。

1. 不带指引做一件会出问题的真实任务，看哪里不对。
2. 没出问题 → 停手，不写。
3. 写针对那个问题的最小指引，带着它再做一遍，直到达到需要的效果。

任务是检验用的脚手架，不进 skill。每个 skill 单独试，不批量。任务怎么选、措辞怎么试，见 [references/testing-skills.md](references/testing-skills.md)。

## 形式匹配问题类型

| 问题 | 用 | 不用 |
|---|---|---|
| 道理懂，有压力时照样违反 | 一句禁令 | 软性建议（「不妨……」） |
| 照做了，但产出形状不对 | 正面配方：产出由哪些部分组成、什么顺序 | 禁令清单（「不要复述……」） |
| 漏掉必需元素 | 模板里设必填槽位 | 模板旁的散文提醒 |
| 行为本应取决于某条件 | 以可观察条件为键的条件式 | 无条件规则 + 例外条款 |

不加细微例外条款；某部分必须豁免，就重构规则让它够不到那部分。

## 结构

- `name` 只用字母、数字、连字符；frontmatter 必填 `name`、`description`（合计 ≤1024 字符）。
- SKILL.md 自包含，只有两类内容另起文件：≥100 行的参考资料、可复用的脚本。随附脚本在正文里经解释器调用（`bash scripts/x.sh`），不裸写路径。
- description 与命名细则见 [references/discovery.md](references/discovery.md)；流程图见 [references/flowcharts.md](references/flowcharts.md)。
```

**2. 参考文档处置**（`src/skills/writing-skills/references/`）：

| 文件 | 现行 | 处置 |
|---|---|---|
| `anthropic-best-practices.md` | 1137 | 删 |
| `testing-skills.md` | 375 | 改写成通用「怎么试」：选真实任务、有无指引对比、重复几次看稳不稳；去 TDD 术语与压力场景叙事 |
| `discovery.md` | 200 | 留 description / 命名 / 体量规则；8 节模板换最小骨架 |
| `bulletproofing.md` | 79 | 删 |
| `persuasion-principles.md` | 187 | 删 |
| `flowcharts.md`、`graphviz-conventions.dot` | 32、171 | 不动 |

**3. `src/roles.json` 技能编写师两句**（positioning 进章程模板，随构建进 seats）：

- description：`编写或重构 SKILL.md：先看无指引时模型怎么做，没问题不写；只用最简短的语言沉淀思路与契约，场景与示例按任务要求才写。`
- positioning：`只做技能文档：先看无指引时模型怎么做，没问题就停手；按问题类型选配方、模板或禁令，用最简短的语言把思路与契约写成 SKILL.md，场景与示例按要求才写。`

## 详细设计

1. SKILL.md 三处换词（设计判断，为过净化红线；改后每句不比改前长）：

| 改前 | 改后 |
|---|---|
| ……读到概括的模型会照着概括走，不读本体。 | ……读到概括就会照着概括走，不读本体。 |
| 不带指引，让模型做一件会出问题的真实任务，看它哪里不对。 | 不带指引做一件会出问题的真实任务，看哪里不对。 |
| \| 模型的问题 \| 用 \| 不用 \| | \| 问题 \| 用 \| 不用 \| |

2. `src/roles.json` 两句逐字如「改后文案」3；`README.md` 职责表技能编写师行换成新 description。两句里的「模型」不在守卫范围（守卫只扫九个技能包与编排技能的文件），不动。
3. `anthropic-best-practices.md` 删文件（`discovery.md` 不加指向它的链接）。
4. `testing-skills.md`：去掉对 `persuasion-principles.md` 的引用与「危险信号——STOP」节。
5. `bulletproofing.md`、`persuasion-principles.md` 删文件。
6. 测试锚见「测试锚点连带」。
7. `python3 scripts/build.py` 重建 seats。

## 测试锚点连带

| 锚 | 现状 | 改后 |
|---|---|---|
| `tests/test_specialist_skills.py:51-78` `EXPECTED_FILES`（writing-skills 条目 `:65-72`） | 列 8 个文件 | 去掉 `anthropic-best-practices.md`、`bulletproofing.md`、`persuasion-principles.md` |
| `:301-329` `test_writing_skills_excludes_render_graphs_and_claude_md_testing` | 锁四类型、RED/GREEN/REFACTOR、testing-skills.md 的「临时子会话」「无指引对照」「压力」、render-graphs / CLAUDE_MD_TESTING 物理不存在、`../using-` 死链 | 测试名与 docstring 如实改；锁「内容契约」两条与「先看没它时会怎样」在正文（锁句子在场，不锁条数）；包内无标题含「借口」「危险信号」；render-graphs、CLAUDE_MD_TESTING、`../using-` 三条断言保留；删去随重写消失的断言 |
| `:138-142`（`test_frontmatter_and_universal_zero_topology_for_specialist_skills`） | 五红线净化 + 拓扑词，扫全部 EXPECTED_FILES | 不改；新文案须过 |
| `tests/test_readme.py`、`tests/test_skill_wording.py` | README 职责列 == description；占位路径、解释器前缀、插件词 | 不改 |

## 约束

改动面：`src/skills/writing-skills/`（SKILL.md、参考文档处置如「改后文案」2）、`src/roles.json` 两句、`README.md` 一行、`tests/test_specialist_skills.py` 两处；`seats/**` 由构建重建；此外零改动。新文案不含守卫禁词；frontmatter 不变。

## 留给构建者的部分

两份改写参考（`testing-skills.md`、`discovery.md`）的成文措辞与行数；`discovery.md` 最小骨架的节名。

## 验收判据

1. `python3 scripts/build.py && python3 scripts/build.py --check` 退出 0；`bash tests/run-all.sh` 退出 0、含 `ALL GREEN`。
2. SKILL.md 与「改后文案」1 逐字相等（44 行）。
3. 包内文件恰为 `SKILL.md`、`references/{discovery,flowcharts,testing-skills}.md`、`references/graphviz-conventions.dot`；`flowcharts.md` 与 `graphviz-conventions.dot` `git diff` 为空；`rg -n 'anthropic-best-practices|bulletproofing|persuasion-principles' src/` 无命中。
4. `rg -n '模型' src/skills/writing-skills` 无命中；`rg -n -w 'RED|GREEN|REFACTOR|TDD' src/skills/writing-skills` 无命中；`rg -n '压力' src/skills/writing-skills/references` 无命中；`rg -n '借口|危险信号' src/skills/writing-skills` 恰 1 处。
5. `src/roles.json` 技能编写师 description、positioning 与「改后文案」3 逐字相等；`README.md` 职责表该行与 description 相等。
6. `git diff --stat` 文件清单恰为约束所列。

## 定稿核对单

- 走查：技能编写师读 SKILL.md → 写一个 skill（契约两条、先看没它时会怎样、按问题类型选形式）；读 testing-skills.md 试它；读 discovery.md 起名与 description → 过 frontmatter 守卫。没答案的岔路：无。删文件后锚点未改 → `:138-142` 读不到文件红；新文案带禁词 → 守卫红；手改 seats → `--check` 红。
- 对照：目标 1 ↔ 改后文案 1、2 ↔ 详细设计 1、3–5 ↔ 验收 2–4；目标 2 ↔ 改后文案 3 ↔ 详细设计 2 ↔ 验收 5；目标 3 ↔ 详细设计 6、7 ↔ 测试锚点连带 ↔ 验收 1、6。非目标各项未换说法进正文；反目标 1 与详细设计 1 互为表里，反目标 3 与详细设计 3、5 互为表里。
- 边界：SKILL.md 44 行逐字，3 处换词等长或更短；roles.json 两句逐字；改写参考行数不锁；锚点 1 处改、1 处清单改。
