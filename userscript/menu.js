  const hostKey = "disabled:" + location.hostname;
  function preferences() {
    return {
      enabled: !GM_getValue(hostKey, false),
      inputFlags: GM_getValue("inputFlags", true),
      replaceImages: GM_getValue("replaceImages", false)
    };
  }

  if (window === window.top) {
    const zh = navigator.language.startsWith("zh");
    function toggle(key, fallback, label) {
      GM_registerMenuCommand(label, () => {
        GM_setValue(key, !GM_getValue(key, fallback));
        update();
      });
    }
    toggle(hostKey, false, zh ? "启用 / 停用本站旗帜" : "Toggle flags on this host");
    toggle("inputFlags", true, zh ? "切换输入框旗帜（全局）" : "Toggle input flags (global)");
    toggle("replaceImages", false, zh ? "切换 Emoji 图片替换（全局）" : "Toggle emoji images (global)");
  }
  update();
})();