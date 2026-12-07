# dweb · AI 友好度去中心网络(MVP v0.1)

> 把 V1/V2 的"机器扫描指数"升级为**去中心、开源、免费、仅捐赠**的众包动态评分网络:
> 像加密货币一样,每个安装节点持一把 **Ed25519 密钥**(身份即密钥,信任即验签);
> 激活时填**动态表单+评分**并签名;评分用**贝叶斯+Wilson 加权平均**融合
> "社区签名扫描先验(机器锚点)+ 社区反馈";**按需问邻居节点**,**无中心服务器**;
> 只保留一把**隐藏的 owner 私钥**管升级与反滥用。

---

## 一、你的 6 点要求 → 落地

| 要求 | 实现 | 代码 |
|---|---|---|
| 每下载1个都有协同机制,像加密货币 | 每次激活生成 Ed25519 身份;反馈/扫描/升级全签名;节点对等协同 | `dweb_crypto.py` `extension/crypto.js` |
| 激活时表单+评分加权平均 | 动态表单+评分 → 签名 → 贝叶斯+Wilson 融合机器先验 | `feedback.py` `aggregate.py` `extension/popup.*` |
| 去掉中心服务器 | 节点对等;按需问邻居;签名扫描先验社区共享 | `node.py` `node_server.py` `scan_node.py` |
| 只留隐藏 owner 后台(升级+防破解) | owner 主私钥签发升级/反滥用;插件内置公钥验签;端点隐蔽、仅你可用 | `owner_trust.py` `owner_keygen.py` `extension/background.js` |
| 完全开源、免费 | 全代码开源,无付费功能 | 本目录 |
| 只保留捐赠 | 插件内捐赠入口(爱发电等),自愿、与功能解耦 | `extension/popup.html` |

---

## 二、目录结构
```
v2/
├── dweb_crypto.py     # Ed25519 身份/签名/验签(规范化 JSON 跨端一致)
├── feedback.py        # 签名反馈记录(激活表单+评分)
├── aggregate.py       # 贝叶斯+Wilson 加权聚合("越多反馈越真实")
├── owner_trust.py     # owner 根信任:签发升级/反滥用
├── scan_node.py       # 社区扫描节点:跑 V1 扫描→签名(机器锚点)
├── node.py            # 对等节点:本地索引+按需问邻居+本地聚合
├── node_server.py     # 节点 HTTP 服务(供邻居查询/收反馈)
├── owner_keygen.py    # 生成 owner 主密钥对
├── demo.py            # 端到端演示(已跑通)
└── extension/         # MV3 浏览器插件(瘦客户端)
    ├── manifest.json  crypto.js  background.js  content.js  popup.html  popup.js
```

---

## 三、快速开始

### 1) 看端到端演示(已验证跑通)
```bash
cd v2 && python3 demo.py
```
输出展示:owner 签名升级/防篡改 → 社区扫描签名 → 3 节点激活签名反馈 →
问邻居聚合 → 置信度随反馈增长 → owner 吊销刷分节点。

### 2) 生成你的 owner 主密钥(根信任)
```bash
python3 owner_keygen.py            # 生成 owner_key.json(权限600)
# 把打印的"公钥"填入 extension/background.js 的 OWNER_PUB
# 私钥离线/硬件保管,泄露即失守
```

### 3) 跑一个对等节点
```bash
python3 node_server.py --port 8787      # 对外服务可经 frp→VPS 暴露(需 HTTPS)
```

### 4) 加载浏览器插件(开发者模式)
```
chrome://extensions → 开发者模式 → 加载已解压的扩展程序 → 选 v2/extension/
```
> 插件用 **Web Crypto Ed25519**(需 Chrome ≥113),零依赖、体积极小(<50KB)。

### 5) 社区扫描节点(机器锚点)
```python
import dweb_crypto as C, scan_node
scan_node.scan_and_sign(C.gen_identity(), "llmstxt.org")   # 跑 V1 扫描并签名
```

---

## 四、关键设计

- **机器锚点防刷分**:社区反馈与 V1 签名扫描**交叉验证**;众包说"友好"但机器测到拦截 → 可疑降权。去中心不解决信任,信任来自**机器锚点 + 签名身份 + owner 根信任**。
- **越多越真实**:`confidence = 社区发言量 /(社区发言量 + 先验权重)`;反馈少回落先验,反馈多社区主导。Wilson 下界防"3 个全五星"压过"3000 个 4.8 星"。
- **owner 根信任**:只有你持主私钥;插件只信你签名的升级/反滥用。"隐藏"=端点隐蔽+仅你可用;机制开源(透明),安全靠私钥。
- **隐私红线**:只采**站点级匿名指标**(域名+耗时+评分),不采页面内容/完整历史/身份;opt-in 授权、可关、可卸载。
- **瘦客户端**:聚合/防操纵/索引在节点侧;插件被破解也无利可图。

---

## 五、已验证 vs 待完善

**已跑通(本机实测)**:Ed25519 身份/签名/验签、签名反馈、贝叶斯+Wilson 聚合、
owner 签名升级+防篡改、owner 反滥用吊销、社区扫描签名、节点 HTTP 服务(查询/收反馈)、
插件 JS/manifest 语法。

**待完善(生产化)**:
- 插件浏览器内联调(Web Crypto Ed25519 实机验证)、Chrome 商店上架(公网分发权威更新在商店);
- 邻居发现/反操纵(Sybil 防御、信誉制、异常检测)硬化;
- 节点公网可达性(frp→VPS + HTTPS + 监控)、扫描先验的社区共享协议;
- 捐赠入口接入真实爱发电/支付宝页;
- 跨端规范化 JSON 的边界用例对齐(emoji/大数)。

---

## 六、分发与合规提醒(详见《V2_浏览器插件与服务端_设计合规方案》)
- **Chrome 公网用户**:自托管更新被 Windows 拦截 → 公网分发走 **Chrome 商店**(它管更新);
  本机节点做反馈/索引/升级咨询。**要服务端权威推更新 → 主投 Firefox 自分发 + Linux/企业**。
- **合规**:opt-in 授权 + 数据最小化 + 匿名聚合 + 隐私政策(PIPL/GDPR)。