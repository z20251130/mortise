# 工作产物落点与 Excalidraw 协作沉淀 Implementation Plan

> **给执行者：** 按调用方选定的方式逐任务实现本计划（逐任务交接或按章节连续实现）。步骤使用复选框（`- [ ]`）语法跟踪；提交由调用方统一安排。

**Goal:** 在 Mortise 章程中确立全岗唯一的工作产物落点规则（需求夹 `assets/` 留档、`tmp/` 自忽略临时夹），同步需求建档脚本与既有措辞，沉淀通用层 + Orca 场景叠加的 `excalidraw-canvas` 技能（含无全局状态零依赖 `scripts/lib.py`），并完成 4 岗配岗、边界句改写、重建与全套验收。

**Architecture:** 落点规则只写入 `src/harness/using-mortise.md.tmpl` 供 9 岗开场共享，忽略规则实现仅在 `src/skills/tracking-requirements/scripts/requirement-track` 的 `cmd_init` 同步创建 `tmp/.gitignore`（`*\n!/.gitignore\n`）。`excalidraw-canvas` 复用现有 `scripts/build.py` 场景叠加机制拆为共享层（`src/skills/excalidraw-canvas/{SKILL.md,scripts/lib.py}`）与 Orca 叠加层（`src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`），零改构建器与看板。

**Tech Stack:** Bash、Python 3 标准库（零第三方依赖）、`unittest`、`scripts/build.py` 声明式构建器、Excalidraw JSON v2（0.18）。

**Spec:** `docs/mortise/2027-01-02_工作产物落点/spec.md`

## Global Constraints

- 改动面严格限定：`src/harness/using-mortise.md.tmpl`、`src/roles.json`、`src/skills/tracking-requirements/scripts/requirement-track`、`src/skills/tracking-requirements/SKILL.md`、`src/skills/designing-ux/SKILL.md`、`src/skills/tracking-issues/SKILL.md`、新建 `src/skills/excalidraw-canvas/{SKILL.md,scripts/lib.py}`、新建 `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`、`tests/test_ledgers_and_board.py`、`tests/test_isolation_and_harnesses.py`、`tests/test_build.py`、新建 `tests/test_excalidraw_canvas.py`、`seats/**`（仅由 `python3 scripts/build.py` 生成，禁止手改）。此外零改动。
- 非目标不动：`scripts/build.py`、`scripts/install.py`、`scripts/update.py`、`README.md`、`src/bot-charters.json`、`viewing-ledger-board`、`orchestrating-plans`、其余 5 个未配岗角色（`reviewer` 与 `auditor` 保持 100% 纯只读）；不引入 `gen.py`；不建 HTML 预览服务；不写跨需求固定目录（`~/桌面/canvas/`）、不挂需求画布或 `/tmp` 兜底。
- 零第三方依赖：`scripts/lib.py` 仅使用 Python 3 标准库；`requirement-track` 仅使用 bash 与既有标准工具。
- 红线与净化零命中：通过七条内容红线（R1–R6；R4b 对非统筹官 8 岗大小写不敏感禁 `worktree`；R6 对非统筹官 8 岗禁 `docs/mortise/`、`统筹官` 等）、`tests/_shared.py` `FORBIDDEN_PURIFICATION`、`TOPOLOGY_FORBIDDEN`（`src/skills/excalidraw-canvas/`）、`LEGACY_WORDS`（`插件根`/`插件路径`/`插件包`/`插件目录`/`（插件 `/`(插件 `）；`src/skills/` 与 `src/harness/` 零场景名（`orca`/`standalone`）与平台专有词（`关联项目`/`SOUL.md`/`seats/orca`，`src/skills/` 另禁 `岗位包`）。
- 占位符与解释器守卫：`src/` 内禁 `<…目录>` / `<…root>` 形态（合法占位仅 `<本技能目录>` / `<真实技能名 技能目录>`；示例路径用 `<绝对路径>`、`<临时截图路径>` 等非 `目录`/`root` 结尾词）；`src/skills/**/*.md` 内 `bash` 围栏中提及 `scripts/` 下随附脚本基名（含 `lib.py`）的命令行须紧随 `bash ` 或 `python3 `（无空白隔开）。
- 规则精简与唯一出处：`using-mortise.md.tmpl` 新增「工作产物落点」节控制在 3–4 行；`!/.gitignore` 全 `src/` 仅命中 `src/harness/using-mortise.md.tmpl` 与 `src/skills/tracking-requirements/scripts/requirement-track` 两份文件；`src/` 零 `/tmp/mortise` 与 `桌面/canvas`；既有技能与角色边界原地改写不叠补丁句。
- 默认不执行任何 Git 写操作（commit/branch/merge/push），改动保持未提交状态交付，入库由调用方安排。

## Review Focus

