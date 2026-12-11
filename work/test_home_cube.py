from pathlib import Path
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright
import io
import base64

work = Path(__file__).resolve().parent
url = 'http://127.0.0.1:48731/'
errors = []

def shot(locator):
    url = locator.evaluate("c => c.toDataURL()")
    rgba = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGBA')
    bg = Image.new('RGB',rgba.size,'#f7f6f2')
    bg.paste(rgba,mask=rgba.getchannel('A'))
    return bg

def difference(a,b):
    return sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)

def state(p,mode,done=True):
    p.locator(f'.cube-bench[data-material="{mode}"]').wait_for()
    if done:
        p.wait_for_selector('.cube-bench[data-transition]',state='detached')

def ready(p):
    p.on('pageerror',lambda err: errors.append(str(err)))
    p.on('console',lambda msg: errors.append(msg.text) if msg.type=='error' else None)
    p.goto(url)
    p.locator('#arrival').wait_for(state='detached')
    p.locator('.cube-input').scroll_into_view_if_needed()
    box=p.locator('.cube-input').bounding_box()
    return box['x']+box['width']*.49,box['y']+box['height']*.53

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    p=b.new_page(viewport={'width':1440,'height':900})
    x,y=ready(p)
    canvas=p.locator('.cube-input canvas')
    assert not p.locator('.cube-bench').inner_text().strip()
    assert p.locator('.cube-satellite').count()==2
    assert p.locator('.home-copy .topic-picks').count()==1
    assert not p.locator('.cube-bench button,.cube-bench a,.orbit-line').count()
    assert p.locator('.cube-bench canvas').count()==3
    orbit=p.locator('.cube-satellite').first
    first_phase=orbit.evaluate('c=>c.getAnimations()[0].effect.getKeyframes()[0].transform')
    first_pos=orbit.bounding_box()
    p.wait_for_timeout(600)
    assert orbit.bounding_box()!=first_pos
    p.screenshot(path=work/'rounded-home-desktop.png')
    p.mouse.click(x,y);state(p,'ink');p.wait_for_timeout(520)
    p.mouse.click(x,y);state(p,'ink');p.wait_for_timeout(520)
    baseline=shot(canvas)
    p.mouse.dblclick(x,y)
    state(p,'glass',False)
    p.wait_for_timeout(490)
    assert p.locator('.cube-bench').get_attribute('data-transition')=='ripple'
    ripple=shot(canvas);ripple.save(work/'cube-ripple.png')
    state(p,'glass')
    glass=shot(canvas);glass.save(work/'cube-glass.png')
    p.wait_for_timeout(680)
    assert difference(glass,shot(canvas))>1.5
    assert difference(ripple,baseline)>8 and difference(glass,baseline)>40
    p.screenshot(path=work/'homepage-lit.png')
    p.mouse.dblclick(x,y);state(p,'ink')
    assert difference(baseline,shot(canvas))<1
    for dx,dy in [(200,0),(0,170)]:
        p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+dx,y+dy,steps=18);p.mouse.up()
        p.wait_for_timeout(650);state(p,'ink')
        assert difference(baseline,shot(canvas))>8
    p.mouse.dblclick(x,y);state(p,'glass')
    p.locator('.topic-picks button').nth(2).click()
    assert '报价与交付' in p.locator('.topic-note').inner_text()
    p.locator('.cube-input').focus();p.keyboard.press('ArrowUp');p.keyboard.press('Enter')
    state(p,'glass');p.keyboard.press('Enter')
    state(p,'ink')
    assert p.locator('.mini [aria-current]').get_attribute('href')=='#home'
    p.locator('.topic-picks button').first.click();p.wait_for_timeout(800)
    assert difference(baseline,shot(canvas))<1
    p.reload()
    p.locator('#arrival').wait_for();p.locator('#arrival').wait_for(state='detached')
    state(p,'ink')
    assert orbit.evaluate('c=>c.getAnimations()[0].effect.getKeyframes()[0].transform')!=first_phase
    m=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2,reduced_motion='reduce')
    mx,my=ready(m)
    m.screenshot(path=work/'rounded-home-mobile.png',scale='css')
    m.touchscreen.tap(mx,my);state(m,'ink');m.touchscreen.tap(mx,my);state(m,'glass')
    assert difference(shot(m.locator('.cube-input canvas')),shot(m.locator('.cube-input canvas')))<1
    assert m.locator('.cube-satellite').first.evaluate('c=>c.getAnimations()[0].playState')=='paused'
    m.locator('.main-nav [href="#team"]').tap();m.locator('.main-nav [href="#home"]').tap()
    state(m,'glass')
    assert not errors,errors
    print('Passed three cubes without controls, mouse and touch, ripple, living light, rotation, reload and reduced motion.')
    b.close()
