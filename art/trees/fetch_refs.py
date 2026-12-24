"""Reference photographs of each species from Wikimedia Commons, for looking at and measuring colour only. They do not ship."""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
OUT = os.path.expanduser('~/scratch/trees/refs'); os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'reference-fetch/1.0'}
Q = {
 'sugar-maple': ['Acer saccharum tree autumn', 'Acer saccharum habit', 'sugar maple tree winter bare', 'Acer saccharum bark'],
 'red-maple': ['Acer rubrum tree autumn', 'Acer rubrum habit tree', 'Acer rubrum bark'],
 'norway-maple': ['Acer platanoides tree habit', 'Acer platanoides autumn tree', 'Acer platanoides bark'],
 'red-oak': ['Quercus rubra tree habit', 'Quercus rubra autumn tree', 'Quercus rubra bark', 'Quercus rubra winter tree'],
 'pin-oak': ['Quercus palustris tree habit', 'Quercus palustris autumn', 'Quercus palustris winter tree'],
 'american-elm': ['Ulmus americana tree habit', 'American elm vase shape tree', 'Ulmus americana winter', 'Ulmus americana bark'],
 'honeylocust': ['Gleditsia triacanthos inermis tree', 'Gleditsia triacanthos autumn tree', 'Gleditsia triacanthos winter'],
 'london-plane': ['Platanus acerifolia tree', 'Platanus x hispanica tree habit', 'Platanus acerifolia bark', 'Platanus winter tree'],
 'linden': ['Tilia cordata tree habit', 'Tilia tree autumn', 'Tilia cordata winter tree'],
 'ginkgo': ['Ginkgo biloba tree autumn', 'Ginkgo biloba tree habit', 'Ginkgo biloba winter tree'],
 'paper-birch': ['Betula papyrifera tree', 'Betula papyrifera autumn', 'Betula papyrifera bark'],
 'cherry': ['Prunus yedoensis tree blossom', 'Prunus serrulata Kanzan tree', 'cherry tree winter bare Prunus', 'Prunus serrulata autumn'],
 'crabapple': ['Malus floribunda tree blossom', 'crabapple tree blossom', 'Malus tree habit'],
 'magnolia': ['Magnolia soulangeana tree blossom', 'Magnolia soulangeana tree'],
 'white-pine': ['Pinus strobus tree habit', 'Pinus strobus old tree', 'Pinus strobus bark'],
 'norway-spruce': ['Picea abies tree habit', 'Picea abies solitary tree', 'Picea abies bark'],
 'hemlock': ['Tsuga canadensis tree habit', 'Tsuga canadensis foliage', 'Tsuga canadensis bark'],
 'austrian-pine': ['Pinus nigra tree habit', 'Pinus nigra solitary tree', 'Pinus nigra bark'],
 'yew': ['Taxus media hedge shrub', 'Taxus cuspidata shrub'],
 'boxwood': ['Buxus sempervirens hedge', 'boxwood hedge'],
 'rhododendron': ['Rhododendron catawbiense shrub flowering', 'Rhododendron shrub garden'],
 'forsythia': ['Forsythia intermedia shrub blossom', 'Forsythia shrub'],
 'burning-bush': ['Euonymus alatus autumn shrub', 'Euonymus alatus'],
}
def get(url, raw=False):
    err = None
    for k in range(6):
        time.sleep(1.2)                       # one polite request at a time
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                b = r.read(); return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            err = e; time.sleep(float(e.headers.get('Retry-After') or 15 * (k + 1)))
        except Exception as e:
            err = e; time.sleep(3 * (k + 1))
    print('fail', url[:120], err, flush=True); return None
meta = {}
def one(sp, q, n=5):
    api = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', generator='search',
        gsrsearch=q + ' filetype:bitmap', gsrnamespace=6, gsrlimit=n, prop='imageinfo', iiprop='url|extmetadata|size', iiurlwidth=960))
    j = get(api)
    if not j or 'query' not in j: print('none', sp, q); return
    for p in sorted(j['query']['pages'].values(), key=lambda p: p.get('index', 0)):
        ii = p['imageinfo'][0]; u = ii.get('thumburl') or ii['url']
        if not re.search(r'\.(jpe?g|png)', u, re.I): continue
        slug = re.sub(r'[^a-z0-9]+', '-', q.lower()).strip('-')
        f = f"{OUT}/{sp}__{slug}__{p.get('index',0)}.jpg"
        if not os.path.exists(f):
            b = get(u, True)
            if b: open(f, 'wb').write(b)
        meta[os.path.basename(f)] = dict(title=p['title'], page=ii.get('descriptionurl'), lic=ii.get('extmetadata', {}).get('LicenseShortName', {}).get('value'))
with ThreadPoolExecutor(1) as ex:
    list(ex.map(lambda a: one(*a), [(s, q) for s, qs in Q.items() for q in qs]))
json.dump(meta, open(f'{OUT}/index.json', 'w'), indent=1)
print(len(meta), 'photos')
