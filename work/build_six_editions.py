from base64 import b64encode
from collections import defaultdict
from functools import lru_cache
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
from bs4 import BeautifulSoup
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont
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
host_people=[person for person in people if person['role']=='host']
mentor_people=[person for person in people if person['role']=='mentor']
html=html.replace(' <em>3</em> 位</span>主理人与<span class="team-count"> <em>10</em> 位',
                  f' <em>{len(host_people)}</em> 位</span>主理人与<span class="team-count"> <em>{len(mentor_people)}</em> 位',1)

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
    if path.name.startswith(('加入','线下报名-微信')):
        return 'data:image/jpeg;base64,'+b64encode(path.read_bytes()).decode(),im.size
    if path.name.startswith('Global-NEXT-2027-'):
        stream=BytesIO()
        im.save(stream,'WEBP',lossless=True,method=5)
        return 'data:image/webp;base64,'+b64encode(stream.getvalue()).decode(),im.size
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
    filename=person.get('portrait',f"人物-{person['handle'][1:]}.jpg")
    return img(filename,'','face-photo')
def kicker(text):return f'<p class="folio-kicker">{text}</p>'
def route(hash_,label,cls='edition-link',extra=''):
    return f'<a class="{cls}" href="#{hash_}" {extra}>{label} <span aria-hidden="true">↗</span></a>'
def template(id_,body):return f'<template id="{id_}">{body}</template>\n'
layouts=[]
def spread(key,body):layouts.append(template(key+'-layout',f'<div class="folio {key}-folio">{body}</div>'))
readers=[]
def reading(key,owner,title,body):
    flow=' data-chapter' if key in ('brands','podcast','salons','space','benefits') else ''
    if key in ('brands','podcast','salons','space'):
        flow+=' data-page-reading'
    if key=='space':
        flow+=' data-standalone-page'
    readers.append(f'<template id="read-{key}" data-owner="{owner}" data-title="{escape(title)}"{flow}>{body}</template>')

nav_items=[
    ('home','社区愿景','愿景'),('team','主理人与导师','团队'),('services','社群子品牌','子品牌'),
    ('events','线下活动','线下'),('events/space','Space 回放','Space'),('join','加入社群','加入'),
]
nav_links=''.join(f'''<a href="#{dest}" aria-label="{label}"{' class="nav-join"' if dest=='join' else ''}>
    <span class="full" aria-hidden="true">{label}</span><span class="compact" aria-hidden="true">{short}</span></a>'''
    for dest,label,short in nav_items)
html=html.replace('<a class="wordmark"', '<div class="bar-brand"><a class="wordmark"',1)
html=html.replace('<nav class="main-nav" aria-label="顶部导航"></nav></header>',f'''
      <span class="brand-tagline">技术 × 内容 × 商业</span>
    </div>
    <nav class="main-nav" aria-label="顶部导航">{nav_links}</nav>
  </header>
  <div class="page-actions" hidden>
    <button class="site-back" type="button"><span aria-hidden="true">←</span> 返回</button>
  </div>''',1)

# Story. Keep the original milestones visible as a continuous timeline.
story=original.select_one('#story')
story_lead=story.select_one('.story-lead')
story_lead['class']=['story-passage']
milestones=[]
for node in story.select('.t-item'):
    marker=' class="upcoming"' if 'next' in node.get('class',[]) else ''
    milestones.append(f'''<li{marker}><p class="story-date">{txt(node,'.t-date')}</p>
      <h2>{txt(node,'h3')}</h2><p class="story-caption">{txt(node,'p')}</p></li>''')
spread('story',f'''<div class="story-copy">
    <h1 class="folio-title" id="title-story">{txt(story,'.sec-head h2')}</h1>
    <p class="folio-intro">{txt(story,'.sec-head p')}</p>
    {story_lead}
    <ol class="story-timeline">{''.join(milestones)}</ol>
    {route('team','认识主理人与导师')}</div>''')

# Services. A reader per publication preserves each original archive and its external destinations.
pillars=original.select_one('section')
subs=original.select_one('#subbrands')
pillar_items=[]
for i,n in enumerate(pillars.select('.card')):
    icon=(assets/f'三条线-{i+1:02d}.svg').read_text(encoding='utf-8')
    icon=icon[icon.index('<svg'):]
    pillar_items.append(f'''<article class="pillar-card">
      <div class="pillar-icon">{icon}</div><small>{txt(n,'.num')}</small>
      <h3>{txt(n,'h3')}</h3><p>{txt(n,'p')}</p></article>''')
