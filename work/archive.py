from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import base64
import json
import re
from io import BytesIO

from bs4 import BeautifulSoup
from PIL import Image

work = Path(__file__).resolve().parent
output = work.parent / "outputs" / "全站内容存档"
assets = output / "素材"
assets.mkdir(parents=True, exist_ok=True)
page = BeautifulSoup((work / "rendered.html").read_text(encoding="utf-8"), "html.parser")
people = json.loads((work / "people.json").read_text(encoding="utf-8"))
source = Path(r"D:\AI³立方VI设计\ai-lifang-website-source\aili-fang-wang-zhan.html")
source_dom = BeautifulSoup(source.read_bytes().decode("utf-8-sig"), "html.parser")
lines = []
files = {}
image_paths = {}

def txt(node):
    return re.sub(r"\s+", " ", node.get_text("", strip=False)).strip()

def field(node, selector):
    return txt(node.select_one(selector))

def add(*blocks):
    for block in blocks:
        lines.extend([block, ""])

def heading(level, label, anchor=None):
    if anchor:
        add(f'<a id="{anchor}"></a>')
    add("#" * level + " " + label)

def cell(s):
    return s.replace("|", r"\|").replace("\n", "<br>")

def table(columns, rows):
    def row(values):
        return "| " + " | ".join(cell(str(v)) for v in values) + " |"
    add("\n".join([row(columns), row(["---"] * len(columns)), *(row(r) for r in rows)]))

def link(label, url):
    return f"[{label}]({url})"

def external(node):
    return link(txt(node), node["href"])

def asset(node):
    return link(node["alt"], image_paths[id(node)])

def collect_images(selector, prefix, use_handle=False):
    for i, node in enumerate(page.select(selector), start=1):
        head, b64 = node["src"].split(",", 1)
        assert head.startswith("data:image/") and ";base64" in head
        raw = base64.b64decode(b64, validate=True)
        digest = sha256(raw).hexdigest()
        if digest not in files:
            with Image.open(BytesIO(raw)) as img:
                ext = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}[img.format]
                img.verify()
            if use_handle:
                name = people[i-1]["handle"].lstrip("@")
            elif selector == ".brand-card img":
                name = node["alt"].replace(" ","-").replace(".","")
            else:
                name = f"{i:02}"
            dest = assets / f"{prefix}-{name}.{ext}"
            dest.write_bytes(raw)
            files[digest] = dest.relative_to(output).as_posix()
        image_paths[id(node)] = files[digest]

for selector, prefix in [(".brand img", "品牌标识"), (".hero-logo img", "首屏标识"), (".wechat-qr img", "加入社群"), (".ep-card img", "播客"), (".session-imgs img", "线下沙龙"), (".brand-card img", "合作品牌"), (".sub-card img", "子品牌封面")]:
    collect_images(selector, prefix)
collect_images(".person img", "人物", use_handle=True)
assert len(image_paths) == len(page.select("img"))

home = [
    ("vision", "首屏与社区愿景", "#vision", "社群面向谁、撮合什么需求、团队规模与早鸟价，以及两个行动入口。"),
    ("pillars", "技术、内容与商业", "", "三张卡片分别介绍技术答疑、内容传播和商业对接。"),
    ("team", "社群主理人与导师", "#team", "3 位主理人、10 位导师的介绍与 X 账号，以及导师邀请卡。"),
    ("subbrands", "社群子品牌", "#subbrands", "勇哥商单群、《我用AI》播客、可可AI线下活动三个入口。"),
    ("events", "线下活动", "#events", "Global NEXT 2027 深圳线下亮相计划。"),
    ("space", "Space 回放", "#space", "两期节目的主题、时间、参与者、回放与补充资料。"),
    ("join", "加入 AI立方与会员权益", "#join", "价格、审核说明、微信二维码、入群四步及四项权益。"),
    ("story", "我们的故事", "#story", "从「冲击万粉」群到 AI立方的起源与四个时间节点。")
]
sub = [
    ("brands", "勇哥商单群 · 品牌墙", "#/brands", "按原站分类列出 9 类、25 家已合作品牌及其标识。"),
    ("podcast", "《我用AI》播客", "#/podcast", "节目定位、五期节目详情、各期 YouTube 视频和 Spotify 入口。"),
    ("offline", "可可AI线下活动", "#/offline", "两期深圳沙龙、第三期邀约与 Global NEXT 2027 计划。")
]

