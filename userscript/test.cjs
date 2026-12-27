const assert = require('node:assert/strict');
const fs = require('node:fs');
const { chromium, firefox } = require('playwright');
const flags = Object.values(require('../mapping.json')).map(f => f.sequence);
const script = fs.readFileSync(__dirname + '/FluentFlags.user.js', 'utf8');
assert(script.startsWith(fs.readFileSync(__dirname + '/FluentFlags.meta.js', 'utf8')));
assert.deepEqual(Buffer.from(script.match(/atob\("([^"]+)"/)[1], 'base64'),
  fs.readFileSync(__dirname + '/../dist/browser-extensions/FluentFlags.woff2'));

async function check(engine) {
  const browser = await engine.launch();
  try {
    const page = await browser.newPage();
    page.on('console', msg => console.log(msg.text()));
    page.on('pageerror', err => console.error(err));
    page.setDefaultTimeout(6000);
    await page.setContent('<p>ABC 中文 😀 ' + flags.join(' ') +
      '</p><input type="search"><code>🇬🇧</code><img class="emoji" alt="🇬🇧">');
    await page.evaluate(() => {
      const values = new Map([["inputFlags", true], ["replaceImages", true]]);
      window.menu = {};
      window.GM_getValue = (key, fallback) => values.get(key) ?? fallback;
      window.GM_setValue = (key, value) => values.set(key, value);
      window.GM_registerMenuCommand = (_, callback, {id}) => {
        id ??= ['enabled','images','inputs'][Object.keys(menu).length];
        menu[id] = callback;
        return id;
      };
    });
    await page.addScriptTag({content: script});
    assert.equal(await page.locator('span').count(), 0);
    assert.equal(await page.evaluate(() => document.fonts.size), 0);
    await page.evaluate(() => menu.enabled());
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
    await page.evaluate(() => document.body.append('🇫🇷'));
    await page.waitForSelector('body > span');
    await page.evaluate(() => menu.inputs());
    await page.waitForFunction(() => !document.querySelector('input').style.fontFamily);
    await page.locator('img').evaluate(e => {e.width = e.height = 24;});
    await page.evaluate(() => menu.images());
    await page.waitForSelector('[data-fluentflags=image]');
    await page.evaluate(() => menu.enabled());
    await page.waitForFunction(() => !document.querySelector('span') && document.querySelector('img') !== null);
    await page.evaluate(() => menu.enabled());
    await page.waitForSelector('p span');
    await page.evaluate(() => { menu.inputs(); menu.enabled(); });
    await page.waitForTimeout(100);
    assert.equal(await page.evaluate(() => document.fonts.size), 0);
    assert.equal(await page.locator('span').count(), 0);
    console.log(engine.name(), flags.length, 'passed');
  } finally { await browser.close(); }
}
check(chromium).then(() => check(firefox)).catch(e => { console.error(e); process.exitCode = 1; });