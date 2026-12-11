from pathlib import Path
from base64 import b64decode
import re
from bs4 import BeautifulSoup

root=Path(__file__).resolve().parent.parent
out=root/'outputs/参考Demo部件库'
for directory in ['samples','css','js','assets/icons','previews']:
    (out/directory).mkdir(parents=True,exist_ok=True)
source=Path(r'C:\Users\jintaothom\Downloads\AI3_Community_Demo.html')
raw=source.read_text(encoding='utf-8-sig')
lines=raw.splitlines()
dom=BeautifulSoup(raw,'html.parser')
def write(name,content):
    (out/name).write_text(content.strip()+'\n',encoding='utf-8')
def line(n):
    return lines[n-1]
def fmt_css(text):
    # All source URLs are externalized before formatting. Preserve semicolons and quotes.
    return text.replace('{',' {\n  ').replace(';',';\n  ').replace('}','\n}\n').replace('  \n}', '}')
def raster(name,data):
    (out/'assets'/name).write_bytes(b64decode(data.split(',',1)[1]))
base=line(6)
for var,stem in [('texture','blue-gold-texture'),('banner','manifesto-banner')]:
    match=re.search(r'--'+var+r":url\('([^']+)'\)",base)
    raster(stem+'.webp',match[1]);base=base.replace(match[1],'../assets/'+stem+'.webp')
for i,img in enumerate(dom.select('.portrait img'),1):
    raster(f'role-{i:02}.webp',img['src'])
write('css/base.css',fmt_css(base+'\n'+line(7)))
css_groups={'nav':[9],'hero':[11],'pillars-icons':[13],'team':[15],'manifesto':[17],'services':[19],'join-footer':[21],'dialogs-reveal':[23],'responsive':[24,25,26]}
for name,nums in css_groups.items():
    write('css/'+name+'.css',fmt_css('\n'.join(line(n) for n in nums)))