heading(1, "AI立方｜全站内容存档")
add("**归档日期**　2026 年 12 月 7 日　　**来源**　" + f"`{source}`",
    "本版网站共 4 个页面视图。下表可跳到各板块，正文按原站展示顺序保留标题、文案、名单和按钮去向。价格、人数、节目进度和活动计划均按本地版本记录。图片链接打开本次归档的原始素材。")
heading(2, "页面与板块索引")
table(["页面", "板块", "原站位置", "内容"], [
    ["全站", link("页头与导航","#navigation"), "`#top`", "网站标题、品牌署名和主导航。"],
    *[["首页", link(label, "#"+key), f"`{route}`" if route else "首屏之后", summary] for key,label,route,summary in home],
    *[["二级页", link(label, "#"+key), f"`{route}`", summary] for key,label,route,summary in sub],
    ["全站", link("页脚","#footer"), "各页底部", "品牌署名、口号与线下亮相预告。"],
    ["附录", link("人物方向标签与原站差异","#notes"), "源码补充", "人物资料字段及改版时可回查的原文差异。"]
])

heading(2, "全站 · 页头与导航", "navigation")
add("**浏览器标题**　" + txt(source_dom.title),
    "**品牌入口**　AI立方　" + field(page, ".brand small") + "　→　首页顶部 `#top`",
    "**品牌图**　" + asset(page.select_one(".brand img")))
table(["主导航原文", "原站去向"], [[txt(n), f"`{n['href']}`"] for n in page.select("header nav a")])
add("在宽度 760 像素及以下的布局中，页头显示品牌入口和「加入社群」。")

heading(2, "首页")
hero = page.select_one("#vision")
heading(3, "首屏与社区愿景", "vision")
add(field(hero, ".eyebrow"), "**" + field(hero, "h1") + "**", field(hero, ".lead"))
table(["首屏数字", "原站说明"], [[field(n,"b"),field(n,"span")] for n in hero.select(".hero-meta > div")])
table(["首屏按钮", "原站去向"], [[txt(n), f"`{n['href']}`"] for n in hero.select(".hero-actions a")])
add("**主视觉**　"+asset(hero.select_one("img")))

pillars = hero.find_next_sibling("section")
heading(3, field(pillars,"h2"), "pillars")
add(field(pillars,".sec-head p"))
rows=[]
for i,n in enumerate(pillars.select("article"), start=1):
    svg=n.select_one("svg")
    svg["xmlns"]="http://www.w3.org/2000/svg"
    dest=assets / f"三条线-{i:02}.svg"
    dest.write_text(str(svg),encoding="utf-8")
    rows.append([field(n,".num"),field(n,"h3"),field(n,"p"),link("图标",dest.relative_to(output).as_posix())])
table(["栏目","标题","正文","原图"],rows)

team = page.select_one("#team")
heading(3, field(team,"h2"), "team")
add(field(team,".sec-head p"))
for role in ("主理人","导师"):
    heading(4,role)
    rows=[]
    for n in team.select(".person"):
        if field(n,".role-tag")==role:
            a=n.select_one(".xlink")
            rows.append([field(n,"h3"),field(n,"p"),external(a),asset(n.img)])
    table(["姓名","原站介绍","X 主页","头像"],rows)
invite=team.select_one(".person-invite")
heading(4,field(invite,".invite-mark")+" "+field(invite,"h3"))
add("  \n".join(invite.p.stripped_strings))

subs=page.select_one("#subbrands")
heading(3,field(subs,"h2"),"subbrands")
add(field(subs,".sec-head p"))
for n in subs.select(".sub-card"):
    heading(4,field(n,"h3"))
    add("**栏目**　"+field(n,".sub-card-kicker"),field(n,"p"),
        "**卡片入口**　"+link(field(n,".sub-card-foot span")+" →", "#"+n["href"].split("/")[1])+"　·　原站 `"+n["href"]+"`",
        "**封面**　"+asset(n.img))

events=page.select_one("#events")
heading(3,field(events,"h2"),"events")
add(field(events,".sec-head p"))
heading(4,field(events,"h3"))
add("**活动标签**　"+field(events,".fe-tag"),
    "**日期牌**　"+"　·　".join(events.select_one(".fe-date").stripped_strings),
    field(events,".feature-event p"))

space=page.select_one("#space")
heading(3,field(space,"h2"),"space")
add(field(space,".sec-head p"))
for n in space.select(".space-card"):
    heading(4,field(n,".ep")+" · "+field(n,"h3"))
    add(field(n,".date"),field(n,"p"),
        "**参与者**　"+"　/　".join(txt(x) for x in n.select(".chip")),
        "　·　".join(external(x) for x in n.select(".links a")))

