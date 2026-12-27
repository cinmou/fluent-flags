"use strict";
const api = globalThis.browser || globalThis.chrome;
const byId = id => document.getElementById(id);
const enabled = byId("enabled"), preserve = byId("preserve"), inputs = byId("inputs");
const report = error => { byId("status").textContent = error.message; };

async function init() {
  const [tab] = await api.tabs.query({active:true, currentWindow:true});
  const host = await api.tabs.sendMessage(tab.id, "hostname").catch(() => null);
  if (!host) {
    byId("hostname").textContent = "请刷新页面或检查网站权限";
    return;
  }
  const key = "site:" + host;
  const options = (await api.storage.local.get(key))[key] || {};
  byId("hostname").textContent = host;
  enabled.disabled = false;
  enabled.checked = !!options.enabled;
  preserve.checked = !options.images;
  inputs.checked = !!options.inputs;
  function sync() {
    inputs.disabled = preserve.disabled = !enabled.checked;
    for (const control of [enabled, preserve, inputs]) {
      control.nextElementSibling.textContent = control.checked ? "已开启" : "已关闭";
    }
    byId("status").textContent = enabled.checked ? "更改仅对本站生效。" : "使用网站默认显示。其余两项在开启本站替换后生效。";
  }
  sync();
  document.addEventListener("change", () => {
    sync();
    api.storage.local.set({[key]: {enabled:enabled.checked, images:!preserve.checked, inputs:inputs.checked}}).catch(report);
  });
}
init().catch(report);
