// Far Above light tracer. World: smooth ground, solid slabs per 0.5 m column (B top, A underside), crowns as 1 m cells with an extinction for leaf and for bare wood.
// Axes are the scene's: x east, y up, z south.
#define D __device__ __forceinline__
#define PI 3.14159265f
#include <cuda_fp16.h>
typedef unsigned char u8; typedef unsigned int u32;
struct Cell { float T, B; half A, gx, gz, ct; };
struct World { const Cell* c; const float* top; const u8* crown; const u8* alb; const u8* ever; const int* bid; const float* wall; const float* roof; float x0, z0, gmax; int W, H, W1, H1, NL, BW, WA, HA; };
struct Hit { float t; int type; float3 n; int ix, iz; };   // 0 sky, 1 ground, 2 wall, 3 roof, 4 underside, 5 crown, 6 out of the world below the horizon
D float3 f3(float a, float b, float c) { return make_float3(a, b, c); }
D float3 operator+(float3 a, float3 b) { return f3(a.x+b.x, a.y+b.y, a.z+b.z); } D float3 operator*(float3 a, float s) { return f3(a.x*s, a.y*s, a.z*s); } D float3 operator*(float3 a, float3 b) { return f3(a.x*b.x, a.y*b.y, a.z*b.z); }
D float dot(float3 a, float3 b) { return a.x*b.x+a.y*b.y+a.z*b.z; } D float3 norm(float3 a) { return a*(1.f/sqrtf(dot(a, a))); }
D u32 pcg(u32& s) { s = s*747796405u+2891336453u; u32 w = ((s>>((s>>28)+4))^s)*277803737u; return (w>>22)^w; } D float rnd(u32& s) { return (pcg(s)>>8)*(1.f/16777216.f); }
D void frame(float3 n, float3& a, float3& b) { float s = n.z >= 0 ? 1.f : -1.f, k = -1.f/(s+n.z), m = n.x*n.y*k; a = f3(1+s*n.x*n.x*k, s*m, -s*n.x); b = f3(m, s+n.y*n.y*k, -n.y); }

