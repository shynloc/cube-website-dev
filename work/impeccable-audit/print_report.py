from pathlib import Path
from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright
from PIL import Image
import fitz

d=Path(__file__).resolve().parent
md=next((d.parents[1]/'outputs').glob('*Impeccable审查报告.md'))
render=MarkdownIt('commonmark',{'html':False}).enable('table')
parts=md.read_text(encoding='utf-8').split('\n---\n')
assert len(parts)==4
with Image.open(d/'phone-join.jpg') as im:
    im.crop((165,600,390,810)).save(d/'qr-evidence.jpg',quality=92)
sheets=[]
for i,part in enumerate(parts):
    body=render.render(part)
    if i==0:
        body+="""<div class="spread"><figure><img src="desktop-home.jpg"><figcaption>首页 · 立方体与品牌标识</figcaption></figure>
        <figure><img src="desktop-content.jpg"><figcaption>内容页 · 编辑插画与阅读层级</figcaption></figure></div>"""
    if i==1:
        body+="""<figure class="qr"><img src="qr-evidence.jpg"><figcaption><b>390 × 844 · 加入页右下角浏览器截图</b><br>黑色立方体覆盖二维码卡片的一角。该区域接收的是导航点击；点击图片中心仍可以放大。</figcaption></figure>"""
    if i==2:
        body+="""<div class="spread"><figure><img src="desktop-team.jpg"><figcaption>团队页 · 主理人与导师</figcaption></figure>
        <figure><img src="desktop-tech.jpg"><figcaption>技术页 · 插画与工作台</figcaption></figure></div>"""
    sheets.append(f'<section><header>AI立方 <span>网站审查　 /　 1.1 BETA</span></header>{body}<footer>Impeccable　·　2026 年 12 月 8 日 <strong>{i+1:02} / 04</strong></footer></section>')
style="""
@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;color:#252324;font:11pt/1.58 'Microsoft YaHei',sans-serif}
section{position:relative;width:210mm;min-height:296.7mm;padding:12mm 15mm 17mm;break-after:page}section:last-child{break-after:auto}
header,footer{display:flex;justify-content:space-between;align-items:center;font:600 9pt/1.45 'Microsoft YaHei',sans-serif;color:#70564c}
header{padding-bottom:3mm;border-bottom:.5mm solid #362e2a}footer{position:absolute;bottom:7mm;left:15mm;right:15mm;border-top:.25mm solid #cbbdb1;padding-top:2.5mm}
h1,h2,h3{color:#252324;line-height:1.22}h1,h2{font-family:'Noto Serif SC','SimSun',serif}
h1{font-size:25pt;margin:5mm 0 2.5mm}h2{font-size:20pt;margin:5mm 0 3mm}h1~h2{font-size:15pt;margin:3mm 0}
h3{font-size:13.6pt;margin:4mm 0 2mm;color:#873b28}p{margin:2mm 0 3mm}p strong{font-weight:700}
a{color:#783d2d;text-decoration:underline}code{overflow-wrap:anywhere;font:9.1pt/1.5 Consolas,'Microsoft YaHei',monospace}
table{width:100%;border-collapse:collapse;font-size:10pt;line-height:1.52;margin:3mm 0}td,th{padding:2mm;vertical-align:top;text-align:left;border-bottom:.2mm solid #d1c5bb}
th{background:#f1e9df;color:#52392d}th:first-child,td:first-child{white-space:nowrap}tr:last-child td{border-bottom:.4mm solid #918278}
.spread{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin-top:4mm}figure{margin:0}figure img{width:100%;display:block;border:.2mm solid #d7cbc1}
figcaption{font-size:8.5pt;color:#685e54;margin-top:1.5mm}.qr{margin-top:4mm;display:flex;align-items:center;gap:5mm;padding:3mm;background:#f3eee6}
.qr img{width:31mm}.qr figcaption{max-width:115mm;line-height:1.6}.qr b{font-size:9.7pt;color:#573828}
"""
page_html=d/'audit-print.html'
page_html.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>AI立方 · Impeccable 审查报告</title><style>'+style+'</style>'+''.join(sheets)+'</html>',encoding='utf-8')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    p=b.new_page();p.goto(page_html.as_uri());p.evaluate('document.fonts.ready')
    p.pdf(path=str(md.with_suffix('.pdf')),prefer_css_page_size=True,print_background=True)
    b.close()
with fitz.open(md.with_suffix('.pdf')) as doc:
    print('PDF pages',len(doc))
    for idx,p in enumerate(doc):
        print(idx+1,len(p.get_text()),p.get_text().strip().splitlines()[-2:])
        p.get_pixmap(matrix=fitz.Matrix(.68,.68)).save(d/f'proof-{idx+1}.png')
    assert len(doc)==4
