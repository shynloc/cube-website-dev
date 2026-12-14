"""Regression checks for the seven 1.1 beta audit findings. Pass --live after publishing."""
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
package=work/'ailifang'
live='--live' in sys.argv
entry='https://dshdisk.acks.com.cn/ailifang/preview/1.1-beta/index.html'
profile='https://x.com/MartinaBuilds'
sizes={r['key']:r['size'] for r in json.loads((work/'filestation-manifest.json').read_text())}
digest=hashlib.sha256((package/'index.html').read_bytes()).digest()

def serve(route):
    path=urlsplit(route.request.url).path
    file=package/'assets'/Path(path).name if '/assets/' in path else package/'index.html'
    route.fulfill(path=file)

def open_page(browser,face,js=True,**options):
    page=browser.new_page(java_script_enabled=js,**options)
    if not live:
        page.route('**/ailifang/**',serve)
    seen=set()
    page.on('request',lambda r:seen.add('assets/'+Path(urlsplit(r.url).path).name) if '/ailifang/assets/' in r.url else None)
    response=page.goto(entry+'?v=audit-fixes#'+face,wait_until='domcontentloaded',timeout=60000)
    assert hashlib.sha256(response.body()).digest()==digest
    if js:
        page.locator('#arrival').wait_for(state='detached',timeout=60000)
    return page,seen

def rects_overlap(a,b):
    return (min(a['x']+a['width'],b['x']+b['width'])>max(a['x'],b['x']) and
            min(a['y']+a['height'],b['y']+b['height'])>max(a['y'],b['y']))

with sync_playwright() as pw:
    chrome=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    p,seen=open_page(chrome,'home',viewport={'width':1440,'height':900},reduced_motion='reduce')
    home_files=set(seen)
    assert all(not any(x in key for x in ('illustration','salon-','person-','brand-','podcast-','join-wechat','team-liquid')) for key in home_files),home_files
    assert p.locator('.page[inert] img[src]').count()==0
    print('Cold home at intro exit:',len(home_files),'unique assets,',sum(sizes[k] for k in home_files),'bytes,',sorted(home_files),flush=True)
    p.keyboard.press('Tab')
    assert p.locator('.skip-link').evaluate('e=>e===document.activeElement')
    p.keyboard.press('Enter')
    assert p.evaluate("document.activeElement.dataset.page==='home'")
    p.locator('.cube-toggle').press('Enter')
    p.locator('.cube-menu a[href="#services"]').press('Enter')
    assert p.evaluate("location.hash==='#services'")
    p.goto(entry+'#tech')
    p.wait_for_function("document.querySelector('.page:not([inert])')?.dataset.page==='tech'")
    p.locator('.skip-link').focus();p.keyboard.press('Enter')
    assert p.evaluate("document.activeElement.dataset.page==='tech' && location.hash==='#tech'")
    p.locator('.tech-folio .chapter-art').evaluate('e=>e.decode()')
    control=p.locator('label[for="lab-training"]')
    p.locator('#lab-training').focus();p.keyboard.press('Space')
    assert p.locator('.lab-sheet:visible').get_attribute('data-case')=='training'
    assert control.evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(212, 224, 245)'
    assert control.evaluate('e=>getComputedStyle(e).outlineColor')=='rgb(255, 166, 107)'
    p.close()
    for width,height in [(320,568),(390,844),(430,932)]:
        p,seen=open_page(chrome,'join',viewport={'width':width,'height':height},is_mobile=True,has_touch=True,reduced_motion='reduce')
        qr=p.locator('.qr-mini')
        toggle=p.locator('.cube-toggle')
        assert not rects_overlap(qr.bounding_box(),toggle.bounding_box())
        right_edge=toggle.bounding_box()['x']
        for item in ['.ticket-main strong','.ticket-stub .contact-links a:last-child']:
            bounds=p.locator(item).bounding_box()
            assert bounds['x']+bounds['width']<right_edge
        assert p.locator('.ticket-stub a').evaluate_all('es=>es.map(e=>e.href)')==[profile]
        qr.tap()
        dlg=p.locator('dialog[open]')
        dlg.locator('.qr-full img').evaluate('e=>e.decode()')
        assert dlg.locator('.contact-links a').evaluate_all('es=>es.map(e=>e.href)')==[profile]
        with p.expect_download() as download:
            dlg.locator('a[download]').click()
        assert download.value.suggested_filename=='Martina-微信名片.jpg'
        assert hashlib.sha256(Path(download.value.path()).read_bytes()).digest()==hashlib.sha256(next((package/'assets').glob('join-wechat-*')).read_bytes()).digest()
        p.keyboard.press('Escape')
        p.wait_for_function("!document.querySelector('dialog[open]')")
        toggle.tap()
        p.wait_for_function("document.querySelector('.cube-toggle').getAttribute('aria-expanded')==='true'")
        p.touchscreen.tap(10,120)
        p.wait_for_function("document.querySelector('.cube-toggle').getAttribute('aria-expanded')==='false'")
        for face in ['team','events','services','join','home']:
            toggle.tap()
            p.locator(f'.cube-menu [href="#{face}"]').tap()
            assert p.locator('.page:not([inert])').get_attribute('data-page')==face
        p.close()
    p,_=open_page(chrome,'join',js=False)
    assert p.get_by_role('heading',name='加入社群').is_visible()
    assert p.locator('#basic-site .contact-links a').evaluate_all('es=>es.map(e=>e.href)')==[profile]
    assert not p.locator('#arrival').is_visible()
    assert p.get_by_role('link',name='重新加载互动版首页').is_visible()
    p.close()
    p,_=open_page(chrome,'content',reduced_motion='reduce')
    assert p.locator('.content-folio .chapter-art').evaluate('e=>e.complete && e.naturalWidth>0')
    assert not p.locator('.tech-folio .chapter-art').get_attribute('src')
    p.close()
    chrome.close()
    print('Verified skip link, deep links, contact routes, QR download, clear mobile hit areas, menu dismissal, primary destinations, no-script content, and theme states.')