// st: 0 leaf, 1 bare. stop > 0: stop in the crown at that optical depth. Otherwise tau[] collects both depths.
D int march(const World& w, float3 o, float3 d, float tmax, float* tau, int st, float stop, Hit& h) {
  float fx = (o.x-w.x0)*2, fz = (o.z-w.z0)*2, dx = d.x*2, dz = d.z*2; int ix = (int)floorf(fx), iz = (int)floorf(fz), sx = dx > 0 ? 1 : -1, sz = dz > 0 ? 1 : -1;
  float ivx = fabsf(dx) > 1e-7f ? 1.f/dx : 1e30f, ivz = fabsf(dz) > 1e-7f ? 1.f/dz : 1e30f, t = 0, tl = 0, tb = 0; int ax = 1; h.type = 0; h.t = tmax;
  for (int k = 0; k < 20000; k++) {
    if (ix < 0 || iz < 0 || ix >= w.W || iz >= w.H) { h.type = d.y < -0.004f ? 6 : 0; h.t = t; break; }
    float y = o.y+d.y*t; int bx = ix>>4, bz = iz>>4;
    float ex = fabsf(dx) > 1e-7f ? ((bx+(sx > 0))*16-fx)*ivx : 1e30f, ez = fabsf(dz) > 1e-7f ? ((bz+(sz > 0))*16-fz)*ivz : 1e30f, be = fminf(ex, ez), ye = o.y+d.y*fminf(be, tmax);
    if (fminf(y, ye) > w.top[bz*w.BW+bx]) {
      if (d.y >= 0 && y > w.gmax) break;
      if (be >= tmax) break;
      t = be; if (ex < ez) { ix = sx > 0 ? (bx+1)*16 : bx*16-1; iz = min(max((int)floorf(fz+dz*t), bz*16), bz*16+15); ax = 0; } else { iz = sz > 0 ? (bz+1)*16 : bz*16-1; ix = min(max((int)floorf(fx+dx*t), bx*16), bx*16+15); ax = 2; }
      continue;
    }
    const Cell c = w.c[(size_t)iz*w.W+ix]; ex = fabsf(dx) > 1e-7f ? ((ix+(sx > 0))-fx)*ivx : 1e30f; ez = fabsf(dz) > 1e-7f ? ((iz+(sz > 0))-fz)*ivz : 1e30f;
    float te = fmaxf(fminf(ex, ez), t), ct = c.ct, t1 = fminf(te, tmax); if (ct > 0) t1 = fminf(t1, t+1.f);
    float y1 = o.y+d.y*t1, gx = c.gx, gz = c.gz, g0 = c.T+(gx*(fx+dx*t-ix-.5f)+gz*(fz+dz*t-iz-.5f))*.5f, g1 = c.T+(gx*(fx+dx*t1-ix-.5f)+gz*(fz+dz*t1-iz-.5f))*.5f, a0 = y-g0, a1 = y1-g1, th = 1e30f; int ty = 0;
    if (a0 < 0) { th = t; ty = 1; } else if (a1 < 0) { th = t+(t1-t)*a0/(a0-a1); ty = 1; }
    if (c.B > -1e3f) { float A = c.T+(float)c.A;
      if (y < c.B && y > A) { th = t; ty = 2; } else if (y >= c.B && y1 < c.B) { float q = (c.B-o.y)/d.y; if (q < th) { th = q; ty = 3; } } else if (y <= A && y1 > A) { float q = (A-o.y)/d.y; if (q < th) { th = q; ty = 4; } } }
    float tq = fminf(th, t1);
    if (ct > 0 && tq > t) { float hm = .5f*(y+o.y+d.y*tq)-c.T; int l = (int)floorf(hm); if (l >= 0 && l < w.NL) { const u8* q = w.crown+(((size_t)l*w.H1+(iz>>1))*w.W1+(ix>>1))*2; float s = (tq-t)*.005f, el = q[0]*s, eb = q[1]*s, e = st ? eb : el, cur = st ? tb : tl;
        if (stop > 0 && cur+e >= stop && e > 0) { h.t = t+(tq-t)*(stop-cur)/e; h.type = 5; h.ix = ix; h.iz = iz; h.n = f3(0, 1, 0); break; } tl += el; tb += eb; } }
    if (ty) { h.t = th; h.type = ty; h.ix = ix; h.iz = iz; h.n = ty == 1 ? norm(f3(-gx, 1, -gz)) : ty == 3 ? f3(0, 1, 0) : ty == 4 ? f3(0, -1, 0) : ax == 0 ? f3(-sx, 0, 0) : ax == 2 ? f3(0, 0, -sz) : f3(0, 1, 0); break; }
    if (t1 >= tmax) break;
    if (t1 < te) { t = t1; continue; }
    t = te; if (ex < ez) { ix += sx; ax = 0; } else { iz += sz; ax = 2; }
  }
  tau[0] = tl; tau[1] = tb; return h.type;
}
D bool inside(const World& w, float3 p) { int ix = (int)floorf((p.x-w.x0)*2), iz = (int)floorf((p.z-w.z0)*2); if (ix < 0 || iz < 0 || ix >= w.W || iz >= w.H) return false; const Cell& c = w.c[(size_t)iz*w.W+ix];
  float g = c.T+((float)c.gx*(p.x-w.x0-(ix+.5f)*.5f)+(float)c.gz*(p.z-w.z0-(iz+.5f)*.5f)); return p.y < g+.03f || (c.B > -1e3f && p.y < c.B+.02f && p.y > c.T+(float)c.A-.02f); }

