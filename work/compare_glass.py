from pathlib import Path
import base64, io, math
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
old=Path('D:/AI³立方VI设计/六面交互原型/index.html')
new=work.parent/'outputs/六面交互原型/index.html'
def sample(c):
    data=c.evaluate('e=>e.toDataURL().split(",")[1]')
    return Image.open(io.BytesIO(base64.b64decode(data))).convert('RGBA')
def mean_light(im):
    return ImageStat.Stat(im.convert('L'),im.getchannel('A').point(lambda a:255 if a>250 else 0)).mean[0]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    p=b.new_page(viewport={'width':1250,'height':800},reduced_motion='reduce')
    levels=[]
    for source in (old,new):
        p.goto(source.as_uri());p.locator('#arrival').wait_for(state='detached')
        c=p.locator('.cube-input canvas'); box=c.bounding_box()
        x=box['x']+box['width']*.5;y=box['y']+box['height']*.48
        p.mouse.click(x,y,click_count=3)
        p.wait_for_function("document.querySelector('.cube-bench').dataset.material==='glass'")
        p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        im=sample(c);levels.append(mean_light(im))
        im.crop(im.getbbox()).save(work/('glass-current.png' if source==new else 'glass-before.png'))
    print('Mean opaque glass luminance (0-255):',*[round(v,1) for v in levels])
    assert levels[1]>levels[0]+22
    p.mouse.click(x,y,click_count=3)
    gain=1.65/max(64,min(box['width']*.204,box['height']*.236))
    pitch=-math.atan(1/math.sqrt(2));yaw=-math.pi/4;marks=[]
    for pp,yy in [(0,-math.pi/2),(math.pi/2,0)]:
        p.mouse.move(x,y);p.mouse.down()
        p.mouse.move(x+(yy-yaw)/gain,y-(pp-pitch)/gain,steps=16);p.mouse.up()
        p.wait_for_timeout(150);im=sample(c)
        image=im.convert('L').point(lambda a:255 if a>175 else 0)
        marks.append(image.crop(image.getbbox()).resize((128,128)))
        pitch,yaw=pp,yy
    err=ImageStat.Stat(ImageChops.difference(*marks)).mean[0]/255
    print('Relative difference between right and bottom lettering:',round(err,3))
    assert err<.06
    b.close()