vision_content=template('vision-content',f'''<section class="community-pillars"><div class="vision-inner">
    <h2 class="folio-title">{txt(pillars,'.sec-head h2')}</h2><p class="pillar-intro">{txt(pillars,'.sec-head p')}</p>
    <div class="pillar-grid">{''.join(pillar_items)}</div></div></section>''')
entries=[]
for n,dest,cover in zip(subs.select('.sub-card'),['services/brands','services/podcast','events/salons'],['子品牌封面-01.png','播客-05.jpg','线下沙龙-02.jpg']):
    entries.append(f'''<a class="subbrand-card" href="#{dest}">
      <div class="service-thumb">{img(cover)}</div><div class="subbrand-card-copy">
      <small>{txt(n,'.sub-card-kicker')}</small><h2>{txt(n,'h3')}</h2><p>{txt(n,'p')}</p>
      <div class="subbrand-card-link">{txt(n,'.sub-card-foot span')}<span aria-hidden="true">→</span></div></div></a>''')
spread('services',f'''<section class="service-index">
    <h1 id="title-services" class="folio-title">社群子品牌</h1>
    <p class="subbrand-intro">{txt(subs,'.sec-head p')}</p><div class="subbrand-grid">{''.join(entries)}</div></section>''')

brands=original.select_one('#page-brands')
groups=defaultdict(list)
for n in brands.select('.brand-card'):
    name=n.img['alt']; filename='合作品牌-'+name.replace(' ','-').replace('.','')+'.png'
    groups[n['data-cat']].append(f'<figure class="brand-cell">{img(filename)}<figcaption class="srt">{escape(name)}</figcaption></figure>')
assert len(groups)==9 and sum(map(len,groups.values()))==25
brand_logos=''.join(cell for group in groups.values() for cell in group)
reading('brands','services','勇哥商单群 · 品牌墙',f'<p class="reader-lead">{txt(brands,".sec-head p")}</p><div class="brand-grid">{brand_logos}</div>')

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
    return f'''<li class="roster-card"><article class="profile-card">
        <span class="roster-portrait">{faceimg(person)}</span>
        <h3 class="roster-caption"><a data-person="{handle}" href="#team/people">{caption}</a></h3>
        <p class="person-intro">{escape(person['intro'])}</p>
        {external(person['url'],'<b aria-hidden="true">𝕏</b> '+escape(person['handle'])+' <span aria-hidden="true">↗</span>','roster-x')}
        </article></li>'''

hosts=''.join(roster_card(p) for p in host_people)
mentors=''.join(roster_card(p) for p in mentor_people)
spread('team',f'''<div class="roster">
    <div class="roster-intro"><h1 id="title-team">社群主理人<span class="roster-and">与</span>导师</h1>
    <p>{len(host_people)} 位主理人负责组局与连接，{len(mentor_people)} 位导师覆盖技术、内容与商业的不同方向。重磅导师在持续邀请中，名单会陆续更新。</p></div>
    <section aria-labelledby="host-heading"><h2 id="host-heading" class="roster-heading">主理人</h2>
    <ul class="host-grid">{hosts}</ul></section>
    <section aria-labelledby="mentor-heading"><h2 id="mentor-heading" class="roster-heading">导师</h2>
    <ul class="mentor-grid">{mentors}<li class="invitation-slot"><span aria-hidden="true">＋</span><small>导师持续邀请中</small></li></ul></section>
    </div>''')
directory=[]
for label,key,items in [('主理人','hosts',host_people),('导师','mentors',mentor_people)]:
    cards=[]
    for p in items:
        tags=''.join(f'<span>{escape(v)}</span>' for v in p.get('tags',[]))
        cards.append(f'''<article class="person-entry" id="person-{p['handle'][1:]}"><div class="portrait-ring">{faceimg(p)}</div>
        <div><h4>{escape(p['name'])}</h4>{external(p['url'],escape(p['handle'])+' ↗','person-handle')}<p>{escape(p['intro'])}</p>
        <div class="person-tags">{tags}</div></div></article>''')
    directory.append(f'<section id="directory-{key}"><h3 class="reader-section-title">{label}<small>{len(items)} 位</small></h3><div class="person-grid">{"".join(cards)}</div></section>')
reading('people','team','主理人与导师',f'''<div class="directory-nav"><button data-jump="directory-hosts">{len(host_people)} 位主理人 ↓</button><button data-jump="directory-mentors">{len(mentor_people)} 位导师 ↓</button></div>
{''.join(directory)}<aside class="invite-note"><b>导师持续邀请中</b>　更多导师正在邀请加入，名单陆续更新。</aside>''')

