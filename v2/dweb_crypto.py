#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dweb 去中心核心 · 加密身份与签名(Ed25519)

每个安装节点 = 一个身份(像加密钱包):一对 Ed25519 密钥。
反馈 / 扫描结果 / 升级包 均用对应私钥签名,任何人可用公钥验证。
这是"像加密货币一样"的协同基石:身份即密钥,信任即验签。
"""
import json

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey,
)
from cryptography.exceptions import InvalidSignature


def canonical(obj):
    """规范化 JSON(键排序、紧凑、UTF-8)作为待签名消息,确保签/验一致。"""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def gen_identity():
    """生成节点身份。返回 {"pub": hex, "priv": hex};priv 必须保密。"""
    sk = Ed25519PrivateKey.generate()
    return {"pub": sk.public_key().public_bytes_raw().hex(),
            "priv": sk.private_bytes_raw().hex()}


def _priv(h):
    return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(h))


def _pub(h):
    return Ed25519PublicKey.from_public_bytes(bytes.fromhex(h))


def sign(identity, obj):
    """用身份私钥对规范化消息签名,返回 hex 签名。"""
    return _priv(identity["priv"]).sign(canonical(obj)).hex()


def verify(pub_hex, obj, sig_hex):
    """用公钥验证签名;任何异常(格式错/签名不符)均返回 False。"""
    try:
        _pub(pub_hex).verify(bytes.fromhex(sig_hex), canonical(obj))
        return True
    except (InvalidSignature, ValueError, TypeError):
        return False