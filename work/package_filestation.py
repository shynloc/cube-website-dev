from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import json
import re
from bs4 import BeautifulSoup

work = Path(__file__).resolve().parent
package = work / 'ailifang'
assets = package / 'assets'
assets.mkdir(parents=True, exist_ok=True)
source = (work.parent/'outputs/六面交互原型/index.html').read_text(encoding='utf-8')
public = 'https://dshdisk.acks.com.cn/ailifang/'
doc = BeautifulSoup(source, 'html.parser')
names = {}
names[doc.select_one('#brand-icon')['href']] = 'lifang-logo'
for face in ('content','tech'):
    names[doc.select_one('#'+face+'-layout .chapter-art')['data-page-src']]=face+'-illustration'
for person in doc.select('.person-entry'):
    names[person.img['data-page-src']] = person['id']
for i, brand in enumerate(doc.select('.brand-cell'),1):
    label = re.sub('[^a-z0-9]+','-',brand.figcaption.get_text().lower()).strip('-')
    names[brand.img['data-page-src']] = f'brand-{i:02d}'+('-'+label if label else '')
for i, image in enumerate(doc.select('.ep-cover img'),1):
    names[image['data-page-src']] = f'podcast-{6-i:02d}'
for i, image in enumerate(doc.select('.salon-pictures img'),1):
    names[image['data-page-src']] = f'salon-{i:02d}'
names[doc.select_one('.event-extra-photo img')['data-page-src']] = 'salon-carousel-extra'
names[doc.select_one('.salon-wechat img')['data-page-src']] = 'salon-wechat'
for poster in doc.select('.global-next-posters button'):
    names[poster.img['data-page-src']] = 'global-next-2027-'+poster['data-poster']
names[doc.select_one('.qr-mini img')['data-page-src']] = 'join-wechat'
names[doc.select_one('.service-thumb img')['data-page-src']] = 'brand-wall-cover'
pattern = re.compile(r'data:([\w/+.-]+);base64,([A-Za-z0-9/+=]+)')
files = {}
def replace(match):
    uri = match.group(0)
    if uri in files:
        return public + files[uri]
    mime = match[1]
    label = names.get(uri) or {'font/woff2':'editorial'}[mime]
    ext = {'image/webp':'webp','image/jpeg':'jpg','image/png':'png','video/mp4':'mp4','font/woff2':'woff2'}[mime]
    raw = b64decode(match[2],validate=True)
    name = f'{label}-{sha256(raw).hexdigest()[:10]}.{ext}'
    (assets/name).write_bytes(raw)
    files[uri] = 'assets/'+name
    return public + files[uri]
html = pattern.sub(replace,source)
# Keep the doctype first for MIME sniffing. An ASCII wire representation also
# preserves Chinese text on file hosts that omit both MIME type and charset.
def escape_block(block):
    if block.startswith('<script'):
        escape_char=lambda c:json.dumps(c,ensure_ascii=True)[1:-1]
    elif block.startswith('<style'):
        escape_char=lambda c:'\\'+format(ord(c),'x')+' '
    else:
        escape_char=lambda c:f'&#{ord(c)};'
    return re.sub(r'[^\x00-\x7f]',lambda m:escape_char(m[0]),block)
blocks=re.split(r'(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>)',html,flags=re.S)
entry=''.join(escape_block(block) for block in blocks).encode('ascii')
(package/'index.html').write_bytes(entry)
paths = sorted(set(files.values()))+['index.html']
manifest = []
for key in paths:
    raw = (package/key).read_bytes()
    manifest.append({'key':key,'size':len(raw),'sha':sha256(raw).hexdigest()})
(work/'filestation-manifest.json').write_text(json.dumps(manifest),encoding='utf-8')
print(f'{len(paths)-1} assets, entry {len(entry)} bytes, total {sum(f["size"] for f in manifest)} bytes')
