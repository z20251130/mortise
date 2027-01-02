# writing-skills 重写为思路与契约 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** 将 `src/skills/writing-skills/` 从研发向 TDD 规程重写为全场景通用的「思路与契约」骨架，同步 `src/roles.json` 技能编写师两句、`README.md` 职责表一行与 `tests/test_specialist_skills.py` 测试锚点，经 `scripts/build.py` 重建 `seats/**` 达成零漂移全绿。

**Architecture:** 纯技能文档、角色元数据与测试锚点改动，零脚本/构建器逻辑变更。按岗位边界拆成两段实现与一段独立验收：技能包本体改写交 `Mortise·技能编写师`；元数据同步、锚点改写与构建重建交 `Mortise·开发工程师` 一次收绿；最后按 spec 验收判据 1–6 逐条取证。

**Tech Stack:** Markdown、`src/roles.json`、Python 3 标准库（`unittest` / `scripts/build.py`）、Bash（`tests/run-all.sh`、`rg` 或等价 GNU `grep`）。

**Spec:** `docs/mortise/2027-01-02_writing-skills重写为思路与契约/spec.md`（155 行；计划与规格冲突以规格为准；源码行号均指改前文件。执行者两份都读。）

## 开发前置条件（由调用方在派发 Task 1 前执行）

- **裁定：先合 `main`（`c18860f`）进本分支，再派发 Task 1。**
  - 理由：本 worktree 基线 `1330992` 的旧 `scripts/build.py:490-492` 不对已存在 `0775` 的 `seats/` 根补 `chmod 0755`，不合 `main` 会令验收 1（`python3 scripts/build.py && python3 scripts/build.py --check`）与 `tests/test_isolation_and_harnesses.py:345` 在 `seats/` 权限上假红。`1330992..main` 仅触 `scripts/build.py`、`tests/test_build.py`、`docs/mortise/issues.md` 与 `docs/mortise/2027-01-02_权限体检口径修正/`，与 `0a43984` 及本需求改动面零冲突；合入后 `git diff main...HEAD --stat` 依然纯净，验收命令可原样跑通。
  - 执行角色一律禁 Git 写操作；该合并仅由统筹官在派发 Task 1 前完成。

## Global Constraints

- **改动面（验收 6）：** 仅 `src/skills/writing-skills/`（`SKILL.md`、删 `anthropic-best-practices.md` / `bulletproofing.md` / `persuasion-principles.md`、改写 `testing-skills.md` 与 `discovery.md`）、`src/roles.json` 技能编写师两句（`:126-127`）、`README.md` 职责表该行（`:16`）、`tests/test_specialist_skills.py` 两处（`:65-72`、`:301-329`）；`seats/**` 一律由 `python3 scripts/build.py` 重建（禁手改）；此外零改动。
- **不动清单：** 其余 17 技能、`references/flowcharts.md`、`references/graphviz-conventions.dot`、`roles.json` 技能编写师 `boundaries`/`skills`、`README.md` 负责内容表（`:63`）、`tests/test_specialist_skills.py:138-142`、`tests/test_readme.py`、`tests/test_skill_wording.py`、`scripts/build.py`；精简二轮「一条规则只写一处」立规句不在此轮加入。
- **内容守卫与词面红线（反目标 1–3）：**
  - `src/skills/writing-skills/` 全包 5 文件须过 `tests/_shared.py` `FORBIDDEN_PURIFICATION`（含整词「模型」）、`TOPOLOGY_FORBIDDEN`、七红线（含 R4b `worktree`、R6）、平台专有词（`orca`/`standalone`/`关联项目`/`SOUL.md`/`岗位包`/`seats/orca`）、旧插件词、`--chat`/`home chat` 及 frontmatter 契约（仅 `name`/`description`、`何时使用：` 前缀、合计 ≤1024）。
  - `src/skills/writing-skills/` 零命中 `模型`、零命中词边界 `RED|GREEN|REFACTOR|TDD`（含紧邻中文）、零出现标题含「借口」「危险信号」的节；`references/` 下零命中 `压力`、`借口`、`危险信号`（全包 `借口|危险信号` 恰 1 处，仅 `SKILL.md:13`）；`src/` 全树零命中已删三文件名。
- **前向兼容：** `tests/test_specialist_skills.py` 对「内容契约」只锁句子在场、不锁条目数（供精简二轮追加立规句）。
- **执行边界与工具：** 技能文档归 `Mortise·技能编写师`，元数据/测试锚/构建与验收归 `Mortise·开发工程师`；执行角色均不执行 `git commit` 或任何 Git 写操作；Python 临时校验带 `-B` 防留 `__pycache__`；无 `rg` 时用等价 GNU `grep -rnE`（词边界项加 `LC_ALL=C grep -rnEw`）。

