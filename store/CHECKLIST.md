# 上架前检查清单 Chrome Web Store Checklist

> ⚠️ **当前状态:仅准备材料,未提交。等用户审核批准后才执行提交。**

## 一、材料就绪(已完成)
- [x] 扩展源码 `v2/extension/`(MV3,manifest 合法,图标齐全)
- [x] 打包 zip:`store/dweb-extension-v0.1.0.zip`
- [x] 列表文案:`store/STORE_LISTING.md`
- [x] 隐私政策:`store/PRIVACY_POLICY.md`(需托管为公开 URL)
- [x] 权限说明:`store/PERMISSION_JUSTIFICATIONS.md`
- [x] 截图(占位):`store/screenshots/`(1280×800;建议后续做更精美的宣传图)
- [x] 本地真机 E2E 验证通过(加载/身份/采集/签名提交/popup)

## 二、提交前待办(需用户确认/操作)
- [ ] **权限最小化**:移除未使用的 `scripting`(见 PERMISSION_JUSTIFICATIONS)
- [ ] **托管隐私政策**:把 PRIVACY_POLICY.md 发布为公开 URL(GitHub Pages / raw 链接)
- [ ] **截图优化**:做 1–3 张精美宣传截图(1280×800 或 640×400)+ 可选 promo tile
- [ ] **Chrome Web Store 开发者账号**:注册(一次性 $5)
- [ ] **支持邮箱/URL**:填写
- [ ] 数据使用披露表单:按 STORE_LISTING 的"数据使用披露"填写
- [ ] 提交审核 → 等待 Google 审核通过

## 三、提交命令(批准后由用户/我执行)
```
# 1) 移除 scripting 后重新打包
cd v2 && zip -r ../store/dweb-extension-v0.1.1.zip extension -x "*.DS_Store"
# 2) 开发者后台 upload zip,填 listing,提交审核
```

## 四、风险/备注
- 个人电脑自托管 .crx 会被 Chrome 拦截(见设计文档),**公网分发必须走商店**;
- 审核可能质疑 `<all_urls>`(核心功能必需)与匿名指标采集;准备好按"数据最小化+合规优先"解释;
- 上架后如需自动更新,商店托管更新(无需自托管 updates.xml)。