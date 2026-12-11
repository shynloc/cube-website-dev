import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    size={'width':1200,'height':800}
    ctx=browser.new_context(viewport=size,record_video_dir=work/'nav-capture',record_video_size=size,reduced_motion='reduce')
    page=ctx.new_page()
    page.goto('http://127.0.0.1:48731/?v=reading-cube#team')
    page.locator('#arrival').wait_for(state='detached')
    page.evaluate('document.fonts.ready')
    page.mouse.move(100,140)
    page.emulate_media(reduced_motion='no-preference')
    page.wait_for_function("getComputedStyle(document.querySelector('.cube-eyes')).opacity > .98",timeout=8000)
    page.wait_for_timeout(500)
    crop={'x':948,'y':563,'width':252,'height':219}
    page.screenshot(path=work/'nav-eyes.png',clip=crop)
    page.wait_for_timeout(1500)
    box=page.locator('.cube-toggle').bounding_box()
    page.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2)
    page.wait_for_timeout(680)
    page.locator('.mini [data-target="story"]').hover()
    page.wait_for_timeout(1000)
    page.mouse.move(530,260)
    page.wait_for_timeout(1750)
    assert page.locator('.mini').evaluate('e=>e.inert')
    video=page.video
    ctx.close()
    raw=video.path();browser.close()
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-sseof','-10.45','-i',str(raw),
    '-vf','crop=336:252:864:548,scale=672:504:flags=lanczos','-an','-c:v','libx264','-crf','18',
    '-pix_fmt','yuv420p','-movflags','+faststart',str(work/'reading-cube-preview.mp4')],check=True)
