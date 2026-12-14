"""Check both the native reading flow and direct navigation on the eight-page canvas."""
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]
person_count=len(json.loads((root/'work'/'people.json').read_text(encoding='utf-8')))
url = sys.argv[1] if len(sys.argv) > 1 else (root/'outputs/六面交互原型/index.html').as_uri()
order = ['home', 'team', 'services', 'events', 'events/space', 'join', 'story', 'content', 'tech']
names = ['首页', '团队', '活动', '加入', '故事', '商业', '内容', '技术']
nav_labels = ['社区愿景', '主理人与导师', '社群子品牌', '线下活动', 'Space 回放', '加入社群']
active = '.page:not([inert])'
errors = []

def ready(page, face):
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(url+'#'+face)
    page.locator('#arrival').wait_for(state='detached')
    check(page,face)

def check(page,face):
    page.wait_for_function("f=>document.querySelector('.page:not([inert])')?.dataset.page===f",arg=face.split('/')[0],timeout=3500)
    expected=['#'+face] if '#'+face in ('#home','#team','#events','#events/space','#join','#services') else []
    assert page.locator('.cube-menu a[aria-current]').evaluate_all('links=>links.map(a=>a.hash)')==expected

def follow_link(page, face, touch=False):
    link=page.locator(f'.main-nav [href="#{face}"]')
    if not link.count():
        page.goto(url+'#'+face)
    elif touch:
        link.tap()
    else:
        link.click()


def geometry(page):
    page.wait_for_function("document.querySelector('.cube-toggle').getAttribute('aria-expanded')==='true'")
    links=page.locator('.cube-menu a')
    assert links.all_text_contents()==nav_labels
    assert links.evaluate_all('links=>links.map(a=>a.hash)')==page.locator('.main-nav a').evaluate_all('links=>links.map(a=>a.hash)')
    menu=page.locator('.cube-menu').bounding_box()
    width,height=page.viewport_size.values()
    assert menu['x']>=0 and menu['y']>=0 and menu['x']+menu['width']<=width+1 and menu['y']+menu['height']<=height+1
    assert links.evaluate_all("links=>links.every((link,i)=>i===0 || link.offsetTop>=links[i-1].offsetTop+44)")


def edge(page, direction):
    page.locator(active).evaluate('(e,d)=>e.scrollTop=d>0?e.scrollHeight:0',direction)

