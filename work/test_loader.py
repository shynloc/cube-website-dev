import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
from PIL import Image, ImageOps, ImageDraw

work=Path(__file__).resolve().parent
entry=work.parent/'outputs/六面交互原型/index.html'
url='http://127.0.0.1:48731/'
chrome=r'C:\Program Files\Google\Chrome\Application\chrome.exe'

async def main():
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(executable_path=chrome)
        errors=[]
        async def new_page(w,h):
            page=await browser.new_page(viewport={'width':w,'height':h})
            page.on('pageerror',lambda e: errors.append(str(e)))
            return page
        async def fast(w,h):
            page=await new_page(w,h)
            await page.clock.install(time='2026-12-08T00:00:00Z')
            await page.clock.pause_at('2026-12-08T00:05:00Z')
            await page.goto(url)
            previous=0; frames=[]
            for ts,label in [(260,'fall'),(495,'touchdown'),(780,'bounce'),(1450,'unfolding'),(2100,'ready')]:
                await page.clock.run_for(ts-previous);previous=ts
                file=work/f'intro-{w}-{label}.png'
                await page.screenshot(path=file)
                frames.append(file)
                if label=='bounce':
                    assert await page.locator('#arrival').get_attribute('data-bounces')=='1'
                if label=='unfolding':
                    assert await page.locator('#arrival').get_attribute('data-phase')=='unfold'
            assert not await page.locator('#arrival').count()
            assert not await page.locator('.app').evaluate('e=>e.inert')
            assert await page.locator('.main-nav [aria-current]').get_attribute('href')=='#home'
            assert await page.locator('.page[data-page="home"]').evaluate('e=>e.scrollTop===0')
            assert await page.locator('.page[data-page="home"] .home-poster h1').is_visible()
            tw=320 if w>700 else 180; th=round(tw*h/w)
            sheet=Image.new('RGB',(4*tw,2*(th+22)),'#dfdfdf')
            draw=ImageDraw.Draw(sheet)
            for i,path in enumerate(frames):
                x=i%4*tw;y=i//4*(th+22)
                with Image.open(path) as im:sheet.paste(ImageOps.contain(im,(tw,th)),(x,y))
                draw.text((x+5,y+th+2),path.stem.split('-')[-1],fill='black')
            sheet.save(work/f'intro-sheet-{w}.jpg')
            await page.close()
            print(f'Fast path, 1 bounce, 6-face opening and live-page landing at {w}x{h}',flush=True)
        async def delayed(count):
            p=await new_page(1000,750)
            gate=asyncio.Event()
            async def hold(route):
                await gate.wait()
                await route.fulfill(status=204)
            await p.route('**/test-slow-image.png',hold)
            async def doc(route):
                html=entry.read_text(encoding='utf-8').replace('</body>','<img src="/test-slow-image.png" alt="" hidden></body>')
                await route.fulfill(content_type='text/html; charset=utf-8',body=html)
            await p.route(url,doc)
            await p.goto(url+'#events',wait_until='domcontentloaded')
            overlay=await p.query_selector('#arrival')
            await p.wait_for_function("n=>Number(document.querySelector('#arrival')?.dataset.bounces)===n",arg=count,timeout=6500)
            assert await p.locator('.app').evaluate('e=>e.inert')
            await p.mouse.wheel(0,150);await p.keyboard.press('ArrowLeft')
            assert await p.locator('.main-nav [aria-current]').get_attribute('href')=='#events'
            gate.set()
            await p.wait_for_selector('#arrival',state='detached',timeout=7000)
            assert await overlay.get_attribute('data-bounces')==str(count)
            assert await p.locator('.main-nav [aria-current]').get_attribute('href')=='#events'
            await p.locator('.mini a[href="#join"]').click()
            assert not await p.locator('#arrival').count()
            await p.close()
            print(f'Real delayed load completed on rebound {count}; route preserved and navigation unlocked.',flush=True)
        async def reduced_and_offline():
            p=await new_page(375,667)
            await p.emulate_media(reduced_motion='reduce')
            await p.goto(entry.as_uri()+'#story')
            await p.wait_for_selector('#arrival',state='detached',timeout=1500)
            assert await p.locator('.main-nav [aria-current]').get_attribute('href')=='#story'
            assert await p.locator('#brand-icon').evaluate("async e=>{let i=new Image;i.src=e.href;await i.decode();return i.naturalWidth===1472}")
            assert await p.locator('.page .folio').count()==5 and await p.locator('.cube-input canvas').count()==1
            await p.close()
            print('Offline logo, direct links, reduced motion, net textures and home canvas passed.',flush=True)
        await asyncio.gather(fast(1200,800),fast(390,844),delayed(2),delayed(4),reduced_and_offline())
        assert not errors,errors
        await browser.close()

asyncio.run(main())
