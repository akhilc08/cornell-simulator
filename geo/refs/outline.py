"""Building outline from lidar: planar roof points -> closed mask -> edges squared to the building's own axes. OSM outlines here were traced from leaning aerials and can be metres off."""
import math, numpy as np, shapely, shapely.geometry as sg, shapely.affinity as sa, cv2
from scipy import ndimage as ndi
C = 0.2
def disk(r): k = int(round(r / C)); y, x = np.ogrid[-k:k + 1, -k:k + 1]; return (x * x + y * y <= k * k + 1).astype("u1")
def square(pts, tol=14, simp=0.8, minedge=1.1):
    """pts: closed contour (n x 2) in the rotated frame. Returns squared polygon vertices."""
    ls = sg.LineString(np.r_[pts, pts[:1]]).simplify(0.05); P = np.array(sg.Polygon(ls).simplify(simp).exterior.coords)[:-1]
    if len(P) < 4: return P
    dense = np.array([ls.interpolate(t).coords[0] for t in np.arange(0, ls.length, 0.15)]); E = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; v = b - a; l = np.hypot(*v); ang = math.degrees(math.atan2(v[1], v[0])) % 180
        tl = tol + (12 if l < 3.5 else 6 if l < 7 else 0); k = "H" if min(ang, 180 - ang) < tl else "V" if abs(ang - 90) < tl else "O"
        if k != "O" and l > 0.5:
            t = (dense - a) @ (v / l); s = np.abs((dense - a) @ np.array([-v[1], v[0]]) / l); m = (t > 0.15 * l) & (t < 0.85 * l) & (s < simp + 0.2); q = dense[m] if m.sum() > 2 else np.array([a, b]); o = float(np.median(q[:, 1 if k == "H" else 0]))
        else: o = float((a + b)[1 if k == "H" else 0] / 2)
        E.append([k, o, l, a, b])
    # merge runs of the same kind that nearly line up, drop slivers
    ch = True
    while ch and len(E) > 4:
        ch = False
        for i in range(len(E)):
            j = (i + 1) % len(E); A, B = E[i], E[j]
            if A[0] == B[0] != "O" and abs(A[1] - B[1]) < 0.6: w = A[2] + B[2]; E[i] = [A[0], (A[1] * A[2] + B[1] * B[2]) / w, w, A[3], B[4]]; del E[j]; ch = True; break
            if B[2] < minedge and len(E) > 5:
                k = (j + 1) % len(E); Q = E[k]
                if A[0] == Q[0] != "O" and abs(A[1] - Q[1]) < 0.75: w = A[2] + Q[2]; E[i] = [A[0], (A[1] * A[2] + Q[1] * Q[2]) / w, w, A[3], Q[4]]; [E.pop(z) for z in sorted((j, k), reverse=True)]; ch = True; break
    V = []
    for i in range(len(E)):
        A, B = E[i], E[(i + 1) % len(E)]; p = A[4]
        if A[0] == "H" and B[0] == "V": V.append((B[1], A[1]))
        elif A[0] == "V" and B[0] == "H": V.append((A[1], B[1]))
        elif A[0] == B[0] == "H": V += [(p[0], A[1]), (p[0], B[1])]
        elif A[0] == B[0] == "V": V += [(A[1], p[1]), (B[1], p[1])]
        elif A[0] == "H": V.append((p[0], A[1]))
        elif A[0] == "V": V.append((A[1], p[1]))
        elif B[0] == "H": V.append((p[0], B[1]))
        elif B[0] == "V": V.append((B[1], p[1]))
        else: V.append(tuple(p))
    return np.array(V)
def outline(xy, th, extra=(), close=0.8, grow=0.08, minarea=12, hole=10, plan=None, low=None):
    """xy: planar roof points. th: axis in degrees. extra: polygons to force in (towers). Returns a shapely polygon in campus metres, or None."""
    a = math.radians(-th); Rm = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); q = xy @ Rm.T; pq = [np.array(g.exterior.coords) @ Rm.T for g in shapely.get_parts(plan)] if plan is not None else []; allq = np.concatenate([q, *pq]); o = allq.min(0) - 3; W, H = np.ceil((allq.max(0) + 3 - o) / C).astype(int)
    m = np.zeros((H, W), "u1"); i = ((q - o) / C).astype(int); m[i[:, 1], i[:, 0]] = 1
    m = cv2.erode(cv2.dilate(m, disk(close)), disk(close))
    lowm = np.zeros((H, W), bool); D_ = None
    if low is not None and len(low): j = ((low @ Rm.T - o) / C).astype(int); k = (j[:, 0] >= 0) & (j[:, 1] >= 0) & (j[:, 0] < W) & (j[:, 1] < H); lowm[j[k, 1], j[k, 0]] = True
    if pq and lowm.any():
        # silent cells inside the mapped footprint (dark or glossy roofs return few points) count as building unless the laser reached the ground there
        u = np.zeros((H, W), "u1"); [cv2.fillPoly(u, [((p - o) / C).astype(np.int32)], 1) for p in pq]; near = ndi.distance_transform_edt(m == 0) * C < 6; m |= ((u > 0) & near & (ndi.distance_transform_edt(~lowm) * C > 1.25)).astype("u1"); m = cv2.erode(cv2.dilate(m, disk(0.6)), disk(0.6))
    for e in extra:
        p = ((np.array(e.exterior.coords) @ Rm.T - o) / C).astype(np.int32); cv2.fillPoly(m, [p], 1)
    m = cv2.dilate(cv2.erode(m, disk(0.8)), disk(0.8)); inv, n = ndi.label(m == 0); s = ndi.sum(m == 0, inv, range(1, n + 1)) * C * C
    for k, v in enumerate(s): 
        z = inv == k + 1
        if v < hole or (v < 400 and lowm[z].sum() < 0.35 * v and not z[0, 0]): m[z] = 1
    cs, hr = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out, holes = [], []
    for c, h in zip(cs, hr[0] if hr is not None else []):
        c = c[:, 0].astype(float)
        if len(c) < 12: continue
        g = sg.Polygon(c * C + o + C / 2)
        if not g.is_valid: g = g.buffer(0)
        if g.is_empty or g.area < (minarea if h[3] < 0 else hole): continue
        P = square(np.array(max(shapely.get_parts(g), key=lambda t: t.area).exterior.coords)[:-1])
        if len(P) < 4: continue
        z = sg.Polygon(P).buffer(0); (out if h[3] < 0 else holes).append(z)
    if not out: return None
    G = shapely.unary_union(out).difference(shapely.unary_union(holes)) if holes else shapely.unary_union(out)
    return sa.rotate(G.buffer(grow + C / 2, join_style="mitre"), th, origin=(0, 0))
