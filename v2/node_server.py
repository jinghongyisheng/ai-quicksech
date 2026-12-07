#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
轻量去中心节点 HTTP 服务(对等体):供邻居按需查询 + 接收签名反馈。
"按需问邻居节点"的服务端。无中心权威;每个节点是对等体。
运行: python3 node_server.py --port 8787
"""
import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, unquote

import dweb_crypto as C
from node import Node

NODE = None
METRICS = []   # 匿名站点级网速指标(内存聚合,可定期落盘)


def load_or_make_identity(path="node_identity.json"):
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    idt = C.gen_identity()
    json.dump(idt, open(path, "w", encoding="utf-8"))
    os.chmod(path, 0o600)          # 私钥文件仅属主可读写
    return idt


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/":
            return self._send(200, {"node": "dweb", "pub": NODE.pub})
        if p.startswith("/site/"):
            site = unquote(p[len("/site/"):])
            return self._send(200, NODE.records_for(site))
        if p == "/update.json":
            if os.path.exists("update.json"):
                return self._send(200, json.load(open("update.json", encoding="utf-8")))
            return self._send(404, {"error": "no update"})
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        if urlparse(self.path).path == "/feedback":
            n = int(self.headers.get("Content-Length", 0))
            try:
                fb = json.loads(self.rfile.read(n))
            except Exception:
                return self._send(400, {"error": "bad json"})
            return self._send(200, {"accepted": NODE.add_feedback(fb)})
        if urlparse(self.path).path == "/metrics":
            n = int(self.headers.get("Content-Length", 0))
            try:
                data = json.loads(self.rfile.read(n))
            except Exception:
                return self._send(400, {"error": "bad json"})
            METRICS.extend(data.get("metrics", []))
            return self._send(200, {"accepted": len(data.get("metrics", []))})
        return self._send(404, {"error": "not found"})

    def log_message(self, *args):
        pass


def main():
    global NODE
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--host", default="127.0.0.1")
    a = ap.parse_args()
    NODE = Node(load_or_make_identity())
    ThreadingHTTPServer((a.host, a.port), Handler).serve_forever()


if __name__ == "__main__":
    main()