#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AIFriendlyScan — AI 友好度扫描器原型 (Phase 0)

对目标站点做一组「非侵入」探测,评估两件事:
  1) 是否对 AI 访问友好(许可、可解析、结构化接口、身份友好);
  2) 是否提供「AI 访问加速机制」(M1–M5,见 设计方案 §4.2)——A 级硬门槛。

输出:每站一个 JSON(含评分/等级/加速机制/阻力标记/证据),以及聚合报告 scan_report.md。

性能要点(国内→海外链路延迟高,务必遵守):
  - 所有探测「流式 + 截断」:只读响应前若干 KB 即关连接,绝不等大文件
    (如 llms-full.txt / 大首页 / 大 openapi)下载完;
  - requests.Session 非线程安全 → 用线程局部 Session;
  - 推测性端点用更短超时,快速失败。

设计原则(扫描器自身必须是「好公民」):
  - 真实、可识别的 User-Agent(声明为扫描器,不伪装);
  - 低频、单域名内串行 + 请求间间隔,跨域名有限并发;
  - 只读探测,不登录、不绕过任何验证/挑战;
  - 全程留痕(每条探测的 URL/状态/时间戳),既可复核,也是合规自证。
"""
import argparse
import html as htmllib
import json
import re
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

import requests

# 兜底:给底层 socket 设默认超时,防止个别站点把整批拖死
socket.setdefaulttimeout(10)

# ---------------------------------------------------------------------------
# 常量配置
# ---------------------------------------------------------------------------
UA = ("AIFriendlyScan/0.1 (prototype; respects robots.txt; "
      "identifies itself; no bypass; contact: local-operator)")

# AI 训练/问答/代理类爬虫(与「搜索爬虫」区分;反 AI 指这一类)
AI_BOTS = [
    "gptbot", "chatgpt-agent", "chatgpt-user", "oai-searchbot",
    "claudebot", "claude-user", "claude-searchbot", "claude-code",
    "ccbot", "google-extended", "googleother",
    "perplexitybot", "perplexity-user",
    "bytespider", "amazonbot", "applebot-extended",
    "meta-externalagent", "facebookbot", "cohere-ai", "diffbot",
    "omgilibot", "youbot", "petalbot", "imagesiftbot", "timpi bot",
]
PRESENT = {200, 201, 202, 204, 301, 302, 307, 308, 405, 406, 415}

CHALLENGE_MARKERS = [
    "just a moment", "checking your browser", "verify you are human",
    "cf-chl", "cf_chl", "attention required",
]
PAYWALL_MARKERS = [
    "subscribe to continue", "subscription required", "paywall",
    "sign in to continue", "log in to continue", "already a subscriber",
    "create a free account to",
]
LOGIN_WALL_MARKERS = [
    "扫码登录", "登录后查看", "微信扫码", "微信登录", "手机号登录",
    "打开app", "下载app", "请登录", "安全验证", "账号登录", "立即登录",
    "sign in to view", "log in to view", "members-only", "register to",
]

REQ_TIMEOUT = (3, 5)           # (connect, read) — 首页等核心请求
PROBE_TIMEOUT = (2, 4)         # 推测性探测更短超时,快速失败
PER_REQ_DELAY = 0.1            # 同一域名内相邻请求间隔(秒)
HOME_CAP = 25_000              # 首页最多读取字节数(够做结构/文本启发式)
SMALL_CAP = 3000               # 小文件(llms/openapi 等)读取上限


# ---------------------------------------------------------------------------
# 线程局部 Session(requests.Session 非线程安全)
# ---------------------------------------------------------------------------
_tls = threading.local()


def _session():
    if not hasattr(_tls, "sess"):
        s = requests.Session()
        s.headers.update({"User-Agent": UA, "Accept-Language": "en,zh;q=0.8"})
        _tls.sess = s
    return _tls.sess


# ---------------------------------------------------------------------------
# 基础工具
# ---------------------------------------------------------------------------
def fetch(url, timeout=PROBE_TIMEOUT, cap=0, headers=None):
    """流式 GET:最多读 cap 字节(cap=0 表示不读正文,仅状态/头),随即关闭连接。
    避免等待大文件下载完成。返回 (status, headers_dict, text_prefix);异常返回 None。"""
    try:
        r = _session().get(url, timeout=timeout, headers=headers,
                           stream=True, allow_redirects=True)
    except Exception:
        return None
    try:
        status = r.status_code
        hdrs = {k.lower(): v for k, v in r.headers.items()}
        text = ""
        if cap > 0:
            buf, n = [], 0
            for chunk in r.iter_content(chunk_size=8192):
                if not chunk:
                    continue
                buf.append(chunk)
                n += len(chunk)
                if n >= cap:
                    break
            text = b"".join(buf).decode("utf-8", errors="replace")
        return (status, hdrs, text)
    except Exception:
        return None
    finally:
        try:
            r.close()
        except Exception:
            pass


def strip_html(h):
    h = re.sub(r"(?is)<script.*?</script>", " ", h)
    h = re.sub(r"(?is)<style.*?</style>", " ", h)
    h = re.sub(r"(?is)<!--.*?-->", " ", h)
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    h = htmllib.unescape(h)
    return re.sub(r"\s+", " ", h).strip()


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# robots.txt 解析(判定对 AI 爬虫的许可态度)
# ---------------------------------------------------------------------------
def parse_robots(text):
    groups, cur = [], None
    sitemap = None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        field, _, val = line.partition(":")
        field, val = field.strip().lower(), val.strip()
        if field == "user-agent":
            if cur is None or cur["done"]:
                cur = {"agents": [], "disallow": [], "allow": [], "done": False}
                groups.append(cur)
            cur["agents"].append(val.lower())
        elif field == "disallow":
            if cur is not None:
                cur["disallow"].append(val)
                cur["done"] = True
        elif field == "allow":
            if cur is not None:
                cur["allow"].append(val)
                cur["done"] = True
        elif field == "sitemap" and val:
            sitemap = val

    # 收集:通配组是否根禁;各具名 AI bot 的根禁/路径禁状态
    wildcard_root = False
    ai_named = set()          # robots 中具名出现的 AI bot
    ai_root_blocked = set()   # 被 Disallow:/ 根禁的 AI bot
    ai_path_disallow = []     # 适用于 AI 的路径级 disallow
    for g in groups:
        agents = g["agents"]
        is_wild = "*" in agents
        named = [a for a in agents if a != "*"]
        root = "/" in g["disallow"]
        paths = [d for d in g["disallow"] if d and d != "/"]
        ai_in_group = is_wild or any(any(b in a for b in AI_BOTS) for a in named)
        if not ai_in_group:
            continue
        for a in named:
            for b in AI_BOTS:
                if b in a:
                    ai_named.add(b)
        if is_wild and root:
            wildcard_root = True
        if root:
            for b in AI_BOTS:
                if is_wild or any(b in a for a in named):
                    ai_root_blocked.add(b)
        ai_path_disallow += paths

    # 判定:只有「通配根禁」或「多数具名 AI bot 被根禁」才算全面反 AI;
    # 个别 bot 被封(如仅 Bytespider)只算 disallow_partial,不触发避坑。
    if wildcard_root:
        policy = "disallow_all"
    else:
        blocked_named = (ai_root_blocked & ai_named) if ai_named else ai_root_blocked
        if ai_named and len(blocked_named) * 2 >= len(ai_named):
            policy = "disallow_all"
        elif ai_root_blocked or ai_path_disallow:
            policy = "disallow_partial"
        elif ai_named:
            policy = "allow"
        else:
            policy = "no_rules"              # 无 AI 相关规则 → 默认允许
    return {"ai_policy": policy, "disallow_paths": ai_path_disallow[:10],
            "matched_ai_bots": sorted(ai_named)[:10],
            "ai_root_blocked": sorted(ai_root_blocked)[:10],
            "sitemap": sitemap}


# ---------------------------------------------------------------------------
# 单站探测
# ---------------------------------------------------------------------------
def probe(domain):
    base = f"https://{domain}"
    ev = []
    def rec(path, status, note=""):
        ev.append({"path": path, "status": status, "note": note})

    res = {"domain": domain, "scanned_at": now_iso(), "base": base}

    # --- 首页(流式 + 截断;失败重试一次)----------------------------------
    home = fetch(base + "/", timeout=REQ_TIMEOUT, cap=HOME_CAP)
    if home is None:
        home = fetch(base + "/", timeout=REQ_TIMEOUT, cap=HOME_CAP)
    if home is None:
        res.update({"reachable": False, "error": "connection_failed"})
        rec(base + "/", None, "connection_failed")
        return res
    home_status, home_hdrs, home_html = home
    res["reachable"] = True
    res["home_status"] = home_status
    rec(base + "/", home_status)
    res["server"] = home_hdrs.get("server", "")
    res["cloudflare"] = ("cloudflare" in res["server"].lower()
                         or "cf-ray" in home_hdrs)

    # --- robots.txt -------------------------------------------------------
    rb = fetch(base + "/robots.txt", cap=20_000)
    if rb and rb[0] == 200 and rb[2].strip():
        res["robots"] = parse_robots(rb[2])
        rec("/robots.txt", 200, res["robots"]["ai_policy"])
    else:
        res["robots"] = {"ai_policy": "no_rules", "disallow_paths": [],
                         "matched_ai_bots": [], "sitemap": None}
        rec("/robots.txt", rb[0] if rb else None, "empty_or_missing")
    time.sleep(PER_REQ_DELAY)

    # --- M1: llms.txt / llms-full.txt(只读头部,llms-full 可能很大)-------
    llms = False
    for p in ("/llms.txt", "/llms-full.txt"):
        r = fetch(base + p, cap=SMALL_CAP)
        ok = (r is not None and r[0] == 200
              and ("#" in r[2][:200] or "](" in r[2][:500]))
        rec(p, r[0] if r else None, "llms_txt" if ok else "")
        if ok:
            llms = True
        time.sleep(PER_REQ_DELAY)
    res["llms_txt"] = llms

    # --- M3: 官方 API(OpenAPI,只读头部)----------------------------------
    r = fetch(base + "/openapi.json", cap=SMALL_CAP)
    openapi = (r is not None and r[0] == 200
               and r[2].lstrip().startswith("{")
               and ("openapi" in r[2].lower() or "swagger" in r[2].lower()))
    rec("/openapi.json", r[0] if r else None, "openapi" if openapi else "")
    res["openapi"] = openapi
    time.sleep(PER_REQ_DELAY)

    # --- M3: MCP 端点(需真端点特征:405/406 或 JSON/SSE 或 mcp 标识)------
    # 排除 catch-all 路由对任意路径返回的 200+HTML 误报
    mcp = False
    for p in ("/.well-known/mcp", "/mcp"):
        r = fetch(base + p, cap=SMALL_CAP)
        if r is not None:
            st, hdrs, body = r
            ct = hdrs.get("content-type", "").lower()
            if (st in (405, 406) or "json" in ct or "event-stream" in ct
                    or "mcp" in body[:200].lower()):
                mcp = True
                rec(p, st, "mcp_endpoint")
        time.sleep(PER_REQ_DELAY)
    res["mcp"] = mcp

    # --- M4: Web Bot Auth(JWKS 目录)-------------------------------------
    # 必须返回 JSON 且含 keys(真 JWKS);仅 200+HTML 的 catch-all 路由不算,避免误报
    r = fetch(base + "/.well-known/http-message-signature-directory",
              cap=SMALL_CAP)
    wba = (r is not None and r[0] == 200
           and "json" in r[1].get("content-type", "").lower()
           and "keys" in r[2])
    rec("/.well-known/http-message-signature-directory",
        r[0] if r else None, "web_bot_auth" if wba else "")
    res["web_bot_auth"] = wba
    time.sleep(PER_REQ_DELAY)

    # --- M2: Markdown 内容协商 --------------------------------------------
    r = fetch(base + "/", headers={"Accept": "text/markdown"}, cap=SMALL_CAP)
    m2 = False
    if r is not None and r[0] == 200:
        ct = r[1].get("content-type", "").lower()
        body = r[2].lstrip()
        if "markdown" in ct or (body.startswith("#") and "<" not in body[:200]):
            m2 = True
    rec(base + "/ (Accept:text/markdown)", r[0] if r else None,
        "markdown_negotiation" if m2 else "")
    res["markdown_negotiation"] = m2

    # --- M5: sitemap(需真 XML;排除 catch-all 200+HTML 误报)--------------
    r = fetch(base + "/sitemap.xml", cap=SMALL_CAP)
    low500 = (r[2][:500].lower() if r else "")
    sitemap = (r is not None and r[0] == 200
               and ("<urlset" in low500 or "<sitemap" in low500
                    or r[2][:20].lower().startswith("<?xml")))
    rec("/sitemap.xml", r[0] if r else None, "sitemap_xml" if sitemap else "")
    res["sitemap"] = sitemap
    time.sleep(PER_REQ_DELAY)

    # --- feed / JSON-LD / 可解析性 / 挑战 / 付费墙(基于截断首页)----------
    feed = bool(re.search(r'rel=["\']alternate["\'][^>]+type=["\']application/'
                          r'(?:rss|atom)\+xml["\']', home_html, re.I))
    res["feed"] = feed
    res["jsonld"] = "application/ld+json" in home_html.lower()

    text = strip_html(home_html)
    res["text_len"] = len(text)
    ratio = len(text) / max(len(home_html), 1)
    res["text_ratio"] = round(ratio, 4)
    if ratio >= 0.12 and len(text) >= 400:
        res["extract"] = "good"
    elif ratio >= 0.05 or len(text) >= 200:
        res["extract"] = "mid"
    else:
        res["extract"] = "low"

    low = home_html.lower()
    res["possible_challenge"] = (home_status in (403, 429, 503)
                                 or any(mk in low for mk in CHALLENGE_MARKERS))
    res["possible_paywall"] = any(mk in low for mk in PAYWALL_MARKERS)
    res["possible_login_wall"] = any(mk in low for mk in LOGIN_WALL_MARKERS)

    res["evidence"] = ev
    return res


# ---------------------------------------------------------------------------
# 评分 / 等级 / 动作
# ---------------------------------------------------------------------------
def score(res):
    if not res.get("reachable"):
        res.update({"score": None, "grade": "ERR", "accel": [],
                    "action": "unreachable", "flags": ["unreachable"]})
        return res

    rb = res["robots"]["ai_policy"]
    # 访问许可 (0-40)
    base_access = {"allow": 25, "no_rules": 25,
                   "disallow_partial": 15, "disallow_all": 5}[rb]
    access = base_access
    if res["llms_txt"]:
        access += 8
    if res.get("possible_paywall"):
        access -= 10
    if res.get("possible_login_wall"):
        access -= 10
    if res["possible_challenge"]:
        access -= 8
    access = max(0, min(40, access))

    # 可解析性 (0-25) —— 对 SPA 不过度惩罚
    pars = {"good": 18, "mid": 12, "low": 6}[res["extract"]]
    if res["jsonld"]:
        pars += 5
    if res["markdown_negotiation"]:
        pars += 2
    pars = min(25, pars)

    # 结构化接口 (0-20)
    api = 0
    if res["openapi"]:
        api += 8
    if res["mcp"]:
        api += 8
    if res["sitemap"]:
        api += 3
    if res["feed"]:
        api += 2
    api = min(20, api)

    # 身份友好 (0-15)
    ident = 0
    if res["web_bot_auth"]:
        ident += 8
    if rb in ("allow", "no_rules"):
        ident += 4
    if not res["possible_challenge"]:
        ident += 3
    ident = min(15, ident)

    total = access + pars + api + ident

    # 加速机制 M1–M5(A 级硬门槛)
    accel = []
    if res["llms_txt"]:
        accel.append("M1")
    if res["markdown_negotiation"]:
        accel.append("M2")
    if res["openapi"] or res["mcp"]:
        accel.append("M3")
    if res["web_bot_auth"]:
        accel.append("M4")
    if res["sitemap"] or res["feed"]:
        accel.append("M5")

    # 对抗性阻力(hostile)—— 唯一应触发「避坑」的信号
    hostile = []
    if rb == "disallow_all":
        hostile.append("robots_disallow_ai")
    if res["possible_challenge"]:
        hostile.append("challenge")
    if res["possible_paywall"]:
        hostile.append("paywall")
    if res.get("possible_login_wall"):
        hostile.append("login_wall")

    # 等级:有对抗性阻力直接 F;否则按分数 + 加速门槛
    # A 级(加速友好)= 多种加速机制(≥2)且分数达标,或总分很高且≥1 机制
    if hostile:
        grade = "F"
    elif (len(accel) >= 2 and total >= 58) or (total >= 68 and len(accel) >= 1):
        grade = "A"
    elif total >= 52:
        grade = "B"
    elif total >= 38:
        grade = "C"
    elif total >= 24:
        grade = "D"
    else:
        grade = "F"

    # 阻力/特征标记(供报告展示;disallow_partial 仅提示,不算 hostile)
    flags = []
    if rb == "disallow_all":
        flags.append("robots_disallow_ai")
    elif rb == "disallow_partial":
        flags.append("robots_disallow_partial")
    if res["possible_challenge"]:
        flags.append("challenge")
    if res["possible_paywall"]:
        flags.append("paywall")
    if res.get("possible_login_wall"):
        flags.append("login_wall")
    if res["extract"] == "low":
        flags.append("js_heavy")
    if res["cloudflare"]:
        flags.append("cloudflare")

    # 避坑:仅由「对抗性阻力」或真·低分(F)触发;友好但 JS 重的站不算避坑
    avoid = bool(hostile) or grade == "F"
    if avoid:
        action = "avoid"
    elif grade == "A":
        action = "fetch_accelerated"
    elif grade == "B":
        action = "fetch"
    elif grade == "C":
        action = "fetch_cautious"
    else:
        action = "warn_optin"

    res.update({"score": {"access": access, "parsability": pars,
                          "structured_api": api, "identity": ident,
                          "total": total},
                "grade": grade, "accel": accel, "flags": flags,
                "action": action})
    return res


GRADE_BADGE = {"A": "🟢⚡", "B": "🟢", "C": "🟡", "D": "🟠", "F": "🔴",
               "ERR": "⚪"}
ACTION_CN = {"fetch_accelerated": "优先抓取+加速通道", "fetch": "正常抓取",
             "fetch_cautious": "谨慎/降级", "warn_optin": "提示·需opt-in",
             "avoid": "避坑(不抓取)", "unreachable": "不可达"}


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="AI 友好度扫描器原型")
    ap.add_argument("--sites", default="sites.json")
    ap.add_argument("--out", default="output")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--only", default="", help="仅扫描这些域名(逗号分隔)")
    ap.add_argument("--limit", type=int, default=0, help="仅扫描前 N 个站点(0=全部)")
    ap.add_argument("--resume", action="store_true",
                    help="断点续扫:跳过 out 目录中已非 ERR 完成的站点")
    args = ap.parse_args()

    import os
    with open(args.sites, encoding="utf-8") as f:
        all_sites = json.load(f)
    sites = all_sites
    if args.only:
        want = {d.strip() for d in args.only.split(",") if d.strip()}
        sites = [s for s in sites if s["domain"] in want]
    if args.limit > 0:
        sites = sites[:args.limit]

    os.makedirs(args.out, exist_ok=True)

    if args.resume:
        skip = set()
        for s in sites:
            p = f"{args.out}/{s['domain']}.json"
            if os.path.exists(p):
                try:
                    prev = json.load(open(p, encoding="utf-8"))
                    if prev.get("grade") and prev.get("grade") != "ERR":
                        skip.add(s["domain"])
                except Exception:
                    pass
        if skip:
            print(f"[resume] 跳过已完成 {len(skip)} 个站点")
            sites = [s for s in sites if s["domain"] not in skip]
    open(f"{args.out}/progress.log", "w").close()

    results = []

    def run_one(domain):
        # 关键:probe+score 必须在 worker 线程内执行。
        # 若写成 ex.submit(score, probe(domain)),probe 会在主线程被提前求值 → 串行。
        r = score(probe(domain))
        retries = 0
        # 网络波动:不可达的站点重试至多 2 次
        while r.get("grade") == "ERR" and retries < 2:
            time.sleep(1.0)
            r = score(probe(domain))
            retries += 1
        return r

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(run_one, s["domain"]): s for s in sites}
        done = 0
        for fut in as_completed(futs):
            r = fut.result()
            s = futs[fut]
            r["category"] = s.get("category", "")
            r["note"] = s.get("note", "")
            results.append(r)
            done += 1
            t = (r.get("score") or {}).get("total", "-")
            with open(f"{args.out}/{r['domain']}.json", "w", encoding="utf-8") as f:
                json.dump(r, f, ensure_ascii=False, indent=2)
            with open(f"{args.out}/progress.log", "a", encoding="utf-8") as f:
                f.write(f"[{done}/{len(sites)}] {r.get('grade')} {r['domain']} "
                        f"score={t} accel={','.join(r.get('accel', [])) or '-'}\n")
            print(f"  [{r.get('grade', '?')}] {r['domain']:<32} score={t} "
                  f"accel={','.join(r.get('accel', [])) or '-'}", flush=True)

    # 从磁盘重建完整结果(使 --resume 跳过的站点也计入最终报告)
    import glob
    results = []
    for p in glob.glob(f"{args.out}/*.json"):
        if os.path.basename(p) == "results.json":
            continue
        try:
            results.append(json.load(open(p, encoding="utf-8")))
        except Exception:
            pass
    results.sort(key=lambda x: (x.get("score") or {}).get("total", -1),
                 reverse=True)

    with open(f"{args.out}/results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # 聚合报告
    lines = ["# AI 友好度扫描报告(机器实证)",
             f"\n> 扫描时间:{now_iso()} · 站点数:{len(results)} · "
             f"扫描器:AIFriendlyScan/0.1(自声明 UA,流式截断,低频,不绕过)\n",
             "| 等级 | 域名 | 分类 | 总分 | 加速机制 | 阻力标记 | 路由动作 |",
             "|---|---|---|---|---|---|---|"]
    for r in results:
        sc = (r.get("score") or {}).get("total", "-")
        lines.append(f"| {GRADE_BADGE.get(r.get('grade'), '?')} {r.get('grade')} "
                     f"| {r['domain']} | {r.get('category', '')} | {sc} "
                     f"| {','.join(r.get('accel', [])) or '—'} "
                     f"| {','.join(r.get('flags', [])) or '—'} "
                     f"| {ACTION_CN.get(r.get('action'), r.get('action'))} |")
    from collections import Counter
    cnt = Counter(r.get("grade") for r in results)
    lines.append("\n## 等级分布\n")
    for g in ["A", "B", "C", "D", "F", "ERR"]:
        if cnt.get(g):
            lines.append(f"- {GRADE_BADGE.get(g, '')} {g}:{cnt[g]} 个")
    green = [r["domain"] for r in results if r.get("grade") in ("A", "B")]
    red = [r["domain"] for r in results if r.get("action") == "avoid"]
    lines.append(f"\n**绿名单候选(A/B)**:{', '.join(green) or '无'}")
    lines.append(f"\n**红名单候选(避坑)**:{', '.join(red) or '无'}")
    with open(f"{args.out}/scan_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"\n完成:{len(results)} 个站点 → {args.out}/scan_report.md, results.json")


if __name__ == "__main__":
    main()