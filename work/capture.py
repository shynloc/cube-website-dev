from pathlib import Path
import json
from playwright.sync_api import sync_playwright

root = Path(r"D:\AI³立方VI设计")
source = root / "ai-lifang-website-source" / "aili-fang-wang-zhan.html"
work = Path(__file__).resolve().parent
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1080})
    page.route("https://**/*", lambda route: route.abort())
    page.goto(source.as_uri(), wait_until="domcontentloaded")
    page.locator("#teamGrid .person").first.wait_for()
    (work / "rendered.html").write_text(page.locator("body").evaluate("(e) => e.outerHTML"), encoding="utf-8")
    records = page.evaluate("PEOPLE.map(({img,zy,...rest})=>rest)")
    (work / "people.json").write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
    snapshots = {}
    for route, target in [("#top", "#vision"), ("#/brands", "#page-brands"), ("#/podcast", "#page-podcast"), ("#/offline", "#page-offline")]:
        page.evaluate("(hash)=>location.hash=hash", route)
        page.locator(target).wait_for(state="visible")
        snapshots[route] = page.evaluate("""() => ({
            blocks: [...document.querySelector('main').children].filter(e=>!e.hidden).map(e=>e.id || e.querySelector('h2').innerText),
            images: [...document.images].filter(i=>i.closest('header, footer') || !i.closest('main > [hidden]')).map(i=>i.alt),
            links: [...document.querySelectorAll('a[href]')].filter(a=>a.getClientRects().length).map(a=>[a.innerText, a.getAttribute('href')]),
            text: document.body.innerText
        })""")
    (work / "routes.json").write_text(json.dumps(snapshots, ensure_ascii=False, indent=2), encoding="utf-8")
    print([(r, s["blocks"], len(s["links"]), len(s["images"])) for r,s in snapshots.items()])
    browser.close()
