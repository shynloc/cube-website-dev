import hashlib,json
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

d=Path(__file__).resolve().parent
url='https://dshdisk.acks.com.cn/ailifang/preview/1.1-beta/index.html'
routes='home team events join story services content tech'.split()
axe=next((Path.home()/'AppData/Local/npm-cache/_npx').glob('*/node_modules/axe-core/axe.min.js'))
manifest=json.loads((d.parent/'filestation-manifest.json').read_text())
entries={row['key']:row['size'] for row in manifest}
def runaxe(p):
    return p.evaluate("""async()=>{let res=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}});
    return {violations:res.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary,html:n.html})).slice(0,30)})),incomplete:res.incomplete.map(v=>v.id)}}""")
def save(name,obj):
    (d/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    for device,width,height in [('desktop',1440,900),('phone',390,844)]:
        p=b.new_page(viewport={'width':width,'height':height},is_mobile=device=='phone',has_touch=device=='phone')
        p.set_default_timeout(15000)
        p.add_init_script("""new MutationObserver(()=>{if(document.querySelector('.app')&&!document.querySelector('#arrival')&&!window.arrivalEnd)window.arrivalEnd=performance.now()}).observe(document,{childList:true,subtree:true})""")
        reqs=set()
        p.on('request',lambda r:reqs.add(urlsplit(r.url).path))
        res=p.goto(url+'#home',wait_until='domcontentloaded',timeout=65000)
        assert hashlib.sha256(res.body()).hexdigest()==next(f['sha'] for f in manifest if f['key']=='index.html')
        p.locator('#arrival').wait_for(state='detached',timeout=60000)
        keys=sorted(path.split('/ailifang/')[1] for path in reqs if '/ailifang/assets/' in path)
        perf=p.evaluate("""()=>({intro:arrivalEnd,load:performance.getEntriesByType('navigation')[0].loadEventEnd,resources:performance.getEntriesByType('resource').filter(r=>r.name.includes('/assets/')).map(r=>[r.name.split('/').pop(),Math.round(r.startTime),Math.round(r.responseEnd),r.transferSize])})""")
        perf.update(keys=keys,assetBytes=sum(entries[k] for k in keys))
        save(device+'-perf',perf)
        p.emulate_media(reduced_motion='reduce')
        p.add_script_tag(path=str(axe))
        data={}
        for f in routes:
            p.locator('.main-nav [href="#'+f+'"]').click()
            q=p.locator('.page:not([inert])')
            assert q.get_attribute('data-page')==f
            p.evaluate('document.fonts.ready')
            p.mouse.move(15,10)
            q.evaluate('e=>e.scrollTop=0')
            p.screenshot(path=str(d/(device+'-'+f+'.jpg')),quality=76)
            metrics=q.evaluate("""e=>{const rect=a=>{let r=a.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(Math.round)};
            return {title:e.querySelector('h1').innerText,h1font:getComputedStyle(e.querySelector('h1')).fontSize,main:document.querySelectorAll('main').length,
            headings:[...e.querySelectorAll('h1,h2,h3')].slice(0,12).map(a=>a.tagName+' '+a.textContent.trim()),size:[e.clientHeight,e.scrollHeight,e.clientWidth,e.scrollWidth],
            nav:rect(document.querySelector('.main-nav a')),footer:rect(document.querySelector('.footer-handle')),
            noalt:[...e.querySelectorAll('img:not([alt])')].length,small:[...e.querySelectorAll('a,button,summary')].filter(a=>a.getBoundingClientRect().width&&Math.min(...rect(a).slice(2))<24).slice(0,12).map(a=>[a.textContent.trim().slice(0,20),...rect(a)]),
            duplicate:[...document.querySelectorAll('[id]')].map(a=>a.id).filter((a,i,arr)=>arr.indexOf(a)!==i).slice(0,10)}}""")
            data[f]={'metrics':metrics,'axe':runaxe(p)}
            save(device+'-pages',data)
            print(device,f,[v['id'] for v in data[f]['axe']['violations']],flush=True)
        for face,link in [('join','wechat'),('services','brands')]:
            p.locator('.main-nav [href="#'+face+'"]').click()
            trigger=p.locator('.page:not([inert]) a[href="#'+face+'/'+link+'"]').first
            trigger.click()
            dialog=p.locator('dialog[open]');dialog.wait_for()
            data[link]={'axe':runaxe(p),'dialog':dialog.inner_text()[:230]}
            p.screenshot(path=str(d/(device+'-'+link+'.jpg')),quality=75)
            p.keyboard.press('Escape')
            p.wait_for_function("!document.querySelector('dialog[open]')")
            data[link]['returnedFocus']=trigger.evaluate('e=>document.activeElement===e')
            save(device+'-pages',data)
        p.close()
    b.close()
