from base64 import b64encode
from collections import defaultdict
from functools import lru_cache
from html import escape
from io import BytesIO
import json
import math
from pathlib import Path
import re
from bs4 import BeautifulSoup
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont
from team_liquid import render_liquid
from new_editions import add_editions

work=Path(__file__).resolve().parent
out=work.parent/'outputs/六面交互原型/index.html'
assets=work.parent/'outputs/全站内容存档/素材'
html=(work/'before-six-editions.html').read_text(encoding='utf-8')
hero_start=html.index('async function mountHomeCube()')
hero_end=html.index('</script>',hero_start)
html=html[:hero_start]+(work/'hero-cube.js').read_text(encoding='utf-8')+html[hero_end:]
original=BeautifulSoup((work/'rendered.html').read_text(encoding='utf-8'),'html.parser')
people=json.loads((work/'people.json').read_text(encoding='utf-8'))

def txt(n,selector=None):
    if selector:n=n.select_one(selector)
    return escape(re.sub(r'\s+',' ',n.get_text('',strip=False)).strip())
def external(url,body,cls=''):
    return f'<a class="{cls}" href="{escape(url,quote=True)}" target="_blank" rel="noopener noreferrer">{body}</a>'
def linklist(node,selector):
    return ''.join(external(a['href'],txt(a),'external') for a in node.select(selector))

def crop_portrait(im):
    w,h=im.size
    return im.crop((round(w*.19),round(h*.166),round(w*.82),round(h*.796)))

@lru_cache(None)
def resource(filename):
    path=assets/filename
    im=Image.open(path)
    if path.name.startswith('加入'):
        return 'data:image/jpeg;base64,'+b64encode(path.read_bytes()).decode(),im.size
    if filename.startswith('人物'):
        # The source is a square card. Frame the actual illustrated portrait above its printed role label.
        im=crop_portrait(im)
    im.thumbnail((1100,900))
    stream=BytesIO();im.save(stream,'WEBP',quality=87,method=4)
    return 'data:image/webp;base64,'+b64encode(stream.getvalue()).decode(),im.size
def img(name,alt='',cls=''):
    src,(w,h)=resource(name)
    return f'<img data-page-src="{src}" width="{w}" height="{h}" alt="{escape(alt,quote=True)}" class="{cls}" decoding="async">'
def faceimg(person):
    return img('人物-'+person['handle'].strip('@')+'.jpg','', 'face-photo')
def kicker(text):return f'<p class="folio-kicker">{text}</p>'
def route(hash_,label,cls='edition-link',extra=''):
    return f'<a class="{cls}" href="#{hash_}" {extra}>{label} <span aria-hidden="true">↗</span></a>'
def template(id_,body):return f'<template id="{id_}">{body}</template>\n'
layouts=[]
def spread(key,body):layouts.append(template(key+'-layout',f'<div class="folio {key}-folio">{body}</div>'))
readers=[]
def reading(key,owner,title,body):
    flow=' data-chapter' if key in ('brands','podcast','salons','space','benefits') else ''
    readers.append(f'<template id="read-{key}" data-owner="{owner}" data-title="{escape(title)}"{flow}>{body}</template>')

# Story. A two-page chronological spread keeps each milestone attached to its source date.
story=original.select_one('#story')
milestones=[]
for i,node in enumerate(story.select('.t-item')):
    milestones.append(f'''<details name="story-year" {'open' if i==0 else ''}><summary>
      <time>{txt(node,'.t-date')}</time><strong>{txt(node,'h3')}</strong><i aria-hidden="true"></i></summary>
      <p>{txt(node,'p')}</p></details>''')
spread('story',f'''<div class="story-copy">{kicker('Our story · 我们的故事')}
    <h1 class="folio-title" id="title-story">从「冲击万粉」<br>到 <em>AI立方</em></h1>
    <p class="folio-intro">AI立方不是凭空冒出来的，它从一个想一起冲万粉的小群开始。</p>
    <div class="story-passage">{str(story.select_one('.story-lead')).replace('class="story-lead"','')}</div>
    {route('team','认识主理人与导师')}</div>
    <div class="chronicle"><div class="chronicle-head"><span>社群年表</span><b>2026—27</b></div>{''.join(milestones)}</div>''')

