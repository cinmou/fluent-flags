"use strict";
const api = globalThis.browser || globalThis.chrome;
const $ = id => document.getElementById(id);
const report = error => { document.querySelector("p").textContent = error.message; };

async function init() {
  const [tab] = await api.tabs.query({active: true, currentWindow: true});
  const host = await api.tabs.sendMessage(tab.id, "hostname").catch(() => null);
  const key = "site:" + host;
  const data = await api.storage.local.get([key, "defaults"]);
  const defaults = data.defaults || {};
  const site = data[key] || {};
  let local = !!host;
  $("site").disabled = !host;
  $("global").disabled = false;
  if (host) $("site").textContent = "本站 · " + host;

  function draw() {
    const current = local ? site : defaults;
    $("site").setAttribute("aria-pressed", local);
    $("global").setAttribute("aria-pressed", !local);
    const main = document.querySelector("main");
    main.replaceChildren();
    for (const [name, label] of Object.entries({enabled:"旗帜替换", images:"保留网站 Emoji", inputs:"输入框旗帜"})) {
      const row = document.createElement("section");
      row.textContent = label;
      const group = document.createElement("div");
      group.className = "choices";
      group.setAttribute("role", "group");
      group.setAttribute("aria-label", label);
      const inverse = name === "images";
      const inherited = !!defaults[name] !== inverse;
      const follow = current[name] == null ? "跟随 · " + (inherited ? "开" : "关") : "跟随全局";
      const selected = local && current[name] == null ? "auto" : !!current[name] !== inverse ? "on" : "off";
      const choices = local ? ["auto","on","off"] : ["on","off"];
      for (const mode of choices) {
        const button = document.createElement("button");
        button.id = name + "-" + mode;
        button.textContent = {auto: follow, on: "开", off: "关"}[mode];
        button.setAttribute("aria-pressed", selected === mode);
        button.onclick = () => {
          if (selected === mode) return;
          if (mode === "auto") delete current[name];
          else current[name] = (mode === "on") !== inverse;
          api.storage.local.set({[local ? key : "defaults"]: {...current}}).catch(report);
          draw();
          $(button.id).focus({preventScroll:true});
        };
        group.append(button);
      }
      row.append(group);
      main.append(row);
    }
  }
  $("site").onclick = () => { local = true; draw(); };
  $("global").onclick = () => { local = false; draw(); };
  draw();
}
init().catch(report);
