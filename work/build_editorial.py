from base64 import b64encode
from io import BytesIO
from pathlib import Path
import re
from fontTools import subset
from fontTools.ttLib import TTFont

work=Path(__file__).resolve().parent
dst=work.parent/'outputs/六面交互原型/index.html'
html=(work/'before-magazine.html').read_text(encoding='utf-8')
previous=html[html.index('.home-poster{'):html.index('</style>')]
retained=[]
for line in previous.splitlines():
    if line.startswith('@media'):
        condition,rules=line[:-1].split('{',1)
        blocks=re.findall(r'([^{}]+\{[^{}]*\})',rules)
        keep=[rule for rule in blocks if rule.startswith(('.cube-','.bar{','.main-nav ','.mini{'))]
        if keep:retained.append(condition+'{'+''.join(keep)+'}')
    elif line.startswith(('.cube-','.intro-','#arrival.')):
        retained.append(line)

copy='''    <div class="home-copy">
      <div class="heading-spread">
        <p class="home-rubric"><abbr>AI</abbr> 创作者与创业者的资源连接网络</p>
        <h1 id="title-home" class="home-title" aria-label="让技术的人找到市场，让市场的人找到技术">
          <span class="headline-line"><small>让技术的人找到</small><strong>市场</strong><i>，</i></span>
          <span class="headline-line"><small>让市场的人找到</small><strong>技术</strong></span>
        </h1>
      </div>
      <div class="home-deck">
        <p class="home-lead"><strong>AI立方连接<span class="phrase">会做技术、</span><span class="phrase">会做内容、</span><span class="phrase">懂商业的人。</span></strong>我们在这个付费社群里交流技术难题，分享合作机会，对接产品、服务和自媒体商单。</p>
        <div class="home-column">
          <div class="topic-picks" role="group" aria-label="探索社群方向"><button type="button" aria-pressed="true">技术</button><span aria-hidden="true">/</span><button type="button" aria-pressed="false">内容</button><span aria-hidden="true">/</span><button type="button" aria-pressed="false">商业</button></div>
          <p class="topic-note" aria-live="polite">从工具选型到工作流搭建，和一线实操的导师拆解具体问题。</p>
        </div>
      </div>
      <div class="home-actions">
        <a class="join-home" href="#join">了解加入方式 <b aria-hidden="true">↓</b></a>
        <a class="team-home" href="#team">认识<span class="team-count"> <em>3</em> 位</span>主理人与<span class="team-count"> <em>10</em> 位</span>导师 <span class="team-arrow" aria-hidden="true">→</span></a>
      </div>
    </div>
'''
start=html.index('    <div class="home-copy">')
html=html[:start]+copy+html[html.index('    <div class="cube-bench"',start):]

font=TTFont('C:/Windows/Fonts/NotoSerifSC-VF.ttf')
license=(work/'serif-ofl.txt').read_text(encoding='utf-8').strip()
credit=font['name'].getDebugName(0)
options=subset.Options()
options.name_IDs += [0,13,14]
options.layout_features=['kern','palt']
sub=subset.Subsetter(options=options)
sub.populate(text='让技术的人找到市场，AI立方连接会做、内容懂商业。了解加入方式')
sub.subset(font)
font.flavor='woff2'
stream=BytesIO()
font.save(stream)
encoded=b64encode(stream.getvalue()).decode()
face='@font-face{font-family:"Lifang Editorial";font-style:normal;font-weight:200 900;font-display:swap;src:url(data:font/woff2;base64,'+encoded+') format("woff2")}'
editorial=(work/'home-editorial.css').read_text(encoding='utf-8')
html=html.replace(previous,'\n'.join(retained)+'\n'+face+'\n'+editorial+'\n')
html=html.replace('</style>','</style>\n<script type="text/plain" id="type-license">Noto Serif SC, subset for this page. '+credit+'\n'+license+'\n</script>')
dst.write_bytes(html.encode('utf-8'))
print('Embedded type subset:',len(stream.getvalue()),'bytes. Kept',len(retained),'existing art rules.')
