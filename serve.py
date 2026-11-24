#!/usr/bin/env python3
"""本地预览服务器（禁用缓存版）。

用法：
    python3 serve.py            # http://127.0.0.1:8000/
    python3 serve.py 8080       # 指定端口

为什么不用 python3 -m http.server：
它不给文件加 Cache-Control，浏览器会按 Last-Modified 做启发式缓存，
改完 CSS/JS 刷新后看到的还是旧样式。这里统一发 no-store，
每次刷新都重新取文件，改完立刻见效。
"""

import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_PORT = 8000


class NoCacheHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, fmt, *args):
        # 只打关键信息，保持终端干净
        sys.stderr.write("  %s  %s\n" % (self.log_date_time_string(), fmt % args))


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PORT
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", port), NoCacheHandler)
    except OSError as exc:
        print("端口 %d 起不来：%s" % (port, exc))
        print("换一个端口，例如：python3 serve.py %d" % (port + 1))
        raise SystemExit(1)

    print("作品集本地预览：http://127.0.0.1:%d/" % port)
    print("目录：%s" % ROOT)
    print("已禁用缓存，改完文件刷新即可见。按 Ctrl+C 停止。")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")


if __name__ == "__main__":
    main()
