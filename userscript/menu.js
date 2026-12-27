const key = "site:" + location.hostname;
const options = GM_getValue(key, {});
const zh = navigator.language.startsWith("zh");
const update = () => render(options).catch(console.warn);
const ids = {};

function toggle(name, english, chinese, inverse = false) {
  const on = Boolean(options[name]) !== inverse;
  const label = zh ? `【${on ? "已开启" : "已关闭"}】${chinese}` : `[${on ? "ON" : "OFF"}] ${english}`;
  ids[name] = GM_registerMenuCommand(label, () => {
    options[name] = !options[name];
    GM_setValue(key, options);
    update();
    menu();
  }, {id: ids[name]});
}
function menu() {
  toggle("enabled", "FluentFlags on this site", "本站旗帜替换");
  toggle("images", "Keep site emoji", "保留网站自带的 Emoji", true);
  toggle("inputs", "Flags in text fields", "输入框旗帜");
}
menu();
update();
