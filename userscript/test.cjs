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
      const values = new Map();
      window.menu = [];
      window.GM_getValue = (key, fallback) => values.get(key) ?? fallback;
      window.GM_setValue = (key, value) => values.set(key, value);
      window.GM_registerMenuCommand = (_, callback) => menu.push(callback);
    });
    await page.addScriptTag({content: script});
    await page.waitForSelector('p span');
    assert.deepEqual(await page.locator('p span').allTextContents(), flags);
    assert.equal(await page.locator('p').textContent(), 'ABC 中文 😀 ' + flags.join(' '));
    assert.equal(await page.locator('code span').count(), 0);
    assert(await page.evaluate(() => [...document.fonts].some(f => f.family === 'FluentFlags Userscript' && f.status === 'loaded')));
    assert.match(await page.locator('input').evaluate(e => e.style.fontFamily), /FluentFlags/);
    await page.evaluate(() => document.body.append('🇫🇷'));
    await page.waitForSelector('body > span');
    await page.evaluate(() => menu[1]());
    await page.waitForFunction(() => !document.querySelector('input').style.fontFamily);
    await page.evaluate(() => menu[2]());
    await page.waitForSelector('[data-fluentflags-userscript=image]');
    await page.evaluate(() => menu[0]());
    await page.waitForFunction(() => !document.querySelector('span') && document.querySelector('img') !== null);
    await page.evaluate(() => menu[0]());
    await page.waitForSelector('p span');
    console.log(engine.name(), flags.length, 'passed');
  } finally { await browser.close(); }
}
check(chromium).then(() => check(firefox)).catch(e => { console.error(e); process.exitCode = 1; });