# Services. A reader per publication preserves each original archive and its external destinations.
pillars=original.select_one('section')
subs=original.select_one('#subbrands')
pillar_items=[]
for i,n in enumerate(pillars.select('.card')):
    icon=(assets/f'三条线-{i+1:02d}.svg').read_text(encoding='utf-8')
    icon=icon[icon.index('<svg'):].replace('<svg','<svg aria-hidden="true"',1)
    title=txt(n,'h3').replace('：',' · ')
    pillar_items.append(f'<details name="service-pillar" {"open" if i==0 else ""}><summary>{icon}<strong>{title}</strong><i aria-hidden="true"></i></summary><p>{txt(n,"p")}</p></details>')
entries=[]
for n,dest,cover in zip(subs.select('.sub-card'),['services/brands','services/podcast','events/salons'],['子品牌封面-01.png','播客-05.jpg','线下沙龙-02.jpg']):
    entries.append(f'''<a class="service-row" href="#{dest}"><div class="service-thumb">{img(cover)}</div><div>
      <small>{txt(n,'.sub-card-kicker')}</small><h3>{txt(n,'h3')}</h3><p>{txt(n,'p')}</p></div><span aria-hidden="true">↗</span></a>''')
spread('services',f'''<div class="service-copy">{kicker('Business · 商业')}
    <h1 id="title-services" class="folio-title">商业</h1>
    <p class="folio-intro">{txt(pillars,'.sec-head p')}</p><div class="pillar-list">{''.join(pillar_items)}</div></div>
    <section class="service-index"><h2>社群子品牌</h2><p class="subbrand-intro">{txt(subs,'.sec-head p')}</p>{''.join(entries)}</section>''')

brands=original.select_one('#page-brands')
labels={'video':'AI 视频','design':'图像·设计','3d':'3D 生成','game':'AI 游戏','model':'模型·算力','frontier':'前沿模型','agent':'Agent·工具','hardware':'硬件·OS','finance':'内容·金融'}
groups=defaultdict(list)
for n in brands.select('.brand-card'):
    name=n.img['alt']; filename='合作品牌-'+name.replace(' ','-').replace('.','')+'.png'
    groups[n['data-cat']].append(f'<figure class="brand-cell">{img(filename)}<figcaption>{escape(name)}</figcaption></figure>')
assert len(groups)==9 and sum(map(len,groups.values()))==25
options=''.join(f'<option value="{k}">{labels[k]}（{len(items)}）</option>' for k,items in groups.items())
brand_sections=''.join(f'<section class="brand-group" data-category="{k}"><h3>{labels[k]} <small>{len(items)}</small></h3><div class="brand-grid">{"".join(items)}</div></section>' for k,items in groups.items())
reading('brands','services','勇哥商单群 · 品牌墙',f'<p class="reader-lead">{txt(brands,".sec-head p")}</p><label class="brand-filter">合作类别 <select><option value="all">全部 25 家品牌</option>{options}</select></label>{brand_sections}')

pod=original.select_one('#page-podcast')
episodes=[]
for i,n in reversed(list(enumerate(pod.select('.ep-card'),1))):
    a=n.select_one('h4 a')
    body=f'''<div class="ep-cover">{img(f'播客-{i:02d}.jpg',n.img['alt'])}</div><div><small>{txt(n,'.ep-badge')} ／ {txt(n,'.ep-meta')}</small>
    <h3>{txt(a)} <span aria-hidden="true">↗</span></h3><p>{txt(n,'p')}</p></div>'''
    episodes.append(external(a['href'],body,'episode'))
reading('podcast','services','《我用AI》播客',f'<p class="reader-lead">{txt(pod,".sec-head p")}</p>{linklist(pod,".pod-links a")}<div class="episode-list">{"".join(episodes)}</div>')

def roster_card(person):
    name=escape(person['name'])
    caption=name.replace('在进化🧬','<wbr><span class="name-ending">在进化🧬</span>')
    handle=person['handle'][1:]
    return f'''<li class="roster-card"><article class="glass-person"><span class="person-foil" aria-hidden="true"></span>
        <span class="roster-portrait">{faceimg(person)}</span>
        <h3 class="roster-caption"><a data-person="{handle}" href="#team/people">{caption}</a></h3>
        <p class="person-intro">{escape(person['intro'])}</p>
        {external(person['url'],'<b aria-hidden="true">𝕏</b> '+escape(person['handle'])+' <span aria-hidden="true">↗</span>','roster-x')}
        </article></li>'''

