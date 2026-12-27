// Both clients call this factory once per top-level document.
function flagRenderer(flags, loadFont) {
  const mark = "data-fluentflags";
  const advance = 2812 / 2048;
  const blocked = 'script,style,noscript,textarea,input,select,pre,code,kbd,samp,svg,math,canvas,title,[contenteditable],[role="textbox"],[data-fluentflags]';
  const emoji = '.emoji,.twemoji,[data-emoji],[role="img"]';
  const fields = 'textarea,input:not([type]),input[type="text"],input[type="search"]';
  const images = 'img.emoji,img.twemoji,img[data-emoji]';
  const sequences = /\p{Regional_Indicator}{2}|🏴[\u{e0061}-\u{e007a}]{5}\u{e007f}/gu;
  const originals = new WeakMap();
  const owned = new WeakSet();
  let stop, previous, revision = 0;

  return async function update(options = {}) {
    if (previous && ["enabled", "images", "inputs", "flat"].every(k => !!previous[k] === !!options[k])) return;
    previous = options;
    const ticket = ++revision;
    options = { ...options };
    stop?.();
    stop = null;
    if (!options.enabled || !document.body || document.designMode === "on") return;

    const bytes = await loadFont();
    const featureSettings = options.flat ? '"ss01" 1' : '"ss01" 0';
    const faces = [new FontFace("FluentFlagsSite", bytes, {featureSettings})];
    if (options.inputs) faces.push(new FontFace("FluentFlagsInputs", bytes, { featureSettings, unicodeRange: "U+1F1E6-1F1FF" }));
    await Promise.all(faces.map(face => face.load()));
    if (ticket !== revision) return;
    faces.forEach(face => document.fonts.add(face));

    const supported = new Set(flags);
    const skip = options.images ? blocked : blocked + "," + emoji;
    function wrap(value) {
      const span = document.createElement("span");
      owned.add(span);
      span.setAttribute(mark, "text");
      span.style.cssText = 'font-family:FluentFlagsSite!important;font-weight:400;font-style:normal;letter-spacing:normal;vertical-align:baseline;line-height:inherit';
      span.style.setProperty("font-feature-settings", featureSettings, "important");
      span.textContent = value;
      return span;
    }

    function text(node) {
      const s = node.data;
      if (!/[\u{1f1e6}-\u{1f1ff}🏴]/u.test(s) || node.parentElement?.closest(skip)) return;
      let end = 0;
      const parts = [];
      for (const {0: value, index} of s.matchAll(sequences)) {
        if (!supported.has(value) || s[index - 1] === "\u200d" || /[\u200d\ufe0e]/.test(s[index + value.length])) continue;
        if (index > end) parts.push(s.slice(end, index));
        parts.push(wrap(value));
        end = index + value.length;
      }
      if (end) {
        if (end < s.length) parts.push(s.slice(end));
        node.replaceWith(...parts);
      }
    }

    function image(img) {
      const value = img.alt.trim();
      if (!supported.has(value) || img.closest(blocked)) return;
      const {width, height} = img.getBoundingClientRect();
      if (!width || !height) return;
      const span = wrap(value);
      span.setAttribute(mark, "image");
      Object.assign(span.style, {display:"inline-block", width:width+"px", height:height+"px",
        fontSize:Math.min(height, width / advance)+"px", lineHeight:height+"px",
        textAlign:"center", verticalAlign:getComputedStyle(img).verticalAlign});
      originals.set(span, img);
      img.replaceWith(span);
    }

    function field(el) {
      if (!el.matches?.(fields) || el.parentElement?.closest(blocked)) return;
      const pairs = el.value.match(/\p{Regional_Indicator}{2}|\p{Regional_Indicator}/gu);
      if (!pairs || !pairs.every(value => supported.has(value))) return reset(el);
      if (originals.has(el)) return;
      originals.set(el, [el.style.fontFamily, el.style.getPropertyPriority("font-family")]);
      el.style.setProperty("font-family", "FluentFlagsInputs," + getComputedStyle(el).fontFamily, "important");
    }
    function reset(el) {
      if (!originals.has(el)) return;
      if (el.style.fontFamily.startsWith("FluentFlagsInputs")) el.style.setProperty("font-family", ...originals.get(el));
      originals.delete(el);
    }
    const onInput = event => field(event.target);
    const extra = [options.images && images, options.inputs && fields].filter(Boolean).join(",");
    function visit(el) {
      if (el.localName === "img") image(el);
      else field(el);
    }

    function scan(root) {
      if (!root.isConnected || root.getRootNode() !== document) return;
      if (root.nodeType === 3) return text(root);
      if (root.nodeType !== 1) return;
      if (extra && root.matches(extra)) visit(root);
      if (root.closest(blocked)) return;
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      let node = walker.nextNode();
      while (node) {
        const current = node;
        node = walker.nextNode();
        text(current);
      }
      if (extra) root.querySelectorAll(extra).forEach(visit);
    }

    const observer = new MutationObserver(records => {
      observer.disconnect();
      try {
        const roots = new Set();
        for (const r of records) {
          const el = r.type === "characterData" ? r.target.parentElement : r.target;
          // A page may reuse our span. Preserve any new child nodes it inserted.
          if (owned.has(el) && !supported.has(el.textContent)) {
            const children = [...el.childNodes];
            el.replaceWith(...children);
            for (const child of children) roots.add(child);
          } else if (r.type === "characterData") roots.add(r.target);
          else for (const child of r.addedNodes) roots.add(child);
        }
        for (const root of roots) scan(root);
      } finally { observe(); }
    });
    const observe = () => observer.observe(document.body, {subtree:true, childList:true, characterData:true});
    stop = () => {
      observer.disconnect();
      document.removeEventListener("input", onInput, true);
      document.querySelectorAll("[data-fluentflags]").forEach(el => {
        if (!owned.has(el)) return;
        if (originals.has(el)) el.replaceWith(originals.get(el));
        else el.replaceWith(...el.childNodes);
      });
      if (options.inputs) document.querySelectorAll("input,textarea").forEach(reset);
      faces.forEach(face => document.fonts.delete(face));
    };
    try {
      scan(document.body);
      if (options.inputs) document.addEventListener("input", onInput, true);
      observe();
    } catch (error) {
      stop();
      throw error;
    }
  };
}