# Events. Use a captioned photograph of the actual salon; keep the forthcoming appearance clearly labelled as planned.
events=original.select_one('#events'); space=original.select_one('#space'); off=original.select_one('#page-offline')
next_event_copy=txt(events,'.feature-event p')
next_event_title=txt(off,'.offline-panel-card h3')
salon_captions=[('深圳 · 龙华','2026-10-31'),('深圳 · 福田','2026-11-14')]
first_location,first_date=salon_captions[0]
second_location,second_date=salon_captions[1]
spread('events',f'''<figure class="event-photo" aria-label="可可 AI 线下沙龙图片轮播">
    <div class="event-viewport">
      {img('线下沙龙-01.jpg','第一期可可 AI 线下沙龙，大家带着电脑围坐在投影前。')}
      <div class="event-photo-controls">
        <button type="button" class="event-photo-playback" aria-label="暂停自动轮播">暂停</button>
        <span class="event-photo-count" aria-hidden="true"></span>
      </div>
      <button type="button" class="event-photo-prev" aria-label="上一张活动图片">‹</button>
      <button type="button" class="event-photo-next" aria-label="下一张活动图片">›</button>
    </div>
    <template class="event-extra-photo" data-location="{second_location}" data-date="{second_date}">
      {img('线下沙龙-轮播补图.png','第二期可可 AI 线下沙龙，主讲人与参与者围坐交流 AI 的实际用途。')}
    </template>
    <figcaption aria-live="polite" aria-atomic="true"><span class="event-photo-location">{first_location}</span>
    <span>可可 AI 线下沙龙 ／ <time datetime="{first_date}">{first_date.replace('-','.')}</time></span></figcaption></figure>
    <div class="event-copy">{kicker('Offline Events · 深圳')}<h1 id="title-events" class="folio-title">线下活动</h1>
    <p class="folio-intro">{txt(events,'.sec-head p')}</p>
    <div class="event-bill event-feature">
      <div class="event-date"><small>2027 · JAN</small><b>16–17</b><small>深圳</small></div>
      <div><h2>{next_event_title}</h2><p>{next_event_copy}</p></div>
    </div>
    <div class="event-links">{route('events/salons','可可 AI 线下沙龙')}</div></div>''')
sessions=[]
for i,n in enumerate(off.select('.session-card')):
    photos=''.join(img(f'线下沙龙-{2*i+j+1:02d}.jpg',a['alt']) for j,a in enumerate(n.select('img')))
    metadata=txt(n,'h3').replace('14:00–17:00','')
    location,date=salon_captions[i]
    sessions.append(f'''<article class="salon-entry" data-location="{location}" data-date="{date}"><p class="reader-meta">{metadata}</p><h3>{txt(n,'.session-theme').removeprefix('主题：')}</h3>
    <div class="salon-pictures">{photos}</div><div><p>{txt(n,'.session-desc')}</p>{linklist(n,'.link-btn')}</div></article>''')
next_event=off.select_one('.offline-next')
salon_wechat='线下报名-微信.jpg'
salon_wechat_card=img(salon_wechat,'线下沙龙报名联系微信：Soul mate 的二维码名片')
save_salon_wechat=f'<a download="Soul mate-微信名片.jpg" href="{resource(salon_wechat)[0]}">保存微信二维码</a>'
next_posters=[
    ('martina','Martina 活动海报','Global NEXT 2027 深圳站 Martina 海报，含购票二维码'),
    ('partners','合作平台与社区伙伴','Global NEXT 2027 合作平台和社区伙伴海报，含小红书科技、小宇宙和 AI立方'),
]
posters=''.join(f'''<button type="button" data-poster="{key}" data-image-preview aria-label="放大查看{label}">
    {img(f'Global-NEXT-2027-{key}.png',alt)}<span>{label} ↗</span></button>''' for key,label,alt in next_posters)
reading('salons','events','可可AI线下活动',f'''<p class="reader-lead">{txt(off,'.sec-head p')}</p>{''.join(sessions)}
    <aside class="invite-note salon-invite">
      <div><h3>第三期邀约</h3><p>想参加第三期线下沙龙，可以用微信扫码添加 Soul mate，联系报名。</p>
      <p>也可以到 X 私信 {external(next_event.a['href'],txt(next_event.a))}。</p></div>
      <figure class="salon-wechat">
        <button type="button" data-image-preview aria-label="放大 Soul mate 的微信二维码">{salon_wechat_card}</button>
        <figcaption>{save_salon_wechat}</figcaption>
      </figure>
    </aside>
    <section class="global-next-details">
      <div class="global-next-intro event-feature"><h3>{next_event_title}</h3><p>{next_event_copy}</p></div>
      <div class="global-next-posters">{posters}</div>
    </section>''')
