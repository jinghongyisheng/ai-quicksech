#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 owner 主密钥对(最高权限根信任)。
priv 绝密——建议离线/硬件保管,泄露即失守;pub 嵌入插件 OWNER_PUB 用于验升级/反滥用。
用法: python3 owner_keygen.py [输出文件,默认 owner_key.json]
"""
import json
import os
import sys

import owner_trust


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "owner_key.json"
    if os.path.exists(out):
        print("已存在,拒绝覆盖:", out)
        return
    owner = owner_trust.gen_owner()
    with open(out, "w", encoding="utf-8") as f:
        json.dump(owner, f)
    os.chmod(out, 0o600)
    print("✅ owner 主密钥对已生成")
    print("公钥(嵌入插件 background.js 的 OWNER_PUB):")
    print(" ", owner["pub"])
    print(f"私钥已存 {out}(权限 600)——请立即备份并离线/硬件保管,泄露即失守!")


if __name__ == "__main__":
    main()