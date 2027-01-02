"""Excalidraw .excalidraw scene primitives: rect/ellipse/text/arrow/bind. See gen.py for a full example."""
"""Generate the 梳理师提问回路 swimlane as an .excalidraw scene (Excalidraw format v2)."""
import random, time, unicodedata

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


