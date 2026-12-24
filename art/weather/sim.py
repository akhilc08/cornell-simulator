"""Rain, run-off, splash, soot, sun and wear on a building, traced on the GPU with Warp. Everything is per texel of the atlas; z is up, metres."""
import math
import numpy as np
import warp as wp

wp.config.quiet = True; wp.config.enable_backward = False; wp.init(); DEV = 'cuda:0' if wp.is_cuda_available() else 'cpu'
EPS = 1.5e-3


@wp.struct
class World:
    near: wp.uint64            # the building, its glass and the ground under it
    far: wp.uint64             # what stands around it
    nop: int                   # faces below this number carry texels
    nbl: int                   # faces below this number belong to the building, the rest is ground
    uv: wp.array(dtype=wp.vec2)       # per face corner, in texels
    mat: wp.array(dtype=int)          # per face
    W: int
    H: int


@wp.func
def onb(n: wp.vec3) -> wp.mat33:
    a = wp.vec3(0.0, 0.0, 1.0)
    if wp.abs(n[2]) > 0.9: a = wp.vec3(1.0, 0.0, 0.0)
    t = wp.normalize(wp.cross(a, n)); return wp.matrix_from_cols(t, wp.cross(n, t), n)


@wp.func
def texel(S: World, f: int, u: float, v: float) -> int:
    q = S.uv[3 * f] * u + S.uv[3 * f + 1] * v + S.uv[3 * f + 2] * (1.0 - u - v)
    return wp.clamp(int(q[1]), 0, S.H - 1) * S.W + wp.clamp(int(q[0]), 0, S.W - 1)


@wp.func
def clear(S: World, o: wp.vec3, d: wp.vec3, reach: float) -> float:
    if wp.mesh_query_ray_anyhit(S.near, o, d, reach): return 0.0
    if wp.mesh_query_ray_anyhit(S.far, o, d, 220.0): return 0.0
    return 1.0


@wp.kernel
def shelter(S: World, P: wp.array(dtype=wp.vec3), N: wp.array(dtype=wp.vec3), rays: int, out: wp.array(dtype=wp.vec4), buried: wp.array(dtype=float)):
    """x: fine occlusion (short rays count most), y: share of open sky and ground within 7 m, z: sky seen, w: how close a sharp outer edge is. buried: share of rays that stop within 6 cm."""
    i = wp.tid(); r = wp.rand_init(11, i); n = N[i]; bur = float(0.0); B = onb(n); o = P[i] + n * EPS; near = float(0.0); wide = float(0.0); sky = float(0.0); r0 = wp.randf(r); r1 = wp.randf(r)
    for k in range(rays):
        u = (float(k) + r0) / float(rays); a = 6.2831853 * (float(k) * 0.61803399 + r1); q = wp.sqrt(u); d = B * wp.vec3(q * wp.cos(a), q * wp.sin(a), wp.sqrt(wp.max(0.0, 1.0 - u))); h = wp.mesh_query_ray(S.near, o, d, 60.0); t = 99.0
        if h.result:
            t = h.t
            if h.face >= S.nbl: t = wp.max(t, 2.5)      # the ground itself is not a wall
        if t < 0.06: bur += 1.0
        if t < 1.5: near += (1.0 - t / 1.5) * (1.0 - t / 1.5)
        wide += wp.min(1.0, t / 7.0)
        if t > 98.0 and d[2] > 0.0:
            if not wp.mesh_query_ray_anyhit(S.far, o, d, 200.0): sky += 1.0
    e = float(0.0)
    for k in range(20):          # rays into the solid: where they come out soon, the corner is near
        a = 6.2831853 * (float(k) + r1) / 20.0; c = 0.25 + 0.55 * wp.randf(r); d = B * wp.vec3(wp.sqrt(1.0 - c * c) * wp.cos(a), wp.sqrt(1.0 - c * c) * wp.sin(a), -c); h = wp.mesh_query_ray(S.near, P[i] - n * 0.002, d, 0.07)
        if h.result:
            if wp.dot(h.normal, n) < 0.8: e += 1.0 - h.t / 0.07
    m = 1.0 / float(rays); buried[i] = bur * m; out[i] = wp.vec4(1.0 - near * m, wide * m, sky * m, e / 20.0)


