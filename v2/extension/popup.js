/* 弹窗:激活动态表单(条件逻辑)+ 评分 + 签名提交 + 捐赠 + 采集开关。
   反馈结构 node_pub/rep/ts/nonce 与 Python feedback.create_feedback 一致,跨端验签互通。 */
const $ = (s) => document.querySelector(s);
let site = null, rating = 0, step = 0;

function safeHost(u) { try { return new URL(u).hostname; } catch (e) { return null; } }

async function init() {
  $("#ver").textContent = "v" + chrome.runtime.getManifest().version;
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  site = tab && tab.url ? safeHost(tab.url) : null;
  const st = await chrome.storage.local.get(["collectEnabled", "activated", "identity"]);
  $("#collect").checked = st.collectEnabled !== false;
  await renderStatus();
  step = st.activated ? 1 : 0;   // 已激活→直接体验+评分;未激活→先授权
  showStep();
  renderStars();
}

async function renderStatus() {
  if (!site) { $("#status").textContent = "无法读取当前站点"; return; }
  $("#status").textContent = "站点:" + site;
  try {
    const resp = await chrome.runtime.sendMessage({ type: "score", site });
    if (resp && resp.ok && resp.rec) {
      const n = (resp.rec.feedbacks || []).length;
      const sc = resp.rec.scan;
      $("#score").innerHTML =
        `社区反馈 <b>${n}</b> 条` +
        (sc && sc.payload ? ` · 机器先验 ${sc.payload.score_total ?? "?"}` : "") +
        ` · <a href="#" id="more">问邻居详情</a>`;
    }
  } catch (e) { $("#score").innerHTML = '<span class="muted">邻居暂不可达(离线容错)</span>'; }
}

function showStep() {
  [0, 1, 2].forEach(i => $("#s" + i).classList.toggle("on", i === step));
  $("#next").style.display = step < 2 ? "inline-block" : "none";
  $("#submit").style.display = step === 2 ? "inline-block" : "none";
}

function renderStars() {
  $("#stars").innerHTML = Array.from({ length: 5 },
    (_, i) => `<span data-v="${i + 1}" class="${i < rating ? "on" : ""}">★</span>`).join("");
}

$("#next").onclick = async () => {
  if (step === 0 && !$("#consent").checked) { $("#formmsg").textContent = "请先勾选授权"; return; }
  if (step === 0) await chrome.storage.local.set({ activated: true, consent: true });
  step = Math.min(2, step + 1); showStep();
};

$("#stars").addEventListener("click", (e) => {
  const v = e.target && e.target.dataset && e.target.dataset.v;
  if (!v) return;
  rating = +v; renderStars();
});

$("#submit").onclick = async () => {
  if (!rating) { $("#formmsg").textContent = "请评分"; return; }
  const st = await chrome.storage.local.get("identity");
  const payload = {
    site,
    rating: rating * 20,                                  // 1–5 → 0–100
    form: { friendly: $("#q_friendly").value, friction: $("#q_friction").value },
    node_pub: st.identity.pub,
    rep: 1.0,
    ts: Math.floor(Date.now() / 1000),
    nonce: Math.random().toString(36).slice(2),
  };
  const resp = await chrome.runtime.sendMessage({ type: "submit_feedback", payload });
  $("#formmsg").textContent = (resp && resp.ok) ? "已签名提交 ✓" : "提交失败(节点不可达?)";
};

$("#collect").onchange = async () =>
  chrome.storage.local.set({ collectEnabled: $("#collect").checked });

init();