hosts=''.join(roster_card(p) for p in people if p['role']=='host')
mentors=''.join(roster_card(p) for p in people if p['role']=='mentor')
spread('team',f'''<div class="team-liquid" aria-hidden="true"><div class="liquid-surface">
    <video class="liquid-film" muted playsinline loop preload="none" disablepictureinpicture
      data-page-poster="@LIQUID_POSTER@" data-src="@LIQUID_MOVIE@"></video></div></div><div class="roster">
    <div class="roster-intro"><h1 id="title-team">社群主理人<span class="roster-and">与</span>导师</h1>
    <p>3 位主理人负责组局与连接，10 位导师覆盖技术、内容与商业的不同方向。重磅导师在持续邀请中，名单会陆续更新。</p></div>
    <section aria-labelledby="host-heading"><h2 id="host-heading" class="roster-heading">主理人</h2>
    <ul class="host-grid">{hosts}</ul></section>
    <section aria-labelledby="mentor-heading"><h2 id="mentor-heading" class="roster-heading">导师</h2>
    <ul class="mentor-grid">{mentors}<li class="invitation-slot"><span aria-hidden="true">＋</span><small>导师持续邀请中</small></li></ul></section>
    </div>''')
directory=[]
for label,key,items in [('主理人','hosts',people[:3]),('导师','mentors',people[3:])]:
    cards=[]
    for p in items:
        tags=''.join(f'<span>{escape(v)}</span>' for v in p.get('tags',[]))
        cards.append(f'''<article class="person-entry" id="person-{p['handle'][1:]}"><div class="portrait-ring">{faceimg(p)}</div>
        <div><h4>{escape(p['name'])}</h4>{external(p['url'],escape(p['handle'])+' ↗','person-handle')}<p>{escape(p['intro'])}</p>
        <div class="person-tags">{tags}</div></div></article>''')
    directory.append(f'<section id="directory-{key}"><h3 class="reader-section-title">{label}<small>{len(items)} 位</small></h3><div class="person-grid">{"".join(cards)}</div></section>')
reading('people','team','主理人与导师',f'''<div class="directory-nav"><button data-jump="directory-hosts">3 位主理人 ↓</button><button data-jump="directory-mentors">10 位导师 ↓</button></div>
{''.join(directory)}<aside class="invite-note"><b>导师持续邀请中</b>　更多导师正在邀请加入，名单陆续更新。</aside>''')

# Events. Use a captioned photograph of the actual salon; keep the forthcoming appearance clearly labelled as planned.
events=original.select_one('#events'); space=original.select_one('#space'); off=original.select_one('#page-offline')
spread('events',f'''<figure class="event-photo">{img('线下沙龙-01.jpg','第一期可可 AI 线下沙龙，大家带着电脑围坐在投影前。')}
    <figcaption><span>深圳 · 龙华</span><span>可可 AI 线下沙龙 ／ 2026.10.31</span></figcaption></figure>
    <div class="event-copy">{kicker('Events &amp; Space · 社群活动')}<h1 id="title-events" class="folio-title">线下活动<br>与在线 <em>Space</em></h1>
    <p class="folio-intro">{txt(events,'.sec-head p')}</p><div class="event-bill"><div class="event-date"><small>JAN 2027</small><b>16–17</b></div><div><h2>Global NEXT 2027</h2><p>{txt(events,'.feature-event p')}</p></div></div>
    <div class="event-links">{route('events/salons','可可 AI 线下沙龙')}{route('events/space','Space 回放')}</div></div>''')
sessions=[]
for i,n in enumerate(off.select('.session-card')):
    photos=''.join(img(f'线下沙龙-{2*i+j+1:02d}.jpg',a['alt']) for j,a in enumerate(n.select('img')))
    sessions.append(f'''<article class="salon-entry"><p class="reader-meta">{txt(n,'h3')}</p><h3>{txt(n,'.session-theme').removeprefix('主题：')}</h3>
    <div class="salon-pictures">{photos}</div><p>{txt(n,'.session-desc')}</p>{linklist(n,'.link-btn')}</article>''')
next_event=off.select_one('.offline-next')
reading('salons','events','可可AI线下活动',f'''<p class="reader-lead">{txt(off,'.sec-head p')}</p>{''.join(sessions)}
    <aside class="invite-note"><h3>第三期邀约</h3><p>{escape(str(next_event.contents[0]))}{external(next_event.a['href'],txt(next_event.a))}</p></aside>
    <h3 class="reader-section-title">{txt(off,'.offline-panel-card h3')}</h3><p>{txt(off,'.offline-panel-card p')}</p>''')
