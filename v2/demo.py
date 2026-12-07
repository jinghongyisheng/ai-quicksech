#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dweb 去中心 MVP 端到端演示:
owner 根信任 → 社区扫描签名(机器锚点)→ 多节点激活(签名表单+评分)→
按需问邻居 → 贝叶斯+Wilson 加权聚合(置信随反馈增长)→ owner 反滥用吊销刷分节点。
运行: python3 demo.py
"""
import aggregate
import dweb_crypto as C
import feedback
import owner_trust
import scan_node
from node import Node

SITE = "llmstxt.org"
SEP = "=" * 62


def main():
    print(SEP)
    print("① owner 根信任(最高权限,仅你持私钥)")
    owner = owner_trust.gen_owner()
    upd = owner_trust.sign_update(owner, "2.0.0", "sha256:abc123...", "stable")
    print("   签发升级 2.0.0 → 验签:", owner_trust.verify_owner_msg(owner["pub"], upd))
    tampered = {"payload": dict(upd["payload"], version="9.9.9"), "sig": upd["sig"],
                "owner_pub": upd["owner_pub"]}
    print("   篡改版本号后验签(应 False):",
          owner_trust.verify_owner_msg(owner["pub"], tampered))

    print(SEP)
    print("② 社区扫描节点:跑 V1 扫描 → 签名(客观先验 / 机器锚点)")
    scanner_id = C.gen_identity()
    signed_scan = scan_node.scan_and_sign(scanner_id, SITE)
    p = signed_scan["payload"]
    print(f"   扫描 {SITE}: grade={p['grade']} score_total={p['score_total']} "
          f"accel={p['accel']} 验签={scan_node.verify_scan(signed_scan)}")
    if p.get("score_total") is None:
        print("   (本机链路不可达,改用离线签名先验演示聚合)")
        signed_scan = scan_node.mock_scan_sign(scanner_id, SITE, 61, ["M1", "M5"])
        p = signed_scan["payload"]

    print(SEP)
    print("③ 三个节点激活:动态表单+评分 → 私钥签名反馈")
    nodes = []
    for i, (r, fm) in enumerate(zip([82, 90, 71], [
            {"ai_friendly": "yes", "friction": "none"},
            {"ai_friendly": "yes", "friction": "slow"},
            {"ai_friendly": "maybe", "friction": "captcha"}])):
        ident = C.gen_identity()
        nd = Node(ident)
        fb = feedback.create_feedback(ident, SITE, r, form=fm)
        nd.add_feedback(fb)
        nodes.append(nd)
        print(f"   节点{i}: 评分={r} 反馈验签="
              f"{C.verify(ident['pub'], fb['payload'], fb['sig'])}")

    print(SEP)
    print("④ node0 按需问邻居(node1/node2)→ 本地聚合(无中心服务器)")
    node0 = nodes[0]
    node0.neighbor_resolvers = [lambda s, n=nodes[1]: n.records_for(s),
                                lambda s, n=nodes[2]: n.records_for(s)]
    node0.add_scan(signed_scan)
    res = node0.score_for(SITE)
    print(f"   聚合: 机器先验 {p['score_total']} ⊕ 3 条社区反馈 → {res}")
    print(f"   置信度={res['confidence']}(= 社区发言量占比;反馈越多越真实)")

    print(SEP)
    print("⑤ 置信度随反馈量增长('越多越真实'的数学体现)")
    r0 = aggregate.blend(p["score_total"], [], prior_weight=8.0)
    r6 = aggregate.blend(p["score_total"],
                         [{"rating": x, "rep": 1.0} for x in [82, 90, 71, 88, 75, 92]],
                         prior_weight=8.0)
    print(f"   0 条反馈(纯先验主导): score={r0['score']} confidence={r0['confidence']}")
    print(f"   6 条反馈(社区主导):   score={r6['score']} confidence={r6['confidence']}")

    print(SEP)
    print("⑥ owner 反滥用:吊销刷分节点 → 其反馈被排除")
    spam_id = C.gen_identity()
    node0.add_feedback(feedback.create_feedback(spam_id, SITE, 100,
                                                form={"ai_friendly": "yes"}))
    before = node0.score_for(SITE)
    abuse = owner_trust.sign_antibuse(owner, "revoke_identity", spam_id["pub"], "刷分")
    print("   owner 签发吊销 → 验签:",
          owner_trust.verify_owner_msg(owner["pub"], abuse))
    node0.revoke(spam_id["pub"])
    after = node0.score_for(SITE)
    print(f"   吊销前 score={before['score']}(含刷分100)→ 吊销后 score={after['score']}")

    print(SEP)
    print("✅ 全链路通:加密身份 / 签名反馈 / 签名扫描先验 / 按需问邻居 / "
          "贝叶斯+Wilson 加权聚合 / 置信增长 / owner 根信任与反滥用")


if __name__ == "__main__":
    main()