- `tmp/` 被普通文件占用或不可写时，写入方直接报错停下，绝不退回写需求夹根、仓库根或 `/tmp`（Task 1 章程句断言覆盖；`cmd_init` 拒已存在夹，不会覆写既有同名文件）。
- 读回损坏的 `.excalidraw`（非法 JSON 或缺 `elements` 列表）时，停止并报路径与错误，不覆写损坏文件（Task 3 文档契约断言覆盖）。
- `requirement-track init` 创建 `tmp/` 后写 `tmp/.gitignore` 失败时，必须经 `|| die` 以中文 stderr 非零退出，不静默假成功（Task 1 脚本与非 root 权限测试覆盖）。
- `tmp/` 同时含普通文件、隐藏文件（如 `.hidden`）与多层嵌套子目录时，`git add <需求夹>` 与 `git add -A`（镜像 `review-package --uncommitted`）均仅暂存 `README.md` 与 `tmp/.gitignore`；带被忽略临时物执行 `改名`（`git mv`）须成功且 `tmp/.gitignore` 随夹迁移、临时物不被跟踪（Task 1 测试覆盖）。
- `lib.py` 边界输入：`arrow` 负相对坐标与 `len(points) < 2`、`text("")` 与多行文本、`bind` 重复绑定同箭头 id、`arrow` 不就地改图形入参、`scene` 返回新列表且不改入参 `elements` 元素字段、模块 import 不冻结 `NOW` 且不污染全局 `random` 种子（Task 2 测试覆盖）。

## 文件结构

| 操作 | 路径 | 职责 |
| --- | --- | --- |
| Modify | `src/harness/using-mortise.md.tmpl` | 全岗唯一「工作产物落点」规则（3–4 行） |
| Modify | `src/skills/tracking-requirements/scripts/requirement-track` | `cmd_init` 同步创建 `tmp/` 与自忽略 `tmp/.gitignore`（`*\n!/.gitignore\n`） |
| Modify | `src/skills/tracking-requirements/SKILL.md` | 目录树示意与「建档」段对齐 `tmp/` |
| Modify | `src/skills/designing-ux/SKILL.md:120` | 原地删去与需求夹 `tmp/` 冲突的末尾句 |
| Modify | `src/skills/tracking-issues/SKILL.md:104` | 原地改写 payload 临时目录句为「落点从章程」 |
| Create | `src/skills/excalidraw-canvas/scripts/lib.py` | 零依赖无全局状态 Excalidraw v2 原语库 |
| Create | `src/skills/excalidraw-canvas/SKILL.md` | 平台无关共同画图协作契约与 0.18 格式铁律 |
| Create | `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md` | Orca 专属 `stablyai.orca-excalidraw` 打开/截图/登记提醒/保存不唤醒 |
| Modify | `src/roles.json` | 4 岗追加 `excalidraw-canvas` 并原地改写 4 处边界句（不动 `description`） |
| Modify | `tests/test_ledgers_and_board.py` | 建档 `tmp/.gitignore` 忽略、嵌套/隐藏文件、`git mv` 改名与写失败实测 |
| Create | `tests/test_excalidraw_canvas.py` | `lib.py` 全原语与边界单测 + 技能文档/叠加文件红线与契约单测 |
| Modify | `tests/test_isolation_and_harnesses.py` | `EXPECTED_SKILLS` 更新、场景叠加比对通用化、9 份章程落点要素校验 |
| Modify | `tests/test_build.py` | `standalone` 临时构建校验 `check_project == []`、零 `orca`、无 `editor.md` 与 4 岗交付 |
| Rebuild | `seats/**` | 仅通过 `python3 scripts/build.py` 全量生成 |

**构建者待定项决议（对齐 spec「留给构建者的部分」）：**
1. `using-mortise.md.tmpl`「工作产物落点」节插在 `## 流程优先铁律` 节末与 `## 向其他岗位派活` 节前，精确文案见 Task 1 Step 3。
2. `excalidraw-canvas/SKILL.md` 与 `references/editor.md` 的结构与必含契约见 Task 3 Step 3，遵循最简短原则成文。
3. `scripts/lib.py` 沿用基线色板常量（`INK`、`BLUE`、`ORANGE`、`GREEN`、`RED`、`GRAY`）；新单测独立落在 `tests/test_excalidraw_canvas.py`，`standalone` 场景断言留在 `tests/test_build.py`。

---

### Task 1: 统一落点规则、建档自忽略临时夹与既有措辞收口

**负责岗位：** 开发工程师（`developer`）
**对应 Spec：** 目标 1–3；详细设计 1–3；验收 3–4

**Files:**
- Modify: `src/harness/using-mortise.md.tmpl:34-36`（在 `## 流程优先铁律` 后、`## 向其他岗位派活` 前插入）
- Modify: `src/skills/tracking-requirements/scripts/requirement-track:7,222-223`
- Modify: `src/skills/tracking-requirements/SKILL.md:22-29,93`
- Modify: `src/skills/designing-ux/SKILL.md:120`
- Modify: `src/skills/tracking-issues/SKILL.md:104`
- Test: `tests/test_ledgers_and_board.py`

