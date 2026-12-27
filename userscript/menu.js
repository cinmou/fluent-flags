const key = "site:" + location.hostname;
const zh = navigator.language.startsWith("zh");
const ids = {};

function command(id, label, save) {
  ids[id] = GM_registerMenuCommand(label, () => {
    save();
    refresh();
  }, {id: ids[id]});
}

function refresh() {
  const defaults = {enabled: true, images: false, inputs: false, ...GM_getValue("defaults", {})};
  const site = GM_getValue(key, {});

  function toggle(name, cn, en) {
    const on = name === "images" ? !defaults.images : defaults[name];
    command(name, (on ? "✅ " : "❌ ") + (zh ? cn : en), () => {
      GM_setValue("defaults", {...defaults, [name]: !defaults[name]});
    });
  }
  toggle("enabled", "全局启用", "Enable globally");
  const style = defaults.flat ? (zh ? "扁平" : "Flat") : "3D";
  command("style", (zh ? "🎨 旗帜风格 · " : "🎨 Flag style · ") + style,
    () => GM_setValue("defaults", {...defaults, flat: !defaults.flat}));
  toggle("images", "保留网站 Emoji", "Keep site emoji");
  toggle("inputs", "输入框旗帜", "Flags in text fields");

  const mode = site.enabled == null ? 0 : site.enabled ? 1 : 2;
  const labels = zh ? ["🌐 本站跟随全局", "✅ 本站强制开启", "❌ 本站强制关闭"]
                    : ["🌐 Site: follow global", "✅ Site: always on", "❌ Site: always off"];
  command("site", labels[mode], () => GM_setValue(key, [{enabled:true}, {enabled:false}, {}][mode]));
  render({...defaults, enabled: site.enabled ?? defaults.enabled}).catch(console.warn);
}

for (const name of [key, "defaults"]) {
  GM_addValueChangeListener(name, (_, before, after, remote) => { if (remote) refresh(); });
}
refresh();
