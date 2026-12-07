#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
owner 根信任(最高权限、仅你可用):
你持主私钥,插件内置你的公钥。只有你能签发——
  · 插件升级包(防篡改 / 防假更新:用户只信你签名的更新);
  · 反滥用动作(吊销恶意身份 / 标记刷分);
  · (可选)为社区扫描先验背书。
"隐藏端口只对我开放" = 端点隐蔽 + 只有你持私钥;机制本身开源(透明),
安全靠私钥保密,而非藏代码。
"""
import time

import dweb_crypto as C


def gen_owner():
    """生成 owner 主密钥对。priv 绝密泄露即失守;建议离线/硬件保管。"""
    return C.gen_identity()


def _sign_msg(owner, payload):
    return {"payload": payload, "sig": C.sign(owner, payload),
            "owner_pub": owner["pub"]}


def sign_update(owner, version, package_sha256, channel="stable", notes=""):
    """签发升级清单:用户插件验签后才会接受该更新。"""
    return _sign_msg(owner, {
        "type": "update", "version": version, "sha256": package_sha256,
        "channel": channel, "notes": notes, "ts": int(time.time()),
    })


def sign_antibuse(owner, action, target_pub, reason=""):
    """签发反滥用动作:action ∈ {revoke_identity, flag_spam, ban_site}。"""
    return _sign_msg(owner, {
        "type": "antibuse", "action": action, "target": target_pub,
        "reason": reason, "ts": int(time.time()),
    })


def verify_owner_msg(owner_pub, msg):
    """任何人可用你的公钥验证升级/反滥用消息真伪。"""
    if not isinstance(msg, dict) or "payload" not in msg:
        return False
    return C.verify(owner_pub, msg["payload"], msg.get("sig", ""))