"""几个测试套件共用的常量和小工具。"""

import re

ROLE_IDS = (
    "coordinator",
    "analyst",
    "architect",
    "developer",
    "debugger",
    "reviewer",
    "auditor",
    "skill-writer",
    "ux-designer",
)

BOOTSTRAP_PREFIX = "何时使用："
FRONTMATTER_BUDGET = 1024


def _j(*parts: str) -> str:
    return "".join(parts)


FORBIDDEN_FRAGMENTS = (
    # 零飞书（远程文档载体、其 CLI、--doc 卡片字段、飞书侧 tick）
    ("飞", "书"),
    ("lark", "-cli"),
    ("tick", "_feis", "hu"),
    ("--", "doc"),
    ("document", "-carriers"),
    # 零子代理机制（宿主子代理工具名与禁用语句）
    ("子", "代理"),
    ("spawn", "_agent"),
    ("wait", "_agent"),
    ("followup", "_task"),
    ("invoke", "_subagent"),
    ("<SUB", "AGENT-STOP>"),
    # 零模型名称/档位提示词
    # 注：spec §3.5 原文只点名「最强/标准档/便宜/中/高一档模型」「显式指定模型」；
    # 这里把整词「模型」与「最弱模型」一并拼禁，属超出红线的有意加严——
    # 防止任何模型名路由话术换词回流。
    ("最强", "模型"),
    ("最弱", "模型"),
    ("模", "型"),
    ("标准", "档"),
    ("便宜", "档"),
    ("中", "档"),
    ("高", "档"),
    # 零 Worktree 规则
    ("work", "tree"),
    ("Work", "tree"),
    ("工作", "树"),
    # 零可视化伴侣（浏览器网页服务）
    ("visual", "-companion"),
    ("server", ".cjs"),
    ("start", "-server"),
    ("stop", "-server"),
    ("helper", ".js"),
    ("frame", "-template"),
    # 零旧品牌字样
    ("h", "one"),
    ("H", "one"),
)

FORBIDDEN_PURIFICATION = tuple(_j(*frags) for frags in FORBIDDEN_FRAGMENTS)


def parse_frontmatter(text: str, source: str) -> dict:
    """解析 SKILL.md 头部：仅允许 --- 起闭的 YAML 块内 name/description 两个单行键。"""
    lines = text.split("\n")
    if not lines or lines[0].rstrip("\r") != "---":
        raise AssertionError(f"{source}: SKILL.md 必须以 --- 起始的 frontmatter 开头")
    end = None
    for i in range(1, len(lines)):
        if lines[i].rstrip("\r") == "---":
            end = i
            break
    if end is None:
        raise AssertionError(f"{source}: frontmatter 未以 --- 闭合")
    fields: dict = {}
    for raw in lines[1:end]:
        line = raw.rstrip("\r").strip()
        if not line:
            continue
        m = re.match(r"^([A-Za-z][A-Za-z0-9-]*):(.*)$", line)
        if not m:
            raise AssertionError(f"{source}: frontmatter 行非法: {line!r}")
        key, value = m.group(1), m.group(2).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key in fields:
            raise AssertionError(f"{source}: frontmatter 字段重复: {key}")
        fields[key] = value
    unknown = set(fields) - {"name", "description"}
    if unknown:
        raise AssertionError(f"{source}: frontmatter 含未知字段: {sorted(unknown)}")
    for key in ("name", "description"):
        if key not in fields:
            raise AssertionError(f"{source}: frontmatter 缺少 {key}")
    return fields
