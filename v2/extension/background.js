/* 后台 service worker:身份管理 / 签名反馈 / 按需问邻居(多节点)/ owner 升级咨询 / 指标上传。
   瘦客户端:有价值的聚合与防操纵都在节点/社区侧,插件只采集+签名+展示。 */
importScripts("crypto.js");

// ==== 配置(部署时替换)======
const DEFAULT_ENDPOINTS = ["http://127.0.0.1:8787"];  // 默认节点
// 多插件协同:可经 chrome.storage.local.nodeEndpoints 把不同插件实例指向不同对等节点
async function endpoints() {
  try {
    const { nodeEndpoints } = await chrome.storage.local.get("nodeEndpoints");
    if (Array.isArray(nodeEndpoints) && nodeEndpoints.length) return nodeEndpoints;
  } catch (e) {}
  return DEFAULT_ENDPOINTS;
}
const OWNER_PUB = "dee803047f401eca8dfe54ed3db6a981b8f81b391d0b4bb85a8df539d96bba78"; // owner 公钥:验升级签名

// 轻量"问邻居":依次尝试节点列表,返回第一个可用的
async function nodeFetch(path, opts) {
  let lastErr;
  const eps = await endpoints();
  for (const base of eps) {
    try { return await fetch(base + path, opts); } catch (e) { lastErr = e; }
  }
  throw lastErr || new Error("no node reachable");
}

// 首次安装/更新:生成 Ed25519 身份(像加密钱包),存本地
chrome.runtime.onInstalled.addListener(async () => {
  const { identity } = await chrome.storage.local.get("identity");
  if (!identity) {
    const id = await DWebCrypto.genIdentity();
    await chrome.storage.local.set({ identity: id, activated: false });
  }
  checkUpdate();
});

// owner 签名的升级咨询(Chrome 公网更新权威在商店;此处仅 advisory)
async function checkUpdate() {
  try {
    const r = await nodeFetch("/update.json");
    if (!r.ok) return;
    const msg = await r.json();
    const ok = await DWebCrypto.verify(OWNER_PUB, msg.payload, msg.sig);
    if (ok && msg.payload.version !== chrome.runtime.getManifest().version) {
      console.log("[dweb] Owner 已签名新版本:", msg.payload.version);
    }
  } catch (e) { /* 离线容错 */ }
}

// 匿名站点级网速指标:本地缓存,定时批量上传节点
async function flushMetrics() {
  try {
    const { metrics = [] } = await chrome.storage.local.get("metrics");
    if (!metrics.length) return;
    await nodeFetch("/metrics", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ metrics }),
    });
    await chrome.storage.local.set({ metrics: [] });
  } catch (e) { /* 离线容错 */ }
}

chrome.alarms.create("updateCheck", { periodInMinutes: 720 });
chrome.alarms.create("flushMetrics", { periodInMinutes: 5 });
chrome.alarms.onAlarm.addListener((a) => {
  if (a.name === "updateCheck") checkUpdate();
  if (a.name === "flushMetrics") flushMetrics();
});

// 消息:评分查询 / 反馈提交 / 网速指标
chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  (async () => {
    const { identity } = await chrome.storage.local.get("identity");
    try {
      if (msg.type === "score") {
        const r = await nodeFetch("/site/" + encodeURIComponent(msg.site));
        sendResponse({ ok: true, rec: await r.json() });
      } else if (msg.type === "submit_feedback") {
        const sig = await DWebCrypto.sign(identity, msg.payload);
        const r = await nodeFetch("/feedback", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ payload: msg.payload, sig }),
        });
        sendResponse({ ok: r.ok });
      } else if (msg.type === "metrics") {
        const { metrics = [] } = await chrome.storage.local.get("metrics");
        metrics.push({ site: msg.site, load_ms: msg.load_ms, ts: Date.now() });
        await chrome.storage.local.set({ metrics: metrics.slice(-500) });
        sendResponse({ ok: true });
      }
    } catch (e) { sendResponse({ ok: false, error: String(e) }); }
  })();
  return true; // 异步响应
});