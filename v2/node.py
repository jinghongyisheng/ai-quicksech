#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
轻量去中心节点:本地持有(签名反馈 + 签名扫描),按需问邻居节点,本地聚合。
无中心服务器;每个节点是对等体。邻居解析器可插拔:
  · 演示/测试:进程内解析器(直接读其他 Node);
  · 真实 P2P:HTTP 解析器(问邻居节点的 /site/<domain> 接口,见 node_server.py)。
"""
import json

import aggregate
import feedback
import scan_node


class Node:
    def __init__(self, identity, neighbor_resolvers=None, peers=None):
        self.id = identity
        self.pub = identity["pub"]
        self.neighbor_resolvers = neighbor_resolvers or []   # [fn(site)->records]
        self.peers = peers or []           # 对等节点 URL 列表(gossip 协同)
        self.feedbacks = []        # 本节点持有(已验证)的签名反馈
        self.scans = {}            # domain -> 签名扫描
        self.revoked = set()       # owner 反滥用吊销的身份公钥
        self._seen = set()         # 去重 (node_pub, nonce),防 gossip 回环

    # ---- 入库(均验签 + 查吊销)----
    def add_feedback(self, fb):
        if not feedback.verify_feedback(fb):
            return False
        p = fb["payload"]
        if p.get("node_pub") in self.revoked:
            return False
        key = (p.get("node_pub"), p.get("nonce"))
        if key in self._seen:
            return False                      # 已见过 → 不重复入库(防 gossip 回环)
        self._seen.add(key)
        self.feedbacks.append(fb)
        return True

    def gossip(self, fb):
        """把新反馈转发给对等节点(多插件/多节点协同);失败忽略。"""
        import urllib.request
        body = json.dumps(fb).encode("utf-8")
        for peer in self.peers:
            try:
                req = urllib.request.Request(
                    peer.rstrip("/") + "/feedback", data=body,
                    headers={"Content-Type": "application/json"})
                urllib.request.urlopen(req, timeout=2).read()
            except Exception:
                pass

    def add_scan(self, signed):
        if not scan_node.verify_scan(signed):
            return False
        self.scans[signed["payload"]["domain"]] = signed
        return True

    def revoke(self, pub):
        """应用 owner 反滥用:吊销某身份(其反馈不再计入)。"""
        self.revoked.add(pub)

    # ---- 对外提供本节点的签名记录(供邻居查询)----
    def records_for(self, site):
        return {
            "feedbacks": [f for f in self.feedbacks
                          if f["payload"]["site"] == site],
            "scan": self.scans.get(site),
        }

    # ---- 按需问邻居 ----
    def _neighbor_records(self, site):
        recs = []
        for res in self.neighbor_resolvers:
            try:
                recs.append(res(site))
            except Exception:
                pass
        return recs

    def _valid_feedbacks_for(self, site):
        """本节点 + 邻居的、未吊销的、验签通过的反馈(去重)。"""
        seen, out = set(), []
        pool = list(self.feedbacks)
        for rec in self._neighbor_records(site):
            pool.extend(rec.get("feedbacks", []))
            sc = rec.get("scan")
            if sc and scan_node.verify_scan(sc) and sc["payload"]["domain"] == site:
                self.scans[site] = sc
        for f in pool:
            p = f.get("payload", {})
            pub = p.get("node_pub")
            key = (pub, p.get("ts"), p.get("nonce"))
            if (feedback.verify_feedback(f) and pub not in self.revoked
                    and p.get("site") == site and key not in seen):
                seen.add(key)
                out.append(f)
        return out

    def score_for(self, site, prior_weight=8.0):
        """聚合某站当前评分:机器先验(签名扫描)⊕ 社区签名反馈。"""
        fbs = self._valid_feedbacks_for(site)
        machine, accel = None, 0
        sc = self.scans.get(site)
        if sc:
            machine = sc["payload"].get("score_total")
            accel = len(sc["payload"].get("accel", []))
        contribs = [{"rating": f["payload"]["rating"],
                     "rep": f["payload"].get("rep", 1.0)} for f in fbs]
        return aggregate.blend(machine, contribs,
                               prior_weight=prior_weight, accel_count=accel)