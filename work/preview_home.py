from pathlib import Path
import subprocess
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
size={'width':1280,'height':800}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    context=browser.new_context(viewport=size,record_video_dir=work/'preview-take',record_video_size=size)
    page=context.new_page()
    page.goto('http://127.0.0.1:48731/')
    page.locator('#arrival').wait_for(state='detached')
    page.wait_for_timeout(670)
    field=page.locator('.cube-input').bounding_box()
    x=field['x']+field['width']*.48
    y=field['y']+field['height']*.55
    page.mouse.move(x,y)
    page.mouse.down()
    for i in range(1,22):
        page.mouse.move(x+1.7*i,y-.55*i)
        page.wait_for_timeout(16)
    page.wait_for_timeout(120)
    page.mouse.up()
    page.wait_for_timeout(400)
    page.mouse.click(x,y,click_count=3,delay=45)
    page.locator('.cube-bench[data-material="glass"]').wait_for()
    page.wait_for_timeout(3300)
    page.mouse.move(x,y)
    page.mouse.down()
    for i in range(1,36):
        page.mouse.move(x-2.2*i,y+.71*i)
        page.wait_for_timeout(16)
    page.mouse.up()
    page.wait_for_timeout(1200)
    video=page.video
    context.close()
    raw=video.path()
    browser.close()
out=work.parent/'outputs'/'六面交互原型'/'首页开场与点亮演示.mp4'
subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-an','-vcodec','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','18','-movflags','+faststart',str(out)],check=True)
subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height,duration','-of','csv=p=0',str(out)],check=True)
