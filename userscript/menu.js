const key = "site:" + location.hostname;
const options = GM_getValue(key, {});
const zh = navigator.language.startsWith("zh");
const update = () => render(options).catch(console.warn);
const ids = {};
function toggle(name, english, chinese, inverse = false) {
  const label = (Boolean(options[name]) !== inverse ? "✓ " : "○ ") + (zh ? chinese : english);
  ids[name] = GM_registerMenuCommand(label, () => {
    options[name] = !options[name];
    GM_setValue(key, options);
    update();
    menu();
  }, {id:ids[name]});
}
function menu() {
  toggle("enabled", "Enable on this site", "在本站启用");
  toggle("images", "Keep site emoji", "保留网站自带的 Emoji", true);
  toggle("inputs", "Style text fields", "处理文本框中的旗帜");
}
menu();
update();
