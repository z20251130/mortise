#!/usr/bin/env python3
"""需求看板能力:解析 docs/mortise/<夹>/README.md 卡片、统计 plan 翻勾,出 /api/requirements.json。

契约:NAME/ORDER/ROUTES 三键;路由三种 kind——
page(能力目录内文件)、api(handler(仓库根)→可 JSON 序列化对象)、data(仓库根相对文件或目录前缀)。
宿主见 ../../serve.py;新增能力零改宿主。
"""
import re
from pathlib import Path

NAME = '需求看板'
ORDER = 0

# 事件行:秒级时间戳;日期-only 行(存量迁移卡)也认——缺时间按日期解析,ts 字典序不乱
EVENT_RE = re.compile(r'^  - (\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2}:\d{2})?) (.+)$')
CHECKED_RE = re.compile(r'^- \[x\]')
UNCHECKED_RE = re.compile(r'^- \[ \]')
# 卡片 schema 冻结的必需字段行前缀(缺任一 = 残卡,跳过)
FIELD_PREFIXES = ('- ID：', '- 类型：', '- 状态：', '- 优先级：', '- 变更记录：')


def parse_card(text):
    """按卡片 schema 取字段;缺任一必需字段返回 None(残卡跳过,不炸端点)。
    产物段为可选节:缺失无键,段内非「  - 」杂行宽容跳过。"""
    card = {}
    in_log = False
    in_art = False
    events = []
    for line in text.splitlines():
        if line.startswith('# ') and 'title' not in card:
            card['title'] = line[len('# '):]
        elif line.startswith(FIELD_PREFIXES):
            card.setdefault(line[:line.index('：') + 1], line[line.index('：') + 1:])
            if line.startswith('- 变更记录：'):
                in_log = True
                in_art = False
        elif line.startswith('- 产物：'):
            card['- 产物：'] = []
            in_art = True
        elif in_art:
            if line.startswith('  - '):
                card['- 产物：'].append(line[4:])
        elif in_log:
            m = EVENT_RE.match(line)
            if m:
                events.append({'ts': m.group(1), 'event': m.group(2)})
    for prefix in FIELD_PREFIXES:
        if prefix not in card:
            return None
    if not card.get('title'):  # 无标题行(或空标题) = 残卡
        return None
    card['events'] = events
    return card


def plan_counts(folder):
    """夹根 plan.md 的翻勾计数:total=全部 checkbox 行,checked=已勾行;
    与 requirement-track 的 judge_recovery 同口径(仅行首,- [x]/- [ ]);
    plan 缺失或零 checkbox → 0/0。只读夹根,不进 assets/ 归档。"""
    try:
        lines = (folder / 'plan.md').read_text(encoding='utf-8').splitlines()
    except (OSError, UnicodeDecodeError):
        return 0, 0
    checked = sum(1 for line in lines if CHECKED_RE.match(line))
    unchecked = sum(1 for line in lines if UNCHECKED_RE.match(line))
    return checked, checked + unchecked


def build_index(root):
    """扫 docs/mortise/*/README.md 聚合卡片;只认「夹内有 README.md」的夹,
    残卡与读不出来的卡跳过,单卡损坏不拖垮端点。"""
    requirements = []
    if not root.is_dir():
        return requirements
    for folder in sorted(root.iterdir()):
        card_path = folder / 'README.md'
        if not folder.is_dir() or not card_path.is_file():
            continue
        try:
            card = parse_card(card_path.read_text(encoding='utf-8'))
        except (OSError, UnicodeDecodeError):
            continue
        if card is None:
            continue
        checked, total = plan_counts(folder)
        requirements.append({
            'folder': folder.name,
            'title': card['title'],
            'id': card['- ID：'],
            'type': card['- 类型：'],
            'status': card['- 状态：'],
            'priority': card['- 优先级：'],
            'events': card['events'],
            'artifacts': card.get('- 产物：', []),
            'checked': checked,
            'total': total,
        })
    return requirements


def api_requirements_json(root):
    """/api/requirements.json 载荷:宿主传入仓库根,键集不变(requirements 列表,卡片十键)。"""
    return {'requirements': build_index(root / 'docs' / 'mortise')}


ROUTES = [
    {'path': '/requirements/', 'kind': 'page', 'file': 'page.html',
     'content_type': 'text/html; charset=utf-8'},
    {'path': '/api/requirements.json', 'kind': 'api', 'handler': api_requirements_json},
    {'path': '/docs/mortise/', 'kind': 'data', 'target': 'docs/mortise'},
]