@wp.kernel
def beams(S: World, P: wp.array(dtype=wp.vec3), N: wp.array(dtype=wp.vec3), D: wp.array(dtype=wp.vec4), step: int, out: wp.array(dtype=wp.vec2)):
    """Sum of weight times cosine over directions. x: over those that reach the place, y: over all, as if it stood alone. D: unit vector towards the source, weight. Every step-th direction, another set for each neighbour."""
    i = wp.tid(); n = N[i]; o = P[i] + n * EPS; s = float(0.0); a = float(0.0)
    for k in range(i % step, D.shape[0], step):
        d = wp.vec3(D[k][0], D[k][1], D[k][2]); c = wp.dot(n, d) * D[k][3]
        if c > 0.0: a += c; s += c * clear(S, o, d, 120.0)
    out[i] = wp.vec2(s, a) * float(step)


@wp.kernel
def edges(S: World, P: wp.array(dtype=wp.vec3), N: wp.array(dtype=wp.vec3), out: wp.array(dtype=float)):
    """Wind speeds up round the corners and the top of a building and drives the rain in there: how easily air gets past the wall from here."""
    i = wp.tid(); r = wp.rand_init(5, i); n = N[i]; B = onb(n); o = P[i] + n * 1.3; s = float(0.0)
    if wp.mesh_query_ray_anyhit(S.near, P[i] + n * EPS, n, 1.3): out[i] = 0.0; return
    for k in range(24):
        a = 6.2831853 * (float(k) + wp.randf(r)) / 24.0; b = 0.12 + 0.62 * wp.randf(r); d = B * wp.vec3(wp.cos(b) * wp.cos(a), wp.cos(b) * wp.sin(a), -wp.sin(b)); h = wp.mesh_query_ray(S.near, o, d, 14.0)
        if not h.result: s += 1.0
    out[i] = s / 24.0


@wp.func
def grain(s: wp.uint32, p: wp.vec3, f: float, fz: float) -> float: return wp.noise(s, wp.vec3(p[0] * f, p[1] * f, p[2] * fz))


