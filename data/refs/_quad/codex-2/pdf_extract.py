import sys,json
from pathlib import Path
P=Path('data/refs/_quad/codex-2');sys.path.insert(0,str(P/'_pdf_runtime'))
import pymupdf as fitz
d=fitz.open(P/'entry-spaces.pdf');m=json.loads((P/'manifest.json').read_text());folder=P/'olin-library'/'public-reference';folder.mkdir(parents=True,exist_ok=True)
for n,page in enumerate(d):
 text=page.get_text()
 if 'Olin Library West Entrance' not in text:continue
 file=folder/'olin-west-entrance-source-page.png';page.get_pixmap(matrix=fitz.Matrix(2,2)).save(file)
 m['images'].append(dict(filename=str(file.relative_to(P)),building='olin-library',side='west entrance',sourceUrl='https://fcs.cornell.edu/sites/default/files/2019-12/Entry%20Spaces%20Standards.pdf',sourcePage=n+1,imageDate='unknown; PDF published by December 2019',credit='Cornell University Facilities and Campus Services; photographer unknown',licence='Not stated; public reference only, no reuse permission',description='Olin Library West Entrance, full source page including caption and design standards context'))
 print('Found page',n+1,'images',len(page.get_images()),flush=True)
 images=page.get_images(full=True)
 if images:
  best=max(images,key=lambda x:x[2]*x[3]);im=d.extract_image(best[0]);file=folder/('olin-west-entrance-photo.'+im['ext']);file.write_bytes(im['image']);m['images'].append(dict(m['images'][-1],filename=str(file.relative_to(P)),description='Embedded Olin Library West Entrance photo extracted unchanged; see companion source page for context',size=[im['width'],im['height']]))
(P/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
