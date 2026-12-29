<p align="center">
  <img src="userscript/icons/256.png" width="120" alt="">
</p>

<div align="center">

# Fluent Flags

[English](README.md) · **简体中文**

*一套 Microsoft Fluent 风格的旗帜 Emoji。*

<img src="dist/png_3d/cn.png" width="52" alt="中国"><img src="dist/png_3d/gb.png" width="52" alt="英国"><img src="dist/png_3d/de.png" width="52" alt="德国"><img src="dist/png_3d/br.png" width="52" alt="巴西"><img src="dist/png_3d/us.png" width="52" alt="美国"><img src="dist/png_3d/fr.png" width="52" alt="法国"><img src="dist/png_3d/in.png" width="52" alt="印度"><img src="dist/png_3d/kr.png" width="52" alt="韩国"><img src="dist/png_3d/ca.png" width="52" alt="加拿大"><img src="dist/png_3d/se.png" width="52" alt="瑞典"><img src="dist/png_3d/jp.png" width="52" alt="日本"><img src="dist/png_3d/za.png" width="52" alt="南非"><img src="dist/png_3d/es.png" width="52" alt="西班牙"><img src="dist/png_3d/au.png" width="52" alt="澳大利亚">

</div>

---

## 概述

Fluent Flags 是一套采用 Microsoft Fluent Emoji 风格的 262 个 Unicode 旗帜 Emoji，每面旗帜均提供彩色 SVG、透明背景 3D PNG，以及独立彩色字体中的对应字形。

[用户脚本](https://raw.githubusercontent.com/cinmou/fluent-flags/main/userscript/FluentFlags.user.js)通过该字体在 Chrome 和 Firefox 中显示旗帜。

## 支持的旗帜

[旗帜映射表](mapping.json)涵盖 259 组区域指示符对，以及英格兰、苏格兰和威尔士 3 组子区域标签序列。你可以在此[预览全部 262 面旗帜](dist/PREVIEW.md)的两种风格。

在网页中，渲染器会匹配单个文本节点内的完整序列，包括页面加载后动态插入的文本；同时会跳过代码块、SVG、canvas 和 Shadow DOM。在文本输入框中，仅对区域指示符对应用旗帜字体。

## 快速开始

1. 在 Chrome 或 Firefox 中安装 [Tampermonkey](https://www.tampermonkey.net/)。在 Chrome 中需要[允许运行用户脚本](https://www.tampermonkey.net/faq.php?q=Q209)。
2. 打开 [FluentFlags.user.js](https://raw.githubusercontent.com/cinmou/fluent-flags/main/userscript/FluentFlags.user.js) 并点击**安装**。
3. 刷新页面。用户脚本默认替换纯文本旗帜。

通过[用户脚本菜单](userscript/README.md#controls)，你可以在 3D 与扁平风格之间切换，也可以全局或针对单个域名开启或关闭旗帜替换。站点自带的标记 Emoji 和文本输入框默认保持原样。

## 使用素材

文件名采用小写区域代码，例如中国国旗对应 [`cn.svg`](dist/svg_color/cn.svg) 和 [`cn.png`](dist/png_3d/cn.png)。

- [`dist/svg_color/`](dist/svg_color/) 包含 `viewBox` 为 32 × 32 的 SVG 文件。
- [`dist/png_3d/`](dist/png_3d/) 包含 256 × 256 透明背景 PNG 文件。
- [`dist/fonts/`](dist/fonts/) 包含独立的 [TTF](dist/fonts/FluentFlags.ttf) 与 [WOFF2](dist/fonts/FluentFlags.woff2) 字体文件。

如需在自己的网站中以文本形式显示旗帜，请将 `FluentFlags.woff2` 复制到 HTML 文件所在目录，并为旗帜序列应用该字体。

```html
<style>
  @font-face {
    font-family: FluentFlags;
    src: url("./FluentFlags.woff2") format("woff2");
  }
  .flag { font-family: FluentFlags; }
</style>

<span class="flag" role="img" aria-label="中国">🇨🇳</span>
<span class="flag" role="img" aria-label="法国">🇫🇷</span>
<span class="flag" role="img" aria-label="俄罗斯">🇷🇺</span>
<span class="flag" role="img" aria-label="英国">🇬🇧</span>
<span class="flag" role="img" aria-label="美国">🇺🇸</span>
```

## 构建与测试

图形素材与独立字体的构建方式请参阅[构建指南](BUILDING.md)。如需基于仓库中已有的 WOFF2 字体重新构建用户脚本，请使用 Node.js 18 或更高版本在仓库根目录运行以下命令：

```sh
node userscript/build.cjs
node userscript/test.cjs
```

测试依赖 [Playwright 及 Chromium、Firefox 运行时](userscript/README.md#development)，会模拟 Tampermonkey API，验证全部 262 个序列、动态文本及菜单控制项。

## 许可协议

代码采用 [MIT](LICENSE) 协议许可。

图形素材改编自 Twitter, Inc. 及其他贡献者的 [Twemoji](https://github.com/jdecked/twemoji/tree/b6b55fef1e8636b540a6d016a4729ca8cdf2e60b/assets/svg)，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 协议许可。修改内容包括配色、圆角、比例、条纹、徽章位置、高光及阴影。

再分发这些图形素材时，请注明原作者、附带来源与[许可协议](vendor/twemoji/LICENSE-GRAPHICS)链接，并说明你所做的进一步修改。