spaces=[]
for n in space.select('.space-card'):
    guests=''.join(f'<span>{txt(c)}</span>' for c in n.select('.chip'))
    spaces.append(f'''<article class="space-entry"><small>{txt(n,'.ep')} ／ {txt(n,'.date')}</small><h3>{txt(n,'h3')}</h3>
    <p>{txt(n,'p')}</p><div class="person-tags">{guests}</div><div class="audio-links">{linklist(n,'.links a')}</div></article>''')
reading('space','events','Space 回放',f'''<p class="reader-lead">{txt(space,'.sec-head p')}</p>{''.join(spaces)}''')

# Membership. The image stays at its original resolution so the WeChat code can be enlarged or saved.
join=original.select_one('#join')
steps=''.join(f'<li><span>{txt(n,"i").zfill(2)}</span><div><b>{txt(n,"b")}</b><p>{txt(n,"span")}</p></div></li>' for n in join.select('.steps li'))
qr=img('加入社群-01.jpg',join.img['alt'])
# The exact HTTPS destination encoded in the community's published QR card.
wechat='https://u.wechat.com/ECRNyLJcc-_YZsEemIcYBPk?s=2'
host=next(p for p in people if p['handle']=='@MartinaBuilds')
contacts=f'''<div class="contact-links">{external(wechat,'用微信打开名片 ↗')}{external(host['url'],'在 X 上联系 Martina ↗')}</div>'''
phone_hint='若浏览器跳到微信官网，可保存二维码，再到微信「扫一扫」中从相册选择。'
save_qr=f'<a download="Martina-微信名片.jpg" href="{resource("加入社群-01.jpg")[0]}">保存微信二维码</a>'
fallback=f'''<main id="basic-site"><h1>AI立方</h1>
    <p>让技术的人找到市场，让市场的人找到技术。AI立方连接做技术、做内容和懂商业的人。</p>
    <h2>加入社群</h2><p>先联系主理人 Martina，聊聊你的方向和需求，再决定是否加入。</p>
    {contacts}<p>{save_qr}</p>
    <p>{phone_hint}</p><a href="?">重新加载互动版首页</a></main>'''
html=html.replace('<body>','<body>\n'+fallback,1)
spread('join',f'''<div class="join-copy">{kicker('Membership · 加入社群')}<h1 id="title-join" class="folio-title">加入 <em>AI立方</em></h1>
    <p class="folio-intro">{txt(join,'.join p')}</p><h2 class="small-head">入群流程</h2><ol class="join-steps">{steps}</ol>
    {route('join/benefits','查看四项会员权益')}</div>
    <aside class="member-ticket"><div class="ticket-header"><b>AI³ 立方</b><span>MEMBERSHIP</span></div><div class="ticket-main">
    <div><p>早鸟会员</p><strong><sup>¥</sup>199</strong><small>人民币／位 · 限 30 人</small></div>
    <a class="qr-mini" href="#join/wechat">{qr}<span>放大微信二维码 ↗</span></a></div>
    <div class="ticket-stub"><strong>联系主理人 Martina</strong>{contacts}<p>若未打开名片，可点二维码保存，再在微信中识别。</p><small>{txt(join.select(".join p")[1])}{txt(join,".note")}</small></div></aside>''')
rights=''.join(f'<article class="benefit"><h3>{txt(n,"h3")}</h3><p>{txt(n,"p")}</p></article>' for n in join.select('.card'))
reading('benefits','join','会员权益',rights)
reading('wechat','join','添加 Martina 的微信',f'<figure class="qr-full">{qr}<figcaption>{save_qr}<p>{phone_hint}</p></figcaption></figure>{contacts}')
add_editions(spread,route,img,pod.select('.ep-card h4 a')[3]['href'])