spaces=[]
for n in space.select('.space-card'):
    guests=''.join(f'<span>{txt(c)}</span>' for c in n.select('.chip'))
    spaces.append(f'''<article class="space-entry"><small>{txt(n,'.ep')} ／ {txt(n,'.date')}</small><h2>{txt(n,'h3')}</h2>
    <p>{txt(n,'p')}</p><div class="person-tags">{guests}</div><div class="audio-links">{linklist(n,'.links a')}</div></article>''')
spaces.append(f'''<article class="space-entry"><small>第 03 期 ／ 2026 年 12 月 10 日 · 近 2 小时</small>
    <h2>如何利用 AI 出海＋获客</h2>
    <p>产品做出来以后，怎么找到海外客户？夏林果的出海日记聊关键词调研和市场本地化，虹安拆解 SEO 与 GEO 的区别，左海分享如何在 Reddit 上通过帮助用户解决问题来建立信任。</p>
    <div class="person-tags"><span>主持 · Martina在进化</span><span>嘉宾 · 夏林果的出海日记</span><span>嘉宾 · 虹安</span><span>嘉宾 · 左海</span></div>
    <div class="audio-links">
    {external('https://x.com/i/spaces/1ybWbOYoOzEjrk','▶ 听回放（X Spaces）')}
    {external('https://www.xiaoyuzhoufm.com/episode/6b1cf26f1cf81347ed8e48ad','小宇宙收听')}
    {external('https://x.com/i/article/2131676510260228096','阅读复盘长文')}
    {external('https://x.com/MartinaBuilds/status/2132058549098250410','查看 X 原帖')}
    </div></article>''')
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
    <div><p>早鸟会员</p><strong><sup>¥</sup>199</strong><small>人民币／位 · 限 50 人</small></div>
    <a class="qr-mini" href="#join/wechat">{qr}<span>放大微信二维码 ↗</span></a></div>
    <div class="ticket-stub"><strong>联系主理人 Martina</strong>{contacts}<p>若未打开名片，可点二维码保存，再在微信中识别。</p><small>{txt(join.select(".join p")[1])}{txt(join,".note")}</small></div></aside>''')
rights=''.join(f'<article class="benefit"><h3>{txt(n,"h3")}</h3><p>{txt(n,"p")}</p></article>' for n in join.select('.card'))
reading('benefits','join','会员权益',rights)
reading('wechat','join','添加 Martina 的微信',f'<figure class="qr-full">{qr}<figcaption>{save_qr}<p>{phone_hint}</p></figcaption></figure>{contacts}')
add_editions(spread,route,img,pod.select('.ep-card h4 a')[3]['href'])

html=html.replace('<script>\nconst faces =',''.join(layouts)+vision_content+'\n'+''.join(readers)+'''
<dialog class="folio-reader" aria-labelledby="read-title"><header class="reader-nav"><span id="read-section"></span><button class="reader-close" aria-label="关闭阅读窗口">关闭 <b aria-hidden="true">×</b></button></header>
<div class="reader-scroll" tabindex="0"><h2 id="read-title"></h2><div class="reader-contents"></div></div></dialog>
<dialog class="image-preview" aria-label="图片预览">
  <form method="dialog"><button class="reader-close" autofocus>关闭 <b aria-hidden="true">×</b></button></form>
  <img alt="">
