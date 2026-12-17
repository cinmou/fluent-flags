# <img src="../dist/png_3d/un.png" width="32" height="32" alt="🇺🇳"> FluentFlags · 油猴脚本

**[点击安装 FluentFlags](https://raw.githubusercontent.com/cinmou/fluent-flags/main/userscript/FluentFlags.user.js)** · [English](#english)

Chrome 和 Firefox 共用一个脚本。脚本内嵌 WOFF2 彩色字体，包含 259 个区域旗帜和英格兰、苏格兰、威尔士三面旗帜。无需安装系统字体，浏览网页时也无需联网下载字体。

1. 安装 [Tampermonkey](https://www.tampermonkey.net/)。在 Chrome 中按[官方说明](https://www.tampermonkey.net/faq.php?q=Q209)开启“允许用户脚本”。
2. 点击上方安装链接，在油猴页面确认安装。已经启用 FluentFlags 浏览器扩展时，请先停用扩展，避免重复处理。
3. 刷新已打开的网页，在[旗帜预览表](../dist/PREVIEW.md)里查看效果。

### 使用范围

脚本在获准运行的 HTTP 和 HTTPS 页面处理文字和动态新增内容，保留可复制的 Unicode 字符。它跳过代码块、SVG 和画布。输入框仅调整区域指示符的字体，不在编辑区插入标签。浏览器内部页面、封闭的 Shadow DOM、跨节点拆分的旗帜及网站自行绘制的图案可能无法替换。

打开油猴菜单即可切换本站、全局输入框或全局 Emoji 图片替换。输入框默认开启，图片默认关闭。图片模式仅处理带有 emoji 类、twemoji 类或 data-emoji 属性，且 alt 为支持的旗帜字符的图片。设置立即应用于当前页面，其他已打开的页面刷新后生效。

### 自动更新

保持油猴的自动更新开启。油猴按自己的检查周期从 GitHub main 分支读取 [版本信息](FluentFlags.meta.js)，发现更高版本后下载同一地址下的完整脚本，字体随脚本一起更新。也可以在油猴管理面板中手动检查更新。请只从信任的仓库安装，后续版本也会在匹配的网站上运行。

## English

[Install FluentFlags](https://raw.githubusercontent.com/cinmou/fluent-flags/main/userscript/FluentFlags.user.js) in [Tampermonkey](https://www.tampermonkey.net/) on Chrome or Firefox, then reload open pages. On Chrome, [allow user scripts](https://www.tampermonkey.net/faq.php?q=Q209). Disable the separate FluentFlags extension to avoid duplicate processing.

One script embeds all 262 flags. No system font or per-page font download is needed. The menu toggles the current host, input styling (on by default) and recognized emoji images (off by default). Code blocks, canvas and SVG are skipped. Keep automatic updates enabled to receive new versions from GitHub main.

### Build and release

From the repository root, run `node userscript/build.cjs` with Node.js 18+.
The generator uses the [extension renderer](../browser-extension/src/content.js), [mapping](../mapping.json) and [WOFF2](../dist/browser-extensions/FluentFlags.woff2). To test with Playwright and both browser engines installed, run `node userscript/test.cjs`. The tests simulate the three GM APIs.

For each release, increment `@version` in [header.txt](header.txt), rebuild, run the tests and commit both generated files together. Keep the raw URLs stable. Tampermonkey checks the small metadata file before downloading a newer script.

See the [artwork credits and licensing](../README.md#artwork-and-attribution). Code is MIT. Adapted Twemoji artwork by Twitter, Inc. and other contributors is CC BY 4.0.
