from itertools import permutations
from pathlib import Path
from playwright.sync_api import sync_playwright

work = Path(__file__).resolve().parent
url = 'http://127.0.0.1:48731/'
chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
errors = []

def active(p):
    return p.locator('.main-nav [aria-current]').get_attribute('data-target')

def at_rest(p, target):
    p.locator('#arrival').wait_for(state='detached',timeout=6500)
    p.wait_for_function("""(id) => {
        const box=document.querySelector('[data-page="'+id+'"]').getBoundingClientRect();
        const stage=document.querySelector('.stage').getBoundingClientRect();
        return !document.querySelector('.camera').getAnimations().length && Math.abs(box.left-stage.left)<1 && Math.abs(box.top-stage.top)<1;
    }""", arg=target, timeout=3500)
    assert active(p)==target
    assert p.locator('.mini [aria-current]').get_attribute('data-target') == target
    assert p.locator('.page:not([inert])').count() == 1
    assert p.locator('.page:not([inert])').get_attribute('data-page') == target

def watch(p):
    p.on('pageerror', lambda err: errors.append(str(err)))

def touch(p, cdp, dx, dy, parts=8):
    bounds=p.locator('.stage').bounding_box()
    x=bounds['width']*.45; y=bounds['y']+bounds['height']*.19
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
    for i in range(1,parts+1):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+dx*i/parts,'y':y+dy*i/parts}]})
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=chrome, headless=True)
    p=b.new_page(viewport={'width':1440,'height':900})
    watch(p)
    assert p.goto(url).status==200
    at_rest(p,'home')
    p.screenshot(path=work/'proto-desktop.png')
    # Both dimensions and the camera position are measured while it is moving.
    p.locator('.main-nav [href="#story"]').click()
    p.wait_for_timeout(95)
    dx,dy=p.locator('.camera').evaluate('e=>{const m=new DOMMatrix(getComputedStyle(e).transform);return [m.m41,m.m42]}')
    assert abs(dx)<1 and dy>0
    at_rest(p,'story')
    p.locator('.mini [href="#events"]').click()
    at_rest(p,'events')
    p.screenshot(path=work/'proto-events.png')
    p.go_back(); at_rest(p,'story')
    p.go_forward(); at_rest(p,'events')
    p.reload(); at_rest(p,'events')
    for key,id in [('ArrowLeft','team'),('ArrowLeft','home'),('ArrowDown','join'),('ArrowUp','home'),('ArrowLeft','services')]:
        p.keyboard.press(key);at_rest(p,id)
    p.locator('.main-nav [href="#story"]').click();p.wait_for_timeout(55)
    p.locator('.mini [href="#events"]').click();p.wait_for_timeout(60)
    p.locator('.mini [href="#home"]').click();at_rest(p,'home')
    p.locator('.join-home').click();at_rest(p,'join')
    p.locator('.wordmark').click();at_rest(p,'home')
    ids=p.locator('.main-nav a').evaluate_all('els=>els.map(e=>e.dataset.target)')
    p.emulate_media(reduced_motion='reduce')
    for a,c in permutations(ids,2):
        p.locator(f'.main-nav [href="#{a}"]').click()
        p.locator(f'.mini [href="#{c}"]').click();at_rest(p,c)
        assert p.locator('.camera').evaluate('e=>e.getAnimations().length')==0
    local=(work.parent/'outputs/六面交互原型/index.html').as_uri()
    p.goto(local+'#team');at_rest(p,'team')
    p.locator('.mini [href="#home"]').click();at_rest(p,'home')
    p.go_back();at_rest(p,'team')
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True,is_mobile=True)
    m=ctx.new_page();watch(m);m.goto(url);at_rest(m,'home')
    m.screenshot(path=work/'proto-mobile.png')
    client=ctx.new_cdp_session(m)
    touch(m,client,0,170);at_rest(m,'story')
    m.locator('.page:not([inert])').evaluate('e=>e.scrollTop=e.scrollHeight')
    touch(m,client,0,-180);at_rest(m,'home')
    touch(m,client,-145,0);at_rest(m,'team')
    touch(m,client,-145,0);at_rest(m,'events')
    touch(m,client,-80,0);at_rest(m,'events')
    touch(m,client,18,0);at_rest(m,'events')
    m.locator('.mini [href="#join"]').tap();at_rest(m,'join')
    for w,h in [(320,568),(375,667),(390,844),(660,900),(768,1024),(844,390),(1024,768),(1440,900)]:
        m.set_viewport_size({'width':w,'height':h})
        for id in ids:
            m.goto(url+'#'+id);at_rest(m,id)
            issues=m.evaluate("""() => {
              const el=document.querySelector('.page:not([inert])');
              const head=document.querySelector('header');
              const mini=document.querySelector('.mini').getBoundingClientRect();
              return [el.scrollWidth-el.clientWidth,head.scrollWidth-head.clientWidth,mini.right-innerWidth,mini.bottom-innerHeight,el.scrollHeight-el.clientHeight];
            }""")
            assert max(issues[:4])<=1,(w,h,id,issues)
            if issues[4]>1:print('Page scroll',w,h,id,issues[4])
    b.close()
assert not errors,errors
print('Passed: actual sliding direction, interrupted jumps, 30 route pairs, history, direct links, offline file, touch drag, reduced motion and 8 viewport sizes.')
