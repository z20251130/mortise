# 派单必带回路句 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** 将 `src/roles.json` 中统筹官 `positioning` 末句原地改写为收发一体回路句，更新隔离测试探针并重建 `seats/`，全套守卫与测试通过。

**Architecture:** 单一真源原地替换——`src/roles.json` 统筹官 `positioning` 经 `scripts/build.py` 注入 `{{ROLE_POSITIONING}}` 生成统筹官 `using-mortise/SKILL.md`。Task 1（开发工程师）先改隔离测试跑红，Task 2（技能编写师）改写章程源文本、重建 `seats/` 并全套验绿。

**Tech Stack:** Python 3 标准库（`scripts/build.py`、`unittest`）、Bash（`tests/run-all.sh`）。

**Spec:** `docs/mortise/2027-01-02_派单必带回路句/spec.md`

## Global Constraints

- **改动面（恰三文件）：** `src/roles.json:7`、`tests/test_isolation_and_harnesses.py:558-574`、`seats/orca/coordinator/.agents/skills/using-mortise/SKILL.md`（构建生成，严禁手改）。其余八岗、`description`、`README.md`、`src/bot-charters.json`、`src/harness/using-mortise.md.tmpl` 及所有技能文档零改动。
- **定稿句（逐字，64 字，同行不换行，原地替换原 69 字末句，不叠补丁）：**
  `隔离派工时，派单默认写明只有业主答得了的问题随回件交回、不在派工会话里问，业主要直接聊时明示；收到当次转成业主看得见的决定请求。`
- **禁词红线：** 零命中七条净化红线（`tests/_shared.py`）、会话路由词（`--chat`/`home chat`）及场景/宿主词（`orca`/`standalone`/`needs-you`）。
- **与在途 #71、#73 的合并顺序与冲突面：** 推荐**本线先合入 `main`**，随后按既有排程 **#71 → #73** 合入（三条线各自独立 worktree，本线基于 `main` 最新 `c18860f`、无上游依赖）。
  - `src/roles.json`：本线改 `coordinator`，#71 改 `skill-writer`，#73 改 `developer`/`reviewer`/`auditor`/`ux-designer`——不同岗位字段，无行级冲突。
  - `tests/test_isolation_and_harnesses.py`：本线改末尾 `:558-574`，#71 不动，#73 仅改中段——不同 hunk，无冲突；新句仅落 `src/roles.json` 一处，不触发 #73 红线 8（零跨文件同句）。
  - `README.md` 与模板：本线不动，零冲突。
  - `seats/orca/coordinator/.agents/skills/using-mortise/SKILL.md`：本线改 `:16`，#73 经模板改 `:41`——不同 hunk；无论谁后合入，变基后一律重跑 `python3 scripts/build.py && python3 scripts/build.py --check` 重建，严禁手解 `seats/` 冲突。
- **执行与卫生：** 不做 `git commit`；跑 `unittest` 带 `PYTHONDONTWRITEBYTECODE=1`，不留 `__pycache__`。

## Review Focus

1. **叠补丁或残留旧尾句**（旧末句未原地替换，残留「自己能答、能裁的照旧」或「选型、口径、拍板」）→ Task 1 的 `assertNotIn` 钉死。
2. **派单半句缺失或泄露至非统筹官产物**（探针缺失，或泄露到其余八份章程、`manifest.json`、`README.md`、`role-roster.md`）→ Task 1 对九岗与外围三文件的 `assertIn`/`assertNotIn` 钉死。
3. **定稿句走样、含换行或破坏 `positioning` 前文 / `description`** → Task 2 Step 3 源级校验（无换行、总长 251 字、末尾精确匹配）与 `tests/run-all.sh`（含 `test_readme.py`）钉死。
4. **手改 `seats/**`、漏重建或误产多余文件**（如 `seats/standalone/`）→ Task 2 Step 2 的 `build.py --check` 与 Step 3 的 `git diff`/`git status` 钉死。
5. **运行期未重读新章程或明示直聊未放行**（已开统筹官会话需新开或 `/clear` 生效，两条运行路径无法静态自动化）→ 验收 5 由调用方在安装后新开统筹官会话人工抽查。

---

### Task 1: 更新统筹官隔离测试锚点（先红）

**Role:** 开发工程师（测试代码改动）

**Files:**
- Modify: `tests/test_isolation_and_harnesses.py:558-574`

**Interfaces:**
- Consumes: `ROLE_IDS`（`tests/_shared.py`）、`MORTISE_ROOT`、磁盘产物 `seats/orca/<rid>/.agents/skills/using-mortise/SKILL.md` 及外围三文件。
- Produces: `IsolationAndHarnessIntegrationTests.test_coordinator_charter_alone_carries_decision_request_discipline`——锁定统筹官章程含 `("只有业主答得了的问题", "随回件", "不在派工会话里问")` 且不含 `("自己能答、能裁的照旧", "选型、口径、拍板")`，其余八份章程与 `manifest.json`、`README.md`、`role-roster.md` 均不含三探针词（不锁整句）。Task 2 改写后的统筹官章程须满足本契约。