## Review Focus

- **改写参考残留旧词：** 现行 `discovery.md:77` 含 `TDD`，且验收 4 要求全包 `借口|危险信号` 恰 1 处（参考正文亦禁出现）→ 钉进 Task 1 Step 4 扫描与 Task 2 Step 2 负向断言。
- **锚点误锁「内容契约」条数：** 锁死 2 条会阻断精简二轮追加立规句 → 钉进 Task 2 Step 2：仅对既有两句做 `assertIn`。
- **`roles.json` / `README.md` / `seats/**` 不同步：** 漏改 README 或漏重建 seats 会致文档与渲染章程/花名册分裂 → 钉进 Task 2 Step 3–5（`test_readme` 红绿对照＋`build.py --check`）。
- **改写参考误带「模型」或平台/拓扑禁词：** `roles.json` 合法含「模型」易惯性抄入技能包触红线 → 钉进 Task 1 Step 5 守卫自检与 Task 2 Step 6 守卫套件。
- **误碰保留参考或未合 `main` 直接验收：** 碰 `flowcharts.md`/`graphviz-conventions.dot` 违非目标，旧 `build.py` 会在 `0775` 的 `seats/` 根假红 → 钉进开发前置条件、Task 1 Step 4 与 Task 3 Step 3 `git diff` 零改动核对。

---

### Task 1: 重写 `src/skills/writing-skills/` 技能包与参考文档处置

**执行角色：** `Mortise·技能编写师`（边界：仅改 `src/skills/writing-skills/` 下指定文件，不动 `roles.json`、`README.md`、`tests/`、`seats/**`，不执行 Git 写操作）

**Files:**
- Modify: `src/skills/writing-skills/SKILL.md`（替换为 `spec.md:46-89`，44 行）
- Delete: `src/skills/writing-skills/references/{anthropic-best-practices,bulletproofing,persuasion-principles}.md`
- Modify: `src/skills/writing-skills/references/testing-skills.md`、`src/skills/writing-skills/references/discovery.md`
- Untouched: `src/skills/writing-skills/references/flowcharts.md`、`src/skills/writing-skills/references/graphviz-conventions.dot`

**Interfaces:**
- Produces: `src/skills/writing-skills/` 恰 5 文件；`SKILL.md` 44 行与 spec 逐字相等；全包通过全部内容守卫与词面红线——Task 2 测试锚与 `build.py` 重建消费。

- [x] **Step 1: 逐字替换 `SKILL.md` 并删三份旧参考**

  将 `src/skills/writing-skills/SKILL.md` 替换为 `spec.md:46-89`（44 行，末尾单换行；核实三处换词落位）。删除 `anthropic-best-practices.md`、`bulletproofing.md`、`persuasion-principles.md`；`flowcharts.md` 与 `graphviz-conventions.dot` 不动。

- [x] **Step 2: 改写 `references/testing-skills.md`**

  按 `spec.md`「改后文案」2 与「详细设计」4 改写为全场景通用的「怎么试」（行数与措辞由技能编写师定）：覆盖①选真实任务（任务作脚手架不进 skill）、②有无指引对比与措辞试法、③重复几次看稳不稳（每条单独试）；删除全部 TDD 术语与映射表、压力叙事、`persuasion-principles.md` 引用及「危险信号——STOP」节；全文零出现 `模型`/`压力`/`借口`/`危险信号`/`RED|GREEN|REFACTOR|TDD` 与软件研发专属前提。

- [x] **Step 3: 改写 `references/discovery.md`**

  按 `spec.md`「改后文案」2 与「详细设计」3 精简改写（行数、措辞与最小骨架节名由技能编写师定）：保留 `description`（`何时使用：` 开头、只写触发条件与症状、绝不概括工作流）、命名（合并原文件重复的两处命名节）、关键词、体量效率、交叉引用（禁 `@` 强制加载）规则；原 8 节重模板换为最小骨架；不链 `anthropic-best-practices.md`；删除原 `:77` 的 `TDD` 示例；全场景通用且零禁词。

- [x] **Step 4: 验证 `SKILL.md` 逐字一致、文件清单与词面禁令**

