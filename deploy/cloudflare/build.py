"""Build dist/ for www.ailifang.net (Cloudflare Workers) from work/ailifang/ and static/.

Run from the repo root:  python3 deploy/cloudflare/build.py
"""
import hashlib
import json
import pathlib
import shutil

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parent.parent / "work"        # release built by package_filestation.py
STATIC = HERE / "static"                 # site files that are not part of the release
DST = HERE / "dist"                      # wrangler assets directory (generated)
CDN = "https://dshdisk.acks.com.cn/ailifang/assets/"
SITE = "https://www.ailifang.net/"

DESC = ("AI立方是连接技术、内容与商业的 AI 创作者与创业者付费审核制社群："
        "3 位主理人、11 位导师，提供技术答疑、全球 AI 信息精选、每周 Space、"
        "品牌商单对接与深圳线下活动。")
OG_DESC = "连接技术、内容与商业的 AI 创作者与创业者社群：导师答疑、每周 Space、品牌商单、深圳线下活动。"
TITLE = "AI立方｜AI 创作者与创业者社群 · 让技术的人找到市场，让市场的人找到技术"

JSONLD = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "Organization", "@id": SITE + "#org", "name": "AI立方",
         "alternateName": ["AI³立方", "AI³", "AI Cube", "ailifang"], "url": SITE,
         "logo": SITE + "assets/logo-mark.png", "image": SITE + "assets/og.jpg",
         "description": "连接技术、内容与商业的 AI 创作者与创业者付费社群。",
         "slogan": "让技术的人找到市场，让市场的人找到技术",
         "foundingLocation": {"@type": "Place", "name": "深圳"}},
        {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": "AI立方",
         "inLanguage": "zh-CN", "publisher": {"@id": SITE + "#org"}},
    ],
}

# Old `#/brands` style links and the retired standalone pages map onto 1.1 beta reading items.
LEGACY_HASH = {"#/brands": "#services/brands", "#/podcast": "#services/podcast", "#/offline": "#events/salons"}


def seo_head():
    ld = json.dumps(JSONLD, ensure_ascii=False, separators=(",", ":"))
    legacy = json.dumps(LEGACY_HASH)
    return f"""<meta name="description" content="{DESC}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{SITE}">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AI立方">
<meta property="og:locale" content="zh_CN">
<meta property="og:url" content="{SITE}">
<meta property="og:title" content="AI立方｜让技术的人找到市场，让市场的人找到技术">
<meta property="og:description" content="{OG_DESC}">
<meta property="og:image" content="{SITE}assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="AI立方｜让技术的人找到市场，让市场的人找到技术">
<meta name="twitter:description" content="{OG_DESC}">
<meta name="twitter:image" content="{SITE}assets/og.jpg">
<script type="application/ld+json">{ld}</script>
<script>(function(){{var m={legacy};var t=m[location.hash];if(t){{history.replaceState(null,'',t);}}}})();</script>
"""


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    manifest = json.loads((SRC / "filestation-manifest.json").read_text(encoding="utf-8"))
    if DST.exists():
        shutil.rmtree(DST)
    (DST / "assets").mkdir(parents=True)

    for item in manifest:
        src = SRC / "ailifang" / item["key"]
        if sha(src) != item["sha"]:
            raise SystemExit(f"hash mismatch: {item['key']}")
        if item["key"].startswith("assets/"):
            shutil.copy2(src, DST / item["key"])

    html = (SRC / "ailifang" / "index.html").read_text(encoding="utf-8")
    count = html.count(CDN)
    html = html.replace(CDN, "/assets/")
    if "dshdisk.acks.com.cn" in html:
        raise SystemExit("leftover file-station URL")
    html = html.replace("<title>&#39318;&#39029; &#183; AI&#31435;&#26041;</title>", f"<title>{TITLE}</title>", 1)
    if TITLE not in html:
        raise SystemExit("title not replaced")
    html = html.replace("</title>\n", "</title>\n" + seo_head(), 1)
    (DST / "index.html").write_text(html, encoding="utf-8")

    shutil.copytree(STATIC, DST, dirs_exist_ok=True)
    print(f"rewrote {count} asset URLs; copied {len(manifest) - 1} assets")


if __name__ == "__main__":
    main()