@wp.kernel
def run(S: World, A: wp.array2d(dtype=float), P0: wp.array(dtype=wp.vec3), N0: wp.array(dtype=wp.vec3), F0: wp.array(dtype=int), M0: wp.array(dtype=float), dirt: wp.array(dtype=float), seed: int, ds: float,
        flow: wp.array(dtype=float), stain: wp.array(dtype=float), rust: wp.array(dtype=float), green: wp.array(dtype=float), splash: wp.array(dtype=float), dbg: wp.array(dtype=int)):
    """One parcel of water: down the surfaces, over or round their edges, through the air, onto the next ledge."""
    i = wp.tid(); r = wp.rand_init(seed, i); p = P0[i]; n = N0[i]; f = F0[i]; m = M0[i]; m0 = M0[i]; load = float(0.0); fe = float(0.0); cu = float(0.0); ns = wp.rand_init(77); nl = wp.rand_init(78)
    a = 6.2831853 * wp.randf(r); go = wp.vec3(wp.cos(a), wp.sin(a), 0.0); hang = float(0.0); bu = float(0.33); bv = float(0.33); roofed = int(0); h0 = 0.004; probe = 0.013; steps = int(0); first = int(1)
    while steps < 900:
        steps += 1
        if m < 0.004 * m0 or f >= S.nbl: break
        k = S.mat[f]; kind = int(A[k, 6] + 0.5)
        if kind == 2 and n[2] > 0.5 and first == 0: break                                # flat roofs drain inside
        if kind == 1 and n[2] > 0.15: roofed = 1
        elif roofed == 1:                                                                  # off the roof: the gutter takes it, except where it leaks
            roofed = 0; leak = wp.smoothstep(0.30, 0.42, wp.noise(nl, wp.vec3(p[0] * 0.33, p[1] * 0.33, 3.7)))
            if wp.randf(r) > 0.015 + 0.5 * leak: break
        # which way
        g = wp.vec3(0.0, 0.0, -1.0) + n * n[2]; s = wp.length(g); side = wp.cross(n, wp.vec3(0.0, 0.0, 1.0)); wob = wp.randf(r) - 0.5
        if s > 0.16:
            d = g / s
            if wp.length(side) > 0.05:                                                     # the film gathers in threads: down the valleys of a fixed grain
                side = wp.normalize(side); q = p + n * 0.3; lean = grain(ns, q + side * 0.02, 9.0, 0.9) - grain(ns, q - side * 0.02, 9.0, 0.9) + 0.6 * (grain(ns, q + side * 0.02, 23.0, 2.2) - grain(ns, q - side * 0.02, 23.0, 2.2)); d = wp.normalize(d + side * (wp.clamp(-1.1 * lean, -0.7, 0.7) + 0.25 * wob))
            go = go * 0.8 + wp.vec3(n[0], n[1], 0.0) * 0.2; hang = 0.0
        elif n[2] > 0.0:                                                                   # a level ledge: outwards, a little sideways
            t = go - n * wp.dot(go, n) + g * 5.0 + wp.vec3(wp.randf(r) - 0.5, wp.randf(r) - 0.5, 0.0) * 0.5; d = wp.normalize(t - n * wp.dot(t, n))
        else:                                                                              # clinging to an underside
            t = go - n * wp.dot(go, n); d = wp.normalize(t); hang -= ds
        # what it leaves and takes here
        if f < S.nop:
            j = texel(S, f, bu, bv); wp.atomic_add(flow, j, m * ds); w = m / m0; take = A[k, 2] * dirt[j] * ds * w * 1.6; load += take; drop = wp.min(load, load * ds * A[k, 3] * (0.55 + 0.9 * (1.0 - w))); load -= drop; wp.atomic_add(stain, j, drop * m0)
            fe += A[k, 4] * ds * w * 3.0; cu += A[k, 5] * ds * w * 1.2; q1 = fe * ds * 0.9 * A[k, 3]; q2 = cu * ds * 0.6 * A[k, 3]
            if A[k, 4] < 0.3: fe -= q1; wp.atomic_add(rust, j, q1 * m0)
            if A[k, 5] < 0.3: cu -= q2; wp.atomic_add(green, j, q2 * m0)
        m *= wp.exp(-A[k, 0] * ds); first = 0
        # one step on
        o = p + n * h0; h = wp.mesh_query_ray(S.near, o, d, ds); moved = int(0); nf = wp.vec3(0.0, 0.0, 1.0)
        if h.result:
            nf = h.normal
            if wp.dot(nf, d) > 0.0: nf = -nf
            if n[2] > 0.55 and wp.abs(nf[2]) < 0.4 and wp.randf(r) < 0.93: go = wp.normalize(go - nf * (2.0 * wp.dot(go, nf)) + nf * 0.6); continue   # a ledge ends at a wall: turn back
            if nf[2] > 0.5: go = wp.normalize(wp.vec3(n[0], n[1], 0.0) + go * 0.2 + wp.vec3(wp.randf(r) - 0.5, wp.randf(r) - 0.5, 0.0) * 0.7)
            p = o + d * h.t; n = nf; f = h.face; bu = h.u; bv = h.v; moved = 1
        else:
            b = o + d * ds; h = wp.mesh_query_ray(S.near, b, -n, h0 + probe)
            if h.result:
                nf = h.normal
                if wp.dot(nf, n) < 0.0: nf = -nf
                p = b - n * h.t; n = nf; f = h.face; bu = h.u; bv = h.v; moved = 1
                if n[2] < -0.45 and hang <= 0.0: moved = 2
            else:                                                                          # over an edge
                if n[2] > 0.5:                                                             # at the end of a ledge beside a wall it runs down that wall
                    x = wp.normalize(wp.cross(d, n))
                    for c in range(2):
                        if moved == 0:
                            y = x * (1.0 - 2.0 * float(c)); h = wp.mesh_query_ray(S.near, b - n * 0.02, y, 0.055)
                            if h.result:
                                nf = h.normal
                                if wp.dot(nf, y) > 0.0: nf = -nf
                                if wp.abs(nf[2]) < 0.4 and wp.randf(r) < 0.75: p = b - n * 0.02 + y * h.t; n = nf; f = h.face; bu = h.u; bv = h.v; go = wp.vec3(n[0], n[1], 0.0); moved = 1
                if moved == 0:
                    c0 = b - n * (h0 + probe); h = wp.mesh_query_ray(S.near, c0, -d, ds + 0.012)
                    if h.result:
                        nf = h.normal
                        if wp.dot(nf, d) < 0.0: nf = -nf
                        if nf[2] < -0.45: go = -wp.vec3(n[0], n[1], 0.0); moved = 2
                        else: go = wp.vec3(nf[0], nf[1], 0.0); moved = 1
                        p = c0 - d * h.t; n = nf; f = h.face; bu = h.u; bv = h.v
                    else: moved = 3; p = b
        if moved == 2:                                                                     # does it cling to the underside, or drip?
            stick = 0.06 + 0.7 * wp.smoothstep(-0.05, 0.35, wp.noise(nl, wp.vec3(p[0] * 2.3, p[1] * 2.3, p[2] * 0.7)))
            if wp.randf(r) < stick: w = wp.randf(r); hang = 0.025 + 0.12 * w * w
            else: moved = 3
        if n[2] < -0.45 and moved == 1 and hang <= 0.0: moved = 3
        if moved == 3:                                                                     # falls, blown a little, and splashes
            a = 6.2831853 * wp.randf(r); b0 = 0.02 + 0.16 * wp.randf(r) * wp.randf(r); d = wp.normalize(wp.vec3(b0 * wp.cos(a), b0 * wp.sin(a), -1.0)); o = p + wp.vec3(n[0], n[1], 0.0) * 0.004 - wp.vec3(0.0, 0.0, 0.004); h = wp.mesh_query_ray(S.near, o, d, 80.0)
            if not h.result: break
            p = o + d * h.t; nf = h.normal
            if wp.dot(nf, d) > 0.0: nf = -nf
            n = nf; f = h.face; bu = h.u; bv = h.v; hang = 0.0; soil = 0.35
            if f >= S.nbl: soil = 1.0
            hit = wp.min(1.0, h.t / 2.5); a = 6.2831853 * wp.randf(r); go = wp.vec3(wp.cos(a), wp.sin(a), 0.0)
            if n[2] > 0.4 and hit > 0.1:
                for c in range(2):
                    a = 6.2831853 * wp.randf(r); up = 0.8 + 1.7 * wp.randf(r) * hit; out = 0.5 + 1.4 * wp.randf(r) * hit; v = wp.vec3(out * wp.cos(a), out * wp.sin(a), up); q0 = p + n * 0.004
                    for z in range(9):
                        q3 = q0 + v * 0.05; span = wp.length(q3 - q0); h = wp.mesh_query_ray(S.near, q0, (q3 - q0) / span, span)
                        if h.result:
                            if h.face < S.nop: wp.atomic_add(splash, texel(S, h.face, h.u, h.v), 0.5 * m * soil)
                            break
                        q0 = q3; v = v - wp.vec3(0.0, 0.0, 0.49)
            m *= 0.8
            if f >= S.nbl: break
    dbg[i] = steps


