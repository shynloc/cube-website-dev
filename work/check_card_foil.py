from io import BytesIO
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

work = Path(__file__).resolve().parent
url = 'http://127.0.0.1:48731/?v=liquid-night#team'
previous = (work/'before-liquid-night.html').as_uri() + '#team'
chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
layout = """() => [...document.querySelectorAll('.roster-intro,.roster-heading,.roster-card,.glass-person,.roster-portrait,.roster-caption,.person-intro,.roster-x,.invitation-slot')].map(e=>{
  const b=e.getBoundingClientRect();
  return [e.className,e.textContent.trim(),b.x,b.y,b.width,b.height];
})"""

def ready(page, address):
    page.goto(address)
    page.locator('#arrival').wait_for(state='detached')
    page.evaluate('document.fonts.ready')
    page.locator('.roster').evaluate("e=>Promise.all([...e.querySelectorAll('img')].map(i=>i.decode()))")

def frame(card):
    return Image.open(BytesIO(card.screenshot())).convert('RGB')

def raster_difference(a,b):
    return sum(ImageStat.Stat(ImageChops.difference(a,b)).mean) / 3

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=chrome)
    old = b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    page = b.new_page(viewport={'width':1440,'height':900})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    ready(old,previous)
    ready(page,url)
    for width,height in [(390,844),(768,1024),(1440,900)]:
        for tab in [old,page]:
            tab.set_viewport_size({'width':width,'height':height})
            tab.mouse.move(2,2)
        assert page.evaluate(layout)==old.evaluate(layout),(width,height)
    # Isolate the moving foil from the independently animated backdrop.
    page.locator('.liquid-film').evaluate('e=>e.pause()')
    first=page.locator('.host-grid .roster-card').first
    surface=first.locator('.glass-person')
    box=first.bounding_box()
    neutral=frame(first)
    def sample(u,v):
        page.mouse.move(box['x']+box['width']*u,box['y']+box['height']*v)
        page.wait_for_timeout(280)
        return surface.evaluate("""e=>{
          const m=new DOMMatrix(getComputedStyle(e).transform),f=e.querySelector('.person-foil');
          return [m.m13,m.m23,getComputedStyle(f).opacity,getComputedStyle(f,'::before').transform,
            getComputedStyle(e.querySelector('.face-photo')).opacity]
        }""")
    left=sample(.12,.16)
    right=sample(.87,.79)
    assert left[0]*right[0]<0 and left[1]*right[1]<0,(left,right)
    assert left[2]=='1' and right[2]=='1' and left[3]!=right[3] and left[4]==right[4]=='1'
    with_foil=frame(first)
    off=page.add_style_tag(content='.person-foil{visibility:hidden!important}')
    without=frame(first)
    assert raster_difference(with_foil,without)>1.5
    off.evaluate('e=>e.remove()')
    page.screenshot(path=work/'silver-foil-active.png')
    page.mouse.move(2,2)
    page.wait_for_timeout(360)
    assert not page.locator('.roster-card.is-lit').count()
    assert surface.evaluate("e=>getComputedStyle(e).transform")=='none'
    assert raster_difference(neutral,frame(first))<.5
    page.emulate_media(reduced_motion='reduce')
    still=sample(.78,.8)
    assert still[0]==still[1]==0 and still[4]=='1'
    assert 'matrix(1, 0, 0, 1, 0, 0)' in still[3] or still[3]=='none',still
    assert not errors,errors
    print('Layout identical at three widths. Both tilt axes reverse, the reflection changes position and pixels, the portrait lights, the resting frame is restored, and reduced motion is stationary.')
    b.close()
