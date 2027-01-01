# 权限体检口径修正 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪。

**Goal:** `build.py --check` 对产物只比字节内容与可执行位（owner 位），不再比任何文件其余权限位与任何目录模式；build 写出定值 0644/0755 原样保留。

**Architecture:** 体检口径与 git 的携带能力对齐（内容＋可执行位），任何 umask 下检出自洽；权限执法收回 build 写出那一刻。改动集中在 `check_project`（比对收敛）、`build_project`（顺手补 seats/ 根 chmod）与 `tests/test_build.py`（口径跟改＋两条回归）。

**Tech Stack:** Python 3 标准库（stat/pathlib/unittest），bash（tests/run-all.sh）。

**Spec:** docs/mortise/2027-01-02_权限体检口径修正/spec.md（执行者两份都读；本计划行号均指改前文件）

## Global Constraints

- 改动面仅 `scripts/build.py`、`tests/test_build.py`；`seats/` 不重建、内容不变，其余零改动（验收 4 按此核对）。
- 「可执行位」全文只有一个定义：git 记录的那一位，即 owner 执行位（`stat.S_IXUSR`）。
- 写出定值不改：`PRODUCT_DIR_MODE = 0o755`（build.py:54）、`PRODUCT_FILE_MODE = 0o644`（build.py:55）及写出 chmod（:483-486）原样保留（反目标 3；test_fixture_build_generates_seats_with_pinned_modes（:63）与 test_standalone_products_pinned_modes（:627）两个钉模式用例必须保持绿）。
- 扫描口径不动：符号链接、`__pycache__`、多余文件/目录、旧产物（LEGACY_PRODUCT_PATHS）照现行。
- 报错文案不锁；新文件漂移标签钉为 `漂移(可执行位)`，测试断言与之一致。
- 本 worktree 受 BUG-018（umask 002）影响：**任何提交前**先 `python3 scripts/build.py` 再 `chmod 755 seats`，`--check` 通过后提交。
- AGENTS.md、README、docs 不改；不加「新 worktree 先跑 build」的文档要求或钩子（非目标）。

## Review Focus

- 新 worktree umask 002 检出形态（文件 0664、目录 0775）：期待 `--check` 绿 → Task 2 新增回归测试钉死。
- 产物文件被 `chmod +x`：期待 `--check` 退出 1 并点名 → Task 1 保留的 chmod 0755 用例钉死。
- 产物目录被 `chmod 0777`：期待 `--check` 不报 → Task 2 翻转用例钉死。
- 已存在的 `seats/` 根为 0775：期待 build 后回到 0755 → Task 3 预置用例钉死。
- 只删一半比对（目录分支删了、seats/ 根没删，或反向）：期待本 worktree 直接 `--check` 退出 0 → Task 4 验收 1 实测钉死。

---

### Task 1: check_project 文件分支只比可执行位

**Files:**
- Modify: `scripts/build.py:542-546`
- Test: `tests/test_build.py:366`（注释）、`:389`（断言）

**Interfaces:**
- Produces: `check_project(root: Path, target: str = "orca") -> list[str]` 文件分支仅在标签 `漂移(可执行位)` 下报 owner 执行位与写出定值不一致；Task 2 的 umask 回归与 Task 4 验收 2 消费「该标签出现即退出 1」。

- [x] **Step 1: 改测试（先红）**：test_build.py:366 注释「文件权限漂移」改「文件可执行位漂移」；:389 断言子串 `"漂移(文件权限)"` 改 `"漂移(可执行位)"`。
- [x] **Step 2: 跑该用例验证失败**

Run: `python3 -m unittest tests.test_build.BuildAndHarnessTests.test_check_detects_byte_drift_stray_files_caches_and_legacy_products -v`
Expected: FAIL 于 :389（旧实现只报 `漂移(文件权限)`）

- [x] **Step 3: 实现可执行位比对**（build.py:542-546，`mode` 取值行保留）：

```python
            if bool(mode & stat.S_IXUSR) != bool(PRODUCT_FILE_MODE & stat.S_IXUSR):
                issues.append(
                    f"漂移(可执行位): {rel}"
                    f"（写出定值 {oct(PRODUCT_FILE_MODE)}，实际 {oct(mode)}）"
                )
```

- [x] **Step 4: 跑该用例验证通过**

Run: 同 Step 2
Expected: PASS

**Commit:** fix(build): --check 文件只比内容与可执行位

### Task 2: 目录退出权限比对＋新口径表述＋umask 002 回归

**Files:**
- Modify: `scripts/build.py:517-522`（check_project docstring）、`:552-555`（seats/ 根）、`:574-577`（目录分支）
- Test: `tests/test_build.py:391`（注释）、`:396-399`（翻转收尾）、新增 umask 回归方法

**Interfaces:**
- Consumes: Task 1 的 `漂移(可执行位)` 标签（本任务测试不再依赖任何权限标签）。
- Produces: `check_project` 目录零比对契约——目录任何模式都不产生 issue；Task 4 验收 1/2 消费。

- [x] **Step 1: 改测试（先红）**：
  - :391 注释改「旧产物目录（含悬空软链）要报；目录权限不再比。」
  - :396-399 四行改两行（0777 后直接全绿断言，尾随重建删去）：

```python
            (root / "seats/orca/reviewer/.agents/skills").chmod(0o777)
            self.assertEqual(build.check_project(root), [])
```

  - 紧随该用例后新增回归方法：

```python
    def test_check_tolerates_umask_002_checkout_modes(self):
        """umask 002 检出形态（文件 0664、目录 0775）不算漂移。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root)
            for p in (root / "seats").rglob("*"):
                p.chmod(0o775 if p.is_dir() else 0o664)
            (root / "seats").chmod(0o775)
            self.assertEqual(build.check_project(root), [])
```

