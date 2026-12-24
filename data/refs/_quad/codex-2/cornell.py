import urllib.request,re,html,json,time
from pathlib import Path
P=Path('data/refs/_quad/codex-2');m=json.loads((P/'manifest.json').read_text())
s=(P/'cornell-autumn.html').read_text();source='https://alumni.cornell.edu/cornellians/autumn-photos/'
for f in re.findall(r'<figure.*?</figure>',s,re.S):
 alt=re.search(r' alt="([^"]*)"',f)
 if not alt:continue
 desc=html.unescape(alt.group(1))
 if not any(x in desc.lower() for x in ['mcgraw','lincoln','sibley','ezra']) or 'Ag Quad' in desc:continue
 urls=re.findall(r'(https://[^\s",]+) (\d+)w',f)
 if not urls:continue
 url=html.unescape(max(urls,key=lambda a:int(a[1]))[0]);name=url.rsplit('/',1)[1];dest=P/'autumn'/'public-reference'/name;dest.parent.mkdir(parents=True,exist_ok=True)
 try:
  dest.write_bytes(urllib.request.urlopen(url,timeout=40).read())
  m['images'].append(dict(filename=str(dest.relative_to(P)),building=('mcgraw-hall' if 'steps of McGraw Hall' in desc else 'lincoln-hall' if 'Lincoln Hall' in desc else 'sibley-hall' if 'Sibley' in desc else 'arts-quad'),side='unknown',sourceUrl=source,downloadUrl=url,imageDate='unknown (filename suggests '+name[:4]+')',credit='Cornell University Photography; individual credit unknown',licence='Not stated; public reference only, no reuse permission',description=desc));print('SAVED',name,flush=True)
 except Exception as e:
  m['skipped'].append(dict(sourceUrl=url,reason=str(e)));print('ERROR',e,flush=True)
  if '403' in str(e) or '429' in str(e):break
 finally:(P/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
 time.sleep(3)
(P/'cornell-autumn.html').unlink(missing_ok=True)
