#!/usr/bin/env python3
"""Mortise 声明式构建器：把 ``src/`` 共享区＋``src/scenarios/<场景>/`` 场景地盘
编译为 ``seats/<场景>/<id>/`` 岗位包（缺省场景 ``orca``）。

零第三方依赖（仅 Python 标准库）。契约：
- ``python3 scripts/build.py [--root DIR] [--target 场景]``：校验并按场景全量
  构建，只原子替换 ``seats/<target>/`` 子树；成功返回 0。
- ``python3 scripts/build.py [--root DIR] [--target 场景] --check``：内存重渲染
  并与磁盘逐字节比对（「多余」扫描限定 ``seats/<target>/`` 子树）；存在漂移/
  缺失/多余/旧产物时把差异清单写入 stderr 并返回 1。
- Schema 非法（roles.json / SKILL.md frontmatter）、未知场景、场景地盘与共享
  区同路径或占用构建器生成路径（双源）时写 stderr 返回 1。

每个岗位包只含 ``.agents/skills/``（本岗位技能，含构建器渲染的开场技能
``using-mortise``）。``seats/orca/manifest.json`` 汇总九个岗位建 Bot 时填的
名字与负责内容：名字统一为 ``BOT_NAME_PREFIX``（``Mortise·``，间隔号 U+00B7）
拼上 ``src/roles.json`` 的 ``zhName``，负责内容真源是 ``src/bot-charters.json``
（与 README 表逐字一致）。章程模板另注入寻址变量 ``ROLE_BOT_NAME``（本岗
Bot 名）与 ``ALL_BOT_NAMES``（九岗 Bot 名清单，顺序同 roles.json），供
「向其他岗位派活」寻路节引用；模板未消费这些变量时照常渲染。插件外壳（四宿主清单、钩子、市场索引、素材）已全部删除，岗位包经
「关联项目」被 Orca Bot 加载。
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import stat
import sys
import tempfile
from pathlib import Path

ID_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
DESCRIPTION_MAX = 160
CHARTER_MAX_LENGTH = 200
SKILL_FRONTMATTER_MAX = 1024
BOOTSTRAP_PREFIX = "何时使用："
CHARTER_PREFIX = "何时使用：开始任何对话时"
# Bot 名统一前缀（需求 20261231115020，单一真源）：manifest name 与章程
# 寻址变量均由它拼上 zhName 得到；install.py 侧同名常量与它逐字相等，由测试锁定。
BOT_NAME_PREFIX = "Mortise·"
ROLE_FIELDS = (
    "id",
    "zhName",
    "description",
    "positioning",
    "boundaries",
    "skills",
)
# 插件时代的产物目录：check_project 发现它们还在时报「多余(旧产物)」。
LEGACY_PRODUCT_PATHS = ("roles", ".claude-plugin", ".agents/plugins")
PRODUCT_DIR_MODE = 0o755
PRODUCT_FILE_MODE = 0o644
# 场景地盘禁占的构建器生成路径：(技能名, 技能内相对路径)。using-mortise/SKILL.md
# 是每个岗位包都生成的开场技能；orchestrating-plans/references/role-roster.md
# 对任何岗位保留禁占（即使该岗位不生成花名册）。目标根 manifest.json 同为生成
# 路径，但叠加映射只写 <岗位id>/.agents/skills/**，天然不可达，无需检查。
GENERATED_SKILL_PATHS = frozenset(
    {
        ("using-mortise", "SKILL.md"),
        ("orchestrating-plans", "references/role-roster.md"),
    }
)


def _fail(message: str) -> None:
    raise ValueError(message)


def _read_json(path: Path) -> object:
    if not path.is_file():
        _fail(f"缺少配置文件: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        _fail(f"读取 {path} 失败: {exc}")
    except json.JSONDecodeError as exc:
        _fail(f"{path} 不是合法 JSON: {exc}")


def _check_str(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        _fail(f"{label} 必须是非空字符串")
    return value


def _check_str_list(value: object, label: str, minimum: int = 1) -> list[str]:
    if not isinstance(value, list) or len(value) < minimum:
        _fail(f"{label} 必须是至少 {minimum} 项的数组")
    for item in value:
        if not isinstance(item, str) or not item.strip():
            _fail(f"{label} 中存在空元素")
    return value


def load_config(root: Path) -> list[dict]:
    """读取并返回 roles；文件缺失或 JSON 非法时抛 ValueError。"""
    root = Path(root)
    roles_doc = _read_json(root / "src" / "roles.json")
    if not isinstance(roles_doc, dict) or set(roles_doc) != {"roles"}:
        _fail("src/roles.json 顶层结构必须是 {\"roles\": [...]}")
    roles = roles_doc["roles"]
    if not isinstance(roles, list) or not roles:
        _fail("src/roles.json 的 roles 必须是非空数组")
    return roles


def load_charters(root: Path, roles: list[dict]) -> dict[str, str]:
    """读取并校验 src/bot-charters.json；返回 {岗位id: 负责内容}。

    顶层必须是 {"charters": {岗位id: 负责内容}}，键集合恰等于 roles 的岗位
    id（不缺、不多）；每值为非空单行字符串、长度 1–200。违规抛 ValueError，
    消息点名岗位与字段。
    """
    path = Path(root) / "src" / "bot-charters.json"
    if not path.is_file():
        _fail(f"缺少配置文件: {path}")
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        _fail(f"读取 {path} 失败: {exc}")
    except json.JSONDecodeError as exc:
        _fail(f"{path} 不是合法 JSON: {exc}")
    if (
        not isinstance(doc, dict)
        or set(doc) != {"charters"}
        or not isinstance(doc["charters"], dict)
    ):
        _fail('src/bot-charters.json 顶层结构必须是 {"charters": {...}}')
    charters = doc["charters"]
    role_ids = [role["id"] for role in roles]
    missing = [rid for rid in role_ids if rid not in charters]
    if missing:
        _fail(f"bot-charters.json 缺少岗位: {', '.join(missing)}")
    unknown = sorted(set(charters) - set(role_ids))
    if unknown:
        _fail(f"bot-charters.json 含未知岗位: {', '.join(unknown)}")
    for rid in role_ids:
        value = charters[rid]
        if not isinstance(value, str):
            _fail(f"岗位「{rid}」的负责内容必须是非空字符串")
        if "\n" in value or "\r" in value:
            _fail(f"岗位「{rid}」的负责内容不得含换行")
        if not 1 <= len(value) <= CHARTER_MAX_LENGTH:
            _fail(
                f"岗位「{rid}」的负责内容长度 {len(value)} 越界"
                f"（须为 1–{CHARTER_MAX_LENGTH} 字符）"
            )
    return charters


def parse_skill_frontmatter(text: str, source: str) -> tuple[str, str]:
    """解析 SKILL.md 的 YAML frontmatter（仅允许 name 与 description 两个单行字段）。

    校验：以 ``---`` 起、``---`` 闭；name 匹配 kebab-case；description 以
    ``何时使用：`` 开头；name+description 总长 <= 1024。违规抛 ValueError。
    """
    lines = text.split("\n")
    if not lines or lines[0].rstrip("\r") != "---":
        _fail(f"{source}: SKILL.md 必须以 --- 起始的 frontmatter 开头")
    end = None
    for i in range(1, len(lines)):
        if lines[i].rstrip("\r") == "---":
            end = i
            break
    if end is None:
        _fail(f"{source}: frontmatter 未以 --- 闭合")
    fields: dict[str, str] = {}
    for raw in lines[1:end]:
        line = raw.rstrip("\r")
        if not line.strip():
            continue
        m = re.match(r"^([A-Za-z][A-Za-z0-9-]*):(.*)$", line.strip())
        if not m:
            _fail(f"{source}: frontmatter 行非法: {line.strip()!r}")
        key, value = m.group(1), m.group(2).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key in fields:
            _fail(f"{source}: frontmatter 字段重复: {key}")
        fields[key] = value
    unknown = set(fields) - {"name", "description"}
    if unknown:
        _fail(f"{source}: frontmatter 含未知字段: {', '.join(sorted(unknown))}")
    if "name" not in fields or "description" not in fields:
        _fail(f"{source}: frontmatter 缺少 name 或 description")
    name, description = fields["name"], fields["description"]
    if not ID_RE.match(name):
        _fail(f"{source}: name 须为小写字母数字连字符（kebab-case）: {name!r}")
    if not description.startswith(BOOTSTRAP_PREFIX):
        _fail(f"{source}: description 必须以 {BOOTSTRAP_PREFIX} 开头")
    if len(name) + len(description) > SKILL_FRONTMATTER_MAX:
        _fail(
            f"{source}: name+description 总长 {len(name) + len(description)} 超过 "
            f"{SKILL_FRONTMATTER_MAX} 字符上限"
        )
    return name, description


def _validate_skill_source(root: Path, skill_name: str) -> None:
    if not ID_RE.match(skill_name):
        _fail(f"技能目录名非法: {skill_name!r}")
    skill_dir = Path(root) / "src" / "skills" / skill_name
    if not skill_dir.is_dir():
        _fail(f"skills 引用了不存在的技能目录: {skill_name}（src/skills/{skill_name} 不存在）")
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        _fail(f"技能目录缺少 SKILL.md: src/skills/{skill_name}/SKILL.md")
    text = skill_md.read_text(encoding="utf-8")
    name, _ = parse_skill_frontmatter(text, f"src/skills/{skill_name}/SKILL.md")
    if name != skill_name:
        _fail(f"src/skills/{skill_name}/SKILL.md 的 name（{name!r}）与目录名不一致")


def validate_config(roles: list[dict], root: Path, require_skills: bool = True) -> None:
    """校验 roles.json Schema；require_skills 时同时校验被引用技能。

    违规抛 ValueError，消息点名违规角色与字段。
    """
    root = Path(root)
    seen_ids: set[str] = set()
    for role in roles:
        if not isinstance(role, dict):
            _fail("roles.json 中每个角色必须是 JSON 对象")
        unknown = set(role) - set(ROLE_FIELDS)
        if unknown:
            _fail(f"角色定义含未知字段: {', '.join(sorted(unknown))}")
        missing = [f for f in ROLE_FIELDS if f not in role]
        if missing:
            _fail(f"角色缺少必填字段: {', '.join(missing)}")
        rid = role["id"]
        if not isinstance(rid, str) or not ID_RE.match(rid):
            _fail(f"角色 id 非法（须匹配 ^[a-z][a-z0-9]*(-[a-z0-9]+)*$）: {rid!r}")
        if rid in seen_ids:
            _fail(f"角色 id 重复: {rid}")
        seen_ids.add(rid)
        label = f"角色「{rid}」"
        _check_str(role["zhName"], f"{label} 的 zhName")
        description = _check_str(role["description"], f"{label} 的 description")
        if len(description) > DESCRIPTION_MAX:
            _fail(
                f"{label} 的 description 长度 {len(description)} 越界"
                f"（须为 1–{DESCRIPTION_MAX} 字符）"
            )
        _check_str(role["positioning"], f"{label} 的 positioning")
        _check_str_list(role["boundaries"], f"{label} 的 boundaries")
        skills = _check_str_list(role["skills"], f"{label} 的 skills")
        if len(set(skills)) != len(skills):
            _fail(f"{label} 的 skills 数组存在重复项")
        if "using-mortise" in skills:
            _fail(f"{label} 的 skills 数组不得包含 using-mortise（构建器自动生成）")
        if require_skills:
            for skill_name in skills:
                _validate_skill_source(root, skill_name)


def _render_template(text: str, mapping: dict[str, str], source: str) -> str:
    out = text
    for key, value in mapping.items():
        out = out.replace("{{" + key + "}}", value)
    leftover = sorted(set(re.findall(r"\{\{[A-Z_]+\}\}", out)))
    if leftover:
        _fail(f"{source}: 模板存在未替换的占位符: {', '.join(leftover)}")
    return out


def _bullets(items: list[str], prefix: str = "- ") -> str:
    return "\n".join(prefix + item for item in items)


def seat_prefix(role: dict, target: str = "orca") -> str:
    """该岗位包在产物树中的相对目录前缀（缺省场景 orca）。"""
    return f"seats/{target}/{role['id']}"


def _require_known_target(root: Path, target: str) -> None:
    """目标必须是 src/scenarios/ 下的场景目录名，否则报「未知场景」。"""
    scenarios = Path(root) / "src" / "scenarios"
    if not scenarios.is_dir():
        _fail(f"未知场景: {target}（src/scenarios/ 不存在）")
    valid = sorted(p.name for p in scenarios.iterdir() if p.is_dir())
    if target not in valid:
        _fail(f"未知场景: {target}（合法场景：{'、'.join(valid)}）")


def _overlay_scenario(
    root: Path, target: str, roles: list[dict], tree: dict[str, bytes]
) -> None:
    """把 src/scenarios/<target>/skills/** 叠加进带该技能的岗位包。

    只新增、不覆盖：与共享区同路径、或占用构建器生成路径的文件报「双源」；
    场景目录内 skills/ 以外的内容不参与叠加。skills/ 直下的散落文件报「散落」，
    不匹配任何岗位技能集的技能目录报「未匹配」，均拒绝构建（fail fast，
    不静默忽略）。
    """
    skills_root = root / "src" / "scenarios" / target / "skills"
    if not skills_root.is_dir():
        return
    for entry in sorted(skills_root.iterdir()):
        if not entry.is_dir():
            _fail(f"散落: src/scenarios/{target}/skills/{entry.name} 不是技能目录")
    generated_skills = {name for name, _ in GENERATED_SKILL_PATHS}
    scene_skills = sorted(p.name for p in skills_root.iterdir() if p.is_dir())
    for skill_name in scene_skills:
        skill_dir = skills_root / skill_name
        carriers = [role for role in roles if skill_name in role["skills"]]
        if not carriers and skill_name not in generated_skills:
            _fail(
                f"未匹配: 场景技能目录 src/scenarios/{target}/skills/{skill_name}"
                " 不匹配任何岗位技能集"
            )
        for path in sorted(skill_dir.rglob("*")):
            rel = path.relative_to(skill_dir)
            if any(part == "__pycache__" for part in rel.parts):
                continue
            if path.is_dir() or path.suffix == ".pyc":
                continue
            rel_posix = rel.as_posix()
            scene_ref = f"src/scenarios/{target}/skills/{skill_name}/{rel_posix}"
            shared = root / "src" / "skills" / skill_name / rel
            if shared.is_file():
                _fail(
                    f"双源: {scene_ref} 与共享区同路径冲突: "
                    f"src/skills/{skill_name}/{rel_posix}"
                )
            if (skill_name, rel_posix) in GENERATED_SKILL_PATHS:
                _fail(
                    f"双源: {scene_ref} 占用构建器生成路径: "
                    f"seats/{target}/<岗位id>/.agents/skills/{skill_name}/{rel_posix}"
                )
            if not carriers:
                _fail(
                    f"未匹配: {scene_ref} 无法进任何岗位包"
                    f"（{skill_name} 不匹配任何岗位技能集）"
                )
            for role in carriers:
                tree[
                    f"{seat_prefix(role, target)}/.agents/skills/{skill_name}/{rel_posix}"
                ] = path.read_bytes()


def _render_charter(role: dict, template: str, roles: list[dict], target: str) -> str:
    mapping = {
        "ROLE_ZH_NAME": role["zhName"],
        "ROLE_BOT_NAME": BOT_NAME_PREFIX + role["zhName"],
        "ROLE_POSITIONING": role["positioning"],
        "ROLE_BOUNDARIES": _bullets(role["boundaries"]),
        "ROLE_SKILL_LIST": _bullets([f"`{name}`" for name in role["skills"]]),
        "ALL_BOT_NAMES": _bullets(
            [f"`{BOT_NAME_PREFIX + other['zhName']}`" for other in roles]
        ),
    }
    charter = _render_template(template, mapping, "src/harness/using-mortise.md.tmpl")
    name, description = parse_skill_frontmatter(
        charter,
        f"seats/{target}/{role['id']}/.agents/skills/using-mortise/SKILL.md（渲染产物）",
    )
    if name != "using-mortise":
        _fail("using-mortise 模板 frontmatter 的 name 必须是 using-mortise")
    if not description.startswith(CHARTER_PREFIX):
        _fail(f"using-mortise 模板的 description 必须以 {CHARTER_PREFIX} 开头")
    return charter


def _render_roster(owner_role: dict, roles: list[dict]) -> str:
    lines = [
        "# 角色花名册",
        "",
        "本文件由构建器从 `src/roles.json` 自动生成，请勿手工修改。",
        "委派任务时把单任务简报交给对应岗位，并尊重其职责定位与能力红线。",
        "",
    ]
    for role in roles:
        if role["id"] == owner_role["id"]:
            continue
        lines.append(f"## {role['zhName']}")
        lines.append("")
        lines.append(
            f"- Bot 名：{BOT_NAME_PREFIX}{role['zhName']}"
            "（派活时按这个名字找；寻路规则见 using-mortise 技能「向其他岗位派活」一节）"
        )
        lines.append(f"- 岗位定位：{role['positioning']}")
        lines.append("- 能力红线：")
        for boundary in role["boundaries"]:
            lines.append(f"  - {boundary}")
        lines.append(f"- 随附技能（交付物能力依据）：{'、'.join(role['skills'])}")
        lines.append("")
    return "\n".join(lines)


def _copy_dir_into_tree(src_dir: Path, dest_prefix: str, tree: dict[str, bytes]) -> None:
    """把 src_dir 下全部文件按相对路径拷入 tree；跳过 __pycache__ 目录与 *.pyc。"""
    if not src_dir.is_dir():
        return
    for path in sorted(src_dir.rglob("*")):
        rel = path.relative_to(src_dir)
        if any(part == "__pycache__" for part in rel.parts):
            continue
        if path.is_dir() or path.suffix == ".pyc":
            continue
        tree[f"{dest_prefix}/{rel.as_posix()}"] = path.read_bytes()


def render_expected_tree(root: Path, target: str = "orca") -> dict[str, bytes]:
    """在内存中渲染目标场景的全部目标文件（缺省场景 orca）。

    返回 {相对 root 的 POSIX 路径: 字节内容}，覆盖每个岗位包的
    ``.agents/skills/``（using-mortise 及 roles.json 声明的全部技能，叠加
    ``src/scenarios/<target>/skills/**``）、统筹官专属的 role-roster.md，以及
    仅 ``target == "orca"`` 时生成的 ``seats/orca/manifest.json``（真源
    src/bot-charters.json）。每个岗位包顶层只含 ``.agents/skills/``。
    未知场景、Schema 或被引用技能非法、场景地盘双源时抛 ValueError。
    """
    root = Path(root)
    _require_known_target(root, target)
    roles = load_config(root)
    validate_config(roles, root, require_skills=True)
    charters = load_charters(root, roles)

    src = root / "src"
    harness = src / "harness"
    charter_template = (harness / "using-mortise.md.tmpl").read_text(encoding="utf-8")

    tree: dict[str, bytes] = {}
    for role in roles:
        base = seat_prefix(role, target)
        tree[f"{base}/.agents/skills/using-mortise/SKILL.md"] = _render_charter(
            role, charter_template, roles, target
        ).encode("utf-8")
        for skill_name in role["skills"]:
            _copy_dir_into_tree(
                src / "skills" / skill_name,
                f"{base}/.agents/skills/{skill_name}",
                tree,
            )
        if "orchestrating-plans" in role["skills"]:
            tree[
                f"{base}/.agents/skills/orchestrating-plans/references/role-roster.md"
            ] = _render_roster(role, roles).encode("utf-8")
    _overlay_scenario(root, target, roles, tree)
    if target == "orca":
        manifest = {
            "roles": [
                {
                    "id": role["id"],
                    "name": BOT_NAME_PREFIX + role["zhName"],
                    "purpose": charters[role["id"]],
                    "path": seat_prefix(role, target),
                }
                for role in roles
            ]
        }
        tree["seats/orca/manifest.json"] = (
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
        ).encode("utf-8")
    return tree


def build_project(root: Path, target: str = "orca") -> None:
    """按场景全量构建：临时目录渲染 -> 原子替换 seats/<target>/ 子树，旧岗位不残留。

    seats/ 根不存在时先创建；seats/ 根本身与别的场景目录不动；替换失败回滚；
    seats/ 根或目标子树根为有效软链时报错拒绝（软链），不穿透写入。
    """
    root = Path(root)
    tree = render_expected_tree(root, target)
    # 软链加固（写盘前检测）：有效软链会穿透写入真实目标目录，拒绝构建。
    # 悬空软链（islink 为真但目标不存在）无穿透对象，沿用拆除重建路径。
    for probe in (root / "seats", root / "seats" / target):
        if probe.is_symlink() and probe.exists():
            _fail(
                f"软链: {probe.relative_to(root).as_posix()} 是符号链接，拒绝穿透写入"
            )
    tmp = Path(tempfile.mkdtemp(dir=root, prefix=".mortise-build-"))
    try:
        staging = tmp / "staging"
        for rel, data in tree.items():
            dest = staging / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            # 模式显式定值，不随构建者 umask 漂移：文件 0644，目录 0755。
            dest.chmod(PRODUCT_FILE_MODE)
        for d in [staging, *sorted(p for p in staging.rglob("*") if p.is_dir())]:
            d.chmod(PRODUCT_DIR_MODE)
        seats_root = root / "seats"
        if seats_root.is_symlink() and not seats_root.exists():
            seats_root.unlink()
        if not seats_root.exists():
            seats_root.mkdir()
            seats_root.chmod(PRODUCT_DIR_MODE)
        target_dir = seats_root / target
        previous = tmp / "previous-target"
        moved_previous = False
        # 只整体替换 seats/<target>/ 子树，别的场景目录与 seats/ 根不动；失败回滚。
        if target_dir.exists() or target_dir.is_symlink():
            target_dir.rename(previous)
            moved_previous = True
        try:
            (staging / "seats" / target).rename(target_dir)
        except BaseException:
            if (
                moved_previous
                and (previous.exists() or previous.is_symlink())
                and not (target_dir.exists() or target_dir.is_symlink())
            ):
                previous.rename(target_dir)
            raise
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_project(root: Path, target: str = "orca") -> list[str]:
    """内存重渲染目标场景并与磁盘逐字节比对（缺省场景 orca）。

    返回差异描述列表（空列表代表完全同步）。同时反扫 ``seats/<target>/``
    子树：任何多余文件、多余空目录、符号链接或 ``__pycache__`` 目录，以及
    任何文件/目录权限漂移都记为问题；别的场景目录不算多余。``seats/`` 根
    目录模式检查保留；LEGACY_PRODUCT_PATHS 里的旧产物目录（含悬空软链）
    还在也报。开发者在 tests/ 或 scripts/ 下留下的字节码缓存不在生成物域内，
    不会误报。
    """
    root = Path(root)
    expected = render_expected_tree(root, target)
    expected_dirs: set[str] = set()
    for rel in expected:
        parent = Path(rel).parent
        while parent != Path("."):
            expected_dirs.add(parent.as_posix())
            parent = parent.parent
    issues: list[str] = []
    for rel in sorted(expected):
        disk = root / rel
        if disk.is_symlink():
            issues.append(f"漂移(符号链接): {rel}")
        elif not disk.is_file():
            issues.append(f"缺失: {rel}")
        else:
            if disk.read_bytes() != expected[rel]:
                issues.append(f"漂移: {rel}")
            mode = stat.S_IMODE(disk.stat().st_mode)
            if bool(mode & stat.S_IXUSR) != bool(PRODUCT_FILE_MODE & stat.S_IXUSR):
                issues.append(
                    f"漂移(可执行位): {rel}"
                    f"（写出定值 {oct(PRODUCT_FILE_MODE)}，实际 {oct(mode)}）"
                )
    seats = root / "seats"
    if seats.is_symlink():
        issues.append("漂移(符号链接): seats")
    elif seats.is_dir():
        if stat.S_IMODE(seats.stat().st_mode) != PRODUCT_DIR_MODE:
            issues.append(
                f"漂移(目录权限): {seats.relative_to(root).as_posix()}"
                f"（应为 {oct(PRODUCT_DIR_MODE)}，实际 {oct(stat.S_IMODE(seats.stat().st_mode))}）"
            )
        target_seat = seats / target
        if target_seat.is_symlink():
            issues.append(
                f"漂移(符号链接): {target_seat.relative_to(root).as_posix()}"
            )
        elif target_seat.is_dir():
            for path in sorted(target_seat.rglob("*")):
                rel = path.relative_to(root).as_posix()
                if path.is_symlink():
                    if rel not in expected:
                        issues.append(f"漂移(符号链接): {rel}")
                    continue
                if path.is_dir():
                    if path.name == "__pycache__":
                        issues.append(f"漂移(字节码缓存): {rel}/")
                    elif rel not in expected_dirs:
                        issues.append(f"多余(目录): {rel}/")
                    elif stat.S_IMODE(path.stat().st_mode) != PRODUCT_DIR_MODE:
                        issues.append(
                            f"漂移(目录权限): {rel}"
                            f"（应为 {oct(PRODUCT_DIR_MODE)}，实际 {oct(stat.S_IMODE(path.stat().st_mode))}）"
                        )
                    continue
                if rel not in expected:
                    issues.append(f"多余: {rel}")
    for legacy in LEGACY_PRODUCT_PATHS:
        lp = root / legacy
        if lp.exists() or lp.is_symlink():
            issues.append(f"多余(旧产物): {legacy}")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mortise 声明式构建器")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="项目根目录（默认为 mortise/ 仓库根）",
    )
    parser.add_argument(
        "--target",
        default="orca",
        help="目标场景（src/scenarios/ 下的目录名，缺省 orca）",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="校验磁盘产物与 src/ 是否逐字节同步，不同步则退出码 1",
    )
    args = parser.parse_args(argv)
    try:
        if args.check:
            issues = check_project(args.root, target=args.target)
            if issues:
                for issue in issues:
                    print(issue, file=sys.stderr)
                print(f"check 失败：{len(issues)} 处差异", file=sys.stderr)
                return 1
            print("check 通过：产物与 src/ 完全同步")
            return 0
        build_project(args.root, target=args.target)
        roles = load_config(args.root)
        print(
            f"构建完成：{len(roles)} 个岗位包"
            f" → {Path(args.root).resolve() / 'seats' / args.target}"
        )
        return 0
    except ValueError as exc:
        print(f"build: 校验失败：{exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"build: 文件系统错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
