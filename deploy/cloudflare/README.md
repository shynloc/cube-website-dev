# 部署到 www.ailifang.net（Cloudflare Workers）

线上 https://www.ailifang.net 由本目录发布，Worker 名 `ai3-xaiwind`。2026-12-14 起线上为 1.1 beta。

## 发布

在仓库根目录：

```sh
python -X utf8 work/build_six_editions.py      # 改了源文件才需要
python -X utf8 work/package_filestation.py     # 同上
python3 deploy/cloudflare/build.py             # 生成 deploy/cloudflare/dist/
cd deploy/cloudflare && npx wrangler deploy
```

`build.py` 做的事：

- 按 `work/filestation-manifest.json` 拷贝素材到 `dist/assets/`，逐项核对 SHA-256（清单外的孤儿文件不拷）
- 把 `index.html` 里的文件站地址 `https://dshdisk.acks.com.cn/ailifang/assets/` 换成 `/assets/`
- 补 SEO 头部：标题、description、canonical、Open Graph / Twitter 卡片、Organization + WebSite 结构化数据
- 图标由 `make_icons.py` 从新版立方体 logo 生成（需要 Pillow），换 logo 后重新运行
- 把 `static/` 原样拷入（`_headers`、`404.html`、`robots.txt`、`sitemap.xml`、`llms.txt`、图标、分享图）

**改了社群事实（人数、价格、活动等）时，同步改 `build.py` 里的 `DESC` 和 `static/llms.txt`。**

## Worker（`worker.js`）

- `ailifang.net` → 301 到 `www.ailifang.net`
- 旧版独立页 301：`/brands/` → `/#services/brands`，`/podcast/` → `/#services/podcast`，`/offline/` → `/#events/salons`
- 页面内脚本把旧的 `#/brands` `#/podcast` `#/offline` 改写到对应阅读项

## 本地预览

```sh
cd deploy/cloudflare
npx wrangler dev --local --local-upstream www.ailifang.net --compatibility-date <wrangler 提示的日期>
```

不加 `--local-upstream` 时，本地会被当成裸域名，所有请求都 301 到线上。

## 回滚

`npx wrangler deployments list` 找到上一个版本，`npx wrangler rollback <版本 ID>`。
1.1 beta 之前的多页版本 ID：`113279ed-28c5-4f47-ba5c-706308ef5537`。
