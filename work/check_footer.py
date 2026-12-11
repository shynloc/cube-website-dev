from pathlib import Path
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
url='http://127.0.0.1:48731/?v=frosted-drawer#team'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    p=b.new_page(viewport={'width':1440,'height':900})
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url);p.locator('#arrival').wait_for(state='detached')
    drawer=p.locator('#footer-links');handle=p.locator('.footer-handle')
    assert handle.bounding_box()['height']<=34 and drawer.evaluate('e=>e.inert')
    assert p.locator('.sitemap a').count()==6 and p.locator('.friend-links a').count()==3
    assert p.locator('.bottom-dock .mini').evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'")
    height=p.locator('.stage').bounding_box()['height']
    cube=p.locator('.cube-toggle').bounding_box()
    p.mouse.move(cube['x']+cube['width']/2,cube['y']+cube['height']/2)
    p.locator('.mini a[href="#services"]').hover()
    assert drawer.evaluate('e=>e.inert')
    handle.hover()
    p.locator('.site-footer.is-open').wait_for()
    p.wait_for_timeout(320)
    p.locator('.drawer h2').first.hover()
    p.mouse.wheel(0,300)
    assert p.url.endswith('#team') and not drawer.evaluate('e=>e.inert')
    assert p.locator('.stage').bounding_box()['height']==height
    p.screenshot(path=work/'footer-open.png')
    p.mouse.move(50,20)
    p.wait_for_function('document.querySelector("#footer-links").inert')
    handle.focus();p.keyboard.press('Enter');assert handle.get_attribute('aria-expanded')=='true'
    p.keyboard.press('Tab');assert p.evaluate("document.activeElement.matches('.sitemap a')")
    p.keyboard.press('Escape');assert handle.get_attribute('aria-expanded')=='false' and handle.evaluate('e=>document.activeElement===e')
    handle.hover();p.locator('.sitemap a[href="#events"]').click()
    assert p.url.endswith('#events') and drawer.evaluate('e=>e.inert')
    p.mouse.move(cube['x']+cube['width']/2,cube['y']+cube['height']/2)
    p.locator('.mini a[href="#join"]').click()
    assert p.url.endswith('#join') and drawer.evaluate('e=>e.inert')
    m=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce')
    m.goto(url);m.locator('#arrival').wait_for(state='detached')
    m.locator('.footer-handle').tap()
    assert m.locator('.footer-handle').get_attribute('aria-expanded')=='true'
    m.locator('.sitemap a[href="#story"]').tap()
    assert m.url.endswith('#story') and m.locator('#footer-links').evaluate('e=>e.inert')
    m.locator('.footer-handle').tap();m.locator('.footer-handle').tap()
    assert m.locator('#footer-links').evaluate('e=>e.inert')
    assert not errors,errors
    b.close()
print('Verified hover drawer, uninterrupted stage, mouse leave, keyboard/Escape, touch, site map, external resources and floating six-face navigation.')
