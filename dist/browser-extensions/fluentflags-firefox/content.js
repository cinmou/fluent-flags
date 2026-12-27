(() => {
  const api = globalThis.browser || globalThis.chrome;
  api.runtime.onMessage.addListener((message, sender, respond) => {
    if (message === "hostname") respond(location.hostname);
  });
  const key = "site:" + location.hostname;
  const render = flagRenderer(globalThis.FLUENT_FLAGS, async () => {
    const response = await fetch(api.runtime.getURL("fonts/FluentFlags.woff2"));
    if (!response.ok) throw Error("Font unavailable");
    return response.arrayBuffer();
  });
  async function update() {
    const data = await api.storage.local.get([key, "defaults"]);
    await render({...data.defaults, ...data[key]});
  }
  api.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && (changes[key] || changes.defaults)) update().catch(console.warn);
  });
  update().catch(console.warn);
})();