- [x] **Step 2: 跑这两个用例验证失败**

Run: `python3 -m unittest tests.test_build.BuildAndHarnessTests.test_check_detects_byte_drift_stray_files_caches_and_legacy_products tests.test_build.BuildAndHarnessTests.test_check_tolerates_umask_002_checkout_modes -v`
Expected: 两个 FAIL（旧实现仍报目录权限）

- [x] **Step 3: 删两处目录权限比对**（软链检查保留）：
  - 删 seats/ 根比对块（:552-555，`target_seat` 起的子树扫描保留）：

```python
        if stat.S_IMODE(seats.stat().st_mode) != PRODUCT_DIR_MODE:
            issues.append(
                f"漂移(目录权限): {seats.relative_to(root).as_posix()}"
                f"（应为 {oct(PRODUCT_DIR_MODE)}，实际 {oct(stat.S_IMODE(seats.stat().st_mode))}）"
            )
```

  - 删目录分支比对块（:574-577，`__pycache__`/多余判断与 `continue` 保留）：

```python
                    elif stat.S_IMODE(path.stat().st_mode) != PRODUCT_DIR_MODE:
                        issues.append(
                            f"漂移(目录权限): {rel}"
                            f"（应为 {oct(PRODUCT_DIR_MODE)}，实际 {oct(stat.S_IMODE(path.stat().st_mode))}）"
                        )
```

- [x] **Step 4: check_project docstring 第二段整段替换为新口径**（消息正文措辞不锁，语义须含：文件只比内容与可执行位、目录不比权限模式、seats/ 根模式检查不再保留）：

```
    返回差异描述列表（空列表代表完全同步）。同时反扫 ``seats/<target>/``
    子树：任何多余文件、多余空目录、符号链接或 ``__pycache__`` 目录，以及
    文件可执行位漂移都记为问题；目录不比权限模式；别的场景目录不算多余。
    LEGACY_PRODUCT_PATHS 里的旧产物目录（含悬空软链）还在也报。开发者在
    tests/ 或 scripts/ 下留下的字节码缓存不在生成物域内，不会误报。
```

  模块 docstring 已核对无权限比对表述，不改。

- [x] **Step 5: 跑这两个用例验证通过**

Run: 同 Step 2
Expected: PASS

**Commit:** fix(build): --check 不再比对目录权限，附 umask 002 检出回归

### Task 3: build 对已存在 seats/ 根补 chmod（顺手项）

**Files:**
- Modify: `scripts/build.py:464`（build_project docstring）、`:490-492`
- Test: `tests/test_build.py:63-68`（test_fixture_build_generates_seats_with_pinned_modes，build 前预置 0775）

**Interfaces:**
- Consumes: `PRODUCT_DIR_MODE`（现值 0o755，不改）。
- Produces: build 后全树（含已存在的 seats/ 根）定值自洽；Task 4 验收 2 的复位依赖「跑一次 build 即回 0644/0755」。

- [x] **Step 1: 改测试（先红）**：在 test_fixture_build_generates_seats_with_pinned_modes 的 make_fixture_root（:65）之后加：

```python
            (root / "seats").mkdir()
            (root / "seats").chmod(0o775)
```

- [x] **Step 2: 跑该用例验证失败**

Run: `python3 -m unittest tests.test_build.BuildAndHarnessTests.test_fixture_build_generates_seats_with_pinned_modes -v`
Expected: FAIL（旧实现不 chmod 已存在根，seats/ 留在 0775）

- [x] **Step 3: 实现**（build.py:490-492，确保存在后无条件 chmod）：

```python
        if not seats_root.exists():
            seats_root.mkdir()
        seats_root.chmod(PRODUCT_DIR_MODE)
```

  build_project docstring（:464）同步：「seats/ 根不存在时先创建；seats/ 根本身与别的场景目录不动；」→「seats/ 根不存在时先创建，已存在也补 chmod 0755；别的场景目录不动；」

- [x] **Step 4: 跑该用例验证通过**

Run: 同 Step 2
Expected: PASS

**Commit:** fix(build): build 对已存在 seats/ 根补 chmod 0755

### Task 4: 全量验收

**Files:** 无新改动，只跑验证（改动面核对见验收 4）。

**Interfaces:**
- Consumes: Task 1–3 全部落地后的工作树。
- Produces: spec 验收判据 1–4 的实测结果。

- [x] **Step 1: 验收 1——权限比对已删实证**：本 worktree 直接跑，不 build、不 chmod 绕法

Run: `python3 scripts/build.py --check`
Expected: 退出 0

- [x] **Step 2: 验收 2——反目标 1/2 实测，随后复位**：

```bash
f=$(find seats/orca -type f | head -1); chmod +x "$f"
python3 scripts/build.py --check; echo "exit=$?"   # 期望 exit=1，stderr 点名该文件
d=$(find seats/orca -type d | head -1); chmod 0777 "$d"
python3 scripts/build.py --check; echo "exit=$?"   # 期望 exit=0
python3 scripts/build.py                            # 复位（含 Task 3 的根补 0755）
```

Expected: 依次 `exit=1`（点名 +x 文件）、`exit=0`；复位后再跑 `--check` 退出 0。

- [x] **Step 3: 验收 3**

Run: `bash tests/run-all.sh`
Expected: 退出 0，含 `ALL GREEN`

- [x] **Step 4: 验收 4**

Run: `git diff --stat`
Expected: 文件清单恰为 `scripts/build.py`、`tests/test_build.py`

**Commit:** 入库由调用方送审安排；提交前按 Global Constraints 走 BUG-018 仪式。
