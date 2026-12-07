#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
社区扫描节点:跑 V1 机器扫描(scanner.py)→ 用节点身份签名 → 共享。
"社区节点跑并签名共享" —— 扫描结果带签名,任何节点/用户可验证真伪,
作为聚合的客观先验(机器锚点,防刷分)。
"""
import os
import sys
import time

# 复用 V1 扫描器
sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "scanner")))
import scanner                      # noqa: E402
import dweb_crypto as C             # noqa: E402


def scan_and_sign(identity, domain, category=""):
    """对 domain 跑 V1 扫描,返回签名的机器先验。"""
    try:
        res = scanner.score(scanner.probe(domain))
    except Exception:
        res = {"grade": "ERR", "score": None, "accel": [], "flags": ["unreachable"]}
    payload = {
        "type": "scan", "domain": domain, "category": category,
        "grade": res.get("grade"),
        "score_total": (res.get("score") or {}).get("total"),
        "accel": res.get("accel", []), "flags": res.get("flags", []),
        "ts": int(time.time()),
    }
    return {"payload": payload, "sig": C.sign(identity, payload),
            "node_pub": identity["pub"]}


def verify_scan(signed):
    """验证扫描签名 + 类型。"""
    if not isinstance(signed, dict) or signed.get("payload", {}).get("type") != "scan":
        return False
    return C.verify(signed.get("node_pub", ""), signed.get("payload", {}),
                    signed.get("sig", ""))


def mock_scan_sign(identity, domain, score_total, accel):
    """离线演示用:直接签一个已知扫描结果(不联网)。"""
    payload = {"type": "scan", "domain": domain, "category": "",
               "grade": "B", "score_total": score_total, "accel": accel,
               "flags": [], "ts": int(time.time())}
    return {"payload": payload, "sig": C.sign(identity, payload),
            "node_pub": identity["pub"]}