join=page.select_one("#join")
heading(3,field(join,"h2"),"join")
add(field(join,".join p"),"**"+field(join,".price b")+"**　"+field(join,".price span"),
    txt(join.select(".join p")[1]),field(join,".note"),asset(join.img)+"　"+field(join,"figcaption"))
heading(4,"入群流程")
table(["步骤","操作","说明"],[[field(n,"i"),field(n,"b"),field(n,"span")] for n in join.select(".steps li")])
heading(4,txt(join.select("h2")[1]))
table(["权益","原站说明"],[[field(n,"h3"),field(n,"p")] for n in join.select(".card")])

story=page.select_one("#story")
heading(3,field(story,"h2"),"story")
add(field(story,".sec-head p"),field(story,".story-lead"))
table(["时间","节点","原站叙述"],[[field(n,".t-date"),field(n,"h3"),field(n,"p")] for n in story.select(".t-item")])

def subheading(key):
    block=page.select_one("#page-"+key)
    heading(2,"二级页 · "+field(block,"h2"),key)
    add(f"**原站路径**　`#/{key}`　　**返回入口**　"+link(field(block,".back-link"),"#subbrands")+"　·　原站 `#subbrands`",
        field(block,".sec-head p"))
    return block

brands=subheading("brands")
labels={"video":"AI 视频","design":"图像·设计","3d":"3D 生成","game":"AI 游戏","model":"模型·算力","frontier":"前沿模型","agent":"Agent·工具","hardware":"硬件·OS","finance":"内容·金融"}
groups=defaultdict(list)
for n in brands.select(".brand-card"):
    groups[n["data-cat"]].append(asset(n.img))
table(["合作类别","数量","品牌名称与原始标识（原站顺序）"],[[labels[k],len(v),"、".join(v)] for k,v in groups.items()])

pod=subheading("podcast")
cover_headlines=["不是程序员 也能用 AI 做工具","不会写代码，她用 AI 做出了育儿小程序","做出产品，才发现没人买","不必成为专家，才开始","奶爸局 · 一边带娃 一边搞AI"]
for i,n in enumerate(pod.select(".ep-card")):
    a=n.select_one("h4 a")
    heading(3,field(n,".ep-badge")+" · "+txt(a))
    add(field(n,".ep-meta"),field(n,"p"),
        "**封面主文案**　"+cover_headlines[i],
        link("在 YouTube 观看",a["href"])+"　·　"+asset(n.img))
add(external(pod.select_one(".pod-links a")))

off=subheading("offline")
for n in off.select(".session-card"):
    heading(3,field(n,"h3"))
    add("**"+field(n,".session-theme")+"**",field(n,".session-desc"),external(n.select_one(".link-btn")),
        "**活动配图**\n\n"+"\n".join("- "+asset(x) for x in n.select("img")))
heading(3,"第三期邀约")
next_p=off.select_one(".offline-next")
add(str(next_p.contents[0])+external(next_p.a))
panel=off.select_one(".offline-panel-card")
heading(3,field(panel,"h3"))
add(field(panel,"p"),link(field(panel,".link-btn"),"#events")+"　·　原站 `#events`")

heading(2,"全站 · 页脚","footer")
add(*(txt(n) for n in page.select("footer .wrap > span")))
heading(2,"附录 · 人物方向标签与原站差异","notes")
heading(3,"人物资料里的方向标签")
add("源码为以下 10 人保存了方向标签。当前人物卡展示身份、姓名、简介、头像和 X 主页，标签仅存于数据中。")
table(["人物","源码标签"],[[p["name"],"、".join(p["tags"])] for p in people if p.get("tags")])
heading(3,"原站中两处值得复核的内容")
add("- **合作品牌标识**　「AI 游戏」第一张卡的图片说明为 Alaya Lab，图中可见字样为 gear ZERO。品牌表保留源码名称，点击名称可核对原图。\n- **故事时间线**　起点写作「2026 年 11 月 5 日」，2027 年 1 月的预告写有「把线上这一年多攒下的人和事」。两处原文均保留，时间跨度可在改版定稿时确认。")
doc=output / "AI立方-全站内容存档.md"
doc.write_text("\n".join(lines).rstrip()+"\n",encoding="utf-8")
print(f"{len(image_paths)} image uses; {len(files)} unique raster assets + 3 SVGs; {doc.stat().st_size} Markdown bytes")