html=html.replace('<script>\nconst faces =',''.join(layouts)+'\n'+''.join(readers)+'''
<dialog class="folio-reader" aria-labelledby="read-title"><header class="reader-nav"><span id="read-section"></span><button class="reader-close" aria-label="关闭阅读窗口">关闭 <b aria-hidden="true">×</b></button></header>
<div class="reader-scroll" tabindex="0"><h2 id="read-title"></h2><div class="reader-contents"></div></div></dialog>
<script>
const faces =''')
a=html.index('const faces =');b=html.index('const camera =',a)
html=html[:a]+(work/'site-map.js').read_text(encoding='utf-8')+'\n'+html[b:]
html=html.replace('aria-label="六面页面"','aria-label="八页浏览画布"')
html=html.replace('<meta charset="utf-8">','<meta charset="utf-8">\n<meta name="application-version" content="1.1-beta">',1)
# The logo loader has six physical faces even when the reading canvas grows.
html=html.replace("targetY=Number(page?.style.getPropertyValue('--y')||0);",
                  "targetY=Number(page?.style.getPropertyValue('--y')||0);if(targetY>1){targetX=0;targetY=0;}")
a=html.index('  if(face.id===\'home\'){\n    panel.append');b=html.index('  camera.append(panel)',a)
html=html[:a]+'''  panel.append(document.querySelector('#'+face.id+'-layout').content.cloneNode(true));
  for(const source of document.querySelectorAll('template[data-chapter][data-owner="'+face.id+'"]')){
    const chapter=document.createElement('section');
    chapter.className='edition-chapter';
    chapter.dataset.chapter=source.id.slice(5);
    const heading=document.createElement('h2');
    heading.textContent=source.dataset.title;
    const body=document.createElement('div');
    body.className='chapter-body';
    body.append(source.content.cloneNode(true));
    chapter.append(heading,body);
    panel.append(chapter);
  }
'''+html[b:]
a=html.index('function fillNet(');b=html.index('for(const face of faces){\n  const topLink',a)
html=html[:a]+'''function fillMini(net){
  for(const face of [...faces].sort((a,b)=>a.y-b.y || a.x-b.x)){
    const a=anchor(face,'tile');a.title=face.name;
    if(face.art){
      const art=document.createElement('span');art.className='brand-face';art.dataset.art=face.art;art.ariaHidden='true';a.append(art);
    }
    if(face.id==='home'){
      const eyes=document.createElement('span');eyes.className='cube-eyes';eyes.ariaHidden='true';
      eyes.innerHTML='<i></i><i></i>';a.append(eyes);
    }
    const label=document.createElement('span');label.className='net-label';label.textContent=face.short;a.append(label);net.append(a);
  }
}
'''+html[b:]
html=html.replace("fillNet(document.querySelector('.mini'),false);","fillMini(document.querySelector('.mini'));")
footer_start=html.index('  <footer class="controls">')
footer_end=html.index('</footer>',footer_start)+len('</footer>')
footer=(work/'site-footer.html').read_text(encoding='utf-8')
footer=footer.replace('@SPOTIFY@',escape(pod.select_one('.pod-links a')['href'],quote=True))
footer=footer.replace('@YOUTUBE@',escape(pod.select_one('.ep-card h4 a')['href'],quote=True))
html=html[:footer_start]+footer+html[footer_end:]
html=html.replace("document.querySelector('#current').textContent=active.name;","")
html=html.replace("'.main-nav a,.mini a'","'.main-nav a,.mini a,.sitemap a'")
html=html.replace('byId.get(location.hash.slice(1))',"""byId.get(location.hash.slice(1).split('/')[0])""")
a=html.index("document.addEventListener('click',e=>{\n  if(performance.now()");b=html.index('// Wheel deltas',a)
html=html[:a]+(work/'edition-reader.js').read_text(encoding='utf-8')+'\n'+html[b:]
html=html.replace('// Wheel deltas',(work/'roster-portraits.js').read_text(encoding='utf-8')+'\n// Wheel deltas',1)
html=html.replace('// Wheel deltas',(work/'site-footer.js').read_text(encoding='utf-8')+'\n// Wheel deltas',1)
html=html.replace("overlay.remove();","overlay.remove();window.dispatchEvent(new Event('lifang-arrived'));")
html=html.replace("  const position=wheelOrder.indexOf(active);\n  const next=wheelOrder[position+1];\n  document.querySelector('.wheel-hint').textContent=next?'向下滚动，前往「'+next.name+'」':'向上滚动，返回「'+wheelOrder[position-1].name+'」';\n",'')
a=html.index('// Wheel deltas');b=html.index("reduced.addEventListener('change',()=>{if(reduced.matches){freeze();settle(active);}});",a)
html=html[:a]+(work/'reading-tour.js').read_text(encoding='utf-8')+'\n'+html[b:]
a=html.index('function updateScrollMode()');b=html.index('// Sample the live camera',a)
html=html[:a]+html[b:]
html=html.replace('  updateScrollMode();\n','').replace('new ResizeObserver(updateScrollMode).observe(stage);','')
html=html.replace('function navigate(face,writeHistory=true,from=null)',"function navigate(face,writeHistory=true,from=null,enterAt='top')")
html=html.replace('    active=face;reflect(focused);',"""    const destination=panels.get(face.id);
    if(writeHistory)destination.scrollTop=enterAt==='bottom'?destination.scrollHeight:0;
    active=face;reflect(focused);""")
