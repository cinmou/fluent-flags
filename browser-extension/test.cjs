/* Engine-level integration checks. Run after browser-extension/build.py. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const { chromium, firefox } = require('playwright');
const root = path.resolve(__dirname, '..');
const dist = path.join(root, 'dist/browser-extensions');
const results = path.join(__dirname, 'test-results');
fs.mkdirSync(results, { recursive: true });
const mapping = JSON.parse(fs.readFileSync(path.join(root, 'mapping.json'), 'utf8'));
const flags = Object.values(mapping).map(entry => entry.sequence);
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
body{font-family:Arial,sans-serif;margin:24px;line-height:1.8}h1{font-size:22px}
#flags{font-size:28px;max-width:1000px}#mixed{font-family:Georgia,serif;font-size:24px}
input,textarea{font:18px Arial}code,pre{font-family:monospace}
</style></head><body><h1>FluentFlags integration fixture</h1>
<p id="mixed">正文 ABC 123 😀 🏴‍☠️ 🇨🇳 🇨🇭 🇳🇵</p><div id="flags">${flags.join(' ')}</div>
<input id="search" type="search" value="search 🇯🇵 123 😀"><textarea id="textarea">typing 🇫🇷</textarea>
<input id="password" type="password" value="do-not-touch"><div id="editor" contenteditable="true">editing 🇬🇧</div>
<span class="emoji">🇫🇷</span><pre id="code">code 🇨🇳</pre><div id="dynamic"></div>
<img id="emojiImage" class="emoji" alt="🇨🇳" width="24" height="24" src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==">
<img id="normalImage" alt="A country flag image" width="24" height="24" src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==">
</body></html>`;
const server = http.createServer((req, res) => {
  if (req.url === '/font.woff2') { res.setHeader('Content-Type', 'font/woff2'); res.end(fs.readFileSync(path.join(dist, 'FluentFlags.woff2'))); }
  else { res.setHeader('Content-Type', 'text/html; charset=utf-8'); res.end(html); }
});

async function engineTest(engine, url) {
  const browser = await engine.launch({ headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1200, height: 900 } });
    page.setDefaultTimeout(6000);
    page.on('pageerror', console.error);
    await page.goto(url);
    const original = await page.locator('#mixed').evaluate(e => ({ text: e.textContent, font: getComputedStyle(e).fontFamily }));
    await page.evaluate(() => {
      const state = {enabled:true,inputFlags:true,replaceImages:true};
      const listeners = [];
      window.browser = {
        runtime: { onMessage: {addListener() {}}, getURL: () => location.origin + '/font.woff2' },
        storage: { local: { get: async () => ({ ...state }) }, onChanged: { addListener: f => listeners.push(f) } }
      };
      window.setExtension = async patch => {
        const key = 'site:' + location.hostname;
        const update = {[key]: {...state[key], ...patch}};
        Object.assign(state, update);
        for (const listener of listeners) listener(Object.fromEntries(Object.entries(update).map(([k, v]) => [k, { newValue: v }])), 'local');
      };
      window.originalEmojiImage = document.querySelector('#emojiImage');
    });
    await page.addScriptTag({ path: path.join(dist, 'fluentflags-chrome/flag-data.js') });
    await page.addScriptTag({ path: path.join(__dirname, 'src/renderer.js') });
    await page.addScriptTag({ path: path.join(__dirname, 'src/content.js') });
    assert.equal(await page.locator('[data-fluentflags]').count(), 0);
    assert.equal(await page.evaluate(() => document.fonts.size), 0);
    await page.evaluate(() => window.setExtension({enabled:true}));
    await page.waitForFunction(count => document.querySelectorAll('#flags [data-fluentflags]').length === count, flags.length);
    assert.equal(await page.locator('#mixed').textContent(), original.text);
    assert.equal(await page.locator('#mixed').evaluate(e => getComputedStyle(e).fontFamily), original.font);
    assert.equal(await page.locator('#mixed [data-fluentflags]').count(), 3);
    await page.locator('#dynamic').evaluate(el => el.innerHTML = '<b role="img">🇨🇳</b><i>🇿🇿 🏴‍☠️ 🇨🇳︎</i>');
    await page.waitForTimeout(80);
    assert.equal(await page.locator('#dynamic [data-fluentflags]').count(), 0);
    assert.equal(await page.locator('#code [data-fluentflags]').count(), 0);
    assert.equal(await page.locator('#editor [data-fluentflags]').count(), 0);
    assert.equal(await page.locator('#search').inputValue(), 'search 🇯🇵 123 😀');
    assert.equal(await page.locator('#search').evaluate(e => e.style.fontFamily), '');
    assert.equal(await page.locator('.emoji [data-fluentflags]').count(), 0);
    await page.evaluate(() => window.setExtension({inputs:true}));
    await page.waitForFunction(() => document.querySelector('#search').style.fontFamily.includes('FluentFlags'));
    assert.match(await page.locator('#search').evaluate(e => getComputedStyle(e).fontFamily), /FluentFlagsInputs/);
    assert.doesNotMatch(await page.locator('#password').evaluate(e => getComputedStyle(e).fontFamily), /FluentFlags/);
    assert(await page.evaluate(() => document.fonts.check('28px "FluentFlagsSite"')));
    assert(await page.evaluate(() => {
      const canvas = document.createElement('canvas'); canvas.width = canvas.height = 96;
      const ctx = canvas.getContext('2d'); ctx.font = '72px "FluentFlagsSite"'; ctx.fillText('🇨🇳', 0, 74);
      const rgba = ctx.getImageData(0, 0, 96, 96).data;
      for (let i = 0; i < rgba.length; i += 4) if (rgba[i + 3] && rgba[i] !== rgba[i + 1]) return true;
      return false;
    }), 'COLR flag must render in color');
    await page.screenshot({ path: path.join(results, `${engine.name()}.png`), fullPage: true });
    await page.locator('#dynamic').evaluate(e => { e.textContent = 'later 🇺🇳'; });
    await page.waitForFunction(() => document.querySelector('#dynamic [data-fluentflags]'));
    await page.locator('#dynamic [data-fluentflags]').evaluate(e => { e.firstChild.nodeValue = 'ordinary replacement'; });
    await page.waitForFunction(() => !document.querySelector('#dynamic [data-fluentflags]'));
    assert.equal(await page.locator('#dynamic').textContent(), 'later ordinary replacement');
    await page.locator('#dynamic').evaluate(e => { e.textContent = 'new 🇳🇵'; });
    await page.waitForFunction(() => document.querySelector('#dynamic [data-fluentflags]'));
    await page.locator('#dynamic [data-fluentflags]').evaluate(e => { e.textContent = 'framework textContent update'; });
    await page.waitForFunction(() => !document.querySelector('#dynamic [data-fluentflags]'));
    assert.equal(await page.locator('#dynamic').textContent(), 'new framework textContent update');
    assert.equal(await page.locator('#emojiImage').count(), 1);
    await page.evaluate(() => window.setExtension({ images: true }));
    await page.waitForFunction(() => document.querySelector('[data-fluentflags="image"]'));
    assert.equal(await page.locator('#normalImage').count(), 1);
    await page.evaluate(() => window.setExtension({ enabled: false }));
    await page.waitForFunction(() => document.querySelectorAll('[data-fluentflags]').length === 0);
    assert.equal(await page.locator('#mixed').textContent(), original.text);
    assert(await page.evaluate(() => document.querySelector('#emojiImage') === window.originalEmojiImage));
    assert.doesNotMatch(await page.locator('#search').evaluate(e => getComputedStyle(e).fontFamily), /FluentFlags/);
    assert.equal(await page.evaluate(() => document.fonts.size), 0);
    await page.evaluate(() => window.setExtension({enabled:true, inputs:false}));
    await page.waitForFunction(() => document.querySelector('#flags [data-fluentflags]'));
    assert.doesNotMatch(await page.locator('#search').evaluate(e => getComputedStyle(e).fontFamily), /FluentFlags/);
    console.log(`PASS ${engine.name()}: 262 flags, color font, original text/input, dynamic content, image opt-in, restore, host exclusion`);
  } finally { await browser.close(); }
}

async function realChromeExtension(url) {
  const extension = path.join(dist, 'fluentflags-chrome');
  const context = await chromium.launchPersistentContext(path.join(results, 'chrome-profile'), {
    channel: 'chromium', headless: true,
    args: [`--disable-extensions-except=${extension}`, `--load-extension=${extension}`]
  });
  try {
    context.setDefaultTimeout(7000);
    const manager = await context.newPage();
    await manager.goto('chrome://extensions/');
    const id = await manager.locator('extensions-item').filter({hasText:'FluentFlags'}).getAttribute('id');
    const page = await context.newPage();
    page.setDefaultTimeout(6000);
    page.on('pageerror', console.error);
    const popup = await context.newPage();
    await popup.goto(`chrome-extension://${id}/popup.html`);
    await popup.evaluate(() => chrome.storage.local.clear());
    await page.goto(url);
    await page.bringToFront();
    await popup.reload();
    const click = id => popup.locator('#' + id).click();
    const selected = id => popup.waitForSelector('#' + id + '[aria-pressed=true]');
    await selected('enabled-auto');
    await selected('enabled-off');
    await selected('flat-auto');
    await selected('flat-off');
    await selected('images-on');
    const layout = () => popup.locator('.choices button').evaluateAll(buttons =>
      buttons.map(b => { const {x,y,width,height} = b.getBoundingClientRect(); return [x,y,width,height]; }));
    const originalLayout = await layout();
    assert.equal(await popup.locator('header').textContent(), 'FluentFlags');
    assert.equal(await page.locator('[data-fluentflags]').count(), 0);
    assert.equal(await popup.locator('header img').evaluate(img => img.naturalWidth), 256);
    await click('enabled-on');
    await page.waitForFunction(count => document.querySelectorAll('#flags [data-fluentflags]').length === count, flags.length);
    await selected('enabled-on');

    const other = await context.newPage();
    await other.goto(url.replace('127.0.0.1', 'localhost'));
    assert.equal(await other.locator('[data-fluentflags]').count(), 0);
    await click('global');
    await click('enabled-on');
    await other.waitForSelector('#flags [data-fluentflags]');
    await click('flat-on');
    await other.waitForFunction(() => [...document.fonts].some(f => f.family === 'FluentFlagsSite' && f.status === 'loaded' && f.featureSettings.includes('ss01') && !f.featureSettings.endsWith(' 0')));
    await click('images-off');
    await other.waitForSelector('[data-fluentflags=image]');
    await click('inputs-on');
    await other.waitForFunction(() => document.querySelector('#search').style.fontFamily.includes('FluentFlags'));
    await click('site');
    await click('enabled-auto');
    await selected('enabled-auto');
    for (const colorScheme of ['light','dark']) {
      await popup.emulateMedia({colorScheme});
      for (const scope of ['site','global']) {
        await click(scope);
        await popup.mouse.move(1, 1);
        for (const id of ['enabled-on','flat-on','images-off','inputs-on']) await selected(id);
        assert.equal(await popup.locator('section > button[aria-pressed=true]').count(), scope === 'site' ? 4 : 0);
        assert.deepEqual(await layout(), originalLayout);
        await popup.locator('body').screenshot({path:path.join(results,scope+'-'+colorScheme+'.png')});
      }
    }
    await click('site');
    await click('flat-off');
    await page.waitForFunction(() => [...document.fonts].some(f => f.family === 'FluentFlagsSite' && f.status === 'loaded' && f.featureSettings.endsWith(' 0')));
    await click('flat-auto');
    await page.waitForFunction(() => [...document.fonts].some(f => f.family === 'FluentFlagsSite' && f.status === 'loaded' && f.featureSettings.includes('ss01') && !f.featureSettings.endsWith(' 0')) && !!document.querySelector('#flags span'));
    await click('images-on');
    await page.waitForSelector('#emojiImage');
    await click('inputs-off');
    await page.waitForFunction(() => !document.querySelector('#search').style.fontFamily);
    await click('enabled-off');
    await page.waitForFunction(() => !document.querySelector('[data-fluentflags]'));
    await click('enabled-auto');
    await page.waitForSelector('#flags [data-fluentflags]');
    await click('global');
    await click('enabled-off');
    await other.waitForFunction(() => !document.querySelector('[data-fluentflags]'));
    await page.waitForFunction(() => !document.querySelector('[data-fluentflags]'));
    await other.close();
    console.log('PASS real unpacked Chrome extension: packaged font, content scripts, storage and popup toggle');
  } finally { await context.close(); }
}

(async () => {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const url = `http://127.0.0.1:${server.address().port}/`;
  try { await engineTest(chromium, url); await engineTest(firefox, url); await realChromeExtension(url); }
  finally { server.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
