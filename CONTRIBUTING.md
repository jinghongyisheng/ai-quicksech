# 贡献指南 CONTRIBUTING

感谢你对 **AI-Ready Web (dweb)** 的关注!本项目开源、免费、仅捐赠,欢迎 Contributions。

参与即表示你同意遵守 [行为准则](./CODE_OF_CONDUCT.md)。

## ⚖️ 合规与伦理红线(贡献前必读)

本项目的第一原则是**合规优先**。提交贡献即承诺:

1. **绝不添加任何绕过访问控制的功能**——不破解验证码/Cloudflare 挑战/登录墙/付费墙/接口验签。
2. **红名单只标记、不穿透**;对反 AI 站点只引导合法替代(官方 API / 授权 / 绿名单源)。
3. **数据最小化与隐私**:只采站点级匿名指标;不得引入采集页面内容、完整浏览历史或身份信息的功能;保持 opt-in、可关、可卸载。
4. **尊重站点意愿与法律法规**(中国 PIPL/数据安全法、欧盟 GDPR 等)。

> 违反以上红线的 PR 不会被合并。详见 [法律风险与应对措施分析](./法律风险与应对措施分析.md)。

## 🛠️ 开发环境

```bash
# Python 3.10+(V1 扫描器 + V2 去中心核心)
python3 -m pip install requests        # V1 仅需 requests;V2 用标准库 cryptography

# 跑通演示与测试
cd v2 && python3 demo.py               # 去中心端到端演示
cd scanner && python3 scanner.py --only docs.anthropic.com --out /tmp/t   # 单站扫描

# 插件(Chrome ≥113,Web Crypto Ed25519)
# chrome://extensions → 开发者模式 → 加载已解压 → 选 v2/extension/
```

## 📐 代码规范

- **Python**:PEP 8;类型注解可选;保持模块单一职责。
- **JavaScript(插件)**:ES2022+;MV3 规范;`node --check` 通过;零/轻依赖(体积敏感)。
- **跨端一致性**:JS 与 Python 的规范化 JSON(`sortedStringify` vs `json.dumps(sort_keys=True)`)必须保持字节级一致,以保证签名跨端互验。
- 提交信息建议遵循 [Conventional Commits](https://www.conventionalcommits.org/zh-hans/)(`feat:` / `fix:` / `docs:` / `security:`)。

## 🔄 提交流程

1. Fork → 建分支(`feat/xxx` / `fix/xxx`)。
2. 改动 + 自测(`demo.py` / `node --check` / `scanner` 单站)。
3. 提 PR,关联 Issue;说明动机与影响。
4. 通过 review + CI 后合并。

## 🐛 报告问题 / 建议功能

用 [Issue 模板](.github/ISSUE_TEMPLATE/) 提交。**安全漏洞请勿公开**,见 [SECURITY.md](./SECURITY.md)。

## 📄 许可证选择

本仓库默认 **MIT**(最宽松、最大化采用)。若你希望调整,常见选项:

| 许可证 | 特点 | 适合 |
|---|---|---|
| **MIT**(当前默认) | 最宽松,可闭源二次开发 | 最大化传播/采用 |
| **Apache-2.0** | 同 MIT + **专利授权**(防专利诉讼) | 网络/协议/加密类项目 |
| **GPL-3.0** | Copyleft,衍生作必须开源 | 防止闭源 fork |
| **AGPL-3.0** | GPL + 网络使用即触发开源 | 服务端/SaaS 防闭源 |

切换方法:替换根目录 `LICENSE` 文件,并更新 `README.md`/`CHANGELOG.md` 中的许可证引用;或在 GitHub 仓库 **Settings → General → Your license** 重新选择。涉及专利/防闭源诉求时,**推荐 Apache-2.0 或 AGPL-3.0**。

## 💚 支持项目

本项目仅靠捐赠维持:[GitHub Sponsors](https://github.com/sponsors) · [爱发电](https://afdian.net/)。