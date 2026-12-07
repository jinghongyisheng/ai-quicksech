# AI-Ready Web · dweb

> **让 AI 顺畅、合规、低耗地访问互联网** —— AI 友好度指数 + 去中心众包评分网络。
> 开源 · 免费 · 仅捐赠。

[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Chrome MV3](https://img.shields.io/badge/extension-Chrome%20MV3-orange)
![Status](https://img.shields.io/badge/status-MVP%20v0.1-yellow)
[![Contributions welcome](https://img.shields.io/badge/contributions-welcome-brightgreen)](CONTRIBUTING.md)

> 把仓库地址里的 `your-user/ai-ready-web` 替换成你的实际仓库名,徽章即可生效。

## 💚 接受赠送(微信赞赏码)

开源免费,仅接受赠送。**微信扫码赞赏**(晓东):

![晓东的微信赞赏码](assets/reward_qrcode.png)

---

## English Overview

**AI-Ready Web (dweb)** helps AI agents access the web **smoothly, compliantly, and efficiently**.

- **Two-sided index**: machine-scans sites for *AI-friendliness* — a green list (AI-friendly, e.g. `llms.txt`, MCP, Web Bot Auth) and a red list (anti-AI / high-friction: login walls, CAPTCHA, paywalls) — so AI agents **avoid wasting compute on hostile sources** instead of brute-forcing them.
- **Decentralized crowd scoring (V2)**: like cryptocurrency, every install holds an **Ed25519 keypair**; activation submits a **signed dynamic form + rating**; scores fuse a **machine-scan prior** with **community feedback** via **Bayesian + Wilson** aggregation — *the more feedback, the more truthful*. **No central server**: peers query each other on demand; community nodes run and **sign-share** scans; a single **hidden owner key** governs updates & anti-abuse.
- **Compliance-first**: never bypasses any access control; red-list sources are only *flagged*, with legal alternatives suggested.
- **Open source, free, donation-only.**

## 中文介绍

**AI-Ready Web(dweb)** 致力于让 AI **顺畅、合规、低耗**地访问互联网。

- **双面指数**:机器扫描站点的 *AI 友好度* —— 绿名单(对 AI 友好,如 `llms.txt`、MCP、Web Bot Auth)与红名单(反 AI / 高阻力:登录墙、验证码、付费墙),帮 AI **避开敌对源、不浪费算力硬闯**。
- **去中心众包评分(V2)**:像加密货币,每个安装节点持一把 **Ed25519 密钥**;激活时提交**签名的动态表单+评分**;用**贝叶斯 + Wilson** 把**机器扫描先验**与**社区反馈**融合——*反馈越多越真实*。**无中心服务器**:节点按需互问;社区节点跑扫描并**签名共享**;仅一把**隐藏的 owner 私钥**管升级与反滥用。
- **合规优先**:绝不绕过任何访问控制;红名单源只**标记**并给出合法替代。
- **开源 · 免费 · 仅捐赠。**

---

## 架构

```
V1 机器扫描(scanner/)          V2 去中心网络(v2/)
  scanner.py 探测+评分    →      Ed25519 身份 · 签名反馈 · 贝叶斯+Wilson 聚合
  router.py 合规路由(MCP)       按需问邻居 · 社区签名扫描先验 · owner 根信任
  双面清单/指数                    extension/ MV3 插件(瘦客户端)
```

- **V1**(`scanner/`):友好度扫描器 + 合规路由层(`router.py` / `mcp_server.py`)+ 双面清单。
- **V2**(`v2/`):去中心众包评分网络 + 浏览器插件客户端。

## 特性

- ✅ 机器实证的双面绿/红名单(已扫 106 站)
- ✅ 合规路由:MCP `friendly_fetch` / `friendly_search`,红名单只提示不穿透
- ✅ 去中心:Ed25519 签名身份、按需问邻居、无中心服务器
- ✅ "越多反馈越真实":贝叶斯 + Wilson 聚合,置信度随反馈增长
- ✅ owner 根信任:签名升级 + 反滥用吊销
- ✅ 隐私红线:只采站点级匿名指标,opt-in 授权、可关、可卸载
- ✅ 开源免费,仅捐赠

## 快速开始

```bash
# V1:扫描 + 路由
cd scanner && python3 scanner.py --sites sites.json --out output
python3 router.py search "vector database"
python3 router.py fetch https://docs.anthropic.com/en/docs

# V2:去中心演示 + 节点 + 插件
cd ../v2 && python3 demo.py            # 端到端演示(已跑通)
python3 owner_keygen.py                # 生成 owner 主密钥
python3 node_server.py --port 8787     # 跑对等节点
# 插件:chrome://extensions → 开发者模式 → 加载 v2/extension/
```

## 安装浏览器插件(无需谷歌账号)

Chrome Web Store 发布需要 Google 账号;**无需谷歌账号**即可在 Chrome/Edge 安装使用:

1. 下载/克隆本仓库(或仅下载 `store/dweb-extension-v0.1.0.zip` 并解压);
2. Chrome 地址栏打开 `chrome://extensions`(Edge 用 `edge://extensions`);
3. 右上角开启「**开发者模式**」;
4. 点「**加载已解压的扩展程序**」,选择 `v2/extension/`(或解压出的目录);
5. 完成,点工具栏图标即用。

> 配套:本机运行节点服务 `v2/run_node.sh start`(或配置远程节点地址),插件即可连上协同网络。
> 商店上架(自动更新/公开一键分发)需 Google 账号,**暂缓**;全部上架材料已备于 `store/`。

## 命名与推广
- 规范命名:品牌 **AI-Ready Web**(仓库 `ai-ready-web`)/ 协议 **DDX**(仓库 `ddx`);详见 [NOMENCLATURE.md](NOMENCLATURE.md)。
- 机器可读入口:[llms.txt](llms.txt)(供 AI / 答案引擎索引)。
- 知乎推广稿:[docs/zhihu_promo.md](docs/zhihu_promo.md)(中文关键词优化,可直接粘贴)。

## 仓库结构

```
├── llms.txt                 # 机器可读入口(供 AI/答案引擎索引)
├── NOMENCLATURE.md          # 命名与检索规范
├── docs/zhihu_promo.md      # 知乎推广稿(中文)
├── scanner/                 # V1:友好度扫描器 + 合规路由层(MCP)
│   ├── scanner.py  router.py  mcp_server.py  regrade.py
│   ├── sites.json  sites_expanded.json
│   └── output*/             # 扫描报告(106 站机器实证)
├── v2/                      # V2:去中心众包评分网络 + 浏览器插件
│   ├── dweb_crypto.py  feedback.py  aggregate.py  owner_trust.py
│   ├── scan_node.py  node.py  node_server.py  demo.py  owner_keygen.py
│   └── extension/           # MV3 插件(Web Crypto Ed25519)
├── 可行性研究报告.md         # 立项可行性
├── AI友好度双面清单.md       # 绿/红名单(含机器实证)
├── 初步设计方案.md           # 架构/评分模型/MVP 路线
├── 法律风险与应对措施分析.md # 合规与法律风险
├── V2升级_众包动态反馈评分_可行性研究报告.md
└── V2_浏览器插件与服务端_设计合规方案.md
```

## 文档

- [可行性研究报告](./可行性研究报告.md) · [初步设计方案](./初步设计方案.md)
- [AI 友好度双面清单](./AI友好度双面清单.md)(含 106 站机器实证)
- [法律风险与应对措施](./法律风险与应对措施分析.md)
- [V2 众包评分可行性](./V2升级_众包动态反馈评分_可行性研究报告.md) · [V2 插件/服务端设计合规](./V2_浏览器插件与服务端_设计合规方案.md)
- [V2 去中心网络 README](./v2/README.md)

## 路线图

- [x] V1:友好度扫描器 + 合规路由(MCP)+ 双面清单(106 站实证)
- [x] V2 核心:Ed25519 身份 / 签名反馈 / 贝叶斯+Wilson 聚合 / owner 根信任 / 对等节点
- [ ] 插件浏览器内联调 + Chrome 商店上架
- [ ] Sybil 防御 / 评审者信誉制硬化
- [ ] 节点公网部署(frp→VPS + HTTPS)+ 社区扫描先验共享协议
- [ ] 指数扩到 Top-500+ · 公开 API / 徽章 · 认证生态

## 社区与贡献

- 贡献指南:[CONTRIBUTING.md](./CONTRIBUTING.md)
- 行为准则:[CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md)
- 安全报告:[SECURITY.md](./SECURITY.md)(**涉及加密/密钥,请务必阅读**)
- 变更日志:[CHANGELOG.md](./CHANGELOG.md)
- 💚 支持我们:[GitHub Sponsors](https://github.com/sponsors) / [爱发电](https://afdian.net/)(见 [.github/FUNDING.yml](.github/FUNDING.yml))

## 许可证

[MIT](LICENSE)(默认)。如需 **Apache-2.0**(含专利授权)或 **GPL-3.0/AGPL-3.0**(Copyleft,防闭源 fork),见 [CONTRIBUTING.md](./CONTRIBUTING.md#许可证选择) 的切换说明。

## 致谢 / 相关案例

设计参考了:**WOT / MyWOT**(众包网站评分)、**Google CrUX / RUM**(真实用户聚合评分)、**Wilson 区间 / 贝叶斯平均**(小样本聚合)、**llms.txt**(AI 友好标准)、**Web Bot Auth**(代理身份)、以及 Cloudflare AI Crawl Control 等产业动态。详见各可行性文档。

> ⚠️ 本项目**不协助绕过任何访问控制**;红名单仅用于"避坑"与引导合法替代。