"""Documentation tests: README and AGENTS.md describe the Orca seat-package
product.

README must carry the seat-package install & usage (one Bot per seat, the
per-seat purpose sentence pasted when the Bot is created, "一席一角"), and
carry no charter file or seating instruction, and drop all plugin-era
wording; AGENTS.md must describe the seat product and the seven content
redlines without listing forbidden literal tokens.
"""

import importlib.util
import json
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

from _shared import ROLE_IDS
from test_isolation_and_harnesses import iter_text_files

MORTISE_ROOT = Path(__file__).resolve().parents[1]

# Task 1 已落接口：前缀真源是 build.py 的 BOT_NAME_PREFIX；速查表「Bot 名称」列
# 的期望值用它拼装（验收 4 的「与 manifest 一致」——manifest name 同源拼装）。
_build_spec = importlib.util.spec_from_file_location(
    "mortise_build_for_readme", MORTISE_ROOT / "scripts" / "build.py"
)
BUILD_MODULE = importlib.util.module_from_spec(_build_spec)
_build_spec.loader.exec_module(BUILD_MODULE)
BOT_NAME_PREFIX = BUILD_MODULE.BOT_NAME_PREFIX


def _charters() -> dict[str, str]:
    """负责内容真源：src/bot-charters.json 的 {岗位id: 负责内容}。"""
    doc = json.loads(
        (MORTISE_ROOT / "src" / "bot-charters.json").read_text(encoding="utf-8")
    )
    return doc["charters"]


