# AI 友好度双面清单(Phase 0 种子数据)

> 版本 v0.1 · 生成于 2026-12-07 · 配套:[初步设计方案.md](./初步设计方案.md) §4 评分模型
> 本清单是项目"AI 友好度指数"的种子数据,后续由**扫描器 + 社区 + 申诉**动态维护。

---

## 0. 使用规则(事实化 · 机器生成 · 可申诉)

1. **事实化**:每条只给**可验证事实**(robots/llms.txt 扫描结果、判例案号、官方文档、GitHub),**不做贬损性价值判断**,规避商业诋毁风险。
2. **双来源**:
   - **绿名单** = 人工推荐 + 机器验证 + 站点 opt-in 认证;
   - **红名单** = **站点级条目由扫描器生成**(附证据快照 + 时间戳);本表只给**类别与可验证样例**,避免人工点名。
3. **A 级硬门槛**:A 级站点必须命中 ≥1 项"**AI 访问加速机制**"(M1–M5,见设计方案 §4.2);**仅"不拦截"封顶 B 级**。
4. **加速机制 M1–M5**:M1 llms.txt/llms-full.txt · M2 Markdown 端点/内容协商 · M3 官方 API/MCP · M4 签名身份+预渲染(Web Bot Auth)· M5 结构化导航+高效缓存。
5. **申诉/更正/opt-out/opt-in**:站方可提交,限时处理(见 §III)。
6. **时间戳**:所有条目标注实证日期,定期重扫。

---

## 一、绿名单(主动帮助 AI / AI 友好)

