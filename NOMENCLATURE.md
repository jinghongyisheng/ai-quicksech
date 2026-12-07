# 命名与检索规范(Nomenclature)

## 一、规范命名
| 对象 | 规范名 | 仓库 slug | 说明 |
|---|---|---|---|
| 品牌 / 主项目 | **AI-Ready Web**(中文:AI 友好搜索加速) | `ai-ready-web` | 扫描 + 合规路由 + 去中心网络 + 插件 |
| 协议 / 子项目 | **DDX**(Direct Data eXchange) | `direct-data-exchange` | AI↔AI 直连数据交换规范 |
| 中文别名 | AI 友好搜索加速 / 去中心 AI 访问网络 | — | 知乎/中文推广用 |

> 旧名 `ai-quicksech`(拼写不清晰、损检索与信任)已 **Rename** 为 `ai-ready-web`(✅ 已完成)。

## 二、检索 / 发现策略(SEO + GEO/AEO)
- **仓库 description(建议)**:
  > 开源 AI 搜索加速:网站 AI 友好度指数 + 合规 MCP 路由 + 去中心众包评分;子项目 DDX 为 AI↔AI 直连数据交换规范。让大模型搜索更快、更合规。
- **topics(建议)**:`ai` `llm` `search` `search-engine` `accelerator` `agent` `mcp` `a2a` `decentralized` `open-source` `ai-friendly` `llms-txt` `chrome-extension` `python`
- **llms.txt**:机器可读摘要(供 AI / 答案引擎索引),已置于仓库根。
- **README 关键词**自然覆盖:"加快 AI 搜索 / 大模型搜索加速 / AI agent 数据交换 / 去中心"。
- **知乎推广**:[docs/zhihu_promo.md](docs/zhihu_promo.md)(中文关键词优化稿,可直接粘贴)。

## 三、改名(已完成 ✅)
- 仓库已 Rename:`ai-quicksech` → `ai-ready-web`(GitHub 自动重定向旧地址);
- 本地 remote 已更新;FUNDING / store / README 的 raw 链接已同步为 `ai-ready-web`。

## 四、让"大家用我的规范"
- [ddx/SPEC.md](ddx/SPEC.md) 为**开放规范**(含一致性要求 §9 + 参考实现);
- 他人实现只需符合 SPEC §9 并跑 `demo.py`/`demo_consent.py` 验证;
- 欢迎 PR / issue 对齐规范;规范变更走 SPEC 版本号。