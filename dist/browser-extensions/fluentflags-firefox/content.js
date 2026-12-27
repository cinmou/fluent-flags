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
  const update = options => render(options).catch(console.warn);
  api.storage.local.get(key).then(data => update(data[key]));
  api.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && changes[key]) update(changes[key].newValue);
  });
})();
