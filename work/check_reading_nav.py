import math
from pathlib import Path
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
url='http://127.0.0.1:48731/?v=reading-cube'
order=['home','services','team','events','join','story']
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    errors=[]
    def ready(page,face):
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'#'+face)
        page.locator('#arrival').wait_for(state='detached')
        page.evaluate('document.fonts.ready')
    p=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    ready(p,'services')
    active=p.locator('.page:not([inert])')
    def check(page,face):
        page.wait_for_function("f=>document.querySelector('.page:not([inert])').dataset.page===f",arg=face,timeout=1700)
    button=p.locator('.cube-toggle');net=p.locator('.mini')
    assert net.evaluate('e=>e.inert') and net.locator('.tile').count()==6
    p.screenshot(path=work/'nav-rest.png')
    hit=button.bounding_box()
    p.mouse.move(hit['x']+hit['width']/2,hit['y']+hit['height']/2)
    assert not net.evaluate('e=>e.inert')
    rects=net.locator('a').evaluate_all('es=>es.map(e=>[e.dataset.target,...["x","y","width","height"].map(k=>e.getBoundingClientRect()[k])])')
    dims={entry[0]:entry[1:] for entry in rects}
    x,y,w,h=dims['home']
    for face,dx,dy in [('services',-1,0),('story',0,-1),('team',1,0),('events',2,0),('join',0,1)]:
        r=dims[face];assert max(abs(r[0]-x-dx*w),abs(r[1]-y-dy*h))<1,(face,r,w,h)
    assert min(w,h)>=44
    p.screenshot(path=work/'nav-open.png')
    p.mouse.move(100,150);p.wait_for_timeout(280);assert net.evaluate('e=>e.inert')
    button.focus();p.keyboard.press('Enter')
    assert p.evaluate("document.activeElement.dataset.target==='services'")
    p.keyboard.press('Escape');assert button.evaluate('e=>e===document.activeElement')
    assert net.evaluate('e=>e.inert')
    p.locator('.service-copy').hover()
    p.mouse.wheel(0,510)
    p.wait_for_function("document.querySelector('.page:not([inert])').scrollTop>100")
    check(p,'services')
    assert active.locator('.edition-chapter .brand-cell').count()==25
    assert active.locator('.edition-chapter .episode').count()==5
    active.locator('.brand-filter select').select_option('video')
    assert active.locator('.brand-cell:visible').count()==6
    active.locator('.brand-filter select').select_option('all')
    p.locator('.main-nav a[href="#home"]').click()
    # Extra content on *every* face, including short ones, is immediately scrollable.
    for face in order:
        panel=p.locator(f'.page[data-page="{face}"]')
        panel.evaluate("e=>{const x=document.createElement('div');x.style.height='2300px';e.append(x)}")
    p.mouse.move(250,250)
    for i,face in enumerate(order):
        check(p,face)
        assert active.evaluate('e=>e.scrollTop')==0
        active.evaluate('e=>e.scrollTop=e.scrollHeight-e.clientHeight-105')
        p.wait_for_timeout(225)
        p.mouse.wheel(0,360)
        p.wait_for_function("e=>{let p=document.querySelector('.page:not([inert])');return p.scrollHeight-p.clientHeight-p.scrollTop<2}")
        p.mouse.wheel(0,65);p.wait_for_timeout(45);p.mouse.wheel(0,23)
        check(p,face)
        p.wait_for_timeout(215);p.mouse.wheel(0,110)
        check(p,order[min(i+1,5)])
    active.evaluate('e=>e.scrollTop=0');p.wait_for_timeout(220);p.mouse.wheel(0,-110)
    check(p,'join')
    assert active.evaluate('e=>e.scrollHeight-e.clientHeight-e.scrollTop')<=1
    # Real touch input: scroll inside the sheet, then a fresh swipe at its end.
    phone=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce')
    ready(phone,'team')
    tog=phone.locator('.cube-toggle');mobile_map=phone.locator('.mini')
    tog.tap();assert not mobile_map.evaluate('e=>e.inert')
    mobile_map.locator('[href="#events"]').tap();check(phone,'events')
    assert mobile_map.evaluate('e=>e.inert')
    tog.tap();phone.locator('.event-photo').tap();assert mobile_map.evaluate('e=>e.inert')
    cdp=phone.context.new_cdp_session(phone)
    def swipe():
        for i in range(10):
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart' if i==0 else 'touchMove','touchPoints':[{'x':135,'y':610-i*22}]})
            phone.wait_for_timeout(18)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    swipe();check(phone,'events')
    panel=phone.locator('.page:not([inert])')
    assert panel.evaluate('e=>e.scrollTop')>80
    phone.wait_for_timeout(300)
    panel.evaluate('e=>e.scrollTop=e.scrollHeight-150-e.clientHeight')
    swipe();check(phone,'events');phone.wait_for_timeout(350)
    assert panel.evaluate('e=>e.scrollHeight-e.clientHeight-e.scrollTop')<=1
    swipe();check(phone,'join')
    for width,height in [(320,568),(390,844),(768,1024),(844,390),(1280,720),(1920,1080)]:
        phone.set_viewport_size({'width':width,'height':height})
        for face in order:
            phone.locator(f'.main-nav [href="#{face}"]').tap()
            assert panel.evaluate('e=>e.scrollWidth<=e.clientWidth+1'),(width,face)
        assert phone.locator('.roster .person-intro').first.evaluate('e=>parseFloat(getComputedStyle(e).fontSize)')>=16
    assert not errors,errors
    print('Verified six continuous sheets, native wheel and touch, momentum at the boundary, forward/reverse tour, real content and filters, 320–1920px layouts, six-cell geometry, hover, touch, keyboard and Escape.')
    browser.close()
