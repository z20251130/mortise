# 面客断层修复：统筹官转决定请求纪律 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** 在统筹官 `positioning` 末尾逐字追加业主批准的一句纪律（隔离派工的回件里只有业主答得了的问题，收到当次转成业主看得见的决定请求），重建九岗岗位包，全部守卫与测试保持绿。

**Architecture:** 纪律的唯一载体是 `src/roles.json` 中 coordinator 的 `positioning`，经构建器 `ROLE_POSITIONING` 占位符渲染进统筹官章程；测试沿用既有章程断言形态，用全库唯一探针短语断言「统筹官含、其余八份不含」。两个场景（orca、standalone）同源渲染，一并重建保持零漂移。

**Tech Stack:** Python 3 标准库（`scripts/build.py` 声明式构建器、`unittest`）；bash（`tests/run-all.sh`）。

**Spec:** docs/mortise/2026-12-31_面客断层修复/spec.md

## Global Constraints

- 新句逐字为：`隔离派工的回件里，只有业主答得了的问题（选型、口径、拍板）收到当次就转成业主看得见的决定请求，不停在派工会话里等；你自己能答、能裁的照旧。`（69 字）——不增一字、不减一字、不改标点。
- 追加位置：`src/roles.json` 中 `id == "coordinator"` 的 `positioning` 字符串末尾，同行拼接（JSON 单行字符串，句中不得含换行）；`positioning` 其余文字、其余八岗的任何字段逐字不变。
- 只改 `src/roles.json` 与 `tests/test_isolation_and_harnesses.py`；`seats/**` 只准由 `scripts/build.py` 重建，严禁手改；`src/harness/using-mortise.md.tmpl`、`src/bot-charters.json`、`README.md`、任何技能文档与脚本不碰。
- 新句不得含守卫禁词：会话路由词（`--chat`、`home chat`）、七条净化红线（`tests/_shared.py` 的 `FORBIDDEN_PURIFICATION`）、场景名（`orca`、`standalone`）——已逐项对照，零命中。
- 「岗位侧不知回路」是业主明知情接受的留白（spec 非目标 3），不设计任何补救。
- 一句为准：不加第二句、不给章程模板加危险信号表行。
- 测试卫生：跑单测前 `export PYTHONDONTWRITEBYTECODE=1`，不在仓内留 `__pycache__`。

## Review Focus

- 新句被增删改字或标点走样 → 探针断言红（Task 1 Step 1 的 `assertIn` 钉死）。
- 句被误写进模板共用段或另一岗位的 `positioning` → 「其余八份不含」`assertNotIn` 断言红（Task 1 Step 1 钉死）。
- 手改 `seats/**` 或重建遗漏（尤其 standalone 场景漏建，造成被入库的静默漂移）→ `--check` 红（既有 `test_build_check_passes_with_zero_drift` 钉死 orca；Task 1 Step 7 对 standalone 显式 `--check --target standalone` 钉死）。
- 未来改动往句里带入守卫禁词（`--chat`、`home chat`、净化红线词）→ 既有守卫红（`test_readme.py::test_session_routing_tokens_stay_out_of_cross_platform_src` 与七条净化红线测试钉死；Task 1 Step 4 在源级预检一遍）。
- 新句误带换行或拼错字段（写进 `description`/`boundaries`）→ 章程与花名册版式被破坏且无现成测试可见 → Task 1 Step 4 的源级断言钉死（`"\n" not in positioning` 且 `positioning.endswith(SENT)`）。

---

### Task 1: 统筹官 positioning 追加纪律句 + 探针测试 + 双场景重建

**Files:**
- Modify: `src/roles.json:7`（coordinator 的 `positioning` 字符串末尾拼接一句）
- Modify: `tests/test_isolation_and_harnesses.py:548-555`（`test_charter_skill_in_each_seat_demands_final_message_answers` 之后新增一个测试方法）
- Generate（构建器重建，不手改）: `seats/orca/**`、`seats/standalone/**`

**Interfaces:**
- Consumes: `scripts/build.py` CLI（无参构建 orca、`--target standalone`、`--check [--target]`）；`tests/_shared.py` 的 `ROLE_IDS` 九岗元组；既有测试读盘路径 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md`。
- Produces: 无跨任务接口——单任务计划，无后续任务依赖本任务产出。

- [x] **Step 1: 写失败测试**

在 `tests/test_isolation_and_harnesses.py` 的 `test_charter_skill_in_each_seat_demands_final_message_answers` 方法之后、`if __name__ == "__main__":` 之前新增（缩进与相邻方法一致）：

```python
    def test_coordinator_charter_alone_carries_decision_request_discipline(self):
        """统筹官章程（且仅统筹官）含「回件转决定请求」纪律句；探针短语不落其他产物（需求 20261231203726 验收 3）。"""
        keyword = "只有业主答得了的问题"
        for rid in ROLE_IDS:
            charter = (
                MORTISE_ROOT / "seats/orca" / rid / ".agents/skills/using-mortise/SKILL.md"
            ).read_text(encoding="utf-8")
            if rid == "coordinator":
                self.assertIn(keyword, charter, rid)
            else:
                self.assertNotIn(keyword, charter, rid)
        for stray in (
            MORTISE_ROOT / "seats/orca/manifest.json",
            MORTISE_ROOT / "README.md",
            MORTISE_ROOT / "seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md",
        ):
            self.assertNotIn(keyword, stray.read_text(encoding="utf-8"), stray.name)
