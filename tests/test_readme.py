"""Documentation tests: README and AGENTS.md describe the Orca seat-package
product.

README must carry the seat-package install & usage (one Bot per seat, the
per-seat purpose sentence pasted when the Bot is created, "一席一角"), and
carry no charter file or seating instruction, and drop all plugin-era
wording; AGENTS.md must describe the seat product and the seven content
redlines without listing forbidden literal tokens.
"""

import json
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

from _shared import ROLE_IDS

MORTISE_ROOT = Path(__file__).resolve().parents[1]

PURPOSE = (
    "你是**{zhName}**岗位。开始任何回应或行动之前，先调用 `using-mortise` 技能读你的岗位章程，"
    "并照它行事；整个会话期间你就是这个岗位。"
)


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


class ReadmeTests(unittest.TestCase):
    def test_readme_lists_bot_name_purpose_and_duty_for_every_role(self):
        text = (MORTISE_ROOT / "README.md").read_text(encoding="utf-8")
        doc = json.loads((MORTISE_ROOT / "src/roles.json").read_text(encoding="utf-8"))
        roles = doc["roles"]
        duty_rows = _table_rows(text, "| 岗位 | Bot 名称 | 职责 |")
        purpose_rows = _table_rows(text, "| 岗位 | 负责内容（建 Bot 时原样填入） |")
        self.assertEqual(len(duty_rows), len(roles))
        self.assertEqual(len(purpose_rows), len(roles))
        for role, d_row, p_row in zip(roles, duty_rows, purpose_rows):
            self.assertEqual(
                d_row,
                f"| {role['zhName']} | {role['zhName']} | {role['description']} |",
                role["id"],
            )
            purpose = PURPOSE.format(zhName=role["zhName"])
            self.assertEqual(
                p_row,
                f"| {role['zhName']} | {purpose} |",
                role["id"],
            )

    def test_readme_install_section_is_complete(self):
        text = (MORTISE_ROOT / "README.md").read_text(encoding="utf-8")
        for needle in (
            "orca repo add --path <Mortise 目录>/seats/orca/<岗位id> --kind folder",
            "关联项目",
            "只关联自己岗位的项目",
            "设置 → 技能 → 关联项目",
            "点名目标仓库目录",
            "seats/orca/coordinator/.agents/skills/viewing-ledger-board/board/serve.py",
        ):
            self.assertIn(needle, text, needle)
        for rid in ROLE_IDS:
            self.assertIn(f"`{rid}`", text, rid)
        for gone in (
            "四宿主安装", "/plugin marketplace add", "<统筹官插件路径>",
            "落座", "SOUL.md", "before-mortise",
            "版本库红线一句话", "--port 28080",
        ):
            self.assertNotIn(gone, text)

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
        ):
            self.assertNotIn(gone, text, gone)


if __name__ == "__main__":
    unittest.main()
