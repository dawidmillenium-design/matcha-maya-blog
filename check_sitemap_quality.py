"""Check current sitemap links, metadata, regional coverage and SVG heroes."""
from pathlib import Path
from lxml import etree,html
import json,urllib.parse,subprocess,re
from collections import Counter,defaultdict,deque
import os
os.chdir(Path(__file__).resolve().parent)
B='https://dawidmillenium-design.github.io/matcha-maya-blog/'
paths={urllib.parse.unquote(u.removeprefix(B)) or 'index.html':u for u in etree.parse('sitemap.xml').xpath('//*[local-name()="loc"]/text()')}
titles=Counter();descs=Counter();assets=set();edges={};errors=[];reg=defaultdict(set);h1=0;missing=[]
for p,u in paths.items():
 d=html.fromstring(Path(p).read_bytes().decode());t=d.xpath('//title/text()');de=d.xpath('//meta[@name="description"]/@content')
 if len(t)!=1 or len(de)!=1 or not de[0].strip():errors.append((p,'title/desc'))
 titles[t[0]]+=1;descs[de[0]]+=1
 if len(d.xpath('//h1'))!=1:errors.append((p,'h1'))
 else:h1+=1
 can=d.xpath('//link[@rel="canonical"]/@href')
 if can!=[u]:errors.append((p,'canonical',can,u))
 for name in ('og:title','og:description','og:image','og:url','twitter:title','twitter:description','twitter:image'):
  meta=d.xpath(f'//meta[@name="{name}" or @property="{name}"]/@content')
  if len(meta)!=1 or not meta[0]:errors.append((p,name,meta))
 if d.xpath('//meta[@property="og:url"]/@content')!=[u]:errors.append((p,'og:url'))
 imgs=d.xpath('//figure[@class="mm-svg-hero"]/img')
 if len(imgs)!=1:errors.append((p,'hero'))
 else:
  im=imgs[0];a=im.get('src').removeprefix('/matcha-maya-blog/');assets.add(a)
  if not Path(a).is_file() or im.get('width')!='1200' or im.get('height')!='520' or not im.get('alt'):errors.append((p,'img',a))
  e=etree.parse(a);assert e.getroot().get('viewBox')=='0 0 1200 520' and not e.xpath('//*[local-name()="script" or local-name()="image" or local-name()="foreignObject"]')
 if p.startswith('regions/'):
  for href in d.xpath('//a[contains(@href,"-coworking-guide.html")]/@href'):reg[Path(href).name].add(p)
 links=set()
 for a in d.xpath('//a[@href]/@href'):
  absurl=urllib.parse.urljoin(u,a)
  if absurl.startswith(B):
   target=urllib.parse.unquote(urllib.parse.urlsplit(absurl).path.removeprefix('/matcha-maya-blog/')).rstrip('/') or 'index.html'
   if Path(target).is_dir():target+='/index.html'
   if not Path(target).exists():errors.append((p,'link',a,target))
   if target in paths:links.add(target)
 edges[p]=links
 if '-coworking-guide' in p:
  if not d.xpath('//*[contains(@class,"mm-evidence")]'):errors.append((p,'no disclosure'))
  if not any(l.startswith('regions/') for l in links):errors.append((p,'no region link'))
  if not d.xpath('//form[@id="workday"]'):errors.append((p,'missing calculator'))
 if 'noindex' in ' '.join(d.xpath('//meta[@name="robots"]/@content')).lower():errors.append((p,'sitemap noindex'))
for p in paths:
 if '-coworking-guide' in p and p not in reg:errors.append((p,'uncovered by region'))
q=deque(['index.html']);dist={'index.html':0}
while q:
 p=q.popleft()
 for l in edges[p]:
  if l not in dist:dist[l]=dist[p]+1;q.append(l)
if set(paths)-dist.keys():errors.append(('unreachable',list(set(paths)-dist.keys())))
print('Sitemap',len(paths),'H1',h1,'assets',len(assets),'region city coverage',len(reg),'max depth',max(dist.values()),'errors',errors[:20],len(errors),'dupe titles',sum(v>1 for v in titles.values()),'dupe desc',sum(v>1 for v in descs.values()))
print('Duplicate titles',[x for x,v in titles.items() if v>1],'Duplicate descriptions',[x for x,v in descs.items() if v>1])
assert not errors and all(v==1 for v in titles.values()) and all(v==1 for v in descs.values())

# Enforce the versioned per-page lastmod ledger; editors must regenerate after
# changing any selected page. No file mtimes or blanket build-date refresh.
from hashlib import sha256
from datetime import datetime, timezone
ledger_path = Path('.github/sitemap-page-fingerprints.json')
assert ledger_path.is_file(), 'Missing sitemap fingerprint ledger'
ledger = json.loads(ledger_path.read_text(encoding='utf-8'))['pages']
assert set(ledger) == set(paths), 'Fingerprint manifest membership differs from sitemap'
dates = {e.findtext('{*}loc'):e.findtext('{*}lastmod') for e in etree.parse('sitemap.xml').getroot()}
for name, url in paths.items():
    row = ledger[name]
    assert row['sha256'] == sha256(Path(name).read_bytes()).hexdigest(), f'Stale page hash: {name}; run generate_sitemap.py'
    assert dates[url] == row['lastmod'], f'Sitemap/ledger lastmod mismatch: {name}'
    stamp = datetime.fromisoformat(row['lastmod'].replace('Z', '+00:00'))
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    assert stamp <= datetime.now(timezone.utc), f'Future lastmod: {name}'
print('Lastmod ledger passed:', len(ledger), 'pages')