// Sky openness of a block of cells. out[cell*12]: leaf +x -x +y +z -z, bare same five, solid only +y, share of the cell that is free air.
extern "C" __global__ void sky(World w, const float* ref, const float* lay, float gx0, float gz0, float cs, int nx, int nz, int nl, int z0, const float* dir, int nd, const float* jit, int nj, const float* dn, float* out) {
  int i = blockIdx.x*blockDim.x+threadIdx.x, N = nx*nz*nl; if ((i += z0) >= N) return; int l = i/(nx*nz), q = i-l*nx*nz, jz = q/nx, jx = q-jz*nx; float o[12] = {0}; int ok = 0, per = nd/nj; float dy = l+1 < nl ? lay[l+1]-lay[l] : lay[l]-lay[l-1]; dy = fminf(dy, cs*1.0f)*.5f;
  float r = ref[jz*nx+jx], nrm[5] = {0}, nu = 0;
  for (int s = 0; s < nj; s++) {
    float3 p = f3(gx0+(jx+.5f+jit[s*3])*cs, r+lay[l]+jit[s*3+1]*dy, gz0+(jz+.5f+jit[s*3+2])*cs); if (inside(w, p)) continue; ok++;
    for (int k = 0; k < per; k++) { const float* v = dir+(s*per+k)*3; float3 d = f3(v[0], v[1], v[2]); float t[2]; Hit h; bool sk = march(w, p, d, 1e9f, t, 0, 0, h) == 0; float L = sk ? expf(-t[0]) : 0, B = sk ? expf(-t[1]) : 0;
      float f[5] = {fmaxf(d.x, 0), fmaxf(-d.x, 0), d.y, fmaxf(d.z, 0), fmaxf(-d.z, 0)}; for (int a = 0; a < 5; a++) { o[a] += L*f[a]; o[5+a] += B*f[a]; nrm[a] += f[a]; } if (sk) o[10] += d.y; }
  }
  float* z = out+(size_t)(i-z0)*12; for (int a = 0; a < 5; a++) { z[a] = ok ? o[a]/nrm[a] : 0; z[5+a] = ok ? o[5+a]/nrm[a] : 0; } z[10] = ok ? o[10]/nrm[2] : 0; z[11] = (float)ok/nj;
}
// Sky openness on the ground itself, fine grid. out: leaf, bare, solid only.
extern "C" __global__ void ground(World w, float gx0, float gz0, float cs, int nx, int n, int z0, const float* dir, int nd, float* out) {
  int i = blockIdx.x*blockDim.x+threadIdx.x; if (i >= n) return; int q = i+z0, jz = q/nx, jx = q-jz*nx; float x = gx0+(jx+.5f)*cs, z = gz0+(jz+.5f)*cs; int ix = (int)floorf((x-w.x0)*2), iz = (int)floorf((z-w.z0)*2); float* o = out+(size_t)i*3;
  const Cell& c = w.c[(size_t)iz*w.W+ix]; float3 nn = norm(f3(-(float)c.gx, 1, -(float)c.gz)), p = f3(x, c.T+((float)c.gx*(x-w.x0-(ix+.5f)*.5f)+(float)c.gz*(z-w.z0-(iz+.5f)*.5f))+.06f, z), a, b; if (inside(w, p)) { o[0] = o[1] = o[2] = -1; return; } frame(nn, a, b); float s0 = 0, s1 = 0, s2 = 0;
  for (int k = 0; k < nd; k++) { const float* v = dir+k*3; float3 d = a*v[0]+nn*v[1]+b*v[2]; float t[2]; Hit h; if (d.y > 0.f && march(w, p, d, 1e9f, t, 0, 0, h) == 0) { s0 += expf(-t[0]); s1 += expf(-t[1]); s2 += 1; } }
  o[0] = s0/nd; o[1] = s1/nd; o[2] = s2/nd;
}
D float3 albedo(const World& w, const Hit& h, int state) {   // state 0 summer 1 autumn 2 bare 3 snow
  if (h.type == 1 || h.type == 3) { size_t k = ((size_t)(h.iz>>2)*w.WA+(h.ix>>2))*3+(size_t)state*w.WA*w.HA*3; if (h.type == 3 && state < 3) { const float* r = w.roof+3*max(w.bid[(size_t)h.iz*w.W+h.ix], 0); return f3(r[0], r[1], r[2]); } const u8* a = w.alb+k; return f3(a[0]*a[0], a[1]*a[1], a[2]*a[2])*(1.f/65025.f); }
  if (h.type == 5) { float e = w.ever[(size_t)(h.iz>>1)*w.W1+(h.ix>>1)]/255.f; static const float L[4][3] = {{.11f, .21f, .05f}, {.42f, .24f, .06f}, {.2f, .17f, .14f}, {.36f, .35f, .35f}}, E[4][3] = {{.07f, .12f, .05f}, {.07f, .12f, .05f}, {.07f, .115f, .05f}, {.24f, .28f, .26f}}; return f3(L[state][0]*(1-e)+E[state][0]*e, L[state][1]*(1-e)+E[state][1]*e, L[state][2]*(1-e)+E[state][2]*e); }
  if (h.type == 6) return state == 3 ? f3(.6f, .62f, .66f) : f3(.09f, .1f, .05f);
  const float* r = w.wall+3*max(w.bid[(size_t)h.iz*w.W+h.ix], 0); return f3(r[0], r[1], r[2]);
}
D float3 sphere(u32& s) { float y = 1-2*rnd(s), r = sqrtf(fmaxf(0, 1-y*y)), a = 2*PI*rnd(s); return f3(r*cosf(a), y, r*sinf(a)); }
D float3 coshemi(float3 n, u32& s) { float r = rnd(s), a = 2*PI*rnd(s), q = sqrtf(r); float3 u, v; frame(n, u, v); return norm(u*(q*cosf(a))+v*(q*sinf(a))+n*sqrtf(fmaxf(1e-5f, 1-r))); }
// Light that arrives along one path from sunlit and skylit surfaces, for every sun at once. acc[src][3] += weight * radiance; src ns is a uniform sky with irradiance 1.
template<class F> D void path(const World& w, float3 o, float3 d, const float* sun, int ns, int state, int bounces, u32& s, bool seeSky, F add) {
  float3 thr = f3(1, 1, 1); int st = state >= 2;
  for (int b = 0; b <= bounces; b++) {
    Hit h; float tau[2]; float stop = -logf(fmaxf(rnd(s), 1e-7f)); int ty = march(w, o, d, 1e9f, tau, st, stop, h);
    if (ty == 0) { if (b > 0 || seeSky) add(ns, thr*(1.f/PI)); return; }
    if (b == bounces) return;
    float3 a = albedo(w, h, state), p = o+d*h.t; thr = thr*a;
    if (ty == 6) { for (int k = 0; k < ns; k++) add(k, thr*(fmaxf(sun[k*3+1], 0)*.8f/PI)); add(ns, thr*(.8f/PI)); return; }
    if (ty != 5) p = p+h.n*.03f;
    for (int k = 0; k < ns; k++) { float3 L = f3(sun[k*3], sun[k*3+1], sun[k*3+2]); float c = ty == 5 ? .25f/PI : dot(h.n, L)*(1.f/PI); if (L.y <= 0 || c <= 0) continue; Hit g; float t2[2]; if (march(w, p, L, 1e9f, t2, st, 0, g) == 0) add(k, thr*(c*expf(-t2[st]))); }
    float q = fmaxf(thr.x, fmaxf(thr.y, thr.z)); if (b > 0) { float r = fminf(1, q*3); if (rnd(s) > r) return; thr = thr*(1/r); }
    o = p; d = ty == 5 ? sphere(s) : coshemi(h.n, s);
  }
}
// Bounce light on the six faces of every listed cell. out[cell][src][face][rgb]
extern "C" __global__ void bounce(World w, const float* pos, int n, float half_, const float* sun, int ns, int state, int paths, int bounces, u32 seed, float* out) {
  int i = blockIdx.x*blockDim.x+threadIdx.x; if (i >= n) return; float* o = out+(size_t)i*(ns+1)*18; for (int k = 0; k < (ns+1)*18; k++) o[k] = 0; u32 s = seed*7919u+i*1973u+1u; pcg(s); int ok = 0;
  for (int k = 0; k < paths; k++) {
    float3 p; bool in = true; for (int t = 0; t < 6 && in; t++) { p = f3(pos[i*4]+(rnd(s)*2-1)*half_, pos[i*4+1]+(rnd(s)*2-1)*pos[i*4+3], pos[i*4+2]+(rnd(s)*2-1)*half_); in = inside(w, p); } if (in) continue; ok++;
    float3 d = sphere(s); float f[6] = {fmaxf(d.x, 0), fmaxf(-d.x, 0), fmaxf(d.y, 0), fmaxf(-d.y, 0), fmaxf(d.z, 0), fmaxf(-d.z, 0)};
    path(w, p, d, sun, ns, state, bounces, s, false, [&](int src, float3 L) { float* q = o+src*18; for (int a = 0; a < 6; a++) if (f[a] > 0) { q[a*3] += L.x*f[a]; q[a*3+1] += L.y*f[a]; q[a*3+2] += L.z*f[a]; } });
  }
  float g = ok > paths/16 ? 4*PI/ok : -1; if (g < 0) { for (int k = 0; k < (ns+1)*18; k++) o[k] = -1; } else for (int k = 0; k < (ns+1)*18; k++) o[k] *= g;
}
// Reference: camera rays, then honest irradiance at the points they hit (sky seen directly and bounce apart).
extern "C" __global__ void camera(World w, const float* c, int W, int H, int st, float* out) {   // c: eye, forward, right*tan, up*tan
  int i = blockIdx.x*blockDim.x+threadIdx.x; if (i >= W*H) return; float u = ((i%W)+.5f)/W*2-1, v = 1-((i/W)+.5f)/H*2; float3 o = f3(c[0], c[1], c[2]), d = norm(f3(c[3], c[4], c[5])+f3(c[6], c[7], c[8])*u+f3(c[9], c[10], c[11])*v); Hit h; float t[2]; int ty = march(w, o, d, 1e9f, t, st, .7f, h); float3 p = o+d*h.t; float* q = out+i*8;
  int b = (ty == 2 || ty == 3 || ty == 4) ? w.bid[(size_t)h.iz*w.W+h.ix] : 0; q[0] = p.x; q[1] = p.y; q[2] = p.z; q[3] = h.n.x; q[4] = h.n.y; q[5] = h.n.z; q[6] = ty; q[7] = b;
}
extern "C" __global__ void irr(World w, const float* pn, int n, const float* sun, int ns, int state, int paths, int bounces, u32 seed, float* out) {   // out[n][ns+3][3]: bounce per source, direct sky, sun visibility, albedo
  int i = blockIdx.x*blockDim.x+threadIdx.x; if (i >= n) return; const float* g = pn+i*8; float* o = out+(size_t)i*(ns+4)*3; for (int k = 0; k < (ns+4)*3; k++) o[k] = 0; int ty = (int)g[6]; if (ty == 0 || ty == 6) return; u32 s = seed*9781u+i*6271u+3u; pcg(s); float3 nn = f3(g[3], g[4], g[5]), p = f3(g[0], g[1], g[2]); if (ty != 5) p = p+nn*.04f; int st = state >= 2;
  for (int k = 0; k < paths; k++) { float3 d = ty == 5 ? sphere(s) : coshemi(nn, s); Hit h; float t[2]; if (march(w, p, d, 1e9f, t, st, 0, h) == 0) { float v = expf(-t[st]); o[(ns+1)*3] += v; }
    path(w, p, d, sun, ns, state, bounces, s, false, [&](int src, float3 L) { o[src*3] += L.x*PI; o[src*3+1] += L.y*PI; o[src*3+2] += L.z*PI; }); }
  for (int k = 0; k < (ns+2)*3; k++) o[k] /= paths; Hit h; float t[2]; if (ns > 0) { float3 L = f3(sun[0], sun[1], sun[2]); o[(ns+2)*3] = (ty == 5 ? .25f : fmaxf(dot(nn, L), 0))*(march(w, p, L, 1e9f, t, st, 0, h) == 0 ? expf(-t[st]) : 0); }
  h.type = ty; h.ix = (int)floorf((g[0]-w.x0)*2-nn.x*.2f); h.iz = (int)floorf((g[2]-w.z0)*2-nn.z*.2f); h.ix = min(max(h.ix, 0), w.W-1); h.iz = min(max(h.iz, 0), w.H-1); float3 a = albedo(w, h, state); o[(ns+3)*3] = a.x; o[(ns+3)*3+1] = a.y; o[(ns+3)*3+2] = a.z;
}
