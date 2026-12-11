from pathlib import Path
import re
import base64
from io import BytesIO
from hashlib import sha256
from PIL import Image,ImageOps
from bs4 import BeautifulSoup
from lxml import etree
from playwright.sync_api import sync_playwright

out=Path(__file__).resolve().parent.parent/'outputs/参考Demo部件库'
files=sorted((out/'samples').glob('*.html'))
errors=[];external=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    ctx=b.new_context(viewport={'width':1280,'height':850},reduced_motion='reduce')
    def protect(p):
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('requestfailed',lambda r:errors.append(r.url[:150]+' '+str(r.failure)))
        p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
    p=ctx.new_page();protect(p)
    def shot(node,stem,focus=(.5,.5)):
        im=Image.open(BytesIO(node.screenshot())).convert('RGB')
        ImageOps.fit(im,(800,450),centering=focus).save(out/'previews'/(stem+'.jpg'),quality=89)
    for i,file in enumerate(files,1):
        p.goto(file.as_uri())
        if i==1:
            cv=p.locator('#cube');p.wait_for_function("(()=>{const c=document.querySelector('#cube');return c.width>400&&c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(v=>v)})()")
            before=cv.evaluate("e=>e.toDataURL()");cv.focus();p.keyboard.press('ArrowRight')
            p.wait_for_timeout(70);assert cv.evaluate('e=>e.toDataURL()')!=before
            r=cv.bounding_box();x=r['x']+r['width']*.55;y=r['y']+r['height']*.36
            start=cv.evaluate('e=>e.toDataURL()');p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+100,y+30,steps=6);p.mouse.up()
            assert cv.evaluate('e=>e.toDataURL()')!=start
            shot(p.locator('.hero-visual'),file.stem)
            p.locator('.hero [data-join]').click()
            assert p.locator('#join-dialog').is_visible();p.keyboard.press('Escape')
        if i==2:
            assert p.locator('.pillar').count()==3
            shot(p.locator('.pillars'),file.stem)
        if i==3:
            team=p.locator('.team-card');assert team.count()==5
            team.nth(1).locator('.portrait').hover()
            assert team.nth(1).locator('.portrait').evaluate("e=>parseFloat(getComputedStyle(e).getPropertyValue('--r'))>10")
            shot(p.locator('.team-strip'),file.stem,(.22,.36))
            p.locator('#team-next').click()
            p.wait_for_function("document.querySelector('#team-strip').scrollLeft>5")
            p.wait_for_timeout(120)
            print('Desktop team count at right edge:',p.locator('#team-count').inner_text())
            p.locator('#team-next').click()
            p.wait_for_function("document.querySelector('#team-strip').scrollLeft<=2")
            p.mouse.move(0,0);team.nth(2).focus();p.keyboard.press('Tab');p.keyboard.press('Shift+Tab')
            assert team.nth(2).locator('.portrait').evaluate("e=>parseFloat(getComputedStyle(e).getPropertyValue('--r'))>10")
        if i==4:
            shot(p.locator('.service-grid'),file.stem)
            for n in range(6):
                p.locator('.service').nth(n).click()
                title=p.locator('#service-title').inner_text();assert p.locator('#service-items li').count()==3
                p.locator('#service-join').click()
                assert p.locator('#interest').input_value()==title
                p.keyboard.press('Escape')
        if i==5:
            shot(p.locator('.manifesto'),file.stem,(.77,.5))
        if i==6:
            p.locator('.join [data-join]').click()
            shot(p.locator('#join-dialog'),file.stem,(.5,.4))
            p.locator('[name=name]').fill('部件隔离验证')
            p.locator('[type=submit]').click()
            assert '已保存在当前浏览器' in p.locator('#form-result').inner_text()
            assert p.evaluate("JSON.parse(localStorage.getItem('ai3-reference-demo-intent')).name")=='部件隔离验证'
            p.keyboard.press('Escape')
        print('PASS',file.stem,flush=True)
    mobile=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    protect(mobile)
    mobile.goto(files[0].as_uri());mobile.locator('.menu-toggle').tap()
    assert mobile.locator('.menu-toggle').get_attribute('aria-expanded')=='true'
    mobile.locator('.nav-links a').filter(has_text='团队介绍').tap()
    mobile.wait_for_url('**/03-team.html')
    pr=mobile.locator('.team-card .portrait').first
    pr.tap();mobile.wait_for_function("parseFloat(getComputedStyle(document.querySelector('.portrait')).getPropertyValue('--r'))>30")
    pr.tap();mobile.wait_for_function("parseFloat(getComputedStyle(document.querySelector('.portrait')).getPropertyValue('--r'))<1")
    for f in files:
        mobile.goto(f.as_uri())
        assert mobile.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),f
    p.goto((out/'index.html').as_uri())
    assert p.locator('a.sample').count()==6
    assert p.locator('img').evaluate_all('images=>images.every(i=>i.complete&&i.naturalWidth>0)')
    p.screenshot(path=Path(__file__).parent/'community-library-desktop.jpg')
    b.close()
assert not errors,errors
assert not external,external
for f in (out/'assets').rglob('*.svg'):
    doc=etree.parse(str(f))
    ids=set(doc.xpath('//@id'))
    for ref in re.findall(r'(?:href="|url\()#([\w-]+)',f.read_text(encoding='utf-8')):
        assert ref in ids,(f,ref)
for f in [out/'index.html',*files]:
    d=BeautifulSoup(f.read_text(encoding='utf-8'),'html.parser')
    for tag in d.select('a[href],link[href],script[src],img[src]'):
        ref=tag.get('src') or tag.get('href')
        if ref.startswith(('data:','#')):continue
        dest=f.parent/ref.split('#')[0]
        assert dest.is_file() or ref=='设计拆解.md',(f,ref)
original=Path(r'C:\Users\jintaothom\Downloads\AI3_Community_Demo.html').read_text(encoding='utf-8')
expected={sha256(base64.b64decode(d)).digest() for d in re.findall(r'data:image/webp;base64,([\w+/=]+)',original)}
assert expected=={sha256(f.read_bytes()).digest() for f in (out/'assets').glob('*.webp')}
print('PASS offline assets, 9 icons + ribbon, desktop / touch controls, links and local-only form.')
