# Bot 标识与发现·缺陷修复批（BUG-009..013）Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** 修掉 BUG-009..013 五条次要缺陷：新旧并存时不再建议改名、更新器 `--json` 透传三键与 duplicate 渲染兜底、R6 豁免注释如实、test_readme 节体切片锁、安装器两形态直接用例；README/注释/测试断言一并同步。

**Architecture:** 判定、退出码、JSON 形状一概不动，只加话术分支、渲染兜底、注释与测试锁。并存判定消费安装器既有 `alreadyBuilt` 键（install.py:741 已输出，安装器 JSON 无需扩）；并存话术常量只落 update.py（安装器仅有短状态行）。任务按文件面切，串行由统筹官调度；Task 2/3 同文件但改动块不相交。

**Tech Stack:** Python 3 标准库（unittest + 子进程桩）、bash（`tests/run-all.sh`），零第三方依赖。

**Spec:** `docs/mortise/2026-12-31_Bot标识与发现/spec.md`（基线 `assets/归档-2026-12-31/spec.md`，先读 spec「基线与取代」表）。计划以 spec 为论证起点，两份都读。

## 范围与报备

- spec 改动清单六个文件之外，本计划增补 `tests/test_update.py`：验收 1/2 的更新器侧断言（「要你动手」并存话术、`res` 三键）只能落在既有更新器套件，spec 的 BUG-013 并存断言「要你动手不含改名建议」即指此——已报备统筹官。
- 全文行号以 BASE=efbf201 为准；任务串行执行时行号可能漂移，以锚点文本定位。

## Global Constraints

- 判定、退出码、`install --json` 形状、`.install-state.json` 一概不变（spec 非目标）；`legacyNamed`/`misspelledNames`/`duplicates` 条目形状不变。
- 既有四条话术常量（`RENAME_NEXT_STEP`、`RENAME_STALE_NEXT_STEP`、`MISSPELLED_NAME_NEXT_STEP`、`DUPLICATE_NAME_NOTICE`）逐字不动；install.py/update.py 逐字同源关系由既有测试锁着，本批不碰。
- 并存条目归「待改名」类：kind 仍 `"rename"`、前缀仍 `f"{name} Bot："`、首行计数「待改名 M」口径不变；话术不区分「章程是旧句」。
- BUG-010 只改注释，不动任何测试行为；BUG-012/013 只加测试锁与 README 一段，不改实现。
- 本批不碰：`src/`、`scripts/build.py`、`tests/test_install.py` 与 `tests/test_readme.py` 以外的其余既有用例断言。
- 双线同树协议（统筹官调度）：① 入库只用显式路径（`git add <path>`，禁 `git add -A`/`git add .`）；② 打包/交付避让另一条线的文件面（本批文件面＝下方任务清单所列）；③ 跑 `build --check`/全量回归前看 `src/` 是否净——本批不改 `src/`，若树上另有未入库改动（如 `2026-12-31_基本原则/`），不 add、报统筹官。
- 写码角色默认不提交：各任务 `**Commit:**` 只是建议文案，入库时机与授权由统筹官定。

## Review Focus

- 更新器 `--json` 下游拿到 duplicate 条目缺 `id`/`count`（状态文件被手改或外来写入）→ 话术渲染不出 `None`、条目照常出——钉在 Task 1 缺字段用例。
- 旧安装器输出缺三键（新旧脚本次序颠倒）→ `res` 三键按 `[]`、无事项不报错——钉在 Task 1 缺键断言与既有 `test_missing_three_keys_means_no_new_items_and_no_error`。
- 已手动建了带前缀新 Bot 的业主读 README 改名指南 → 不再被引去改名撞重名，且成因有交代——钉在 Task 5 节体内并存 needle。
- 并存且业主一时不删 → 话术说清「一时不删不影响使用」与两条路各自的代价——钉在 Task 1 并存话术 needle 集。
- 旧名 Bot `specialty` 为 `None`/空串 → 落第④档出卡、`legacyNamed` 为空（视为别人的 Bot）——钉在 Task 3 直接用例。

---

### Task 1: 更新器并存话术 + `--json` 三键透传 + duplicate 兜底（BUG-009 更新侧、BUG-011）

