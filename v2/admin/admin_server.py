#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dweb 后台监测工具(本地浏览器用)。
- 面板:插件下载量 / 安装注册数 / 反馈数 / 等级分布 / ERR 率 等;
- 后台「设置与修改」窗口需密码;密码文件 password.txt 与本工具同目录(gitignore、600)。
运行: python3 admin_server.py   (默认 http://127.0.0.1:8790)
"""
import json
import os
import secrets
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PASS_FILE = os.path.join(HERE, "password.txt")        # 密码与工具同目录
SETTINGS_FILE = os.path.join(HERE, "settings.json")
DASH = os.path.join(HERE, "dashboard.html")
NODE = "http://127.0.0.1:8787"
INDEX_RESULTS = os.path.abspath(os.path.join(HERE, "..", "..", "scanner", "output", "results.json"))
PORT = 8790


def ensure_password():
    """首次运行生成随机密码,存同目录 password.txt(600, gitignore)。"""
    if not os.path.exists(PASS_FILE):
        pw = secrets.token_urlsafe(9)
        with open(PASS_FILE, "w", encoding="utf-8") as f:
            f.write(pw)
        os.chmod(PASS_FILE, 0o600)
        print(f"[admin] 初始密码(仅本机,勿提交): {pw}")
    with open(PASS_FILE, encoding="utf-8") as f:
        return f.read().strip()


PASS = ensure_password()
SESSIONS = set()


def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            return json.load(open(SETTINGS_FILE, encoding="utf-8"))
        except Exception:
            pass
    return {"node_endpoint": NODE, "refresh_sec": 30, "alert_err_pct": 40}


def save_settings(s):
    json.dump(s, open(SETTINGS_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def node_stats():
    try:
        return json.loads(urllib.request.urlopen(NODE + "/stats", timeout=3).read())
    except Exception:
        return None


def grade_dist():
    try:
        r = json.load(open(INDEX_RESULTS, encoding="utf-8"))
        return dict(Counter(x.get("grade") for x in r))
    except Exception:
        return {}


class H(BaseHTTPRequestHandler):
    def _send(self, code, obj, ctype="application/json"):
        b = obj.encode() if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def _authed(self):
        c = self.headers.get("Cookie", "")
        return any(t in c for t in SESSIONS)

    def do_GET(self):
        p = urlparse(self.path).path
        if p in ("/", "/index.html"):
            return self._send(200, open(DASH, encoding="utf-8").read(), "text/html; charset=utf-8")
        if p == "/reward.png":
            q = os.path.abspath(os.path.join(HERE, "..", "..", "assets", "reward_qrcode.png"))
            if os.path.exists(q):
                data = open(q, "rb").read()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            return self._send(404, {"error": "no qr"})
        if p == "/metrics":
            if not self._authed():
                return self._send(401, {"error": "unauthorized"})
            return self._send(200, {"stats": node_stats(), "grade_dist": grade_dist(),
                                    "ts": time.time()})
        if p == "/settings":
            if not self._authed():
                return self._send(401, {"error": "unauthorized"})
            return self._send(200, load_settings())
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        p = urlparse(self.path).path
        n = int(self.headers.get("Content-Length", 0))
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            body = {}
        if p == "/login":
            if body.get("password") == PASS:
                tok = secrets.token_urlsafe(16)
                SESSIONS.add(tok)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Set-Cookie", f"dweb_admin={tok}; Path=/; HttpOnly")
                self.end_headers()
                self.wfile.write(b'{"ok":true}')
                return
            return self._send(401, {"error": "bad password"})
        if p == "/settings":
            if not self._authed():
                return self._send(401, {"error": "unauthorized"})
            s = load_settings()
            s.update(body.get("settings", {}))
            save_settings(s)
            return self._send(200, s)
        return self._send(404, {"error": "not found"})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"[admin] 监测面板 http://127.0.0.1:{PORT} (密码: {PASS_FILE})")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()