from pathlib import Path
from playwright.sync_api import sync_playwright

url = 'http://127.0.0.1:48731/'
order = ['home', 'services', 'team', 'events', 'join', 'story']
chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=chrome)
    p = browser.new_page(viewport={'width': 1280, 'height': 800})
    errors = []
    p.on('pageerror',lambda exc: errors.append(str(exc)))
    def check(face):
        p.wait_for_function("id=>document.querySelector('.main-nav [aria-current]').dataset.target===id",arg=face,timeout=1600)
        assert p.locator('.mini [aria-current]').get_attribute('href')=='#'+face
        assert p.locator('.page:not([inert])').get_attribute('data-page')==face
    def step(delta,face):
        p.locator('.page:not([inert])').evaluate('(e,d)=>e.scrollTop=d>0?e.scrollHeight:0',delta)
        p.wait_for_timeout(220)
        p.mouse.wheel(0,delta)
        check(face)
    def synthetic(y, mode=0, **kw):
        return p.evaluate("""args=>{const e=new WheelEvent('wheel',{bubbles:true,cancelable:true,...args});
        document.querySelector('main').dispatchEvent(e);return e.defaultPrevented;}""",dict(deltaY=y,deltaMode=mode,**kw))
    p.goto(url+'#home')
    p.locator('#arrival').wait_for(state='detached',timeout=6500)
    p.mouse.move(500,370)
    start_len=p.evaluate('history.length')
    for face in order[1:]:
        step(120,face)
    step(120,'story')
    assert p.evaluate('history.length') == start_len + 5
    for face in reversed(order[:-1]):
        step(-120,face)
    step(-120,'home')
    p.wait_for_timeout(250)
    # One physical gesture can deliver a high initial delta followed by a long tail.
    for d in [70,90,70,50,29,22,14,10,7,5,3,2,1]:
        p.mouse.wheel(0,d);p.wait_for_timeout(45)
    check('services')
    # Reverse promptly, without waiting for the animation or its burst timeout.
    p.mouse.wheel(0,-60);check('home')
    p.wait_for_timeout(220)
    for d in [1,2,3,4]:
        synthetic(d)
    check('services')
    p.wait_for_timeout(210)
    assert synthetic(1,mode=1);check('team')
    p.wait_for_timeout(210)
    assert synthetic(1,mode=2);check('events')
    p.wait_for_timeout(210)
    for kw in [dict(ctrlKey=True),dict(metaKey=True),dict(shiftKey=True),dict(altKey=True),dict(deltaX=180)]:
        assert not synthetic(110,**kw)
    check('events')
    p.locator('.mini a[href="#team"]').click()
    step(120,'events')
    p.go_back();check('team')
    step(-90,'services')
    p.locator('.main-nav a[href="#story"]').click()
    check('story')
    step(-90,'join')
    # The offline copy resolves the order from the hash, including a deep link.
    uri=(Path(__file__).resolve().parent.parent/'outputs/六面交互原型/index.html').as_uri()
    p.goto(uri+'#events');check('events')
    p.emulate_media(reduced_motion='reduce')
    step(120,'join')
    assert p.locator('.camera').evaluate('e=>e.getAnimations().length')==0
    assert not errors,errors
    print('Passed forward and reverse routes, both boundaries, single-history-entry per step, inertia, direction reversal, native wheel input, unit modes, modifiers, direct navigation, browser back and offline reduced motion.')
    browser.close()
