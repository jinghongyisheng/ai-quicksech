/* 内容脚本:采集"真实访问网速"(Performance API),匿名站点级。
   run_at=document_idle 时页面已加载,直接取导航时序(稍等稳定),不依赖 load 事件。
   隐私红线:只上报 站点域名 + 加载耗时;不传页面内容/完整 URL/身份。 */
(() => {
  const site = location.hostname;
  chrome.storage.local.get(["collectEnabled"], (r) => {
    if (r.collectEnabled === false) return;   // 用户已关
    setTimeout(() => {
      try {
        const nav = performance.getEntriesByType("navigation")[0];
        const load_ms = nav ? Math.round(nav.duration) : null;
        chrome.runtime.sendMessage({ type: "metrics", site, load_ms });
      } catch (e) { /* ignore */ }
    }, 300);
  });
})();