Run:
```bash
python3 -B -c '
import re; from pathlib import Path
spec = Path("docs/mortise/2027-01-02_writing-skills重写为思路与契约/spec.md").read_text(encoding="utf-8")
expected = re.search(r"```markdown\n(.*?)\n```", spec, re.S).group(1) + "\n"
actual = Path("src/skills/writing-skills/SKILL.md").read_text(encoding="utf-8")
assert actual == expected and len(actual.splitlines()) == 44
files = sorted(p.relative_to("src/skills/writing-skills").as_posix() for p in Path("src/skills/writing-skills").rglob("*") if p.is_file())
assert files == ["SKILL.md", "references/discovery.md", "references/flowcharts.md", "references/graphviz-conventions.dot", "references/testing-skills.md"], files
print("OK: SKILL.md 44 lines & 5 files exact")
'
test -z "$(git diff -- src/skills/writing-skills/references/flowcharts.md src/skills/writing-skills/references/graphviz-conventions.dot)"
! grep -rnE 'anthropic-best-practices|bulletproofing|persuasion-principles' src/
! grep -rnE '模型' src/skills/writing-skills
! LC_ALL=C grep -rnEw 'RED|GREEN|REFACTOR|TDD' src/skills/writing-skills
! grep -rnE '压力|借口|危险信号' src/skills/writing-skills/references
test "$(grep -rnE '借口|危险信号' src/skills/writing-skills | wc -l)" -eq 1
```
Expected: 全部退出 0，打印 `OK: SKILL.md 44 lines & 5 files exact`。

- [x] **Step 5: 验证 5 份技能文件通过全部内容守卫**

Run:
```bash
python3 -B -c '
import re, sys; from pathlib import Path
sys.path.insert(0, "tests"); sys.path.insert(0, "scripts")
import _shared, build, test_isolation_and_harnesses as iso, test_specialist_skills as sp, test_skill_wording as sw
base = Path("src/skills/writing-skills")
build.parse_skill_frontmatter((base / "SKILL.md").read_text(encoding="utf-8"), "writing-skills/SKILL.md")
for p in sorted(base.rglob("*")):
    if not p.is_file(): continue
    rel, text = p.relative_to(".").as_posix(), p.read_text(encoding="utf-8")
    for tok in (*_shared.FORBIDDEN_PURIFICATION, *sp.TOPOLOGY_FORBIDDEN, *sw.LEGACY_WORDS): assert tok not in text, (rel, tok)
    assert not iso.redline_hits(rel, text) and not iso.redline_hits("seats/orca/skill-writer/.agents/skills/" + p.relative_to("src/skills").as_posix(), text)
    for sc in iso.SCENARIO_NAMES: assert not re.search(rf"\b{re.escape(sc)}\b", text, re.I), (rel, sc)
    for tok in ("关联项目", "SOUL.md", "岗位包", "seats/orca", "--chat", "home chat"): assert tok not in text.lower(), (rel, tok)
print("OK: all 5 files pass guards")
'
```
Expected: 退出 0，打印 `OK: all 5 files pass guards`。

**Commit:** refactor(skills): 重写 writing-skills 为思路与契约并精简参考文档

---

### Task 2: 同步 `roles.json`、`README.md`、更新测试锚点并重建 `seats/**`

**执行角色：** `Mortise·开发工程师`（边界：仅改 `src/roles.json:126-127`、`README.md:16`、`tests/test_specialist_skills.py:65-72,301-329` 并跑 `scripts/build.py` 重建 `seats/**`；禁手改 `seats/**`，不动 `src/skills/writing-skills/`，不执行 Git 写操作）

**Files:**
- Modify: `tests/test_specialist_skills.py:65-72,301-329`
- Modify: `src/roles.json:126-127`
- Modify: `README.md:16`
- Rebuild: `seats/**`（`scripts/build.py` 更新 `seats/orca/skill-writer/**` 与 `seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md`）

**Interfaces:**
- Consumes: Task 1 落盘的 `src/skills/writing-skills/` 5 份文件。
- Produces: 更新后的 `EXPECTED_FILES`（`writing-skills` 5 项）与 `SpecialistSkillTests.test_writing_skills_contract_and_clean_references`（只锁句子在场不锁条数）；`src/roles.json`、`README.md` 对齐 `spec.md:105-106`；`seats/**` 与 `src/` 零漂移——Task 3 全量验收消费。

- [x] **Step 1: 跑既有 `tests/test_specialist_skills.py` 验证旧锚点变红**

  Run: `python3 -B -m unittest tests.test_specialist_skills -v`
  Expected: FAIL（`EXPECTED_FILES` 缺已删三文件，且旧测试命中已删除的旧术语）。

