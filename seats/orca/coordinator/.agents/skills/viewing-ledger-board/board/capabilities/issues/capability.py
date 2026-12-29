#!/usr/bin/env python3
"""问题看板能力(数据侧):解析 docs/mortise/issues.md 账本并出 /api/issues.json。

契约:NAME/ORDER/ROUTES 三键,宿主见 ../../serve.py,新增能力零改宿主;
数据路由 /api/issues.json,直连页 /issues/(page.html)。
账本格式:首行水位行「- 水位：BUG-NNN」非条目;「## BUG-NNN 标题」起条目;
字段行「- 字段：值」,字段顺序冻结(定级、定级依据、类型、端、位置、现象与机制、
影响面、修法、核验、需求引用、UI截图);类型/端一行顿号多值;位置为字段行下缩进的
「- 值」列表项;现象与机制为字段行下缩进的「1. 2. 3.」编号步骤(解析按「空白开头的行」
归类,不拘缩进宽度);缺必填或定级非 {严重,重要,次要} 的条目整条跳过,残条目不炸端点。
"""
import re
from pathlib import Path

NAME = '问题看板'
ORDER = 10

# 定级合法档值;旧档值(如 P1)按残条目跳过
GRADES = {'严重', '重要', '次要'}
# 必填字段(中文名):缺任一字段行 = 残条目;影响面/修法/UI截图/需求引用可缺(出 None)
REQUIRED_FIELDS = ('定级', '定级依据', '类型', '端', '位置', '现象与机制', '核验')
ENTRY_HEADING_RE = re.compile(r'^## (BUG-\d+)(?:\s+(.*))?$')
STEP_RE = re.compile(r'^\d+\.')  # 缩进「数字.」行 = 现象与机制步骤


def _split_multi(value):
    """顿号多值 → 列表;段两侧空白容错,空段丢弃。"""
    return [part.strip() for part in value.split('、') if part.strip()]


def parse_issues(root: Path) -> list[dict]:
    """解析账本为条目列表,键集冻结十三键;账本缺失或不可读 → [](空库不炸端点)。"""
    path = Path(root) / 'docs' / 'mortise' / 'issues.md'
    try:
        lines = path.read_text(encoding='utf-8').splitlines()
    except (OSError, UnicodeDecodeError):
        return []
    issues = []
    num = None
    title = ''
    fields = {}
    items = []
    steps = []
    current = None  # 最近一个字段行(中文名),缩进行按它归类

    def flush():
        """收口当前条目:必填缺一或定级非法定级 → 残条目整条跳过。"""
        if num is None or any(f not in fields for f in REQUIRED_FIELDS):
            return
        if fields['定级'] not in GRADES:
            return
        issues.append({
            'num': num,
            'title': title,
            'grade': fields['定级'],
            'grade_reason': fields['定级依据'],
            'types': _split_multi(fields['类型']),
            'sides': _split_multi(fields['端']),
            'locations': items,
            'mechanism_steps': steps,
            'impact': fields.get('影响面'),
            'fix': fields.get('修法'),
            'verification': fields['核验'],
            'requirement': fields.get('需求引用'),
            'ui_shot': fields.get('UI截图'),
        })

    for line in lines:
        m = ENTRY_HEADING_RE.match(line)
        if m:  # 「## BUG-NNN 标题」起条目,上一条目在此收口
            flush()
            num, title = m.group(1), (m.group(2) or '').strip()
            fields, items, steps, current = {}, [], [], None
        elif num is None:
            continue  # 水位行等首条目之前的行均非条目
        elif line.startswith((' ', '\t')):
            # 缩进行:仅归入吸收多值的字段,其余一律忽略,绝不串入相邻字段
            content = line.strip()
            if not content:
                continue
            if content.startswith('- '):
                if current == '位置':
                    items.append(content[2:].strip())
            elif current == '现象与机制' and STEP_RE.match(content):
                steps.append(content)  # 编号步骤保留编号文本
        elif line.startswith('- ') and '：' in line:
            colon = line.index('：')
            current = line[2:colon]
            fields.setdefault(current, line[colon + 1:].strip())
        # 其余非条目行(空行/说明等)忽略
    flush()
    return issues


def api_issues_json(root):
    """/api/issues.json 载荷:宿主传入仓库根,键集不变(issues 列表,条目十三键)。"""
    return {'issues': parse_issues(root)}


ROUTES = [
    {'path': '/api/issues.json', 'kind': 'api', 'handler': api_issues_json},
    {'path': '/issues/', 'kind': 'page', 'file': 'page.html',
     'content_type': 'text/html; charset=utf-8'},
]
