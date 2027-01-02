#!/usr/bin/env python3
"""Example: 梳理师提问回路 swimlane → .excalidraw. Run: python3 gen.py <out.excalidraw>"""
import json, random, sys, time, unicodedata
from lib import *  # noqa

OUT = sys.argv[1]
NOW = int(time.time() * 1000)
FONT = 5          # Excalifont / Xiaolai (the Orca Excalidraw plugin's hand-drawn CJK fallback)
LH = 1.25
INK = "#1e1e1e"
BLUE, ORANGE, GREEN, RED, GRAY = "#1971c2", "#e67700", "#2f9e44", "#e03131", "#868e96"
random.seed(71)


def sid():
    return random.randint(1, 2**31 - 1)


def uid():
    return "m%016x" % random.getrandbits(64)


def tw(s, size):
    """Rough text width: full-width CJK = size, Latin ≈ 0.56 size, narrow punctuation ≈ 0.3 size."""
    w = 0.0
    for ch in s:
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            w += size
        elif ch == " ":
            w += size * 0.3
        elif ch in "·.,:;'|!()[]-":
            w += size * 0.36
        else:
            w += size * 0.56
    return w


def base(t, x, y, w, h, stroke=INK, bg="transparent", sw=2, style="solid", rough=1,
         fill="solid", group=None, round_=None, opacity=100):
    return {
        "id": uid(), "type": t, "x": x, "y": y, "width": w, "height": h, "angle": 0,
        "strokeColor": stroke, "backgroundColor": bg, "fillStyle": fill, "strokeWidth": sw,
        "strokeStyle": style, "roughness": rough, "opacity": opacity,
        "groupIds": [group] if group else [], "frameId": None, "index": None,
        "roundness": round_, "seed": sid(), "version": 1, "versionNonce": sid(),
        "isDeleted": False, "boundElements": [], "updated": NOW, "link": None, "locked": False,
    }


def rect(x, y, w, h, stroke=INK, bg="transparent", sw=2, style="solid", rough=1, group=None, sharp=False, opacity=100):
    return base("rectangle", x, y, w, h, stroke, bg, sw, style, rough, "solid", group,
                None if sharp else {"type": 3}, opacity)


def ellipse(cx, cy, d, stroke, bg, group=None):
    return base("ellipse", cx - d / 2, cy - d / 2, d, d, stroke, bg, 2, "solid", 1, "solid", group)


def text(x, y, s, size=16, color=INK, align="left", group=None, valign="top", family=FONT):
    lines = s.split("\n")
    w = max(tw(l, size) for l in lines)
    h = len(lines) * size * LH
    el = base("text", x, y, w, h, color, "transparent", 1, "solid", 0, "solid", group, None)
    el.update({"strokeColor": color, "text": s, "originalText": s, "fontSize": size, "fontFamily": family,
               "textAlign": align, "verticalAlign": valign, "containerId": None, "lineHeight": LH,
               "autoResize": True})
    return el


def arrow(start, points, color=INK, sw=2, style="solid", group=None, start_box=None, end_box=None,
          start_focus=0.0, end_focus=0.0, start_head=None, end_head="arrow"):
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    el = base("arrow", start[0], start[1], max(xs) - min(xs), max(ys) - min(ys), color, "transparent",
              sw, style, 0, "solid", group, None)
    el.update({"points": points, "lastCommittedPoint": None,
               "startBinding": {"elementId": start_box, "focus": start_focus, "gap": 4} if start_box else None,
               "endBinding": {"elementId": end_box, "focus": end_focus, "gap": 4} if end_box else None,
               "startArrowhead": start_head, "endArrowhead": end_head, "elbowed": False})
    return el


def bind(box, ar):
    box["boundElements"].append({"id": ar["id"], "type": "arrow"})


E = []


def step_box(x, y, w, h, n, label, color, tag=None, tag_bg=None):
    """A numbered process box: rounded rect + number badge + label (+ optional pill tag)."""
    g = uid()
    bx = rect(x, y, w, h, color, "#ffffff", 2, "solid", 1, g)
    E.append(bx)
    cx, cy = x + 32, y + h / 2
    badge = ellipse(cx, cy, 28, "#343a40", "#343a40", g)
    E.append(badge)
    nt = text(cx - 4.5, cy - 9, str(n), 14, "#ffffff", group=g, family=2)
    E.append(nt)
    tx = x + 58
    E.append(text(tx, y + (h - 16 * LH) / 2, label, 16, INK, group=g))
    if tag:
        tw_ = tw(tag, 12)
        px = tx + tw(label, 16) + 14
        pill = rect(px, y + h / 2 - 12, tw_ + 16, 24, color, tag_bg or "#fff", 1.5, "solid", 1, g)
        E.append(pill)
        E.append(text(px + 8, y + h / 2 - 7.5, tag, 12, color, group=g))
    return bx


E = []
import lib
_ = [lib, random, time, unicodedata]
# ---------- title ----------
E.append(text(40, -50, "梳理师的提问怎么到你眼前", 26, INK))
E.append(text(40, -12, "两条路 · 三次记录 · 一处留白。指着编号说即可。", 14, GRAY))

