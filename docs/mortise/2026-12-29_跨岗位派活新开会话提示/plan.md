# Orca 统筹官跨岗位派活会话路由提示 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** 在 `README.md` 的 Orca 建 Bot 负责内容表中仅为 `统筹官` 追加按任务隔离会话的路由提示（区分 `--chat new` 新开与 `--chat <id>` 复用、避免默落 Home Chat），并在 `tests/test_readme.py` 中钉死该契约。

**Architecture:** 保持 `src/**`、`seats/**` 与 `scripts/build.py` 零改动，将 Orca 宿主专属的跨岗位派活会话路由规则严格收敛于平台侧文档 `README.md` 的 `统筹官` 负责内容单元格。`tests/test_readme.py` 保留统一模板 `PURPOSE` 校验全部非统筹官岗位，新增 `COORDINATOR_PURPOSE` 专检 `role["id"] == "coordinator"` 并守住跨平台源码层零污染。

**Tech Stack:** Markdown、Python 3 标准库（`unittest`、`pathlib`、`json`）、Bash（`tests/run-all.sh`）

**Spec:** `docs/mortise/2026-12-29_跨岗位派活新开会话提示/spec.md`

## Global Constraints

- `src/**`、`seats/**`、`scripts/build.py` 零改动，`python3 scripts/build.py --check` 保持零漂移；严禁把 `orca`、`--chat`、`Home Chat` 等平台专有词写进 `src/skills/` 或 `src/harness/`。
- `README.md`「负责内容（建 Bot 时原样填入）」表数据行数严格等于 `src/roles.json` 角色数；仅 `id == "coordinator"`（`统筹官`）一行追加会话路由单句，落于同一 Markdown 表格单元格内无换行，其余全部岗位严格等于原 `PURPOSE`。
- `统筹官` 负责内容全文逐字为：``你是**统筹官**岗位。开始任何回应或行动之前，先调用 `using-mortise` 技能读你的岗位章程，并照它行事；整个会话期间你就是这个岗位。向其他岗位 Bot 派活时按任务隔离会话：新任务、盲审或终审加 `--chat new` 新开会话，同一任务的续轮、答疑或修复复用原会话 `--chat <id>`，避免默落对方 Home Chat。``
- `tests/test_readme.py` 既有正向/负向断言不缩水，保留 `PURPOSE` 校验非统筹官岗位，新增 `COORDINATOR_PURPOSE`（在 `PURPOSE` 后拼接上述精确单句）专检 `role["id"] == "coordinator"` 行。
- 运行 `bash tests/run-all.sh` 退出码 0，输出含 `ALL GREEN`。

## Review Focus

- 会话路由句误粘到专业岗位行或 `README.md` 其他段落：用户复制专业岗位负责内容时应只拿到纯岗位引导句，`--chat new`、`--chat <id>`、`Home Chat` 在 `README.md` 全文须各仅出现 1 次且只落在 `统筹官` 行。
- 负责内容长句在单元格内折行：折行会导致用户整格复制漏掉后半句并破坏 Markdown 表格，`负责内容` 表数据行数须等于 `len(roles)` 且 `统筹官` 整行与单行期望串精确相等。
- 测试按行号硬编码导致未来 `src/roles.json` 增删或重排角色时错位：须遍历 `roles` 按 `role["id"] == "coordinator"` 动态分流 `COORDINATOR_PURPOSE` 与 `PURPOSE`。
- 已建好旧版统筹官 Bot 的用户升级时找不到章程同步指引：`README.md`「更新」节须保留「如果这次更新改了负责内容表里的话」升级说明。
- `--chat` 或 `Home Chat` 在不含 `orca` 字样时渗入 `src/skills/` 或 `src/harness/`（绕过既有 `orca` 词扫描）：须断言 `src/skills/` 与 `src/harness/` 全部文本文件零 `--chat` 与 `Home Chat`。

---

## File Structure

- Modify `README.md:34`：仅更新「负责内容（建 Bot 时原样填入）」表中 `统筹官` 单行单元格文案。
- Modify `tests/test_readme.py:18-75`：新增 `COORDINATOR_PURPOSE` 常量、按 `role["id"] == "coordinator"` 分支校验负责内容表、补充上述五项边界断言。两文件构成单一最小可测交付单元，合并为单个 TDD 任务。

