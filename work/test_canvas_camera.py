from pathlib import Path
from playwright.sync_api import sync_playwright

work=Path(__file__).resolve().parent
url='http://127.0.0.1:48731/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    for width,height in [(1440,900),(390,844)]:
        p=browser.new_page(viewport={'width':width,'height':height})
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto(url+'#events')
        p.locator('#arrival').wait_for(state='detached',timeout=6500)
        p.evaluate("""() => {
          window.cameraAnimations = () => [camera,rig,overview].flatMap(el=>el.getAnimations());
          window.inspectCamera = () => {
            const box=stage.getBoundingClientRect();
            const m=new DOMMatrix(getComputedStyle(camera).transform);
            return {x:-m.m41/(m.m11*box.width),y:-m.m42/(m.m11*box.height),z:m.m11,
              tilt:new DOMMatrix(getComputedStyle(rig).transform).m32,
              label:Number(getComputedStyle(overview).opacity),
              covered:[...overview.children].every(e=>{const r=e.getBoundingClientRect(); return r.left>=box.left && r.right<=box.right && r.top>=box.top && r.bottom<=box.bottom})};
          };
          window.seek = f => {for(const a of cameraAnimations()){a.pause();a.currentTime=a.effect.getTiming().duration*f;}return inspectCamera();};
          window.go = id => document.querySelector('.mini [href="#'+id+'"]').click();
        }""")
        p.evaluate("go('join')")
        points=[p.evaluate('f=>seek(f)',f) for f in [0,.2,.4,.5,.6,.8,.999]]
        assert abs(points[0]['z']-1)<.001 and abs(points[-1]['z']-1)<.001
        assert points[2]['z']>points[3]['z']<points[4]['z'] and points[3]['z']<.25
        assert points[3]['covered'] and abs(points[3]['tilt'])>.12 and points[3]['label']>.99
        for point in points:
            assert abs(point['x']+2*point['y']-2)<.002,point
        p.evaluate('seek(.5)');p.screenshot(path=work/f'flight-mid-{width}.png')
        pose=p.evaluate('inspectCamera()')
        restart=p.evaluate("() => {go('story');return seek(0);}")
        for key in ['x','y','z','tilt','label']:
            assert abs(pose[key]-restart[key])<.0005,(key,pose,restart)
        p.evaluate("cameraAnimations().forEach(a=>a.play())")
        p.wait_for_function("!camera.getAnimations().length")
        p.evaluate("go('home')")
        adjacent=p.evaluate("seek(.4)")
        assert abs(adjacent['z']-1)<.001 and abs(adjacent['tilt'])<.001 and adjacent['label']==0
        p.evaluate("cameraAnimations().forEach(a=>a.finish())")
        p.evaluate("go('events');seek(.45)")
        p.emulate_media(reduced_motion='reduce')
        p.wait_for_function("!camera.getAnimations().length && !rig.getAnimations().length")
        assert p.evaluate("inspectCamera().z===1 && inspectCamera().label===0 && active.id==='events'")
        assert not errors,errors
        print(width,height,'events to join',[(round(d['x'],2),round(d['y'],2),round(d['z'],2)) for d in points],flush=True)
        p.close()
    browser.close()