def _table_rows(text: str, header: str) -> list[str]:
    """Return all Markdown data rows immediately following ``header`` + separator."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line == header and i + 1 < len(lines) and lines[i + 1].startswith("| ---"):
            rows: list[str] = []
            for row in lines[i + 2 :]:
                if not row.startswith("|"):
                    break
                rows.append(row)
            return rows
    raise AssertionError(f"未找到表头: {header}")


def _section(text: str, heading: str) -> str:
    """标题行起至下一 `## ` 标题行前的切片；标题缺失抛 AssertionError。"""
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == heading)
    end = next(
        (j for j in range(start + 1, len(lines)) if lines[j].startswith("## ")),
        len(lines),
    )
    return "\n".join(lines[start:end])


class ReadmeTests(unittest.TestCase):
    def test_readme_lists_bot_name_purpose_and_duty_for_every_role(self):
        text = (MORTISE_ROOT / "README.md").read_text(encoding="utf-8")
        doc = json.loads((MORTISE_ROOT / "src/roles.json").read_text(encoding="utf-8"))
        charters = _charters()
        roles = doc["roles"]
        duty_rows = _table_rows(text, "| 岗位 | Bot 名称 | 职责 |")
        purpose_rows = _table_rows(text, "| 岗位 | 负责内容（建 Bot 时原样填入） |")
        self.assertEqual(len(duty_rows), len(roles))
        self.assertEqual(len(purpose_rows), len(roles))
        for role, d_row, p_row in zip(roles, duty_rows, purpose_rows):
            self.assertEqual(
                d_row,
                f"| {role['zhName']} | {BOT_NAME_PREFIX + role['zhName']} | {role['description']} |",
                role["id"],
            )
            self.assertEqual(
                p_row,
                f"| {role['zhName']} | {charters[role['id']]} |",
                role["id"],
            )
        for tok in ("--chat new", "--chat <id>", "Home Chat"):
            self.assertEqual(text.count(tok), 1, tok)
        self.assertEqual(text.count("--chat"), 2, "--chat")
        self.assertEqual(text.lower().count("home chat"), 1, "home chat")

    def test_readme_install_section_is_complete(self):
        text = (MORTISE_ROOT / "README.md").read_text(encoding="utf-8")
        for needle in (
            "scripts/install.py",
            "scripts/update.py",
            "Mortise 更新结果",
            "安装目录固定为",
            "备选：手动安装",
            "请把 Mortise 安装到这台机器的 Orca 里",
            "git clone https://github.com/z20251130/mortise.git",
            "一行都不要省",
            "对每张标「本次出卡」的卡片点 Create bot",
            "名称填速查表里的 Bot 名称",
            "orca repo add --path ~/mortise/seats/orca/<岗位id> --kind folder",
            "关联项目",
            "只关联自己岗位的项目",
            "设置 → 技能 → 关联项目",
            "点名目标仓库目录",
            "seats/orca/coordinator/.agents/skills/viewing-ledger-board/board/serve.py",
            "如果这次更新改了负责内容表里的话",
            "只在建 Bot 时填一次",
            "9 个岗位",
            "九个岗位",
            "九个角色速查",
            "除统筹官外的各专业岗位 Bot 均可直接对话独立使用",
            "worktree 由 Orca 建",
            "侧栏可见",
        ):
            self.assertIn(needle, text, needle)
        for rid in ROLE_IDS:
            self.assertIn(f"`{rid}`", text, rid)
        for gone in (
            "四宿主安装", "/plugin marketplace add", "<统筹官插件路径>",
            "落座", "SOUL.md", "before-mortise",
            "版本库红线一句话", "--port 28080",
            "~/.mortise", "想装到别处", "<Mortise 目录>",
            "设置里改",
            "7 个岗位", "七个角色", "七个岗位",
            "8 个岗位", "八个岗位", "八个角色速查",
        ):
            self.assertNotIn(gone, text)

    def test_readme_has_legacy_rename_guide_section(self):
        """「旧版已装怎么改名」一节：界面改名、什么都不丢、名字须与速查表一致。"""
        text = (MORTISE_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("## 旧版已装怎么改名", text)
        section = _section(text, "## 旧版已装怎么改名")
        for needle in (
            "Orca 界面改名", "什么都不丢", "完全一致", "U+00B7", "首尾不带空格",
            "拼不一致会提示", "改不了名也不影响使用",
            "留一个", "别再把旧 Bot 改成同名", "会重名",
            "重名只会来自手动新建撞上已有 Bot", "安装器已堵住重复出卡",
        ):
            self.assertIn(needle, section, needle)

    def test_agents_md_describes_the_seat_product(self):
        text = (MORTISE_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for needle in (
            "seats/orca/",
            "viewing-ledger-board",
            "不由本仓生成",
            "七条内容红线",
            "REDLINE_GROUPS",
            "test_skill_wording.py",
            "LEGACY_WORDS",
            "run-all.sh",
            "不修改本仓以外的任何文件",
            "src/bot-charters.json",
            "scripts/install.py",
            "scripts/update.py",
            ".install-state.json",
            "除统筹官外的 8 个岗位包",
            "9 个 Orca 岗位包",
            "src/scenarios/",
        ):
            self.assertIn(needle, text, needle)
        for gone in (
            "roles/<id>",
            "roles/**",
            "四宿主",
            "项目元数据",
            "src/board/",
            "marketplace.json",
            "六条内容红线",
            "插件根",
            "插件路径",
            "SOUL.md",
            "soul.md.tmpl",
            "章程指引",
            "README 里有 7 句",
            "除统筹官外的 6 个岗位包",
            "7 个 Orca 岗位包",
            "README 里有 8 句",
            "除统筹官外的 7 个岗位包",
            "8 个 Orca 岗位包",
        ):
            self.assertNotIn(gone, text, gone)

    def test_session_routing_tokens_stay_out_of_cross_platform_src(self):
        targets = [
            p
            for sub in ("src/skills", "src/harness")
            for p in iter_text_files(MORTISE_ROOT / sub)
        ]
        targets.append(MORTISE_ROOT / "src/roles.json")
        hits = []
        for p in targets:
            content = p.read_text(encoding="utf-8").lower()
            for tok in ("--chat", "home chat"):
                if tok in content:
                    hits.append(f"{p.relative_to(MORTISE_ROOT).as_posix()}: {tok}")
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
