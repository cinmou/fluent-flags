"use strict";
const api = globalThis.browser || globalThis.chrome;
let hostname = "";
async function init() {
  const settings = { enabled: true, disabledHosts: [], inputFlags: true, replaceImages: false, ...await api.storage.local.get() };
  const [tab] = await api.tabs.query({ active: true, currentWindow: true });
  try { const url = new URL(tab.url); if (/^https?:$/.test(url.protocol)) hostname = url.hostname; } catch { }
  document.getElementById("hostname").textContent = hostname || "当前页面不支持扩展";
  const site = document.getElementById("site");
  site.checked = !settings.disabledHosts.includes(hostname);
  site.disabled = !hostname;
  for (const key of ["enabled", "inputFlags", "replaceImages"]) {
    const control = document.getElementById(key);
    control.checked = settings[key];
    control.addEventListener("change", async () => {
      try { await api.storage.local.set({ [key]: control.checked }); document.getElementById("status").textContent = "已应用到打开的网页"; }
      catch (error) { document.getElementById("status").textContent = error.message; }
    });
  }
  site.addEventListener("change", async () => {
    try {
      const { disabledHosts = [] } = await api.storage.local.get("disabledHosts");
      const hosts = new Set(disabledHosts);
      if (site.checked) hosts.delete(hostname); else hosts.add(hostname);
      await api.storage.local.set({ disabledHosts: [...hosts] });
      document.getElementById("status").textContent = "已更新此网站的设置";
    } catch (error) { document.getElementById("status").textContent = error.message; }
  });
}
init().catch(error => { document.getElementById("status").textContent = error.message; });
