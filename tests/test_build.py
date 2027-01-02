"""Builder tests: seat-package builder — seats/orca/<id>/ holds skills only.

``seats/orca/`` also carries a generated ``manifest.json`` (roles summary with
the bot-charter texts from ``src/bot-charters.json``).

Covers the real ``mortise/src/`` registry contract (roles-only schema, with
skill checking disabled) and full-chain fixture compilation into Orca seat
packages in temporary directories (with skill checking enabled). Fixture
roots copy the real ``src/`` tree unchanged — every skill module already
lives there, so all ``roles.json`` references resolve as-is. The plugin
shells (four-host manifests, hooks, marketplaces, assets) are gone.
"""

import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

from _shared import ROLE_IDS

MORTISE_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = MORTISE_ROOT / "src"

_spec = importlib.util.spec_from_file_location(
    "mortise_build", MORTISE_ROOT / "scripts" / "build.py"
)
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)


def make_fixture_root(basedir: Path) -> Path:
    """Build a self-contained fixture project root from the real ``src/``.

    Copies the real ``src/`` tree as-is (harness templates and all skill
    modules included), so every reference in ``roles.json`` resolves and
    ``require_skills=True`` validation passes.
    """
    root = basedir / "proj"
    shutil.copytree(SRC_ROOT, root / "src")
    return root


