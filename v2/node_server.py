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

# 插件下载/安装统计(持久化,供后台监测工具读取)
_NODE_STATS_FILE = os.path.expanduser("~/.config/dweb/node_stats.json")


def _load_node_stats():
    try:
        return json.load(open(_NODE_STATS_FILE, encoding="utf-8"))
    except Exception:
        return {"registered": [], "downloads": 0}


def _save_node_stats(s):
    os.makedirs(os.path.dirname(_NODE_STATS_FILE), exist_ok=True)
    json.dump(s, open(_NODE_STATS_FILE, "w", encoding="utf-8"))


NODE_STATS = _load_node_stats()


DEFAULT_IDENTITY = os.path.expanduser("~/.config/dweb/node_identity.json")


def load_or_make_identity(path=None):
    path = path or DEFAULT_IDENTITY          # 私钥存私有目录,不进项目/仓库
    os.makedirs(os.path.dirname(path), exist_ok=True)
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
        if p == "/extension.zip":
            NODE_STATS["downloads"] = NODE_STATS.get("downloads", 0) + 1
            _save_node_stats(NODE_STATS)
            import io
            import zipfile
            extdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extension")
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
                for root, _d, files in os.walk(extdir):
                    for f in files:
                        fp = os.path.join(root, f)
                        zf.write(fp, os.path.relpath(fp, extdir))
            data = buf.getvalue()
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if p == "/stats":
            return self._send(200, {
                "registered": len(NODE_STATS.get("registered", [])),
                "downloads": NODE_STATS.get("downloads", 0),
                "feedbacks": len(NODE.feedbacks),
                "unique_feedback_pubs": len({f["payload"]["node_pub"] for f in NODE.feedbacks}),
                "metrics": len(METRICS),
            })
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        if urlparse(self.path).path == "/feedback":
            n = int(self.headers.get("Content-Length", 0))
            try:
                fb = json.loads(self.rfile.read(n))
            except Exception:
                return self._send(400, {"error": "bad json"})
            ok = NODE.add_feedback(fb)
            if ok:
                NODE.gossip(fb)          # 新反馈 → gossip 给对等节点(协同)
            return self._send(200, {"accepted": ok})
        if urlparse(self.path).path == "/metrics":
            n = int(self.headers.get("Content-Length", 0))
            try:
                data = json.loads(self.rfile.read(n))
            except Exception:
                return self._send(400, {"error": "bad json"})
            METRICS.extend(data.get("metrics", []))
            return self._send(200, {"accepted": len(data.get("metrics", []))})
        if urlparse(self.path).path == "/register":
            n = int(self.headers.get("Content-Length", 0))
            try:
                pub = json.loads(self.rfile.read(n)).get("pub")
            except Exception:
                return self._send(400, {"error": "bad json"})
            reg = NODE_STATS.setdefault("registered", [])
            if pub and pub not in reg:
                reg.append(pub)
                _save_node_stats(NODE_STATS)
            return self._send(200, {"registered": len(reg)})
        return self._send(404, {"error": "not found"})

    def log_message(self, *args):
        pass


def main():
    global NODE
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--peers", default="", help="对等节点URL,逗号分隔(gossip协同)")
    a = ap.parse_args()
    peers = [p.strip() for p in a.peers.split(",") if p.strip()]
    NODE = Node(load_or_make_identity(), peers=peers)
    ThreadingHTTPServer((a.host, a.port), Handler).serve_forever()


if __name__ == "__main__":
    main()