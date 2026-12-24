#!/usr/bin/env python3
"""cards.txt + data/refs/index.json + sources.json + heights.json + views.json -> web/public/data/places.json

  python3 geo/places/build.py            build, print what is missing or wrong
  python3 geo/places/build.py --final    the same, but fails while any card still has a check line

heights.json and views.json are made on the forge by survey.py (ground, roof heights, where to stand)."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent
KINDS = 'building residence statue bridge falls gorge lake quad garden gate viewpoint tradition vanished'.split()
AREAS = 'arts-quad central engineering athletics ag west north gorges collegetown gardens valley'.split()
# Words that sell instead of tell. A card that needs one of these has nothing to say yet.
BANNED = r"\b(iconic|stunning|breathtaking|picturesque|nestled|vibrant|boasts?|beloved|storied|renowned|world-class|state-of-the-art|must-see|hidden gem|unique|legendary|majestic|magnificent|charming|quaint|testament|landmark|rich history|heart of campus|bustling|spectacular|awe-inspiring|unparalleled|seamless\w*|cutting-edge|hub|showcases?|serves as|features)\b"

def cards(path=HERE / 'cards.txt'):
    out = []
    for block in re.split(r'\n\s*\n', path.read_text()):
        L = [l for l in block.split('\n') if l.strip() and not l.startswith('#')]
        if not L: continue
        head = [x.strip() for x in L[0].split('|')]
        assert len(head) == 5, L[0]
        c = dict(slug=head[0], name=head[1], kind=head[2], area=head[3], rank=int(head[4]), aka=[], check=[])
        for l in L[1:]:
            k, v = l.split(':', 1); v = v.strip()
            assert k in ('aka', 'at', 'osm', 'year', 'by', 'text', 'src', 'check', 'view', 'top'), (head[0], l)
            if k == 'aka': c['aka'] = [x.strip() for x in v.split(';') if x.strip()]
            elif k == 'check': c['check'].append(v)
            else: assert k not in c, (head[0], k); c[k] = v
        out.append(c)
    return out

def load(name, default):
    p = HERE / name; return json.loads(p.read_text()) if p.exists() else default

def build(final=False):
    C = cards(); I = {b['slug']: b for b in json.loads((ROOT / 'data/refs/index.json').read_text())}
    S, H, V = load('sources.json', {}), load('heights.json', {}), load('views.json', {})
    bad, places, used = [], [], set()
    slugs = [c['slug'] for c in C]
    bad += [f'{s}: twice' for s in {x for x in slugs if slugs.count(x) > 1}] + [f'{s}: building without a card' for s in I if s not in slugs]
    for c in C:
        s, b = c['slug'], I.get(c['slug'])
        say = lambda m: bad.append(f'{s}: {m}')
        if c['kind'] not in KINDS: say('kind ' + c['kind'])
        if c['area'] not in AREAS: say('area ' + c['area'])
        if b and 'at' not in c: e, n, z = b['origin']; osm = b['osm']
        elif 'at' in c: e, n = map(float, c['at'].split()); z = None; osm = c.get('osm', '').split()
        else: say('no position'); continue
        h = H.get(s, {})
        z = h.get('z', z); top = float(c['top']) if 'top' in c else h.get('top') or (z + (b or {}).get('top_above_ground', 0) if b and z is not None and b.get('top_above_ground') else None)
        if z is None: say('no height yet')
        year, built = [x.strip() for x in (c.get('year', '|')).split('|')]
        text = c.get('text', '')
        if not 40 <= len(text) <= 420: say(f'text has {len(text)} characters')
        for w in re.findall(BANNED, text, re.I): say(f'brochure word "{w}"')
        if ' - ' in text or '\u2014' in text or '!' in text: say('dash or exclamation mark')
        src = []
        for part in [x.strip() for x in c.get('src', '').split(';') if x.strip()]:
            k, _, what = part.partition(' ')
            if k not in S: say(f'unknown source {k}'); continue
            src.append(dict(title=S[k]['title'], url=S[k]['url'], **{'for': what})); used.add(k)
        if not src: say('no source')
        if c['check']: say('to confirm: ' + '; '.join(c['check']))
        v = V.get(s)
        p = dict(slug=s, name=c['name'], aka=c['aka'], kind=c['kind'], area=c['area'], rank=c['rank'], e=round(e, 1), n=round(n, 1), z=None if z is None else round(z, 1), top=None if top is None else round(top, 1),
                 year=year or None, built=int(built) if built else None, architect=c.get('by'), text=text, view=v, osm=osm, sources=src)
        if c['check']: p['draft'] = True
        places.append(p)
    order = {a: i for i, a in enumerate(AREAS)}
    places.sort(key=lambda p: (order.get(p['area'], 99), p['rank'], p['name']))
    credit = 'Texts written for this project from the sources named with each place. Positions: OpenStreetMap contributors (ODbL) and the 2020 lidar survey of Tompkins County.'
    out = ROOT / 'web/public/data/places.json'; out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix('.tmp'); tmp.write_text(json.dumps(dict(version=1, credit=credit, places=places), ensure_ascii=False, separators=(',', ':'))); tmp.replace(out)
    return places, bad, [k for k in S if k not in used]

if __name__ == '__main__':
    P, bad, unused = build()
    todo = [b for b in bad if 'to confirm' in b]; rest = [b for b in bad if b not in todo]
    print(f'{len(P)} places, {sum(p["view"] is not None for p in P)} with a view, {sum(not p.get("draft") for p in P)} finished, {len({s["url"] for p in P for s in p["sources"]})} sources')
    for b in (todo if '-v' in sys.argv else []) + rest: print('  ', b)
    if '--final' in sys.argv and bad: sys.exit(f'{len(bad)} open points')
