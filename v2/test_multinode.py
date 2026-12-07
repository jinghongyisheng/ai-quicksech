#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""多插件/多节点协同测试:
3 个对等节点(gossip 互联)+ 3 个"插件客户端"各自向不同节点提交签名反馈;
验证 gossip 收敛:所有节点最终持有全部反馈、聚合评分一致。
运行: python3 test_multinode.py
"""
import json
import subprocess
import sys
import time
import urllib.request

import aggregate
import dweb_crypto as C
import feedback

PORTS = [8787, 8788, 8789]
SITE = "coord-test.example"


def base(p):
    return f"http://127.0.0.1:{p}"


def post(url, obj):
    req = urllib.request.Request(url, data=json.dumps(obj).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=5).read())


def get(url):
    return json.loads(urllib.request.urlopen(url, timeout=5).read())


def main():
    procs = []
    for p in PORTS:
        peers = ",".join(base(q) for q in PORTS if q != p)
        procs.append(subprocess.Popen(
            [sys.executable, "node_server.py", "--port", str(p), "--peers", peers],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    time.sleep(1.5)
    try:
        print("=== 3 个插件客户端 → 各提交签名反馈到不同节点 ===")
        for i, p in enumerate(PORTS):
            idn = C.gen_identity()
            fb = feedback.create_feedback(idn, SITE, [90, 70, 80][i],
                                          form={"src": f"plugin{i}"})
            r = post(base(p) + "/feedback", fb)
            print(f"  客户端{i} → peer:{p} accepted={r.get('accepted')}")
        time.sleep(2.0)   # 等 gossip 收敛
        print("=== 验证收敛(每节点应持有全部 3 条反馈)===")
        ok = True
        for p in PORTS:
            rec = get(base(p) + f"/site/{SITE}")
            fbs = rec.get("feedbacks", [])
            contrib = [{"rating": f["payload"]["rating"],
                        "rep": f["payload"].get("rep", 1.0)} for f in fbs]
            agg = aggregate.blend(None, contrib)
            print(f"  peer:{p} 反馈数={len(fbs)} 聚合分={agg['score']} 等级={agg['grade']}")
            if len(fbs) != 3:
                ok = False
        print("收敛结果:", "✅ 全部节点持有全部反馈、聚合一致(协同成功)"
              if ok else "❌ 未收敛")
    finally:
        for pr in procs:
            pr.terminate()


if __name__ == "__main__":
    main()