"""Printed things of sites-b in one picture: labels, notices, signs, maps, posters. All drawn here (no Cornell seal or logo).
RECTS[name] = (u0, v0, u1, v1) for g.prints / s.prints; ATLAS = its file under gen/sites. Run once on the forge after a change:  $GEO art/sites/lib_b_prints.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); ATLAS = 'print-b.png'; N = 2048
# name -> x, y, w, h in pixels of the 2048 square
BOX = dict(recycle=(8, 8, 600, 56), winter=(8, 80, 360, 300), nobikes=(384, 80, 240, 300), permit=(640, 80, 240, 360), visitor=(896, 80, 240, 360), stop=(1152, 80, 380, 380), oneway=(1548, 80, 420, 140), pedx=(1548, 240, 300, 300), busstop=(8, 400, 260, 420), speed=(284, 400, 240, 300), accessible=(540, 456, 200, 320), noentry=(760, 456, 300, 300), poster1=(1080, 480, 220, 300), poster2=(1316, 480, 220, 300), poster3=(1552, 560, 220, 300), poster4=(1788, 560, 220, 300),
           map=(8, 840, 900, 640), sandwich=(924, 800, 360, 560), klarman=(1300, 880, 700, 90), street_east=(1300, 990, 560, 100), street_campus=(1300, 1100, 560, 100), street_college=(1300, 1210, 560, 100), street_dryden=(1300, 1320, 560, 100), meter=(924, 1376, 160, 240), timetable=(1100, 1440, 240, 340), plaque=(1360, 1440, 340, 220))
RECTS = {k: (x / N, y / N, (x + w) / N, (y + h) / N) for k, (x, y, w, h) in BOX.items()}


def draw():
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    F = os.path.join(ROOT, 'art/kit/fonts'); fonts = sorted(os.listdir(F)); pick = lambda *k: next(os.path.join(F, f) for q in k for f in fonts if q.lower() in f.lower() and f.lower().endswith(('.ttf', '.otf'))); SANS = pick('franklin', 'jost'); SERIF = pick('garamond', 'cinzel')
    im = Image.new('RGB', (N, N), '#d8d8d4'); d = ImageDraw.Draw(im); r = np.random.default_rng(3)
    def font(p, s, w=600):
        f = ImageFont.truetype(p, s)
        try: f.set_variation_by_axes([w] + [a['default'] for a in f.get_variation_axes()[1:]])
        except Exception: pass
        return f
    def fit(txt, w, h, p=SANS, wt=700):
        s = int(h)
        while s > 6 and d.textbbox((0, 0), txt, font=font(p, s, wt))[2] > w: s -= 1
        return font(p, s, wt)
    def text(b, y, h, txt, col, wt=700, p=SANS, pad=.08, align='c'):
        x0, y0, w, H = BOX[b]; f = fit(txt, w * (1 - 2 * pad), h, p, wt); q = d.textbbox((0, 0), txt, font=f); X = x0 + (w - q[2]) / 2 if align == 'c' else x0 + w * pad; d.text((X, y0 + y - q[1]), txt, font=f, fill=col); return q[3] - q[1]
    def plate(b, bg, rim=None, wd=5, rad=18): x, y, w, h = BOX[b]; d.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), fill=bg); d.rounded_rectangle((x + 6, y + 6, x + w - 7, y + h - 7), rad, outline=rim, width=wd) if rim else None
    plate('recycle', '#4a3226'); text('recycle', 4, 26, 'PLEASE RECYCLE CANS, BOTTLES', '#e9e4da', 700, pad=.02); text('recycle', 31, 20, 'AND GLASS HERE. RINSE THEM FIRST.', '#d9d2c5', 500, pad=.05)
    plate('winter', '#f0efe9', '#1d1d1b'); [text('winter', y, h, t, '#1d1d1b', 800) for y, h, t in ((30, 54, 'WARNING'), (106, 34, 'NO WINTER'), (148, 34, 'MAINTENANCE'), (206, 28, 'USE AT'), (242, 28, 'OWN RISK'))]
    plate('nobikes', '#f0efe9', '#1d1d1b'); x, y, w, h = BOX['nobikes']; d.ellipse((x + 40, y + 36, x + 200, y + 196), outline='#b5231c', width=16); [d.ellipse((x + a, y + 108, x + a + 48, y + 156), outline='#1d1d1b', width=5) for a in (68, 124)]; d.line([(x + 92, y + 132), (x + 118, y + 90), (x + 148, y + 132), (x + 110, y + 132), (x + 92, y + 132)], fill='#1d1d1b', width=5); d.line([(x + 64, y + 60), (x + 176, y + 172)], fill='#b5231c', width=16); text('nobikes', 214, 28, 'WALK YOUR', '#1d1d1b', 800); text('nobikes', 248, 28, 'BICYCLE', '#1d1d1b', 800)
    plate('permit', '#f2f1ec', '#1f5c3a'); [text('permit', y, h, t, c, 800) for y, h, t, c in ((26, 44, 'PERMIT', '#1f5c3a'), (76, 40, 'PARKING', '#1f5c3a'), (128, 36, 'ONLY', '#1f5c3a'), (190, 26, 'MON - FRI', '#1f5c3a'), (222, 26, '7:30 AM', '#1f5c3a'), (252, 26, 'TO 5 PM', '#1f5c3a'), (306, 22, 'TOW AWAY ZONE', '#b5231c'))]
    plate('visitor', '#f2f1ec', '#b5231c'); [text('visitor', y, h, t, '#b5231c', 800) for y, h, t in ((30, 54, 'NO'), (92, 38, 'PARKING'), (140, 34, 'ANY TIME'), (214, 24, 'EXCEPT'), (244, 24, 'DELIVERIES'), (276, 24, '15 MINUTES'))]
    x, y, w, h = BOX['stop']; d.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), fill='#c8c8c4'); k = w * .2929; o = [(x + k, y), (x + w - k, y), (x + w, y + k), (x + w, y + h - k), (x + w - k, y + h), (x + k, y + h), (x, y + h - k), (x, y + k)]; d.polygon(o, fill='#f2f1ec'); c = (x + w / 2, y + h / 2); d.polygon([(c[0] + (a - c[0]) * .955, c[1] + (b - c[1]) * .955) for a, b in o], fill='#a81e1b'); text('stop', 128, 124, 'STOP', '#f4f3ee', 800, pad=.09)
    plate('oneway', '#17181a', '#f2f1ec', 4, 8); d.polygon([(1570, 150), (1860, 150), (1860, 122), (1945, 152), (1860, 182), (1860, 156)], fill='#f2f1ec'); d.rectangle((1570, 118, 1860, 184), fill='#f2f1ec'); text('oneway', 46, 50, 'ONE WAY', '#17181a', 800, pad=.16)
    x, y, w, h = BOX['pedx']; d.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), fill='#b7c21c'); c = (x + w / 2, y + h / 2); d.polygon([(c[0], y + 14), (x + w - 14, c[1]), (c[0], y + h - 14), (x + 14, c[1])], outline='#17181a', width=6); d.ellipse((c[0] - 8, c[1] - 72, c[0] + 18, c[1] - 46), fill='#17181a'); d.line([(c[0], c[1] - 42), (c[0] - 6, c[1] + 14), (c[0] - 34, c[1] + 62)], fill='#17181a', width=15); d.line([(c[0] - 4, c[1] + 10), (c[0] + 28, c[1] + 62)], fill='#17181a', width=15); d.line([(c[0], c[1] - 36), (c[0] + 34, c[1] - 6)], fill='#17181a', width=10); d.line([(c[0], c[1] - 36), (c[0] - 32, c[1] - 2)], fill='#17181a', width=10)
    plate('busstop', '#1b4f8b', '#f2f1ec'); text('busstop', 30, 60, 'BUS STOP', '#f2f1ec', 800); x, y, w, h = BOX['busstop']; d.rounded_rectangle((x + 60, y + 104, x + 200, y + 214), 14, fill='#f2f1ec'); d.rectangle((x + 74, y + 118, x + 186, y + 166), fill='#1b4f8b'); [d.ellipse((x + a, y + 200, x + a + 30, y + 230), fill='#f2f1ec', outline='#1b4f8b', width=4) for a in (78, 152)]; [text('busstop', q, 34, t, '#f2f1ec', 700) for q, t in ((254, '10   30'), (298, '81   82'), (342, '90   92'))]
    plate('speed', '#f2f1ec', '#17181a'); [text('speed', a, b, t, '#17181a', 800) for a, b, t in ((28, 38, 'SPEED'), (72, 38, 'LIMIT'))]; text('speed', 128, 140, '15', '#17181a', 800, pad=.16)
    plate('accessible', '#1b5aa6', '#f2f1ec'); x, y, w, h = BOX['accessible']; d.ellipse((x + 86, y + 34, x + 112, y + 60), fill='#f2f1ec'); d.line([(x + 98, y + 66), (x + 98, y + 126), (x + 142, y + 126), (x + 158, y + 176)], fill='#f2f1ec', width=12); d.line([(x + 98, y + 90), (x + 136, y + 90)], fill='#f2f1ec', width=10); d.arc((x + 52, y + 88, x + 146, y + 182), 60, 270, fill='#f2f1ec', width=11); text('accessible', 216, 30, 'RESERVED', '#f2f1ec', 800); text('accessible', 252, 30, 'PARKING', '#f2f1ec', 800)
    x, y, w, h = BOX['noentry']; d.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), fill='#f2f1ec'); d.ellipse((x + 10, y + 10, x + w - 10, y + h - 10), fill='#a81e1b'); d.rectangle((x + 50, y + 124, x + w - 50, y + 176), fill='#f2f1ec'); text('noentry', 60, 40, 'DO NOT', '#f2f1ec', 800, pad=.2); text('noentry', 206, 40, 'ENTER', '#f2f1ec', 800, pad=.24)
    P = [('#e7dfc8', '#1f3b57', 'FALL', 'CONCERT', 'Bailey Hall, 8 pm'), ('#c9512d', '#f3ead6', 'POETRY', 'READING', 'Tuesday 4:30'), ('#22443a', '#eadfb9', 'OUTING', 'CLUB', 'Meet at the bridge'), ('#efeee8', '#7a1f1b', 'STUDY', 'GROUP', 'Room 132, evenings')]
    for i, (bg, fg, a, b, c) in enumerate(P):
        n = f'poster{i + 1}'; plate(n, bg); x, y, w, h = BOX[n]; [d.ellipse((x + a_, y + b_, x + a_ + c_, y + b_ + c_), outline=fg, width=3) for a_, b_, c_ in zip(r.uniform(10, w - 100, 3), r.uniform(110, h - 130, 3), r.uniform(50, 90, 3))]; text(n, 18, 46, a, fg, 800); text(n, 66, 40, b, fg, 700); text(n, h - 36, 20, c, fg, 500)
    # map: lawns, walks, roofs in the colours of a printed campus map
    x, y, w, h = BOX['map']; d.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), fill='#e4e8d3'); d.rectangle((x, y, x + w, y + 66), fill='#7a1f1b'); text('map', 14, 38, 'CAMPUS MAP      YOU ARE HERE', '#f2efe6', 700, pad=.03)
    for a in ((60, 200, 860, 230), (60, 480, 860, 506), (180, 90, 206, 620), (560, 90, 590, 620), (60, 340, 860, 352)): d.rectangle((x + a[0], y + a[1], x + a[2], y + a[3]), fill='#fbfaf4')
    for _ in range(46): a, b = r.uniform(20, w - 110), r.uniform(80, h - 80); c, e = r.uniform(24, 90), r.uniform(20, 56); d.rectangle((x + a, y + b, x + a + c, y + b + e), fill=['#b98b6b', '#c79c7c', '#a97b61'][int(r.integers(3))], outline='#7d5a45')
    for _ in range(130): a, b = r.uniform(10, w - 20), r.uniform(74, h - 14); d.ellipse((x + a, y + b, x + a + 11, y + b + 11), fill='#8fae76')
    d.ellipse((x + 420, y + 300, x + 448, y + 328), fill='#b5231c', outline='#ffffff', width=4)
    plate('sandwich', '#f0ebdd', '#3b2a1e', 7, 4); [text('sandwich', a, b, t, c, wt) for a, b, t, c, wt in ((44, 74, 'CAFE', '#7a1f1b', 800), (134, 34, 'open 8 to 8', '#3b2a1e', 600), (214, 32, 'soup of the day', '#3b2a1e', 500), (256, 44, 'TOMATO', '#3b2a1e', 800), (340, 32, 'hot cider', '#3b2a1e', 500), (380, 44, '$2.75', '#7a1f1b', 800))]; d.ellipse((1040, 1250, 1170, 1290), outline='#3b2a1e', width=5)
    d.rectangle((1297, 877, 2003, 973), fill='#2c2b29'); text('klarman', 20, 52, 'KLARMAN HALL', '#e9e6df', 600, pad=.06)
    for n, a in (('street_east', 'EAST AVE'), ('street_campus', 'CAMPUS RD'), ('street_college', 'COLLEGE AVE'), ('street_dryden', 'DRYDEN RD')): plate(n, '#1d5b3c', '#f2f1ec', 4, 10); text(n, 24, 56, a, '#f2f1ec', 700, pad=.07)
    plate('meter', '#30343a'); x, y, w, h = BOX['meter']; d.rectangle((x + 24, y + 30, x + w - 24, y + 96), fill='#9aa890'); text('meter', 44, 36, '0:40', '#20251d', 700, pad=.22); [d.rectangle((x + 34, y + 120 + 26 * i, x + w - 34, y + 136 + 26 * i), fill='#c9cdd0') for i in range(3)]
    plate('timetable', '#f1f0ea', '#1b4f8b', 4, 6); text('timetable', 18, 30, 'DEPARTURES', '#1b4f8b', 800); x, y, w, h = BOX['timetable']; [d.text((x + 26 + 52 * c, y + 64 + 21 * q), f'{7 + q:02d}{(7 * c + 11 * q) % 60:02d}', font=font(SANS, 15, 500), fill='#33363a') for q in range(12) for c in range(4)]
    plate('plaque', '#5b4a35', '#a08a63', 4, 6); [text('plaque', a, b, t, '#d8c79c', 600, SERIF) for a, b, t in ((34, 38, 'GIVEN BY'), (84, 34, 'HER FRIENDS'), (138, 24, 'WITH LOVE AND THANKS'))]
    o = os.path.join(ROOT, 'web/public/gen/sites'); os.makedirs(o, exist_ok=True); im.save(f'{o}/{ATLAS}', optimize=True); print(f'{o}/{ATLAS}', os.path.getsize(f'{o}/{ATLAS}') // 1024, 'KB', os.path.basename(SANS), os.path.basename(SERIF))


if __name__ == '__main__': draw()
