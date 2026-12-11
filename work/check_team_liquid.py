from io import BytesIO
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
url='http://127.0.0.1:48731/?v=liquid-night'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    page=browser.new_page(viewport={'width':1440,'height':900})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'#home')
    page.locator('#arrival').wait_for(state='detached')
    film=page.locator('.liquid-film')
    assert not film.get_attribute('src')
    page.locator('.main-nav a[href="#team"]').click()
    page.wait_for_function("document.querySelector('.liquid-film').currentTime>.75")
    page.wait_for_timeout(800)
    assert film.evaluate('v=>v.loop && v.muted && v.videoWidth===600 && !v.paused')
    def background():
        return Image.open(BytesIO(page.screenshot(clip={'x':903,'y':122,'width':378,'height':75}))).convert('RGB')
    a=background()
    page.wait_for_timeout(1700)
    b=background()
    delta=sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3
    assert delta>3,delta
    page.emulate_media(reduced_motion='reduce')
    page.wait_for_function("document.querySelector('.liquid-film').paused")
    page.wait_for_timeout(200)
    still=background()
    page.wait_for_timeout(600)
    assert not ImageChops.difference(still,background()).getbbox()
    page.emulate_media(reduced_motion='no-preference')
    page.wait_for_function("!document.querySelector('.liquid-film').paused")
    page.locator('.main-nav a[href="#events"]').click()
    assert film.evaluate('v=>v.paused')
    mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    mobile.goto((work.parent/'outputs/六面交互原型/index.html').as_uri()+'#team')
    mobile.locator('#arrival').wait_for(state='detached')
    mobile.wait_for_function("document.querySelector('.liquid-film').currentTime>.3")
    panel=mobile.locator('.page[data-page="team"]')
    panel.evaluate('e=>e.scrollTop=e.scrollHeight')
    panel_rect=panel.bounding_box(); film_rect=mobile.locator('.liquid-film').bounding_box()
    assert film_rect['y']<=panel_rect['y']+1 and film_rect['y']+film_rect['height']>=panel_rect['y']+panel_rect['height']-1
    assert not errors,errors
    print(f'Flow visible in two live frames (mean RGB difference {delta:.1f}); static reduced-motion frame, covered scrolled mobile viewport, offline playback, and inactive-face pause verified.')
    browser.close()
