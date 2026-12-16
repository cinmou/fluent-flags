"use strict";
const api = globalThis.browser || globalThis.chrome;
api.runtime.onInstalled.addListener(async () => {
  const current = await api.storage.local.get();
  const defaults = { enabled: true, disabledHosts: [], replaceImages: false, inputFlags: true };
  const missing = Object.fromEntries(Object.entries(defaults).filter(([key]) => !(key in current)));
  if (Object.keys(missing).length) await api.storage.local.set(missing);
});