**Files:**
- Modify: `scripts/update.py`（常量区 `DUPLICATE_NAME_NOTICE` 之后、`build_todo` legacyNamed 循环 ：275-284 与 duplicates 循环 ：298-309、res 赋值区 ：526-531）
- Test: `tests/test_update.py`（`UpdaterNameIssueTests` 增四用例；`JSON_FULL_FIELDS` 增三键）

**Interfaces:**
- Consumes: 安装器 `--json` 既有键 `alreadyBuilt`（岗位 id 列表）、`legacyNamed`、`misspelledNames`、`duplicates`——install.py 现状已输出，本任务对 install.py 零改动。
- Produces: ① `update --json` 顶层三键 `legacyNamed`/`misspelledNames`/`duplicates`（与 `install --json` 同名同形，缺键 `[]`）；② update.py 模块常量 `LEGACY_REDUNDANT_NEXT_STEP`（含 `{correct}` 占位符，`.format(correct=...)` 用法同既有话术）；③ todo 并存分支：`legacyNamed` 条目且 `id ∈ alreadyBuilt` 时话术换并存句。

- [ ] **Step 1: 写失败测试**（`tests/test_update.py`，`UpdaterNameIssueTests` 内；`JSON_FULL_FIELDS` 元组加 `"legacyNamed"`, `"misspelledNames"`, `"duplicates"` 三行）

```python
def test_coexistence_legacy_entry_uses_redundant_wording(self):
    doc, plain = self._run_json_and_plain(
        {
            "alreadyBuilt": ["coordinator"],
            "legacyNamed": [
                {"id": "coordinator", "name": "统筹官", "charterStale": False}
            ],
        }
    )
    self.assertEqual([item["kind"] for item in doc["todo"]], ["rename"])
    text = doc["todo"][0]["text"]
    self.assertTrue(text.startswith("Mortise·统筹官 Bot："), text)
    for needle in (
        "删到只剩一个",
        "丢旧 Bot 的聊天记录与记忆",
        "下次更新按「待改名」提示改名",
        "什么都不丢",
        "一时不删不影响使用",
    ):
        self.assertIn(needle, text)
    self.assertNotIn(self.installer.RENAME_NEXT_STEP, text)
    self.assertNotIn(self.installer.RENAME_STALE_NEXT_STEP, text)
    self.assertNotIn("请在 Orca 界面把它改名为", text)
    self.assertIn("待改名 1；重名 0", plain.stdout)

def test_coexistence_wording_ignores_charter_stale(self):
    kw = {"alreadyBuilt": ["coordinator"]}
    stale = self._run_json_and_plain(
        {**kw, "legacyNamed": [{"id": "coordinator", "name": "统筹官", "charterStale": True}]}
    )[0]
    fresh = self._run_json_and_plain(
        {**kw, "legacyNamed": [{"id": "coordinator", "name": "统筹官", "charterStale": False}]}
    )[0]
    self.assertEqual(stale["todo"][0]["text"], fresh["todo"][0]["text"])

def test_json_res_carries_three_name_lists_and_defaults_empty(self):
    doc, _ = self._run_json_and_plain(
        {
            "legacyNamed": [{"id": "analyst", "name": "需求梳理师", "charterStale": True}],
            "misspelledNames": [{"id": "ux-designer", "name": "mortise·UX 设计师"}],
            "duplicates": [{"id": "coordinator", "name": "Mortise·统筹官", "count": 2}],
        }
    )
    self.assertEqual(doc["legacyNamed"], [{"id": "analyst", "name": "需求梳理师", "charterStale": True}])
    self.assertEqual(doc["misspelledNames"], [{"id": "ux-designer", "name": "mortise·UX 设计师"}])
    self.assertEqual(doc["duplicates"], [{"id": "coordinator", "name": "Mortise·统筹官", "count": 2}])
    doc2, _ = self._run_json_and_plain({})
    self.assertEqual(doc2["legacyNamed"], [])
    self.assertEqual(doc2["misspelledNames"], [])
    self.assertEqual(doc2["duplicates"], [])

def test_duplicate_entry_missing_id_and_count_renders_without_none(self):
    doc, plain = self._run_json_and_plain({"duplicates": [{"name": "Mortise·统筹官"}]})
    self.assertEqual([item["kind"] for item in doc["todo"]], ["duplicate"])
    self.assertNotIn("None", doc["todo"][0]["text"])
    self.assertNotIn("None", plain.stdout)
    self.assertIn("重名", doc["todo"][0]["text"])
```

