"""Remove only this capture job's rejected outputs; retain source metadata."""
import json
from pathlib import Path
p=Path('data/refs/_quad/streetview')
m=json.loads((p/'details-manifest.json').read_text())
reject={'detail-morrill-vertical-0.jpg':'duplicate of McGraw entrance view; initial target label wrong', 'detail-morrill-vertical-20.jpg':'duplicate of McGraw roofline view; initial target label wrong', 'detail-goldwin-vertical-0.jpg':'foreground lawn dominates', 'detail-goldwin-vertical-20.jpg':'branches obscure architectural detail', 'detail-sibley-vertical-20.jpg':'sky and tree dominate'}
m['rejectedViews']=[dict(v,reason=reject[v['file']]) for v in m['views'] if v['file'] in reject]
m['views']=[dict(v,visuallyVerified=True) for v in m['views'] if v['file'] not in reject]
for v in m['rejectedViews']:(p/v['file']).unlink(missing_ok=True)
discovery=json.loads((p/'discovery-manifest.json').read_text())
for v in discovery['views']:(p/v['file']).unlink(missing_ok=True)
for f in ['contact-progress.jpg','details-manifest.json.jpg']:(p/f).unlink(missing_ok=True)
(p/'details-manifest.json').write_text(json.dumps(m,indent=2)+'\n')
jobs=json.loads((p/'detail-jobs.json').read_text())
(p/'detail-jobs.json').write_text(json.dumps([j for j in jobs if j['name']+'.jpg' not in reject],indent=2)+'\n')
print(len(m['views']),'retained additions')
