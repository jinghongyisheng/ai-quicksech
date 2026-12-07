# Chrome Web Store 上架材料 · 列表文案

> ⚠️ 本目录仅为**准备材料**。提交上架需**用户审核后**手动执行(见 CHECKLIST.md)。

## 基本信息
- **名称**:`AI-Ready Web (dweb)`
- **短摘要**(≤132 字符):
  去中心 AI 友好度网络:评分网站对 AI 的友好度,签名反馈众包聚合,帮 AI 避开反爬源、优先走友好源。开源免费。
- **类别**:Tools / Productivity
- **语言**:简体中文(主)+ English
- **主页/支持**:GitHub 仓库 `jinghongyisheng/ai-ready-web`

## 完整描述(中文)
**AI-Ready Web (dweb)** 是一个去中心化的"AI 友好度"网络,帮助 AI 代理**顺畅、合规、低耗**地访问互联网。

- **双面指数**:对网站做 AI 友好度评分——绿名单(对 AI 友好:`llms.txt`、MCP、Web Bot Auth)与红名单(反 AI/高阻力:登录墙、验证码、付费墙)。AI 可据此**避开敌对源、不浪费算力硬闯**。
- **去中心众包评分**:像加密货币,每个安装持一对 Ed25519 密钥;激活时提交**签名的动态表单+评分**;用贝叶斯+Wilson 聚合"机器扫描先验 + 社区反馈"——**反馈越多越真实**。无中心服务器,节点间 gossip 协同。
- **合规优先**:绝不绕过任何访问控制;红名单只提示、不穿透。
- **隐私**:仅采集站点级匿名指标(域名+加载耗时)与自愿评分;opt-in、可关、可卸载;不含页面内容/浏览历史/身份信息。
- **开源免费,仅捐赠**。

## 完整描述(English, 供双语 listing)
AI-Ready Web (dweb) is a decentralized "AI-friendliness" network that helps AI agents access the web smoothly, compliantly and efficiently. It scores sites for AI-friendliness (green list: llms.txt / MCP / Web Bot Auth; red list: anti-AI walls), lets every install hold an Ed25519 key and submit signed ratings, and aggregates machine-scan priors with community feedback via Bayesian + Wilson methods. No central server; peers gossip. Compliance-first: never bypasses access controls. Privacy: site-level anonymous metrics + voluntary ratings only; opt-in, disableable. Open source, donation-only.

## 单一用途声明(Single Purpose)
本扩展的唯一目的:采集站点级匿名访问指标与用户自愿评分,以构建公开的"AI 友好度"指数,帮助 AI 合规地选择访问源。

## 数据使用披露(Data Use Disclosure)
- 收集:站点域名、页面加载耗时(匿名站点级)、用户自愿提交的评分/表单(Ed25519 假名签名)。
- 不收集:页面内容、完整 URL 历史、姓名/邮箱/位置等个人信息、浏览历史。
- 用途:仅用于计算公开 AI 友好度指数;不出售、不共享给第三方、不用于广告。
- 传输:本地缓存;可选提交到用户配置的去中心节点(站点级聚合)。