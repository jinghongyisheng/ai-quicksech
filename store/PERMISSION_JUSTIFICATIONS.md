# 权限用途说明 Permission Justifications

供 Chrome Web Store 审核填写,并用于最小化权限。

| 权限 | 用途 | 是否必需 |
|---|---|---|
| `storage` | 本地保存 Ed25519 身份公钥、采集开关、指标缓存 | ✅ 必需 |
| `alarms` | 定时批量上传匿名指标、检查 owner 签名升级 | ✅ 必需 |
| `host_permissions: <all_urls>` | 内容脚本在用户访问的任意站点测量加载耗时(核心功能) | ✅ 必需(功能核心) |
| `activeTab` | popup 读取当前标签站点以显示/提交评分 | ✅ 必需 |
| `scripting` | **当前未使用** → 建议提交前移除(减少审核质疑) | ❌ 可移除 |

## 最小化建议(提交前)
- 移除未使用的 `scripting`;
- 保留 `storage`/`alarms`/`activeTab`/`<all_urls>`;
- 在审核表单中按上表逐条填写用途。

## 数据最小化声明
仅站点级匿名指标 + 自愿评分;不采页面内容/历史/身份。详见 PRIVACY_POLICY.md。