import json,re
from pathlib import Path
P=Path('data/refs/_quad/codex-2');m=json.loads((P/'manifest.json').read_text());keep=set(json.loads((P/'retain-photographs.json').read_text()))
# Latest capture wins where a camera frame was repeated while diagnosing URL handling.
latest={x['filename']:x for x in m['images']};kept=[];rejected=[]
for file,v in latest.items():
 if '/google/' not in file and file not in keep:
  (P/file).unlink(missing_ok=True);rejected.append(dict(filename=file,reason='Not selected: people-focused, rendering, duplicate context or outside priorities'));continue
 if '/google/' in file and not file.startswith('uris-library/'):
  (P/file).unlink(missing_ok=True);rejected.append(dict(filename=file,reason='Distant soft doorway zoom, not enough improvement over prior set'));continue
 if '/google/' in file and 'west-pano-heading' in file:
  # Caller supplies only visually confirmed headings after final review.
  if Path(file).name not in json.loads((P/'keep-google.json').read_text()):
   (P/file).unlink(missing_ok=True);rejected.append(dict(filename=file,reason='Black frame or camera not useful'));continue
 v['visuallyVerified']=True
 if '/google/' in file:
  v['imageDate']='October 2018' if 'uris-library/' in file else 'March 2019'
  v['credit']='Google Maps / Madelyn (visible panorama credit)' if 'uris-library/' in file else 'Google Maps / Benjamin Bachman (visible panorama credit)'
  if file.startswith('uris-library/google/'):
   v['description']='Rendered view from newly discovered close west-slope panorama; see filename for framing, compass headings are not reliable surveyed bearings'
   v['side']='west facade / west-slope camera; visual identification, not calibrated compass'
  if file=='uris-library/google/west.jpg':v.update(side='west-slope garden/path viewpoint, facing Willard Straight; Uris wall not centered',description='New outdoor west-slope viewpoint: curved benches, gravel/asphalt edge, planted bed, handrail and surrounding slope context')
 # Put the most useful building-specific photos under that building, preserving seasonal sources elsewhere.
 move=None
 if '2019_1593_067' in file:move='mcgraw-hall'
 if 'IMG_7820-A' in file:move='goldwin-smith-hall'
 if 'IMG_1623-A' in file:move='sibley-hall'
 if 'Morrill_Hall_snow_dogs' in file:move='morrill-hall'
 if 'Velcro_sneakers' in file or 'Winter_walk_outside_Olin' in file:move='olin-library'
 if move:
  new=move+'/public-reference/'+Path(file).name;(P/new).parent.mkdir(parents=True,exist_ok=True);(P/file).replace(P/new);v['filename']=new;v['building']=move
 if 'source-page' in v['filename']:v['role']='source-page companion; not an additional distinct photo'
 kept.append(v)
m['images']=kept;m['rejected']=rejected;m['collectionNotes']=['All network capture/download ran on existing SECOND forge via tools/on2 tools/forge.', 'Commons downloads stopped on HTTP429. LOC public endpoints returned403; no bypass attempted.', 'Public-reference photos are not open licensed. Unknown image dates/individual credits remain unknown.']
(P/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
for b in ['mcgraw-tower','mcgraw-hall','morrill-hall','white-hall','sibley-hall','goldwin-smith-hall','olin-library','lincoln-hall','uris-library','stimson-hall','tjaden-hall','autumn','stone','night-weather']:
 for kind in ['google','licensed']:(P/b/kind).mkdir(parents=True,exist_ok=True)
for f in P.glob('contact-*.jpg'):f.unlink()
print('Retained',len(kept),'image assets;',sum(x.get('role','').startswith('source-page') for x in kept),'source-page companion')
