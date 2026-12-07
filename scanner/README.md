# AIFriendlyScan — AI 友好度扫描器原型(Phase 0)

对站点做非侵入探测,评估「AI 访问友好度 + 加速机制(M1–M5)」,输出评分/等级/证据。
配套文档见上级目录:[初步设计方案.md](../初步设计方案.md) · [AI友好度双面清单.md](../AI友好度双面清单.md)。

## 运行
```bash
cd scanner
python3 scanner.py --sites sites.json --out output          # 全量
python3 scanner.py --only docs.anthropic.com,exa.ai         # 仅指定域名
```
仅依赖 `requests`(标准库为主,无 bs4/lxml)。

## 探测项 → 评分/加速机制
| 探测 | 对应 |
|---|---|
| robots.txt 对 AI 爬虫的许可 | 访问许可(40)+ 阻力标记 |
| /llms.txt, /llms-full.txt | **M1** + 访问许可加分 |
| Accept: text/markdown 内容协商 | **M2** |
| /openapi.json · /.well-known/mcp · /mcp | **M3** + 结构化接口 |
| /.well-known/http-message-signature-directory | **M4**(Web Bot Auth) |
| /sitemap.xml · feed · JSON-LD | **M5** + 可解析性 |
| 首页文本/HTML 比、SSR | 可解析性(25) |
| Cloudflare 头、挑战/付费墙标记 | 阻力标记 |

## 等级(双门槛)
**A = 总分 ≥85 且 命中 ≥1 项加速机制(M1–M5)**;仅"许可友好"封顶 B。
B ≥70 · C ≥55 · D ≥40 · F <40。`avoid`(红名单)= F 或 robots 禁 AI 或 挑战/付费墙。

## 输出
- `output/results.json`:全部站点结构化结果
- `output/<domain>.json`:单站详情(含证据列表)
- `output/scan_report.md`:聚合报告(等级表 + 绿/红名单候选)

## 合规声明
扫描器自身遵守:真实 UA、单域名串行+间隔、跨域名有限并发、只读不登录、不绕过任何验证;
全程留痕(URL/状态/时间戳),既可复核,也是"未规避、未压垮对方"的自保证据。