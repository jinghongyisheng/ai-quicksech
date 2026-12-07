# Changelog

本项目所有重要变更都将记录于此。
格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/),版本遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [Unreleased]

## [0.1.0] - 2026-12-07 — MVP

### Added
- **V1 友好度扫描器** `scanner/scanner.py`:探测 AI 访问友好度 + 加速机制(M1–M5),
  流式截断采集、低频不绕过;评分模型(访问许可/可解析/结构化接口/身份友好)+ A–F 等级。
- **V1 合规路由层** `scanner/router.py` + `scanner/mcp_server.py`:MCP `friendly_fetch` /
  `friendly_search`,先查索引再抓,红名单只提示不穿透。
- **双面清单** `AI友好度双面清单.md`:绿/红名单 + 106 站机器实证 + 检测校准史。
- **V2 去中心众包评分核心** `v2/`:Ed25519 加密身份(`dweb_crypto.py`)、签名反馈
  (`feedback.py`)、贝叶斯+Wilson 加权聚合(`aggregate.py`)、owner 根信任(`owner_trust.py`)、
  社区扫描节点(`scan_node.py`)、对等节点(`node.py` / `node_server.py`)、端到端演示(`demo.py`)。
- **浏览器插件脚手架** `v2/extension/`:MV3 + Web Crypto Ed25519;激活动态表单+评分、
  捐赠入口、站点级匿名网速采集、owner 签名升级咨询。
- **文档**:可行性研究报告、初步设计方案、法律风险与应对、V2 升级可行性、V2 插件/服务端设计合规方案。

### Security / 合规
- **合规优先**:绝不绕过任何访问控制;红名单仅标记并引导合法替代。
- **隐私红线**:仅采站点级匿名指标(域名+耗时+评分),opt-in 授权、可关、可卸载。
- **密钥安全**:`.gitignore` 排除 `owner_key.json` / `node_identity.json` / `*.pem` 等私钥文件。

### Known / 待完善
- 插件浏览器内联调与 Chrome 商店上架;Sybil 防御硬化;节点公网部署(frp+HTTPS)。

[Unreleased]: https://github.com/your-user/ai-ready-web/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/your-user/ai-ready-web/releases/tag/v0.1.0