- [ ] **Step 2: 跑测试确认失败**

Run: `python3 -m unittest discover -s tests -p "test_update.py"`
Expected: FAIL/ERROR——并存用例缺「删到只剩一个」、res 用例 `KeyError: 'legacyNamed'`、缺字段用例渲染出 `None`。

- [ ] **Step 3: 实现 `scripts/update.py`**

- 常量区追加 `LEGACY_REDUNDANT_NEXT_STEP`（`{correct}` 占位；话术措辞构建者定，但须逐字含 Step 1 的五个 needle，语义照 spec 方案 1：新名已建派活认新名、旧名多余删到只剩一个、两条路各自代价、一时不删不影响使用）。
- `build_todo` 开头取 `built_ids = set(inst.get("alreadyBuilt") or [])`；legacyNamed 循环内并存分支：`rid in built_ids` 时 text 用 `LEGACY_REDUNDANT_NEXT_STEP.format(correct=...)`（correct 取法与既有分支同源），否则维持原 `RENAME_STALE_NEXT_STEP`/`RENAME_NEXT_STEP` 两分支。
- duplicates 循环：对 `entry.get("id")` 与 `entry.get("count")` 渲染前兜底（缺省策略构建者定：省略计数或取缺省值），话术不得出现 `None`。
- res 赋值区（:531 计算之后）：`res["legacyNamed"] = legacy_named`、`res["misspelledNames"] = misspelled`、`res["duplicates"] = duplicates`。

- [ ] **Step 4: 跑测试确认通过**

Run: `python3 -m unittest discover -s tests -p "test_update.py"`
Expected: OK（既有话术常量同源、顺序/计数、缺键过滤用例全部继续绿）。

**Commit:** fix(update): BUG-009/011——并存旧名话术改「旧名多余」，--json 透传三键，duplicate 兜底

### Task 2: 安装器并存 dry-run 行（BUG-009 安装侧）

**Files:**
- Modify: `scripts/install.py:454`（`phase_offer` 内 legacy_bot 的 dry-run 行，`exact_count` 已在作用域内）
- Test: `tests/test_install.py`（`InstallerFourTierTests.test_new_and_legacy_together_counts_built_and_still_flags_legacy`，替换其中一行断言）

**Interfaces:**
- Consumes: 无跨任务接口（夹具即并存形态：`bots_fixture() + [{"name": "统筹官", "specialty": OLD_COORDINATOR_CHARTER}]`）。
- Produces: 无——JSON 键、`offer_status`、退出码一概不变（并存时岗位状态仍由第①档定，:495 的 `STATUS_LEGACY_RENAME` 赋值只在无精确命中时到达，不动）。

- [ ] **Step 1: 改失败断言**——并存用例里把 `self.assertIn("跳过出卡：统筹官（旧名待改名）", plain.stdout)` 替换为：

```python
self.assertIn("跳过出卡：统筹官（旧名多余）", plain.stdout)
self.assertNotIn("旧名待改名", plain.stdout)
```

- [ ] **Step 2: 跑测试确认失败**

Run: `python3 -m unittest discover -s tests -p "test_install.py"`
Expected: FAIL with "旧名多余' not found"。

- [ ] **Step 3: 实现 `scripts/install.py:454` 分支**

```python
if ctx.dry_run:
    if exact_count:
        ctx.say(f"跳过出卡：{legacy_bot['name']}（旧名多余）")
    else:
        ctx.say(f"跳过出卡：{legacy_bot['name']}（旧名待改名）")
```

- [ ] **Step 4: 跑测试确认通过（含仅旧名形态回归）**

Run: `python3 -m unittest discover -s tests -p "test_install.py"`
Expected: OK——`test_legacy_name_with_fresh_charter_pends_rename_and_never_cards` 等仅旧名用例继续绿（归档稿话术与验收 2 不变）。

**Commit:** fix(install): BUG-009——并存形态 dry-run 行改「旧名多余」，不再叫业主改名

### Task 3: 安装器两形态直接用例（BUG-013，纯增测试，实现不动）