</dialog>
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
  if(face.id==='home')panel.append(document.querySelector('#vision-content').content.cloneNode(true));
  for(const source of document.querySelectorAll('template[data-chapter][data-owner="'+face.id+'"]')){
    const chapter=document.createElement('section');
    chapter.className='edition-chapter';
    chapter.dataset.chapter=source.id.slice(5);
    const standalone=source.hasAttribute('data-standalone-page');
    if(standalone)chapter.dataset.standalonePage='';
    const heading=document.createElement(standalone?'h1':'h2');
    heading.textContent=source.dataset.title;
    if(source.hasAttribute('data-page-reading')){
      chapter.tabIndex=-1;
      heading.id=source.id+'-heading';
      chapter.setAttribute('aria-labelledby',heading.id);
    }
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
for(const face of faces){
'''+html[html.index('  const panel=document.createElement',b):]
html=html.replace("fillNet(document.querySelector('.mini'),false);","fillMini(document.querySelector('.mini'));")
footer_start=html.index('  <footer class="controls">')
footer_end=html.index('</footer>',footer_start)+len('</footer>')
footer=(work/'site-footer.html').read_text(encoding='utf-8')
footer=footer.replace('@SPOTIFY@',escape(pod.select_one('.pod-links a')['href'],quote=True))
footer=footer.replace('@YOUTUBE@',escape(pod.select_one('.ep-card h4 a')['href'],quote=True))
html=html[:footer_start]+footer+html[footer_end:]
html=html.replace("document.querySelector('#current').textContent=active.name;","")
html=html.replace("  for(const a of document.querySelectorAll('.main-nav a,.mini a')){",
                  "  for(const a of document.querySelectorAll('.mini a')){")
html=html.replace("function reflect(focusPanel=false){\n","function reflect(focusPanel=false){\n  reflectMainNavigation();\n")
html=html.replace("  document.title=active.name+' · AI立方';\n",'')
html=html.replace('byId.get(location.hash.slice(1))',"""byId.get(location.hash.slice(1).split('/')[0])""")
a=html.index("document.addEventListener('click',e=>{\n  if(performance.now()");b=html.index('// Wheel deltas',a)
html=html[:a]+(work/'edition-reader.js').read_text(encoding='utf-8')+'\n'+html[b:]
html=html.replace('// Wheel deltas',(work/'site-footer.js').read_text(encoding='utf-8')+'\n// Wheel deltas',1)
html=html.replace('// Wheel deltas',(work/'event-photos.js').read_text(encoding='utf-8')+'\n// Wheel deltas',1)
html=html.replace("overlay.remove();","overlay.remove();window.dispatchEvent(new Event('lifang-arrived'));")
html=html.replace("  const position=wheelOrder.indexOf(active);\n  const next=wheelOrder[position+1];\n  document.querySelector('.wheel-hint').textContent=next?'向下滚动，前往「'+next.name+'」':'向上滚动，返回「'+wheelOrder[position-1].name+'」';\n",'')
a=html.index('// Wheel deltas');b=html.index("reduced.addEventListener('change',()=>{if(reduced.matches){freeze();settle(active);}});",a)
html=html[:a]+(work/'reading-tour.js').read_text(encoding='utf-8')+'\n'+html[b:]
a=html.index('function updateScrollMode()');b=html.index('// Sample the live camera',a)
html=html[:a]+html[b:]
html=html.replace('  updateScrollMode();\n','').replace('new ResizeObserver(updateScrollMode).observe(stage);','')
html=html.replace('function navigate(face,writeHistory=true,from=null)',"function navigate(face,writeHistory=true,from=null,enterAt='top')")
html=html.replace("history.pushState(null,'','#'+face.id)","pushSiteHistory('#'+face.id)")
html=html.replace('    active=face;reflect(focused);',"""    const destination=panels.get(face.id);
    if(writeHistory)destination.scrollTop=enterAt==='bottom'?destination.scrollHeight:0;
    active=face;reflect(focused);""")
roster_css=(work/'people-glass.css').read_text(encoding='utf-8')
html=html.replace('</style>',(work/'edition.css').read_text(encoding='utf-8')+roster_css+(work/'site-footer.css').read_text(encoding='utf-8')+(work/'reading.css').read_text(encoding='utf-8')+(work/'nav-cube.css').read_text(encoding='utf-8')+(work/'vertical-editions.css').read_text(encoding='utf-8')+'\n</style>',1)
# Expand the already embedded display font for the new mastheads and profile/section titles.
fragment=BeautifulSoup(''.join(layouts+readers)+vision_content,'html.parser')
alphabet='让技术的人找到市场，AI立方连接会做、内容懂商业。了解加入方式'
alphabet+=''.join(t.get_text() for t in fragment.select('h1,h2,h3,h4,summary strong,.host-tile small,.event-date,.reader-section-title,.ticket-main,.ticket-header'))
alphabet+=''.join(t['data-title'] for t in fragment.select('[data-title]'))+'0123456789¥—–·，。＋×「」《》'
font=TTFont('C:/Windows/Fonts/NotoSerifSC-VF.ttf',recalcTimestamp=False)
opt=subset.Options();opt.name_IDs += [0,13,14];opt.layout_features=['kern','palt']
sub=subset.Subsetter(options=opt);sub.populate(text=alphabet);sub.subset(font);font.flavor='woff2';buffer=BytesIO();font.save(buffer)
html=re.sub(r'data:font/woff2;base64,[A-Za-z0-9+/=]+','data:font/woff2;base64,'+b64encode(buffer.getvalue()).decode(),html,count=1)
out.write_bytes(html.encode('utf-8'))
print('Built',len(layouts)+1,'faces,',len(readers),'readers,',len(people),'profiles;',out.stat().st_size,'bytes.')