**Interfaces:**
- Consumes: 现有 `requirement-track` 的 `cmd_init` / `cmd_rename`（`git mv`）与 `die` 错误出口。
- Produces:
  - `using-mortise.md.tmpl` 节标题 `## 工作产物落点`（含 `assets/`、`tmp/`、`tmp/.gitignore`、`*`、`!/.gitignore`）——Task 4 渲染进 9 份章程并断言。
  - `requirement-track init <YYYY-MM-DD_需求名>` 新建 `docs/mortise/<夹名>/tmp/` 及 `tmp/.gitignore`（字节恰为 `b"*\n!/.gitignore\n"`）。

- [x] **Step 1: Write the failing test in `tests/test_ledgers_and_board.py`**

在 `LedgersAndBoardTests` 中新增方法 `test_requirement_track_init_creates_self_ignoring_tmp_and_rename_preserves_it`：

```python
def test_requirement_track_init_creates_self_ignoring_tmp_and_rename_preserves_it(self):
    out = self.run_track("init", "2027-01-02_临时夹验证")
    self.assertEqual(out.returncode, 0, out.stderr)
    folder, rid = out.stdout.strip().split("\t")
    req_dir = self.repo / "docs/mortise" / folder
    tmp_dir = req_dir / "tmp"
    gi = tmp_dir / ".gitignore"
    self.assertTrue(tmp_dir.is_dir())
    self.assertEqual(gi.read_bytes(), b"*\n!/.gitignore\n")

    # 写普通文件、隐藏文件与多层嵌套子目录临时物
    (tmp_dir / "note.txt").write_text("scratch\n", encoding="utf-8")
    (tmp_dir / ".hidden").write_text("h\n", encoding="utf-8")
    nested = tmp_dir / "sub/deep"
    nested.mkdir(parents=True)
    (nested / "shot.png").write_bytes(b"\x89PNG")

    expected = sorted([
        f"docs/mortise/{folder}/README.md",
        f"docs/mortise/{folder}/tmp/.gitignore",
    ])
    self.git("add", f"docs/mortise/{folder}")
    self.assertEqual(
        sorted(self.git("diff", "--cached", "--name-only").splitlines()),
        expected,
    )
    self.git("reset")
    self.git("add", "-A")
    self.assertEqual(
        sorted(self.git("diff", "--cached", "--name-only").splitlines()),
        expected,
    )
    self.git("commit", "-m", "init with self-ignoring tmp")
    self.assertEqual(self.git("status", "--porcelain"), "")

    # 带着被忽略临时物执行 git mv 改名：临时夹忽略文件随夹迁移，临时物仍不被跟踪
    out = self.run_track(rid, "改名:更名临时夹")
    self.assertEqual(out.returncode, 0, out.stderr)
    new_folder = "2027-01-02_更名临时夹"
    new_dir = self.repo / "docs/mortise" / new_folder
    self.assertEqual((new_dir / "tmp/.gitignore").read_bytes(), b"*\n!/.gitignore\n")
    self.assertTrue((new_dir / "tmp/sub/deep/shot.png").is_file())
    self.git("add", "-A")
    tracked = sorted(self.git("ls-files").splitlines())
    self.assertEqual(
        tracked,
        sorted([
            f"docs/mortise/{new_folder}/README.md",
            f"docs/mortise/{new_folder}/tmp/.gitignore",
        ]),
    )
```

同时在同方法末尾补非 root 不可写断言（`if os.geteuid() != 0:` 下将 `docs/mortise` 临时设为 `0o555` 后验证 `init` 非零退出且含中文 stderr，finally 还原 `0o755`）。

- [x] **Step 2: Run test to verify it fails**

Run: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest test_ledgers_and_board.LedgersAndBoardTests.test_requirement_track_init_creates_self_ignoring_tmp_and_rename_preserves_it -v`
Expected: FAIL（`AssertionError: False is not true`，`tmp/` 尚未创建）。

- [x] **Step 3: Implement charter rule, `requirement-track` `cmd_init`, and wording alignments**

1. `src/harness/using-mortise.md.tmpl`：在 `## 流程优先铁律` 节末、`## 向其他岗位派活` 之前插入（共 4 行含空行）：

```markdown
## 工作产物落点

- 随需求留档的材料（含画布、原型、截图等）落需求夹 `assets/`。
- 用完即弃的草稿与中间物（自检截图、临时预览页、临时脚本、payload 等）落需求夹 `tmp/`，不散落到需求夹外或仓库其他位置；写前确保 `tmp/.gitignore` 含 `*` 与 `!/.gitignore`（被 git 忽略），若 `tmp` 被非目录占用或不可写则报错停下，不退回写别处。
```

2. `src/skills/tracking-requirements/scripts/requirement-track`：
   - 头注释 `init` 行（`:7`）同步写明建 `assets/`、`tmp/` 与自忽略 `.gitignore`（注释中**不写** `!/.gitignore`）。
   - `cmd_init`（`:222-223`）同步创建 `"$repo/docs/mortise/$name/tmp"`（失败走 `die`），并以 `printf '*\n!/.gitignore\n' >"$repo/docs/mortise/$name/tmp/.gitignore" || die "无法写入临时夹忽略文件: docs/mortise/$name/tmp/.gitignore"` 写入自忽略文件。