- [x] **Step 2: 更新 `tests/test_specialist_skills.py` 两处锚点并验证变绿**

  1. `:65-72` `EXPECTED_FILES` 删 `anthropic-best-practices.md`、`bulletproofing.md`、`persuasion-principles.md` 三行，保留其余 5 项。
  2. `:301-329` 改名并替换为：

```python
    def test_writing_skills_contract_and_clean_references(self):
        """writing-skills 正文含「内容契约」两条与「先看没它时会怎样」（只锁句子在场，
        不锁条数），全包无 TDD 术语、无「借口/危险信号」标题节、无已删旧参考引用，
        并保留 render-graphs / CLAUDE_MD_TESTING / ../using- 洁净断言。
        """
        text = self._skill_text("writing-skills")
        for needle in (
            "## 内容契约",
            "用最简短的语言写约束与产出的形状。",
            "场景、示例、反例、借口表、危险信号清单，任务明确要求才写；要求了只写要求的那一种。",
            "## 先看没它时会怎样，再写",
            "references/testing-skills.md",
            "references/discovery.md",
            "references/flowcharts.md",
        ):
            self.assertIn(needle, text, f"writing-skills/SKILL.md 缺少关键句: {needle}")
        for rel in (r for r in EXPECTED_FILES if r.startswith("writing-skills/")):
            body = self._module_file_text(rel)
            self.assertNotRegex(body, r"(?m)^#+\s+.*(?:借口|危险信号)", rel)
            self.assertNotRegex(
                body, r"(?<![A-Za-z0-9_])(?:RED|GREEN|REFACTOR|TDD)(?![A-Za-z0-9_])", rel
            )
            if rel.startswith("writing-skills/references/"):
                for forbidden in ("压力", "借口", "危险信号"):
                    self.assertNotIn(forbidden, body, rel)
        for folder in SPECIALIST_SKILLS:
            for path in (SKILLS / folder).rglob("*"):
                self.assertFalse(
                    "render-graphs" in path.name or "CLAUDE_MD_TESTING" in path.name,
                    f"计划外文件残留: {path}",
                )
        for rel in EXPECTED_FILES:
            body = self._module_file_text(rel)
            self.assertNotIn("CLAUDE_MD_TESTING", body, rel)
            self.assertNotIn("../using-", body, rel)
            for gone in ("anthropic-best-practices", "bulletproofing", "persuasion-principles"):
                self.assertNotIn(gone, body, rel)
        self.assertNotIn(
            "render-graphs", self._module_file_text("writing-skills/references/flowcharts.md")
        )
```

  Run: `python3 -B -m unittest tests.test_specialist_skills -v`
  Expected: OK。

- [x] **Step 3: 更新 `src/roles.json:126-127` 并验证 `test_readme` 变红**

  将 `skill-writer` 的 `description`、`positioning` 逐字替换为 `spec.md:105-106`（`boundaries`/`skills` 不动）：
  - `description`: `编写或重构 SKILL.md：先看无指引时模型怎么做，没问题不写；只用最简短的语言沉淀思路与契约，场景与示例按任务要求才写。`
  - `positioning`: `只做技能文档：先看无指引时模型怎么做，没问题就停手；按问题类型选配方、模板或禁令，用最简短的语言把思路与契约写成 SKILL.md，场景与示例按要求才写。`

  Run: `python3 -B -m unittest tests.test_readme -v`
  Expected: FAIL（`skill-writer` 职责行与新 `description` 不一致）。

- [x] **Step 4: 同步 `README.md:16` 并验证 `test_readme` 变绿**

  仅将 `README.md:16`「九个角色速查」表技能编写师一行「职责」列改为新 `description`（负责内容表 `:63` 与其余文字不动）。

  Run: `python3 -B -m unittest tests.test_readme -v`
  Expected: OK。

- [x] **Step 5: 重建 `seats/**` 并验证零漂移**

  Run: `python3 scripts/build.py && python3 scripts/build.py --check`
  Expected: 退出 0，stdout 含「构建完成：9 个岗位包」「check 通过：产物与 src/ 完全同步」。

- [x] **Step 6: 跑相关测试套件确认全部通过**

  Run: `python3 -B -m unittest tests.test_specialist_skills tests.test_readme tests.test_skill_wording tests.test_isolation_and_harnesses -v`
  Expected: 退出 0，OK（0 失败、0 错误）。

