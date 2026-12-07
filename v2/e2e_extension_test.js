/* dweb 插件端到端测试(Playwright + 真实 Chromium 加载 MV3 插件)— 健壮版
 * 关键设计:用稳定的 popup 扩展页做存储读取/签名(避开 MV3 service worker idle 终止导致的 evaluate 挂起);
 * 每步加超时;轮询等待身份生成与网速指标。
 * 前置:node_server.py@8787;测试页@8899;需 playwright + 显示(xvfb-run)。
 * 运行:xvfb-run -a node e2e_extension_test.js
 */
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

const EXT = path.resolve(__dirname, "extension");
const USER_DATA = fs.mkdtempSync("/tmp/dweb-ext-");
const NODE = "http://127.0.0.1:8787";
const TEST_PAGE = "http://127.0.0.1:8899/";
const SHOT = "/tmp/dweb-shots";
fs.mkdirSync(SHOT, { recursive: true });

const results = [];
const log = (k, v) => { results.push({ [k]: v }); console.log(`  ${k} = ${JSON.stringify(v)}`); };
const to = (p, ms, label) => Promise.race([
  p, new Promise((_, rj) => setTimeout(() => rj(new Error("timeout:" + label)), ms)),
]);
const getStorage = (page, key) => page.evaluate(
  (k) => new Promise((r) => chrome.storage.local.get(k, (x) => r(x[k]))), key);

(async () => {
  const ctx = await chromium.launchPersistentContext(USER_DATA, {
    headless: false,
    args: [`--disable-extensions-except=${EXT}`, `--load-extension=${EXT}`,
      "--no-first-run", "--no-default-browser-check", "--no-sandbox",
      "--disable-session-crashed-bubble"],
  });

  // 1) 扩展加载 + ID(SW 启动时存活,取一次即可)
  let sw = ctx.serviceWorkers()[0] || await ctx.waitForEvent("serviceworker", { timeout: 20000 });
  const extId = sw.url().split("//")[1].split("/")[0];
  log("1_extension_loaded", true);
  log("1_extension_id", extId);

  // 打开 popup 扩展页(稳定上下文:有 chrome.storage + DWebCrypto + 安全上下文)
  const pop = await ctx.newPage();
  await to(pop.goto(`chrome-extension://${extId}/popup.html`, { waitUntil: "domcontentloaded" }), 15000, "popup.goto");
  await pop.waitForTimeout(800);

  // 2) 身份生成(onInstalled 异步)→ 轮询
  let identity = null;
  for (let i = 0; i < 25 && !identity; i++) {
    identity = await getStorage(pop, "identity");
    if (!identity) await pop.waitForTimeout(400);
  }
  log("2_identity_generated", !!(identity && identity.pub && identity.priv));
  log("2_identity_pub_prefix", identity ? identity.pub.slice(0, 16) : null);

  // 3) 内容脚本采网速:导航测试页 → 轮询 storage.metrics
  const page = await ctx.newPage();
  await to(page.goto(TEST_PAGE, { waitUntil: "domcontentloaded" }), 15000, "page.goto");
  let metrics = null;
  for (let i = 0; i < 20 && !(metrics && metrics.length); i++) {
    await page.waitForTimeout(400);
    metrics = await getStorage(pop, "metrics");
  }
  log("3_content_metrics_captured", !!(metrics && metrics.length));
  log("3_metrics_sample", metrics && metrics[0] ? metrics[0] : null);

  // 4) 签名反馈提交到节点(popup 页用 DWebCrypto 签 + fetch 节点)
  const submit = await to(pop.evaluate(async (node) => {
    const id = await new Promise((r) => chrome.storage.local.get("identity", (x) => r(x.identity)));
    const payload = {
      site: "e2e-test-site.example", rating: 84,
      form: { friendly: "友好", friction: "无" },
      node_pub: id.pub, rep: 1.0, ts: Math.floor(Date.now() / 1000), nonce: "e2e1",
    };
    const sig = await DWebCrypto.sign(id, payload);
    const resp = await fetch(node + "/feedback", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ payload, sig }),
    });
    return { status: resp.status, body: await resp.json() };
  }, NODE), 15000, "submit");
  log("4_feedback_http_status", submit.status);
  log("4_feedback_accepted_by_node", submit.body && submit.body.accepted);
  const siteRec = await (await fetch(NODE + "/site/e2e-test-site.example")).json();
  log("4b_node_stored_feedbacks", siteRec.feedbacks ? siteRec.feedbacks.length : 0);

  // 5) popup UI 走通:授权→体验→评分→提交
  try { await pop.screenshot({ path: `${SHOT}/popup_1_initial.png` }); } catch (e) { console.log("  shot_skip:", e.message); }
  await pop.check("#consent");
  await pop.click("#next");
  await pop.selectOption("#q_friendly", "友好");
  await pop.selectOption("#q_friction", "无");
  await pop.click("#next");
  await pop.waitForTimeout(200);
  await pop.click('#stars span[data-v="4"]');
  try { await pop.screenshot({ path: `${SHOT}/popup_2_form.png` }); } catch (e) { console.log("  shot_skip:", e.message); }
  await pop.click("#submit");
  await pop.waitForTimeout(1200);
  log("5_popup_submit_msg", ((await pop.textContent("#formmsg")) || "").trim());
  try { await pop.screenshot({ path: `${SHOT}/popup_3_submitted.png` }); } catch (e) { console.log("  shot_skip:", e.message); }

  await ctx.close();
  fs.writeFileSync("/tmp/dweb_e2e_results.json", JSON.stringify(results, null, 2));
  console.log("\n✅ E2E 完成;截图 " + SHOT + ";结果 /tmp/dweb_e2e_results.json");
})().catch((e) => { console.error("❌ FATAL", e); process.exit(1); });