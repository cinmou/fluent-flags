const key = "site:" + location.hostname;
const zh = navigator.language.startsWith("zh");
const ids = {};
function command(id, label, action) {
  ids[id] = GM_registerMenuCommand(label, () => {
    action();
    refresh();
  }, {id: ids[id]});
}

function refresh() {
  const defaults = GM_getValue("defaults", {});
  const site = GM_getValue(key, {});
  for (const local of [false, true]) {
    const scope = local ? key : "defaults";
    const target = local ? site : defaults;
    const prefix = local ? (zh ? "本站" : "Site") : (zh ? "全局" : "Global");
    function toggle(name, cn, en) {
      const value = target[name] ?? defaults[name] ?? false;
      const on = name === "images" ? !value : value;
      const inherits = local && target[name] == null;
      const state = zh ? (on ? "开" : "关") : (on ? "ON" : "OFF");
      const suffix = inherits ? (zh ? "（跟随）" : " (auto)") : "";
      command(scope + name, `[${prefix} · ${state}] ${zh ? cn : en}${suffix}`, () => {
        GM_setValue(scope, {...target, [name]: !value});
      });
    }
    toggle("enabled", "旗帜替换", "Flags");
    toggle("images", "保留网站 Emoji", "Keep site emoji");
    toggle("inputs", "输入框旗帜", "Text fields");
  }
  command("reset", zh ? "本站全部跟随全局" : "Reset site to global", () => GM_setValue(key, {}));
  render({...defaults, ...site}).catch(console.warn);
}
for (const name of [key, "defaults"]) {
  GM_addValueChangeListener(name, (_, before, after, remote) => { if (remote) refresh(); });
}
refresh();
