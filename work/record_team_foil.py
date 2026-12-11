import subprocess
from pathlib import Path
from time import monotonic,sleep
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
size={'width':1440,'height':900}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    ctx=browser.new_context(viewport=size,record_video_dir=work/'foil-capture',record_video_size=size,reduced_motion='reduce')
    page=ctx.new_page()
    page.goto('http://127.0.0.1:48731/?v=liquid-night#team')
    page.locator('#arrival').wait_for(state='detached')
    page.evaluate('document.fonts.ready')
    page.emulate_media(reduced_motion='no-preference')
    page.wait_for_function("document.querySelector('.liquid-film').currentTime>.15")
    # Show the location of the real pointer events in the headless recording only.
    page.evaluate("""() => {
      const cursor=document.createElement('div');
      cursor.style.cssText='position:fixed;inset:0 auto auto 0;width:19px;height:25px;pointer-events:none;z-index:9000;filter:drop-shadow(0 0 1px white) drop-shadow(0 1px 1px white)';
      const arrow=document.createElement('i');
      arrow.style.cssText='display:block;width:100%;height:100%;background:#24212b;clip-path:polygon(4% 2%,91% 58%,55% 60%,75% 91%,57% 99%,39% 65%,12% 86%)';
      cursor.append(arrow);document.body.append(cursor);
      document.addEventListener('pointermove',e=>cursor.style.transform='translate('+e.clientX+'px,'+e.clientY+'px)');
    }""")
    anchors=[(0,833,247),(1.7,833,247),(2.55,658,379),(3.65,852,484),(4.58,987,425),
             (5.65,1213,499),(6.55,1150,593),(7.4,865,597),(8.4,865,597)]
    start=monotonic()
    for a,b in zip(anchors,anchors[1:]):
        while True:
            now=monotonic()-start
            t=min(1,max(0,(now-a[0])/(b[0]-a[0])))
            ease=t*t*(3-2*t)
            page.mouse.move(a[1]+(b[1]-a[1])*ease,a[2]+(b[2]-a[2])*ease)
            if t>=1:break
            sleep(.014)
    video=page.video
    ctx.close()
    raw=video.path()
    browser.close()
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-sseof','-8.4','-i',str(raw),
                '-an','-c:v','libx264','-preset','fast','-crf','18',
                '-pix_fmt','yuv420p','-movflags','+faststart',str(work/'team-liquid-preview.mp4')],check=True)
