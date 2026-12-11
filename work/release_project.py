"""Keep the user's editable project and its standalone rollback package together."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

root=Path(__file__).resolve().parent.parent
repo=Path('D:/AI³立方VI设计/版本管理')
entry='outputs/六面交互原型/index.html'
parts=('build_six_editions.py before-six-editions.html rendered.html people.json hero-cube.js '
       'edition-reader.js roster-portraits.js reading-tour.js site-footer.js site-footer.html '
       'edition.css reading.css people-glass.css site-footer.css nav-cube.css '
       'vp31147-source.zip team_liquid.py team-liquid.mp4 team-liquid.webp serif-ofl.txt '
       'package_filestation.py verify_filestation.py filestation-manifest.json').split()
def git(*args):
    subprocess.run(['git','-C',str(repo),'-c','user.name=AI3 Project','-c','user.email=project@localhost',
                    '-c','core.autocrlf=false',*args],check=True,stdout=subprocess.PIPE)
def copy(relative):
    src=root/relative;target=repo/relative;target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(src,target)
def sync_base():
    for file in parts:copy('work/'+file)
    for f in (root/'outputs/全站内容存档/素材').rglob('*'):
        if f.is_file():copy(f.relative_to(root))
    for obj in json.loads((root/'work/filestation-manifest.json').read_text()):
        copy('work/ailifang/'+obj['key'])
    copy(entry)
if sys.argv[1]=='freeze':
    if repo.exists():raise RuntimeError('Refusing to recreate an existing version repository')
    repo.mkdir(parents=True)
    sync_base()
    (repo/'VERSION').write_text('1.0-beta\n',encoding='utf-8')
    (repo/'.gitattributes').write_text('* -text\n',encoding='ascii')
    (repo/'README.md').write_text('''# AI³ 立方网站

版本号见 VERSION。work 存放构建源码，outputs/全站内容存档/素材 存放原始图片。

## 恢复 1.0 beta

回滚包内的 `outputs/六面交互原型/index.html` 可以直接离线打开。
恢复公网版本时，将包内 `work/ailifang/assets/` 中的文件上传至文件站的 `ailifang/assets/`，然后把 `work/ailifang/index.html` 上传至 `ailifang/index.html`。
`work/filestation-manifest.json` 记录了每个发布文件的 SHA-256，可用于核对下载内容。

## 从源码构建

在项目目录依次运行 `python -X utf8 work/build_six_editions.py` 和 `python -X utf8 work/package_filestation.py`。
构建使用 Python 3、beautifulsoup4、Pillow、fontTools、brotli、FFmpeg 和 Windows 系统字体 Noto Serif SC。发布包内已包含构建结果。
''',encoding='utf-8')
    git('init','-b','stable');git('add','--all');git('commit','-m','Freeze verified 1.0 beta website and source')
    git('tag','-a','v1.0-beta','-m','1.0 beta rollback baseline')
    out=root/'outputs/版本';out.mkdir(exist_ok=True)
    archive=out/'AI立方-1.0-beta-回滚包.zip'
    git('archive','--format=zip','-o',str(archive),'v1.0-beta')
    with ZipFile(archive) as z:
        assert z.testzip() is None
        for file in json.loads(z.read('work/filestation-manifest.json')):
            assert hashlib.sha256(z.read('work/ailifang/'+file['key'])).hexdigest()==file['sha']
        assert z.read(entry)==(root/entry).read_bytes()
    git('switch','-c','dev/1.1-beta')
    print('Rollback archive verified',archive.stat().st_size)
elif sys.argv[1]=='iteration':
    assert subprocess.check_output(['git','-C',str(repo),'branch','--show-current'],text=True).strip()=='dev/1.1-beta'
    sync_base()
    for file in ['site-map.js','vertical-editions.css','new_editions.py','check_vertical.py']:
        copy('work/'+file)
    (repo/'VERSION').write_text('1.1-beta\n',encoding='utf-8')
    readme=repo/'README.md'
    readme.write_text(readme.read_text(encoding='utf-8')+'''
## 1.1 beta 开发预览

当前开发分支为 `dev/1.1-beta`，已封存版本的标签为 `v1.0-beta`。
文件站的 `ailifang/index.html` 保留 1.0 beta。独立入口 `ailifang/preview/1.1-beta/index.html` 提供新版预览。
发布预览时，先将清单中新出现的带哈希文件上传到 `ailifang/assets/`，再将本次生成的网页上传到预览入口。
运行 `python -X utf8 work/check_vertical.py` 检查本地离线版，运行 `python -X utf8 work/verify_filestation.py` 核对公开预览和素材。
''',encoding='utf-8')
    git('add','--all');git('commit','-m','Start 1.1 beta with eight-page vertical navigation')
