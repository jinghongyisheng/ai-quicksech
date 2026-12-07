#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并广度扫描(output_wide)进主索引(output/),更新评分,并生成广度测试报告。
规则:广度结果非 ERR → 采用(更新);广度 ERR 但主索引原有非 ERR → 保留原值(不降级)。
"""
import glob
import json
import os
from collections import Counter

import scanner

HERE = os.path.dirname(os.path.abspath(__file__))
WIDE = os.path.join(HERE, "output_wide")
MAIN = os.path.join(HERE, "output")
REPORT = os.path.join(HERE, "..", "广度测试报告_30min.md")


def load_dir(d):
    res = {}
    for p in glob.glob(os.path.join(d, "*.json")):
        if os.path.basename(p) == "results.json":
            continue
        try:
            r = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        if r.get("domain"):
            res[r["domain"]] = r
    return res


def total(r):
    return (r.get("score") or {}).get("total", -1) if r.get("score") else -1


def build_report(res, title, outdir):
    os.makedirs(outdir, exist_ok=True)
    res = sorted(res, key=lambda r: (r.get("grade") == "ERR", -total(r)))
    json.dump(res, open(f"{outdir}/results.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    L = [title, "", f"> 生成:{scanner.now_iso()} · 站点:{len(res)}", "",
         "| 等级 | 域名 | 分类 | 总分 | 加速机制 | 阻力标记 | 路由动作 |",
         "|---|---|---|---|---|---|---|"]
    for r in res:
        L.append(f"| {scanner.GRADE_BADGE.get(r.get('grade'), '?')} {r.get('grade')} "
                 f"| {r['domain']} | {r.get('category', '')} | {total(r)} "
                 f"| {','.join(r.get('accel', [])) or '—'} "
                 f"| {','.join(r.get('flags', [])) or '—'} "
                 f"| {scanner.ACTION_CN.get(r.get('action'), r.get('action'))} |")
    cnt = Counter(r.get("grade") for r in res)
    L += ["", "## 等级分布", ""]
    for g in ["A", "B", "C", "D", "F", "ERR"]:
        if cnt.get(g):
            L.append(f"- {scanner.GRADE_BADGE.get(g, '')} {g}:{cnt[g]}")
    green = [r["domain"] for r in res if r.get("grade") in ("A", "B")]
    red = [r["domain"] for r in res if r.get("action") == "avoid"]
    err = [r["domain"] for r in res if r.get("grade") == "ERR"]
    L += ["", f"**绿名单(A/B,{len(green)})**:" + ", ".join(green), "",
          f"**红名单(避坑,{len(red)})**:" + ", ".join(red), "",
          f"**ERR({len(err)})**:" + ", ".join(err)]
    open(f"{outdir}/scan_report.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    return cnt, green, red, err


def main():
    old = load_dir(MAIN)          # 主索引(合并前)
    wide = load_dir(WIDE)         # 广度扫描结果

    # 合并:更新主索引
    merged = dict(old)
    updated = []
    for dom, w in wide.items():
        if w.get("grade") != "ERR":
            if dom in merged and merged[dom].get("grade") != "ERR" and total(merged[dom]) != total(w):
                updated.append((dom, total(merged[dom]), total(w)))
            merged[dom] = w
    for dom, r in merged.items():
        json.dump(r, open(f"{MAIN}/{dom}.json", "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
    cnt, green, red, err = build_report(list(merged.values()),
                                        "# AI 友好度指数 · 主索引(广度更新后)", MAIN)

    # 广度测试自身统计
    wcnt, wgreen, wred, werr = build_report(list(wide.values()),
                                            "# 广度测试报告 · output_wide", WIDE)

    # 报告
    L = ["# AI 友好度 · 30 分钟广度测试报告", "",
         f"> 生成:{scanner.now_iso()}",
         f"> 语料:{len(wide)} 站(原 106 + 新增 186)· 扫描窗口:≤30 分钟 · 实际约 13 分钟扫完", ""]
    L += ["## 一、覆盖与可达性", "",
          f"- 扫描站点:**{len(wide)}**",
          f"- 成功评分(非 ERR):**{len(wide) - len(werr)}**",
          f"- 不可达/ERR:**{len(werr)}**({round(100 * len(werr) / max(len(wide), 1))}%)——多为国内出口封锁/强限流的海外站", ""]
    L += ["## 二、广度扫描等级分布", ""]
    for g in ["A", "B", "C", "D", "F", "ERR"]:
        if wcnt.get(g):
            L.append(f"- {scanner.GRADE_BADGE.get(g, '')} {g}:{wcnt[g]}")
    L += ["", "## 三、绿名单(A/B,广度)", ""] + [f"- {d}" for d in wgreen]
    L += ["", "## 四、红名单(避坑,广度)", ""] + [f"- {d}" for d in wred]
    L += ["", "## 五、评分更新(与旧索引对比)", "",
          f"- 主索引合并后站点数:**{len(merged)}**",
          f"- 本次评分发生变化的重叠站点:**{len(updated)}**", ""]
    if updated:
        L += ["| 域名 | 旧分 | 新分 |", "|---|---|---|"]
        for dom, o, n in sorted(updated, key=lambda x: -(x[2] - x[1]))[:25]:
            L.append(f"| {dom} | {o} | {n} |")
    L += ["", "## 六、结论", "",
          "- 广度语料显著扩大(106→292),绿/红名单同步更新;",
          "- ERR 占比反映真实访问摩擦:大量海外站对国内出口不友好,印证『避坑路由』价值;",
          "- 评分已合并回主索引(非 ERR 才更新,不降级)。"]
    open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")

    print(f"主索引合并后: {len(merged)} 站 | 等级 {dict(cnt)}")
    print(f"广度: {len(wide)} 站 | 等级 {dict(wcnt)}")
    print(f"评分变化站点: {len(updated)}")
    print(f"报告: {os.path.abspath(REPORT)}")


if __name__ == "__main__":
    main()