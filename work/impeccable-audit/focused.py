from pathlib import Path
from playwright.sync_api import sync_playwright
import json
d=Path('work/impeccable-audit')
u='https://dshdisk.acks.com.cn/ailifang/preview/1.1-beta/index.html'
res={}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
 for width,height in [(390,844),(320,568),(430,932)]:
  p=b.new_page(viewport={'width':width,'height':height},is_mobile=True,has_touch=True,reduced_motion='reduce')
  p.goto(u+'#join',wait_until='domcontentloaded');p.locator('#arrival').wait_for(state='detached',timeout=90000)
  q=p.locator('.page:not([inert]) .qr-mini')
  dat={}
  for name,scroll in [('initial',0),('offset',50),('view',-1)]:
   if scroll==-1:q.evaluate("e=>e.scrollIntoView({block:'center'})")
   else:p.locator('.page:not([inert])').evaluate('(e,i)=>e.scrollTop=i',scroll)
   dat[name]=p.evaluate("""()=>{const r=e=>{let q=e.getBoundingClientRect();return [q.x,q.y,q.width,q.height].map(Math.round)};let qr=document.querySelector('.qr-mini'),img=qr.querySelector('img'),c=document.querySelector('.cube-toggle'),a=img.getBoundingClientRect(),b=c.getBoundingClientRect(),x=Math.max(a.left,b.left),y=Math.max(a.top,b.top),w=Math.max(0,Math.min(a.right,b.right)-x),h=Math.max(0,Math.min(a.bottom,b.bottom)-y);return {qr:r(img),cube:r(c),areaPercent:Math.round(100*w*h/a.width/a.height),hitOverlap:w&&h?document.elementFromPoint(x+w/2,y+h/2)?.className:null,hitCenter:document.elementFromPoint(a.x+a.width/2,a.y+a.height/2)?.className}}""")
  q.click();p.locator('dialog[open]').wait_for();dat['qrAlt']=p.locator('dialog[open] img').get_attribute('alt')
  p.keyboard.press('Escape');p.locator('dialog[open]').wait_for(state='hidden')
  p.locator('.cube-toggle').tap();p.wait_for_function("document.querySelector('.cube-toggle').getAttribute('aria-expanded')==='true'")
  gap=p.evaluate("""()=>{let n=document.querySelector('.cube-nav').getBoundingClientRect(),x=n.left+n.width/6,y=n.top+5*n.height/6;return [x,y,document.elementFromPoint(x,y).className]}""")
  p.touchscreen.tap(gap[0],gap[1]);dat['gapTap']=[gap,p.locator('.cube-toggle').get_attribute('aria-expanded')]
  res[str(width)]=dat;p.close()
 p=b.new_page(java_script_enabled=False)
 p.goto(u+'#join');res['noJS']={'links':p.get_by_role('link').count(),'headings':p.get_by_role('heading').count(),'noscript':p.locator('noscript').count(),'arrival':p.locator('#arrival').is_visible()};p.close()
 p=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
 p.goto(u+'#home');p.locator('#arrival').wait_for(state='detached')
 keys=[]
 for i in range(15):
  p.keyboard.press('Tab');keys.append(p.evaluate("()=>{let t=document.activeElement;return [t.className,(t.innerText||'').slice(0,12),t.getAttribute('aria-label'),!!t.closest('main')]}"))
 res['tabs']=keys
 p.close();b.close()
(d/'focused.json').write_text(json.dumps(res,indent=1,ensure_ascii=False),encoding='utf8')
print(json.dumps(res,ensure_ascii=False))
