// Both clients call this factory once per top-level document.
// The original Text node stays in its parent as the prefix of each run.
function flagRenderer(flags, loadFont) {
  const mark = "data-fluentflags";
  const flagCss = "all:unset!important;display:inline!important;font-family:FluentFlagsSite!important;font-feature-settings:normal!important;font-style:normal!important;font-weight:400!important;letter-spacing:normal!important";
  const blocked = 'script,style,noscript,textarea,input,select,pre,code,kbd,samp,svg,math,canvas,title,[contenteditable],[role="textbox"],[role="combobox"],[role="searchbox"],[data-fluentflags],.monaco-editor,.cm-editor,.CodeMirror,.ace_editor,.ProseMirror,[data-lexical-editor]';
  const emoji = '.emoji,.twemoji,[data-emoji],[role="img"]';
  const fields = 'textarea,input:not([type]),input[type="text"],input[type="search"]';
  const images = 'img.emoji,img.twemoji,img[data-emoji]';
  const sequences = /\p{Regional_Indicator}{2}|🏴[\u{e0061}-\u{e007a}]{5}\u{e007f}/gu;
  const inputPairs = /\p{Regional_Indicator}{1,2}/gu;
  let session, previous, bytes, supported;

  return async function update(options = {}) {
    if (session && options.enabled && !!previous.images === !!options.images && !!previous.inputs === !!options.inputs) {
      if (!!previous.flat !== !!options.flat) await session.style(!!options.flat);
      previous = options;
      return;
    }
    session?.stop();
    session = null;
    previous = options;
    if (options.enabled && document.body && document.designMode !== "on") {
      session = start(options);
    } else bytes = null;
  };

  function start(options) {
    supported ??= new Set(flags);
    const skip = options.images ? blocked : blocked + "," + emoji;
    const extra = [options.images && images, options.inputs && fields].filter(Boolean).join(",");
    const originals = new WeakMap(), runs = new WeakMap();
    const variants = [], pending = new Set();
    let flat = !!options.flat, active = true, data, faces = [], styleTicket = 0;

    // Font data is requested only after finding a usable flag. Recheck candidates
    // after the asynchronous load: the page may have edited or removed them.
    function available(node) {
      if (data) return true;
      if (!pending.size) {
        bytes ??= Promise.resolve().then(loadFont);
        bytes.then(async buffer => {
          if (!active) return;
          data = buffer;
          await style(flat);
          if (!active) return;
          flush(pending, observer.takeRecords());
          pending.clear();
        }).catch(error => {
          if (!active) return;
          stop();
          bytes = session = null;
          console.warn("FluentFlags", error);
        });
      }
      pending.add(node);
      return false;
    }

    // Changing a live FontFace descriptor does not reliably repaint. Swap
    // preloaded faces instead, reusing the same bytes and DOM nodes.
    async function style(next) {
      flat = next;
      const ticket = ++styleTicket;
      if (!data) return;
      const i = Number(flat);
      if (!variants[i]) {
        const featureSettings = '"ss01" ' + i;
        const fonts = [new FontFace("FluentFlagsSite", data, {featureSettings})];
        if (options.inputs) {
          fonts.push(new FontFace("FluentFlagsInputs", data, {featureSettings, unicodeRange: "U+1F1E6-1F1FF"}));
        }
        variants[i] = Promise.all(fonts.map(font => font.load())).then(() => fonts);
      }
      const loaded = await variants[i];
      if (!active || ticket !== styleTicket) return;
      for (const font of faces) document.fonts.delete(font);
      faces = loaded;
      for (const font of faces) document.fonts.add(font);
    }

    function wrap(value, type = "text", css = flagCss) {
      const span = document.createElement("span");
      span.setAttribute(mark, type);
      span.style.cssText = css;
      span.textContent = value;
      return span;
    }

    function text(node) {
      const existing = runs.get(node);
      if (existing) {
        if (node !== existing.node || node.data === existing.prefix) return;
        undo(existing, true);
      }
      const s = node.data;
      if (s.length < 4 || !s.includes("\uD83C") || node.parentElement?.closest(skip)) return;
      const parts = [];
      let end = 0, prefix;
      for (const {0: value, index} of s.matchAll(sequences)) {
        const next = s[index + value.length];
        if (!supported.has(value) || s[index - 1] === "\u200d" || next === "\u200d" || next === "\ufe0e") continue;
        if (!available(node)) return;
        if (!end) prefix = s.slice(0, index);
        else if (index > end) parts.push(document.createTextNode(s.slice(end, index)));
        parts.push(wrap(value));
        end = index + value.length;
      }
      if (!end) return;
      if (end < s.length) parts.push(document.createTextNode(s.slice(end)));
      const run = {node, prefix, parts};
      runs.set(node, run);
      for (const part of parts) runs.set(part, run);
      node.data = prefix;
      node.after(...parts);
    }

    // Never put old content back over a framework write. Only merge our own
    // adjacent fragments, leaving unrelated siblings and inserted elements alone.
    function undo(run, replaced = false, rescans) {
      const {node, prefix, parts} = run;
      if (!runs.delete(node)) return;
      const obsolete = replaced || node.data !== prefix;
      let join = true;
      let tail = "";
      for (const part of parts) {
        runs.delete(part);
        if (obsolete && !part.childElementCount) part.remove();
        else if (join && node.nextSibling === part && !part.childElementCount) {
          tail += part.textContent;
          part.remove();
        } else {
          join = false;
          if (part.nodeType === 1) {
            const children = [...part.childNodes];
            part.replaceWith(...children);
            if (rescans) for (const child of children) rescans.add(child);
          }
        }
      }
      if (tail) node.appendData(tail);
    }

    function readImage(img) {
      const value = img.alt.trim();
      if (!supported.has(value) || img.closest(blocked)) return null;
      const {width, height} = img.getBoundingClientRect();
      if (!width || !height || !available(img)) return null;
      return {img, value, width, height, verticalAlign: getComputedStyle(img).verticalAlign};
    }

    function writeImage({img, value, width, height, verticalAlign}) {
      const fontSize = Math.min(height, width * 2048 / 2812);
      const css = `${flagCss};display:inline-block!important;width:${width}px!important;height:${height}px!important;font-size:${fontSize}px!important;line-height:${height}px!important;text-align:center!important;vertical-align:${verticalAlign}!important`;
      const span = wrap(value, "image", css);
      originals.set(span, img);
      img.replaceWith(span);
    }

    function readField(el) {
      if (!el.matches?.(fields) || el.parentElement?.closest(blocked)) return null;
      const pairs = el.value.match(inputPairs);
      if (!pairs || !pairs.every(value => supported.has(value))) return {el, reset: true};
      if (originals.has(el) || !available(el)) return null;
      return {el, fontFamily: getComputedStyle(el).fontFamily};
    }

    function writeField(plan) {
      if (plan.reset) return reset(plan.el);
      const {el, fontFamily} = plan;
      originals.set(el, [el.style.fontFamily, el.style.getPropertyPriority("font-family")]);
      el.style.setProperty("font-family", "FluentFlagsInputs," + fontFamily, "important");
    }

    function reset(el) {
      if (!originals.has(el)) return;
      if (el.style.fontFamily.startsWith("FluentFlagsInputs")) el.style.setProperty("font-family", ...originals.get(el));
      originals.delete(el);
    }

    const onInput = event => {
      const plan = readField(event.target);
      if (plan) writeField(plan);
    };

    const walkerFilter = {
      acceptNode(node) {
        if (node.nodeType === 1) return node.matches(skip) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_SKIP;
        return NodeFilter.FILTER_ACCEPT;
      }
    };

    function applyBatch({images: imagePlans, fields: fieldPlans}) {
      for (const plan of imagePlans) writeImage(plan);
      for (const plan of fieldPlans) writeField(plan);
    }

    function scan(root, batch) {
      if (!root?.isConnected || root.getRootNode() !== document) return;
      if (root.nodeType === 3) return text(root);
      if (root.nodeType !== 1) return;
      const local = batch || {images: [], fields: []};
      const collect = el => {
        const plan = el.localName === "img" ? readImage(el) : readField(el);
        if (plan) (el.localName === "img" ? local.images : local.fields).push(plan);
      };
      if (extra && root.matches(extra)) collect(root);
      if (!root.closest(skip)) {
        const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, walkerFilter);
        let node = walker.nextNode();
        while (node) {
          const current = node;
          node = walker.nextNode();
          text(current);
        }
        if (extra) root.querySelectorAll(extra).forEach(collect);
      }
      if (!batch) applyBatch(local);
    }

    function flush(roots, records = []) {
      observer.disconnect();
      try {
        for (const r of records) {
          const el = r.target;
          const run = runs.get(el) || runs.get(el.parentNode);
          if (run && (r.type === "characterData" || el.nodeType === 1 && runs.has(el))) {
            undo(run, el === run.node, roots);
            roots.add(run.node);
          } else if (r.type === "characterData") roots.add(el);
          else {
            for (const child of r.removedNodes) {
              const old = runs.get(child);
              if (old && child === old.node) {
                // When the page moves the anchor, carry its text along.
                if (child.isConnected && child.data === old.prefix) {
                  child.appendData(old.parts.map(part => part.textContent).join(""));
                }
                undo(old, true, roots);
              }
            }
            for (const child of r.addedNodes) roots.add(child);
          }
        }
        const batch = {images: [], fields: []};
        for (const root of roots) {
          let parent = root?.parentNode;
          while (parent && !roots.has(parent)) parent = parent.parentNode;
          if (!parent) scan(root, batch);
        }
        applyBatch(batch);
      } finally { if (active) observe(); }
    }

    const observer = new MutationObserver(records => flush(new Set(), records));
    const observe = () => observer.observe(document.body, {subtree: true, childList: true, characterData: true});
    function stop() {
      active = false;
      observer.disconnect();
      pending.clear();
      document.removeEventListener("input", onInput, true);
      if (!faces.length) return;
      document.querySelectorAll("[data-fluentflags]").forEach(el => {
        if (runs.has(el)) undo(runs.get(el));
        else if (originals.has(el)) el.replaceWith(originals.get(el));
      });
      if (options.inputs) document.querySelectorAll("input,textarea").forEach(reset);
      for (const font of faces) document.fonts.delete(font);
    }

    scan(document.body);
    observe();
    if (options.inputs) document.addEventListener("input", onInput, true);
    return {style, stop};
  }
}
