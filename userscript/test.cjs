const assert = require('node:assert/strict');
const fs = require('node:fs');
const { chromium, firefox } = require('playwright');
const flags = Object.values(require('../mapping.json')).map(f => f.sequence);
const script = fs.readFileSync(__dirname + '/FluentFlags.user.js', 'utf8');
assert(script.startsWith(fs.readFileSync(__dirname + '/FluentFlags.meta.js', 'utf8')));
assert.deepEqual(Buffer.from(script.match(/atob\("([^"]+)"/)[1], 'base64'),
  fs.readFileSync(__dirname + '/../dist/browser-extensions/FluentFlags.woff2'));

for (const [key, size] of [['icon', 32], ['icon64', 64]]) {
  const data = script.split('\n').find(line => line.startsWith('// @' + key + ' ')).split('base64,')[1];
  for (const browser of ['chrome', 'firefox']) {
    assert.deepEqual(Buffer.from(data, 'base64'), fs.readFileSync(
      __dirname + '/../dist/browser-extensions/fluentflags-' + browser + '/icons/' + size + '.png'));
  }
}

async function check(engine) {
  const browser = await engine.launch();
  try {
    const page = await browser.newPage({locale:'zh-CN'});
    page.on('console', msg => console.log(msg.text()));
    page.on('pageerror', err => console.error(err));
    page.setDefaultTimeout(6000);
    await page.setContent('<p>ABC 中文 😀 ' + flags.join(' ') +
      '</p><input type="search"><code>🇬🇧</code><img class="emoji" alt="🇬🇧">');
    await page.evaluate(() => {
      const values = new Map();
      const listeners = {};
      window.GM_addValueChangeListener = (key, fn) => { listeners[key] = fn; };
      window.remote = (key, value) => {
        values.set(key, value);
        listeners[key](key, null, value, true);
      };
      window.menu = {};
      window.labels = {};
      window.GM_getValue = (key, fallback) => values.get(key) ?? fallback;
      window.GM_setValue = (key, value) => values.set(key, value);
      window.GM_registerMenuCommand = (label, callback, {id}) => {
        id ??= ['enabled','style','images','inputs','site'][Object.keys(menu).length];
        menu[id] = callback;
        labels[id] = label;
        return id;
      };
    });
    await page.addScriptTag({content: script});
    assert.deepEqual(await page.evaluate(() => Object.values(labels)), [
      '✅ 全局启用', '🎨 旗帜风格 · 3D', '✅ 保留网站 Emoji', '❌ 输入框旗帜', '🌐 本站跟随全局'
    ]);
    await page.waitForSelector('p span');
    assert.deepEqual(await page.locator('p span').allTextContents(), flags);
    assert.equal(await page.locator('p').textContent(), 'ABC 中文 😀 ' + flags.join(' '));
    assert.equal(await page.locator('code span').count(), 0);
    assert(await page.evaluate(() => [...document.fonts].some(f => f.family === 'FluentFlagsSite' && f.status === 'loaded')));
    await page.locator('input').fill('🇬🇧');
    assert.equal(await page.locator('input').evaluate(e => e.style.fontFamily), '');
    await page.evaluate(() => menu.inputs());
    await page.waitForFunction(() => document.querySelector('input').style.fontFamily.includes('FluentFlags'));
    await page.locator('input').fill('ordinary');
    assert.equal(await page.locator('input').evaluate(e => e.style.fontFamily), '');
    await page.locator('input').fill('🇨🇳');
    assert.match(await page.locator('input').evaluate(e => e.style.fontFamily), /FluentFlags/);
    // Compare actual pixels, including the text-field font and a tag sequence.
    const sample = page.locator('#sample');
    const field = page.locator('input');
    await page.evaluate(() => {
      const row = document.createElement('div');
      row.id = 'sample';
      row.style.cssText = 'font:64px/1.4 Arial;width:640px;background:white';
      row.textContent = '🇨🇳🇩🇪🇺🇸🇫🇷🇰🇷🇯🇵🏴󠁧󠁢󠁷󠁬󠁳󠁿';
      document.body.prepend(row);
      document.querySelector('input').style.fontSize = '48px';
      document.activeElement.blur();
    });
    await page.waitForSelector('#sample span');
    const clay = await sample.screenshot();
    const originalBox = await sample.boundingBox();
    const originalField = await field.screenshot();
    await page.evaluate(() => menu.style());
    await page.waitForSelector('#sample span');
    assert.equal(await page.evaluate(() => labels.style), '🎨 旗帜风格 · 扁平');
    assert.deepEqual(await page.locator('p span').allTextContents(), flags);
    const flat = await sample.screenshot();
    assert.deepEqual(await sample.boundingBox(), originalBox);
    assert(!flat.equals(clay), 'Expected a visible style change');
    const out = __dirname + '/../browser-extension/test-results/';
    fs.mkdirSync(out, {recursive:true});
    fs.writeFileSync(out + engine.name() + '-flat.png', flat);
    fs.writeFileSync(out + engine.name() + '-3d.png', clay);
    assert(!originalField.equals(await field.screenshot()), 'Expected input to follow the style');
    await page.evaluate(() => menu.style());
    await page.waitForSelector('#sample span');
    assert(clay.equals(await sample.screenshot()), 'Original style must be restored');
    await sample.evaluate(el => el.remove());
    await page.evaluate(() => document.body.append('🇫🇷'));
    await page.waitForSelector('body > span');
    await page.evaluate(() => menu.inputs());
    await page.waitForFunction(() => !document.querySelector('input').style.fontFamily);
    await page.locator('img').evaluate(e => {e.width = e.height = 24;});
    await page.evaluate(() => menu.images());
    await page.waitForSelector('[data-fluentflags=image]');
    assert.equal(await page.evaluate(() => labels.images), '❌ 保留网站 Emoji');
    await page.evaluate(() => menu.enabled());
    await page.waitForFunction(() => !document.querySelector('span') && document.querySelector('img'));
    assert.equal(await page.evaluate(() => document.fonts.size), 0);
    await page.evaluate(() => menu.site());
    await page.waitForSelector('p span');
    assert.equal(await page.evaluate(() => labels.site), '✅ 本站强制开启');
    await page.evaluate(() => { menu.site(); menu.enabled(); });
    assert.equal(await page.evaluate(() => labels.site), '❌ 本站强制关闭');
    assert.equal(await page.locator('span').count(), 0);
    await page.evaluate(() => menu.site());
    await page.waitForSelector('p span');
    assert.equal(await page.evaluate(() => labels.site), '🌐 本站跟随全局');
    await page.evaluate(() => remote('defaults', {enabled:false}));
    assert.equal(await page.locator('span').count(), 0);
    await page.evaluate(() => remote('site:' + location.hostname, {enabled:true, inputs:true, images:true}));
    await page.waitForSelector('p span');
    assert.equal(await page.locator('input').evaluate(e => e.style.fontFamily), '');
    assert.equal(await page.locator('img').count(), 1);
    assert.equal(await page.evaluate(() => Object.keys(menu).length), 5);
    console.log(engine.name(), flags.length, 'passed');
  } finally { await browser.close(); }
}
check(chromium).then(() => check(firefox)).catch(e => { console.error(e); process.exitCode = 1; });