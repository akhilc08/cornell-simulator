import json,time,urllib.request,urllib.parse,re,html,sys
from pathlib import Path
P=Path('data/refs/_quad/codex-2');P.mkdir(parents=True,exist_ok=True)
if (P/'COMMONS_STOPPED.txt').exists(): raise SystemExit('Commons collection stopped after HTTP429; no retry or bypass.')
HEAD={'User-Agent':'CornellArchitectureReferenceStudy/1.0 (personal noncommercial visual reference collection)'}
def get(url):
 req=urllib.request.Request(url,headers=HEAD)
 with urllib.request.urlopen(req,timeout=45) as r:return r.read()
def api(params):
 return json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(format='json',**params))))
def clean(s):return html.unescape(re.sub('<[^>]+>','',s or '')).strip()
existing=json.loads((P/'existing-sources.json').read_text())
manifest=json.loads((P/'manifest.json').read_text()) if (P/'manifest.json').exists() else {'collection':'codex-2','images':[],'skipped':[]}
jobs=json.loads((P/'commons-jobs.json').read_text())
for j in jobs:
 title=j['title'] if j['title'].startswith('File:') else 'File:'+j['title']
 if any(i.get('commonsTitle')==title for i in manifest['images']):continue
 try:
  result=api(dict(action='query',titles=title,prop='imageinfo',iiprop='url|extmetadata|size'))
  page=next(iter(result['query']['pages'].values()));info=page.get('imageinfo',[{}])[0]
  if not info.get('url'):manifest['skipped'].append(dict(j,reason='Commons file unavailable'));continue
  ext=info.get('extmetadata',{});val=lambda k:clean(ext.get(k,{}).get('value',''))
  old=existing.get(title[5:]);oldpath=Path(old['existingFile']) if old else None
  # Avoid duplicating images already present in the original reference collection.
  if oldpath and oldpath.exists() and not j.get('allowHigherResolution'):
   manifest['skipped'].append(dict(j,reason='Already present in original refs',existingFile=str(oldpath)));print('EXISTS',title,flush=True);continue
  folder=P/j['building']/'licensed';folder.mkdir(parents=True,exist_ok=True)
  filename=re.sub(r'[^A-Za-z0-9._-]+','-',title[5:]);dest=folder/filename
  time.sleep(2)
  dest.write_bytes(get(info['url']))
  e=dict(filename=str(dest.relative_to(P)),building=j['building'],side=j.get('side','unknown'),sourceUrl=info.get('descriptionurl','https://commons.wikimedia.org/wiki/'+urllib.parse.quote(title)),downloadUrl=info['url'],imageDate=val('DateTimeOriginal') or val('DateTime') or 'unknown',credit=val('Artist') or 'unknown',licence=val('LicenseShortName') or 'unknown',licenceUrl=val('LicenseUrl') or 'unknown',description=val('ImageDescription'),size=[info.get('width'),info.get('height')],commonsTitle=title,capturedAt=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),purpose=j.get('purpose','architecture reference'))
  if old:e['existingLowerResolution']=str(oldpath)
  manifest['images'].append(e);print('SAVED',e['filename'],flush=True)
 except Exception as exc:
  manifest['skipped'].append(dict(j,reason=str(exc)));print('ERROR',title,str(exc),flush=True)
  if '429' in str(exc):
   print('Rate limited; stopping, no retry or bypass.',flush=True);break
 finally:
  (P/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');time.sleep(2)
