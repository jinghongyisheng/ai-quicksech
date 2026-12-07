#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIFriendlyRouter — Phase 2 合规路由层(原型)

核心行为:**先查索引,再抓取**。
  - 红名单/反 AI 源(action=avoid / grade=F)→ 拒绝抓取,给出理由与替代建议;
  - 绿/黄名单 → 按策略抓取,返回正文 + 友好度元数据;
  - 未收录 → 谨慎单次抓取(不绕过),并标注。

硬约束:**绝不绕过任何访问控制**(登录墙/验证码/付费墙/Cloudflare 挑战)。
红名单的"替代建议"只指向绿名单来源或官方 API,不做穿透。

用法:
  python3 router.py fetch  <url>
  python3 router.py search <query>
  # 或作为模块: from router import friendly_fetch, friendly_search
"""
import argparse
import glob
import json
import os
import re
from urllib.parse import urlparse

import scanner  # 复用 fetch / strip_html / UA

# 索引目录(相对本文件);可存在多个,合并加载
INDEX_DIRS = ["output", "output_expanded"]

# 分类 → 检索关键词(让 friendly_search 能按主题匹配,含中英)
CATEGORY_KEYWORDS = {
    "ai_infra": "vector database embeddings 向量数据库 嵌入 检索",
    "ai_company": "ai llm model 人工智能 大模型 公司",
    "ai_company_cn": "ai 大模型 公司 国产",
    "ai_product": "ai product app 产品 应用",
    "ai_platform": "ai platform model 平台 模型",
    "ai_platform_cn": "cloud ai 平台 云",
    "ai_framework": "framework agent llm 框架 智能体 编排",
    "ai_search_api": "search api 搜索 检索",
    "ai_search": "search 搜索",
    "ai_docs": "ai docs 文档",
    "ai_standard": "llms.txt standard mcp 标准 规范",
    "search_engine": "search 搜索 引擎",
    "dev_docs": "docs documentation developer 文档 开发",
    "dev_platform": "git code repository 代码 仓库 托管",
    "dev_registry": "package registry npm pypi 包 依赖",
    "dev_tool": "dev tool api 工具 接口",
    "docs_platform": "docs 文档 托管",
    "standard": "standard spec 标准 规范",
    "academic": "paper research academic 论文 学术 科研",
    "reference": "reference wiki 百科 参考 知识",
    "news": "news media 新闻 媒体",
    "paywall_media": "news media 新闻 付费墙 媒体",
    "cn_news": "新闻 科技媒体 资讯",
    "cn_dev": "开发 技术社区 开发者 编程",
    "cn_social": "社交 social 社区",
    "cn_video": "视频 video 弹幕",
    "cn_community": "社区 论坛 技术",
    "cn_platform": "cloud 云 平台 互联网",
    "social": "social 社交",
    "social_login": "social login 社交 登录",
    "community": "community forum 社区 论坛",
    "qa": "qa q&a question answer 问答",
    "ecommerce": "ecommerce shop 电商 购物 跨境",
    "ecommerce_cn": "电商 购物 网购",
    "saas": "saas tool software 工具 软件 协作",
    "general": "web 网站",
}


# ---------------------------------------------------------------------------
# 索引加载与查询
# ---------------------------------------------------------------------------
def _norm_host(host):
    host = (host or "").lower().strip()
    if host.startswith("www."):
        host = host[4:]
    return host


def domain_from_url(url):
    if "://" not in url:
        url = "https://" + url
    netloc = urlparse(url).netloc
    return _norm_host(netloc.split(":")[0])


def _score_key(r):
    g = r.get("grade")
    if g == "ERR":
        return -1
    return (r.get("score") or {}).get("total", 0) or 0


def load_index(dirs=INDEX_DIRS):
    idx = {}
    here = os.path.dirname(os.path.abspath(__file__))
    for d in dirs:
        base = d if os.path.isabs(d) else os.path.join(here, d)
        if not os.path.isdir(base):
            continue
        rj = os.path.join(base, "results.json")
        files = [rj] if os.path.exists(rj) else glob.glob(os.path.join(base, "*.json"))
        for f in files:
            try:
                data = json.load(open(f, encoding="utf-8"))
            except Exception:
                continue
            for r in (data if isinstance(data, list) else [data]):
                dom = r.get("domain")
                if not dom:
                    continue
                if dom not in idx or _score_key(r) > _score_key(idx[dom]):
                    idx[dom] = r
    return idx


_INDEX = None


def get_index():
    global _INDEX
    if _INDEX is None:
        _INDEX = load_index()
    return _INDEX


def lookup(url):
    """返回 (规范化域名, 索引记录或 None)。先精确匹配,再回退到可注册域名。"""
    dom = domain_from_url(url)
    idx = get_index()
    if dom in idx:
        return dom, idx[dom]
    parts = dom.split(".")
    if len(parts) > 2:
        parent = ".".join(parts[-2:])
        if parent in idx:
            return parent, idx[parent]
    return dom, None


# ---------------------------------------------------------------------------
# friendly_fetch
# ---------------------------------------------------------------------------
def _do_fetch(url, dom, rec, note=""):
    r = scanner.fetch(url, timeout=(4, 8), cap=200_000)
    if r is None:
        return {"status": "error", "domain": dom, "message": "fetch_failed",
                "index_grade": (rec or {}).get("grade"), "compliance": "no_bypass"}
    status, hdrs, text = r
    body = scanner.strip_html(text)
    return {
        "status": "ok" if 200 <= status < 300 else "http_error",
        "domain": dom,
        "http_status": status,
        "grade": (rec or {}).get("grade"),
        "accel": (rec or {}).get("accel", []),
        "note": note,
        "content_type": hdrs.get("content-type", ""),
        "content": body[:4000],
        "truncated": len(body) > 4000,
        "compliance": "no_bypass",
    }


def friendly_fetch(url):
    """合规抓取:红名单拒绝;绿/黄名单抓取;未收录谨慎抓取。绝不绕过。"""
    dom, rec = lookup(url)
    if rec is None:
        return _do_fetch(url, dom, None,
                         note="未收录,按谨慎策略单次抓取(不绕过任何验证)")
    action, grade = rec.get("action"), rec.get("grade")
    if action == "avoid" or grade == "F":
        return {
            "status": "blocked",
            "domain": dom,
            "grade": grade,
            "reason": rec.get("flags", []),
            "message": "该源对 AI 访问设有阻力或明确反对;按合规策略不抓取、不绕过。",
            "suggestion": "改用绿名单来源,或经站点授权/官方 API 获取。",
            "compliance": "no_bypass",
        }
    accel = rec.get("accel", [])
    note = f"索引等级 {grade},加速机制 {','.join(accel) or '无'}"
    if action == "unreachable":
        note = "索引标记不可达,仍尝试一次(不绕过)"
    return _do_fetch(url, dom, rec, note=note)


# ---------------------------------------------------------------------------
# friendly_search
# ---------------------------------------------------------------------------
def friendly_search(query, topk=8):
    """合规搜索规划:基于索引为查询返回可用(绿/黄)与需避坑(红)来源。"""
    idx = get_index()
    q = (query or "").lower()
    tokens = [t for t in re.split(r"\W+", q) if len(t) >= 2]
    scored = []
    for dom, rec in idx.items():
        cat = rec.get("category", "")
        hay = " ".join([dom, cat, rec.get("note", ""),
                        CATEGORY_KEYWORDS.get(cat, "")]).lower()
        s = sum(1 for t in tokens if t in hay)
        if q and q in hay:
            s += 3
        if s == 0:
            continue
        scored.append((s, dom, rec))
    scored.sort(key=lambda x: (-x[0], -_score_key(x[2])))

    usable, avoid = [], []
    for s, dom, rec in scored:
        item = {"domain": dom, "grade": rec.get("grade"),
                "action": rec.get("action"), "accel": rec.get("accel", []),
                "category": rec.get("category"), "note": rec.get("note")}
        if rec.get("action") == "avoid" or rec.get("grade") == "F":
            if len(avoid) < 3:
                avoid.append(item)
        elif len(usable) < topk:
            usable.append(item)
        if len(usable) >= topk and len(avoid) >= 3:
            break

    return {
        "query": query,
        "policy": "先查索引再抓取;红名单只提示不穿透;优先绿名单/带加速机制的源",
        "usable_sources": usable,
        "avoid_sources": avoid,
        "next_step": "对 usable_sources 调用 friendly_fetch;全网实时搜索需接入搜索 API/SearXNG(下一步)",
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="AIFriendlyRouter 合规路由层")
    ap.add_argument("cmd", choices=["fetch", "search"])
    ap.add_argument("arg")
    a = ap.parse_args()
    out = friendly_fetch(a.arg) if a.cmd == "fetch" else friendly_search(a.arg)
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()