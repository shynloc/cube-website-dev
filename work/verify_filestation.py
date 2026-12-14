from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import time
import requests
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
base='https://dshdisk.acks.com.cn/ailifang/'
entry=base+'preview/1.1-beta/index.html'
person_count=len(json.loads((work/'people.json').read_text(encoding='utf-8')))
files=json.loads((work/'filestation-manifest.json').read_text())

def verify(file):
    for attempt in range(3):
        try:
            url=entry if file['key']=='index.html' else base+file['key']
            response=requests.get(url,timeout=(12,45))
            response.raise_for_status()
            assert hashlib.sha256(response.content).hexdigest()==file['sha'],file['key']
            if file['key']=='index.html':
                mime=response.headers.get('Content-Type')
                assert not mime or 'text/html' in mime
                assert 'attachment' not in response.headers.get('Content-Disposition','').lower()
            return
        except (requests.RequestException,AssertionError):
            if attempt==2: raise
            time.sleep(2*(attempt+1))

with ThreadPoolExecutor(7) as pool:list(pool.map(verify,files))
print('Matched SHA-256 for all',len(files),'public objects.',flush=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(entry+'#home',wait_until='domcontentloaded',timeout=70000)
    page.locator('#arrival').wait_for(state='detached',timeout=70000)
    assert page.evaluate('document.contentType')=='text/html'
    assert page.locator('.cube-bench canvas').count()==3
    page.evaluate('document.fonts.ready')
    assert page.evaluate("""[...document.fonts].some(f=>f.family.includes('Lifang') && f.status==='loaded')""")
    cube=page.locator('.cube-input')
    cube.dblclick()
    page.locator('.cube-bench[data-material="glass"]').wait_for()
    for face in ['team','events','join','story','services','content','tech']:
        link=page.locator(f'.main-nav a[href="#{face}"]')
        if link.count():
            link.click()
        else:
            page.locator('.cube-toggle').press('Enter')
            page.locator(f'.mini a[href="#{face}"]').press('Enter')
        panel=page.locator(f'.page[data-page="{face}"]:not([inert])')
        assert panel.count()==1
        panel.evaluate("async e=>{await Promise.all([...e.querySelectorAll('img')].map(im=>im.decode()))}")
        if face=='team':
            assert panel.locator('.roster-portrait img').count()==person_count
        if face=='join':
            panel.locator('.qr-mini').click()
            page.locator('.folio-reader[open] .qr-full img').evaluate('im=>im.decode()')
            page.keyboard.press('Escape')
    assert page.locator('.footer-credit').inner_text()=='技术 X 内容 X 商业'
    assert not errors,errors
    b.close()
    for engine in [pw.webkit,pw.firefox]:
        browser=engine.launch()
        page=browser.new_page(reduced_motion='reduce')
        page.goto(entry,wait_until='domcontentloaded',timeout=65000)
        page.locator('#arrival').wait_for(state='detached',timeout=65000)
        assert page.title()=='首页 · AI立方',(engine.name,page.title())
        assert page.locator('.footer-credit').inner_text()=='技术 X 内容 X 商业'
        assert page.locator('.page').count()==8
        page.locator('.cube-toggle').press('Enter')
        page.locator('.mini a[href="#tech"]').press('Enter')
        page.locator('label[for="lab-research"]').click()
        assert page.locator('.lab-sheet[data-case="research"]').is_visible()
        browser.close()
        print(engine.name,'verified public entry and Chinese encoding',flush=True)
print('Verified all eight public pages, editorial font, glowing hero, portraits, QR reader and technology switch.',flush=True)