### Task 1: 更新 Orca 统筹官负责内容会话路由提示与文档契约测试

**Files:**
- Modify: `tests/test_readme.py:18-75`
- Modify: `README.md:34`
- Test: `tests/test_readme.py`

**Interfaces:**
- Consumes: `src/roles.json`（`roles[*]["id"]`、`roles[*]["zhName"]`）、`tests/test_isolation_and_harnesses.py`（`iter_text_files(base: Path)`）
- Produces: `tests/test_readme.py` 模块常量 `PURPOSE: str`、`COORDINATOR_PURPOSE: str` 与 `ReadmeTests.test_session_routing_tokens_stay_out_of_cross_platform_src(self) -> None`；`README.md` `统筹官` 负责内容行

- [x] **Step 1: 在 `tests/test_readme.py` 中编写失败测试**

保留 `PURPOSE` 原值不变，紧随其后定义 `COORDINATOR_PURPOSE` 并在 `ReadmeTests` 中补齐断言（既有断言全部保留）：

```python
from test_isolation_and_harnesses import iter_text_files

COORDINATOR_PURPOSE = (
    PURPOSE
    + "向其他岗位 Bot 派活时按任务隔离会话：新任务、盲审或终审加 `--chat new` 新开会话，"
    "同一任务的续轮、答疑或修复复用原会话 `--chat <id>`，避免默落对方 Home Chat。"
)

# test_readme_lists_bot_name_purpose_and_duty_for_every_role：按 role["id"] == "coordinator" 选 COORDINATOR_PURPOSE 或 PURPOSE，并校验全文唯一出现：
purpose = (COORDINATOR_PURPOSE if role["id"] == "coordinator" else PURPOSE).format(zhName=role["zhName"])
self.assertEqual(p_row, f"| {role['zhName']} | {purpose} |", role["id"])
for tok in ("--chat new", "--chat <id>", "Home Chat"):
    self.assertEqual(text.count(tok), 1, tok)

# test_readme_install_section_is_complete：needle 元组追加 "如果这次更新改了负责内容表里的话"

def test_session_routing_tokens_stay_out_of_cross_platform_src(self):
    hits = [
        f"{p.relative_to(MORTISE_ROOT).as_posix()}: {tok}"
        for sub in ("src/skills", "src/harness")
        for p in iter_text_files(MORTISE_ROOT / sub)
        for tok in ("--chat", "Home Chat")
        if tok in p.read_text(encoding="utf-8")
    ]
    self.assertEqual(hits, [])
```

- [x] **Step 2: 运行测试确认先失败（RED）**

Run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p "test_readme.py" -v`
Expected: FAIL，`test_readme_lists_bot_name_purpose_and_duty_for_every_role` 在 `'coordinator'` 断言处失败（`README.md` 尚未包含会话路由句）。

- [x] **Step 3: 更新 `README.md:34` 中 `统筹官` 的负责内容单元格**

将 `README.md` 第 34 行替换为以下单行（同一单元格内无换行，其余 6 个岗位行不作任何改动）：

```markdown
| 统筹官 | 你是**统筹官**岗位。开始任何回应或行动之前，先调用 `using-mortise` 技能读你的岗位章程，并照它行事；整个会话期间你就是这个岗位。向其他岗位 Bot 派活时按任务隔离会话：新任务、盲审或终审加 `--chat new` 新开会话，同一任务的续轮、答疑或修复复用原会话 `--chat <id>`，避免默落对方 Home Chat。 |
```

- [x] **Step 4: 运行验证并确认通过**

Run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p "test_readme.py" -v && bash tests/run-all.sh`
Expected: `test_readme.py` 4 项测试全部 `ok`；`bash tests/run-all.sh` 退出码 0 并输出 `ALL GREEN: build --check 零漂移，Python 与 Bash 全部套件通过，退出码 0。`

**Commit:** docs(orca): add session routing hint to coordinator bot purpose