# The official VP31147 Frosted recipe: 18px diffusion, 90% saturation, a fine
# grain, and a softly refracted rim. The same agate plate runs behind every card.
poster,movie=render_liquid(work)
html=html.replace('@LIQUID_POSTER@','data:image/webp;base64,'+b64encode(poster.read_bytes()).decode())
html=html.replace('@LIQUID_MOVIE@','data:video/mp4;base64,'+b64encode(movie.read_bytes()).decode())
grain=Image.new('L',(96,96))
seed=2903
for y in range(96):
    for x in range(96):
        seed=(1664525*seed+1013904223)&0xffffffff
        grain.putpixel((x,y),seed>>24)
grain_bytes=BytesIO()
grain.save(grain_bytes,'PNG')
# VP31147 encodes the inward normals of a rounded rectangle in the R/G channels.
nw,nh=180,110
normals=Image.new('RGB',(nw,nh))
for y in range(nh):
    for x in range(nw):
        px,py=x+.5-nw/2,y+.5-nh/2
        qx,qy=abs(px)-nw/2+10,abs(py)-nh/2+10
        ax,ay=max(0,qx),max(0,qy)
        length=math.hypot(ax,ay)
        dist=10-length-min(max(qx,qy),0)
        weight=max(0,1-max(0,dist)/7.8)**1.5
        dx,dy=(ax/length,ay/length) if length else (int(qx>=qy),int(qx<qy))
        normals.putpixel((x,y),(round(128-127*weight*math.copysign(dx,px)),round(128-127*weight*math.copysign(dy,py)),128))
map_bytes=BytesIO()
normals.save(map_bytes,'PNG')
html=html.replace('@NORMAL_MAP@','data:image/png;base64,'+b64encode(map_bytes.getvalue()).decode())
surface_css=(work/'people-glass.css').read_text(encoding='utf-8')
surface_css=surface_css.replace('@GRAIN@','data:image/png;base64,'+b64encode(grain_bytes.getvalue()).decode())
html=html.replace('</style>',(work/'edition.css').read_text(encoding='utf-8')+surface_css+(work/'site-footer.css').read_text(encoding='utf-8')+(work/'reading.css').read_text(encoding='utf-8')+(work/'nav-cube.css').read_text(encoding='utf-8')+(work/'vertical-editions.css').read_text(encoding='utf-8')+'\n</style>',1)
# Expand the already embedded display font for the new mastheads and profile/section titles.
fragment=BeautifulSoup(''.join(layouts+readers),'html.parser')
alphabet='让技术的人找到市场，AI立方连接会做、内容懂商业。了解加入方式'
alphabet+=''.join(t.get_text() for t in fragment.select('h1,h2,h3,h4,summary strong,.host-tile small,.event-date,.chronicle-head,.reader-section-title,.ticket-main,.ticket-header'))
alphabet+=''.join(t['data-title'] for t in fragment.select('[data-title]'))+'0123456789¥—–·，。＋×「」《》'
font=TTFont('C:/Windows/Fonts/NotoSerifSC-VF.ttf',recalcTimestamp=False)
opt=subset.Options();opt.name_IDs += [0,13,14];opt.layout_features=['kern','palt']
sub=subset.Subsetter(options=opt);sub.populate(text=alphabet);sub.subset(font);font.flavor='woff2';buffer=BytesIO();font.save(buffer)
html=re.sub(r'data:font/woff2;base64,[A-Za-z0-9+/=]+','data:font/woff2;base64,'+b64encode(buffer.getvalue()).decode(),html,count=1)
out.write_bytes(html.encode('utf-8'))
print('Built',len(layouts)+1,'faces,',len(readers),'readers,',len(people),'profiles;',out.stat().st_size,'bytes.')
