#!/usr/bin/env python3
"""多能力看板宿主:仓库根运行,发现并挂载 capabilities/ 下能力,/ 出入口页。

用法:cd <仓库根> && python3 <本技能目录>/board/serve.py [--host 127.0.0.1] [--port 28079]
能力 = capabilities/ 下含 capability.py 的一级目录,自报三键契约 NAME/ORDER/ROUTES;
路由三种 kind:page(能力目录内文件)/api(handler(仓库根)→JSON)/data(仓库根相对文件或目录前缀);
白名单 = 各能力 ROUTES 并集 + /(入口页),白名单外一律 404 且不触文件系统;
能力加载失败/契约不过/路由冲突启动即退出并点名,新增能力零改宿主;端口被占自动递增。
"""
import argparse
import html
import importlib.util
import json
import mimetypes
import socket
import sys
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path, PurePosixPath

sys.dont_write_bytecode = True

SKILL_DIR = Path(__file__).resolve().parent
CAP_DIR = SKILL_DIR / 'capabilities'
DEFAULT_HOST = '127.0.0.1'
DEFAULT_PORT = 28079
MAX_PORT_TRIES = 100

# 入口页模板内嵌本文件,不落盘新文件;tab 由能力表渲染,iframe 承载直连页
ENTRY_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>看板</title>
<style>
:root {
  --line: #d9dce1;
  --muted: #6b7280;
  --bg: #f5f6f8;
  --card: #ffffff;
  --ink: #1f2328;
  --accent: #1f4f8f;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font: 14px/1.6 -apple-system, "Segoe UI", Roboto, "Helvetica Neue",
        "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", Arial, sans-serif;
}
#bar {
  max-width: 1160px;
  margin: 0 auto;
  padding: 12px 16px 0;
  display: flex;
  align-items: baseline;
  gap: 8px;
}
#bar h1 { font-size: 15px; margin: 0 8px 0 0; color: var(--muted); font-weight: 600; }
button.tab {
  font: inherit;
  border: 1px solid var(--line);
  border-bottom: none;
  background: var(--card);
  color: var(--muted);
  border-radius: 8px 8px 0 0;
  padding: 3px 16px;
  cursor: pointer;
}
button.tab:hover { border-color: var(--accent); }
button.tab[aria-selected="true"] { color: var(--accent); font-weight: 600; border-color: var(--accent); }
button.tab:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
#frame-wrap { max-width: 1160px; margin: 0 auto; padding: 0 16px 16px; }
iframe {
  width: 100%;
  height: calc(100vh - 58px);
  border: 1px solid var(--line);
  border-radius: 0 8px 8px 8px;
  background: var(--card);
}
</style>
</head>
<body>
<div id="bar" role="tablist"><h1>看板</h1>__TABS__</div>
<div id="frame-wrap"><iframe id="view" src="__DEFAULT_SRC__" title="能力页面"></iframe></div>
<script>
'use strict';
var view = document.getElementById('view');
document.getElementById('bar').addEventListener('click', function (e) {
  var b = e.target && e.target.closest ? e.target.closest('button.tab') : null;
  if (!b) return;
  view.src = b.dataset.page;
  Array.prototype.forEach.call(document.querySelectorAll('button.tab'), function (t) {
    t.setAttribute('aria-selected', t === b ? 'true' : 'false');
  });
});
</script>
</body>
</html>
"""


def _relative_inside(rel):
    """仓库根/能力目录内的相对路径:非空、非绝对、无 .. 段(page file 与 data target 共用)。"""
    parts = PurePosixPath(rel).parts
    return bool(rel) and not PurePosixPath(rel).is_absolute() and '..' not in parts


def _validate_contract(dirname, module):
    """契约校验:NAME: str、ORDER: int、ROUTES: list[dict],三种 kind 各自必需键;
    不过 → SystemExit 点名目录(fail fast 不变量,不带病挂载)。"""
    def bad(msg):
        raise SystemExit(f'能力 {dirname} 契约不过:{msg}')

    if not isinstance(getattr(module, 'NAME', None), str) or not module.NAME:
        bad('NAME 必须为非空字符串')
    if not isinstance(getattr(module, 'ORDER', None), int):
        bad('ORDER 必须为整数')
    routes = getattr(module, 'ROUTES', None)
    if not isinstance(routes, list):
        bad('ROUTES 必须为 list[dict]')
    for route in routes:
        if not isinstance(route, dict):
            bad(f'路由必须为 dict:{route!r}')
        path = route.get('path')
        if not isinstance(path, str) or not path.startswith('/'):
            bad(f'路由 path 必须为以 / 开头的字符串:{path!r}')
        kind = route.get('kind')
        if kind == 'page':
            if not isinstance(route.get('file'), str) or not _relative_inside(route['file']):
                bad(f'page 路由 file 必须为能力目录内相对路径:{route.get("file")!r}')
            if not isinstance(route.get('content_type'), str) or not route['content_type']:
                bad(f'page 路由 content_type 必须为非空字符串:{route.get("content_type")!r}')
        elif kind == 'api':
            if not callable(route.get('handler')):
                bad(f'api 路由 handler 必须可调用:{route.get("handler")!r}')
        elif kind == 'data':
            if not isinstance(route.get('target'), str) or not _relative_inside(route['target']):
                bad(f'data 路由 target 必须为仓库根内相对路径:{route.get("target")!r}')
        else:
            bad(f'未知路由 kind:{kind!r}')


def load_capabilities(cap_dir):
    """能力发现:cap_dir 下含 capability.py 的一级目录逐个加载并校验契约,
    按 ORDER 升序返回能力表;import 失败、契约不过、路由冲突一律 SystemExit 点名
    (fail fast 不变量)。本函数是唯一装载点:新增能力零改宿主。"""
    caps = []
    if cap_dir.is_dir():
        for d in sorted(cap_dir.iterdir()):
            if not d.is_dir() or not (d / 'capability.py').is_file():
                continue
            try:
                spec = importlib.util.spec_from_file_location(
                    'board_capability_' + d.name, d / 'capability.py')
                module = importlib.util.module_from_spec(spec)
                sys.modules[spec.name] = module
                spec.loader.exec_module(module)
            except Exception as e:  # 语法坏/import 失败等:启动即点名目录
                raise SystemExit(f'能力 {d.name} 加载失败:{e}')
            _validate_contract(d.name, module)
            caps.append({'dir': d.name, 'root': d, 'name': module.NAME,
                         'order': module.ORDER, 'routes': module.ROUTES})
    caps.sort(key=lambda c: c['order'])
    owner = {}
    prefixes = []  # data 目录前缀路由 (path, 能力目录);互相包含则前缀匹配歧义,启动即退
    for cap in caps:
        for route in cap['routes']:
            if route['path'] in owner:
                raise SystemExit(f'路由冲突:{owner[route["path"]]} 与 {cap["dir"]} '
                                 f'都声明了 {route["path"]}')
            owner[route['path']] = cap['dir']
            if route['kind'] == 'data' and route['path'].endswith('/'):
                for prev, prev_dir in prefixes:  # 双方都以 / 结尾,startswith 即逐段前缀
                    if prev.startswith(route['path']) or route['path'].startswith(prev):
                        raise SystemExit(f'路由冲突:{prev_dir} 的 {prev} 与 {cap["dir"]} '
                                         f'的 {route["path"]} 前缀互相包含')
                prefixes.append((route['path'], cap['dir']))
    return caps


def render_entry(caps):
    """入口页 HTML:按 ORDER 升序(caps 已有序)只列声明了 page 路由的能力,
    tab 切换 + iframe 承载,默认选第一个 tab(ORDER 最小的页面能力)。
    能力名与路径一律 html.escape,杜绝卡片/能力名注入宿主页。"""
    pages = []
    for cap in caps:
        for route in cap['routes']:
            if route['kind'] == 'page':
                pages.append((cap['name'], route['path']))
                break  # 一能力取首个 page 路由作直连页
    tabs = ''.join(
        f'<button class="tab" type="button" role="tab" '
        f'data-page="{html.escape(path, quote=True)}" '
        f'aria-selected="{"true" if i == 0 else "false"}">{html.escape(name)}</button>'
        for i, (name, path) in enumerate(pages))
    default = pages[0][1] if pages else ''
    return (ENTRY_TEMPLATE
            .replace('__TABS__', tabs)
            .replace('__DEFAULT_SRC__', html.escape(default, quote=True)))


def make_handler(caps):
    """由已校验能力表构造宿主 Handler:白名单 = ROUTES 平铺 + /(入口页);
    路由冲突已由 load_capabilities 挡掉,此处只挂载。"""
    routes = {}
    for cap in caps:
        for route in cap['routes']:
            routes[route['path']] = dict(route, cap=cap)
    entry_html = render_entry(caps).encode('utf-8')

    class HostHandler(SimpleHTTPRequestHandler):
        # 白名单外不发任何文件:用户路径不触文件系统,穿越/目录列表/敏感文件天然 404
        def do_GET(self):
            self._route()

        def do_HEAD(self):
            self._route()

        def _route(self):
            p = urllib.parse.unquote(self.path.split('?', 1)[0])
            if p == '/':
                self._respond(200, 'text/html; charset=utf-8', entry_html)
                return
            route = self._match(p)
            if route is None:
                self._plain(404, 'not found\n')
            elif route['kind'] == 'page':
                # 页面缺失 = 未落位或安装破损,501 点名能力与缺的文件
                self._serve(route['cap']['root'] / route['file'], route['content_type'],
                            missing_code=501,
                            missing_text=f'页面未落位或安装破损'
                                         f'({route["cap"]["dir"]} 缺 {route["file"]})\n')
            elif route['kind'] == 'api':
                try:
                    body = json.dumps(route['handler'](Path(self.directory)),
                                      ensure_ascii=False).encode('utf-8')
                except Exception:  # 能力 handler 运行时抛错:500 收敛,零路径零异常细节
                    self._plain(500, '内部错误\n')
                else:
                    self._respond(200, 'application/json; charset=utf-8', body)
            else:  # data
                target = self._data_target(route, p)
                if target is None:
                    self._plain(404, 'not found\n')
                else:
                    ctype = mimetypes.guess_type(str(target))[0] \
                        or 'application/octet-stream'
                    if ctype.startswith('text/'):
                        ctype += '; charset=utf-8'
                    self._serve(target, ctype, missing_code=404)

        def _match(self, p):
            exact = routes.get(p)
            if exact is not None:
                return exact
            for path, route in routes.items():
                # 仅 data 目录前缀路由按前缀匹配(page/api/文件 data 一律精确)
                if route['kind'] == 'data' and path.endswith('/') and p.startswith(path):
                    return route
            return None

        def _data_target(self, route, p):
            """data 路由 → 仓内安全绝对路径;其余 None。
            目录前缀防穿越:单次 unquote 后规范化,
            规范化结果必须仍落在 target 内——同时挡住 ../、URL 编码变体、NUL 与符号链接逃逸;
            文件目标精确映射,不涉用户后缀。"""
            if route['path'].endswith('/'):
                if '\x00' in p:
                    return None
                try:
                    root = (Path(self.directory) / route['target']).resolve()
                    target = (root / p[len(route['path']):]).resolve()
                except (ValueError, OSError):  # 无法规范化、NUL 变体或符号链接循环
                    return None
                if target == root or not target.is_relative_to(root) or not target.is_file():
                    return None
                return target
            if p != route['path']:
                return None
            target = Path(self.directory) / route['target']
            return target if target.is_file() else None

        def _respond(self, code, ctype, body):
            self.send_response(code)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(body)

        def _serve(self, path, ctype, missing_code, missing_text='文件缺失或不可读\n'):
            try:
                body = path.read_bytes()
            except OSError:
                # 错误体收敛:不含服务端路径与异常细节(绑 0.0.0.0 对局域网开放)
                self._plain(missing_code, missing_text)
                return
            self._respond(200, ctype, body)

        def _plain(self, code, text):
            self._respond(code, 'text/plain; charset=utf-8', text.encode('utf-8'))

    return HostHandler


def pick_server(host, port, handler):
    """端口被占则 +1 递进,连败 MAX_PORT_TRIES 个才放弃;返回实例(真实端口看 server_address)。"""
    last_err = None
    for p in range(port, port + MAX_PORT_TRIES):
        try:
            return ThreadingHTTPServer((host, p), handler)
        except OSError as e:
            last_err = e
    raise SystemExit(f'端口 {port}~{port + MAX_PORT_TRIES - 1} 均不可用:{last_err}')


def lan_ips():
    """枚举本机非 loopback IPv4:UDP connect 探默认路由出口(不真发包)+ 主机名解析兜底。"""
    ips = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(('8.8.8.8', 80))
            ips.add(s.getsockname()[0])
        finally:
            s.close()
    except OSError:
        pass
    try:
        for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
            if not ip.startswith('127.'):
                ips.add(ip)
    except socket.gaierror:
        pass
    return sorted(ips)


def main():
    # 管道/重定向时 stdout 默认块缓冲,Ctrl+C 或被杀时启动信息会整块丢失
    sys.stdout.reconfigure(line_buffering=True)
    ap = argparse.ArgumentParser(description='多能力看板宿主(仓库根运行)')
    ap.add_argument('--host', default=DEFAULT_HOST,
                    help='监听地址(默认 %(default)s 仅限本机;需局域网共享传 0.0.0.0)')
    ap.add_argument('--port', type=int, default=DEFAULT_PORT,
                    help='起始端口,被占自动递增(默认 %(default)s)')
    args = ap.parse_args()

    if not (Path.cwd() / 'docs' / 'mortise').is_dir():
        print('提示:当前目录无 docs/mortise/ 台账档案(建档前正常),看板将为空')

    caps = load_capabilities(CAP_DIR)
    pages = [(cap['name'], route['path']) for cap in caps
             for route in cap['routes'] if route['kind'] == 'page']
    srv = pick_server(args.host, args.port, make_handler(caps))
    port = srv.server_address[1]
    local_host = 'localhost' if args.host in ('127.0.0.1', '0.0.0.0', '::', '') else args.host
    print(f'serve 根(数据):{Path.cwd()}')
    print(f'监听地址:{args.host}:{port}')
    print(f'入口页(本机):http://{local_host}:{port}/')
    for name, path in pages:
        print(f'{name}(本机):http://{local_host}:{port}{path}')
    if args.host in ('0.0.0.0', '::', ''):
        for ip in lan_ips():
            print(f'入口页(局域网):http://{ip}:{port}/')
            for name, path in pages:
                print(f'{name}(局域网):http://{ip}:{port}{path}')
    print('Ctrl+C 退出')
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print('\n已退出')
    finally:
        srv.server_close()


if __name__ == '__main__':
    main()