```

探针短语 `只有业主答得了的问题` 已核实在 `src/`、`seats/`、`README.md`、`tests/` 现无任何出现（梳理师技能里是「只有人类伙伴答得了」，不是同一串），NotIn 断言因此有判别力。

- [x] **Step 2: 跑新测试，确认失败**

Run: `export PYTHONDONTWRITEBYTECODE=1 && python3 -m unittest discover -s tests -p "test_isolation_and_harnesses.py" -v`
Expected: 新方法 FAIL（`AssertionError: coordinator`——现行统筹官章程还没有探针短语）；同模块既有用例（含 `test_build_check_passes_with_zero_drift`）此刻仍全 PASS（`src/` 未动，漂移尚未发生）。

- [x] **Step 3: 在 `src/roles.json` 第 7 行 coordinator 的 `positioning` 末尾拼接新句**

只动这一个字符串的收尾，同行拼接、不换行，引号与缩进不动：

```
（现行结尾）…探路需求经人类同意后委派开发/排障岗位执行并取回结论。",
（改后结尾）…探路需求经人类同意后委派开发/排障岗位执行并取回结论。隔离派工的回件里，只有业主答得了的问题（选型、口径、拍板）收到当次就转成业主看得见的决定请求，不停在派工会话里等；你自己能答、能裁的照旧。",
```

新句逐字取自 spec「详细设计」第 1 条引用块（69 字）；拼接后 positioning 总长 256 字。

- [x] **Step 4: 源级断言（JSON 合法性、位置、禁词）**

Run:
```bash
python3 - <<'EOF'
import json, sys
sys.path.insert(0, "tests")
from _shared import FORBIDDEN_PURIFICATION
SENT = "隔离派工的回件里，只有业主答得了的问题（选型、口径、拍板）收到当次就转成业主看得见的决定请求，不停在派工会话里等；你自己能答、能裁的照旧。"
roles = json.load(open("src/roles.json"))["roles"]
co = [r for r in roles if r["id"] == "coordinator"][0]
assert co["positioning"].endswith(SENT)
assert "\n" not in co["positioning"] and len(co["positioning"]) == 256
assert not [f for f in FORBIDDEN_PURIFICATION if f in SENT]
assert not [t for t in ("--chat", "home chat", "orca", "standalone") if t in SENT.lower()]
assert "答得了" not in "".join(r["positioning"] for r in roles if r["id"] != "coordinator")
print("source invariants OK")
EOF
```
Expected: `source invariants OK`（任何 assert 失败即回改 `src/roles.json`，不得带病进 Step 5）。

- [x] **Step 5: 双场景重建**

Run: `python3 scripts/build.py && python3 scripts/build.py --target standalone`
Expected: 两次均打印 `构建完成：9 个岗位包` 且退出 0；`seats/orca/` 与 `seats/standalone/` 各自原子替换、旧产物不残留。

- [x] **Step 6: 跑本模块测试，确认全过**

Run: `python3 -m unittest discover -s tests -p "test_isolation_and_harnesses.py" -v`
Expected: OK——新方法 PASS，既有用例（零漂移、净化红线、路由词、章程断言）全绿。

- [x] **Step 7: 运行验证并确认通过（spec 验收 1–3）**

Run:
```bash
python3 scripts/build.py && python3 scripts/build.py --check
echo "gate1 exit=$?"
python3 scripts/build.py --check --target standalone
echo "gate1b exit=$?"
bash tests/run-all.sh
echo "gate2 exit=$?"
grep -c '只有业主答得了的问题' \
  seats/orca/coordinator/.agents/skills/using-mortise/SKILL.md \
  seats/standalone/coordinator/.agents/skills/using-mortise/SKILL.md
grep -rl '只有业主答得了的问题' seats README.md | grep -v '/coordinator/'
echo "gate3 strays exit=$?"
```
Expected: `gate1`、`gate1b`、`gate2` 全为 0；gate1 stdout 含 `构建完成：9 个岗位包` 与 `check 通过`，gate2 末行含 `ALL GREEN`；探针短语在两份统筹官章程各命中 1 次；strays 扫描无输出、`exit=1`（grep 无命中即「除统筹官章程外零产物含句」）。spec 验收 4（人工抽查真机会话）由业主执行，不在本任务自动化范围。

**Commit:** feat: 统筹官章程新增「回件转决定请求」纪律（需求 20261231203726）