### A. AI 原生搜索 / 搜索 API(「搜索加速」首选)
| 站点/产品 | 类型 | 加速机制 | 实证状态 |
|---|---|---|---|
| [Exa](https://exa.ai) | AI 原生搜索 API | M1 + M3 | ✅ 2026-12-07 实测 `exa.ai/llms.txt` 返回 200 |
| Tavily | 面向 LLM 的搜索 API | M3 | 官方文档 |
| Linkup | 面向 Agent 的搜索 API | M3 | 官方文档 |
| Parallel | 面向 AI 的 Web Search API | M3 | 官方文档 |
| Brave Search API | 独立索引搜索 API | M3 | 官方文档 |
| You.com API | 搜索 API | M3 | 官方文档 |
| Serper | Google SERP API | M3 | 官方文档 |

### B. 开源 AI 搜索引擎(可自托管)
| 项目 | 类型 | 说明 |
|---|---|---|
| [Perplexica](https://github.com/ItzCrazyKns/Perplexica) | 开源 AI 搜索 | Perplexity 替代 |
| [MindSearch](https://github.com/InternLM/MindSearch) | 多 Agent 搜索框架 | InternLM |
| [scira](https://github.com/zaidmukaddam/scira) | 极简 AI 搜索引擎 | — |
| [morphic](https://github.com/miurla/morphic) | AI 搜索 + 生成式 UI | — |
| SearXNG | 开源元搜索 | JSON API、不追踪、不拦 AI |
| [xerj](https://github.com/xerj-org/xerj) | Rust 搜索引擎 + MCP | 面向 bots/agents |
| [anysearch-skill](https://github.com/anysearch-ai/anysearch-skill) | Agent 统一搜索技能 | — |

### C. AI 提取 / 爬虫基础设施
| 项目 | 类型 |
|---|---|
| [Firecrawl](https://github.com/firecrawl/firecrawl) | 网页 → LLM markdown |
| [Crawl4AI](https://github.com/unclecode/crawl4ai) | 开源 LLM 爬虫 |
| [Scrapling](https://github.com/D4Vinci/Scrapling) | 反检测抓取框架 |
| [Scrapegraph-ai](https://github.com/ScrapeGraphAI/Scrapegraph-ai) | AI scraper |
| Jina Reader(`r.jina.ai`) | URL → markdown |

### D. 友好标准 / 文档生态(激励侧标杆)
| 站点/标准 | 说明 | 实证状态 |
|---|---|---|
| [llmstxt.org](https://llmstxt.org) | llms.txt 标准站 | ✅ 2026-12-07 实测本站提供 `llms.txt` |
| [llms-txt-hub](https://github.com/thedaviddias/llms-txt-hub) | 最大 llms.txt 目录 | GitHub |
| [docs.page](https://docs.page) | agent-ready 文档 | GitHub |
| [larecipe](https://github.com/saleem-hadad/larecipe) | Laravel 文档(md+llms.txt+MCP) | GitHub |
| WebMCP | MCP over the web | — |

### E. 站点级友好样例(A 级标杆,llms.txt 已实证)
| 站点 | 加速机制 | 实证状态 |
|---|---|---|
| [Anthropic 文档](https://docs.anthropic.com/llms.txt) | **M1 + M3** | ✅ 2026-12-07 实测 llms.txt 200,且自带 MCP server(`platform.claude.com/docs/mcp`) |
| Exa(见上) | M1 + M3 | ✅ |
| 更多站点 | 以 llms-txt-hub 目录为准 | 待扫描器逐条验证 |

---

## 二、红名单(反 AI / 高阻力 · 仅避坑,不绕过)

> ⚠️ 红名单用途是"**别去浪费算力、别去硬闯**",**不是教 AI 怎么绕过**。**站点级条目由扫描器生成**;下表只给类别与可验证样例。

### A. 反 AI 基础设施 / 工具
| 对象 | 阻力形式 | 证据 |
|---|---|---|
| Cloudflare AI Crawl Control | 2026-09-15 起默认拦截 AI 训练/代理爬虫 + pay-per-crawl | Cloudflare 官方 |
| [Anubis](https://github.com/TecharoHQ/anubis) | POW 工作量证明挑战("stop AI crawlers") | GitHub(24.6k★,2026-12-07 实测) |
| DataDome / HUMAN / Kasada / Akamai | 反爬指纹 / 挑战 | 官方产品 |
| 阿里云 / 腾讯云 WAF | 反爬 / 风控 | 官方产品 |

### B. 诉讼型(actively 抵制未授权 AI 访问)
| 对象 | 证据 |
|---|---|
| NYT(纽约时报) | 诉 OpenAI/Microsoft(2023-12,著作权)+ 付费墙 |
| Reddit | Reddit v. Anthropic(2025-06 起诉);Reddit v. SerpApi/Perplexity(S.D.N.Y. 1:25-cv-08736) |
| Amazon | Amazon v. Perplexity(N.D. Cal. 3:25-cv-09514,"identity, not access") |

### C. 付费墙媒体(内容受著作权强保护)
NYT、WSJ、FT、The Economist 等(付费墙 + 版权)。

### D. 登录墙平台(一般特征,社区实证)
微信公众号、知乎、小红书、抖音等(登录墙 + 接口验签 + 风控)——**具体站点以扫描器实测为准**。

### E. 站点级红名单(机器生成输出示例)
> 以下为**输出格式示例**;实际条目由扫描器生成,并附证据快照与时间戳,可复核、可申诉:

```yaml
domain: example-hostile.com
grade: F
resistance:            # 可多选
  - cloudflare_challenge
  - login_wall
  - robots_disallow_ai
  - paywall
evidence:
  robots_snapshot: https://archive/.../example-hostile.com/robots.txt
  scanned_at: 2026-12-07T10:00:00Z
  http_status_probe: 403
action: avoid          # 仅提示避坑,不抓取、不绕过
alternatives:          # 引导到合法替代源
  - https://<同主题绿名单站点>
```

---

## 三、运营规则
1. **扫描频率**:头部站点每周重扫,长尾每月。
2. **证据留痕**:robots 快照、HTTP 状态、时间戳,保证可复核(亦是被诉时自证"未规避、未压垮对方"的证据)。
3. **申诉 SLA**:7 天内响应,30 天内处理完结。
4. **认证(opt-in)**:站点承诺友好行为 + 提供加速机制(M1–M5)可获认证,进入绿名单并挂徽章。
5. **透明**:方法论、权重、清单全公开;赞助位明确标注,**不影响评分与排名**。

---

## 附:实证记录(2026-12-07)
| 端点 | 结果 |
|---|---|
| `docs.anthropic.com/llms.txt` | 200(重定向后),内容含 MCP server 说明 |
| `exa.ai/llms.txt` | 200,自述"为 AI agent 构建的实时知识索引" |
| `llmstxt.org/llms.txt` | 200(标准站自身提供) |
| `docs.searxng.org/llms.txt` | 404(未提供) |
| `docs.cursor.com/llms.txt` | 308(重定向,内容未取到,暂不列入) |

---

## 四、机器实证结果(AIFriendlyScan · 2026-12-07 · 误报修复后重校)

扫描器 `AIFriendlyScan/0.1`(自声明 UA、流式截断、低频、只读不绕过)对 **106 个站点**(核心 29 + 扩展 77)实测。完整数据:[合并报告](./scanner/output_all/scan_report.md) · [核心 29](./scanner/output/scan_report.md) · [扩展 77](./scanner/output_expanded/scan_report.md)。

**等级分布**:🟢⚡A 5 · 🟢B 8 · 🟡C 23 · 🟠D 21 · 🔴F 17 · ⚪ERR 32

### A 级(加速友好 · 命中 ≥2 项真加速机制)
| 站点 | 总分 | 加速机制 |
|---|---|---|
| elasticsearch.com | 66 | M1 llms.txt + M5 sitemap |
| crewai.com | 64 | M1 + M2 markdown + M3 MCP + M5(**机制最全**) |
| llmstxt.org | 61 | M1 + M5 |
| nextjs.org | 60 | M1 + M2 |
| milvus.io | 60 | M1 + M5 |

### 绿名单(A/B,共 13)
A 级 5 站 + docs.anthropic.com、dify.ai、react.dev、docs.github.com、moonshot.cn、readthedocs.io、deepmind.com、01.ai

### 红名单(F 级 · 避坑不抓取,共 17)
baidu.com、amazon.com、notion.so、figma.com、postman.com、npmjs.com、canva.com、chroma.dev、midjourney.com、researchgate.net、aliexpress.com、stackoverflow.com、platform.openai.com、zhihu.com、xiaohongshu.com、linkedin.com、weibo.com
> 阻力形式:robots 对多数 AI bot `Disallow: /`、挑战页(Cloudflare)、登录墙、强 JS。reddit/nytimes/wsj/medium 等因本机链路不可达(ERR)暂无法机器定性,仍按 §二 判例/付费墙证据归类。

### 待复扫(ERR · 本机链路不可达,共 32)
含 huggingface.co、gitlab.com、cloud.google.com、bbc/reuters/theguardian/bloomberg、x.com、instagram/tiktok/discord/telegram、reddit、nytimes、wsj、medium、quora、wikipedia 等。国内→海外链路对不少站点封锁/强限流,**建议换出口或错峰复扫**。

### 检测校准史(为何"清单必须可申诉/可复核")
本指数在迭代中修掉多类**误报**,正印证了"机器实证 + 方法论公开 + 可申诉"的必要性:
1. **github.com 曾误判 F**:robots 仅封单个 AI bot(Bytespider)被当成"全面反 AI";页面含 "captcha" 字样被误判挑战页。→ 改为"多数具名 AI bot 被根禁才算反 AI",挑战标记收紧为强特征。
2. **catch-all 路由误报**:许多站点(SPA)对任意路径(`/.well-known/mcp`、`/http-message-signature-directory`、`/sitemap.xml`)都返回 200+HTML,导致 M3/M4/M5 被高估(docs.anthropic.com 的 MCP 实在 platform.claude.com 子域;其 JWKS/sitemap 是假象)。→ M3/M4/M5 改为需"真资源特征"(405/406 或 JSON/SSE;JWKS 需含 keys;sitemap 需 XML)。
3. **A 级规则校准**:严格去误报后 A 级一度清零,而 crewai.com 等持 4 项真机制的站被综合分压到 B。→ A 级改为"≥2 项加速机制且分≥58,或总分≥68",让真加速站点得以上榜。
> 结论:**双面清单不能是一次性人工黑名单,必须是"机器实证 + 方法论公开 + 可申诉复核 + 持续校准"的动态指数。** 这正是本项目相对静态榜单的核心价值。