#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
签名反馈记录:用户激活时填的「动态表单 + 评分」,用节点私钥签名。
"激活的时候进行表单和评分加权平均" —— 本模块产出可验证的反馈单元,
由 aggregate.py 做加权平均聚合。
"""
import os
import time

import dweb_crypto as C


def create_feedback(identity, site, rating, form=None, rep=1.0):
    """生成一条签名反馈。
    rating: 0–100(由表单/星级归一);form: 动态表单的结构化回答;
    rep: 节点信誉权重(新节点低,贡献被验证后升)。
    """
    payload = {
        "site": site,
        "rating": float(rating),
        "form": form or {},
        "node_pub": identity["pub"],
        "rep": float(rep),
        "ts": int(time.time()),
        "nonce": os.urandom(8).hex(),
    }
    return {"payload": payload, "sig": C.sign(identity, payload)}


def verify_feedback(fb):
    """验证反馈签名 + 字段完整。被吊销/篡改的反馈应在此被拒。"""
    p = fb.get("payload") if isinstance(fb, dict) else None
    if not isinstance(p, dict):
        return False
    pub = p.get("node_pub")
    if not pub or not fb.get("sig"):
        return False
    return C.verify(pub, p, fb["sig"])