3. `src/skills/tracking-requirements/SKILL.md`：
   - `:28` 改为 `    ├── assets/            # 塞不进正文的材料、历史轮归档` 并新增行 `    └── tmp/               # 临时物（自带 .gitignore，git 忽略）`。
   - `:93` 将「建夹、建卡片（状态待梳理、优先级 P2）与 `assets/`；」原地改写为「建夹、建卡片（状态待梳理、优先级 P2）、`assets/` 与带自忽略 `.gitignore` 的 `tmp/`；」。
4. `src/skills/designing-ux/SKILL.md:120`：原地删去 `；不把任何工作用脚本或临时文件落进调用方仓库`。
5. `src/skills/tracking-issues/SKILL.md:104`：将 `payload 文件用完即弃（放临时目录，别留在账本旁）。` 原地改写为 `payload 文件用完即弃，落点从章程（不留在账本旁）。`。

- [x] **Step 4: Run verification and confirm it passes**

Run: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest test_ledgers_and_board test_skill_wording test_specialist_skills -v && test "$(grep -rlF '!/.gitignore' src/ | sort | paste -sd,)" = "src/harness/using-mortise.md.tmpl,src/skills/tracking-requirements/scripts/requirement-track" && ! grep -rnE '/tmp/mortise|桌面/canvas' src/`
Expected: 全部单元测试 OK（0 failures）；`!/.gitignore` 精确命中上述两文件；`/tmp/mortise|桌面/canvas` 零命中；退出码 0。

**Commit:** feat: unify artifact placement rule and add self-ignoring requirement tmp dir

---

### Task 2: `excalidraw-canvas` 原语库 `scripts/lib.py` 迁移清理与单测

**负责岗位：** 开发工程师（`developer`）
**对应 Spec：** 目标 4（原语库）；方案 4；详细设计 4（`scripts/lib.py`）；反目标 6；验收 6

**Files:**
- Create: `src/skills/excalidraw-canvas/scripts/lib.py`
- Reference (read-only baseline): `docs/mortise/2027-01-02_工作产物落点/assets/excalidraw-canvas/lib.py`
- Test: `tests/test_excalidraw_canvas.py`

**Interfaces:**
- Consumes: Python 3 标准库（`random`, `time`, `unicodedata`）。
- Produces (`src/skills/excalidraw-canvas/scripts/lib.py`):
  - 不可变常量：`FONT = 5`, `LH = 1.25`, `INK = "#1e1e1e"`, `BLUE = "#1971c2"`, `ORANGE = "#e67700"`, `GREEN = "#2f9e44"`, `RED = "#e03131"`, `GRAY = "#868e96"`
  - `sid() -> int`（返回 `1..2**31-1` 正整数）
  - `uid() -> str`（返回不重复元素 id，沿用 `"m%016x"`）
  - `tw(s: str, size: float) -> float`（空串 `0.0`；`east_asian_width` 为 `W`/`F` 计 `size`；空格 `0.3*size`；`"·.,:;'|!()[]-"` 计 `0.36*size`；其余 `0.56*size`）
  - `base(t, x, y, w, h, stroke=INK, bg="transparent", sw=2, style="solid", rough=1, fill="solid", group=None, round_=None, opacity=100) -> dict`（`updated` 实时取 `int(time.time() * 1000)`）
  - `rect(x, y, w, h, stroke=INK, bg="transparent", sw=2, style="solid", rough=1, group=None, sharp=False, opacity=100) -> dict`（`type == "rectangle"`，`roundness` 圆角 `{"type": 3}` / 直角 `None`）
  - `ellipse(cx, cy, d, stroke=INK, bg="transparent", group=None) -> dict`（圆心 `(cx, cy)`、直径 `d`）
  - `text(x, y, s, size=16, color=INK, align="left", group=None, valign="top", family=FONT) -> dict`（`containerId is None`，按 `\n` 拆行算 `w`/`h`）
  - `arrow(start, points, color=INK, sw=2, style="solid", group=None, start_box=None, end_box=None, start_focus=0.0, end_focus=0.0, start_head=None, end_head="arrow", sharp=True) -> dict`（`len(points) < 2` 抛 `ValueError`；默认直角 `None`，`sharp=False` 圆角 `{"type": 2}`；`start_box`/`end_box` 只收 ID 字符串不改图形 `dict`）
  - `bind(box, ar) -> None`（向 `box["boundElements"]` 追加 `{"id": ar["id"], "type": "arrow"}`，同箭头 id 幂等）
  - `scene(elements, *, font_family=FONT, bg="#ffffff") -> dict`（纯组装，返回新 `list(elements)`，不改入参列表或元素；`appState` 含 `gridSize: None`, `viewBackgroundColor: bg`, `currentItemFontFamily: font_family`）

- [x] **Step 1: Write the failing tests in `tests/test_excalidraw_canvas.py`**

新建 `tests/test_excalidraw_canvas.py`（顶部设 `sys.dont_write_bytecode = True`，通过 `importlib.util` 加载 `src/skills/excalidraw-canvas/scripts/lib.py`），包含 `LibTests` 测试类覆盖以下断言：
- `test_no_global_mutable_state_or_seeded_rng`：源码不含 `random.seed(`、`gen.py`、`梳理师`、`Orca`/`orca`、第三方 import；模块无 `E`、`step_box`、`NOW` 属性。
- `test_tw_widths`：`tw("", 16) == 0.0`、`tw("中", 20) == 20.0`、`tw(" ", 10) == 3.0`、`tw(".", 10) == 3.6`、`tw("A", 10) == 5.6`、`"·.,:;'|!()[]-"` 全字符均为 `0.36 * size`。
- `test_rect_and_ellipse_geometry`：`rect(..., sharp=False)` 的 `type == "rectangle"` 且 `roundness == {"type": 3}`；`rect(..., sharp=True)` 的 `roundness is None`；`ellipse(100, 50, 20)` 的 `x == 90, y == 40, width == 20, height == 20` 且可省略 `stroke`/`bg`。
- `test_text_free_multiline_and_empty`：`text` 产出 `containerId is None`、`lineHeight == 1.25`、`fontFamily == 5`；空串 `w == 0.0, h == 16 * 1.25`；多行 `"甲乙\nA."` 的 `w == lib.tw("甲乙", 16)` 且 `h == 2 * 16 * 1.25`。
- `test_arrow_binding_negative_coords_and_validation`：负相对坐标 `points=[(0, 0), (-40, -30)]` 产出 `width == 40, height == 30`；默认 `roundness is None`、`sharp=False` 产出 `{"type": 2}`；`len(points) < 2`（`[]` 与 `[(0, 0)]`）抛 `ValueError`；传 `start_box=b1["id"], end_box=b2["id"]` 不改 `b1["boundElements"]`/`b2["boundElements"]`；调用 `bind(b1, ar)` 两次仅留一条 `{"id": ar["id"], "type": "arrow"}`。
- `test_scene_v2_skeleton_json_and_non_mutation`：`scene(els, font_family=2, bg="#f8f9fa")` 产出 `type == "excalidraw"`, `version == 2`, `appState == {"gridSize": None, "viewBackgroundColor": "#f8f9fa", "currentItemFontFamily": 2}`, `files == {}`；`els.append(...)` 不影响已返回 `s["elements"]`；元素字典无 `fontFamily` 篡改；`json.loads(json.dumps(s, ensure_ascii=False))` 可逆；`uid()` 两次调用不相等、`sid() >= 1`；`base(...)["updated"]` 为正整数毫秒时间戳且调用时计算（`unittest.mock.patch("time.time", side_effect=[1000.0, 2000.0])` 产出 `1000000` 与 `2000000`）。

- [x] **Step 2: Run test to verify it fails**

Run: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest test_excalidraw_canvas.LibTests -v`
Expected: FAIL（`FileNotFoundError` 或模块缺失：`src/skills/excalidraw-canvas/scripts/lib.py` 不存在）。

- [x] **Step 3: Create `src/skills/excalidraw-canvas/scripts/lib.py`**

以基线 `docs/mortise/2027-01-02_工作产物落点/assets/excalidraw-canvas/lib.py` 为底本迁移清理：保留色板与 `FONT`/`LH` 常量，移除 `NOW`、`random.seed(71)`、`E`、`step_box`、历史对话与 `gen.py` 及 `Orca` 注释，修正 `tw` docstring（窄标点 `0.36`），按 Interfaces 补齐 `ellipse` 默认值、`arrow` 的 `sharp=True` 与 `len(points) < 2` 校验、`bind` 幂等去重、`scene` 纯组装、`base` 实时毫秒时间戳；确认仅用标准库且无净化禁词/场景名。

- [x] **Step 4: Run test to verify it passes**

Run: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest test_excalidraw_canvas.LibTests -v`
Expected: PASS（全部 `LibTests` 用例通过，0 failures，且 `src/skills/excalidraw-canvas/scripts/__pycache__` 不存在）。

**Commit:** feat: add stateless stdlib Excalidraw v2 primitives library

---

### Task 3: `excalidraw-canvas` 共享技能文档与 Orca 场景叠加文档

**负责岗位：** 技能编写师（`skill-writer`）
**对应 Spec：** 目标 4（技能与叠加）；详细设计 4（`SKILL.md`）与 5（`references/editor.md`）；反目标 1、3、5

**Files:**
- Create: `src/skills/excalidraw-canvas/SKILL.md`
- Create: `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`
- Test: `tests/test_excalidraw_canvas.py`（追加 `ExcalidrawSkillDocTests`）

**Interfaces:**
- Consumes: Task 1 章程落点规则、Task 2 `src/skills/excalidraw-canvas/scripts/lib.py` 公开接口。
- Produces:
  - 共享技能文档 `src/skills/excalidraw-canvas/SKILL.md`（frontmatter `name: excalidraw-canvas`）
  - 场景叠加文档 `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`（中性相对路径 `references/editor.md`，仅进入 `orca` 目标）

- [x] **Step 1: Add failing doc-contract tests `ExcalidrawSkillDocTests` to `tests/test_excalidraw_canvas.py`**

在 `tests/test_excalidraw_canvas.py` 追加 `ExcalidrawSkillDocTests`，复用 `_shared`（`parse_frontmatter`, `BOOTSTRAP_PREFIX`, `FRONTMATTER_BUDGET`, `FORBIDDEN_FRAGMENTS`, `FORBIDDEN_PURIFICATION`）及 `test_isolation_and_harnesses.redline_hits` / `SCENARIO_NAMES`、`test_skill_wording.LEGACY_WORDS` 与 `test_specialist_skills.TOPOLOGY_FORBIDDEN`：
- `test_skill_md_frontmatter_redlines_and_contract`：
  - `name == "excalidraw-canvas"`、`description.startswith(BOOTSTRAP_PREFIX)`、`len(name) + len(description) <= FRONTMATTER_BUDGET`
  - 零命中 `FORBIDDEN_PURIFICATION`、`TOPOLOGY_FORBIDDEN`、`LEGACY_WORDS`、`SCENARIO_NAMES`（词边界忽略大小写）以及 `插件`、`关联项目`、`SOUL.md`、`岗位包`、`docs/mortise/`、`!/.gitignore`、`<本技能目录>/references/editor.md`
  - 必含契约锚点：`references/editor.md`、`<本技能目录>/scripts/lib.py`、`assets/`、`tmp/`、`isDeleted`、`rectangle`、`{"type": 3}`、`{"type": 2}`、`currentItemFontFamily`、`startBinding`、`endBinding`、`boundElements`、`bind`、`containerId`、`groupIds`、`fontFamily: 5`、`1.25`、`不覆写`、`elements`
- `test_orca_editor_md_redlines_and_contract`：
  - `redline_hits("seats/orca/analyst/.agents/skills/excalidraw-canvas/references/editor.md", text) == []`（确保非统筹官岗位包零 R1–R6 / R4b 命中，严禁 `worktree`、`docs/mortise/`、`统筹官`）
  - 零命中 `FORBIDDEN_PURIFICATION`、`LEGACY_WORDS`、`插件`、`!/.gitignore`
  - 必含契约锚点：`stablyai.orca-excalidraw`、`orca plugin open`、`orca plugin shot`、`orca repo list`、`assets/`、`tmp/`、`Failed to load font`、`Auto Save`、`Ctrl+S`、`<绝对路径>`、`<临时截图路径>`、不对需求夹 `tmp/` 文件运行 `orca plugin open` 的禁令语义

- [x] **Step 2: Run test to verify it fails**

Run: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest test_excalidraw_canvas.ExcalidrawSkillDocTests -v`
Expected: FAIL（`SKILL.md` 与 `references/editor.md` 不存在）。

- [x] **Step 3: Write `SKILL.md` and `references/editor.md`**

按最简短、只写契约与踩坑、零废话范围句与零领域枚举原则编写两份文件：
1. `src/skills/excalidraw-canvas/SKILL.md`：
   - Frontmatter 仅 `name: excalidraw-canvas` 与 `description: 何时使用：……`（精准触发于「在一张可共同涂改的图上讨论流程、架构、方案对比或结构布局时」，≤ 1024）。
   - 正文 5 节：协作回路（写标准 `.excalidraw` → 对方改完保存 → 读回 `text`/新增元素/`isDeleted`；引用相对路径 `references/editor.md`，注明当前场景未提供时直接交付文件路径）→ 落点引用（`assets/<主题>.excalidraw` 目录不存在先建、同名续改；临时脚本与截图从章程落 `tmp/`，不重写忽略细则）→ Excalidraw 0.18 格式铁律（顶层骨架含 `gridSize: null`、`viewBackgroundColor`、`currentItemFontFamily`；禁 `rect` 必用 `rectangle`/`ellipse`/`text`/`arrow`/`line`/`freedraw`/`frame`；圆角 `roundness`：直角 `null`、矩形 `{"type": 3}`、箭头 `{"type": 2}`、多点 `points` 相对起点可为负；双向绑定须写 `startBinding`/`endBinding` 与 `boundElements`，用 `lib.py` 时 `arrow` 与 `bind` 两步均须调用；自由文本 `containerId: null` + 同 `groupIds` 成组；`fontFamily: 5` 手写中文回退、`2` 无衬线、全角宽 ≈ `fontSize`、行高 `1.25`）→ 原语库指引（提及 `<本技能目录>/scripts/lib.py`，不放带 `lib.py` 的 bash 围栏）→ 读回失败处理（非法 JSON 或缺 `elements` 列表时停止并报路径与错误，不覆写）。
2. `src/scenarios/orca/skills/excalidraw-canvas/references/editor.md`：
   - 点名扩展用 `stablyai.orca-excalidraw` 或「扩展」（不用「插件」，不写 `worktree`/`docs/mortise/`/`统筹官`/`!/.gitignore` 及 `<…目录>` 占位符）。
   - 4 条：只提供编辑器不提供工具（直接读写磁盘）→ 打开命令 `orca plugin open stablyai.orca-excalidraw --editor '<绝对路径>'` + 不在已登记项目内会被永久登记（`orca repo list` 可见、无 CLI 移除，落需求夹 `assets/` 不触发新登记）+ **绝不对需求夹 `tmp/` 里的文件运行 `orca plugin open`**（`tmp/` 存用完即弃临时物，共同涂改画布一律落 `assets/`）→ 自检截图 `orca plugin shot stablyai.orca-excalidraw --editor '<绝对路径>' --width 2400 --height 2000 --out '<临时截图路径>'`（输出按章程落需求夹 `tmp/`；视口聚焦内容中部，底部需另截或按坐标核对；忽略 `Failed to load font`）→ 保存不唤醒（提醒对方 Ctrl+S 或开启 Editor Auto Save 后告知再读回）。

- [x] **Step 4: Run verification and confirm it passes**

Run: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest test_excalidraw_canvas test_skill_wording -v && ! grep -rlF '!/.gitignore' src/scenarios/ src/skills/excalidraw-canvas/`
Expected: PASS（0 failures）；`!/.gitignore` 在上述目录零命中；退出码 0。

**Commit:** feat: add excalidraw-canvas skill and Orca editor overlay

---

### Task 4: 配岗、边界句原地改写、测试矩阵更新与重建 `seats/`

**负责岗位：** 开发工程师（`developer`）
**对应 Spec：** 目标 5–6；详细设计 6–7；反目标 1、7；验收 1、3、5

**Files:**
- Modify: `src/roles.json`（`coordinator`, `analyst`, `architect`, `ux-designer` 的 `skills` 与 4 处 `boundaries`）
- Modify: `tests/test_isolation_and_harnesses.py`
- Modify: `tests/test_build.py`
- Rebuild: `seats/**`（由 `python3 scripts/build.py` 生成）

**Interfaces:**
- Consumes: Task 1 `using-mortise.md.tmpl`、Task 2 `scripts/lib.py`、Task 3 `SKILL.md` & `references/editor.md`。
- Produces: 更新后的 `src/roles.json` 与重建的 `seats/orca/`（9 个岗位包零漂移）。

- [ ] **Step 1: Update tests in `tests/test_isolation_and_harnesses.py` and `tests/test_build.py`**

1. `tests/test_isolation_and_harnesses.py`：
   - `EXPECTED_SKILLS` 为 `coordinator`、`analyst`、`architect`、`ux-designer` 4 岗加入 `"excalidraw-canvas"`。
   - `test_seat_skills_are_byte_identical_to_sources`：保留 `role-roster.md` 注入，将场景叠加合并从 `if rid == "coordinator" and skill.name == "orchestrating-plans":` 提至外层，对任意岗位与任意技能，只要 `MORTISE_ROOT / "src/scenarios/orca/skills" / skill.name` 是目录，即按相对路径并入 `expected`（跳过 `__pycache__`）。
   - 新增 `test_all_nine_charters_carry_unified_output_placement_rule`：断言九份 `seats/orca/<id>/.agents/skills/using-mortise/SKILL.md` 均包含 `assets/`、`tmp/`、`tmp/.gitignore`、`*`、`!/.gitignore`、`非目录占用`，且不含 `/tmp/mortise` 与 `桌面/canvas`。
2. `tests/test_build.py`：
   - 扩展 `ScenarioAssemblyTests.test_standalone_target_carries_git_scripts_and_no_orca_word`：断言 `build.check_project(root, "standalone") == []`；4 个配岗（`coordinator`, `analyst`, `architect`, `ux-designer`）均含 `excalidraw-canvas/SKILL.md` 与 `excalidraw-canvas/scripts/lib.py` 且不含 `excalidraw-canvas/references/editor.md`；其余 5 岗不含 `excalidraw-canvas/` 目录；全树零 `\borca\b`（既有断言保留）。

- [ ] **Step 2: Run targeted tests to verify they fail**

Run: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest test_isolation_and_harnesses test_build -v`
Expected: FAIL（`EXPECTED_SKILLS` 不匹配、九份章程尚未重建、4 岗缺 `excalidraw-canvas`）。

- [ ] **Step 3: Edit `src/roles.json` and rebuild `seats/orca/`**

1. `src/roles.json`（不改任何 `description`，其余 5 岗原样不动）：
   - `coordinator`、`analyst`、`architect`、`ux-designer` 的 `skills` 末尾各追加 `"excalidraw-canvas"`。
   - 原地改写 4 处边界句：
     - `analyst` 第 1 条：`严禁编写或修改任何产品与探路代码（业务、测试、Spike、工程脚本与原型一律不写）；探路需求经人类伙伴同意后写成探路简报素材，交调用流程派发执行角色`
     - `analyst` 第 2 条：`spec.md 是你唯一的规格交付物（讨论画布与临时物按章程落需求夹 assets/ 与 tmp/）；不新建流程或文档类型，plan.md、ux-spec.md、DESIGN.md 等归各自岗位`
     - `architect` 第 2 条：`仅允许创建或修改目标实施计划文档（.md），以及按章程落需求夹 assets/ 的讨论画布与 tmp/ 的临时物`
     - `ux-designer` 第 2 条：`设计模式下仅允许创建或修改目标 DESIGN.md、UX 规格文档（.md）、纯静态自包含原型文件（.html/.svg，零服务端、零外部依赖）以及按章程落需求夹 assets/ 的讨论画布与 tmp/ 的临时物；评审模式下 100% 纯只读，严禁修改任何文件`
2. 执行 `python3 scripts/build.py` 重建 `seats/orca/`（禁止手改 `seats/**`）。

- [ ] **Step 4: Run build check and targeted tests to verify they pass**

Run: `python3 scripts/build.py --check && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest test_isolation_and_harnesses test_build test_readme -v`
Expected: `check 通过：产物与 src/ 完全同步`；全部测试 PASS（0 failures）；退出码 0。

**Commit:** feat: assign excalidraw-canvas to 4 roles, align boundaries, and rebuild seats

---

### Task 5: 全量验证与验收判据 1–7 逐项核对

**负责岗位：** 开发工程师（`developer`）
**对应 Spec：** 验收判据 1–7；反目标 1–7；约束

**Files:**
- Verify only（不修改任何文件；若发现失败则回到所属任务修复）

**Interfaces:**
- Consumes: Task 1–4 全部工作区未提交产物。
- Produces: 验收判据 1–7 的新鲜终端证据（全绿退出码与 `git diff --stat` 清单）。

- [ ] **Step 1: Run full suite (`run-all.sh`) and inspect acceptance checks 1–6**

Run: `bash tests/run-all.sh && test "$(grep -rlF '!/.gitignore' src/ | sort | paste -sd,)" = "src/harness/using-mortise.md.tmpl,src/skills/tracking-requirements/scripts/requirement-track" && ! grep -rnE '/tmp/mortise|桌面/canvas' src/ && ls -d seats/orca/{coordinator,analyst,architect,ux-designer}/.agents/skills/excalidraw-canvas/{SKILL.md,scripts/lib.py,references/editor.md} && test -z "$(ls -d seats/orca/{developer,debugger,reviewer,auditor,skill-writer}/.agents/skills/excalidraw-canvas 2>/dev/null || true)"`
Expected: 退出码 0；stdout 含 `ALL GREEN`（验收 1：`build --check` 与 `test_build` 的 `standalone` 断言全过；验收 2：`ALL GREEN`；验收 4：`test_ledgers_and_board` 建档忽略与改名全过；验收 6：`test_excalidraw_canvas` 全过）；`!/.gitignore` 精确命中两文件且 `/tmp/mortise|桌面/canvas` 零命中（验收 3）；4 个配岗各含 3 个文件且其余 5 岗无 `excalidraw-canvas/`（验收 5）。

- [ ] **Step 2: Run acceptance check 7 (`git status` & `git diff --stat`) and verify scope**

Run: `git status --short && git diff --stat`
Expected: 全部新增与修改文件严格落在「文件结构」表与 `seats/orca/` 内；无 `scripts/`、`README.md`、`src/bot-charters.json`、`viewing-ledger-board`、`orchestrating-plans`、其余 5 岗或 `spec.md` 改动；无 `__pycache__` 或临时残留文件；保持未提交态交付。

---

## 可选验证（探路简报素材，不阻塞）

以下为非阻塞现场探路核验（不计入计划复选框进度；不影响本计划验收 1–7 与合入）：

- 验证目标：对**已登记为 Orca 项目的仓库 worktree** 内需求夹 `assets/` 下的 `.excalidraw` 文件执行 `orca plugin open`，确认是否不新增 Orca 项目登记。
- 步骤参考（需在 Orca 宿主环境下执行，测完删临时测试画布）：
  1. 记录前态：`orca repo list --json`。
  2. 对当前已登记仓库 worktree 内需求夹 `assets/` 下的某 `.excalidraw` 执行：`orca plugin open stablyai.orca-excalidraw --editor '<worktree 需求夹 assets/ 下 .excalidraw 绝对路径>'`。
  3. 记录后态：`orca repo list --json`，比对项目条目数量与路径清单是否无新增。
- 预期：前后项目集合一致（不新添登记），为 `references/editor.md` 中「落需求夹 `assets/` 不触发新登记」提供本机实测佐证。若实测意外新增登记，向业主与统筹官上报真实输出，由统筹官另行处置。
