from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
from io import BytesIO

src=Path(r"C:\Users\jintaothom\Downloads\AI3_Community_Demo.html")
work=Path(__file__).parent
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    p=b.new_page(viewport={"width":1440,"height":920},reduced_motion="reduce")
    errors=[]; p.on("pageerror",lambda e: errors.append(str(e)))
    p.goto(src.as_uri())
    full=Image.new("RGB",(1080,870),"#eae9e6")
    draw=ImageDraw.Draw(full)
    for i,key in enumerate(["#home","#about","#team",".manifesto","#services","#join"]):
        node=p.locator(key)
        node.evaluate("e=>e.scrollIntoView({block:'start',behavior:'instant'})")
        if key=="#team":
            p.locator(".team-card").first.locator(".portrait").hover()
            p.wait_for_timeout(300)
        if key=="#services":
            p.locator(".service").first.hover()
        shot=Image.open(BytesIO(node.screenshot())).convert("RGB")
        shot.thumbnail((530,260))
        x,y=i%2*540,i//2*290
        full.paste(shot,(x+(540-shot.width)//2,y))
        draw.text((x+12,y+262),key,fill="#222222")
    full.save(work/"demo-source-sheet.jpg",quality=90)
    p.locator("#team-next").click()
    print("Desktop team first click:",p.locator("#team-count").inner_text(),p.locator("#team-strip").evaluate("e=>[e.scrollLeft,e.scrollWidth-e.clientWidth]"))
    for i in range(6):
        p.locator('[data-service]').nth(i).click()
        title=p.locator('#service-title').inner_text()
        assert p.locator('#service-items li').count()==3
        p.locator('#service-join').click();assert p.locator('#interest').input_value()==title
        p.keyboard.press('Escape')
    p.locator('[data-join]').first.click()
    p.locator('[name=name]').fill('本地验证');p.locator('[type=submit]').click()
    print('Form:',p.locator('#form-result').inner_text())
    print('Desktop errors:',errors)
    m=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce')
    m.goto(src.as_uri())
    m.locator('.menu-toggle').tap();print('Mobile menu:',m.locator('.menu-toggle').get_attribute('aria-expanded'))
    m.locator('.nav-links a[href="#team"]').tap()
    card=m.locator('.team-card').first
    card.locator('.portrait').tap()
    m.wait_for_timeout(600)
    print('Touch tap 1 radius:',card.locator('.portrait').evaluate("p=>getComputedStyle(p).getPropertyValue('--r')"))
    card.locator('.portrait').tap();m.wait_for_timeout(600)
    print('Touch tap 2 radius:',card.locator('.portrait').evaluate("p=>getComputedStyle(p).getPropertyValue('--r')"))
    print('Mobile card width / strip:',card.evaluate('e=>[e.clientWidth,e.parentElement.clientWidth]'))
    b.close()
