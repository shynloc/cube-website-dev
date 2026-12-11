from io import BytesIO
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
url='http://127.0.0.1:48731/?v=liquid-night#team'
people=json.loads((work/'people.json').read_text(encoding='utf-8'))
errors=[]

def ready(page):
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto(url)
    page.locator('#arrival').wait_for(state='detached')
    page.locator('.roster').evaluate('async el=>{await document.fonts.ready;await Promise.all([...el.querySelectorAll("img")].map(i=>i.decode()))}')

def shot(el):
    return Image.open(BytesIO(el.screenshot())).convert('RGB')

def center(image):
    w,h=image.size
    return image.crop((w//4,h//4,3*w//4,3*h//4))

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    desktop=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    ready(desktop)
    assert desktop.locator('.host-grid .roster-portrait').count()==3
    assert desktop.locator('.mentor-grid .roster-portrait').count()==10
    assert desktop.locator('.mentor-grid .invitation-slot:last-child').count()==1
    assert desktop.locator('.roster-caption a').all_text_contents()==[p['name'] for p in people]
    assert desktop.locator('.roster-portrait').evaluate_all("""els=>els.every(btn=>{
      const name=btn.closest('li').querySelector('[data-person]').dataset.person;
      const reference=document.querySelector('#read-people').content.querySelector('#person-'+name+' img');
      const im=btn.querySelector('.face-photo');
      return im.src===reference.src && im.naturalWidth>0 && getComputedStyle(im).opacity==='1' && getComputedStyle(im).filter==='none';
    })""")
    hero=desktop.locator('.host-grid .roster-portrait').first
    desktop.mouse.move(1,1)
    base=center(shot(hero))
    assert sum(max(pixel)-min(pixel)>35 for pixel in base.getdata())>base.width*base.height*.25
    assert desktop.locator('.roster .person-intro').all_text_contents()==[p['intro'] for p in people]
    assert desktop.locator('.roster .roster-x').evaluate_all('a=>a.map(x=>x.href)')==[p['url'] for p in people]
    desktop.locator('.host-grid .person-intro').first.hover()
    assert not ImageChops.difference(base,center(shot(hero))).getbbox()
    assert desktop.locator('.roster-card.is-lit').count()==1
    desktop.mouse.move(1,1)
    assert not ImageChops.difference(base,center(shot(hero))).getbbox()
    assert not desktop.locator('.roster [aria-pressed],.roster .portrait-print').count()
    desktop.locator('.roster [data-person="RaiseInAU"]').click()
    desktop.locator('.folio-reader[open] #person-RaiseInAU').wait_for()
    assert desktop.locator('#person-RaiseInAU').evaluate('e=>e.getBoundingClientRect().bottom<=document.querySelector(".reader-scroll").getBoundingClientRect().bottom+1')
    desktop.keyboard.press('Escape')
    desktop.wait_for_function("()=>!document.querySelector('.folio-reader').open")
    assert desktop.evaluate("()=>document.activeElement.dataset.person==='RaiseInAU'")
    desktop.locator('.page[data-page="team"]').evaluate('e=>e.scrollTop=0')
    desktop.mouse.move(1,1)
    hero.hover(position={'x':38,'y':53})
    desktop.screenshot(path=work/'roster-desktop.png')
    for width,count in [(1920,5),(1280,5),(1024,4),(768,3),(570,2),(390,2),(320,2)]:
        desktop.set_viewport_size({'width':width,'height':800})
        assert desktop.locator('.mentor-grid').evaluate('e=>getComputedStyle(e).gridTemplateColumns.split(" ").length')==count
        assert desktop.locator('.page[data-page="team"]').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    phone=browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce')
    ready(phone)
    tile=phone.locator('.mentor-grid .roster-portrait').nth(8)
    tile.scroll_into_view_if_needed()
    original=center(shot(tile))
    tile.tap()
    assert phone.url.endswith('#team') and not ImageChops.difference(original,center(shot(tile))).getbbox()
    panel=phone.locator('.page[data-page="team"]')
    panel.evaluate('e=>e.scrollTop=0')
    first=phone.locator('.host-grid .roster-portrait').first
    phone.locator('.host-grid .person-intro').first.tap()
    phone.screenshot(path=work/'roster-mobile.png')
    box=first.bounding_box();sx=box['x']+box['width']/2;sy=box['y']+box['height']/2
    cdp=phone.context.new_cdp_session(phone)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':sx,'y':sy}]})
    for i in range(1,9):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':sx,'y':sy-i*13}]})
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    assert panel.evaluate('e=>e.scrollTop')>35 and phone.url.endswith('#team')
    assert not errors,errors
    browser.close()
print('Verified 13 original portraits always visible, unchanged image pixels through hover/leave/touch, biographies, X links, swipe, profile return and 2–5 mentor columns.')