- [x] **Step 1: 原地改写 `tests/test_isolation_and_harnesses.py:558-574`**

```python
    def test_coordinator_charter_alone_carries_decision_request_discipline(self):
        """统筹官章程（且仅统筹官）含收发一体转达纪律关键词且无旧尾句残留；探针词不落其他产物。"""
        keywords = ("只有业主答得了的问题", "随回件", "不在派工会话里问")
        for rid in ROLE_IDS:
            charter = (
                MORTISE_ROOT / "seats/orca" / rid / ".agents/skills/using-mortise/SKILL.md"
            ).read_text(encoding="utf-8")
            if rid == "coordinator":
                for kw in keywords:
                    self.assertIn(kw, charter, f"{rid} 缺 {kw}")
                for retired in ("自己能答、能裁的照旧", "选型、口径、拍板"):
                    self.assertNotIn(retired, charter, f"{rid} 残留旧尾句 {retired}")
            else:
                for kw in keywords:
                    self.assertNotIn(kw, charter, f"{rid} 不应含 {kw}")
        for stray in (
            MORTISE_ROOT / "seats/orca/manifest.json",
            MORTISE_ROOT / "README.md",
            MORTISE_ROOT / "seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md",
        ):
            text = stray.read_text(encoding="utf-8")
            for kw in keywords:
                self.assertNotIn(kw, text, f"{stray.name} 不应含 {kw}")
```

- [x] **Step 2: 运行验证并确认失败（红）**

Run:
```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest \
  test_isolation_and_harnesses.IsolationAndHarnessIntegrationTests.test_coordinator_charter_alone_carries_decision_request_discipline -v
python3 scripts/build.py --check
```
Expected: 单测 FAIL（报 `coordinator 缺 随回件`）；`build.py --check` 退出 0。

**Commit:** test: 统筹官章程隔离测试补验派单半句关键词与旧尾句退役

---

### Task 2: 改写统筹官 `positioning` 末句、重建 `seats/` 并全套验绿

**Role:** 技能编写师（章程文本源改动与构建验证）

**Files:**
- Modify: `src/roles.json:7`（`coordinator.positioning` 末句原地替换）
- Generate（构建生成，严禁手改）: `seats/orca/coordinator/.agents/skills/using-mortise/SKILL.md`

**Interfaces:**
- Consumes: Task 1 测试契约 `test_coordinator_charter_alone_carries_decision_request_discipline`；`scripts/build.py`（无参构建、`--check`）；`tests/run-all.sh`。
- Produces: 无下游任务；产出即本需求可交付终态。

- [ ] **Step 1: 原地替换 `src/roles.json:7` 中 `coordinator.positioning` 末句**

将末尾自「隔离派工的回件里，」起至句末的原 69 字旧句，同行原地替换为 Global Constraints 中的 64 字定稿句；`positioning` 前文、其余字段与其余八岗逐字不变（替换后 `positioning` 总长 251 字、无换行）。

- [ ] **Step 2: 重建 `seats/` 并做零漂移校验**

Run:
```bash
python3 scripts/build.py && python3 scripts/build.py --check
```
Expected: 退出 0；stdout 含 `构建完成：9 个岗位包` 与 `check 通过`。

- [ ] **Step 3: 运行全套验证并确认通过**

Run:
```bash
python3 -c '
import json
from pathlib import Path
roles = json.loads(Path("src/roles.json").read_text(encoding="utf-8"))["roles"]
pos = next(r for r in roles if r["id"] == "coordinator")["positioning"]
assert "\n" not in pos and len(pos) == 251 and pos.endswith("收到当次转成业主看得见的决定请求。")
print("source OK")
'
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest \
  test_isolation_and_harnesses.IsolationAndHarnessIntegrationTests.test_coordinator_charter_alone_carries_decision_request_discipline -v
bash tests/run-all.sh
git diff --name-only main -- src/ tests/ seats/
git status --short
```
Expected: `source OK`；单测 OK（从红转绿）；`tests/run-all.sh` 退出 0 且含 `ALL GREEN`（覆盖零漂移、七条净化红线、会话路由词、`standalone` 零 `orca`、`test_readme.py`）；`git diff --name-only main -- src/ tests/ seats/` 恰为 `src/roles.json`、`tests/test_isolation_and_harnesses.py`、`seats/orca/coordinator/.agents/skills/using-mortise/SKILL.md` 三文件，无多余未跟踪产物（验收 1–4 全通过；验收 5 人工抽查归调用方）。

**Commit:** feat: 统筹官章程末句改写为派单必带回路句