**Files:**
- Test: `tests/test_install.py`（`InstallerFourTierTests` 增两用例）
- Modify: 无

**Interfaces:**
- Consumes: 既有夹具 `bots_fixture(overrides=...)`、`repo_paths`、`BOT_NAME_PREFIX`、`json_out`。
- Produces: 无。

- [ ] **Step 1: 写两用例**（行为已正确，属防回归钉子，预期直接绿）

```python
def test_legacy_name_with_none_or_empty_specialty_falls_to_card(self):
    root = self.make_fixture()
    bots = bots_fixture(overrides={
        "analyst": {"name": "需求梳理师", "specialty": None},
        "developer": {"name": "开发工程师", "specialty": ""},
    })
    self.make_stub(repos=repo_paths(root), bots=bots)
    proc = self.run_install(["--json"], in_chat=True)
    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
    creates = self.bot_create_calls()
    self.assertEqual(len(creates), 2, str(creates))
    self.assertIn(BOT_NAME_PREFIX + "需求梳理师", creates[0])
    self.assertIn(BOT_NAME_PREFIX + "开发工程师", creates[1])
    doc = self.json_out(proc)
    self.assertEqual(doc["legacyNamed"], [])
    self.assertEqual(doc["misspelledNames"], [])
    self.assertEqual(doc["offered"], ["analyst", "developer"])
    plain = self.run_install(["--dry-run"], in_chat=True)
    self.assertIn("[将出卡] " + BOT_NAME_PREFIX + "需求梳理师", plain.stdout)
    self.assertIn("[将出卡] " + BOT_NAME_PREFIX + "开发工程师", plain.stdout)
    self.assertNotIn("旧名待改名", plain.stdout)

def test_misspelled_variant_with_space_before_separator_never_cards(self):
    root = self.make_fixture()
    bots = bots_fixture(overrides={"coordinator": {"name": "mortise ·统筹官"}})
    self.make_stub(repos=repo_paths(root), bots=bots)
    plain = self.run_install(["--dry-run"], in_chat=True)
    self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
    self.assertIn("跳过出卡：mortise ·统筹官（名字拼写不符）", plain.stdout)
    self.assertNotIn("[将出卡]", plain.stdout)
    doc = self.json_out(self.run_install(["--dry-run", "--json"], in_chat=True))
    self.assertEqual(
        doc["misspelledNames"], [{"id": "coordinator", "name": "mortise ·统筹官"}]
    )
    self.assertEqual(doc["legacyNamed"], [])
    self.assertEqual(doc["offered"], [])
```

- [ ] **Step 2: 跑测试确认通过**

Run: `python3 -m unittest discover -s tests -p "test_install.py"`
Expected: OK。若红＝现行实现与 spec 断言的行为不符：停下报统筹官，不得改实现硬凑。

**Commit:** test(install): BUG-013——空 specialty 旧名出卡与分隔符前侧空白拼写不符两形态直接用例

### Task 4: R6 豁免注释如实（BUG-010，只改注释）

**Files:**
- Modify: `tests/test_isolation_and_harnesses.py:184-186`（注释三行）

**Interfaces:** 无跨任务接口；零行为改动。

- [ ] **Step 1: 注释改为**（措辞照 spec 方案 2）

```python
# R6 豁免（需求 20261231115020）：非统筹官岗位包的渲染章程带「向其他岗位派活」
# 节，节点名统筹官寻路与 orchestration reply 规则——整份章程文件豁免 R6；
# R1–R5 仍直接覆盖 seats 下的渲染章程；平台词扫描只扫 src/，
# 渲染产物经 scripts/build.py --check 逐字节同步，等价覆盖。
```

- [ ] **Step 2: 核验注释落位**

Run: `grep -c '照旧全覆盖（含这些文件）' tests/test_isolation_and_harnesses.py; grep -c '平台词扫描只扫 src/' tests/test_isolation_and_harnesses.py`
Expected: `0` 与 `1`。

- [ ] **Step 3: 跑套件确认零行为差异**

Run: `python3 -m unittest discover -s tests -p "test_isolation_and_harnesses.py"`
Expected: OK。

**Commit:** docs(tests): BUG-010——R6 豁免注释按实际扫描范围陈述（平台词只扫 src/）

### Task 5: README 并存段 + 节体切片锁（BUG-012 + 文档同步）

