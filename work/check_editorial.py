from pathlib import Path
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
url='http://127.0.0.1:48731/?v=editorial#home'
local=(work.parent/'outputs/六面交互原型/index.html').as_uri()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    p=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto(url)
    p.locator('#arrival').wait_for(state='detached')
    p.evaluate('document.fonts.ready')
    client=p.context.new_cdp_session(p)
    client.send('DOM.enable');client.send('CSS.enable')
    root=client.send('DOM.getDocument')['root']['nodeId']
    node=client.send('DOM.querySelector',{'nodeId':root,'selector':'.headline-line strong'})['nodeId']
    used_fonts=client.send('CSS.getPlatformFontsForNode',{'nodeId':node})['fonts']
    print('Headline fonts',used_fonts,flush=True)
    assert any(f['isCustomFont'] and f['glyphCount']>=2 for f in used_fonts)
    for w,h in [(1440,900),(1280,720),(1024,768),(768,1024),(661,900),(660,820),(390,844),(375,667),(320,568),(844,390)]:
        p.set_viewport_size({'width':w,'height':h});p.wait_for_timeout(60)
        if w in [1440,390,320,844]:p.screenshot(path=work/f'editorial-{w}.png')
        metrics=p.evaluate("""()=>{
          const el=document.querySelector('[data-page="home"]'),block=document.querySelector('.home-copy').getBoundingClientRect();
          const words=[...document.querySelectorAll('.headline-line > *')].map(e=>e.getBoundingClientRect());
          return [el.scrollWidth-el.clientWidth,el.scrollHeight-el.clientHeight,Math.round(Math.max(...words.map(r=>r.right))-block.right),
            Math.round(document.querySelector('.home-copy').getBoundingClientRect().height)]
        }""")
        print(w,h,metrics,flush=True)
        assert metrics[0]<=1 and metrics[2]<=1
    p.set_viewport_size({'width':1440,'height':900})
    for i in [1,2,0]:
        btn=p.locator('.topic-picks button').nth(i);btn.click();assert btn.get_attribute('aria-pressed')=='true'
    for anchor,target in [('.team-home','team'),('.join-home','join')]:
        p.locator(anchor).click();p.wait_for_url('**/#'+target if '?' not in p.url else '**#'+target)
        p.locator('.mini a[href="#home"]').click()
    p.context.set_offline(True);p.goto(local+'#home');p.locator('#arrival').wait_for(state='detached')
    assert p.evaluate('document.fonts.check(\'760 34px "Lifang Editorial"\', "市场")')
    assert not errors,errors
    browser.close()
