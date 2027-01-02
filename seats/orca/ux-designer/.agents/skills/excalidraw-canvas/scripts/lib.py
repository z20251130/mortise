"""Stateless Excalidraw v2 scene primitives: rect/ellipse/text/arrow/bind/scene."""

import random
import time
import unicodedata

FONT = 5
LH = 1.25
INK = "#1e1e1e"
BLUE = "#1971c2"
ORANGE = "#e67700"
GREEN = "#2f9e44"
RED = "#e03131"
GRAY = "#868e96"


def sid():
    return random.randint(1, 2**31 - 1)


def uid():
    return "m%016x" % random.getrandbits(64)


def tw(s, size):
    """Rough text width: full-width CJK = size, Latin ≈ 0.56 size, narrow punctuation ≈ 0.36 size."""
    units = 0
    for ch in s:
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            units += 100
        elif ch == " ":
            units += 30
        elif ch in "·.,:;'|!()[]-":
            units += 36
        else:
            units += 56
    return units * size / 100


def base(t, x, y, w, h, stroke=INK, bg="transparent", sw=2, style="solid", rough=1,
         fill="solid", group=None, round_=None, opacity=100):
    return {
        "id": uid(), "type": t, "x": x, "y": y, "width": w, "height": h, "angle": 0,
        "strokeColor": stroke, "backgroundColor": bg, "fillStyle": fill, "strokeWidth": sw,
        "strokeStyle": style, "roughness": rough, "opacity": opacity,
        "groupIds": [group] if group else [], "frameId": None, "index": None,
        "roundness": round_, "seed": sid(), "version": 1, "versionNonce": sid(),
        "isDeleted": False, "boundElements": [], "updated": int(time.time() * 1000),
        "link": None, "locked": False,
    }


def rect(x, y, w, h, stroke=INK, bg="transparent", sw=2, style="solid", rough=1,
         group=None, sharp=False, opacity=100):
    return base("rectangle", x, y, w, h, stroke, bg, sw, style, rough, "solid", group,
                None if sharp else {"type": 3}, opacity)


def ellipse(cx, cy, d, stroke=INK, bg="transparent", group=None):
    return base("ellipse", cx - d / 2, cy - d / 2, d, d, stroke, bg, 2, "solid", 1,
                "solid", group)


def text(x, y, s, size=16, color=INK, align="left", group=None, valign="top", family=FONT):
    lines = s.split("\n")
    w = max(tw(line, size) for line in lines)
    h = len(lines) * size * LH
    el = base("text", x, y, w, h, color, "transparent", 1, "solid", 0, "solid", group, None)
    el.update({
        "strokeColor": color, "text": s, "originalText": s, "fontSize": size,
        "fontFamily": family, "textAlign": align, "verticalAlign": valign,
        "containerId": None, "lineHeight": LH, "autoResize": True,
    })
    return el


def arrow(start, points, color=INK, sw=2, style="solid", group=None, start_box=None,
          end_box=None, start_focus=0.0, end_focus=0.0, start_head=None,
          end_head="arrow", sharp=True):
    if len(points) < 2:
        raise ValueError("arrow requires at least two points")
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    el = base("arrow", start[0], start[1], max(xs) - min(xs), max(ys) - min(ys), color,
              "transparent", sw, style, 0, "solid", group,
              None if sharp else {"type": 2})
    el.update({
        "points": points, "lastCommittedPoint": None,
        "startBinding": {"elementId": start_box, "focus": start_focus, "gap": 4}
        if start_box else None,
        "endBinding": {"elementId": end_box, "focus": end_focus, "gap": 4}
        if end_box else None,
        "startArrowhead": start_head, "endArrowhead": end_head, "elbowed": False,
    })
    return el


def bind(box, ar):
    links = box.get("boundElements") or []
    entry = {"id": ar["id"], "type": "arrow"}
    if entry not in links:
        links.append(entry)
    box["boundElements"] = links


def scene(elements, *, font_family=FONT, bg="#ffffff"):
    return {
        "type": "excalidraw",
        "version": 2,
        "source": "https://excalidraw.com",
        "elements": list(elements),
        "appState": {
            "gridSize": None,
            "viewBackgroundColor": bg,
            "currentItemFontFamily": font_family,
        },
        "files": {},
    }
