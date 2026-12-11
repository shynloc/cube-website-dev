"""The content and technology pages share the existing editorial shell."""
from html import escape
from base64 import b64encode
from io import BytesIO
from pathlib import Path
from PIL import Image


def illustration(filename,alt):
    directory=Path(__file__).resolve().parents[1]/'outputs/网站插画'
    with Image.open(directory/filename) as image:
        image.thumbnail((1200,800),Image.Resampling.LANCZOS)
        output=BytesIO()
        image.save(output,'WEBP',quality=78,method=6)
        w,h=image.size
    src='data:image/webp;base64,'+b64encode(output.getvalue()).decode()
    return f'<img class="chapter-art" data-page-src="{src}" width="{w}" height="{h}" alt="{alt}" decoding="async">'


def add_editions(spread, route, img, episode):
    cover=img('播客-04.jpg','《我用AI》第四期播客封面，嘉宾孙可可')
    editorial=illustration('内容页-选题讨论.png','彩色手绘的选题会，创作者围桌整理分镜与录音素材。')
    workshop=illustration('技术页-工作流演示.png','彩色手绘的技术工作坊，导师用白板演示工作流，学员举笔提问。')
    spread('content',f'''
      <header class="press-head"><p class="folio-kicker">内容 / 新媒体运营</p>
        <h1 class="folio-title" id="title-content">把一个选题<br>做成<em>作品</em></h1>
        <p class="folio-intro">一条视频、一篇图文或一期播客，都可以从读者问过的一个问题开始。选题、制作和发布后的反馈，是同一次创作的三个环节。</p></header>
      {editorial}
      <section class="press-desk" aria-label="新媒体创作流程">
        <article><h2>选题与脚本</h2><p>从评论或群聊里挑一个具体问题，写下读者最想知道的答案。用一个亲身经历作开头，再列出需要演示的步骤。</p></article>
        <article><h2>拍摄与制作</h2><p>先录清关键操作，再决定用画面、文字还是声音来解释。把同一份素材剪成短视频，也可以整理成一篇能照着做的图文。</p></article>
        <article><h2>发布与运营</h2><p>发布后对照观看时长、收藏和评论，找到观众停下来或离开的地方。下一期就从一个还没讲清的问题接着做。</p></article>
      </section>
      <aside class="press-cover"><a href="{escape(episode,quote=True)}" target="_blank" rel="noopener noreferrer">{cover}
        <span class="episode-copy"><span>《我用AI》播客 · EP04</span><strong>孙可可谈 AI 自媒体从 0 到 1</strong></span><b aria-hidden="true">↗</b></a></aside>''')

    topics=[
        ('support','技术支持','把一次报错缩小到一个步骤。',
         '带上输入样例、完整报错和预期结果，再逐步排查工具配置、接口调用与工作流。',
         [('复现问题','用一条脱敏样例重跑出错步骤。'),('定位原因','查看输入格式、权限和返回内容。'),('验证修复','用同一条样例重跑，再检查一个边界情况。')]),
        ('training','技术培训','用自己的任务练一条工作流。',
         '从反复要做的小事开始，练习把模型、工具和人工检查接起来，并留下可以复用的操作记录。',
         [('准备素材','选一段访谈，明确摘要应该保留哪些信息。'),('搭建流程','把转写、提取要点和人工校对串成三个步骤。'),('独立复做','换一段录音重跑，标出需要调整的地方。')]),
        ('research','技术研究','让不同模型回答同一道题。',
         '围绕实际场景比较模型和工具，固定输入与评价标准，记录取舍以及目前仍未解决的问题。',
         [('固定样例','给两个模型相同的长文、问题和引用要求。'),('逐项对照','分别记录准确度、耗时和调用成本。'),('记录边界','保存失败样例，写明结论适用的任务范围。')])
    ]
    choices='';sheets=''
    for i,(key,label,title,lead,steps) in enumerate(topics):
        choices+=f'<input type="radio" id="lab-{key}" name="lab-topic" value="{key}" {"checked" if i==0 else ""}><label for="lab-{key}">{label}</label>'
        rows=''.join(f'<li><strong>{name}</strong><span>{desc}</span></li>' for name,desc in steps)
        sheets+=f'<article class="lab-sheet" data-case="{key}"><h2>{title}</h2><p>{lead}</p><ol>{rows}</ol></article>'
    spread('tech',f'''
      <header class="lab-head"><p class="folio-kicker">技术 / 实践与研究</p>
        <h1 class="folio-title" id="title-tech">从问题出发，<br>把方法<em>跑通</em>。</h1>
        <p class="folio-intro">工具选型、工作流搭建、模型评测时，都可以把正在做的任务带进社群。先让问题可复现，再一起验证解决办法。</p>
        {route('team','认识主理人与导师')}</header>
      {workshop}
      <fieldset class="lab-workbench"><legend>技术工作台</legend><div class="lab-body"><div class="lab-switch">{choices}</div>{sheets}</div></fieldset>''')
