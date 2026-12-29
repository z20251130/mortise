# skill 编写最佳实践

> 了解如何编写能让代理成功发现和使用的有效 skill。

好的 skill 简洁、结构良好，并经真实使用测试过。本指南提供实用的编写决策，帮你写出代理能有效发现和使用的 skill。

skill 工作原理的概念背景见 [skill 概览](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)。

## 核心原则

### 简洁是关键

[上下文窗口](https://platform.claude.com/docs/en/build-with-claude/context-windows)是公共资源。你的 skill 与代理需要知道的其他一切共享上下文窗口，包括：

* system prompt
* 对话历史
* 其他 skill 的元数据
* 你的实际请求

skill 里的每个 token 并不都有即时成本。启动时，只有所有 skill 的元数据（name 与 description）被预加载。代理只在 skill 变得相关时才读 SKILL.md，并只在需要时读其他文件。不过，SKILL.md 保持简洁仍然重要：一旦代理加载了它，每个 token 都在与对话历史和其他上下文竞争。

**默认假设**：代理已经非常聪明

只添加代理还不具备的上下文。对每条信息发起挑战：

* 「代理真的需要这个解释吗？」
* 「我可以假定代理知道这个吗？」
* 「这段内容配得上它的 token 成本吗？」

**好示例：简洁**（约 50 token）：

````markdown  theme={null}
## Extract PDF text

Use pdfplumber for text extraction:

```python
import pdfplumber

with pdfplumber.open("file.pdf") as pdf:
    text = pdf.pages[0].extract_text()
```
````

**坏示例：过于啰嗦**（约 150 token）：

```markdown  theme={null}
## Extract PDF text

PDF (Portable Document Format) files are a common file format that contains
text, images, and other content. To extract text from a PDF, you'll need to
use a library. There are many libraries available for PDF processing, but we
recommend pdfplumber because it's easy to use and handles most cases well.
First, you'll need to install it using pip. Then you can use the code below...
```

简洁版假定代理知道 PDF 是什么、库是怎么回事。

### 设定合适的自由度

让具体程度与任务的脆弱性和可变性相匹配。

**高自由度**（文本指令）：

适用时机：

* 多种做法都有效
* 决策取决于上下文
* 由启发式方法指引方向

示例：

```markdown  theme={null}
## Code review process

1. Analyze the code structure and organization
2. Check for potential bugs or edge cases
3. Suggest improvements for readability and maintainability
4. Verify adherence to project conventions
```

**中等自由度**（伪代码或带参数的脚本）：

适用时机：

* 存在偏好的模式
* 允许一定变化
* 配置会影响行为

示例：

````markdown  theme={null}
## Generate report

Use this template and customize as needed:

```python
def generate_report(data, format="markdown", include_charts=True):
    # Process data
    # Generate output in specified format
    # Optionally include visualizations
```
````

**低自由度**（具体脚本，参数很少或没有）：

适用时机：

* 操作脆弱且易出错
* 一致性至关重要
* 必须遵循特定顺序

示例：

````markdown  theme={null}
## Database migration

Run exactly this script:

```bash
python scripts/migrate.py --verify --backup
```

Do not modify the command or add additional flags.
````

**类比**：把代理想成一个探路的机器人：

* **两侧都是悬崖的窄桥**：只有一条安全的前进路径。提供具体的护栏和精确的指令（低自由度）。示例：必须按精确顺序执行的数据库迁移。
* **没有危险的开阔原野**：许多路径都能成功。给出大方向，相信代理会找到最佳路线（高自由度）。示例：代码审查——上下文决定最佳做法。

### 在全部目标环境上测试

skill 相当于给代理的增补，效果取决于执行它的代理与运行环境。用你计划使用它的每一种目标环境测试你的 skill：指引在这些环境上是否都提供了足够的细节、是否清晰高效、是否避免了过度解释？对一种环境完美有效的内容，在另一种上可能需要更多细节。计划跨多种环境使用 skill 时，就以对所有环境都好用的指引为目标。

## skill 结构

<Note>
  **YAML frontmatter**：SKILL.md 的 frontmatter 需要两个字段：

  * `name` - skill 的人类可读名称（最长 64 个字符）
  * `description` - 一行描述，说明 skill 做什么、何时使用（最长 1024 个字符）

  完整的 skill 结构细节见 [skill 概览](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#skill-structure)。
</Note>

### 命名惯例

使用一致的命名模式，让 skill 更容易被引用和讨论。我们建议 skill 名用**动名词形式**（动词 + -ing），因为它清楚描述 skill 提供的活动或能力。

**好的命名示例（动名词形式）**：

* "Processing PDFs"
* "Analyzing spreadsheets"
* "Managing databases"
* "Testing code"
* "Writing documentation"

**可接受的替代**：

* 名词短语："PDF Processing"、"Spreadsheet Analysis"
* 动作导向："Process PDFs"、"Analyze Spreadsheets"

**避免**：

* 含糊的名字："Helper"、"Utils"、"Tools"
* 过于宽泛："Documents"、"Data"、"Files"
* skill 集合内部模式不一致

一致的命名让这些事更容易：

* 在文档和对话中引用 skill
* 一眼看出 skill 是干什么的
* 组织和搜索多个 skill
* 维护专业、连贯的 skill 库

### 编写有效的 description

`description` 字段让 skill 可被发现，应同时包含 skill 做什么和何时使用。

<Warning>
  **永远用第三人称写**。description 会被注入 system prompt，人称不一致会导致发现问题。

  * **好：**「处理 Excel 文件并生成报告」
  * **避免：**「我可以帮你处理 Excel 文件」
  * **避免：**「你可以用这个来处理 Excel 文件」
</Warning>

**写得具体，并包含关键词**。既要写 skill 做什么，也要写何时使用的具体触发条件/情境。

每个 skill 恰好有一个 description 字段。description 对 skill 选择至关重要：代理靠它从潜在可用的 100 多个 skill 中挑出合适的一个。你的 description 必须提供足够细节，让代理知道何时选这个 skill，而 SKILL.md 的其余部分提供实现细节。

有效示例：

**PDF 处理 skill：**

```yaml  theme={null}
description: Extract text and tables from PDF files, fill forms, merge documents. Use when working with PDF files or when the user mentions PDFs, forms, or document extraction.
```

**Excel 分析 skill：**

```yaml  theme={null}
description: Analyze Excel spreadsheets, create pivot tables, generate charts. Use when analyzing Excel files, spreadsheets, tabular data, or .xlsx files.
```

**Git 提交助手 skill：**

```yaml  theme={null}
description: Generate descriptive commit messages by analyzing git diffs. Use when the user asks for help writing commit messages or reviewing staged changes.
```

避免这样的含糊 description：

```yaml  theme={null}
description: Helps with documents
```

```yaml  theme={null}
description: Processes data
```

```yaml  theme={null}
description: Does stuff with files
```

### 渐进式披露模式

SKILL.md 充当概览，按需把代理指向详细材料，就像入职指南里的目录。渐进式披露的工作原理，见概览中的 [skill 的工作方式](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#how-skills-work)。

**实操指引**：

* SKILL.md 正文保持在 500 行以内以获得最佳效果
* 接近这个上限时，把内容拆分到单独的文件
* 用下面的模式有效组织指令、代码与资源

#### 可视化概览：从简单到复杂

基本的 skill 只从一个包含元数据和指令的 SKILL.md 文件开始：

<img src="https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-simple-file.png?fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=87782ff239b297d9a9e8e1b72ed72db9" alt="Simple SKILL.md file showing YAML frontmatter and markdown body" data-og-width="2048" width="2048" data-og-height="1153" height="1153" data-path="images/agent-skills-simple-file.png" data-optimize="true" data-opv="3" srcset="https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-simple-file.png?w=280&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=c61cc33b6f5855809907f7fda94cd80e 280w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-simple-file.png?w=560&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=90d2c0c1c76b36e8d485f49e0810dbfd 560w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-simple-file.png?w=840&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=ad17d231ac7b0bea7e5b4d58fb4aeabb 840w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-simple-file.png?w=1100&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=f5d0a7a3c668435bb0aee9a3a8f8c329 1100w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-simple-file.png?w=1650&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=0e927c1af9de5799cfe557d12249f6e6 1650w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-simple-file.png?w=2500&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=46bbb1a51dd4c8202a470ac8c80a893d 2500w" />

skill 长大后，你可以打包额外内容，代理只在需要时才加载：

<img src="https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-bundling-content.png?fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=a5e0aa41e3d53985a7e3e43668a33ea3" alt="Bundling additional reference files like reference.md and forms.md." data-og-width="2048" width="2048" data-og-height="1327" height="1327" data-path="images/agent-skills-bundling-content.png" data-optimize="true" data-opv="3" srcset="https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-bundling-content.png?w=280&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=f8a0e73783e99b4a643d79eac86b70a2 280w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-bundling-content.png?w=560&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=dc510a2a9d3f14359416b706f067904a 560w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-bundling-content.png?w=840&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=82cd6286c966303f7dd914c28170e385 840w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-bundling-content.png?w=1100&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=56f3be36c77e4fe4b523df209a6824c6 1100w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-bundling-content.png?w=1650&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=d22b5161b2075656417d56f41a74f3dd 1650w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-bundling-content.png?w=2500&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=3dd4bdd6850ffcc96c6c45fcb0acd6eb 2500w" />

完整的 skill 目录结构可能长这样：

```
pdf/
├── SKILL.md              # Main instructions (loaded when triggered)
├── FORMS.md              # Form-filling guide (loaded as needed)
├── reference.md          # API reference (loaded as needed)
├── examples.md           # Usage examples (loaded as needed)
└── scripts/
    ├── analyze_form.py   # Utility script (executed, not loaded)
    ├── fill_form.py      # Form filling script
    └── validate.py       # Validation script
```

#### 模式 1：高层指南加引用

````markdown  theme={null}
---
name: PDF Processing
description: Extracts text and tables from PDF files, fills forms, and merges documents. Use when working with PDF files or when the user mentions PDFs, forms, or document extraction.
---

# PDF Processing

## Quick start

Extract text with pdfplumber:
```python
import pdfplumber
with pdfplumber.open("file.pdf") as pdf:
    text = pdf.pages[0].extract_text()
```

## Advanced features

**Form filling**: See [FORMS.md](FORMS.md) for complete guide
**API reference**: See [REFERENCE.md](REFERENCE.md) for all methods
**Examples**: See [EXAMPLES.md](EXAMPLES.md) for common patterns
````

代理只在需要时才加载 FORMS.md、REFERENCE.md 或 EXAMPLES.md。

#### 模式 2：按领域组织

有多个领域的 skill，按领域组织内容，避免加载无关上下文。用户问销售指标时，代理只需要读销售相关的 schema，而不是财务或市场数据。这样 token 用量低、上下文聚焦。

```
bigquery-skill/
├── SKILL.md (overview and navigation)
└── reference/
    ├── finance.md (revenue, billing metrics)
    ├── sales.md (opportunities, pipeline)
    ├── product.md (API usage, features)
    └── marketing.md (campaigns, attribution)
```

````markdown SKILL.md theme={null}
# BigQuery Data Analysis

## Available datasets

**Finance**: Revenue, ARR, billing → See [reference/finance.md](reference/finance.md)
**Sales**: Opportunities, pipeline, accounts → See [reference/sales.md](reference/sales.md)
**Product**: API usage, features, adoption → See [reference/product.md](reference/product.md)
**Marketing**: Campaigns, attribution, email → See [reference/marketing.md](reference/marketing.md)

## Quick search

Find specific metrics using grep:

```bash
grep -i "revenue" reference/finance.md
grep -i "pipeline" reference/sales.md
grep -i "api usage" reference/product.md
```
````

#### 模式 3：条件式细节

展示基础内容，链接到高级内容：

```markdown  theme={null}
# DOCX Processing

## Creating documents

Use docx-js for new documents. See [DOCX-JS.md](DOCX-JS.md).

## Editing documents

For simple edits, modify the XML directly.

**For tracked changes**: See [REDLINING.md](REDLINING.md)
**For OOXML details**: See [OOXML.md](OOXML.md)
```

代理只在用户需要那些特性时才读 REDLINING.md 或 OOXML.md。

### 避免深层嵌套引用

当文件又被引用文件引用时，代理可能只部分读取文件。遇到嵌套引用时，代理可能用 `head -100` 这类命令预览内容而不是读整个文件，导致信息不完整。

**引用保持在 SKILL.md 下一层以内**。所有参考文件都应从 SKILL.md 直接链接，确保代理在需要时读到完整文件。

**坏示例：太深**：

```markdown  theme={null}
# SKILL.md
See [advanced.md](advanced.md)...

# advanced.md
See [details.md](details.md)...

# details.md
Here's the actual information...
```

**好示例：只深一层**：

```markdown  theme={null}
# SKILL.md

**Basic usage**: [instructions in SKILL.md]
**Advanced features**: See [advanced.md](advanced.md)
**API reference**: See [reference.md](reference.md)
**Examples**: See [examples.md](examples.md)
```

### 用目录组织较长的参考文件

超过 100 行的参考文件，在顶部放一个目录。这样即使代理以部分读取的方式预览，也能看到可用信息的全部范围。

**示例**：

```markdown  theme={null}
# API Reference

## Contents
- Authentication and setup
- Core methods (create, read, update, delete)
- Advanced features (batch operations, webhooks)
- Error handling patterns
- Code examples

## Authentication and setup
...

## Core methods
...
```

然后代理可以按需读完整文件或跳到特定小节。

这套基于文件系统的架构如何实现渐进式披露，详见下面进阶部分的 [运行时环境](#runtime-environment) 一节。

## 工作流与反馈循环

### 对复杂任务使用工作流

把复杂操作拆成清晰的顺序步骤。对特别复杂的工作流，提供一个核对清单，代理可以复制进自己的回应并随进展逐项勾掉。

**示例 1：研究综合工作流**（用于不带代码的 skill）：

````markdown  theme={null}
## Research synthesis workflow

Copy this checklist and track your progress:

```
Research Progress:
- [ ] Step 1: Read all source documents
- [ ] Step 2: Identify key themes
- [ ] Step 3: Cross-reference claims
- [ ] Step 4: Create structured summary
- [ ] Step 5: Verify citations
```

**Step 1: Read all source documents**

Review each document in the `sources/` directory. Note the main arguments and supporting evidence.

**Step 2: Identify key themes**

Look for patterns across sources. What themes appear repeatedly? Where do sources agree or disagree?

**Step 3: Cross-reference claims**

For each major claim, verify it appears in the source material. Note which source supports each point.

**Step 4: Create structured summary**

Organize findings by theme. Include:
- Main claim
- Supporting evidence from sources
- Conflicting viewpoints (if any)

**Step 5: Verify citations**

Check that every claim references the correct source document. If citations are incomplete, return to Step 3.
````

这个示例展示工作流如何应用于不需要代码的分析任务。核对清单模式适用于任何复杂的多步流程。

**示例 2：PDF 表单填写工作流**（用于带代码的 skill）：

````markdown  theme={null}
## PDF form filling workflow

Copy this checklist and check off items as you complete them:

```
Task Progress:
- [ ] Step 1: Analyze the form (run analyze_form.py)
- [ ] Step 2: Create field mapping (edit fields.json)
- [ ] Step 3: Validate mapping (run validate_fields.py)
- [ ] Step 4: Fill the form (run fill_form.py)
- [ ] Step 5: Verify output (run verify_output.py)
```

**Step 1: Analyze the form**

Run: `python scripts/analyze_form.py input.pdf`

This extracts form fields and their locations, saving to `fields.json`.

**Step 2: Create field mapping**

Edit `fields.json` to add values for each field.

**Step 3: Validate mapping**

Run: `python scripts/validate_fields.py fields.json`

Fix any validation errors before continuing.

**Step 4: Fill the form**

Run: `python scripts/fill_form.py input.pdf fields.json output.pdf`

**Step 5: Verify output**

Run: `python scripts/verify_output.py output.pdf`

If verification fails, return to Step 2.
````

清晰的步骤防止代理跳过关键校验。核对清单帮你和代理一起跟踪多步工作流的进展。

### 实现反馈循环

**常见模式**：跑验证器 → 修错误 → 重复

这个模式极大提升输出质量。

**示例 1：风格指南合规**（用于不带代码的 skill）：

```markdown  theme={null}
## Content review process

1. Draft your content following the guidelines in STYLE_GUIDE.md
2. Review against the checklist:
   - Check terminology consistency
   - Verify examples follow the standard format
   - Confirm all required sections are present
3. If issues found:
   - Note each issue with specific section reference
   - Revise the content
   - Review the checklist again
4. Only proceed when all requirements are met
5. Finalize and save the document
```

这展示的是用参考文档代替脚本的校验循环模式。「验证器」是 STYLE\_GUIDE.md，代理通过阅读和比对来执行检查。

**示例 2：文档编辑流程**（用于带代码的 skill）：

```markdown  theme={null}
## Document editing process

1. Make your edits to `word/document.xml`
2. **Validate immediately**: `python ooxml/scripts/validate.py unpacked_dir/`
3. If validation fails:
   - Review the error message carefully
   - Fix the issues in the XML
   - Run validation again
4. **Only proceed when validation passes**
5. Rebuild: `python ooxml/scripts/pack.py unpacked_dir/ output.docx`
6. Test the output document
```

校验循环及早抓住错误。

## 内容指南

### 避免时效性信息

不要包含会过时的信息：

**坏示例：时效性**（会变错）：

```markdown  theme={null}
If you're doing this before August 2025, use the old API.
After August 2025, use the new API.
```

**好示例**（使用「旧模式」小节）：

```markdown  theme={null}
## Current method

Use the v2 API endpoint: `api.example.com/v2/messages`

## Old patterns

<details>
<summary>Legacy v1 API (deprecated 2025-08)</summary>

The v1 API used: `api.example.com/v1/messages`

This endpoint is no longer supported.
</details>
```

旧模式小节提供历史背景，又不把主要内容搞乱。

### 使用一致的术语

选定一个术语，在整个 skill 中都用它：

**好——一致**：

* 永远用「API 端点」
* 永远用「字段」
* 永远用「提取」

**坏——不一致**：

* 混用「API 端点」「URL」「API 路由」「路径」
* 混用「字段」「框」「元素」「控件」
* 混用「提取」「拉取」「获取」「取回」

一致性帮助代理理解并遵循指令。

## 常见模式

### 模板模式

为输出格式提供模板。让严格程度匹配你的需要。

**对严格要求**（如 API 响应或数据格式）：

````markdown  theme={null}
## Report structure

ALWAYS use this exact template structure:

```markdown
# [Analysis Title]

## Executive summary
[One-paragraph overview of key findings]

## Key findings
- Finding 1 with supporting data
- Finding 2 with supporting data
- Finding 3 with supporting data

## Recommendations
1. Specific actionable recommendation
2. Specific actionable recommendation
```
````

**对灵活指引**（适配有用时）：

````markdown  theme={null}
## Report structure

Here is a sensible default format, but use your best judgment based on the analysis:

```markdown
# [Analysis Title]

## Executive summary
[Overview]

## Key findings
[Adapt sections based on what you discover]

## Recommendations
[Tailor to the specific context]
```

Adjust sections as needed for the specific analysis type.
````

### 示例模式

对输出质量取决于看到示例的 skill，像常规提示词一样提供输入/输出对：

````markdown  theme={null}
## Commit message format

Generate commit messages following these examples:

**Example 1:**
Input: Added user authentication with JWT tokens
Output:
```
feat(auth): implement JWT-based authentication

Add login endpoint and token validation middleware
```

**Example 2:**
Input: Fixed bug where dates displayed incorrectly in reports
Output:
```
fix(reports): correct date formatting in timezone conversion

Use UTC timestamps consistently across report generation
```

**Example 3:**
Input: Updated dependencies and refactored error handling
Output:
```
chore: update dependencies and refactor error handling

- Upgrade lodash to 4.17.21
- Standardize error response format across endpoints
```

Follow this style: type(scope): brief description, then detailed explanation.
````

示例比单纯的描述更能帮代理清楚地理解想要的风格和详细程度。

### 条件工作流模式

引导代理通过决策点：

```markdown  theme={null}
## Document modification workflow

1. Determine the modification type:

   **Creating new content?** → Follow "Creation workflow" below
   **Editing existing content?** → Follow "Editing workflow" below

2. Creation workflow:
   - Use docx-js library
   - Build document from scratch
   - Export to .docx format

3. Editing workflow:
   - Unpack existing document
   - Modify XML directly
   - Validate after each change
   - Repack when complete
```

<Tip>
  如果工作流变大变复杂、步骤很多，考虑把它们拆到单独的文件，并告诉代理根据手头任务读相应的文件。
</Tip>

## 评测与迭代

### 先建评测

**在写大篇文档之前先建评测。**这确保你的 skill 解决真实问题，而不是记录想象出来的问题。

**评测驱动开发**：

1. **识别缺口**：不带 skill，让代理跑有代表性的任务。记录具体的失败或缺失的上下文
2. **创建评测**：构建三个测试这些缺口的场景
3. **确立基线**：测量不带 skill 时代理的表现
4. **写最小的指令**：创建刚好够弥补缺口并通过评测的内容
5. **迭代**：执行评测、对照基线比较，并改进

这个方法确保你在解决真实问题，而不是预判可能永远不会出现的需求。

**评测结构**：

```json  theme={null}
{
  "skills": ["pdf-processing"],
  "query": "Extract all text from this PDF file and save it to output.txt",
  "files": ["test-files/document.pdf"],
  "expected_behavior": [
    "Successfully reads the PDF file using an appropriate PDF processing library or command-line tool",
    "Extracts text content from all pages in the document without missing any pages",
    "Saves the extracted text to a file named output.txt in a clear, readable format"
  ]
}
```

<Note>
  这个示例展示带简单测试量规的数据驱动评测。我们目前不提供运行这些评测的内置方式。用户可以创建自己的评测系统。评测是你衡量 skill 是否有效的事实来源。
</Note>

### 与代理一起迭代开发 skill

最有效的 skill 开发流程让代理自身参与。与一个实例（「代理 A」）协作创建 skill，供其他实例（「代理 B」）使用。代理 A 帮你设计和打磨指令，代理 B 在真实任务中测试它们。这之所以有效，是因为一个代理最懂怎样写给另一个代理的有效指令，也懂对方干活时需要什么。

**创建新 skill：**

1. **不带 skill 完成一个任务**：用常规提示词与代理 A 一起解决一个问题。工作过程中，你会自然地提供上下文、解释偏好、分享流程性知识。留意你反复提供的信息。

2. **识别可复用的模式**：完成任务后，找出你提供的上下文中哪些对类似的未来任务有用。

   **示例**：如果你做过一次 BigQuery 分析，你可能提供过表名、字段定义、过滤规则（如「永远排除测试账号」）和常见查询模式。

3. **让代理 A 创建一个 skill**：「创建一个 skill，把我们刚用的这套 BigQuery 分析模式固化下来。包括表 schema、命名约定，以及过滤测试账号的那条规则。」

   <Tip>
     现代代理原生理解 skill 的格式和结构。创建 skill 不需要特别的 system prompt，也不需要一个「编写 skill」的 skill。直接让代理创建 skill，它就会生成结构正确的 SKILL.md 内容，带上合适的 frontmatter 与正文。
   </Tip>

4. **审查是否简洁**：检查代理 A 有没有加不必要的解释。要求：「把解释胜率是什么意思的那段删掉——代理已经知道那个。」

5. **改进信息架构**：让代理 A 把内容组织得更有效。例如：「把这个组织一下，让表 schema 放进单独的参考文件。我们以后可能加更多表。」

6. **在类似任务上测试**：让代理 B（加载了 skill 的全新实例）在相关用例上使用 skill。观察代理 B 是否找到正确的信息、正确应用规则、成功处理任务。

7. **基于观察迭代**：如果代理 B 费劲或漏了什么，带着具体细节回到代理 A：「代理用这个 skill 时，忘了按 Q4 的日期过滤。我们要不要加一节讲日期过滤模式？」

**迭代现有 skill：**

改进 skill 时延续同样的层级模式。你在以下角色之间交替：

* **与代理 A 协作**（帮你打磨 skill 的专家）
* **用代理 B 测试**（使用 skill 干真实工作的代理）
* **观察代理 B 的行为**并把洞见带回给代理 A

1. **在真实工作流中使用 skill**：给代理 B（已加载 skill）真实任务，不是测试场景

2. **观察代理 B 的行为**：记下它在哪里费劲、在哪里成功、在哪里做出意外选择

   **观察示例**：「我让代理 B 出区域销售报告时，它写了查询但忘了过滤测试账号，尽管 skill 里提到这条规则。」

3. **回到代理 A 改进**：把当前的 SKILL.md 给它看，描述你的观察。问：「我注意到让代理 B 出区域报告时它忘了过滤测试账号。skill 提到了过滤，但可能不够醒目？」

4. **审视代理 A 的建议**：代理 A 可能建议重新组织让规则更醒目、用更强的措辞如「必须过滤」代替「总是过滤」，或重构工作流小节。

5. **应用并测试改动**：用代理 A 的打磨更新 skill，然后在类似请求上再用代理 B 测试

6. **按使用情况持续重复**：遇到新场景就继续这个观察-打磨-测试循环。每次迭代都基于真实代理行为而非假设来改进 skill。

**收集团队反馈：**

1. 与队友分享 skill 并观察他们的使用
2. 问：skill 会在预期时激活吗？指令清晰吗？缺了什么？
3. 吸收反馈，弥补自己使用模式中的盲点

**这个方法为什么有效**：代理 A 懂代理的需要，你提供领域专长，代理 B 通过真实使用暴露缺口，迭代打磨让 skill 基于观察到的行为而非假设来改进。

### 观察代理如何导航 skill

迭代 skill 时，留意代理在实践中实际怎么用它。注意：

* **意外的探索路径**：代理读文件的顺序出乎你的预料？这可能说明你的结构不像你想的那样直观
* **漏掉的连接**：代理没有跟进指向重要文件的引用？你的链接可能需要更明确、更醒目
* **过度依赖某些小节**：代理反复读同一个文件？考虑那段内容是否应该放进主 SKILL.md
* **被忽略的内容**：代理从不访问某个打包文件？它可能没必要，或在主指令中信号太弱

基于这些观察而非假设来迭代。skill 元数据里的 'name' 和 'description' 尤其关键。代理在决定是否针对当前任务触发 skill 时会使用它们。确保它们清楚描述 skill 做什么、何时该用。

## 要避免的反模式

### 避免 Windows 风格路径

文件路径永远用正斜杠，即使在 Windows 上：

* ✓ **好**：`scripts/helper.py`、`reference/guide.md`
* ✗ **避免**：`scripts\helper.py`、`reference\guide.md`

Unix 风格路径跨所有平台都能用，Windows 风格路径在 Unix 系统上会报错。

### 避免提供过多选项

非必要不提供多种做法：

````markdown  theme={null}
**Bad example: Too many choices** (confusing):
"You can use pypdf, or pdfplumber, or PyMuPDF, or pdf2image, or..."

**Good example: Provide a default** (with escape hatch):
"Use pdfplumber for text extraction:
```python
import pdfplumber
```

For scanned PDFs requiring OCR, use pdf2image with pytesseract instead."
````

## 进阶：带可执行代码的 skill

下面几节聚焦带可执行脚本的 skill。如果你的 skill 只用 markdown 指令，直接跳到 [有效 skill 的核对清单](#checklist-for-effective-skills)。

### 解决，而不是踢回给代理

为 skill 写脚本时，自己处理错误情况，而不是踢回给代理。

**好示例：显式处理错误**：

```python  theme={null}
def process_file(path):
    """Process a file, creating it if it doesn't exist."""
    try:
        with open(path) as f:
            return f.read()
    except FileNotFoundError:
        # Create file with default content instead of failing
        print(f"File {path} not found, creating default")
        with open(path, 'w') as f:
            f.write('')
        return ''
    except PermissionError:
        # Provide alternative instead of failing
        print(f"Cannot access {path}, using default")
        return ''
```

**坏示例：踢回给代理**：

```python  theme={null}
def process_file(path):
    # Just fail and let the agent figure it out
    return open(path).read()
```

配置参数也应该有依据、有文档，避免「巫毒常量」（Ousterhout 定律）。如果你不知道正确的值，代理要怎么确定它？

**好示例：自文档化**：

```python  theme={null}
# HTTP requests typically complete within 30 seconds
# Longer timeout accounts for slow connections
REQUEST_TIMEOUT = 30

# Three retries balances reliability vs speed
# Most intermittent failures resolve by the second retry
MAX_RETRIES = 3
```

**坏示例：魔法数字**：

```python  theme={null}
TIMEOUT = 47  # Why 47?
RETRIES = 5   # Why 5?
```

### 提供工具脚本

即使你的代理自己能写脚本，预制脚本也有优势：

**工具脚本的好处**：

* 比生成的代码更可靠
* 省 token（无需把代码放进上下文）
* 省时间（无需生成代码）
* 保证各次使用之间的一致性

<img src="https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-executable-scripts.png?fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=4bbc45f2c2e0bee9f2f0d5da669bad00" alt="Bundling executable scripts alongside instruction files" data-og-width="2048" width="2048" data-og-height="1154" height="1154" data-path="images/agent-skills-executable-scripts.png" data-optimize="true" data-opv="3" srcset="https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-executable-scripts.png?w=280&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=9a04e6535a8467bfeea492e517de389f 280w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-executable-scripts.png?w=560&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=e49333ad90141af17c0d7651cca7216b 560w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-executable-scripts.png?w=840&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=954265a5df52223d6572b6214168c428 840w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-executable-scripts.png?w=1100&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=2ff7a2d8f2a83ee8af132b29f10150fd 1100w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-executable-scripts.png?w=1650&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=48ab96245e04077f4d15e9170e081cfb 1650w, https://mintcdn.com/anthropic-claude-docs/4Bny2bjzuGBK7o00/images/agent-skills-executable-scripts.png?w=2500&fit=max&auto=format&n=4Bny2bjzuGBK7o00&q=85&s=0301a6c8b3ee879497cc5b5483177c90 2500w" />

上面的图展示可执行脚本如何与指令文件配合。指令文件（forms.md）引用脚本，代理可以执行它而不必把其内容加载进上下文。

**重要区分**：在指令里写清楚代理该做哪一种：

* **执行脚本**（最常见）：「运行 `analyze_form.py` 提取字段」
* **当参考来读**（用于复杂逻辑）：「字段提取算法见 `analyze_form.py`」

对多数工具脚本，优先选择执行，因为它更可靠、更高效。脚本执行如何运作的细节，见下面的 [运行时环境](#runtime-environment) 一节。

**示例**：

````markdown  theme={null}
## Utility scripts

**analyze_form.py**: Extract all form fields from PDF

```bash
python scripts/analyze_form.py input.pdf > fields.json
```

Output format:
```json
{
  "field_name": {"type": "text", "x": 100, "y": 200},
  "signature": {"type": "sig", "x": 150, "y": 500}
}
```

**validate_boxes.py**: Check for overlapping bounding boxes

```bash
python scripts/validate_boxes.py fields.json
# Returns: "OK" or lists conflicts
```

**fill_form.py**: Apply field values to PDF

```bash
python scripts/fill_form.py input.pdf fields.json output.pdf
```
````

### 使用视觉分析

当输入可以渲染成图像时，让代理分析它们：

````markdown  theme={null}
## Form layout analysis

1. Convert PDF to images:
   ```bash
   python scripts/pdf_to_images.py form.pdf
   ```

2. Analyze each page image to identify form fields
3. The agent can see field locations and types visually
````

<Note>
  在这个示例里，`pdf_to_images.py` 脚本需要你自己写。
</Note>

代理的视觉能力帮助理解布局与结构。

### 创建可验证的中间产物

代理执行复杂、开放式的任务时会犯错。「计划-验证-执行」模式让代理先以结构化格式创建一个计划，执行之前先用脚本验证该计划，从而及早抓住错误。

**示例**：设想让代理根据一张电子表格更新 PDF 里的 50 个表单字段。没有校验的话，它可能引用不存在的字段、制造冲突的值、漏掉必填字段，或把更新应用错。

**解法**：用上面展示的工作流模式（PDF 表单填写），但加一个中间的 `changes.json` 文件，在应用改动之前先验证它。工作流变成：分析 → **创建计划文件** → **验证计划** → 执行 → 验证。

**这个模式为什么有效**：

* **及早抓住错误**：校验在改动应用之前发现问题
* **机器可验证**：脚本提供客观的验证
* **可回退的规划**：代理可以在不碰原件的情况下迭代计划
* **清晰的调试**：错误信息直指具体问题

**何时使用**：批量操作、破坏性改动、复杂校验规则、高风险操作。

**实现提示**：让校验脚本输出详细、具体的错误信息，如 "Field 'signature\_date' not found. Available fields: customer\_name, order\_total, signature\_date\_signed"，帮代理修问题。

### 包依赖

skill 运行的执行环境可能限制网络访问与运行时包安装。在 SKILL.md 中列出所需的包，并验证它们在目标环境可用。

### 运行时环境

skill 运行在带文件系统访问、bash 命令与代码执行能力的代码执行环境中。这套架构的概念解释，见概览中的 [skill 架构](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#the-skills-architecture)。

**这对你的编写意味着什么：**

**代理如何访问 skill：**

1. **元数据预加载**：启动时，所有 skill 的 YAML frontmatter 中的 name 与 description 被加载进 system prompt
2. **按需读文件**：代理用文件读取工具在需要时从文件系统访问 SKILL.md 和其他文件
3. **脚本高效执行**：工具脚本可以通过 bash 执行，不必把完整内容加载进上下文。只有脚本的输出消耗 token
4. **大文件没有上下文代价**：参考文件、数据或文档在被真正读取之前不消耗上下文 token

* **文件路径有讲究**：代理像逛文件系统一样浏览你的 skill 目录。用正斜杠（`reference/guide.md`），不要用反斜杠
* **给文件起描述性名字**：用能表明内容的名字：`form_validation_rules.md`，而不是 `doc2.md`
* **为发现而组织**：按领域或特性组织目录
  * 好：`reference/finance.md`、`reference/sales.md`
  * 坏：`docs/file1.md`、`docs/file2.md`
* **打包全面的资源**：放入完整的 API 文档、大量示例、大数据集；被访问之前没有上下文代价
* **确定性操作优先用脚本**：写好 `validate_form.py`，而不是让代理生成校验代码
* **把执行意图写清楚**：
  * 「运行 `analyze_form.py` 提取字段」（执行）
  * 「提取算法见 `analyze_form.py`」（当参考来读）
* **测试文件访问模式**：用真实请求测试，验证代理能在你的目录结构中导航

**示例：**

```
bigquery-skill/
├── SKILL.md (overview, points to reference files)
└── reference/
    ├── finance.md (revenue metrics)
    ├── sales.md (pipeline data)
    └── product.md (usage analytics)
```

用户问收入时，代理读 SKILL.md，看到指向 `reference/finance.md` 的引用，然后调用 bash 只读那一个文件。sales.md 和 product.md 留在文件系统上，在被需要之前消耗零个上下文 token。这套基于文件系统的机制正是渐进式披露得以实现的原因。代理可以导航并选择性加载每个任务恰好需要的东西。

技术架构的完整细节，见 skill 概览中的 [skill 的工作方式](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#how-skills-work)。

### MCP 工具引用

如果你的 skill 使用 MCP（Model Context Protocol）工具，永远用全限定工具名，避免「找不到工具」错误。

**格式**：`ServerName:tool_name`

**示例**：

```markdown  theme={null}
Use the BigQuery:bigquery_schema tool to retrieve table schemas.
Use the GitHub:create_issue tool to create issues.
```

其中：

* `BigQuery` 与 `GitHub` 是 MCP 服务器名
* `bigquery_schema` 与 `create_issue` 是这些服务器里的工具名

没有服务器前缀，代理可能找不到工具，在有多个 MCP 服务器可用时尤其如此。

### 不要假设工具已安装

不要假设包已经可用：

````markdown  theme={null}
**Bad example: Assumes installation**:
"Use the pdf library to process the file."

**Good example: Explicit about dependencies**:
"Install required package: `pip install pypdf`

Then use it:
```python
from pypdf import PdfReader
reader = PdfReader("file.pdf")
```"
````

## 技术说明

### YAML frontmatter 要求

SKILL.md 的 frontmatter 需要 `name`（最长 64 个字符）与 `description`（最长 1024 个字符）字段。完整结构细节见 [skill 概览](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#skill-structure)。

### token 预算

SKILL.md 正文保持在 500 行以内以获得最佳效果。内容超过就用前面讲的渐进式披露模式拆到单独文件。架构细节见 [skill 概览](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#how-skills-work)。

## 有效 skill 的核对清单

分享 skill 之前，验证：

### 核心质量

* [ ] description 具体、包含关键词
* [ ] description 既包含 skill 做什么，也包含何时使用
* [ ] SKILL.md 正文在 500 行以内
* [ ] 额外细节放在单独文件里（如有需要）
* [ ] 没有时效性信息（或放在「旧模式」小节）
* [ ] 术语全文一致
* [ ] 示例具体，不抽象
* [ ] 文件引用只有一层深
* [ ] 恰当使用渐进式披露
* [ ] 工作流步骤清晰

### 代码与脚本

* [ ] 脚本解决问题，而不是踢回给代理
* [ ] 错误处理显式且有帮助
* [ ] 没有「巫毒常量」（所有值都有依据）
* [ ] 所需的包在指令中列出，并验证过可用
* [ ] 脚本有清晰的文档
* [ ] 没有 Windows 风格路径（全部正斜杠）
* [ ] 关键操作有校验/验证步骤
* [ ] 质量关键的任务带反馈循环

### 测试

* [ ] 至少创建了三个评测
* [ ] 在全部目标环境上测过
* [ ] 用真实使用场景测过
* [ ] 吸收了团队反馈（如适用）

## 后续步骤

<CardGroup cols={2}>
  <Card title="Get started with Agent Skills" icon="rocket" href="https://platform.claude.com/docs/en/agents-and-tools/agent-skills/quickstart">
    创建你的第一个 skill
  </Card>

  <Card title="Use Skills in Claude Code" icon="terminal" href="https://code.claude.com/docs/en/skills">
    在 Claude Code 中创建和管理 skill
  </Card>

  <Card title="Use Skills with the API" icon="code" href="https://platform.claude.com/docs/en/build-with-claude/skills-guide">
    以编程方式上传和使用 skill
  </Card>
</CardGroup>