class BuildAndHarnessTests(unittest.TestCase):
    def test_real_roles_json_declares_nine_valid_roles(self):
        roles = build.load_config(MORTISE_ROOT)
        build.validate_config(roles, MORTISE_ROOT, require_skills=False)
        self.assertEqual(len(roles), 9)
        self.assertEqual([r["id"] for r in roles], list(ROLE_IDS))
        for role in roles:
            self.assertEqual(set(role), set(build.ROLE_FIELDS), role["id"])
            self.assertIn("verification-before-completion", role["skills"])
            self.assertNotIn("using-mortise", role["skills"])

    def test_fixture_build_generates_seats_with_pinned_modes(self):
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            # 预置已存在的 seats/ 根为 0775：build 后应被补 chmod 回 0755。
            (root / "seats").mkdir()
            (root / "seats").chmod(0o775)
            old_umask = os.umask(0)
            try:
                build.build_project(root)
            finally:
                os.umask(old_umask)
            seats = root / "seats"
            for d in [seats, *[p for p in seats.rglob("*") if p.is_dir()]]:
                self.assertEqual(stat.S_IMODE(d.stat().st_mode), 0o755, str(d))
            for f in [p for p in seats.rglob("*") if p.is_file()]:
                self.assertEqual(stat.S_IMODE(f.stat().st_mode), 0o644, str(f))
            orca_top = sorted(p.name for p in (seats / "orca").iterdir())
            self.assertEqual(orca_top, sorted([*ROLE_IDS, "manifest.json"]))
            self.assertTrue((seats / "orca" / "manifest.json").is_file())
            for rid in ROLE_IDS:
                self.assertTrue((seats / "orca" / rid).is_dir(), f"{rid} 应为岗位包目录")
            coord = seats / "orca" / "coordinator"
            for rel in (
                ".agents/skills/using-mortise/SKILL.md",
                ".agents/skills/orchestrating-plans/references/role-roster.md",
                ".agents/skills/viewing-ledger-board/board/serve.py",
            ):
                self.assertTrue((coord / rel).is_file(), f"coordinator missing {rel}")
            for rid in ROLE_IDS:
                seat = seats / "orca" / rid
                self.assertEqual([p.name for p in seat.iterdir()], [".agents"], f"{rid} 岗位包顶层只能有 .agents/")
            reviewer = seats / "orca" / "reviewer"
            self.assertTrue((reviewer / ".agents/skills/reviewing-changes/SKILL.md").is_file())
            self.assertFalse((reviewer / ".agents/skills/orchestrating-plans").exists())
            self.assertFalse((reviewer / ".agents/skills/viewing-ledger-board").exists())
            for rid in ROLE_IDS:
                self.assertFalse(
                    (seats / "orca" / rid / ".agents/skills/using-mortise/references").exists(),
                    f"{rid} 不应再带 using-mortise/references/",
                )
            for legacy in build.LEGACY_PRODUCT_PATHS:
                self.assertFalse((root / legacy).exists(), legacy)

    def test_manifest_json_renders_roles_from_charters(self):
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root)
            manifest_path = root / "seats/orca/manifest.json"
            self.assertTrue(manifest_path.is_file(), "构建应生成 seats/orca/manifest.json")
            raw = manifest_path.read_bytes()
            doc = json.loads(raw.decode("utf-8"))
            charters_doc = json.loads(
                (root / "src/bot-charters.json").read_text(encoding="utf-8")
            )
            roles = build.load_config(root)
            self.assertEqual(set(doc), {"roles"})
            self.assertEqual(len(doc["roles"]), 9)
            self.assertEqual([r["id"] for r in doc["roles"]], [r["id"] for r in roles])
            for item, role in zip(doc["roles"], roles):
                self.assertEqual(set(item), {"id", "name", "purpose", "path"})
                self.assertEqual(item["id"], role["id"])
                self.assertEqual(item["name"], "Mortise·" + role["zhName"])
                self.assertEqual(
                    item["purpose"], charters_doc["charters"][role["id"]], role["id"]
                )
                self.assertEqual(item["path"], f"seats/orca/{role['id']}")
            expected_bytes = (
                json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
            ).encode("utf-8")
            self.assertEqual(raw, expected_bytes, "manifest 字节级格式：indent 2 + 末尾换行")
            self.assertEqual(stat.S_IMODE(manifest_path.stat().st_mode), 0o644)

    def test_builder_declares_mortise_bot_name_prefix_constant(self):
        self.assertEqual(getattr(build, "BOT_NAME_PREFIX", None), "Mortise·")

    def test_in_memory_manifest_names_use_mortise_prefix_and_purpose_verbatim(self):
        """内存渲染的 manifest 九条 name == 前缀+zhName，purpose 与章程逐字相同。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            roles = build.load_config(root)
            charters = build.load_charters(root, roles)
            tree = build.render_expected_tree(root)
            doc = json.loads(tree["seats/orca/manifest.json"].decode("utf-8"))
            self.assertEqual(len(doc["roles"]), 9)
            for item, role in zip(doc["roles"], roles):
                self.assertEqual(item["name"], "Mortise·" + role["zhName"], role["id"])
                self.assertEqual(item["purpose"], charters[role["id"]], role["id"])

    def test_roster_bot_name_lines_carry_prefix_and_routing_pointer(self):
        """花名册每行 Bot 名带 Mortise· 前缀，并指向 using-mortise 的寻路节。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root)
            roster = (
                root
                / "seats/orca/coordinator/.agents/skills/orchestrating-plans/references/role-roster.md"
            ).read_text(encoding="utf-8")
            lines = [l for l in roster.splitlines() if l.startswith("- Bot 名：")]
            specialists = [
                r for r in build.load_config(root) if r["id"] != "coordinator"
            ]
            self.assertEqual(len(lines), len(specialists))
            for role, line in zip(specialists, lines):
                self.assertTrue(
                    line.startswith(f"- Bot 名：Mortise·{role['zhName']}"), line
                )
                self.assertIn("向其他岗位派活", line, role["id"])
                self.assertIn("using-mortise", line, role["id"])

    def test_charter_mapping_supplies_role_bot_name_and_all_bot_names(self):
        """渲染映射内置 ROLE_BOT_NAME 与 ALL_BOT_NAMES；模板消费时取值正确。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            template_path = root / "src/harness/using-mortise.md.tmpl"
            template = template_path.read_text(encoding="utf-8")
            template_path.write_text(
                template
                + "\n本岗 Bot 名：{{ROLE_BOT_NAME}}\n\n九岗清单：\n{{ALL_BOT_NAMES}}\n",
                encoding="utf-8",
            )
            roles = build.load_config(root)
            try:
                tree = build.render_expected_tree(root)
            except ValueError as exc:
                self.fail(f"渲染映射应内置两个新键（模板已消费），实际未提供: {exc}")
            for role in roles:
                charter = tree[
                    f"seats/orca/{role['id']}/.agents/skills/using-mortise/SKILL.md"
                ].decode("utf-8")
                self.assertIn(
                    f"本岗 Bot 名：Mortise·{role['zhName']}", charter, role["id"]
                )
            expected_list = "\n".join(f"- `Mortise·{r['zhName']}`" for r in roles)
            coordinator = tree[
                "seats/orca/coordinator/.agents/skills/using-mortise/SKILL.md"
            ].decode("utf-8")
            self.assertIn("九岗清单：\n" + expected_list, coordinator)

    def test_charter_rendering_ok_before_template_uses_new_keys(self):
        """模板尚未消费两个新键时，渲染不得报错（映射多出的键无害）。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.render_expected_tree(root)

    def test_check_covers_manifest_missing_drift_and_stray(self):
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root)
            self.assertEqual(build.check_project(root), [])

            manifest = root / "seats/orca/manifest.json"
            manifest.unlink(missing_ok=True)
            self.assertTrue(
                any(
                    "缺失" in i and "seats/orca/manifest.json" in i
                    for i in build.check_project(root)
                )
            )

            build.build_project(root)
            raw = bytearray(manifest.read_bytes())
            raw[-1] ^= 0x01
            manifest.write_bytes(raw)
            self.assertTrue(
                any(
                    "漂移" in i and "seats/orca/manifest.json" in i
                    for i in build.check_project(root)
                )
            )

            build.build_project(root)
            stray = root / "seats/orca/STRAY.txt"
            stray.write_text("stray\n", encoding="utf-8")
            self.assertTrue(
                any(
                    "多余" in i and "seats/orca/STRAY.txt" in i
                    for i in build.check_project(root)
                )
            )

    def test_charter_validation_errors_name_role_and_field(self):
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            roles = build.load_config(root)
            path = root / "src/bot-charters.json"

            def write_charters(charters):
                doc = {"charters": charters}
                path.write_text(
                    json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )

            good = {r["id"]: f"你是岗位：{r['id']}。" for r in roles}

            # 缺文件
            path.unlink(missing_ok=True)
            with self.assertRaises(ValueError) as ctx:
                build.load_charters(root, roles)
            self.assertIn("bot-charters.json", str(ctx.exception))
            self.assertIn("缺少配置文件", str(ctx.exception))

            # 顶层结构不是 {"charters": ...}
            path.write_text('{"roles": []}\n', encoding="utf-8")
            with self.assertRaises(ValueError) as ctx:
                build.load_charters(root, roles)
            self.assertIn("顶层结构", str(ctx.exception))
            self.assertIn("charters", str(ctx.exception))

            # 缺岗位
            write_charters({k: v for k, v in good.items() if k != "reviewer"})
            with self.assertRaises(ValueError) as ctx:
                build.load_charters(root, roles)
            self.assertIn("缺少岗位", str(ctx.exception))
            self.assertIn("reviewer", str(ctx.exception))

            # 含未知岗位
            write_charters({**good, "no-such-role": "x"})
            with self.assertRaises(ValueError) as ctx:
                build.load_charters(root, roles)
            self.assertIn("含未知岗位", str(ctx.exception))
            self.assertIn("no-such-role", str(ctx.exception))

            # 空串
            write_charters({**good, "coordinator": ""})
            with self.assertRaises(ValueError) as ctx:
                build.load_charters(root, roles)
            message = str(ctx.exception)
            self.assertIn("岗位「coordinator」", message)
            self.assertIn("负责内容", message)
            self.assertIn("越界", message)

            # 长度 201
            write_charters({**good, "debugger": "长" * 201})
            with self.assertRaises(ValueError) as ctx:
                build.load_charters(root, roles)
            message = str(ctx.exception)
            self.assertIn("岗位「debugger」", message)
            self.assertIn("负责内容", message)
            self.assertIn("长度 201", message)
            self.assertIn("越界", message)

            # 含换行
            write_charters({**good, "analyst": "第一行\n第二行"})
            with self.assertRaises(ValueError) as ctx:
                build.load_charters(root, roles)
            message = str(ctx.exception)
            self.assertIn("岗位「analyst」", message)
            self.assertIn("负责内容", message)
            self.assertIn("不得含换行", message)

    def test_removing_role_atomically_purges_stale_seat_directory(self):
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root)
            self.assertTrue((root / "seats/orca/auditor").is_dir())
            doc = {"roles": [r for r in build.load_config(root) if r["id"] != "auditor"]}
            (root / "src/roles.json").write_text(
                json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            # 新契约：charters 键集合恰等于 roles 的岗位 id，删岗位须同步删键。
            charters_doc = json.loads(
                (root / "src/bot-charters.json").read_text(encoding="utf-8")
            )
            charters_doc["charters"].pop("auditor")
            (root / "src/bot-charters.json").write_text(
                json.dumps(charters_doc, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            build.build_project(root)
            self.assertFalse((root / "seats/orca/auditor").exists())
            self.assertTrue((root / "seats/orca/reviewer").is_dir())

    def test_check_detects_byte_drift_stray_files_caches_and_legacy_products(self):
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root)
            self.assertEqual(build.check_project(root), [])

            charter = root / "seats/orca/coordinator/.agents/skills/using-mortise/SKILL.md"
            charter.write_bytes(charter.read_bytes() + b"drift\n")
            self.assertTrue(any("using-mortise/SKILL.md" in i for i in build.check_project(root)))
            build.build_project(root)
            self.assertEqual(build.check_project(root), [])

            stray = root / "seats/orca/reviewer/.agents/skills/verification-before-completion"
            (stray / "EXTRA.md").write_text("stray\n", encoding="utf-8")
            self.assertTrue(any("EXTRA.md" in i for i in build.check_project(root)))
            cli = subprocess.run(
                [sys.executable, str(MORTISE_ROOT / "scripts/build.py"), "--root", str(root), "--check"],
                capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
            self.assertIn("EXTRA.md", cli.stderr)

            # 生成物域以外的字节码缓存不算漂移，seats/ 里的算。
            build.build_project(root)
            for rel in ("tests/__pycache__", "scripts/__pycache__"):
                (root / rel).mkdir(parents=True, exist_ok=True)
            self.assertEqual(build.check_project(root), [])
            cache = root / "seats/orca/reviewer/.agents/skills/verification-before-completion/__pycache__"
            cache.mkdir(parents=True)
            (cache / "bad.pyc").write_bytes(b"pyc")
            cache_issues = build.check_project(root)
            self.assertTrue(any("漂移(字节码缓存)" in i for i in cache_issues), cache_issues)
            self.assertTrue(any("bad.pyc" in i for i in cache_issues), cache_issues)

            # 多余空目录、跨岗位目录软链、文件软链、文件可执行位漂移、旧产物悬空软链都要报。
            build.build_project(root)
            empty_dir = root / "seats/orca/reviewer/.agents/skills/extra-empty"
            empty_dir.mkdir(mode=0o755)
            empty_dir.chmod(0o755)
            self.assertTrue(any("多余(目录)" in i and "extra-empty" in i for i in build.check_project(root)))
            empty_dir.rmdir()

            cross_link = root / "seats/orca/reviewer/.agents/skills/orchestrating-plans"
            cross_link.symlink_to("../../coordinator/.agents/skills/orchestrating-plans")
            self.assertTrue(any("漂移(符号链接)" in i and "orchestrating-plans" in i for i in build.check_project(root)))
            cross_link.unlink()

            target_file = root / "seats/orca/reviewer/.agents/skills/using-mortise/SKILL.md"
            external_copy = root / "external-copy.md"
            external_copy.write_bytes(target_file.read_bytes())
            target_file.unlink()
            target_file.symlink_to(external_copy)
            self.assertTrue(any("漂移(符号链接)" in i and "using-mortise/SKILL.md" in i for i in build.check_project(root)))
            external_copy.unlink()

            build.build_project(root)
            (root / "seats/orca/reviewer/.agents/skills/using-mortise/SKILL.md").chmod(0o755)
            self.assertTrue(any("漂移(可执行位)" in i for i in build.check_project(root)))

            # 旧产物目录（含悬空软链）要报；目录权限不再比。
            build.build_project(root)
            (root / "roles").symlink_to("nonexistent-legacy-target")
            self.assertTrue(any("多余(旧产物)" in i and "roles" in i for i in build.check_project(root)))
            (root / "roles").unlink()
            (root / "seats/orca/reviewer/.agents/skills").chmod(0o777)
            self.assertEqual(build.check_project(root), [])

    def test_check_tolerates_umask_002_checkout_modes(self):
        """umask 002 检出形态（文件 0664、目录 0775）不算漂移。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root)
            for p in (root / "seats").rglob("*"):
                p.chmod(0o775 if p.is_dir() else 0o664)
            (root / "seats").chmod(0o775)
            self.assertEqual(build.check_project(root), [])

    def test_build_project_rolls_back_on_swap_failure_and_handles_dangling_symlink(self):
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root)
            self.assertEqual(build.check_project(root), [])

            orig_rename = Path.rename
            calls = {"n": 0}

            def failing_second_rename(self_path, target):
                calls["n"] += 1
                if calls["n"] == 2:
                    raise OSError("simulated swap failure")
                return orig_rename(self_path, target)

            Path.rename = failing_second_rename
            try:
                with self.assertRaises(OSError):
                    build.build_project(root)
            finally:
                Path.rename = orig_rename
            # 回滚后原有 seats/ 必须完好无损。
            self.assertEqual(build.check_project(root), [])

            # seats 为悬空软链时也能正常替换重建。
            shutil.rmtree(root / "seats")
            (root / "seats").symlink_to("nonexistent-seats-target")
            build.build_project(root)
            self.assertFalse((root / "seats").is_symlink())
            self.assertEqual(build.check_project(root), [])

    def test_schema_rejects_unknown_fields_missing_fields_and_bad_frontmatter(self):
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            roles = build.load_config(root)

            for field in (
                "includeBoard",
                "capabilities",
                "suggestedPrompts",
                "keywords",
                "gitRule",
                "injectRoster",
            ):
                bad = dict(roles[2])
                bad[field] = []
                with self.assertRaises(ValueError) as ctx:
                    build.validate_config(roles[:2] + [bad], root, require_skills=False)
                self.assertIn(field, str(ctx.exception))
            missing = {k: v for k, v in roles[2].items() if k != "boundaries"}
            with self.assertRaises(ValueError) as ctx:
                build.validate_config(roles[:2] + [missing], root, require_skills=False)
            self.assertIn("boundaries", str(ctx.exception))

            for bad_desc in ("长" * 161, None, 123, ["a"], "", "   "):
                bad_role = dict(roles[1])
                bad_role["description"] = bad_desc
                with self.assertRaises(ValueError) as ctx:
                    build.validate_config([roles[0], bad_role], root, require_skills=False)
                self.assertIn("description", str(ctx.exception))
            bad = dict(roles[2])
            bad["skills"] = ["no-such-skill"]
            with self.assertRaises(ValueError) as ctx:
                build.validate_config(roles[:2] + [bad], root, require_skills=True)
            self.assertIn("no-such-skill", str(ctx.exception))

            skill_md = root / "src/skills/clarifying-requirements/SKILL.md"
            skill_md.write_text(
                "---\nname: clarifying-requirements\ndescription: 帮你澄清需求\n---\n", encoding="utf-8"
            )
            with self.assertRaises(ValueError) as ctx:
                build.validate_config(roles, root, require_skills=True)
            self.assertIn("何时使用：", str(ctx.exception))


class ScenarioAssemblyTests(unittest.TestCase):
    """--target 场景组装：叠加进位、双源与未知场景报错、子树替换与子树比对。

    全部在 fixture 内自造场景夹具（往 make_fixture_root 拷出的
    src/scenarios/<target>/skills/ 写文件），不依赖真实场景内容。
    """

    def write_scene_file(self, root: Path, target: str, rel: str, content: str) -> Path:
        path = root / "src" / "scenarios" / target / "skills" / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def scene_seat_paths(self, root: Path, target: str, rid: str, rel: str) -> Path:
        return root / "seats" / target / rid / ".agents" / "skills" / rel

    def test_overlay_lands_only_in_skill_carrying_packages(self):
        """①叠加进位：带该技能的岗位包收到场景文件，不带的不收。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            self.write_scene_file(
                root, "orca",
                "finishing-a-development-branch/references/extra.md", "X",
            )
            build.build_project(root, "orca")
            coord = self.scene_seat_paths(
                root, "orca", "coordinator",
                "finishing-a-development-branch/references/extra.md",
            )
            self.assertTrue(coord.is_file(), "coordinator 带该技能，应收到场景叠加文件")
            self.assertEqual(coord.read_text(encoding="utf-8"), "X")
            reviewer = self.scene_seat_paths(
                root, "orca", "reviewer",
                "finishing-a-development-branch/references/extra.md",
            )
            self.assertFalse(reviewer.exists(), "reviewer 不带该技能，不应收到场景叠加文件")

        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            self.write_scene_file(
                root, "standalone",
                "verification-before-completion/NOTE.md", "N",
            )
            build.build_project(root, "standalone")
            for rid in ROLE_IDS:
                note = self.scene_seat_paths(
                    root, "standalone", rid,
                    "verification-before-completion/NOTE.md",
                )
                self.assertTrue(note.is_file(), f"{rid} 应收到 standalone 场景叠加文件")

    def test_double_source_collisions_name_both_paths(self):
        """②双源：同共享路径、占用生成路径（含花名册禁占）逐一触发。"""
        cases = [
            (
                "tracking-requirements/SKILL.md",
                "src/skills/tracking-requirements/SKILL.md",
            ),
            (
                "using-mortise/SKILL.md",
                ".agents/skills/using-mortise/SKILL.md",
            ),
            (
                "orchestrating-plans/references/role-roster.md",
                ".agents/skills/orchestrating-plans/references/role-roster.md",
            ),
        ]
        for scene_rel, occupied in cases:
            with self.subTest(scene_rel=scene_rel):
                with tempfile.TemporaryDirectory() as td:
                    root = make_fixture_root(Path(td))
                    self.write_scene_file(root, "orca", scene_rel, "X")
                    with self.assertRaises(ValueError) as ctx:
                        build.build_project(root, "orca")
                    message = str(ctx.exception)
                    self.assertIn("双源", message, scene_rel)
                    self.assertIn(
                        f"src/scenarios/orca/skills/{scene_rel}", message, scene_rel
                    )
                    self.assertIn(occupied, message, scene_rel)

    def test_unknown_target_fails_api_and_cli(self):
        """③未知场景：API 抛 ValueError；CLI 退出 1 且 stderr 含「未知场景」。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            with self.assertRaises(ValueError) as ctx:
                build.build_project(root, "no-such")
            self.assertIn("未知场景", str(ctx.exception))
            self.assertIn("no-such", str(ctx.exception))
            cli = subprocess.run(
                [sys.executable, str(MORTISE_ROOT / "scripts/build.py"),
                 "--root", str(root), "--target", "no-such"],
                capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
            self.assertIn("未知场景", cli.stderr)
            self.assertIn("no-such", cli.stderr)

    def test_standalone_has_no_manifest_and_orca_build_leaves_subtree_untouched(self):
        """④manifest 与子树：standalone 无 manifest 且恰为九岗位；orca 重建不动它。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root, "standalone")
            standalone = root / "seats/standalone"
            self.assertFalse((standalone / "manifest.json").exists())
            self.assertEqual(
                sorted(p.name for p in standalone.iterdir()), sorted(ROLE_IDS)
            )
            snapshot = {
                p.relative_to(root).as_posix(): (stat.S_IMODE(p.stat().st_mode), p.read_bytes())
                for p in sorted(standalone.rglob("*"))
                if p.is_file()
            }
            build.build_project(root)  # 缺省 orca
            self.assertTrue((root / "seats/orca/manifest.json").is_file())
            after = {
                p.relative_to(root).as_posix(): (stat.S_IMODE(p.stat().st_mode), p.read_bytes())
                for p in sorted(standalone.rglob("*"))
                if p.is_file()
            }
            self.assertEqual(snapshot, after, "orca 重建不得动 seats/standalone/ 子树")

    def test_check_scopes_stray_scan_to_target_subtree(self):
        """⑤check 范围：缺省只比对 orca；别的场景目录不算多余。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root, "standalone")
            build.build_project(root)  # 缺省 orca
            self.assertEqual(build.check_project(root), [])
            (root / "seats/standalone/STRAY.txt").write_text("s\n", encoding="utf-8")
            self.assertEqual(
                build.check_project(root), [],
                "缺省 check 只比对 orca，standalone 里的多余不算",
            )
            issues = build.check_project(root, "standalone")
            self.assertTrue(
                any("多余" in i and "STRAY.txt" in i for i in issues), issues
            )
            cli_build = subprocess.run(
                [sys.executable, str(MORTISE_ROOT / "scripts/build.py"),
                 "--root", str(root), "--target", "standalone"],
                capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(cli_build.returncode, 0, cli_build.stdout + cli_build.stderr)
            cli_check = subprocess.run(
                [sys.executable, str(MORTISE_ROOT / "scripts/build.py"),
                 "--root", str(root), "--target", "standalone", "--check"],
                capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(cli_check.returncode, 0, cli_check.stdout + cli_check.stderr)

    def test_standalone_products_pinned_modes(self):
        """⑥权限：standalone 产物目录 0755、文件 0644（钉模式）。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            old_umask = os.umask(0)
            try:
                build.build_project(root, "standalone")
            finally:
                os.umask(old_umask)
            seats = root / "seats"
            for d in [seats, *[p for p in seats.rglob("*") if p.is_dir()]]:
                self.assertEqual(stat.S_IMODE(d.stat().st_mode), 0o755, str(d))
            for f in [p for p in seats.rglob("*") if p.is_file()]:
                self.assertEqual(stat.S_IMODE(f.stat().st_mode), 0o644, str(f))

    def test_real_scenarios_land_in_matching_targets_only(self):
        """⑦真实场景互证（orca 侧）：orca 产物带场景叠加的 worktrees.md、
        不携带 git 建法脚本。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root, "orca")
            base = root / "seats/orca/coordinator/.agents/skills/orchestrating-plans"
            self.assertTrue(
                (base / "references/worktrees.md").is_file(),
                "orca 产物应含场景叠加的 worktrees.md",
            )
            self.assertFalse(
                (base / "scripts/worktree-open").exists(),
                "orca 产物不得携带 git 建法脚本 worktree-open",
            )

    def test_standalone_target_carries_git_scripts_and_no_orca_word(self):
        """⑧真实场景互证（standalone 侧）：产物带两脚本，全文无 orca 字样；
        excalidraw-canvas 只带共享区产物、不带 orca 场景叠加的 editor.md。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root, "standalone")
            base = root / "seats/standalone/coordinator/.agents/skills/orchestrating-plans"
            self.assertTrue((base / "scripts/worktree-open").is_file())
            self.assertTrue((base / "scripts/worktree-close").is_file())
            self.assertEqual(build.check_project(root, "standalone"), [])
            excalidraw_roles = {"coordinator", "analyst", "architect", "ux-designer"}
            for rid in ROLE_IDS:
                skill_dir = (
                    root / "seats/standalone" / rid / ".agents/skills/excalidraw-canvas"
                )
                if rid in excalidraw_roles:
                    self.assertTrue((skill_dir / "SKILL.md").is_file(), rid)
                    self.assertTrue((skill_dir / "scripts/lib.py").is_file(), rid)
                    self.assertFalse(
                        (skill_dir / "references/editor.md").exists(), rid
                    )
                else:
                    self.assertFalse(skill_dir.exists(), rid)
            seats = root / "seats/standalone"
            hits = []
            for path in sorted(seats.rglob("*")):
                if not path.is_file() or "__pycache__" in path.parts:
                    continue
                text = path.read_text(encoding="utf-8", errors="replace")
                if re.search(r"\borca\b", text, re.IGNORECASE):
                    hits.append(path.relative_to(root).as_posix())
            self.assertEqual(hits, [], "standalone 产物混入 orca 字样")

    def test_build_rejects_valid_symlink_at_target_subtree(self):
        """修复波1①：seats/<target>/ 为指向真目录的有效软链时拒绝构建，
        消息含「软链」并点名路径；CLI 退出 1 且 stderr 含「软链」。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            build.build_project(root, "orca")
            real = root / "seats-real-orca"
            shutil.move(str(root / "seats/orca"), str(real))
            (root / "seats/orca").symlink_to(real)
            self.assertTrue((root / "seats/orca").is_symlink())
            with self.assertRaises(ValueError) as ctx:
                build.build_project(root, "orca")
            message = str(ctx.exception)
            self.assertIn("软链", message)
            self.assertIn("seats/orca", message)
            cli = subprocess.run(
                [sys.executable, str(MORTISE_ROOT / "scripts/build.py"),
                 "--root", str(root), "--target", "orca"],
                capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
            self.assertIn("软链", cli.stderr)
            self.assertIn("seats/orca", cli.stderr)

    def test_overlay_rejects_stray_file_under_skills(self):
        """修复波1③①：skills/ 直下的散落文件不静默忽略，报错含「散落」
        并点名路径；CLI 退出 1。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            (root / "src/scenarios/orca/skills/stray.txt").write_text(
                "s\n", encoding="utf-8"
            )
            with self.assertRaises(ValueError) as ctx:
                build.build_project(root, "orca")
            message = str(ctx.exception)
            self.assertIn("散落", message)
            self.assertIn("stray.txt", message)
            cli = subprocess.run(
                [sys.executable, str(MORTISE_ROOT / "scripts/build.py"),
                 "--root", str(root), "--target", "orca"],
                capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
            self.assertIn("散落", cli.stderr)

    def test_overlay_rejects_unmatched_skill_dir(self):
        """修复波1③②：不匹配任何岗位技能集的场景技能目录不静默忽略，
        报错含「未匹配」并点名技能名；CLI 退出 1。"""
        with tempfile.TemporaryDirectory() as td:
            root = make_fixture_root(Path(td))
            self.write_scene_file(root, "orca", "no-such-skill/SKILL.md", "X")
            with self.assertRaises(ValueError) as ctx:
                build.build_project(root, "orca")
            message = str(ctx.exception)
            self.assertIn("未匹配", message)
            self.assertIn("no-such-skill", message)
            cli = subprocess.run(
                [sys.executable, str(MORTISE_ROOT / "scripts/build.py"),
                 "--root", str(root), "--target", "orca"],
                capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(cli.returncode, 1, cli.stdout + cli.stderr)
            self.assertIn("未匹配", cli.stderr)
            self.assertIn("no-such-skill", cli.stderr)


if __name__ == "__main__":
    unittest.main()