sprite='\n'.join(lines[30:42])
pattern=re.search(r'<pattern\b.*?</pattern>',sprite,re.S)[0]
symbols={id_:val for id_,val in re.findall(r'<symbol id="([^"]+)"[^>]*>(.*?)</symbol>',sprite,re.S)}
icon_names={'tech':'技术','content':'内容','business':'商业','agent':'AI Agent 与自动化','pen':'品牌与视觉设计','film':'AIGC 内容与视频','human':'AI 数字人与新媒体','fde':'企业 AI 转型','people':'品牌与创作者合作'}
shape_css=line(13)[line(13).index('.icon{'):]
for key,label in icon_names.items():
    write('assets/icons/'+key+'.svg',f'''<svg xmlns="http://www.w3.org/2000/svg" class="icon" width="120" height="120" viewBox="0 0 120 120" color="#d8b77b" role="img">
<title>{label}</title><style>{shape_css}</style><defs>{pattern}</defs>
{symbols['i-'+key].replace('<use href="#draft"/>',symbols['draft'])}</svg>''')
ribbon=re.search(r'<svg class="ribbon".*?</svg>',line(45),re.S)[0]
write('assets/ribbon.svg',ribbon.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" ',1))

def script(name,body):
    write('js/'+name+'.js',"(() => {\n'use strict';\n"+body+"\n})();")
q="const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];\n"
rm="const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;\n"
nav,reveal=line(58).split('const observer=',1)
script('navigation',q+nav)
script('reveal',q+rm+'const observer='+reveal)

cube=line(60)+'\n'+line(61)
cube=cube.replace('let last=0;', 'let last=0;')
cube=cube.replace('if(!w||!h){requestAnimationFrame(draw);return}', 'if(!w||!h)return;')
cube=cube.replace('requestAnimationFrame(draw)}requestAnimationFrame(draw);','if(!reduce)schedule()}')
cube=cube.replace('ctx.setTransform(dpr,0,0,dpr,0,0)}','ctx.setTransform(dpr,0,0,dpr,0,0);schedule()}')
cube=cube.replace('frame+=dt*.001;', 'if(!reduce)frame+=dt*.001;')
cube=cube.replace('px=e.clientX;py=e.clientY}});','px=e.clientX;py=e.clientY}schedule()});')
cube=cube.replace("e.key==='ArrowUp'?-.14:0)}});","e.key==='ArrowUp'?-.14:0);schedule()}});")
script('cube',q+"""
const preference=matchMedia('(prefers-reduced-motion: reduce)');
let reduce=preference.matches, onScreen=false, handle=0;
function schedule(){
  if(!onScreen || document.hidden || handle)return;
  handle=requestAnimationFrame(t=>{handle=0;draw(t)});
}
"""+cube+"""
new IntersectionObserver(([entry])=>{onScreen=entry.isIntersecting;schedule()}).observe(canvas);
document.addEventListener('visibilitychange',schedule);
preference.addEventListener('change',()=>{reduce=preference.matches;schedule()});
""")

team=line(63)
team=team.replace('let rr=0,goal=0','let touchOpen=false,rr=0,goal=0')
team=team.replace("card.addEventListener('pointermove',e=>{","card.addEventListener('pointermove',e=>{if(e.pointerType==='touch')return;")
team=team.replace("card.addEventListener('pointerleave',()=>{","card.addEventListener('pointerleave',e=>{if(e.pointerType==='touch')return;")
team=team.replace("card.addEventListener('focus',()=>{","card.addEventListener('focus',()=>{if(!card.matches(':focus-visible'))return;")
team=team.replace("card.addEventListener('blur',()=>{goal=0;","card.addEventListener('blur',()=>{touchOpen=false;goal=0;")
team=team.replace("goal=goal?0:p.clientWidth*1.4;","touchOpen=!touchOpen;goal=touchOpen?p.clientWidth*1.4:0;")
team=team.replace("function start(){if(!raf)","function start(){if(reduce){rr=goal;p.style.setProperty('--r',rr+'px');p.style.setProperty('--mx',x*100+'%');p.style.setProperty('--my',y*100+'%');return;}if(!raf)")
team=team.replace("+' / 05'","+' / '+String(cards.length).padStart(2,'0')")
team=team.replace('return cards[1].offsetLeft-cards[0].offsetLeft','return cards.length>1?cards[1].offsetLeft-cards[0].offsetLeft:strip.clientWidth')
script('team',q+rm+team)

service=line(65)
data,service=service.split('const sd=',1)
service=service[service.index('function openJoin'):]
opener,service=service.split("$$('[data-service]')",1)
detail,closers=service.split("$$('[data-close]')",1)
write('js/service-data.js',data)
script('dialogs',q+"""const sd=$('#service-dialog'),jd=$('#join-dialog');\n"""
       +opener.replace('if(sd.open)','if(sd?.open)')
       +"if(sd){$$('[data-service]')"+detail+"}\n$$('[data-close]')"
       +closers.replace('[sd,jd].forEach','[sd,jd].filter(Boolean).forEach').replace("'ai3-demo-intent'","'ai3-reference-demo-intent'"))

samples=[
 ('01-cube','交互线框立方与红绸','拖动转向，松开后观察自转；按 Tab 聚焦立方，再试方向键。','首页 · 备选主视觉'),
 ('02-pillars','技术、内容、商业三栏','把鼠标移过三个图标，看线刻图形轻微抬起；缩窄窗口，看三栏转为列表。','产品与服务 · 分类'),
 ('03-team','半调显影人物卡','移动鼠标扫过头像，或在手机上点按显色；用左右箭头浏览下一组。','团队 · 优先试用'),
 ('04-services','服务卡与详情弹窗','点击一张卡，再点「登记合作意向」，观察表单怎样带入刚选的服务。','产品与服务 · 优先试用'),
 ('05-manifesto','红色宣言横幅','看左侧标题与右侧插画的叠放，以及右下角斜条的轻微摆动。','故事 / 活动 · 章节切换'),
 ('06-join','加入入口与意向表单','点击加入入口，填写一条测试意向后保存，查看本地回执。','加入 · 可选交互'),
]
# The original HTML is one line per section. Retain the author's SVG attribute casing.
header=line(43)
for before,num in [('#about',1),('#team',2),('#services',3),('#join',5)]:
    header=header.replace('"'+before+'"','"'+samples[num][0]+'.html"')
def links(s):
    for id_,num in [('home',0),('about',1),('team',2),('services',3),('join',5)]:
        s=s.replace('href="#'+id_+'"','href="'+samples[num][0]+'.html#'+id_+'"')
    return s
configs=[
    (header+links(line(45))+line(54),['nav','hero','dialogs-reveal'],['navigation','cube','dialogs']),
    (sprite+links(line(46)),['pillars-icons','dialogs-reveal'],['reveal']),
    (line(47),['team','dialogs-reveal'],['reveal','team']),
    (sprite+line(49)+line(53)+line(54),['pillars-icons','services','dialogs-reveal'],['reveal','service-data','dialogs']),
    (line(48),['manifesto','dialogs-reveal'],['reveal']),
    (line(50)+links(line(52))+line(54),['nav','join-footer','dialogs-reveal'],['reveal','dialogs']),
]
for (key,name,gesture,place),(html,styles,scripts) in zip(samples,configs):
    css='\n'.join(f'<link rel="stylesheet" href="../css/{s}.css">' for s in ['base',*styles,'responsive'])
    js='\n'.join(f'<script src="../js/{s}.js"></script>' for s in scripts)
    write('samples/'+key+'.html',f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{name} · AI³ 参考部件</title>
{css}<style>.sample-bar{{display:flex;gap:14px;align-items:center;justify-content:space-between;padding:10px 4%;font:13px/1.5 system-ui,sans-serif;color:#dce3ee;background:#192134;border-bottom:1px solid #516074}}.sample-bar a{{color:#fff;text-decoration:underline;text-underline-offset:3px;white-space:nowrap}}</style></head><body>
<div class="sample-bar"><a href="../index.html">← 部件目录</a><span>{key[:2]}　{name}</span></div>
<main>{html}</main>
{js}</body></html>''')
cards=[]
for key,name,gesture,place in samples:
    cards.append(f'<a class="sample" href="samples/{key}.html"><img src="previews/{key}.jpg" alt=""><div><small>{place}</small><h2>{key[:2]}　{name}</h2><p>{gesture}</p></div></a>')
write('index.html','''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI³ 参考部件库</title><style>
*{box-sizing:border-box}body{margin:0;background:#f6f4ee;color:#1d211f;font-family:"Microsoft YaHei","PingFang SC",sans-serif}main{width:min(1220px,92%);margin:auto;padding:44px 0}header{display:flex;align-items:end;justify-content:space-between;gap:20px;margin-bottom:24px;border-bottom:2px solid;padding-bottom:18px}h1{font-size:clamp(28px,4vw,58px);line-height:1;margin:0;letter-spacing:-.05em}header p{font-size:14px;line-height:1.65;margin:10px 0 0;color:#50564e}header a{font-size:14px;color:inherit;white-space:nowrap}section{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.sample{display:block;background:#fffefa;color:inherit;text-decoration:none;border:1px solid #ccc9c0}.sample:focus-visible,.sample:hover{outline:2px solid #ad4425;outline-offset:2px}.sample img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;background:#0b1530}.sample div{padding:16px 18px 21px}small{font-size:12px;color:#8c4027}h2{font-size:20px;line-height:1.4;margin:7px 0}p{font-size:14px;line-height:1.65;margin:0;color:#53544f}@media(max-width:900px){section{grid-template-columns:repeat(2,1fr)}}@media(max-width:620px){main{padding:25px 0}section{grid-template-columns:1fr}header{display:block}header a{display:inline-block;margin-top:10px}}
</style></head><body><main><header><div><h1>AI³ 参考部件库</h1><p>打开样例即可操作。服务名称和人物插画沿用参考 Demo 的示意内容。</p></div><a href="设计拆解.md">查看设计拆解 ↗</a></header><section>'''+''.join(cards)+'</section></main></body></html>')
