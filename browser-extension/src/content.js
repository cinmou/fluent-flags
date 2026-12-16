/* FluentFlags: replace supported Unicode flag sequences, not ordinary text. */
(() => {
  "use strict";
  const api = globalThis.browser || globalThis.chrome;
  const MARK = "data-fluentflags";
  const FAMILY = "FluentFlags WebExtension";
  const INPUT_FAMILY = "FluentFlags Regional Indicators";
  const BLOCKED = "script,style,noscript,textarea,input,select,option,pre,code,kbd,samp,svg,math,canvas,title,[contenteditable]:not([contenteditable='false']),[data-fluentflags]";
  const imageOriginals = new WeakMap();
  const editorOriginals = new Map();
  let settings = { enabled: true, disabledHosts: [], replaceImages: false, inputFlags: true };
  let faces = [];
  let observer;
  let pending = new Set();
  let scheduled = false;
  let active = false;
  const pattern = new RegExp(globalThis.FLUENT_FLAGS.map(([sequence]) =>
    sequence.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")
  ).sort((a, b) => b.length - a.length).join("|"), "gu");
  const supported = new Set(globalThis.FLUENT_FLAGS.map(([sequence]) => sequence));

  function makeFlag(sequence, originalImage) {
    const span = document.createElement("span");
    span.setAttribute(MARK, originalImage ? "image" : "text");
    span.textContent = sequence;
    const styles = {
      "font-family": `"${FAMILY}"`, "font-style": "normal", "font-weight": "normal",
      "font-feature-settings": '"ccmp" 1', "font-variant-ligatures": "normal",
      "font-synthesis": "none", "letter-spacing": "normal", "text-transform": "none"
    };
    for (const [key, value] of Object.entries(styles)) span.style.setProperty(key, value, "important");
    if (originalImage) {
      imageOriginals.set(span, originalImage);
      const rect = originalImage.getBoundingClientRect();
      span.style.fontSize = `${rect.height || parseFloat(getComputedStyle(originalImage).fontSize) || 16}px`;
      span.title = originalImage.title || originalImage.alt;
    }
    return span;
  }

  function replaceText(node) {
    const parent = node.parentElement;
    if (!parent || parent.closest(BLOCKED) || parent.isContentEditable) return;
    const text = node.nodeValue;
    pattern.lastIndex = 0;
    const matches = [...text.matchAll(pattern)];
    if (!matches.length) return;
    const fragment = document.createDocumentFragment();
    let end = 0;
    for (const match of matches) {
      fragment.append(document.createTextNode(text.slice(end, match.index)), makeFlag(match[0]));
      end = match.index + match[0].length;
    }
    fragment.append(document.createTextNode(text.slice(end)));
    node.replaceWith(fragment);
  }

  function replaceImage(image) {
    if (!settings.replaceImages || image.closest(`[${MARK}]`)) return;
    const sequence = (image.getAttribute("alt") || "").trim();
    // Only explicit emoji images; never guess from a country name or file name.
    if (!supported.has(sequence) || !image.matches("img.emoji,img.twemoji,img[data-emoji]")) return;
    image.replaceWith(makeFlag(sequence, image));
  }

  function styleEditor(element) {
    if (!settings.inputFlags || editorOriginals.has(element)) return;
    if (!(element.matches('textarea,input:not([type]),input[type="text"],input[type="search"],input[type="url"],input[type="email"],[contenteditable="true"],[contenteditable=""]'))) return;
    editorOriginals.set(element, {
      value: element.style.getPropertyValue("font-family"),
      priority: element.style.getPropertyPriority("font-family")
    });
    // This face covers regional indicators ONLY, so typing ordinary text/digits
    // and other emoji retains the original font. No wrapping inside editors.
    const original = getComputedStyle(element).fontFamily;
    element.style.setProperty("font-family", `"${INPUT_FAMILY}", ${original}`, "important");
  }

  function scan(root) {
    if (!root.isConnected) return;
    if (root.nodeType === Node.TEXT_NODE) { replaceText(root); return; }
    if (![Node.ELEMENT_NODE, Node.DOCUMENT_NODE].includes(root.nodeType)) return;
    if (root.nodeType === Node.ELEMENT_NODE && root.closest(BLOCKED) && !root.matches('input,textarea,[contenteditable]')) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        const parent = node.parentElement;
        return parent && !parent.closest(BLOCKED) && !parent.isContentEditable
          ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    const texts = [];
    while (walker.nextNode()) texts.push(walker.currentNode);
    for (const node of texts) replaceText(node);
    if (root.matches?.("img")) replaceImage(root);
    root.querySelectorAll?.("img.emoji,img.twemoji,img[data-emoji]").forEach(replaceImage);
    styleEditorIfEligible(root);
    root.querySelectorAll?.('input,textarea,[contenteditable="true"],[contenteditable=""]').forEach(styleEditor);
  }
  function styleEditorIfEligible(root) { if (root.nodeType === Node.ELEMENT_NODE) styleEditor(root); }

  function observe() {
    observer.observe(document.documentElement, { childList: true, characterData: true, subtree: true });
  }
  function flush() {
    scheduled = false;
    if (!active) { pending.clear(); return; }
    observer.disconnect();
    try {
      const roots = [...pending]; pending.clear();
      for (const root of roots) scan(root);
      for (const node of editorOriginals.keys()) if (!node.isConnected) editorOriginals.delete(node);
    } finally { if (active) observe(); }
  }
  function queue(root) {
    pending.add(root);
    if (!scheduled) { scheduled = true; setTimeout(flush, 30); }
  }

  function restore() {
    observer?.disconnect();
    pending.clear();
    document.querySelectorAll(`[${MARK}]`).forEach(span => {
      const original = imageOriginals.get(span);
      const parent = span.parentNode;
      span.replaceWith(original || document.createTextNode(span.textContent));
      parent?.normalize();
    });
    for (const [element, original] of editorOriginals) {
      if (original.value) element.style.setProperty("font-family", original.value, original.priority);
      else element.style.removeProperty("font-family");
    }
    editorOriginals.clear();
  }

  async function start() {
    const saved = await api.storage.local.get(["enabled", "disabledHosts", "replaceImages", "inputFlags"]);
    settings = { ...settings, ...saved };
    const enabled = settings.enabled && !settings.disabledHosts.includes(location.hostname);
    active = false; restore();
    if (!enabled) return;
    if (!faces.length) {
      const response = await fetch(api.runtime.getURL("fonts/FluentFlags.woff2"));
      if (!response.ok) throw new Error(`Font load failed: ${response.status}`);
      const bytes = await response.arrayBuffer();
      const descriptors = { featureSettings: '"ccmp" 1' };
      faces = [
        new FontFace(FAMILY, bytes, descriptors),
        new FontFace(INPUT_FAMILY, bytes, { ...descriptors, unicodeRange: "U+1F1E6-1F1FF" })
      ];
      await Promise.all(faces.map(face => face.load()));
      faces.forEach(face => document.fonts.add(face));
    }
    active = true;
    observer = new MutationObserver(records => {
      for (const record of records) {
        const wrapper = (record.target.nodeType === Node.ELEMENT_NODE ? record.target : record.target.parentElement)?.closest(`[${MARK}]`);
        if (wrapper && !supported.has(wrapper.textContent)) {
          const parent = wrapper.parentNode;
          wrapper.replaceWith(document.createTextNode(wrapper.textContent));
          queue(parent);
          continue;
        }
        if (record.type === "characterData") {
          // A framework may reuse a wrapped span for a different text value.
          if (!wrapper) queue(record.target);
        } else for (const node of record.addedNodes) queue(node);
      }
    });
    scan(document.body || document.documentElement);
    observe();
  }
  let updateChain = Promise.resolve();
  function update() { updateChain = updateChain.then(start).catch(error => console.warn("FluentFlags:", error)); }
  api.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && ["enabled", "disabledHosts", "replaceImages", "inputFlags"].some(key => key in changes)) update();
  });
  update();
})();