**Commit:** feat(roles,tests): 同步技能编写师定位与 README、更新测试锚点并重建 seats

---

### Task 3: 全量验收（spec 验收判据 1–6）

**执行角色：** `Mortise·开发工程师`（边界：纯验证任务，零文件改动，不执行 Git 写操作）

**Files:** 无新改动——逐条核验 Task 1–2 全部产出。

**Interfaces:**
- Consumes: Task 1–2 全部产出与已合入的 `main` 基线。
- Produces: spec 验收判据 1–6 的新鲜命令输出与退出码证据。

- [x] **Step 1: 验收 1——构建零漂移与全量测试套件**

  Run: `python3 scripts/build.py && python3 scripts/build.py --check && bash tests/run-all.sh`
  Expected: 退出 0，含「check 通过」与 `ALL GREEN`。

- [x] **Step 2: 验收 2——`SKILL.md` 与 `spec.md:46-89` 逐字相等（44 行）**

Run:
```bash
python3 -B -c '
import re; from pathlib import Path
exp = re.search(r"```markdown\n(.*?)\n```", Path("docs/mortise/2027-01-02_writing-skills重写为思路与契约/spec.md").read_text(encoding="utf-8"), re.S).group(1) + "\n"
act = Path("src/skills/writing-skills/SKILL.md").read_text(encoding="utf-8")
assert act == exp and len(act.splitlines()) == 44; print("PASS 2")
'
```
Expected: 退出 0，`PASS 2`。

- [x] **Step 3: 验收 3——包内 5 文件、保留两份无 diff、已删三名在 `src/` 无命中**

Run:
```bash
find src/skills/writing-skills -type f | sort
test -z "$(git diff main -- src/skills/writing-skills/references/flowcharts.md src/skills/writing-skills/references/graphviz-conventions.dot)"
if command -v rg >/dev/null 2>&1; then ! rg -n 'anthropic-best-practices|bulletproofing|persuasion-principles' src/; else ! grep -rnE 'anthropic-best-practices|bulletproofing|persuasion-principles' src/; fi
```
Expected: 恰列 5 文件，整段退出 0。

- [x] **Step 4: 验收 4——全包四条词面断言**

Run:
```bash
if command -v rg >/dev/null 2>&1; then
  ! rg -n '模型' src/skills/writing-skills && ! rg -n -w 'RED|GREEN|REFACTOR|TDD' src/skills/writing-skills && ! rg -n '压力' src/skills/writing-skills/references && test "$(rg -n '借口|危险信号' src/skills/writing-skills | wc -l)" -eq 1
else
  ! grep -rnE '模型' src/skills/writing-skills && ! LC_ALL=C grep -rnEw 'RED|GREEN|REFACTOR|TDD' src/skills/writing-skills && ! grep -rnE '压力' src/skills/writing-skills/references && test "$(grep -rnE '借口|危险信号' src/skills/writing-skills | wc -l)" -eq 1
fi
```
Expected: 退出 0；唯一命中为 `src/skills/writing-skills/SKILL.md:13`。

- [x] **Step 5: 验收 5——`roles.json` 两句与 `README.md` 职责行逐字相等**

Run:
```bash
python3 -B -c '
import json; from pathlib import Path
sw = {r["id"]: r for r in json.loads(Path("src/roles.json").read_text(encoding="utf-8"))["roles"]}["skill-writer"]
d = "编写或重构 SKILL.md：先看无指引时模型怎么做，没问题不写；只用最简短的语言沉淀思路与契约，场景与示例按任务要求才写。"
p = "只做技能文档：先看无指引时模型怎么做，没问题就停手；按问题类型选配方、模板或禁令，用最简短的语言把思路与契约写成 SKILL.md，场景与示例按要求才写。"
assert sw["description"] == d and sw["positioning"] == p and f"| 技能编写师 | Mortise·技能编写师 | {d} |" in Path("README.md").read_text(encoding="utf-8"); print("PASS 5")
'
```
Expected: 退出 0，`PASS 5`。

- [x] **Step 6: 验收 6——改动面恰为约束所列且无手改 `seats/**`**

  Run: `git status --short && git diff --stat && git diff main...HEAD --stat && python3 scripts/build.py --check`
  Expected: 除 `docs/mortise/2027-01-02_writing-skills重写为思路与契约/` 外，变动文件恰为 Global Constraints「改动面」所列（含 `seats/orca/skill-writer/**` 与 `seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md`）；`build.py --check` 退出 0。

**Commit:** 无（纯验证任务，不产生改动）
