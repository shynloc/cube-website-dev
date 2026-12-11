from pathlib import Path
from urllib.parse import urlsplit
from PIL import Image, ImageDraw
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
entry=work.parent/'outputs/六面交互原型/index.html'
url='http://127.0.0.1:48731/?v=full-edition'
before=BeautifulSoup((work/'rendered.html').read_text(encoding='utf-8'),'html.parser')
after=BeautifulSoup(entry.read_text(encoding='utf-8'),'html.parser')
def ext(s):
    return {a['href'] for a in s.select('a[href]') if a['href'].startswith('https://')}
print('Source external links missing from new site:',ext(before)-ext(after),flush=True)
assert not(ext(before)-ext(after))
def visible_face(p):return p.locator('.page:not([inert])').get_attribute('data-page')
def scroll_pos(p):return p.locator('.reader-scroll').evaluate('e=>e.scrollTop')
readers={
    'services/brands':('.brand-cell',25),'services/podcast':('.episode',5),'team/people':('.person-entry',13),
    'events/salons':('.salon-entry',2),'events/space':('.space-entry',2),'join/benefits':('.benefit',4),'join/wechat':('.qr-full img',1)
}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url);p.locator('#arrival').wait_for(state='detached')
    p.evaluate('document.fonts.ready')
    order=['home','services','team','events','join','story']
    shots=[]
    for i,key in enumerate(order):
        p.locator(f'.main-nav a[href="#{key}"]').click();p.mouse.move(1,1)
        assert visible_face(p)==key
        info=p.locator('.page:not([inert])').evaluate("""async e=>{
          await Promise.all([...e.querySelectorAll('img')].map(i=>i.decode()));
          return [e.scrollWidth-e.clientWidth,e.scrollHeight-e.clientHeight]
        }""")
        print(key,info,flush=True)
        assert info[0]<=1
        png=work/f'edition-{key}.png';p.screenshot(path=png)
        shots.append(png)
    sheet=Image.new('RGB',(3*540,2*338),'#f7f6f2')
    for i,file in enumerate(shots):
        shot=Image.open(file).convert('RGB').resize((540,338),Image.Resampling.LANCZOS)
        sheet.paste(shot,(i%3*540,i//3*338))
    sheet.save(work/'edition-overview.jpg',quality=94)
    for route,(selector,count) in readers.items():
        face,key=route.split('/')
        p.locator(f'.main-nav a[href="#{face}"]').click()
        target=p.locator(f'.page:not([inert]) a[href="#{route}"]').first
        target.click()
        p.locator('.folio-reader[open]').wait_for()
        assert p.locator(f'.reader-contents {selector}').count()==count,(route,count)
        p.locator('.reader-contents').evaluate("async e=>Promise.all([...e.querySelectorAll('img')].map(x=>x.decode()))")
        if key=='brands':
            p.locator('.folio-reader .brand-filter select').select_option('video')
            assert p.locator('.folio-reader .brand-cell:visible').count()==6
            p.locator('.folio-reader .brand-filter select').select_option('all')
        if key=='people':
            p.locator('[data-jump="directory-mentors"]').click()
            p.wait_for_timeout(50);assert scroll_pos(p)>0
        if key=='podcast':
            p.locator('.reader-scroll').hover();p.mouse.wheel(0,700);p.wait_for_timeout(200)
            assert scroll_pos(p)>100 and p.url.endswith(route)
            p.screenshot(path=work/'edition-reader.png')
        p.keyboard.press('Escape');p.locator('.folio-reader').wait_for(state='hidden')
        assert p.url.endswith('#'+face)
        p.go_forward();p.locator('.folio-reader[open]').wait_for()
        p.locator('.reader-close').click();p.locator('.folio-reader').wait_for(state='hidden')
    p.goto(url+'#team');p.locator('#arrival').wait_for(state='detached')
    p.locator('.host-grid [data-person]').nth(2).click()
    assert visible_face(p)=='team'
    p.locator('.reader-close').click();p.locator('.folio-reader').wait_for(state='hidden')
    p.locator('.main-nav a[href="#services"]').click()
    p.locator('.service-row[href="#events/salons"]').click()
    assert p.url.endswith('#events/salons') and visible_face(p)=='events'
    p.keyboard.press('Escape');p.locator('.folio-reader').wait_for(state='hidden');assert p.url.endswith('#events')
    p.goto(entry.as_uri()+'#join/wechat');p.locator('#arrival').wait_for(state='detached')
    p.locator('.folio-reader[open]').wait_for();assert p.locator('.qr-full img').evaluate('e=>e.naturalWidth===888')
    p.locator('.reader-close').click();p.locator('.folio-reader').wait_for(state='hidden');assert p.url.endswith('#join')
    for w,h in [(390,844),(320,568),(768,1024),(844,390),(1280,720)]:
        p.set_viewport_size({'width':w,'height':h})
        for face in order:
            p.locator(f'.main-nav a[href="#{face}"]').click()
            metrics=p.locator('.page:not([inert])').evaluate('e=>[e.scrollWidth-e.clientWidth,e.scrollHeight-e.clientHeight]')
            assert metrics[0]<=1,(w,face,metrics)
            if w==390:
                p.wait_for_timeout(260)
                p.screenshot(path=work/f'edition-mobile-{face}.png')
    assert not errors,errors
    print('Passed all readers, filters, original links, history, direct offline QR, responsive widths and real assets.',flush=True)
    b.close()