@wp.kernel
def spatter(S: World, P0: wp.array(dtype=wp.vec3), M0: wp.array(dtype=float), seed: int, splash: wp.array(dtype=float)):
    """Rain that hits the ground beside the wall and jumps up at it, with some earth in it."""
    i = wp.tid(); r = wp.rand_init(seed, i); a = 6.2831853 * wp.randf(r); up = 0.7 + 1.9 * wp.randf(r); out = 0.3 + 1.7 * wp.randf(r); v = wp.vec3(out * wp.cos(a), out * wp.sin(a), up); q0 = P0[i] + wp.vec3(0.0, 0.0, 0.01)
    for z in range(10):
        q3 = q0 + v * 0.05; e = wp.length(q3 - q0); h = wp.mesh_query_ray(S.near, q0, (q3 - q0) / e, e)
        if h.result:
            if h.face < S.nop: wp.atomic_add(splash, texel(S, h.face, h.u, h.v), M0[i])
            return
        q0 = q3; v = v - wp.vec3(0.0, 0.0, 0.49)


@wp.kernel
def bary_test(S: World, o: wp.array(dtype=wp.vec3), d: wp.array(dtype=wp.vec3), f: wp.array(dtype=int), uv: wp.array(dtype=wp.vec2), t: wp.array(dtype=float)):
    i = wp.tid(); h = wp.mesh_query_ray(S.near, o[i], d[i], 500.0); f[i] = -1
    if h.result: f[i] = h.face; uv[i] = wp.vec2(h.u, h.v); t[i] = h.t