def swipe(page,cdp,x,y,dx,dy):
    for i in range(11):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart' if i==0 else 'touchMove',
                 'touchPoints':[{'x':x+dx*i/10,'y':y+dy*i/10}]})
        page.wait_for_timeout(19)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    p=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    ready(p,'home')
    assert p.locator('.wordmark').inner_text()=='AI立方'
    assert p.locator('.wordmark .brand-tile').evaluate('e=>getComputedStyle(e).backgroundSize')=='contain'
    assert p.locator('.main-nav a').evaluate_all("links=>links.map(a=>a.getAttribute('aria-label'))")==nav_labels
    assert p.locator('.sitemap a').all_text_contents()==nav_labels+['我们的故事']
    assert p.locator('meta[name="application-version"]').get_attribute('content')=='1.1-beta'
    net=p.locator('.cube-menu')
    toggle=p.locator('.cube-toggle')
    hit=toggle.bounding_box()
    p.mouse.move(hit['x']+hit['width']/2,hit['y']+hit['height']/2)
    assert not net.evaluate('e=>e.hidden')
    geometry(p)
    p.mouse.move(150,200)
    p.wait_for_timeout(300)
    assert net.evaluate('e=>e.hidden')
    toggle.focus();p.keyboard.press('Enter')
    assert p.evaluate("document.activeElement.hash==='#home'")
    p.keyboard.press('Escape')
    assert net.evaluate('e=>e.hidden') and toggle.evaluate('e=>e===document.activeElement')
    p.mouse.move(hit['x']+hit['width']/2,hit['y']+hit['height']/2)
    net.locator('[href="#services"]').click()
    check(p,'services')
    assert net.evaluate('e=>e.hidden')
    follow_link(p,'tech');check(p,'tech')
    for case in ('training','research','support'):
        p.locator(f'.lab-switch label[for="lab-{case}"]').click()
        assert p.locator('.lab-sheet:visible').get_attribute('data-case')==case
    for face in order:
        follow_link(p,face)
        check(p,face)
        if face in ('content','tech'):
            artwork=p.locator(active+' .chapter-art')
            artwork.evaluate('image=>image.decode()')
            assert artwork.evaluate('image=>image.naturalWidth>=1000 && image.alt.length>0')
    assert p.locator('.press-desk article').count()==3
    assert p.locator('.press-cover a').get_attribute('href').startswith('https://')
    assert p.locator('#title-services').inner_text()=='社群子品牌'
    assert p.locator('[data-page="services"] .brand-cell').count()==25
    assert p.locator('[data-page="team"] .roster-portrait img').count()==person_count
    assert p.locator('[data-page="story"] .story-timeline > li').count()==4

    p.locator('.main-nav [href="#home"]').click()
    p.mouse.move(220,210)
    for path,direction in [(order,1),(list(reversed(order)),-1)]:
        for i,face in enumerate(path):
            check(p,face)
            panel=p.locator(active)
            if face=='services' and direction==1:
                panel.evaluate('e=>e.scrollTop=e.scrollHeight-e.clientHeight-106')
                p.wait_for_timeout(255);p.mouse.wheel(0,350)
                p.wait_for_function("()=>{const e=document.querySelector('.page:not([inert])');return e.scrollHeight-e.clientHeight-e.scrollTop<2}")
                p.mouse.wheel(0,45);p.wait_for_timeout(50)
                check(p,face)
            edge(p,direction);p.wait_for_timeout(235)
            p.mouse.wheel(0,120*direction)
            check(p,path[min(i+1,len(path)-1)])
    edge(p,1);p.keyboard.press('ArrowRight');check(p,'team')
    edge(p,-1);p.keyboard.press('PageUp');check(p,'home')

    phone=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce')
    ready(phone,'home')
    cdp=phone.context.new_cdp_session(phone)
    phone.locator('.cube-toggle').tap()
    phone.locator('.cube-menu a[href="#events"]').tap()
    check(phone,'events')
    swipe(phone,cdp,135,570,0,-205)
    check(phone,'events')
    assert phone.locator(active).evaluate('e=>e.scrollTop')>60
    phone.wait_for_timeout(500);edge(phone,1)
    swipe(phone,cdp,135,570,0,-205);check(phone,'events/space')
    phone.wait_for_timeout(500);edge(phone,1)
    swipe(phone,cdp,135,570,0,-205);check(phone,'join')
    phone.locator('.main-nav a[href="#home"]').tap()
    edge(phone,1);swipe(phone,cdp,255,490,-155,1);check(phone,'team')
    edge(phone,-1);swipe(phone,cdp,85,490,155,2);check(phone,'home')
    phone.evaluate("""()=>{window.hist=[];for(let k of ['pointerdown','pointerup','click','touchend','touchcancel'])document.addEventListener(k,e=>hist.push([k,e.target.className,e.clientX,e.clientY]),true)}""")
    for width,height in [(320,568),(390,844),(768,1024),(844,390),(1920,1080)]:
        phone.set_viewport_size({'width':width,'height':height})
        phone.locator('.cube-toggle').tap()
        print('width',width,phone.evaluate('''()=>({state:document.querySelector('.cube-nav').className, logs:window.hist.slice(-12), windowWidth:innerWidth, vv:visualViewport.width})'''),flush=True)
        geometry(phone)
        phone.locator('.cube-menu [href="#events/space"]').tap()
        assert phone.locator(active).get_by_role('heading',name='Space 回放').is_visible()
        follow_link(phone,'story',touch=True);check(phone,'story')
        for face in order:
            follow_link(phone,face,touch=True)
            check(phone,face)
            assert phone.locator(active).evaluate('e=>e.scrollWidth<=e.clientWidth+1'),(width,face)
    assert not errors,errors
    browser.close()
    print('Verified all eight pages, reading order in both directions, native scrolling, touch swipes, keyboard, direct map links and responsive geometry.')
