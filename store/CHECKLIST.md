# 上架前检查清单 Chrome Web Store Checklist

> ⚠️ **当前状态:商店发布暂缓**——用户无 Google 账号,无法注册开发者/登录 dev console。
> 分发改走 **GitHub 下载 + 浏览器"加载已解压"**(无需谷歌账号,见 README「安装浏览器插件」)。
> 本目录材料保留;将来获得 Google 账号后可随时按本清单上架。

## 一、材料就绪(已完成)
- [x] 扩展源码 `v2/extension/`(MV3,manifest 合法,图标齐全)
- [x] 打包 zip:`store/dweb-extension-v0.1.0.zip`
- [x] 列表文案:`store/STORE_LISTING.md`
- [x] 隐私政策:`store/PRIVACY_POLICY.md`(需托管为公开 URL)
- [x] 权限说明:`store/PERMISSION_JUSTIFICATIONS.md`
- [x] 截图(占位):`store/screenshots/`(1280×800;建议后续做更精美的宣传图)
- [x] 本地真机 E2E 验证通过(加载/身份/采集/签名提交/popup)

## 二、提交前状态(2026-12-07 更新)
- [x] **权限最小化**:已移除 `scripting`(permissions = storage / activeTab / alarms)
- [x] **打包**:`store/dweb-extension-v0.1.0.zip`(9 文件,8.7KB,zip 内 manifest 校验一致)
- [x] **隐私政策公开 URL**:https://github.com/jinghongyisheng/ai-quicksech/blob/main/store/PRIVACY_POLICY.md
- [x] 列表文案 / 权限说明 / 截图(占位)就绪
- [ ] 截图优化(可选,非阻塞):更精美宣传图 1280×800
- [ ] **开发者账号**注册(一次性 $5)— 需用户
- [ ] **支持邮箱/URL** — 需用户
- [ ] **登录 dev console 上传+提交审核** — 需用户 Google 账号(我无法代登录)

## 三、上传提交步骤(用户执行,约 5 分钟)
1. 登录/注册开发者后台:https://chrome.google.com/webstore/devconsole(一次性 $5)
2. **Add new item** → 上传 `store/dweb-extension-v0.1.0.zip`
3. 填名称/短摘要/完整描述(复制 `STORE_LISTING.md`)、类别 Tools、语言 中文
4. Privacy policy URL 填上面公开链接;权限用途按 `PERMISSION_JUSTIFICATIONS.md` 逐条填
5. 上传截图 `store/screenshots/`
6. 数据使用披露:按 `STORE_LISTING.md`「数据使用披露」勾选
7. **Submit for review** → 等 Google 审核(通常数天)

> 可选自动化:若提供启用 Chrome Web Store API 的 Google OAuth client 凭证,我可改用上传 API 自动提交;否则按上面手动步骤。

## 四、风险/备注
- 个人电脑自托管 .crx 会被 Chrome 拦截(见设计文档),**公网分发必须走商店**;
- 审核可能质疑 `<all_urls>`(核心功能必需)与匿名指标采集;准备好按"数据最小化+合规优先"解释;
- 上架后如需自动更新,商店托管更新(无需自托管 updates.xml)。