# ---------- lanes ----------
LANE_Y, LANE_H = 40, 780
lanes = [("业主", 40, 400, "#fff4e6"), ("统筹官", 440, 540, "#edf2ff"), ("梳理师", 980, 540, "#ebfbee")]
for name, x, w, bg in lanes:
    E.append(rect(x, LANE_Y, w, LANE_H, "#ced4da", bg, 1, "solid", 1, sharp=True))
    E.append(rect(x, LANE_Y, w, 44, "#343a40", "#343a40", 1, "solid", 1, sharp=True))
    E.append(text(x + w / 2 - tw(name, 20) / 2, LANE_Y + 10, name, 20, "#ffffff", family=2))

# ---------- row 1: 1 → 2 ----------
b1 = step_box(520, 130, 260, 56, 1, "派单 · 交接单", BLUE)
b2 = step_box(1060, 130, 280, 56, 2, "有问题要问业主", INK)
a12 = arrow((780, 158), [[0, 0], [280, 0]], INK, 2, start_box=b1["id"], end_box=b2["id"])
E.append(a12); bind(b1, a12); bind(b2, a12)

# ---------- path A: 2 → (reply) → 3 ----------
aA = arrow((1200, 186), [[0, 0], [0, 54], [-530, 54], [-530, 104]], BLUE, 2,
           start_box=b2["id"], end_box=None, start_focus=0.0)
E.append(aA)
E.append(text(700, 212, "路 A · 回件（orchestration reply）", 15, BLUE))
b3 = step_box(520, 290, 320, 56, 3, "挂 needs-you", BLUE, tag="#48 修的", tag_bg="#e7f5ff")
aA["endBinding"] = {"elementId": b3["id"], "focus": 0.0, "gap": 4}
bind(b2, aA); bind(b3, aA)

# ---------- 3 → owner (needs-you) ----------
a34 = arrow((520, 318), [[0, 0], [-290, 0], [-290, 132]], INK, 2,
            start_box=b3["id"], end_box=None, start_focus=0.0)
E.append(a34)
E.append(text(250, 380, "醒目提醒 · 卡上有题、有选项", 15, INK))
b4 = step_box(100, 450, 260, 56, 4, "卡上答", GREEN)
a34["endBinding"] = {"elementId": b4["id"], "focus": 0.0, "gap": 4}
bind(b3, a34); bind(b4, a34)

# ---------- fork note ----------
E.append(rect(460, 556, 540, 36, GRAY, "#f8f9fa", 1.5, "dashed", 1))
E.append(text(478, 564, "↓ 同一个 ②，另一条出口（12-31 你知情留下的）", 14, GRAY))

# ---------- path B: 2 → owner directly ----------
aB = arrow((1300, 186), [[0, 0], [0, 434], [-1050, 434], [-1050, 494]], ORANGE, 2,
           start_box=b2["id"], end_box=None, start_focus=0.7)
E.append(aB)
E.append(text(560, 594, "路 B · 派工会话里直接问（绕过统筹官）", 15, ORANGE))
b5 = step_box(100, 680, 300, 56, 5, "看得到靠运气", ORANGE, tag="留白", tag_bg="#fff4e6")
aB["endBinding"] = {"elementId": b5["id"], "focus": 0.0, "gap": 4}
bind(b2, aB); bind(b5, aB)

# ---------- bottom cards ----------
cards = [
    ("#48 · 12-31 面客断层修复", BLUE,
     "你选最小范围：只修路 A 的 ③。\n路 B 写进 spec 非目标 3——「明示留白，不是缺口」。"),
    ("#73 精简二轮 · 走了路 A", GREEN,
     "我交接单写「回件我即转 needs-you」\n→ 梳理师回件 2 题 → ③ → 你答。"),
    ("#71 writing-skills · 走了路 B", RED,
     "我交接单写「请与业主确认」\n→ 梳理师在派工会话里问你 → 你碰巧翻到。"),
]
for i, (title, color, body) in enumerate(cards):
    x = 40 + i * 490
    E.append(rect(x, 840, 460, 140, "#ced4da", "#ffffff", 1.5, "solid", 1))
    E.append(rect(x, 840, 460, 6, color, color, 1, "solid", 0, sharp=True))
    E.append(ellipse(x + 26, 872, 12, color, color))
    E.append(text(x + 44, 862, title, 16, INK))
    E.append(text(x + 20, 904, body, 14, "#495057"))

# ---------- hard constraint note ----------
E.append(rect(40, 1010, 1440, 72, GRAY, "#f8f9fa", 1.5, "dashed", 1))
E.append(text(60, 1024, "硬约束：梳理师挂不了我的卡（Orca 跨 Bot 拒改状态）——所以路 A 是它唯一能走通的回程。", 15, INK))
E.append(text(60, 1050, "两条路走哪条，只看我交接单写哪一句。", 15, INK))

doc = {
    "type": "excalidraw",
    "version": 2,
    "source": "https://excalidraw.com",
    "elements": E,
    "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff", "currentItemFontFamily": FONT},
    "files": {},
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=1)
print(f"wrote {OUT}: {len(E)} elements, {len(json.dumps(doc, ensure_ascii=False))/1024:.1f} KB")
