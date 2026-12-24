import urllib.request,re,html,json,time
from pathlib import Path
P=Path('data/refs/_quad/codex-2');m=json.loads((P/'manifest.json').read_text())
for slug in ['spillerman-photos','winter-photos-2024-25','vintage-slides-3','favorite-campus-spots','olin-library-renovations','olin-call-board']:
 source='https://alumni.cornell.edu/cornellians/'+slug+'/'
 try:s=urllib.request.urlopen(source,timeout=40).read().decode()
 except Exception as e:
  m['skipped'].append(dict(sourceUrl=source,reason=str(e)));continue
 for f in re.findall(r'<figure.*?</figure>',s,re.S):
  alt=re.search(r' alt="([^"]*)"',f)
  if not alt:continue
  desc=html.unescape(alt.group(1));caption=' '.join(html.unescape(re.sub('<[^>]+>',' ',f)).split())
  if not any(x in (desc+' '+caption).lower() for x in ['olin','mcgraw','morrill','sibley','arts quad','white hall','goldwin']):continue
  urls=re.findall(r'(https://[^\s",]+) (\d+)w',f)
  if not urls:continue
  url=html.unescape(max(urls,key=lambda a:int(a[1]))[0]);name=url.rsplit('/',1)[1]
  if any(i.get('downloadUrl')==url for i in m['images']):continue
  building=next((x for x in ['olin','mcgraw','morrill','sibley','goldwin','white'] if x in (desc+' '+caption).lower()),'arts-quad')
  group=('night-weather' if slug in ['spillerman-photos','winter-photos-2024-25','vintage-slides-3'] else 'olin-library' if building=='olin' else 'autumn')
  dest=P/group/'public-reference'/(slug+'-'+name);dest.parent.mkdir(parents=True,exist_ok=True)
  try:
   dest.write_bytes(urllib.request.urlopen(url,timeout=40).read());m['images'].append(dict(filename=str(dest.relative_to(P)),building=building,side='unknown',sourceUrl=source,downloadUrl=url,imageDate='unknown'+('; historical slide, see source caption' if slug=='vintage-slides-3' else ''),credit='Garrett Spillerman / Cornellians' if slug=='spillerman-photos' else 'Cornell University / Cornellians; individual photographer unknown',licence='Not stated; public reference only, no reuse permission',description=desc,sourceCaption=caption));print('SAVED',dest.relative_to(P),flush=True)
  except Exception as e:
   m['skipped'].append(dict(sourceUrl=url,reason=str(e)));print('ERROR',e,flush=True)
   if '403' in str(e) or '429' in str(e):break
  finally:(P/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
  time.sleep(3)