@wp.kernel
def seen(S: World, P: wp.array(dtype=wp.vec3), N: wp.array(dtype=wp.vec3), rays: int, out: wp.array(dtype=float)):
    """Share of directions from a point that lead out of the building."""
    i = wp.tid(); r = wp.rand_init(31, i); n = N[i]; B = onb(n); o = P[i] + n * 0.003; s = float(0.0)
    for k in range(rays):
        u = (float(k) + wp.randf(r)) / float(rays); a = 6.2831853 * wp.randf(r); q = wp.sqrt(u) * 0.995; h = wp.mesh_query_ray(S.near, o, B * wp.vec3(q * wp.cos(a), q * wp.sin(a), wp.sqrt(1.0 - q * q)), 90.0)
        if not h.result: s += 1.0
        elif h.face >= S.nbl: s += 1.0
    out[i] = s / float(rays)


@wp.kernel
def under(S: World, P: wp.array(dtype=wp.vec3), N: wp.array(dtype=wp.vec3), off: float, reach: float, f: wp.array(dtype=int), uv: wp.array(dtype=wp.vec2), t: wp.array(dtype=float)):
    """The building's surface that lies closest to a point along its normal, facing the same way."""
    i = wp.tid(); n = N[i]; o = P[i] + n * off; left = float(reach); best = float(1.0e9); f[i] = -1
    for k in range(6):
        h = wp.mesh_query_ray(S.near, o, -n, left)
        if not h.result: break
        if h.face < S.nop:
            e = wp.abs(wp.length(o - n * h.t - P[i]))
            if wp.abs(wp.dot(h.normal, n)) > 0.6 and e < best: best = e; f[i] = h.face; uv[i] = wp.vec2(h.u, h.v); t[i] = e
        o = o - n * (h.t + 1.0e-3); left -= h.t + 1.0e-3


# ------------------------------------------------------------------ directions
def rain_dirs(n=56, seed=3):
    """Towards where the drops come from, weighted so that open level ground gets 1. Winds with rain at Ithaca: north-west and west lead, then south and south-west."""
    r = np.random.default_rng(seed); rose = {0: .09, 45: .05, 90: .06, 135: .10, 180: .14, 225: .15, 270: .20, 315: .21}; az = np.repeat(list(rose), n // 8).astype(float); w = np.repeat(list(rose.values()), n // 8); k = np.tile((np.arange(n // 8) + .5) / (n // 8), 8); U = 1.2 + 9.5 * k ** 1.4; w = w * (1.15 - .5 * k); az = np.radians(az + r.uniform(-22, 22, len(az))); fall = 5.6
    v = np.stack([np.sin(az) * U, np.cos(az) * U, np.full(len(az), fall)], 1); L = np.linalg.norm(v, axis=1, keepdims=True); w = w / w.sum(); return np.c_[v / L, w * L[:, 0] / fall].astype('f4')


def sun_dirs(lat=42.44):
    """Towards the sun over a year, weighted by its strength behind an average sky. Level open ground gets 1."""
    o = []
    for day, clear in ((15, .32), (46, .4), (75, .46), (105, .5), (135, .55), (166, .6), (196, .63), (227, .6), (258, .54), (288, .45), (319, .32), (349, .28)):
        dec = math.radians(23.44) * math.sin(math.radians((284 + day) * 360 / 365)); la = math.radians(lat)
        for h in np.arange(-7, 7.1, 1.0) + (day % 7) * .1:
            H = math.radians(15 * h); s = math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(H)
            if s < .05: continue
            e = -math.cos(dec) * math.sin(H); n = math.cos(la) * math.sin(dec) - math.sin(la) * math.cos(dec) * math.cos(H); o.append((e, n, s, clear * math.exp(-.16 / s)))
    o = np.array(o); o[:, 3] /= (o[:, 2] * o[:, 3]).sum(); return o.astype('f4')