**Files:**
- Modify: `README.md:78-81`（「旧版已装怎么改名」节内补并存一段）
- Modify: `tests/test_readme.py:124-137`（用例改节体切片断言并扩 needle；模块级加 `_section` 助手）

**Interfaces:**
- Consumes: 无。
- Produces: `tests/test_readme.py` 模块级 `_section(text: str, heading: str) -> str`（标题行起至下一 `## ` 标题行前的切片；标题缺失抛 `AssertionError`）——本文件内复用，无跨任务接口。

- [ ] **Step 1: 先改测试（失败测试）**——`test_readme_has_legacy_rename_guide_section` 改为切片断言，needle 在既有 7 个上扩并存 4 组：

```python
def _section(text: str, heading: str) -> str:
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == heading)
    end = next(
        (j for j in range(start + 1, len(lines)) if lines[j].startswith("## ")),
        len(lines),
    )
    return "\n".join(lines[start:end])
```

用例体：保留 `self.assertIn("## 旧版已装怎么改名", text)`（节缺失时标题断言先红），其余改为：

```python
section = _section(text, "## 旧版已装怎么改名")
for needle in (
    "Orca 界面改名", "什么都不丢", "完全一致", "U+00B7", "首尾不带空格",
    "拼不一致会提示", "改不了名也不影响使用",
    "留一个", "别再把旧 Bot 改成同名", "会重名",
    "重名只会来自手动新建撞上已有 Bot", "安装器已堵住重复出卡",
):
    self.assertIn(needle, section, needle)
```

- [ ] **Step 2: 跑测试确认失败**

Run: `python3 -m unittest discover -s tests -p "test_readme.py"`
Expected: FAIL with "别再把旧 Bot 改成同名"（README 尚无并存段）。

- [ ] **Step 3: README 节内补并存一段**（现有段落之后、`## 本地台账看板` 之前，两句）

```markdown
已手动建了带前缀新 Bot 的：同岗位的旧 Bot 与它重复，旧 Bot 留一个就行，别再把旧 Bot 改成同名（会重名）。重名只会来自手动新建撞上已有 Bot——照上面改名提示走不会重名，安装器已堵住重复出卡。
```

- [ ] **Step 4: 跑测试确认通过**

Run: `python3 -m unittest discover -s tests -p "test_readme.py"`
Expected: OK。

- [ ] **Step 5: 变红验证（验收 3，验后还原）**——临时把并存段整体挪到 `## 本地台账看板` 标题之后

Run: `python3 -m unittest discover -s tests -p "test_readme.py"`
Expected: FAIL（needle 存在于全文但不在节内——证明切片锁有效）。还原后再跑：OK。

**Commit:** docs(readme): BUG-012/文档同步——README 并存两句入节，test_readme 锁节体切片

### Task 6: 全量回归与验收走查

**Files:**
- Modify: 无（只跑验证；交付清单供统筹官显式路径入库）

- [ ] **Step 1: 全量回归**

Run: `bash tests/run-all.sh`（含 `build --check`；跑前按双线协议确认 `src/` 净）
Expected: 末行 `ALL GREEN`（验收 4）。

- [ ] **Step 2: 验收 1–5 逐条走查并记录证据**

1. 验收 1：Task 1 并存话术用例 + Task 2 dry-run 断言；仅旧名形态话术不变由既有用例继续绿证明。
2. 验收 2：Task 1 三键透传、缺键 `[]` 与缺字段无 `None` 用例。
3. 验收 3：Task 5 步骤 2 与步骤 5 的红绿记录。
4. 验收 4：Task 3 两用例绿 + 步骤 1 全量绿。
5. 验收 5：Task 4 grep 结果 + Task 5 节体 needle 全命中。

- [ ] **Step 3: 交付清单核对**

Run: `git status --porcelain`
Expected: 仅含 `scripts/update.py`、`scripts/install.py`、`tests/test_update.py`、`tests/test_install.py`、`tests/test_isolation_and_harnesses.py`、`tests/test_readme.py`、`README.md` 及本需求夹文档；树上另一线的未入库改动（如 `2026-12-31_基本原则/`）不 add、报统筹官。

**Commit:** —（本任务无改动；入库由统筹官按显式路径执行）
