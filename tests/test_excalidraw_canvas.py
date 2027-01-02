"""excalidraw-canvas 技能单测：scripts/lib.py 原语与边界。"""

import sys

sys.dont_write_bytecode = True

import ast
import copy
import importlib.util
import json
import random
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
LIB_PATH = ROOT / "src" / "skills" / "excalidraw-canvas" / "scripts" / "lib.py"


def load_lib():
    spec = importlib.util.spec_from_file_location("excalidraw_canvas_lib", LIB_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


lib = load_lib()
SOURCE = LIB_PATH.read_text(encoding="utf-8")


class LibTests(unittest.TestCase):
    def test_no_global_mutable_state_or_seeded_rng(self):
        for forbidden in ("random.seed(", "gen.py", "梳理师", "Orca", "orca"):
            self.assertNotIn(forbidden, SOURCE)
        tree = ast.parse(SOURCE)
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0, "只允许绝对导入标准库")
                imported.add((node.module or "").split(".")[0])
        stdlib = set(getattr(sys, "stdlib_module_names", ())) or {
            "random",
            "time",
            "unicodedata",
        }
        self.assertTrue(imported <= stdlib, f"存在非标准库 import: {sorted(imported - stdlib)}")
        for attr in ("E", "step_box", "NOW"):
            self.assertFalse(hasattr(lib, attr), f"模块不应暴露全局状态 {attr}")
        before = random.getstate()
        load_lib()
        self.assertEqual(random.getstate(), before, "import 不应改动全局 random 种子")

    def test_tw_widths(self):
        self.assertEqual(lib.tw("", 16), 0.0)
        self.assertEqual(lib.tw("中", 20), 20.0)
        self.assertEqual(lib.tw(" ", 10), 3.0)
        self.assertEqual(lib.tw(".", 10), 3.6)
        self.assertEqual(lib.tw("A", 10), 5.6)
        for size in (10, 16):
            for ch in "·.,:;'|!()[]-":
                self.assertAlmostEqual(
                    lib.tw(ch, size), 0.36 * size, places=10, msg=f"窄标点 {ch!r} 宽度错误"
                )

    def test_rect_and_ellipse_geometry(self):
        self.assertEqual((lib.FONT, lib.LH), (5, 1.25))
        self.assertEqual(
            (lib.INK, lib.BLUE, lib.ORANGE, lib.GREEN, lib.RED, lib.GRAY),
            ("#1e1e1e", "#1971c2", "#e67700", "#2f9e44", "#e03131", "#868e96"),
        )
        r = lib.rect(10, 20, 100, 40, sharp=False)
        self.assertEqual(r["type"], "rectangle")
        self.assertEqual(r["roundness"], {"type": 3})
        self.assertEqual(r["strokeColor"], lib.INK)
        self.assertEqual(r["backgroundColor"], "transparent")
        sharp = lib.rect(0, 0, 10, 10, sharp=True)
        self.assertEqual(sharp["type"], "rectangle")
        self.assertIsNone(sharp["roundness"])
        e = lib.ellipse(100, 50, 20)
        self.assertEqual(
            (e["type"], e["x"], e["y"], e["width"], e["height"]),
            ("ellipse", 90, 40, 20, 20),
        )
        self.assertEqual(e["strokeColor"], lib.INK)
        self.assertEqual(e["backgroundColor"], "transparent")

    def test_text_free_multiline_and_empty(self):
        empty = lib.text(0, 0, "")
        self.assertIsNone(empty["containerId"])
        self.assertEqual(empty["lineHeight"], 1.25)
        self.assertEqual(empty["fontFamily"], 5)
        self.assertEqual(empty["width"], 0.0)
        self.assertEqual(empty["height"], 16 * 1.25)
        multi = lib.text(10, 20, "甲乙\nA.", size=16, group="g1")
        self.assertIsNone(multi["containerId"])
        self.assertEqual(multi["lineHeight"], 1.25)
        self.assertEqual(multi["fontFamily"], 5)
        self.assertEqual(multi["text"], "甲乙\nA.")
        self.assertEqual(multi["originalText"], "甲乙\nA.")
        self.assertEqual(multi["width"], lib.tw("甲乙", 16))
        self.assertEqual(multi["height"], 2 * 16 * 1.25)

    def test_arrow_binding_negative_coords_and_validation(self):
        ar = lib.arrow((100, 100), [(0, 0), (-40, -30)])
        self.assertEqual((ar["width"], ar["height"]), (40, 30))
        self.assertIsNone(ar["roundness"])
        rounded = lib.arrow((0, 0), [(0, 0), (50, 20)], sharp=False)
        self.assertEqual(rounded["roundness"], {"type": 2})
        with self.assertRaises(ValueError):
            lib.arrow((0, 0), [])
        with self.assertRaises(ValueError):
            lib.arrow((0, 0), [(0, 0)])
        b1 = lib.rect(0, 0, 80, 40)
        b2 = lib.rect(200, 0, 80, 40)
        before1 = copy.deepcopy(b1["boundElements"])
        before2 = copy.deepcopy(b2["boundElements"])
        bound = lib.arrow(
            (40, 20), [(0, 0), (100, 0)], start_box=b1["id"], end_box=b2["id"]
        )
        self.assertEqual(bound["startBinding"]["elementId"], b1["id"])
        self.assertEqual(bound["endBinding"]["elementId"], b2["id"])
        self.assertEqual(b1["boundElements"], before1)
        self.assertEqual(b2["boundElements"], before2)
        lib.bind(b1, bound)
        lib.bind(b1, bound)
        self.assertEqual(b1["boundElements"], [{"id": bound["id"], "type": "arrow"}])

    def test_scene_v2_skeleton_json_and_non_mutation(self):
        els = [lib.rect(0, 0, 100, 60), lib.text(10, 10, "你好")]
        snapshot = copy.deepcopy(els)
        s = lib.scene(els, font_family=2, bg="#f8f9fa")
        self.assertEqual(s["type"], "excalidraw")
        self.assertEqual(s["version"], 2)
        self.assertEqual(
            s["appState"],
            {"gridSize": None, "viewBackgroundColor": "#f8f9fa", "currentItemFontFamily": 2},
        )
        self.assertEqual(s["files"], {})
        self.assertEqual(s["elements"], snapshot)
        self.assertEqual(els[1]["fontFamily"], 5)
        self.assertNotIn("fontFamily", els[0])
        els.append(lib.ellipse(0, 0, 10))
        self.assertEqual(len(s["elements"]), 2)
        self.assertEqual(json.loads(json.dumps(s, ensure_ascii=False)), s)
        self.assertNotEqual(lib.uid(), lib.uid())
        self.assertGreaterEqual(lib.sid(), 1)
        self.assertLessEqual(lib.sid(), 2**31 - 1)
        updated = lib.base("rectangle", 0, 0, 1, 1)["updated"]
        self.assertIsInstance(updated, int)
        self.assertGreater(updated, 0)
        self.assertLess(abs(updated - int(time.time() * 1000)), 5000)
        with mock.patch("time.time", side_effect=[1000.0, 2000.0]):
            self.assertEqual(lib.base("rectangle", 0, 0, 1, 1)["updated"], 1000000)
            self.assertEqual(lib.base("rectangle", 0, 0, 1, 1)["updated"], 2000000)


if __name__ == "__main__":
    unittest.main()
