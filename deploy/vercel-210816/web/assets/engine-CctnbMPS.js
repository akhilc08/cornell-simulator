const __vite__mapDeps=(i,m=__vite__mapDeps,d=(m.f||(m.f=["assets/still-D2cdDLaf.js","assets/fullscreen-CRZCDMa-.js","assets/three.core-H9HhZSc1.js","assets/shadows-Cd9szdHJ.js","assets/shadows-lab-BFEGQ1ke.js"])))=>i.map(i=>d[i]);
import{n as e,o as t,r as n,t as r}from"./lamps-BGhTneVY.js";import{i,n as a,r as o,t as s}from"./three.module-Tq7XGFHq.js";import{n as c}from"./ahead-Bqy40ePe.js";import{n as l,t as u}from"./assets-C-MiD3XN.js";import{t as d}from"./unpack-YOezxdBN.js";import{a as f,c as p,f as m,n as h,s as g,t as _}from"./uploads-9c041805.js";import{n as v,t as y}from"./shadows-Cd9szdHJ.js";import{a as b,i as x,n as S,r as C,t as ee}from"./fullscreen-CRZCDMa-.js";import{$n as w,At as T,B as E,Ct as D,D as te,E as ne,F as re,Ft as ie,G as O,Gn as k,Hn as ae,K as A,Lt as oe,M as se,Mn as ce,O as le,Ot as ue,Pn as de,Pt as fe,Qt as pe,Sr as j,St as M,T as me,Un as he,V as ge,Vt as _e,W as et,Wt as tt,X as nt,Y as rt,Zn as it,_r as N,ar as P,bt as at,c as ot,cr as st,dt as ct,f as lt,ft as ut,g as F,gr as I,h as dt,hr as ft,i as pt,j as mt,jn as ht,kn as gt,l as _t,mt as en,s as tn,sr as nn,u as rn,vt as an,xn as on,xt as sn,yr as cn,yt as L,z as ln,zt as un}from"./three.core-H9HhZSc1.js";import{n as dn}from"./motion-CkJTBwa2.js";import{i as fn,n as pn,r as mn}from"./fog-glow-BkYBERKy.js";import{t as R}from"./hero-DfezwGLN.js";import{a as hn,c as gn,d as _n,f as er,i as z,l as tr,n as nr,o as B,r as V,s as H,t as U,u as rr}from"./rig-BbP8UbBB.js";import{r as ir}from"./ground-data-C6E5SYiy.js";import{t as ar}from"./index-Be87bJmX.js";function or(e){let t=0;return{duration:e.duration,at(n){let r=e.sample(V(n,0,e.duration)),i=nr(r.le-r.e,r.lz-r.z,-(r.ln-r.n),t);return t=i.yaw,{x:r.e,y:r.z,z:-r.n,yaw:i.yaw,pitch:i.pitch,fov:r.fov,hour:r.hour}}}}function sr(e,t){let n=e.length-1;for(let r=0;r<t;r++){let t=e[0];for(let r=1;r<n;r++){let n=e[r];e[r]=(t+2*n+e[r+1])/4,t=n}}}function cr(e,t){let n=e.length-1,r=V(t,0,1)*n,i=Math.min(n-1,r|0),a=r-i,o=i>0?e[i-1]:2*e[0]-e[1],s=e[i],c=e[i+1],l=i+2<=n?e[i+2]:2*e[n]-e[n-1],u=a*a,d=u*a;return(o*(1-3*a+3*u-d)+s*(4-6*u+3*d)+c*(1+3*a+3*u-3*d)+l*d)/6}function lr(e,t,n,r){let i=n.x-t.x,a=n.z-t.z,o=Math.hypot(i,a),s=new Float64Array(129),c=new Float64Array(129),l=new Float64Array(129),u=V(4+o*.012,4,16);for(let r=0;r<=128;r++){let s=r/128,l=t.x+i*s,d=t.z+a*s,f=Math.min(s,1-s)*o,p=Math.max(e.crest(l,d),e.crest(l+3,d+3),e.crest(l-3,d-3),e.crest(l+3,d-3),e.crest(l-3,d+3))+u;c[r]=r===0?t.y:r===128?n.y:f<2?-1e4:B(Math.min(p,B(t.y,n.y,s)),p,H(f,2,15)),r&&r<128&&(c[r]=Math.max(c[r],B(t.y,n.y,s)+V(o*.11,0,130)*4*s*(1-s)*H(o,60,400)))}s.set(c);for(let e=0;e<5;e++){let e=[];for(let t=0;t<=128;t++)if(!(s[t]<-9e3)){for(;e.length>1;){let n=e[e.length-2],r=e[e.length-1];if((s[r]-s[n])*(t-n)<=(s[t]-s[n])*(r-n))e.pop();else break}e.push(t)}for(let t=0;t<e.length-1;t++)for(let n=e[t];n<=e[t+1];n++)l[n]=B(s[e[t]],s[e[t+1]],(n-e[t])/(e[t+1]-e[t]));sr(l,40);let t=0;for(let e=1;e<128;e++){let n=c[e]-u*.55-l[e];n>0&&c[e]>-9e3&&(s[e]+=n*1.6+.3,t=Math.max(t,n))}if(t<.2)break}let d=new Float64Array(129);for(let e=1;e<=128;e++)d[e]=d[e-1]+Math.hypot(o/128,l[e]-l[e-1]);let f=d[128],p=e=>{let t=e*f,n=0,r=128;for(;r-n>1;){let e=n+r>>1;d[e]<=t?n=e:r=e}return(n+(t-d[n])/Math.max(1e-9,d[r]-d[n]))/128},m=new Float64Array(161),h=new Float64Array(161),g=new Float64Array(161),_=new Float64Array(161),v=new Float64Array(161),y={x:0,y:0,z:0};hn(n,y);let b=V(o*.2,12,90),x=n.x+y.x*b,S=n.y+y.y*b,C=n.z+y.z*b,ee=_n(n.yaw-t.yaw),w=0,T=H(o,90,260);for(let e=0;e<=160;e++){let r=e/160,o=f>.001?p(rr(r)):0,s=Math.min(127,o*128|0);m[e]=t.x+i*o,g[e]=t.z+a*o,h[e]=B(l[s],l[s+1],o*128-s);let c=nr(x-m[e],S-h[e],C-g[e],n.yaw),u=rr(r/.62);w=e?w+_n(c.yaw-t.yaw-w):_n(c.yaw-t.yaw),_[e]=w*u,v[e]=B(B(t.pitch,n.pitch,rr(r)),B(B(t.pitch,V(c.pitch,-.75,.5),u),n.pitch,rr((r-.55)/.45)),T)}let E=ee-_[160],D=E-Math.round(E/(2*Math.PI))*2*Math.PI,te=_[160]+D,ne=0;for(let e=1;e<=160;e++)ne+=Math.abs(_[e]-_[e-1]);T*=1-H(Math.max(ne,Math.abs(te))-Math.abs(ee),1,2.4),Math.abs(te-ee)>.1&&T<.6&&(T=0);for(let e=0;e<=160;e++){let t=rr(e/160);_[e]=T>0?B(te*t,_[e]+D*t,T):ee*t}for(let e of[m,h,g])sr(e,6);sr(_,60),sr(v,60);let re=0,ie=0,O=()=>{re=ie=0;for(let e=1;e<=160;e++){let t=Math.abs(_[e]-_[e-1])+.7*Math.abs(v[e]-v[e-1]);re=Math.max(re,t*160),ie+=t}};O();for(let e=0;e<6&&re>8;e++)sr(_,160),sr(v,160),O();let k=r??V(Math.max(.6+.36*f**.44+.25*ie,re/1.3),.7,9.5);return{duration:k,at(e){let r=V(e/k,0,1),i=rr(r);return r>=1?{...n,yaw:n.yaw}:r<=0?{...t}:{x:cr(m,r),y:cr(h,r),z:cr(g,r),yaw:t.yaw+cr(_,r),pitch:cr(v,r),fov:B(t.fov,n.fov,i)}}}}var ur=class{w=0;h=0;x0=0;zN=0;res=1;data=new Float32Array(1);ready=!1;parse(e){let t=new DataView(e);if(t.getUint32(0,!0)!==0x4c544146)throw Error(`terrain-lite: bad magic`);this.w=t.getUint16(4,!0),this.h=t.getUint16(6,!0),this.x0=t.getFloat32(8,!0),this.zN=-t.getFloat32(12,!0),this.res=t.getFloat32(16,!0);let n=t.getFloat32(20,!0),r=t.getFloat32(24,!0),i=new Uint16Array(e,28,this.w*this.h),a=this.data=new Float32Array(i.length);for(let e=0;e<i.length;e++)a[e]=n+i[e]*r;this.ready=!0}from(e){let t=e.heightInfo,n=e.heights,r=t.zMin,i=t.zStep,a=this.w=t.w-1>>1,o=this.h=t.h-1>>1,s=this.data=new Float32Array(a*o);this.x0=t.x0,this.zN=-t.y1,this.res=t.step*2;for(let e=0,c=0;e<o;e++)for(let o=0,l=(e*2+1)*t.w+1;o<a;o++,c++,l+=2)s[c]=r+i*n[l];this.ready=!0}height(e,t){if(!this.ready)return 244;let n=Math.min(Math.max((e-this.x0)/this.res-.5,0),this.w-1.001),r=Math.min(Math.max((t-this.zN)/this.res-.5,0),this.h-1.001),i=n|0,a=r|0,o=n-i,s=r-a,c=a*this.w+i,l=this.data;return(l[c]*(1-o)+l[c+1]*o)*(1-s)+(l[c+this.w]*(1-o)+l[c+this.w+1]*o)*s}},dr=class{d=new Uint16Array;w=0;h=0;x0=0;z0=0;k=8;base=0;get ready(){return this.w>0}async load(e,t){let n=await d(t),r=e.w*e.h,i=new Uint16Array(r);for(let t=0,a=0;t<e.h;t++)for(let o=0,s=0;o<e.w;o++,a++){let o=n[a]|n[r+a]<<8;s=s+(o>>>1^-(o&1))&65535,i[a]=t?s+i[a-e.w]&65535:s}this.d=i,this.h=e.h,this.x0=e.x0,this.z0=e.z0,this.k=1/e.cell,this.base=e.base,this.w=e.w}cell(e,t){let n=Math.floor((e-this.x0)*this.k),r=Math.floor((t-this.z0)*this.k);return n<0||r<0||n>=this.w||r>=this.h?0:this.d[r*this.w+n]}flags(e,t){return this.cell(e,t)&7}height(e,t){let n=this.cell(e,t)>>3;if(!n)return NaN;let r=(e-this.x0)*this.k-.5,i=(t-this.z0)*this.k-.5,a=Math.floor(r),o=Math.floor(i);if(a<0||o<0||a+1>=this.w||o+1>=this.h)return this.base+n*.01;let s=r-a,c=i-o,l=o*this.w+a,u=e=>{let t=this.d[e]>>3;return t&&Math.abs(t-n)<7?t:n};return this.base+.01*((u(l)*(1-s)+u(l+1)*s)*(1-c)+(u(l+this.w)*(1-s)+u(l+this.w+1)*s)*c)}},fr=class{map=new dr;lite=new ur;base=[];extra=[];version=0;add(e,t={}){(t.base?this.base:this.extra).push(e),this.version++}sample(e,t,n=1/0){let r=this.map;if(r.ready){let i=r.height(e,t);if(i<=n&&(n<1/0||!(r.flags(e,t)&4)))return{y:i,surface:this.known(e,t,i+.3).surface}}return this.known(e,t,n)}old(e,t){return this.known(e,t).y}known(e,t,n=1/0){let r=null;for(let i=this.base.length-1;i>=0&&!r;i--)r=this.base[i](e,t,n);r||={y:this.lite.height(e,t),surface:`grass`};for(let i of this.extra){let a=i(e,t,n);a&&a.y<=n&&(a.y>r.y||r.y>n)&&(r=a)}return r}},pr=class{list=[];cell=16;grid=new Map;key(e,t){return(e+4096)*8192+(t+4096)}add(e){if(e.poly.length<3)return;let t=1/0,n=1/0,r=-1/0,i=-1/0;for(let[a,o]of e.poly)t=Math.min(t,a),r=Math.max(r,a),n=Math.min(n,o),i=Math.max(i,o);let a=this.list.push({...e,x0:t,z0:n,x1:r,z1:i})-1;for(let e=Math.floor(t/this.cell);e<=Math.floor(r/this.cell);e++)for(let t=Math.floor(n/this.cell);t<=Math.floor(i/this.cell);t++){let n=this.key(e,t),r=this.grid.get(n);r||this.grid.set(n,r=[]),r.push(a)}}near(e,t,n){let r=new Set;for(let i=Math.floor((e-n)/this.cell);i<=Math.floor((e+n)/this.cell);i++)for(let e=Math.floor((t-n)/this.cell);e<=Math.floor((t+n)/this.cell);e++)for(let t of this.grid.get(this.key(i,e))??[])r.add(t);return r}resolve(e,t,n,r=1.7,i=.45){let a=!1;for(let o=0;o<3;o++){let o=!1;for(let s of this.near(e.x,e.z,n)){let c=this.list[s];if(c.y1<=t+i||c.y0>=t+r||e.x<c.x0-n||e.x>c.x1+n||e.z<c.z0-n||e.z>c.z1+n)continue;let l=c.poly,u=!1,d=1/0,f=0,p=0;for(let t=0,n=l.length-1;t<l.length;n=t++){let r=l[n][0],i=l[n][1],a=l[t][0]-r,o=l[t][1]-i;l[t][1]>e.z!=i>e.z&&e.x<(r-l[t][0])*(e.z-l[t][1])/(i-l[t][1])+l[t][0]&&(u=!u);let s=Math.min(1,Math.max(0,((e.x-r)*a+(e.z-i)*o)/(a*a+o*o||1))),c=r+a*s,m=i+o*s,h=(e.x-c)**2+(e.z-m)**2;h<d&&(d=h,f=c,p=m)}if(!u&&Math.sqrt(d)>=n)continue;let m=e.x-f,h=e.z-p,g=Math.hypot(m,h)||1;m/=g,h/=g,u&&(m=-m,h=-h),e.x=f+m*(n+.001),e.z=p+h*(n+.001),o=a=!0}if(!o)break}return a}},mr=class{m=new Map;on(e,t){let n=this.m.get(e);return n||this.m.set(e,n=new Set),n.add(t),()=>{n.delete(t)}}emit(e,t){for(let n of this.m.get(e)??[])try{n(t)}catch(t){console.error(`[event ${e}]`,t)}}},hr=`
#ifndef FA_LIGHT_GLSL
#define FA_LIGHT_GLSL
uniform highp sampler2DArray faLvSky;
uniform highp sampler2D faLvBnc, faLvRef, faLvGnd;
uniform vec4 faLvBox[3];     // sky levels: x0, z0, cells per metre, 0 when the level is not there
uniform vec4 faLvDim[3];     // cells x, cells z, layers, tiles per side of a slice
uniform vec3 faLvFirst[3];   // first slice with leaves, bare, up face
uniform vec4 faLvBBox[3];    // bounce levels: the same
uniform vec4 faLvBDim[3];    // cells x, cells z, layers, first tile
uniform vec4 faLvH, faLvBH;  // height above the reference ground -> layer: h0, 1/a, 1/log(r)
uniform vec4 faLvRefBox;     // x0, z0, 1/width, 1/depth, for the reference ground and
uniform vec4 faLvGndBox;     // for the contact map
uniform vec4 faLvAtl;        // bounce atlas: tile width and height, columns, first tile of the all-round mean
uniform vec2 faLvAtlPx;      // 1 / size in pixels
uniform vec4 faLvMix;        // leaf cover, bounce atlas in place, contact map in place, scale of the bounce atlas
uniform vec3 faLvSH[9];      // sky radiance without any ground in it
uniform vec3 faLvFar[6];     // bounce light in an open field, faces +x -x +y -y +z -z
uniform vec3 faLvLamp;       // light of the lamps at full scale of the contact map
${r}
vec3 faLvCube(vec3 c[6], vec3 N) { vec3 w = N * N; return w.x * (N.x > 0. ? c[0] : c[1]) + w.y * (N.y > 0. ? c[2] : c[3]) + w.z * (N.z > 0. ? c[4] : c[5]); }
vec3 faSkyOpen(vec3 N) {
  return max(faLvSH[0] * .886227 + 1.023328 * (faLvSH[1] * N.y + faLvSH[2] * N.z + faLvSH[3] * N.x) + .858086 * (faLvSH[4] * N.x * N.y + faLvSH[5] * N.y * N.z + faLvSH[7] * N.x * N.z)
    + faLvSH[6] * (.743125 * N.z * N.z - .247708) + faLvSH[8] * (.429043 * (N.x * N.x - N.y * N.y)), vec3(0.));
}
float faLvAbove(vec3 P) { return P.y - 244. - textureLod(faLvRef, (P.xz - faLvRefBox.xy) * faLvRefBox.zw, 0.).r; }
float faLvLayer(vec4 q, float h) { return log(1. + max(h - q.x, 0.) * q.y) * q.z; }
// 1 inside a box of n cells, falling to 0 over the outer m cells.
float faLvIn(vec2 c, vec2 n, float m) { vec2 d = min(c, n - c) / m; return clamp(min(d.x, d.y), 0., 1.); }

vec4 faLvTap(vec2 c, float per, float first, float k) {
  if (per > 1.5) { float s = floor(k * .25), t = k - s * 4.; return textureLod(faLvSky, vec3((c + vec2(t - 2. * floor(t * .5), floor(t * .5)) * vec2(384., 448.)) / vec2(768., 896.), first + s), 0.); }
  return textureLod(faLvSky, vec3(c / vec2(768., 896.), first + k), 0.);
}
void faLvSkyLevel(vec2 c, vec4 dim, vec3 first, float w, out vec4 H, out float U) {
  c = clamp(c, vec2(.5), dim.xy - .5); float i = floor(min(w, dim.z - 1.)), j = min(i + 1., dim.z - 1.), f = clamp(w - i, 0., 1.);
  H = faLvMix.x > .003 ? mix(faLvTap(c, dim.w, first.x, i), faLvTap(c, dim.w, first.x, j), f) : vec4(0.);
  if (faLvMix.x < .997) H = mix(mix(faLvTap(c, dim.w, first.y, i), faLvTap(c, dim.w, first.y, j), f), H, faLvMix.x);
  vec4 u = faLvTap(c, dim.w, first.z, i); vec2 v = mix(u.xy, u.zw, f); U = mix(v.y, v.x, faLvMix.x);
}
// Sky share on the faces +x -x +z -z (H) and +y (U). Not yet squared.
void faLvSkyAt(vec3 P, vec3 N, float h, out vec4 H, out float U) {
  float w = faLvLayer(faLvH, h), left = 1.; H = vec4(0.); U = 0.;
  for (int l = 0; l < 3; l++) {
    if (faLvBox[l].w < .5 || left < .004) continue;
    vec2 c = (P.xz - faLvBox[l].xy) * faLvBox[l].z + N.xz * .3; float a = faLvIn(c, faLvDim[l].xy, l == 2 ? 6. : 16.);
    if (l == 0) a *= clamp(faLvDim[0].z - .5 - w, 0., 1.);
    a *= left; if (a < .004) continue;
    vec4 q; float u; faLvSkyLevel(c, faLvDim[l], faLvFirst[l], w, q, u); H += a * q; U += a * u; left -= a;
  }
  H += left; U += left;
}
float faLvShare(vec4 H, float U, vec3 N) {
  vec3 w = N * N; float t = w.x + w.z, q = inversesqrt(max(t, 1e-6)), wy = N.y > 0. ? w.y : 0.;
  vec2 s = 1. - .5 * t * (1. - abs(N.xz) * q);      // what a large flat surface facing N hides from each cube face by itself
  return min((wy * U + w.x * (N.x > 0. ? H.x : H.y) + w.z * (N.z > 0. ? H.z : H.w)) / max(wy * (.5 + .5 * N.y) + w.x * s.x + w.z * s.y, 1e-3), 1.);
}
vec3 faLvBTap(int l, vec2 c, float t) { float r = floor(t / faLvAtl.z); return textureLod(faLvBnc, (vec2(t - r * faLvAtl.z, r) * faLvAtl.xy + c) * faLvAtlPx, 0.).rgb; }
vec3 faLvBFace(int l, vec2 c, float t, float i, float j, float f) { return mix(faLvBTap(l, c, t + i), faLvBTap(l, c, t + j), f); }
vec3 faLvBounce(vec3 P, vec3 N, float h, bool round) {
  if (faLvMix.y < .5) return round ? (faLvFar[0] + faLvFar[1] + faLvFar[2] + faLvFar[3] + faLvFar[4] + faLvFar[5]) / 6. : faLvCube(faLvFar, N);
  float w = faLvLayer(faLvBH, h), left = 1.; vec3 o = vec3(0.), n2 = N * N, far = round ? (faLvFar[0] + faLvFar[1] + faLvFar[2] + faLvFar[3] + faLvFar[4] + faLvFar[5]) / 6. : faLvCube(faLvFar, N);
  for (int l = 0; l < 3; l++) {
    if (left < .004) continue;
    vec4 d = faLvBDim[l]; vec2 c = (P.xz - faLvBBox[l].xy) * faLvBBox[l].z + N.xz * .3; float a = faLvIn(c, d.xy, l == 2 ? 4. : 6.);
    if (l < 2) a *= clamp(d.z - .5 - w, 0., 1.);
    a *= left; if (a < .004) continue;
    c = clamp(c, vec2(.5), d.xy - .5); float i = floor(min(w, d.z - 1.)), j = min(i + 1., d.z - 1.), f = clamp(w - i, 0., 1.); vec3 q = vec3(0.);
    if (round) q = faLvBFace(l, c, faLvAtl.w + faLvBBox[l].w, i, j, f);
    else {
      if (n2.x > .01) q += n2.x * faLvBFace(l, c, d.w + (N.x > 0. ? 0. : d.z), i, j, f);
      if (n2.y > .01) q += n2.y * faLvBFace(l, c, d.w + (N.y > 0. ? 2. : 3.) * d.z, i, j, f);
      if (n2.z > .01) q += n2.z * faLvBFace(l, c, d.w + (N.z > 0. ? 4. : 5.) * d.z, i, j, f);
    }
    o += a * q * faLvMix.w; left -= a;
  }
  return o + left * far;
}
float faSkyVis(vec3 P, vec3 N) { vec4 H; float U; faLvSkyAt(P, N, faLvAbove(P), H, U); return faLvShare(H * H, U * U, N); }
float faGroundVis(vec3 P) { vec2 u = (P.xz - faLvGndBox.xy) * faLvGndBox.zw; vec2 g = texture(faLvGnd, u).rg; float v = mix(g.y, g.x, faLvMix.x), a = faLvIn(u, vec2(1.), .02) * faLvMix.z; return mix(1., v * v, a); }
vec3 faLampPart = vec3(0.);      // what of it came from lamps
vec3 faAmbient(vec3 P, vec3 N) {
  float h = faLvAbove(P); vec4 H; float U; faLvSkyAt(P, N, h, H, U);
  return faSkyOpen(N) * faLvShare(H * H, U * U, N) + faLvBounce(P, N, h, false) + (faLampPart = faLamps(P, N));
}
vec3 faAmbientGround(vec3 P, vec3 N) {
  float h = faLvAbove(P); vec4 H; float U; faLvSkyAt(P, N, h, H, U); H *= H; U *= U;
  vec2 u = (P.xz - faLvGndBox.xy) * faLvGndBox.zw; vec3 g = texture(faLvGnd, u).rgb; float v = mix(g.y, g.x, faLvMix.x), a = faLvIn(u, vec2(1.), .02) * faLvMix.z * (1. - smoothstep(1.5, 3., abs(h)));
  return faSkyOpen(N) * faLvShare(H, mix(U, v * v, a), N) + faLvBounce(P, N, h, false) + (faLampPart = faLvLamp * (g.b * g.b * a * max(N.y, 0.)));
}
/** Right beside a lantern the light on leaves is held: they let it through, but keep their colour instead of bleaching to white. */
vec3 faLeafHold(vec3 c) { float l = dot(c, vec3(.2126, .7152, .0722)) / .8; return c * inversesqrt(1. + l * l); }
vec3 faLeafLamp = vec3(0.);
vec3 faAmbientLeaf(vec3 P) {
  float h = faLvAbove(P); vec4 H; float U; faLvSkyAt(P, vec3(0.), h, H, U); H *= H;
  return max(faLvSH[0], 0.) * .886227 * ((U * U + .5 * (H.x + H.y + H.z + H.w)) / 3.) + faLvBounce(P, vec3(0.), h, true) + (faLeafLamp = faLampsLeaf(P));
}
#endif
`,gr=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]].map(e=>new I(...e)),_r=8,ei=Math.sin(42.4476*Math.PI/180),ti=Math.cos(42.4476*Math.PI/180),ni=e=>e.r*.2126+e.g*.7152+e.b*.0722;async function ri(e,t,n,r){let i=await d(e),a=t*n,o=new Uint16Array(a),s=new Int32Array(t),c=new Uint16Array(65536);for(let e=0;e<65536;e++)c[e]=le.toHalfFloat((e-32768)*r);for(let e=0,r=0;e<n;e++){let e=0;for(let n=0;n<t;n++,r++){let t=i[r]|i[r+a]<<8;e+=t>>>1^-(t&1),s[n]+=e,o[r]=c[s[n]+32768]}}return o}function ii(t,r={}){let i=e=>Array.from({length:e},()=>new I),a=e=>Array.from({length:e},()=>new N),o=new ne(new Uint8Array([255,255,255,255]),1,1,1);o.needsUpdate=!0;let s=new te(new Uint16Array(1),1,1,ce,A);s.needsUpdate=!0;let c=new te(new Uint8Array([255,255,0,255]),1,1);c.needsUpdate=!0;let l={faLvSky:{value:o},faLvBnc:{value:c},faLvRef:{value:s},faLvGnd:{value:c},faLvBox:{value:a(3)},faLvDim:{value:a(3)},faLvFirst:{value:i(3)},faLvBBox:{value:a(3)},faLvBDim:{value:a(3)},faLvH:{value:new N(0,1,1,0)},faLvBH:{value:new N(0,1,1,0)},faLvRefBox:{value:new N(0,0,1,1)},faLvGndBox:{value:new N(0,0,1,1)},faLvAtl:{value:new N(1,1,1,0)},faLvAtlPx:{value:new ft(1,1)},faLvMix:{value:new N(1,0,0,1)},faLvSH:{value:i(9)},faLvFar:{value:i(6)},faLvLamp:{value:e},...n},u=e=>l[e].value,d=null,f=null,m=null,h=new it,g=new I,_=new I,v=new I,y=new Map,b=0,x=[],S=null;function C(e){for(S=e;x.length;){let t=x[0];t.i||e.initRenderTarget(t.rt);let n=e.getContext(),r=e.state,i=t.parts[t.i];if(r.activeTexture(n.TEXTURE0),r.bindTexture(n.TEXTURE_2D,e.properties.get(t.rt.texture).__webglTexture),r.pixelStorei(n.UNPACK_FLIP_Y_WEBGL,!1),r.pixelStorei(n.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),r.pixelStorei(n.UNPACK_COLORSPACE_CONVERSION_WEBGL,n.NONE),r.pixelStorei(n.UNPACK_ALIGNMENT,4),r.texSubImage2D(n.TEXTURE_2D,0,0,t.i*t.n,n.RGBA,n.UNSIGNED_BYTE,i),i.close(),++t.i>=t.parts.length&&(x.shift(),t.done()),u(`faLvMix`).y>.5)return}}async function ee(e){let t={used:b};y.set(e,t);let n=m;n.pending!==void 0&&n.pending++;try{let r=await n.bin(`light/b/${e}.avif?v=${f.version}`);fe.bytes+=r.byteLength;let i=await createImageBitmap(new Blob([r],{type:`image/avif`}),{colorSpaceConversion:`none`,premultiplyAlpha:`none`}),a=i.width,o=i.height,s=Math.ceil(o/10),c=await Promise.all(Array.from({length:Math.ceil(o/s)},(e,t)=>createImageBitmap(i,0,t*s,a,Math.min(s,o-t*s),{colorSpaceConversion:`none`,premultiplyAlpha:`none`})));i.close();let l=new j(a,o,{depthBuffer:!1,generateMipmaps:!1,minFilter:T,magFilter:T,colorSpace:``});l.texture.name=`light/`+e,t.free=()=>l.dispose(),await new Promise(e=>x.push({rt:l,parts:c,n:s,i:0,done:e})),t.tex=l.texture}catch(n){console.warn(`[light] `+e+`: `+n.message),t.used=1/0}finally{n.pending!==void 0&&n.pending--}}function w(e){let t=y.get(e);if(!t)ee(e);else return t.used=Math.max(t.used,b),t.tex}function E(){let e=[...y].filter(([,e])=>e.tex&&e.used<b-120).sort((e,t)=>e[1].used-t[1].used);for(;e.length&&y.size>10;){let[t,n]=e.shift();n.free?.(),y.delete(t)}}let D=null,re=null,ie=new ae,O=new lt,k={sig:``,w:new Float32Array(24),at:-1e9};function oe(e){let t=e.bounce,n=t.levels.reduce((e,t)=>e+t.layers*6,0),r=t.levels.reduce((e,t)=>e+t.layers,0),a=Math.ceil((n+r)/t.cols),o=t.cols*t.tile[0],s=a*t.tile[1];D=new j(o,s,{format:on,type:st,depthBuffer:!1,generateMipmaps:!1,minFilter:ct,magFilter:ct,colorSpace:``}),D.texture.name=`light/bounce`,u(`faLvAtl`).set(t.tile[0],t.tile[1],t.cols,n),u(`faLvAtlPx`).set(1/o,1/s);let c=0;t.levels.forEach((e,t)=>{u(`faLvBBox`)[t].set(e.box[0],e.box[1],1/e.cell,c),u(`faLvBDim`)[t].set(e.cells[0],e.cells[1],e.layers,e.first),c+=e.layers}),u(`faLvBH`).set(t.heights.h0,1/t.heights.a,1/Math.log(t.heights.r),0);let l=Array.from({length:_r},(e,t)=>t),d=t.rows*t.tile[1];re=new he({name:`light-mix`,depthTest:!1,depthWrite:!1,toneMapped:!1,uniforms:{...Object.fromEntries(l.map(e=>[`t`+e,{value:null}])),uW:{value:i(_r)},uN:{value:0}},vertexShader:`void main(){ gl_Position = vec4(position.xy, 0., 1.); }`,fragmentShader:`precision highp int; ${l.map(e=>`uniform highp sampler2D t${e};`).join(` `)} uniform vec3 uW[${_r}]; uniform int uN;
        vec3 mixAt(ivec2 p) { vec3 c = vec3(0.), q; ${l.map(e=>`if (uN > ${e}) { q = texelFetch(t${e}, p, 0).rgb; c += uW[${e}] * q * q; }`).join(` `)} return c; }
        void main() { ivec2 p = ivec2(gl_FragCoord.xy), T = ivec2(${t.tile.join(`, `)}); int t = (p.y / T.y) * ${t.cols} + p.x / T.x; vec3 c = vec3(0.);
          if (t < ${n}) c = p.y < ${d} ? mixAt(p) : vec3(0.);
          else { t -= ${n}; int first = 0, n = 0; ${t.levels.map(e=>`if (n == 0) { if (t < ${e.layers}) { first = ${e.first}; n = ${e.layers}; } else t -= ${e.layers}; }`).join(` `)}
            if (n > 0) for (int f = 0; f < 6; f++) { int s = first + f * n + t; c += mixAt(ivec2(s % ${t.cols}, s / ${t.cols}) * T + p % T) / 6.; } }
          gl_FragColor = vec4(c, 1.); }`});let f=new rn;f.setAttribute(`position`,new _t(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3));let p=new M(f,re);p.frustumCulled=!1,ie.add(p)}function se(e){let n=t,r=e.bounce.sets,i=n.uSeason.value,a=Math.min(1,n.uSnow.value/.8),o=[[`spring`,i.x],[`summer`,i.y],[`autumn`,i.z],[`bare`,i.w]],s=new Map,c=(e,t,n)=>{if(n<=0)return;let r=s.get(e)??new I;r.x+=t.r*n,r.y+=t.g*n,r.z+=t.b*n,s.set(e,r)},l=(e,t,n,i)=>{let a=r[e].hours,o=Math.atan2(-n.x,ti*n.y+ei*n.z)*180/Math.PI,s=L.clamp((o-a[0])/(a[1]-a[0]),0,a.length-1),l=Math.min(Math.floor(s),a.length-2);c(`${e}-${l}`,i,t*(1-s+l)),c(`${e}-${l+1}`,i,t*(s-l))},u=n.uMoonE?.value,d=ni(n.uSunE.value)>(u?ni(u):0);for(let[e,t]of[...o.map(([e,t])=>[e,t*(1-a)]),[`snow`,a]])t<.004||!r[e]||(c(e+`-sky`,n.uSkyE.value,t),d?l(e,t,n.uSunDir.value,n.uSunE.value):u&&l(e,t,n.uMoonDir.value,u));return e.bounce.night&&n.uNight.value>.002&&c(`night`,{r:1,g:1,b:1},e.bounce.night.lux*n.uNits.value*n.uNight.value),[...s].map(([e,t])=>({name:e,w:t})).sort((e,t)=>t.w.y-e.w.y).slice(0,_r)}function le(e){let n=f;if(!n||!D||!re)return;let r=se(n).map(e=>({...e,tex:w(e.name)})),i=Math.max(1e-9,ni(t.uSunE.value)+ni(t.uSkyE.value)+ni(t.uMoonE?.value??{r:0,g:0,b:0}));if(r.some(e=>!e.tex)&&(u(`faLvMix`).y<.5||performance.now()-k.at<4e3))return;let a=r.filter(e=>e.tex),o=a.map(e=>e.name).join(),s=o===k.sig;a.forEach((e,t)=>e.w.toArray(ue,t*3));for(let e=0;e<a.length*3&&s;e++)s=Math.abs(ue[e]/i-k.w[e])<.004*Math.abs(k.w[e])+2e-5;if(s||o===k.sig&&performance.now()-k.at<40){u(`faLvMix`).w=i;return}let c=re.uniforms;a.forEach((e,t)=>{c[`t`+t].value=e.tex,c.uW.value[t].copy(e.w).multiplyScalar(1/i),k.w[t*3]=e.w.x/i,k.w[t*3+1]=e.w.y/i,k.w[t*3+2]=e.w.z/i}),c.uN.value=a.length,k.sig=o,k.at=performance.now();let d=e.getRenderTarget(),p=e.getActiveCubeFace(),m=e.getActiveMipmapLevel(),h=e.autoClear;e.autoClear=!1,e.setRenderTarget(D),e.render(ie,O),e.setRenderTarget(d,p,m),e.autoClear=h,l.faLvBnc.value=D.texture,u(`faLvMix`).y=1,u(`faLvMix`).w=i,E()}let ue=new Float32Array(24);function de(e,t){let n=3-t.length,r=l.faLvSky.value;e.minFilter=e.magFilter=ct,e.anisotropy=1,e.wrapS=e.wrapT=dt,e.needsUpdate=!0;for(let e=0;e<3;e++){let r=t[e-n];r?(u(`faLvBox`)[e].set(r.box[0],r.box[1],1/r.cell,1),u(`faLvDim`)[e].set(r.cells[0],r.cells[1],r.layers,r.per),u(`faLvFirst`)[e].fromArray(r.first)):u(`faLvBox`)[e].w=0}l.faLvSky.value=e,r!==o&&r.dispose()}let fe={uniforms:l,ready:0,bytes:0,async load(e){m=e;try{let t=await e.json(`light/light.json`),n=`?v=`+t.version;f=t,oe(t);let[r,i]=await Promise.all([e.bin(`light/${t.ref.file}${n}`),e.ktx2(`light/sky-lo.ktx2${n}`)]),[a,o]=t.ref.size,s=new te(await ri(r,a,o,t.ref.step),a,o,ce,A);s.minFilter=s.magFilter=ct,s.name=`light/ref`,s.needsUpdate=!0,l.faLvRef.value=s,u(`faLvRefBox`).set(t.ref.box[0],t.ref.box[1],1/t.ref.box[2],1/t.ref.box[3]),u(`faLvH`).set(t.sky.heights.h0,1/t.sky.heights.a,1/Math.log(t.sky.heights.r),0),de(i,t.sky.lo),fe.ready=1,fe.bytes+=r.byteLength,(async()=>{let r=await e.ktx2(`light/ground.ktx2${n}`);r.minFilter=ut,r.magFilter=ct,r.wrapS=r.wrapT=dt,r.needsUpdate=!0,l.faLvGnd.value=r,u(`faLvGndBox`).set(t.ground.box[0],t.ground.box[1],1/t.ground.box[2],1/t.ground.box[3]),u(`faLvMix`).z=1;{let r=await e.ktx2(`light/sky.ktx2${n}`);for(r.minFilter=r.magFilter=ct,r.anisotropy=1,r.wrapS=r.wrapT=dt;!S;)await new Promise(e=>requestAnimationFrame(e));await p(S,r,3),de(r,t.sky.levels)}fe.ready=2})().catch(e=>console.warn(`[light] fine set: `+e.message))}catch(e){console.warn(`[light] no baked light: `+e.message)}},setSky(e){d=e},update(e){b++;let n=t,r=n.uSkyE.value,i=n.uSunE.value,a=n.uSunDir.value,o=u(`faLvSH`);d?(d.coefficients.forEach((e,t)=>o[t].copy(e)),d.getIrradianceAt(gr[3],g).max(_.set(0,0,0)).multiplyScalar(1/Math.PI),o[0].addScaledVector(g,-.56419*Math.PI),o[1].addScaledVector(g,.488603*Math.PI)):(h.zero(),o.forEach(e=>e.set(0,0,0)),o[0].set(r.r,r.g,r.b).multiplyScalar(.56419),o[1].set(r.r,r.g,r.b).multiplyScalar(.488603)),u(`faLvMix`).x=n.uLeaf.value,v.set(r.r+i.r*Math.max(a.y,0),r.g+i.g*Math.max(a.y,0),r.b+i.b*Math.max(a.y,0)).multiply(g.set(.09,.1,.05).lerp(_.set(.6,.62,.66),Math.min(1,n.uSnow.value))),gr.forEach((e,t)=>{u(`faLvFar`)[t].copy(v).multiplyScalar(.5-.5*e.y)}),C(e),le(e)},dispose(){for(let e of y.values())e.free?.();y.clear(),D?.dispose(),re?.dispose();for(let e of[`faLvSky`,`faLvRef`,`faLvGnd`])l[e].value.dispose()}};return fe}var ai=`
uint uh(uvec3 v) { v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v.x ^ v.z; }
vec3 h3(ivec3 p, int n, int s) { uvec3 q = uvec3((p % n + n) % n) + uint(s) * 71u; uint a = uh(q), b = uh(q + 19u), c = uh(q + 47u); return vec3(a, b, c) / 4294967295.; }
float worley(vec3 p, int n, int s) { p *= float(n); ivec3 i = ivec3(floor(p)); vec3 f = fract(p); float m = 9.;
  for (int z = -1; z < 2; z++) for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { ivec3 o = ivec3(x, y, z); vec3 r = vec3(o) + h3(i + o, n, s) - f; m = min(m, dot(r, r)); } return 1. - clamp(sqrt(m), 0., 1.); }
float gnoise(vec3 p, int n, int s) { p *= float(n); ivec3 i = ivec3(floor(p)); vec3 f = fract(p), u = f*f*f*(f*(f*6.-15.)+10.); float v[8];
  for (int k = 0; k < 8; k++) { ivec3 o = ivec3(k & 1, (k >> 1) & 1, k >> 2); v[k] = dot(h3(i + o, n, s) * 2. - 1., f - vec3(o)); }
  return mix(mix(mix(v[0], v[1], u.x), mix(v[2], v[3], u.x), u.y), mix(mix(v[4], v[5], u.x), mix(v[6], v[7], u.x), u.y), u.z); }
float hash2(ivec2 p, ivec2 n, int s) { return h3(ivec3((p % n + n) % n, 7), 100000, s).x; }
/** Stretched value noise that still repeats: n cells across and up. */
float fibre(vec2 p, ivec2 n, int s) { p *= vec2(n); ivec2 i = ivec2(floor(p)); vec2 f = fract(p); f = f*f*f*(f*(f*6.-15.)+10.); return mix(mix(hash2(i, n, s), hash2(i + ivec2(1, 0), n, s), f.x), mix(hash2(i + ivec2(0, 1), n, s), hash2(i + ivec2(1, 1), n, s), f.x), f.y); }
float wfbm(vec3 p, int n, int s) { return worley(p, n, s) * .625 + worley(p, n * 2, s + 1) * .25 + worley(p, n * 4, s + 2) * .125; }
float gfbm(vec3 p, int n, int o, int s) { float a = 1., t = 0., k = 0.; for (int i = 0; i < o; i++) { t += a * gnoise(p, n, s + i); k += a; a *= .5; n *= 2; } return t / k; }
float rm(float x, float a, float b, float c, float d) { return c + (clamp(x, min(a, b), max(a, b)) - a) / (b - a) * (d - c); }
`,oi=`
precision highp sampler3D;
uniform sampler2D tWeather; uniform sampler3D tShape, tDetail;
uniform vec4 uCl;      // base (m above sea), thickness, cover 0..1, extinction per metre
uniform vec4 uCl2;     // stratus 0..1 (0 heaps, 1 a sheet), detail strength, size of a weather tile (m), softness of the edge
uniform vec4 uClMove;  // xz: drift so far (m), y: slow change inside the clouds (m), w: how much thinner the cover is near the hole
uniform vec4 uClHole;  // xy: centre of the clearing over the campus (m), z: radius
const float ER = 6360000.;
float sat(float x) { return clamp(x, 0., 1.); }
float remap01(float x, float a, float b) { return clamp((x - a) / (b - a), 0., 1.); }
float altitude(vec3 p) { return p.y + dot(p.xz, p.xz) / (2. * ER); }
/** Cover left of the noise at a height: x density before detail, y height in the layer. */
float cloudCover(vec3 p, float h) {
  vec2 q = p.xz - uClMove.xz; vec4 w = textureLod(tWeather, q / uCl2.z, 0.);
  float cover = uCl.z; vec2 k = (p.xz - uClHole.xy) / uClHole.z; cover -= uClMove.w * exp(-dot(k, k));
  float field = mix(w.r, w.g, uCl2.x), tall = mix(.45 + .55 * w.b, 1., uCl2.x);
  float hh = h / tall;                                              // small clouds are lower
  float round_ = mix(1. - pow(max(hh * 2. - .28, 0.) * .58, 2.2), 1. - pow(hh, 6.), uCl2.x) * smoothstep(0., mix(.05, .12, uCl2.x), h);
  return hh >= 1. ? 0. : remap01(field, 1. - cover * max(round_, 0.), 1. - cover * max(round_, 0.) + uCl2.w);
}
float cloudDensity(vec3 p, float h, float lod, bool fine) {
  float d = cloudCover(p, h); if (d <= 0.) return 0.;
  vec3 q = p - uClMove.xyz; q.xz += q.y * vec2(.22, .08);             // leaning with the wind
  float s = textureLod(tShape, q * vec3(1., 1.3, 1.) / 3300., lod).r, m = textureLod(tShape, q.zxy * vec3(1., 1., 1.2) / 1130. + .31, lod).r;
  s = s * .68 + m * .32;
  d = remap01(d, (1. - s) * mix(1.12, .8, uCl2.x), 1.); if (d <= 0.) return 0.;
  if (fine) {
    vec3 r = q + (vec3(m, s, 1. - m) - .5) * 90.;                     // curl the small stuff
    float n = textureLod(tDetail, r / 410., lod).r * .62 + textureLod(tDetail, r.yzx / 137. + .5, lod).r * .38;
    n = mix(n * n * 1.1, 1. - n, remap01(h, .08, .3));                // whips below, billows above
    d = remap01(d, n * uCl2.y * .5, 1. - .35 * uCl2.y); }
  return sat(d) * mix(.5 + .8 * h, .9, uCl2.x);
}
/** Entry and exit of a shell around the earth, for a ray that starts below it. */
float shell(float y0, float dy, float H) { float a = (1. - dy * dy) / (2. * ER), c = max(H - y0, 0.); return 2. * c / max(dy + sqrt(max(dy * dy + 4. * a * c, 0.)), 1e-5); }
`,si=`
#ifndef FA_DOME
#define FA_DOME
vec2 domeUV(vec3 d) { float e = asin(clamp(d.y, 0., 1.)) * .63661977, r = 1. - (1.35 * e - .35 * e * e); vec2 h = d.xz / max(max(abs(d.x), abs(d.z)), 1e-6); return h * r * .5 + .5; }
vec3 domeDir(vec2 uv) { vec2 p = uv * 2. - 1.; float r = max(abs(p.x), abs(p.y)), e = (1.35 - sqrt(max(1.8225 - 1.4 * (1. - r), 0.))) / .7 * 1.5707963; vec2 h = r > 1e-6 ? normalize(p) : vec2(1., 0.); return vec3(h.x * cos(e), sin(e), h.y * cos(e)); }
#endif
`,ci=`
${si}
#ifndef FA_CLOUDS
#define FA_CLOUDS
uniform sampler2D tDomeA, tDomeB, tCirrus;
uniform vec4 uDomeA, uDomeB;    // xyz: shift from now to the time and place the map was drawn from (m), w: height of the cloud body above the eye
uniform float uDomeMix;         // from A to B
uniform float uCloudsOn;
uniform vec3 uCloudSun, uCloudSky, uCloudTown; // irradiance at cloud height, and the glow of the town from below
uniform vec4 uCirrus;           // amount, drift x and z (m), height above the eye
uniform vec3 uCirrusSun;
vec3 domeTap(sampler2D t, vec2 uv) {
#ifdef FA_COARSE
  return textureLod(t, uv, 0.).rgb;
#else
  vec2 n = vec2(textureSize(t, 0)), x = uv * n - .5, f = fract(x), i = x - f, f2 = f * f, f3 = f2 * f, w0 = (1. - f) * (1. - f) * (1. - f) / 6., w1 = (4. - 6. * f2 + 3. * f3) / 6., w3 = f3 / 6., w2 = 1. - w0 - w1 - w3;
  vec2 g0 = w0 + w1, g1 = w2 + w3, a = (i - .5 + w1 / g0) / n, b = (i + 1.5 + w3 / g1) / n;
  return (textureLod(t, a, 0.).rgb * g0.x + textureLod(t, vec2(b.x, a.y), 0.).rgb * g1.x) * g0.y + (textureLod(t, vec2(a.x, b.y), 0.).rgb * g0.x + textureLod(t, b, 0.).rgb * g1.x) * g1.y;
#endif
}
vec3 domeShift(vec3 d, vec4 s) { float D = s.w / max(d.y, .035); return normalize(d * D + s.xyz); }
/** r sun term, g sky term, b transmittance, a distance in metres. */
vec4 cloudsAt(vec3 d) {
  vec2 u = domeUV(domeShift(d, uDomeA)), v = domeUV(domeShift(d, uDomeB)); vec3 c = mix(domeTap(tDomeA, u), domeTap(tDomeB, v), uDomeMix);
  float H = uDomeB.w; return vec4(c.rg, 1. - c.b, 2. * H / (d.y + sqrt(d.y * d.y + 2. * H / 6360000.)));
}
/** Cirrus: x light per unit of irradiance, y transmittance. */
vec2 cirrusAt(vec3 d, float mu) {
  if (uCirrus.x <= 0. || d.y < .01) return vec2(0., 1.);
  float D = 2. * uCirrus.w / (d.y + sqrt(d.y * d.y + 2. * uCirrus.w / 6360000.)); vec2 p = d.xz * D - uCirrus.yz;
  p = vec2(p.x * .94 + p.y * .34, p.y * .94 - p.x * .34);            // along the wind
  vec4 A = texture(tCirrus, p / 52000.), B = texture(tCirrus, p / 13500. + .37); float f = texture(tCirrus, p / 4100. + .7).g;
  float n = smoothstep(1. - uCirrus.x, 1.42 - uCirrus.x * .5, A.r * .82 + B.g * .26) * (.35 + .5 * B.g + .55 * f * B.g + .25 * B.b);
  float t = .8 * n * min(1.7, .5 / (d.y + .16)); float T = exp(-t);
  float ph = .75 * (.36 / pow(1.64 - 1.6 * mu, 1.5)) + .35; // strong forward lobe of ice
  return vec2((1. - T) * ph * .07957747 * 1.7, T);
}
#endif
`,li=`
uniform vec3 uKey, uO; uniform float uJit, uSteps; uniform vec2 uTopFade;
float hg(float mu, float g) { float k = 1. + g * g - 2. * g * mu; return (1. - g * g) / (12.56637 * k * sqrt(k)); }
float ph(float mu, float c) { return mix(hg(mu, .82 * c), hg(mu, -.22 * c), .28); }
float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
float opticalToSun(vec3 p, float lod, float j) {
  float s = 26., t = s * j, o = 0.;
  for (int i = 0; i < 7; i++) { vec3 q = p + uKey * t; float h = (altitude(q) - uCl.x) / uCl.y; if (h > 1. || h < 0.) break; o += cloudDensity(q, h, lod, i < 3) * s; t += s; s *= 1.85; }
  return o * uCl.w;
}
vec3 marchClouds(vec3 o, vec3 d, vec2 px) {
  float t0 = shell(o.y, d.y, uCl.x), t1 = min(shell(o.y, d.y, uCl.x + uCl.y), 110000.); if (t0 > 105000.) return vec3(0.);
  float mu = dot(d, uKey), ds = (t1 - t0) / uSteps, fine = ds * .38, j = fract(ign(px) + uJit), t = t0 + ds * j, T = 1., sun = 0., sky = 0.;
  float lod = clamp(log2(t0 / 9000.), 0., 3.); bool in_ = false; int miss = 0;
  for (int i = 0; i < 200; i++) {
    if (t > t1 || T < .012) break;
    vec3 p = o + d * t; float h = clamp((altitude(p) - uCl.x) / uCl.y, 0., 1.);
    float den = cloudDensity(p, h, lod, true);
    if (den <= .002) { t += in_ ? fine * 1.5 : ds; if (++miss > 5) in_ = false; continue; }
    miss = 0; if (!in_ && t > t0 + ds) { in_ = true; t -= ds * (1. - .38 * j); continue; }   // just hit one: go back and look closer
    in_ = true;
    float e = den * uCl.w, od = opticalToSun(p, lod, fract(j + float(i) * .618)), a = 1., b = 1., g = 1., s = 0.;
    for (int k = 0; k < 7; k++) { s += a * exp(-od * b) * ph(mu, g); a *= .68; b *= .48; g *= .55; }
    // Light that has wandered down through the cloud: what keeps the underside of a grey sky from being black.
    float above = (1. - h) * uCl.y * uCl.w * den * mix(.5, .6, uCl2.x); s += .3183 * .5 * max(uKey.y, .06) / (1. + .2 * (above + od));
    float sk = mix(.3, 1., sat(h * 1.15)) * mix(1., .5, sat(den * 1.5));
    float st = exp(-e * fine), w = T * (1. - st); sun += s * w; sky += sk * .3183 * w; T *= st;
    t += fine;
  }
  T = remap01(T, .012, 1.); return vec3(sun, sky, 1. - T) * (1. - smoothstep(70000., 105000., t0));
}
`,ui=9,di=class{r;size;look={base:1500,thick:1150,cover:.5,density:.035,stratus:0,detail:.7,soft:.22,cirrus:.45};uniforms;shadow={tCloudShadow:{value:null},uCloudShadow:{value:new N(0,0,1/32e3,0)},uCloudSlant:{value:new I(0,250,0)}};get shape(){return this.vol.tShape.value}fresh=0;time=0;maps=[];shadowRT=b(512,512,{format:ce,type:A});shadowAt=-1e9;march;shade;tile=0;tiles;vol;wind=new ft(.94,.33);drift=new ft;on=!1;constructor(e,t=2048,n=8){this.r=e,this.size=t,this.tiles=n*n;let r={minFilter:ct,magFilter:ct,wrapS:de,wrapT:de},i=(t,n)=>{let r=new cn(t,t,t,{format:ce,type:nn,depthBuffer:!1,minFilter:ut,magFilter:ct,generateMipmaps:!1,wrapS:de,wrapT:de});r.texture.wrapR=de;let i=new C(`cloud-noise`,`${ai}
varying vec2 vUv; uniform float uZ; void main(){ vec3 p = vec3(vUv, uZ); float v; ${n} gl_FragColor = vec4(v); }`,{uZ:{value:0}});for(let n=0;n<t;n++)i.u.uZ.value=(n+.5)/t,r.texture.generateMipmaps=n===t-1,i.render(e,r,n);return r.texture},a=(t,n)=>{let i=b(t,t,{...r,type:nn,minFilter:ut,generateMipmaps:!0});return i.texture.anisotropy=4,new C(`cloud-map`,`${ai}
varying vec2 vUv; void main(){ vec3 p = vec3(vUv, .5); vec4 v; ${n} gl_FragColor = v; }`,{}).render(e,i),i.texture},o=i(128,`float g = gfbm(p, 4, 5, 3) * 1.1 + .5, w = wfbm(p, 4, 11); v = rm(g, 0., 1., w * .75, 1.); v = clamp(rm(v, .32, 1., 0., 1.), 0., 1.) * .62 + .38 * clamp(wfbm(p, 8, 23) * 1.25 - .1, 0., 1.);`),s=i(32,`v = worley(p, 2, 5) * .5 + worley(p, 4, 6) * .3 + worley(p, 8, 7) * .2; v = clamp(v * 1.35 - .12, 0., 1.);`),c=a(512,`
      float big = gfbm(p, 3, 4, 41) * 1.3 + .5, cells = worley(p, 16, 42) * .62 + worley(p, 34, 43) * .38, mid = gfbm(p, 9, 5, 44) * 1.2 + .5;
      v.r = clamp(rm(cells, .22, .95, 0., 1.) * .62 + mid * .4 + (big - .5) * .55 - .04, 0., 1.);
      v.g = clamp(gfbm(p, 10, 6, 45) * 1.5 + .6 + (worley(p, 26, 46) - .5) * .5 + gfbm(p, 3, 2, 48) * .5, 0., 1.);
      v.b = clamp(gfbm(p, 11, 4, 47) * 1.5 + .45, 0., 1.); v.a = 1.;`),l=a(1024,`
      vec2 q = p.xy; float bend = gfbm(vec3(q, .2), 2, 2, 61), bend2 = gfbm(vec3(q, .7), 3, 2, 62);
      vec2 r = q + vec2(bend2 * .06, bend * .12); float n = 0., a = 1., k = 0.; int mx = 2, my = 6;
      for (int i = 0; i < 6; i++) { n += a * fibre(r, ivec2(mx, my), 70 + i); k += a; a *= .66; mx = mx * 3 / 2 + 1; my *= 2; }
      n /= k; float big = gfbm(vec3(q.x, q.y * 2., .1), 2, 4, 64) * 1.7 + .5;
      v.r = clamp(rm(n, .28, .75, 0., 1.) * .45 + big * .6, 0., 1.);
      float f = 0.; a = 1.; k = 0.; r = q + vec2(bend * .05, bend2 * .07); mx = 3; my = 11; for (int i = 0; i < 5; i++) { f += a * fibre(r, ivec2(mx, my), 80 + i); k += a; a *= .72; mx = mx * 3 / 2 + 1; my *= 2; }
      v.g = clamp(rm(f / k, .27, .76, 0., 1.), 0., 1.); v.b = clamp(gfbm(vec3(q, .6), 7, 5, 99) * 1.6 + .5, 0., 1.); v.a = 1.;`);this.vol={tWeather:{value:c},tShape:{value:o},tDetail:{value:s},uCl:{value:new N},uCl2:{value:new N},uClMove:{value:new N},uClHole:{value:new N(0,0,3e3,0)},uKey:{value:new I(0,1,0)},uO:{value:new I},uJit:{value:0},uSteps:{value:72}},this.march=new C(`cloud-dome`,`${oi}
${si}
${li}
varying vec2 vUv; void main(){ gl_FragColor = vec4(marchClouds(uO, domeDir(vUv), gl_FragCoord.xy), 1.); }`,this.vol),this.shade=new C(`cloud-shadow`,`${oi}
uniform vec3 uKey, uPlane; varying vec2 vUv; void main(){ vec3 o = vec3(uPlane.x + (vUv.x - .5) / uPlane.z, 250., uPlane.y + (vUv.y - .5) / uPlane.z);
      vec3 k = normalize(vec3(uKey.x, max(uKey.y, .03), uKey.z)); float t0 = shell(o.y, k.y, uCl.x), t1 = shell(o.y, k.y, uCl.x + uCl.y), ds = (t1 - t0) / 20., od = 0.;
      for (int i = 0; i < 20; i++) { vec3 p = o + k * (t0 + ds * (float(i) + .5)); float h = clamp((altitude(p) - uCl.x) / uCl.y, 0., 1.); od += cloudDensity(p, h, 1., false); }
      od *= ds * uCl.w; gl_FragColor = vec4(exp(-od * .75) + .0); }`,{...this.vol,uPlane:{value:new I}});for(let e=0;e<3;e++)this.maps.push({t:b(t,t,x),o:new I,at:0,h:1500});this.shadow.tCloudShadow.value=this.shadowRT.texture,this.uniforms={tDomeA:{value:this.maps[0].t.texture},tDomeB:{value:this.maps[1].t.texture},tCirrus:{value:l},uDomeA:{value:new N(0,0,0,1500)},uDomeB:{value:new N(0,0,0,1500)},uDomeMix:{value:0},uCloudsOn:{value:0},uCloudSun:{value:new F},uCloudSky:{value:new F},uCloudTown:{value:new F},uCirrus:{value:new N(0,0,0,8500)},uCirrusSun:{value:new F}}}params(e,t){let n=this.look,r=this.vol;r.uCl.value.set(n.base,n.thick,n.cover,n.density),r.uCl2.value.set(n.stratus,n.detail,46e3,n.soft),r.uClMove.value.set(this.drift.x,this.time*.6,this.drift.y,.22*(1-n.stratus)*L.smoothstep(n.cover,.1,.4));let i=(n.base+300-250)/Math.max(t.y,.12);r.uClHole.value.set(t.x*i,t.z*i,2600,0),r.uKey.value.copy(t),r.uO.value.copy(e)}draw(e,t,n){let r=this.maps[e].t,i=Math.sqrt(n),a=this.size/i;r.scissorTest=n>1,r.scissor.set(t%i*a,Math.floor(t/i)*a,a,a),r.viewport.set(0,0,this.size,this.size),this.march.render(this.r,r),r.scissorTest=!1}update(e,t,n,r,i,a=1){let o=this.maps,s=this.uniforms;this.time+=e;let c=this.wind.set(r.x,r.z).multiplyScalar(ui);this.drift.addScaledVector(c,e),this.on=this.look.cover>.02;let l=e=>{e.o.copy(t),e.at=this.time,e.h=Math.max(this.look.base+250-t.y,200)};if(i){let e=this.r.autoClear;this.r.autoClear=!1,this.params(t,n),this.vol.uJit.value=0,l(o[0]),this.draw(0,0,1),[o[0],o[1]]=[o[1],o[0]],l(o[0]),this.vol.uJit.value=.5,this.draw(0,0,1),this.tile=0,this.fresh++,this.r.autoClear=e}else{let e=this.r.autoClear;this.r.autoClear=!1;for(let e=0;e<a;e++)if(this.tile===0&&(this.params(t,n),l(o[2]),this.vol.uJit.value=(this.vol.uJit.value+.618)%1),this.draw(2,this.tile,this.tiles),++this.tile===this.tiles){this.tile=0;let e=o.shift();o.push(e),this.fresh++}this.r.autoClear=e}let u=(e,n)=>e.set(t.x-n.o.x-c.x*(this.time-n.at),t.y-n.o.y,t.z-n.o.z-c.y*(this.time-n.at),n.h);s.tDomeA.value=o[0].t.texture,s.tDomeB.value=o[1].t.texture,u(s.uDomeA.value,o[0]),u(s.uDomeB.value,o[1]),s.uDomeMix.value=i?.5:this.tile/this.tiles,s.uCloudsOn.value=+!!this.on,s.uCirrus.value.set(this.look.cirrus,this.drift.x*2.2,this.drift.y*2.2,8800-t.y),(i||this.time-this.shadowAt>1.5)&&this.drawShadow(t,n);let d=this.shadow.uCloudShadow.value;d.w=this.time-this.shadowAt,this.shadow.uCloudSlant.value.set(n.x/Math.max(n.y,.03),250,n.z/Math.max(n.y,.03)),d.x=this.plane.x+c.x*d.w,d.y=this.plane.y+c.y*d.w,d.w=this.open}plane=new ft;open=0;renew(){this.shadowAt=-1e9}drawShadow(e,t){if(this.tile!==0&&this.fresh===0)return;let n=this.vol,r=[n.uCl.value.clone(),n.uCl2.value.clone(),n.uClMove.value.clone(),n.uClHole.value.clone(),n.uKey.value.clone(),n.uO.value.clone()];this.params(e,t),this.shadowAt=this.time,this.plane.set(Math.round(e.x/500)*500,Math.round(e.z/500)*500),this.shade.u.uPlane.value.set(this.plane.x,this.plane.y,this.shadow.uCloudShadow.value.z),this.shade.render(this.r,this.shadowRT),[n.uCl,n.uCl2,n.uClMove,n.uClHole,n.uKey,n.uO].forEach((e,t)=>e.value.copy(r[t]))}},fi=`
#ifndef FA_CLOUD_SHADOW
#define FA_CLOUD_SHADOW
uniform sampler2D tCloudShadow; uniform vec4 uCloudShadow; uniform vec3 uCloudSlant;
float faCloudShadow(vec3 P) { vec2 q = P.xz - uCloudSlant.xz * (P.y - uCloudSlant.y); return mix(texture(tCloudShadow, clamp((q - uCloudShadow.xy) * uCloudShadow.z + .5, .002, .998)).r, 1., uCloudShadow.w); }
#endif
`;a.fa_light=hr,a.fa_shadow=y;var pi=`
#ifdef FA_PALE
uniform float uNight; float faPale = 1.;      // share of this pixel that goes grey by moonlight
#endif
uniform float uSnow, uWet, uNits, uMove, uFaMoves; uniform vec3 uWind, uMe; uniform vec4 uShadeOpt; // snow, wet, visibility, translucent
varying vec3 vFaPos; varying float vFaCloud;
float faSnowCover = 0.;   // how much of this pixel is snow
// Whole numbers in, exact on every machine: a hash of fractions differs in the last digit from one side of a grid line to the other, and shows as cracks.
uint faBits(vec2 p) { uvec2 q = uvec2(ivec2(floor(p + .5))) * uvec2(1597334673u, 3812015801u); uint h = q.x ^ q.y; h ^= h >> 15; h *= 2246822519u; h ^= h >> 13; h *= 3266489917u; return h ^ (h >> 16); }
float faHash(vec2 p) { return float(faBits(p) >> 8) * 5.9604645e-8; }
vec3 faHash3(vec2 p) { uint h = faBits(p); return vec3(h & 1023u, (h >> 10) & 1023u, (h >> 20) & 1023u) * 9.7752e-4; }
float faNoise(vec2 p) { vec2 i = floor(p), f = p - i; f = f*f*(3.-2.*f); return mix(mix(faHash(i), faHash(i+vec2(1,0)), f.x), mix(faHash(i+vec2(0,1)), faHash(i+vec2(1,1)), f.x), f.y); }
// Ice crystals that happen to mirror the light into the eye. A crystal is always about a pixel in size and round, at any angle and distance: two sizes of grid
// melt into each other. Most are faint, a few are bright, some show a colour.
vec3 faGlitter(vec3 P, vec3 N, vec3 V, vec3 L) {
  vec3 H = normalize(V + L), a = abs(N), o = vec3(0.); vec2 q = a.y > .5 ? P.xz : a.x > a.z ? P.zy : P.xy, qx = dFdx(q), qy = dFdy(q); float det = qx.x * qy.y - qx.y * qy.x; 
  float lv = max(log2(max(length(qx), length(qy)) * 2.2 / .002), 0.), l0 = floor(lv);
  for (int k = 0; k < 2; k++) {
    float c = .002 * exp2(l0 + float(k)); vec2 g = q / c, id = floor(g), key = id + (l0 + float(k)) * 37.; vec3 h = faHash3(key), r = faHash3(key + 917.);
    vec2 e = (g - id - .2 - .6 * h.xy) * c, s = vec2(e.x * qy.y - e.y * qy.x, qx.x * e.y - qx.y * e.x) / (abs(det) < 1e-12 ? 1e-12 : det);
    float m = dot(normalize(N + (r - .5) * 1.8), H);
    o += mix(vec3(1.), .5 + .5 * cos(6.283 * (h.z + vec3(0., .33, .67))), .45) * smoothstep(1., .3, length(s)) * smoothstep(.982, .999, m) * (.15 + 2.6 * r.z * r.z * r.z) * (k == 0 ? 1. - lv + l0 : lv - l0);
  }
  return o;
}
`,mi=`
// A broken normal (the rim of a flat tree, a stray texel) must not glow.
{ float l2 = dot(normal, normal); if (!(l2 > 1e-4 && l2 < 1e4)) normal = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz); else normal /= sqrt(l2); }
float faPx = max(length(dFdx(vFaPos)), length(dFdy(vFaPos)));
#ifdef FA_SNOW
if (uSnow > .001) {
  vec3 N = inverseTransformDirection(normal, viewMatrix), G = normalize(inverseTransformDirection(nonPerturbedNormal, viewMatrix)); vec2 p = vFaPos.xz;
  // It lies on everything flatter than about 50 degrees, not under eaves and dense trees, thicker in some places than in others, and its rim crumbles.
  float open = mix(1., smoothstep(.1, .5, faSkyVis(vFaPos + vec3(0., .2, 0.), vec3(0., 1., 0.))), uShadeOpt.z), near = 1. - smoothstep(.004, .03, faPx);
  float n = faNoise(p * .45) * .4 + faNoise(p * 2.3 + 7.) * .3 + faNoise(p * 9.) * .2 + faNoise(p * 41.) * .1 * near, lie = smoothstep(.36, .84, mix(G.y, N.y, .35) + (n - .45) * .5 * smoothstep(1., .9, G.y));
  float deep = uSnow * uShadeOpt.x * lie * open * 1.35 - n * .8 - .06, s = smoothstep(0., .16 + faPx * 2., deep);
  { // The rim is a small step: light catches it on one side. (Slopes are taken outside any branch, they are not defined at its edge.)
    float h = .009 * (1. - exp(-max(deep, 0.) * 4.)) + s * (.0035 * faNoise(p * 6.) + .0010 * near * faNoise(p * 31.));
    vec3 dx = dFdx(vFaPos), dy = dFdy(vFaPos), base = normalize(mix(N, G, .85 * s)), r1 = cross(dy, base), r2 = cross(base, dx); float det = dot(dx, r1);
    vec3 M = normalize(abs(det) * base - sign(det) * (dFdx(h) * r1 + dFdy(h) * r2) * near);
    normal = normalize((viewMatrix * vec4(normalize(mix(N, M, s)), 0.)).xyz);
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.86, .875, .9) * (.94 + .06 * n), s); faSnowCover = max(faSnowCover, s);
    #ifdef STANDARD
      roughnessFactor = mix(roughnessFactor, .72, s); metalnessFactor *= 1. - s;
    #endif
  }
}
#endif
#ifdef FA_WET
if (uWet > .001) {
  // Porous things drink and go dark, smooth ones only shine. Dry under a roof.
  vec3 up = inverseTransformDirection(normal, viewMatrix); float open = mix(1., smoothstep(.08, .45, faSkyVis(vFaPos, vec3(0., 1., 0.))), uShadeOpt.z), w = uWet * uShadeOpt.y * (1. - faSnowCover) * mix(.45, 1., smoothstep(-.2, .7, up.y)) * mix(.25, 1., open);
  #ifdef STANDARD
    float drink = smoothstep(.3, .8, roughnessFactor) * (1. - metalnessFactor); vec3 c = diffuseColor.rgb; diffuseColor.rgb = mix(c, pow(c, vec3(1.25)) * .72, w * drink);
    roughnessFactor = mix(roughnessFactor, mix(.34, .14, smoothstep(.6, 1., up.y)), w * .85);
  #else
    diffuseColor.rgb *= 1. - .4 * w;
  #endif
}
#endif
`,hi=`
vec3 faGN = inverseTransformDirection(nonPerturbedNormal, viewMatrix), faWN = normalize(inverseTransformDirection(normal, viewMatrix)); { float l2 = dot(faGN, faGN); faGN = l2 > 1e-4 && l2 < 1e4 ? faGN / sqrt(l2) : faWN; }
#if defined( RE_Direct )
{
  #if defined( STANDARD ) && !( NUM_SUN_LIGHTS > 0 || NUM_DIR_LIGHTS > 0 || NUM_POINT_LIGHTS > 0 || NUM_SPOT_LIGHTS > 0 )
    material.multiScatteringCompensation = 1. + material.specularColorBlended * (1. / (material.dfg.x + material.dfg.y) - 1.);
  #endif
  float faSh = vFaCloud;
  if (receiveShadow) {
    #ifdef FA_LEAF
      faSh *= faSunShadowLeaf(vFaPos);
    #else
      faSh *= faSunShadow(vFaPos, faGN);
    #endif
  }
  #ifdef FA_SHOW
    faDebug = FA_SHOW == 1 ? vec3(faDbgA == 0 || faDbgA == 3, faDbgA == 1 || faDbgA == 3 || faDbgA == 4, faDbgA == 2 || faDbgA == 4) * (.3 + .7 * faSh) : FA_SHOW == 2 ? vec3(faDbgL == 0, faDbgL == 1, faDbgL == 2) * (.3 + .7 * faSh) : vec3(faDbgW);
  #endif
  vec3 faL = normalize((viewMatrix * vec4(faKeyDir, 0.)).xyz); directLight.direction = faL; directLight.visible = true; directLight.color = faKeyE * faSh;
  RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
  #ifdef FA_LEAF
    // A leaf lets through about as much as it throws back, yellower. Brightest when you look towards the sun.
    { float back = max(-dot(geometryNormal, faL), 0.), into = max(dot(-geometryViewDir, faL), 0.); into *= into;
      reflectedLight.directDiffuse += directLight.color * back * uShadeOpt.w * (.75 + 1.1 * into * into) * RECIPROCAL_PI * pow(diffuseColor.rgb, vec3(.8)) * vec3(1.1, 1.15, .5); }
  #endif
  if (faSnowCover > .01) {
    // Light wanders inside snow: the turn from light to shade is soft, and crystals flash.
    float nl = dot(geometryNormal, faL), wrap = max((nl + .3) / 1.69, 0.) - max(nl, 0.); reflectedLight.directDiffuse += directLight.color * max(wrap, 0.) * faSnowCover * .55 * RECIPROCAL_PI * diffuseColor.rgb * vec3(.86, .94, 1.);
    if (faPx < .06) reflectedLight.directSpecular += directLight.color * faSnowCover * smoothstep(.06, .02, faPx) * 3.2 * max(nl, 0.) * faGlitter(vFaPos, faWN, normalize(cameraPosition - vFaPos), faKeyDir);
  }
}
#endif
#if defined( RE_IndirectDiffuse )
  irradiance = mix(faSkyOpen(faWN), faAmbient(vFaPos, faWN), uShadeOpt.z);
  #ifdef FA_LEAF
    irradiance += faLeafHold(faLampPart) - faLampPart;
  #endif
  { vec3 e = faAmbientLeaf(vFaPos); if (uShadeOpt.w < .99) e += faLeafHold(faLeafLamp) - faLeafLamp;      // not the grass: it lies on lit ground and has to match it
    irradiance = mix(irradiance, e, uShadeOpt.w); }
#endif`,gi=new URLSearchParams(typeof location>`u`?``:location.search),_i=gi.get(`shadows`),ea=(gi.get(`def`)??``).split(`,`).filter(Boolean).map(e=>`#define ${e.replace(`:`,` `)}
`).join(``);function ta(e,t={},n={},r){let i=new WeakSet,a=new Set;return{shade:function(o,s={}){if(i.has(o))return o;i.add(o),a.add(o),o.addEventListener(`dispose`,()=>a.delete(o));let c={value:new N(s.snow??1,s.wet??1,s.visibility??1,s.translucent??0)},l=(s.translucent??0)>0,u=s.pale??(l&&(s.translucent??0)<.99),d=s.moves??(l?.25:0),f={value:d},p=(s.snow??1)>0,m=(s.wet??1)>0;if(o.isShaderMaterial){let r=o.uniforms;for(let i of[e,t,n])for(let e in i)r[e]??=i[e];return o}let h=i=>{if(!i.fragmentShader.includes(`#include <common>`)||!i.vertexShader.includes(`#include <common>`))return;let a=r?.();Object.assign(i.uniforms,e,t,n,a,{uShadeOpt:c,uFaMoves:f}),i.vertexShader=i.vertexShader.replace(`#include <common>`,`#include <common>
varying vec3 vFaPos; varying float vFaCloud;`+(a?fi:``)).replace(`#include <project_vertex>`,`#include <project_vertex>
          vec4 faW = vec4(transformed, 1.);
          #ifdef USE_BATCHING
            faW = batchingMatrix * faW;
          #endif
          #ifdef USE_INSTANCING
            faW = instanceMatrix * faW;
          #endif
          vFaPos = (modelMatrix * faW).xyz; vFaCloud = ${a?`faCloudShadow(vFaPos)`:`1.`};`),i.fragmentShader=i.fragmentShader.replace(`#include <common>`,`#include <common>
#define FA_PIXEL gl_FragCoord.xy
${d?`#define FA_MOVES
`:``}${l?`#define FA_LEAF
`:``}${u?`#define FA_PALE
`:``}${p?`#define FA_SNOW
`:``}${m?`#define FA_WET
`:``}`+ea+(_i?`#define FA_SHOW ${_i===`levels`?1:_i===`pick`?2:3}
int faDbgA, faDbgL; float faDbgW; vec3 faDebug;
`:``)+pi+hr+y),i.fragmentShader.includes(`#include <normal_fragment_maps>`)&&i.fragmentShader.includes(`diffuseColor`)&&(i.fragmentShader=i.fragmentShader.replace(`#include <normal_fragment_maps>`,`#include <normal_fragment_maps>
`+mi),i.fragmentShader=i.fragmentShader.replace(`#include <lights_fragment_begin>`,`#include <lights_fragment_begin>
`+hi),i.fragmentShader=i.fragmentShader.replace(`#include <lights_fragment_maps>`,`#include <lights_fragment_maps>
          #if defined( RE_IndirectDiffuse )
            iblIrradiance = vec3(0.);
          #endif
          #if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
            { vec3 r = inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix); radiance *= mix(1., faSkyVis(vFaPos, r), uShadeOpt.z); }
          #endif`),i.fragmentShader=i.fragmentShader.replace(`#include <emissivemap_fragment>`,`#include <emissivemap_fragment>
totalEmissiveRadiance *= uNits;`),i.fragmentShader=i.fragmentShader.replace(`#include <opaque_fragment>`,`${_i?`outgoingLight = faDebug;`:``}
          #include <opaque_fragment>
          #ifdef OPAQUE
            #if defined( RE_IndirectDiffuse )
              gl_FragColor.a = clamp(dot(reflectedLight.indirectDiffuse, vec3(1.)) / max(dot(outgoingLight, vec3(1.)), 1e-6), 0., .996);
            #endif
          #endif
          #if defined( FA_PALE ) && defined( RE_IndirectDiffuse )
            #ifdef FA_LEAF
              #define FA_LAMPLIGHT faLeafLamp
            #else
              #define FA_LAMPLIGHT faLampPart
            #endif
            // Crowns are lit from one side; what is low or lies on the ground takes its colour back sooner.
            #define FA_KEEP uShadeOpt.w > 0. && uShadeOpt.w < .01 ? .05 : .01, uShadeOpt.w > 0. && uShadeOpt.w < .01 ? .35 : .1
            // By moonlight an eye sees no colour, and what little it sees is cool. Only near a lamp do leaves keep theirs: crowns, bushes, creeper and what lies on the ground.
            #ifdef FA_STILL_LIGHT
              #define FA_ALLLIGHT (irradiance + .5 * stSky)      // there the sky comes as single directions and is not in it
            #else
              #define FA_ALLLIGHT irradiance
            #endif
            if (uNight * faPale > 0.) { float a = dot(FA_LAMPLIGHT, vec3(.2126, .7152, .0722)), l = dot(gl_FragColor.rgb, vec3(.2126, .7152, .0722)); gl_FragColor.rgb = mix(gl_FragColor.rgb, l * vec3(.42, .48, .45), uNight * (.84 - .2 * smoothstep(0., .02, dot(faKeyE, vec3(.2126, .7152, .0722)))) * faPale * (1. - smoothstep(FA_KEEP, a / max(dot(FA_ALLLIGHT, vec3(.2126, .7152, .0722)), 1e-5)))); }
          #endif
          if (!(dot(gl_FragColor, vec4(1.)) < 6e4)) gl_FragColor = vec4(min(max(gl_FragColor.rgb, vec3(0.)), vec3(2e3)), .996); if (!(gl_FragColor.r >= 0. && gl_FragColor.g >= 0. && gl_FragColor.b >= 0.)) gl_FragColor.rgb = vec3(0.);
          #ifdef FA_LEAF
            // Leaves between the camera and the visitor's own figure thin out, so that he is never lost behind a bush. At the very end: the measuring of texture sizes above needs all its neighbours.
            if (uMe.z > .5) { vec3 a = vFaPos - cameraPosition; vec2 h = uMe.xy - cameraPosition.xz; float t = dot(a.xz, h) / max(dot(h, h), .01), k = (1. - smoothstep(.4, .85, length(a.xz - h * t))) * (1. - smoothstep(.55, 1., abs(a.y + .7 * t))) * step(-.1, t) * (1. - smoothstep(.8, .95, t)); k = max(k, 1. - smoothstep(.35, .8, length(a))); if (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) < k * .93) discard; }
          #endif
          #if defined( FA_MOVES ) && defined( RE_IndirectDiffuse )
            // Whole steps of two on top of the share of ambient light: how many pixels it crosses per frame, for the antialiasing.
            if (uMove > 0.) { float v = uMove * (uFaMoves < 0. ? -uFaMoves : uFaMoves * length(uWind.xz)) / max(vViewPosition.z, .1); gl_FragColor.a = clamp(dot(reflectedLight.indirectDiffuse, vec3(1.)) / max(dot(outgoingLight, vec3(1.)), 1e-6), 0., .996) + 2. * floor(7. * smoothstep(.05, .4, v) + .5); 
              #ifdef FA_LIMB
                if (vPMe > .5) gl_FragColor.a = pLimb();
              #endif
            }
          #endif`)),s.worldNormalUp&&(i.vertexShader=i.vertexShader.replace(`#include <beginnormal_vertex>`,`#include <beginnormal_vertex>
objectNormal = normalize((vec4(0., 1., 0., 0.) * modelMatrix).xyz);`))},g=Object.prototype.hasOwnProperty.call(o,`onBeforeCompile`)?o.onBeforeCompile.bind(o):()=>{},_=Object.prototype.hasOwnProperty.call(o,`customProgramCacheKey`)?o.customProgramCacheKey.bind(o):()=>g.toString(),v=(e,t)=>{g(e,t),h(e,t)};return Object.defineProperty(o,"onBeforeCompile",{configurable:!0,enumerable:!1,get:()=>v,set:e=>{g=e.bind(o)}}),Object.defineProperty(o,"customProgramCacheKey",{configurable:!0,enumerable:!1,get:()=>()=>`${_()}|fa2|${+!!s.worldNormalUp}${+l}${+u}${+p}${+m}${+!!d}`,set:e=>{_=e.bind(o)}}),o.needsUpdate=!0,o},materials:a}}var na=(()=>{let e=new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),t=new Float32Array([0,0,2,0,0,2]),n=new rn;return n.setAttribute(`position`,new _t(e,3)),n.setAttribute(`uv`,new _t(t,2)),n})(),ra=class e{static get fullscreenGeometry(){return na}constructor(e=`Pass`,t=new ae,n=new ie){this.name=e,this.renderer=null,this.scene=t,this.camera=n,this.screen=null,this.rtt=!0,this.needsSwap=!0,this.needsDepthBlit=!1,this.needsDepthTexture=!1,this.enabled=!0}get renderToScreen(){return!this.rtt}set renderToScreen(e){if(this.rtt===e){let t=this.fullscreenMaterial;t!==null&&(t.needsUpdate=!0),this.rtt=!e}}set mainScene(e){}set mainCamera(e){}setRenderer(e){this.renderer=e}isEnabled(){return this.enabled}setEnabled(e){this.enabled=e}get fullscreenMaterial(){return this.screen===null?null:this.screen.material}set fullscreenMaterial(t){let n=this.screen;n===null?(n=new M(e.fullscreenGeometry,t),n.frustumCulled=!1,this.scene===null&&(this.scene=new ae),this.scene.add(n),this.screen=n):n.material=t}getFullscreenMaterial(){return this.fullscreenMaterial}setFullscreenMaterial(e){this.fullscreenMaterial=e}getDepthTexture(){return null}setDepthTexture(e,t=pt){}render(e,t,n,r,i){throw Error(`Render method not implemented!`)}setSize(e,t){}initialize(e,t,n){}dispose(){for(let t of Object.keys(this)){let n=this[t];(n instanceof j||n instanceof an||n instanceof w||n instanceof e)&&this[t].dispose()}this.fullscreenMaterial!==null&&this.fullscreenMaterial.dispose()}},ia={NONE:0,DEPTH:1,CONVOLUTION:2},W={SKIP:9,SET:30,ADD:0,ALPHA:1,AVERAGE:2,COLOR:3,COLOR_BURN:4,COLOR_DODGE:5,DARKEN:6,DIFFERENCE:7,DIVIDE:8,DST:9,EXCLUSION:10,HARD_LIGHT:11,HARD_MIX:12,HUE:13,INVERT:14,INVERT_RGB:15,LIGHTEN:16,LINEAR_BURN:17,LINEAR_DODGE:18,LINEAR_LIGHT:19,LUMINOSITY:20,MULTIPLY:21,NEGATION:22,NORMAL:23,OVERLAY:24,PIN_LIGHT:25,REFLECT:26,SATURATION:27,SCREEN:28,SOFT_LIGHT:29,SRC:30,SUBTRACT:31,VIVID_LIGHT:32},aa=new Map([[W.ADD,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=dst.rgb+src.rgb;return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.ALPHA,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){return mix(dst,src,src.a*opacity);}`],[W.AVERAGE,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=(dst.rgb+src.rgb)*0.5;return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.COLOR,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 a=RGBToHSL(dst.rgb);vec3 b=RGBToHSL(src.rgb);vec3 c=HSLToRGB(vec3(b.xy,a.z));return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.COLOR_BURN,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 a=dst.rgb,b=src.rgb;vec3 c=mix(step(0.0,b)*(1.0-min(vec3(1.0),(1.0-a)/max(b,1e-9))),vec3(1.0),step(1.0,a));return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.COLOR_DODGE,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 a=dst.rgb,b=src.rgb;vec3 c=step(0.0,a)*mix(min(vec3(1.0),a/max(1.0-b,1e-9)),vec3(1.0),step(1.0,b));return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.DARKEN,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=min(dst.rgb,src.rgb);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.DIFFERENCE,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=abs(dst.rgb-src.rgb);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.DIVIDE,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=dst.rgb/max(src.rgb,1e-9);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.DST,null],[W.EXCLUSION,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=dst.rgb+src.rgb-2.0*dst.rgb*src.rgb;return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.HARD_LIGHT,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 a=min(dst.rgb,1.0);vec3 b=min(src.rgb,1.0);vec3 c=mix(2.0*a*b,1.0-2.0*(1.0-a)*(1.0-b),step(0.5,b));return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.HARD_MIX,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=step(1.0,dst.rgb+src.rgb);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.HUE,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 a=RGBToHSL(dst.rgb);vec3 b=RGBToHSL(src.rgb);vec3 c=HSLToRGB(vec3(b.x,a.yz));return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.INVERT,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=max(1.0-src.rgb,0.0);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.INVERT_RGB,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=src.rgb*max(1.0-dst.rgb,0.0);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.LIGHTEN,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=max(dst.rgb,src.rgb);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.LINEAR_BURN,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=clamp(src.rgb+dst.rgb-1.0,0.0,1.0);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.LINEAR_DODGE,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=min(dst.rgb+src.rgb,1.0);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.LINEAR_LIGHT,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=clamp(2.0*src.rgb+dst.rgb-1.0,0.0,1.0);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.LUMINOSITY,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 a=RGBToHSL(dst.rgb);vec3 b=RGBToHSL(src.rgb);vec3 c=HSLToRGB(vec3(a.xy,b.z));return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.MULTIPLY,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=dst.rgb*src.rgb;return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.NEGATION,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=max(1.0-abs(1.0-dst.rgb-src.rgb),0.0);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.NORMAL,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){return mix(dst,src,opacity);}`],[W.OVERLAY,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 a=2.0*src.rgb*dst.rgb;vec3 b=1.0-2.0*(1.0-src.rgb)*(1.0-dst.rgb);vec3 c=mix(a,b,step(0.5,dst.rgb));return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.PIN_LIGHT,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 src2=2.0*src.rgb;vec3 c=mix(mix(src2,dst.rgb,step(0.5*dst.rgb,src.rgb)),max(src2-1.0,vec3(0.0)),step(dst.rgb,src2-1.0));return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.REFLECT,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 a=min(dst.rgb*dst.rgb/max(1.0-src.rgb,1e-9),1.0);vec3 c=mix(a,src.rgb,step(1.0,src.rgb));return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.SATURATION,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 a=RGBToHSL(dst.rgb);vec3 b=RGBToHSL(src.rgb);vec3 c=HSLToRGB(vec3(a.x,b.y,a.z));return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.SCREEN,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=dst.rgb+src.rgb-min(dst.rgb*src.rgb,1.0);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.SOFT_LIGHT,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 src2=2.0*src.rgb;vec3 d=dst.rgb+(src2-1.0);vec3 w=step(0.5,src.rgb);vec3 a=dst.rgb-(1.0-src2)*dst.rgb*(1.0-dst.rgb);vec3 b=mix(d*(sqrt(dst.rgb)-dst.rgb),d*dst.rgb*((16.0*dst.rgb-12.0)*dst.rgb+3.0),w*(1.0-step(0.25,dst.rgb)));vec3 c=mix(a,b,w);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.SRC,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){return src;}`],[W.SUBTRACT,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=max(dst.rgb-src.rgb,0.0);return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`],[W.VIVID_LIGHT,`vec4 blend(const in vec4 dst,const in vec4 src,const in float opacity){vec3 c=mix(max(1.0-min((1.0-dst.rgb)/(2.0*src.rgb),1.0),0.0),min(dst.rgb/(2.0*(1.0-src.rgb)),1.0),step(0.5,src.rgb));return mix(dst,vec4(c,max(dst.a,src.a)),opacity);}`]]),oa=class extends re{constructor(e,t=1){super(),this._blendFunction=e,this.opacity=new P(t)}getOpacity(){return this.opacity.value}setOpacity(e){this.opacity.value=e}get blendFunction(){return this._blendFunction}set blendFunction(e){this._blendFunction=e,this.dispatchEvent({type:`change`})}getBlendFunction(){return this.blendFunction}setBlendFunction(e){this.blendFunction=e}getShaderCode(){return aa.get(this.blendFunction)}},sa=class extends re{constructor(e,t,{attributes:n=ia.NONE,blendFunction:r=W.NORMAL,defines:i=new Map,uniforms:a=new Map,extensions:o=null,vertexShader:s=null}={}){super(),this.name=e,this.renderer=null,this.attributes=n,this.fragmentShader=t,this.vertexShader=s,this.defines=i,this.uniforms=a,this.extensions=o,this.blendMode=new oa(r),this.blendMode.addEventListener(`change`,e=>this.setChanged()),this._inputColorSpace=en,this._outputColorSpace=``}get inputColorSpace(){return this._inputColorSpace}set inputColorSpace(e){this._inputColorSpace=e,this.setChanged()}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(e){this._outputColorSpace=e,this.setChanged()}set mainScene(e){}set mainCamera(e){}getName(){return this.name}setRenderer(e){this.renderer=e}getDefines(){return this.defines}getUniforms(){return this.uniforms}getExtensions(){return this.extensions}getBlendMode(){return this.blendMode}getAttributes(){return this.attributes}setAttributes(e){this.attributes=e,this.setChanged()}getFragmentShader(){return this.fragmentShader}setFragmentShader(e){this.fragmentShader=e,this.setChanged()}getVertexShader(){return this.vertexShader}setVertexShader(e){this.vertexShader=e,this.setChanged()}setChanged(){this.dispatchEvent({type:`change`})}setDepthTexture(e,t=pt){}update(e,t,n){}setSize(e,t){}initialize(e,t,n){}dispose(){for(let e of Object.keys(this)){let t=this[e];(t instanceof j||t instanceof an||t instanceof w||t instanceof ra)&&this[e].dispose()}}};new Float32Array([0,0]),new Float32Array([0,1,1]),new Float32Array([0,1,1,2]),new Float32Array([0,1,2,2,3]),new Float32Array([0,1,2,3,4,4,5]),new Float32Array([0,1,2,3,4,5,7,8,9,10]),Number(`187`.replace(/\D+/g,``));var ca=255/256;new Float32Array([ca/256**3,ca/256**2,ca/256,ca]),new Float32Array([ca,ca/256,ca/256**2,1/256**3]),new Float32Array([0,0,0]),new Float32Array([1,0,0]),new Float32Array([1,1,0]),new Float32Array([1,1,1]),new Float32Array([0,0,0]),new Float32Array([1,0,0]),new Float32Array([1,0,1]),new Float32Array([1,1,1]),new Float32Array([0,0,0]),new Float32Array([0,0,1]),new Float32Array([1,0,1]),new Float32Array([1,1,1]),new Float32Array([0,0,0]),new Float32Array([0,1,0]),new Float32Array([1,1,0]),new Float32Array([1,1,1]),new Float32Array([0,0,0]),new Float32Array([0,1,0]),new Float32Array([0,1,1]),new Float32Array([1,1,1]),new Float32Array([0,0,0]),new Float32Array([0,0,1]),new Float32Array([0,1,1]),new Float32Array([1,1,1]),new Float32Array([0,-.25,.25,-.125,.125,-.375,.375]),new Float32Array([0,0]),new Float32Array([.25,-.25]),new Float32Array([-.25,.25]),new Float32Array([.125,-.125]),new Float32Array([-.125,.125]),new Uint8Array([0,0]),new Uint8Array([3,0]),new Uint8Array([0,3]),new Uint8Array([3,3]),new Uint8Array([1,0]),new Uint8Array([4,0]),new Uint8Array([1,3]),new Uint8Array([4,3]),new Uint8Array([0,1]),new Uint8Array([3,1]),new Uint8Array([0,4]),new Uint8Array([3,4]),new Uint8Array([1,1]),new Uint8Array([4,1]),new Uint8Array([1,4]),new Uint8Array([4,4]),new Uint8Array([0,0]),new Uint8Array([1,0]),new Uint8Array([0,2]),new Uint8Array([1,2]),new Uint8Array([2,0]),new Uint8Array([3,0]),new Uint8Array([2,2]),new Uint8Array([3,2]),new Uint8Array([0,1]),new Uint8Array([1,1]),new Uint8Array([0,3]),new Uint8Array([1,3]),new Uint8Array([2,1]),new Uint8Array([3,1]),new Uint8Array([2,3]),new Uint8Array([3,3]),ua(0,0,0,0),new Float32Array([0,0,0,0]),ua(0,0,0,1),new Float32Array([0,0,0,1]),ua(0,0,1,0),new Float32Array([0,0,1,0]),ua(0,0,1,1),new Float32Array([0,0,1,1]),ua(0,1,0,0),new Float32Array([0,1,0,0]),ua(0,1,0,1),new Float32Array([0,1,0,1]),ua(0,1,1,0),new Float32Array([0,1,1,0]),ua(0,1,1,1),new Float32Array([0,1,1,1]),ua(1,0,0,0),new Float32Array([1,0,0,0]),ua(1,0,0,1),new Float32Array([1,0,0,1]),ua(1,0,1,0),new Float32Array([1,0,1,0]),ua(1,0,1,1),new Float32Array([1,0,1,1]),ua(1,1,0,0),new Float32Array([1,1,0,0]),ua(1,1,0,1),new Float32Array([1,1,0,1]),ua(1,1,1,0),new Float32Array([1,1,1,0]),ua(1,1,1,1),new Float32Array([1,1,1,1]);function la(e,t,n){return e+(t-e)*n}function ua(e,t,n,r){return la(la(e,t,.75),la(n,r,.75),.875)}var da=`Invariant failed`;function fa(e,t){if(!e)throw Error(da)}var pa=new I;function ma(e,t,n=new I,r){let{x:i,y:a,z:o}=e,s=t.x,c=t.y,l=t.z,u=i*i*s,d=a*a*c,f=o*o*l,p=u+d+f,m=Math.sqrt(1/p);if(!Number.isFinite(m))return;let h=pa.copy(e).multiplyScalar(m);if(p<(r?.centerTolerance??.1))return n.copy(h);let g=h.multiply(t).multiplyScalar(2),_=(1-m)*e.length()/(g.length()/2),v=0,y,b,x,S;do{_-=v,y=1/(1+_*s),b=1/(1+_*c),x=1/(1+_*l);let e=y*y,t=b*b,n=x*x,r=e*y,i=t*b,a=n*x;S=u*e+d*t+f*n-1,v=S/((u*r*s+d*i*c+f*a*l)*-2)}while(Math.abs(S)>1e-12);return n.set(i*y,a*b,o*x)}var ha=new I,ga=new I,_a=new I,eo=class{constructor(e,t,n){this.radii=new I(e,t,n)}get minimumRadius(){return Math.min(this.radii.x,this.radii.y,this.radii.z)}get maximumRadius(){return Math.max(this.radii.x,this.radii.y,this.radii.z)}get flattening(){return 1-this.minimumRadius/this.maximumRadius}get eccentricity(){return Math.sqrt(this.eccentricitySquared)}get eccentricitySquared(){let e=this.maximumRadius**2;return(e-this.minimumRadius**2)/e}reciprocalRadii(e=new I){let{x:t,y:n,z:r}=this.radii;return e.set(1/t,1/n,1/r)}reciprocalRadiiSquared(e=new I){let{x:t,y:n,z:r}=this.radii;return e.set(1/t**2,1/n**2,1/r**2)}projectOnSurface(e,t=new I,n){return ma(e,this.reciprocalRadiiSquared(),t,n)}getSurfaceNormal(e,t=new I){return t.multiplyVectors(this.reciprocalRadiiSquared(ha),e).normalize()}getEastNorthUpVectors(e,t=new I,n=new I,r=new I){this.getSurfaceNormal(e,r),t.set(-e.y,e.x,0).normalize(),n.crossVectors(r,t).normalize()}getEastNorthUpFrame(e,t=new sn){let n=ha,r=ga,i=_a;return this.getEastNorthUpVectors(e,n,r,i),t.makeBasis(n,r,i).setPosition(e)}getNorthUpEastFrame(e,t=new sn){let n=ha,r=ga,i=_a;return this.getEastNorthUpVectors(e,n,r,i),t.makeBasis(r,i,n).setPosition(e)}getIntersection(e,t=new I){let n=this.reciprocalRadii(ha),r=ga.copy(n).multiply(e.origin),i=_a.copy(n).multiply(e.direction),a=r.lengthSq(),o=i.lengthSq(),s=r.dot(i),c=s**2-o*(a-1);if(a===1)return t.copy(e.origin);if(a>1){if(s>=0||c<0)return;let n=Math.sqrt(c),r=(-s-n)/o,i=(-s+n)/o;return e.at(Math.min(r,i),t)}if(a<1){let n=s**2-o*(a-1),r=Math.sqrt(n),i=(-s+r)/o;return e.at(i,t)}if(s<0)return e.at(-s/o,t)}getOsculatingSphereCenter(e,t,n=new I){fa(this.radii.x===this.radii.y);let r=this.radii.x**2,i=this.radii.z**2,a=ha.set(e.x/r,e.y/r,e.z/i).normalize();return n.copy(a.multiplyScalar(-t).add(e))}getNormalAtHorizon(e,t,n=new I){fa(this.radii.x===this.radii.y);let r=this.radii.x**2,i=this.radii.z**2,a=e,o=t,s=(a.x*o.x+a.y*o.y)/r+a.z*o.z/i;s/=(a.x**2+a.y**2)/r+a.z**2/i;let c=ha.copy(o).multiplyScalar(-s).add(e);return n.set(c.x/r,c.y/r,c.z/i).normalize()}};eo.WGS84=new eo(6378137,6378137,6356752.314245179);var to=eo,no=new I,ro=new I,io=class e{constructor(e=0,t=0,n=0){this.longitude=e,this.latitude=t,this.height=n}set(e,t,n){return this.longitude=e,this.latitude=t,n!=null&&(this.height=n),this}clone(){return new e(this.longitude,this.latitude,this.height)}copy(e){return this.longitude=e.longitude,this.latitude=e.latitude,this.height=e.height,this}equals(e){return e.longitude===this.longitude&&e.latitude===this.latitude&&e.height===this.height}setLongitude(e){return this.longitude=e,this}setLatitude(e){return this.latitude=e,this}setHeight(e){return this.height=e,this}normalize(){return this.longitude<e.MIN_LONGITUDE&&(this.longitude+=Math.PI*2),this}setFromECEF(e,t){let n=(t?.ellipsoid??to.WGS84).reciprocalRadiiSquared(no),r=ma(e,n,ro,t);if(r==null)throw Error(`Could not project position to ellipsoid surface: ${e.toArray()}`);let i=no.multiplyVectors(r,n).normalize();this.longitude=Math.atan2(i.y,i.x),this.latitude=Math.asin(i.z);let a=no.subVectors(e,r);return this.height=Math.sign(a.dot(e))*a.length(),this}toECEF(e=new I,t){let n=t?.ellipsoid??to.WGS84,r=no.multiplyVectors(n.radii,n.radii),i=Math.cos(this.latitude),a=ro.set(i*Math.cos(this.longitude),i*Math.sin(this.longitude),Math.sin(this.latitude)).normalize();return e.multiplyVectors(r,a),e.divideScalar(Math.sqrt(a.dot(e))).add(a.multiplyScalar(this.height))}fromArray(e,t=0){return this.longitude=e[t],this.latitude=e[t+1],this.height=e[t+2],this}toArray(e=[],t=0){return e[t]=this.longitude,e[t+1]=this.latitude,e[t+2]=this.height,e}*[Symbol.iterator](){yield this.longitude,yield this.latitude,yield this.height}};io.MIN_LONGITUDE=-Math.PI,io.MAX_LONGITUDE=Math.PI,io.MIN_LATITUDE=-Math.PI/2,io.MAX_LATITUDE=Math.PI/2;var ao=io,oo=`This is not an object`,so=`This is not a Float16Array object`,co=`This constructor is not a subclass of Float16Array`,lo=`The constructor property value is not an object`,uo=`Species constructor didn't return TypedArray object`,fo=`Derived constructor created TypedArray object which was too small length`,po=`Attempting to access detached ArrayBuffer`,mo=`Cannot convert undefined or null to object`,ho=`Cannot mix BigInt and other types, use explicit conversions`,go=`@@iterator property is not callable`,_o=`Reduce of empty array with no initial value`,es=`The comparison function must be either a function or undefined`,ts=`Offset is out of bounds`;function G(e){return(t,...n)=>rs(e,t,n)}function ns(e,t){return G(ss(e,t).get)}var{apply:rs,construct:is,defineProperty:as,get:os,getOwnPropertyDescriptor:ss,getPrototypeOf:cs,has:ls,ownKeys:us,set:ds,setPrototypeOf:fs}=Reflect,ps=Proxy,{EPSILON:ms,MAX_SAFE_INTEGER:hs,isFinite:gs,isNaN:_s}=Number,{iterator:ec,species:tc,toStringTag:nc,for:rc}=Symbol,ic=Object,{create:ac,defineProperty:oc,freeze:sc,is:cc}=ic,lc=ic.prototype,uc=lc.__lookupGetter__?G(lc.__lookupGetter__):(e,t)=>{if(e==null)throw td(mo);let n=ic(e);do{let e=ss(n,t);if(e!==void 0)return dc(e,`get`)?e.get:void 0}while((n=cs(n))!==null)},dc=ic.hasOwn||G(lc.hasOwnProperty),fc=Array,pc=fc.isArray,mc=fc.prototype,hc=G(mc.join),gc=G(mc.push),_c=G(mc.toLocaleString),el=mc[ec],tl=G(el),{abs:nl,trunc:rl}=Math,il=ArrayBuffer,al=il.isView,ol=il.prototype,sl=G(ol.slice),cl=ns(ol,`byteLength`),ll=typeof SharedArrayBuffer<`u`?SharedArrayBuffer:null,ul=ll&&ns(ll.prototype,`byteLength`),dl=cs(Uint8Array),fl=dl.from,pl=dl.prototype,ml=pl[ec],hl=G(pl.keys),gl=G(pl.values),_l=G(pl.entries),eu=G(pl.set),tu=G(pl.reverse),nu=G(pl.fill),ru=G(pl.copyWithin),iu=G(pl.sort),au=G(pl.slice),ou=G(pl.subarray),su=ns(pl,`buffer`),cu=ns(pl,`byteOffset`),K=ns(pl,`length`),lu=ns(pl,nc),uu=Uint8Array,du=Uint16Array,fu=(...e)=>rs(fl,du,e),pu=Uint32Array,mu=Float32Array,hu=cs([][ec]()),gu=G(hu.next),_u=G((function*(){})().next),ed=cs(hu),td=TypeError,nd=RangeError,rd=WeakSet,id=rd.prototype,ad=G(id.add),od=G(id.has),sd=WeakMap,cd=sd.prototype,ld=G(cd.get),ud=G(cd.has),dd=G(cd.set),fd=new sd,pd=ac(null,{next:{value:function(){return gu(ld(fd,this))}},[ec]:{value:function(){return this}}});function md(e){if(e[ec]===el&&hu.next===gu)return e;let t=ac(pd);return dd(fd,t,tl(e)),t}var hd=new sd,gd=ac(ed,{next:{value:function(){return _u(ld(hd,this))},writable:!0,configurable:!0}});for(let e of us(hu))e!==`next`&&oc(gd,e,ss(hu,e));function _d(e){let t=ac(gd);return dd(hd,t,e),t}function ef(e){return typeof e==`object`&&!!e||typeof e==`function`}function tf(e){return typeof e==`object`&&!!e}function nf(e){return lu(e)!==void 0}function rf(e){let t=lu(e);return t===`BigInt64Array`||t===`BigUint64Array`}function af(e){if(ll===null)return!1;try{return ul(e),!0}catch{return!1}}function of(e){return function(e){try{return!pc(e)&&(cl(e),!0)}catch{return!1}}(e)||af(e)}function sf(e){return pc(e)?e[ec]===el&&hu.next===gu:!1}function cf(e){return nf(e)?e[ec]===ml&&hu.next===gu:!1}function lf(e){if(typeof e!=`string`)return!1;let t=+e;return e!==t+``||!gs(t)?!1:t===rl(t)}var uf=rc(`__Float16Array__`);function df(e){if(!tf(e))return!1;let t=cs(e);if(!tf(t))return!1;let n=t.constructor;if(n===void 0)return!1;if(!ef(n))throw td(lo);return ls(n,uf)}var ff=1/ms,pf=6103515625e-14,mf=65504,hf=.0009765625,gf=hf*pf,_f=hf*ff;function ep(e){let t=+e;if(!gs(t)||t===0)return t;let n=t>0?1:-1,r=nl(t);if(r<pf)return n*(r/gf+ff-ff)*gf;let i=(1+_f)*r,a=i-(i-r);return a>mf||_s(a)?1/0*n:n*a}var tp=new il(4),np=new mu(tp),rp=new pu(tp),ip=new du(512),ap=new uu(512);for(let e=0;e<256;++e){let t=e-127;t<-24?(ip[e]=0,ip[e|256]=32768,ap[e]=24,ap[e|256]=24):t<-14?(ip[e]=1024>>-t-14,ip[e|256]=1024>>-t-14|32768,ap[e]=-t-1,ap[e|256]=-t-1):t<=15?(ip[e]=t+15<<10,ip[e|256]=t+15<<10|32768,ap[e]=13,ap[e|256]=13):t<128?(ip[e]=31744,ip[e|256]=64512,ap[e]=24,ap[e|256]=24):(ip[e]=31744,ip[e|256]=64512,ap[e]=13,ap[e|256]=13)}function op(e){np[0]=ep(e);let t=rp[0],n=t>>23&511;return ip[n]+((t&8388607)>>ap[n])}var sp=new pu(2048);for(let e=1;e<1024;++e){let t=e<<13,n=0;for(;!(t&8388608);)t<<=1,n-=8388608;t&=-8388609,n+=947912704,sp[e]=t|n}for(let e=1024;e<2048;++e)sp[e]=939524096+(e-1024<<13);var cp=new pu(64);for(let e=1;e<31;++e)cp[e]=e<<23;cp[31]=0x47800000,cp[32]=0x80000000;for(let e=33;e<63;++e)cp[e]=0x80000000+(e-32<<23);cp[63]=0xc7800000;var lp=new du(64);for(let e=1;e<64;++e)e!==32&&(lp[e]=1024);function q(e){let t=e>>10;return rp[0]=sp[lp[t]+(e&1023)]+cp[t],np[0]}function up(e){let t=+e;return _s(t)||t===0?0:rl(t)}function dp(e){let t=up(e);return t<0?0:t<hs?t:hs}function fp(e,t){if(!ef(e))throw td(oo);let n=e.constructor;if(n===void 0)return t;if(!ef(n))throw td(lo);return n[tc]??t}function pp(e){if(af(e))return!1;try{return sl(e,0,0),!1}catch{}return!0}function mp(e,t){let n=_s(e),r=_s(t);if(n&&r)return 0;if(n)return 1;if(r||e<t)return-1;if(e>t)return 1;if(e===0&&t===0){let n=cc(e,0),r=cc(t,0);if(!n&&r)return-1;if(n&&!r)return 1}return 0}var hp=2,gp=new sd;function _p(e){return ud(gp,e)||!al(e)&&df(e)}function J(e){if(!_p(e))throw td(so)}function em(e,t){let n=_p(e),r=nf(e);if(!n&&!r)throw td(uo);if(typeof t==`number`&&K(n?Y(e):e)<t)throw td(fo);if(rf(e))throw td(ho)}function Y(e){let t=ld(gp,e);if(t!==void 0){if(pp(su(t)))throw td(po);return t}let n=e.buffer;if(pp(n))throw td(po);return ld(gp,is(im,[n,e.byteOffset,e.length],e.constructor))}function tm(e){let t=K(e),n=[];for(let r=0;r<t;++r)n[r]=q(e[r]);return n}var nm=new rd;for(let e of us(pl)){if(e===nc)continue;let t=ss(pl,e);dc(t,`get`)&&typeof t.get==`function`&&ad(nm,t.get)}var rm=sc({get(e,t,n){return lf(t)&&dc(e,t)?q(os(e,t)):od(nm,uc(e,t))?os(e,t):os(e,t,n)},set(e,t,n,r){return lf(t)&&dc(e,t)?ds(e,t,op(n)):ds(e,t,n,r)},getOwnPropertyDescriptor(e,t){if(lf(t)&&dc(e,t)){let n=ss(e,t);return n.value=q(n.value),n}return ss(e,t)},defineProperty(e,t,n){return lf(t)&&dc(e,t)&&dc(n,`value`)&&(n.value=op(n.value)),as(e,t,n)}}),im=class e{constructor(e,t,n){let r;if(_p(e))r=is(du,[Y(e)],new.target);else if(ef(e)&&!of(e)){let t,n;if(nf(e)){if(t=e,n=K(e),pp(su(e)))throw td(po);if(rf(e))throw td(ho);r=is(du,[new il(n*hp)],new.target)}else{let i=e[ec];if(i!=null&&typeof i!=`function`)throw td(go);i==null?(t=e,n=dp(t.length)):sf(e)?(t=e,n=e.length):(t=[...e],n=t.length),r=is(du,[n],new.target)}for(let e=0;e<n;++e)r[e]=op(t[e])}else r=is(du,arguments,new.target);let i=new ps(r,rm);return dd(gp,i,r),i}static from(t,...n){let r=this;if(!ls(r,uf))throw td(co);if(r===e){if(_p(t)&&n.length===0){let n=Y(t),r=new du(su(n),cu(n),K(n));return new e(su(au(r)))}if(n.length===0)return new e(su(fu(t,op)));let r=n[0],i=n[1];return new e(su(fu(t,function(e,...t){return op(rs(r,this,[e,...md(t)]))},i)))}let i,a,o=t[ec];if(o!=null&&typeof o!=`function`)throw td(go);if(o!=null)sf(t)?(i=t,a=t.length):cf(t)?(i=t,a=K(t)):(i=[...t],a=i.length);else{if(t==null)throw td(mo);i=ic(t),a=dp(i.length)}let s=new r(a);if(n.length===0)for(let e=0;e<a;++e)s[e]=i[e];else{let e=n[0],t=n[1];for(let n=0;n<a;++n)s[n]=rs(e,t,[i[n],n])}return s}static of(...t){let n=this;if(!ls(n,uf))throw td(co);let r=t.length;if(n===e){let n=new e(r),i=Y(n);for(let e=0;e<r;++e)i[e]=op(t[e]);return n}let i=new n(r);for(let e=0;e<r;++e)i[e]=t[e];return i}keys(){return J(this),hl(Y(this))}values(){J(this);let e=Y(this);return _d((function*(){for(let t of gl(e))yield q(t)})())}entries(){J(this);let e=Y(this);return _d((function*(){for(let[t,n]of _l(e))yield[t,q(n)]})())}at(e){J(this);let t=Y(this),n=K(t),r=up(e),i=r>=0?r:n+r;if(!(i<0||i>=n))return q(t[i])}with(t,n){J(this);let r=Y(this),i=K(r),a=up(t),o=a>=0?a:i+a,s=+n;if(o<0||o>=i)throw nd(ts);let c=new du(su(r),cu(r),K(r)),l=new e(su(au(c))),u=Y(l);return u[o]=op(s),l}map(t,...n){J(this);let r=Y(this),i=K(r),a=n[0],o=fp(r,e);if(o===e){let n=new e(i),o=Y(n);for(let e=0;e<i;++e){let n=q(r[e]);o[e]=op(rs(t,a,[n,e,this]))}return n}let s=new o(i);em(s,i);for(let e=0;e<i;++e){let n=q(r[e]);s[e]=rs(t,a,[n,e,this])}return s}filter(t,...n){J(this);let r=Y(this),i=K(r),a=n[0],o=[];for(let e=0;e<i;++e){let n=q(r[e]);rs(t,a,[n,e,this])&&gc(o,n)}let s=new(fp(r,e))(o);return em(s),s}reduce(e,...t){J(this);let n=Y(this),r=K(n),i,a;if(r===0&&t.length===0)throw td(_o);t.length===0?(i=q(n[0]),a=1):(i=t[0],a=0);for(let t=a;t<r;++t)i=e(i,q(n[t]),t,this);return i}reduceRight(e,...t){J(this);let n=Y(this),r=K(n),i,a;if(r===0&&t.length===0)throw td(_o);t.length===0?(i=q(n[r-1]),a=r-2):(i=t[0],a=r-1);for(let t=a;t>=0;--t)i=e(i,q(n[t]),t,this);return i}forEach(e,...t){J(this);let n=Y(this),r=K(n),i=t[0];for(let t=0;t<r;++t)rs(e,i,[q(n[t]),t,this])}find(e,...t){J(this);let n=Y(this),r=K(n),i=t[0];for(let t=0;t<r;++t){let r=q(n[t]);if(rs(e,i,[r,t,this]))return r}}findIndex(e,...t){J(this);let n=Y(this),r=K(n),i=t[0];for(let t=0;t<r;++t)if(rs(e,i,[q(n[t]),t,this]))return t;return-1}findLast(e,...t){J(this);let n=Y(this),r=K(n),i=t[0];for(let t=r-1;t>=0;--t){let r=q(n[t]);if(rs(e,i,[r,t,this]))return r}}findLastIndex(e,...t){J(this);let n=Y(this),r=K(n),i=t[0];for(let t=r-1;t>=0;--t)if(rs(e,i,[q(n[t]),t,this]))return t;return-1}every(e,...t){J(this);let n=Y(this),r=K(n),i=t[0];for(let t=0;t<r;++t)if(!rs(e,i,[q(n[t]),t,this]))return!1;return!0}some(e,...t){J(this);let n=Y(this),r=K(n),i=t[0];for(let t=0;t<r;++t)if(rs(e,i,[q(n[t]),t,this]))return!0;return!1}set(e,...t){J(this);let n=Y(this),r=up(t[0]);if(r<0)throw nd(ts);if(e==null)throw td(mo);if(rf(e))throw td(ho);if(_p(e))return eu(Y(this),Y(e),r);if(nf(e)&&pp(su(e)))throw td(po);let i=K(n),a=ic(e),o=dp(a.length);if(r===1/0||o+r>i)throw nd(ts);for(let e=0;e<o;++e)n[e+r]=op(a[e])}reverse(){return J(this),tu(Y(this)),this}toReversed(){J(this);let t=Y(this),n=new du(su(t),cu(t),K(t)),r=new e(su(au(n)));return tu(Y(r)),r}fill(e,...t){return J(this),nu(Y(this),op(e),...md(t)),this}copyWithin(e,t,...n){return J(this),ru(Y(this),e,t,...md(n)),this}sort(e){J(this);let t=Y(this),n=e===void 0?mp:e;return iu(t,(e,t)=>n(q(e),q(t))),this}toSorted(t){J(this);let n=Y(this);if(t!==void 0&&typeof t!=`function`)throw new td(es);let r=t===void 0?mp:t,i=new du(su(n),cu(n),K(n)),a=new e(su(au(i)));return iu(Y(a),(e,t)=>r(q(e),q(t))),a}slice(t,n){J(this);let r=Y(this),i=fp(r,e);if(i===e){let i=new du(su(r),cu(r),K(r));return new e(su(au(i,t,n)))}let a=K(r),o=up(t),s=n===void 0?a:up(n),c,l;c=o===-1/0?0:o<0?a+o>0?a+o:0:a<o?a:o,l=s===-1/0?0:s<0?a+s>0?a+s:0:a<s?a:s;let u=l-c>0?l-c:0,d=new i(u);if(em(d,u),u===0)return d;if(pp(su(r)))throw td(po);let f=0;for(;c<l;)d[f]=q(r[c]),++c,++f;return d}subarray(t,n){J(this);let r=Y(this),i=fp(r,e),a=ou(new du(su(r),cu(r),K(r)),t,n),o=new i(su(a),cu(a),K(a));return em(o),o}indexOf(e,...t){J(this);let n=Y(this),r=K(n),i=up(t[0]);if(i===1/0)return-1;i<0&&(i+=r)<0&&(i=0);for(let t=i;t<r;++t)if(dc(n,t)&&q(n[t])===e)return t;return-1}lastIndexOf(e,...t){J(this);let n=Y(this),r=K(n),i=t.length>=1?up(t[0]):r-1;if(i===-1/0)return-1;i>=0?i=i<r-1?i:r-1:i+=r;for(let t=i;t>=0;--t)if(dc(n,t)&&q(n[t])===e)return t;return-1}includes(e,...t){J(this);let n=Y(this),r=K(n),i=up(t[0]);if(i===1/0)return!1;i<0&&(i+=r)<0&&(i=0);let a=_s(e);for(let t=i;t<r;++t){let r=q(n[t]);if(a&&_s(r)||r===e)return!0}return!1}join(e){return J(this),hc(tm(Y(this)),e)}toLocaleString(...e){return J(this),_c(tm(Y(this)),...md(e))}get[nc](){if(_p(this))return`Float16Array`}};oc(im,`BYTES_PER_ELEMENT`,{value:hp}),oc(im,uf,{}),fs(im,dl);var am=im.prototype;oc(am,`BYTES_PER_ELEMENT`,{value:hp}),oc(am,ec,{value:am.values,writable:!0,configurable:!0}),fs(am,pl);var om=L.clamp;L.euclideanModulo,L.inverseLerp,L.lerp;var sm=L.degToRad;L.radToDeg,L.isPowerOfTwo,L.ceilPowerOfTwo,L.floorPowerOfTwo,L.normalize;function cm(e,t,n,r=0,i=1){return L.mapLinear(e,t,n,r,i)}function lm(e){return Math.min(Math.max(e,0),1)}function um(e){return(t,n)=>{t instanceof an?Object.defineProperty(t,n,{enumerable:!0,get(){return this.defines?.[e]!=null},set(t){t!==this[n]&&(t?(this.defines??={},this.defines[e]=`1`):delete this.defines?.[e],this.needsUpdate=!0)}}):Object.defineProperty(t,n,{enumerable:!0,get(){return this.defines.has(e)},set(t){t!==this[n]&&(t?this.defines.set(e,`1`):this.defines.delete(e),this.setChanged())}})}}function dm(e){return typeof e==`number`?Math.floor(e):typeof e==`string`?parseInt(e,10):typeof e==`boolean`?+e:0}var fm=class e{constructor(e=0,t=0,n=0,r=0){this.west=e,this.south=t,this.east=n,this.north=r}get width(){let e=this.east;return e<this.west&&(e+=Math.PI*2),e-this.west}get height(){return this.north-this.south}set(e,t,n,r){return this.west=e,this.south=t,this.east=n,this.north=r,this}clone(){return new e(this.west,this.south,this.east,this.north)}copy(e){return this.west=e.west,this.south=e.south,this.east=e.east,this.north=e.north,this}equals(e){return e.west===this.west&&e.south===this.south&&e.east===this.east&&e.north===this.north}at(e,t,n=new ao){return n.set(this.west+(this.east-this.west)*e,this.north+(this.south-this.north)*t)}fromArray(e,t=0){return this.west=e[t],this.south=e[t+1],this.east=e[t+2],this.north=e[t+3],this}toArray(e=[],t=0){return e[t]=this.west,e[t+1]=this.south,e[t+2]=this.east,e[t+3]=this.north,e}*[Symbol.iterator](){yield this.west,yield this.south,yield this.east,yield this.north}};fm.MAX=new fm(ao.MIN_LONGITUDE,ao.MIN_LATITUDE,ao.MAX_LONGITUDE,ao.MAX_LATITUDE);var pm=/^[ \t]*#include +"([\w\d./]+)"/gm;function mm(e,t){return e.replace(pm,(e,n)=>{let r=n.split(`/`).reduce((e,t)=>typeof e!=`string`&&e!=null?e[t]:void 0,t);if(typeof r!=`string`)throw Error(`Could not find include for ${n}.`);return mm(r,t)})}var hm=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*(?:i\s*\+\+|\+\+\s*i)\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function gm(e,t,n,r){let i=``;for(let e=parseInt(t,10);e<parseInt(n,10);++e)i+=r.replace(/\[\s*i\s*\]/g,`[${e}]`).replace(/UNROLLED_LOOP_INDEX/g,`${e}`);return i}function _m(e){return e.replace(hm,gm)}var eh=`// Reference: https://github.com/mrdoob/three.js/blob/r171/examples/jsm/csm/CSMShader.js

#ifndef SHADOW_CASCADE_COUNT
#error "SHADOW_CASCADE_COUNT macro must be defined."
#endif // SHADOW_CASCADE_COUNT

int getCascadeIndex(
  const mat4 viewMatrix,
  const vec3 worldPosition,
  const vec2 intervals[SHADOW_CASCADE_COUNT],
  const float near,
  const float far
) {
  vec4 viewPosition = viewMatrix * vec4(worldPosition, 1.0);
  float depth = viewZToOrthographicDepth(viewPosition.z, near, far);
  vec2 interval;
  #pragma unroll_loop_start
  for (int i = 0; i < 4; ++i) {
    #if UNROLLED_LOOP_INDEX < SHADOW_CASCADE_COUNT
    interval = intervals[i];
    if (depth >= interval.x && depth < interval.y) {
      return UNROLLED_LOOP_INDEX;
    }
    #endif // UNROLLED_LOOP_INDEX < SHADOW_CASCADE_COUNT
  }
  #pragma unroll_loop_end
  return SHADOW_CASCADE_COUNT - 1;
}

int getFadedCascadeIndex(
  const mat4 viewMatrix,
  const vec3 worldPosition,
  const vec2 intervals[SHADOW_CASCADE_COUNT],
  const float near,
  const float far,
  const float jitter
) {
  vec4 viewPosition = viewMatrix * vec4(worldPosition, 1.0);
  float depth = viewZToOrthographicDepth(viewPosition.z, near, far);

  vec2 interval;
  float intervalCenter;
  float closestEdge;
  float margin;
  int nextIndex = -1;
  int prevIndex = -1;
  float alpha;

  #pragma unroll_loop_start
  for (int i = 0; i < 4; ++i) {
    #if UNROLLED_LOOP_INDEX < SHADOW_CASCADE_COUNT
    interval = intervals[i];
    intervalCenter = (interval.x + interval.y) * 0.5;
    closestEdge = depth < intervalCenter ? interval.x : interval.y;
    margin = closestEdge * closestEdge * 0.5;
    interval += margin * vec2(-0.5, 0.5);

    #if UNROLLED_LOOP_INDEX < SHADOW_CASCADE_COUNT - 1
    if (depth >= interval.x && depth < interval.y) {
      prevIndex = nextIndex;
      nextIndex = UNROLLED_LOOP_INDEX;
      alpha = saturate(min(depth - interval.x, interval.y - depth) / margin);
    }
    #else // UNROLLED_LOOP_INDEX < SHADOW_CASCADE_COUNT - 1
    // Don't fade out the last cascade.
    if (depth >= interval.x) {
      prevIndex = nextIndex;
      nextIndex = UNROLLED_LOOP_INDEX;
      alpha = saturate((depth - interval.x) / margin);
    }
    #endif // UNROLLED_LOOP_INDEX < SHADOW_CASCADE_COUNT - 1
    #endif // UNROLLED_LOOP_INDEX < SHADOW_CASCADE_COUNT
  }
  #pragma unroll_loop_end

  return jitter <= alpha
    ? nextIndex
    : prevIndex;
}
`,th=`// cSpell:words logdepthbuf

#ifdef DEPTH_PACKING
float readDepthValue(const sampler2D depthBuffer, const vec2 uv) {
  #if DEPTH_PACKING == 3201
  return unpackRGBAToDepth(texture(depthBuffer, uv));
  #else // DEPTH_PACKING == 3201
  return texture(depthBuffer, uv).r;
  #endif // DEPTH_PACKING == 3201
}
#endif // DEPTH_PACKING

float reverseLogDepth(const float depth, const float near, const float far) {
  #if defined(USE_LOGDEPTHBUF) || defined(USE_LOGARITHMIC_DEPTH_BUFFER)
  float d = pow(2.0, depth * log2(far + 1.0)) - 1.0;
  float a = far / (far - near);
  float b = far * near / (near - far);
  return a + b / d;
  #else // defined(USE_LOGARITHMIC_DEPTH_BUFFER) || defined(USE_LOGARITHMIC_DEPTH_BUFFER)
  return depth;
  #endif // defined(USE_LOGARITHMIC_DEPTH_BUFFER) || defined(USE_LOGARITHMIC_DEPTH_BUFFER)
}

float linearizeDepth(const float depth, const float near, const float far) {
  float ndc = depth * 2.0 - 1.0;
  return 2.0 * near * far / (far + near - ndc * (far - near));
}
`,nh=`// Reference: https://advances.realtimerendering.com/s2014/index.html#_NEXT_GENERATION_POST

float interleavedGradientNoise(const vec2 coord) {
  const vec3 magic = vec3(0.06711056, 0.00583715, 52.9829189);
  return fract(magic.z * fract(dot(coord, magic.xy)));
}
`,rh=`#if !defined(saturate)
#define saturate(a) clamp(a, 0.0, 1.0)
#endif // !defined(saturate)

float remap(const float x, const float min1, const float max1, const float min2, const float max2) {
  return min2 + (x - min1) / (max1 - min1) * (max2 - min2);
}

vec2 remap(const vec2 x, const vec2 min1, const vec2 max1, const vec2 min2, const vec2 max2) {
  return min2 + (x - min1) / (max1 - min1) * (max2 - min2);
}

vec3 remap(const vec3 x, const vec3 min1, const vec3 max1, const vec3 min2, const vec3 max2) {
  return min2 + (x - min1) / (max1 - min1) * (max2 - min2);
}

vec4 remap(const vec4 x, const vec4 min1, const vec4 max1, const vec4 min2, const vec4 max2) {
  return min2 + (x - min1) / (max1 - min1) * (max2 - min2);
}

float remapClamped(
  const float x,
  const float min1,
  const float max1,
  const float min2,
  const float max2
) {
  return clamp(min2 + (x - min1) / (max1 - min1) * (max2 - min2), min2, max2);
}

vec2 remapClamped(
  const vec2 x,
  const vec2 min1,
  const vec2 max1,
  const vec2 min2,
  const vec2 max2
) {
  return clamp(min2 + (x - min1) / (max1 - min1) * (max2 - min2), min2, max2);
}

vec3 remapClamped(
  const vec3 x,
  const vec3 min1,
  const vec3 max1,
  const vec3 min2,
  const vec3 max2
) {
  return clamp(min2 + (x - min1) / (max1 - min1) * (max2 - min2), min2, max2);
}

vec4 remapClamped(
  const vec4 x,
  const vec4 min1,
  const vec4 max1,
  const vec4 min2,
  const vec4 max2
) {
  return clamp(min2 + (x - min1) / (max1 - min1) * (max2 - min2), min2, max2);
}

// Implicitly remap to 0 and 1
float remap(const float x, const float min1, const float max1) {
  return (x - min1) / (max1 - min1);
}

vec2 remap(const vec2 x, const vec2 min1, const vec2 max1) {
  return (x - min1) / (max1 - min1);
}

vec3 remap(const vec3 x, const vec3 min1, const vec3 max1) {
  return (x - min1) / (max1 - min1);
}

vec4 remap(const vec4 x, const vec4 min1, const vec4 max1) {
  return (x - min1) / (max1 - min1);
}

float remapClamped(const float x, const float min1, const float max1) {
  return saturate((x - min1) / (max1 - min1));
}

vec2 remapClamped(const vec2 x, const vec2 min1, const vec2 max1) {
  return saturate((x - min1) / (max1 - min1));
}

vec3 remapClamped(const vec3 x, const vec3 min1, const vec3 max1) {
  return saturate((x - min1) / (max1 - min1));
}

vec4 remapClamped(const vec4 x, const vec4 min1, const vec4 max1) {
  return saturate((x - min1) / (max1 - min1));
}
`,ih=`// Reference: https://jcgt.org/published/0003/02/01/paper.pdf

vec2 signNotZero(vec2 v) {
  return vec2(v.x >= 0.0 ? 1.0 : -1.0, v.y >= 0.0 ? 1.0 : -1.0);
}

vec2 packNormalToVec2(vec3 v) {
  vec2 p = v.xy * (1.0 / (abs(v.x) + abs(v.y) + abs(v.z)));
  return v.z <= 0.0
    ? (1.0 - abs(p.yx)) * signNotZero(p)
    : p;
}

vec3 unpackVec2ToNormal(vec2 e) {
  vec3 v = vec3(e.xy, 1.0 - abs(e.x) - abs(e.y));
  if (v.z < 0.0) {
    v.xy = (1.0 - abs(v.yx)) * signNotZero(v.xy);
  }
  return normalize(v);
}
`,ah=`float raySphereFirstIntersection(
  const vec3 origin,
  const vec3 direction,
  const vec3 center,
  const float radius
) {
  vec3 a = origin - center;
  float b = 2.0 * dot(direction, a);
  float c = dot(a, a) - radius * radius;
  float discriminant = b * b - 4.0 * c;
  return discriminant < 0.0
    ? -1.0
    : (-b - sqrt(discriminant)) * 0.5;
}

float raySphereFirstIntersection(const vec3 origin, const vec3 direction, const float radius) {
  return raySphereFirstIntersection(origin, direction, vec3(0.0), radius);
}

vec4 raySphereFirstIntersection(
  const vec3 origin,
  const vec3 direction,
  const vec3 center,
  const vec4 radius
) {
  vec3 a = origin - center;
  float b = 2.0 * dot(direction, a);
  vec4 c = dot(a, a) - radius * radius;
  vec4 discriminant = b * b - 4.0 * c;
  vec4 mask = step(discriminant, vec4(0.0));
  return mix((-b - sqrt(max(vec4(0.0), discriminant))) * 0.5, vec4(-1.0), mask);
}

vec4 raySphereFirstIntersection(const vec3 origin, const vec3 direction, const vec4 radius) {
  return raySphereFirstIntersection(origin, direction, vec3(0.0), radius);
}

float raySphereSecondIntersection(
  const vec3 origin,
  const vec3 direction,
  const vec3 center,
  const float radius
) {
  vec3 a = origin - center;
  float b = 2.0 * dot(direction, a);
  float c = dot(a, a) - radius * radius;
  float discriminant = b * b - 4.0 * c;
  return discriminant < 0.0
    ? -1.0
    : (-b + sqrt(discriminant)) * 0.5;
}

float raySphereSecondIntersection(const vec3 origin, const vec3 direction, const float radius) {
  return raySphereSecondIntersection(origin, direction, vec3(0.0), radius);
}

vec4 raySphereSecondIntersection(
  const vec3 origin,
  const vec3 direction,
  const vec3 center,
  const vec4 radius
) {
  vec3 a = origin - center;
  float b = 2.0 * dot(direction, a);
  vec4 c = dot(a, a) - radius * radius;
  vec4 discriminant = b * b - 4.0 * c;
  vec4 mask = step(discriminant, vec4(0.0));
  return mix((-b + sqrt(max(vec4(0.0), discriminant))) * 0.5, vec4(-1.0), mask);
}

vec4 raySphereSecondIntersection(const vec3 origin, const vec3 direction, const vec4 radius) {
  return raySphereSecondIntersection(origin, direction, vec3(0.0), radius);
}

void raySphereIntersections(
  const vec3 origin,
  const vec3 direction,
  const vec3 center,
  const float radius,
  out float intersection1,
  out float intersection2
) {
  vec3 a = origin - center;
  float b = 2.0 * dot(direction, a);
  float c = dot(a, a) - radius * radius;
  float discriminant = b * b - 4.0 * c;
  if (discriminant < 0.0) {
    intersection1 = -1.0;
    intersection2 = -1.0;
    return;
  } else {
    float Q = sqrt(discriminant);
    intersection1 = (-b - Q) * 0.5;
    intersection2 = (-b + Q) * 0.5;
  }
}

void raySphereIntersections(
  const vec3 origin,
  const vec3 direction,
  const float radius,
  out float intersection1,
  out float intersection2
) {
  raySphereIntersections(origin, direction, vec3(0.0), radius, intersection1, intersection2);
}

void raySphereIntersections(
  const vec3 origin,
  const vec3 direction,
  const vec3 center,
  const vec4 radius,
  out vec4 intersection1,
  out vec4 intersection2
) {
  vec3 a = origin - center;
  float b = 2.0 * dot(direction, a);
  vec4 c = dot(a, a) - radius * radius;
  vec4 discriminant = b * b - 4.0 * c;
  vec4 mask = step(discriminant, vec4(0.0));
  vec4 Q = sqrt(max(vec4(0.0), discriminant));
  intersection1 = mix((-b - Q) * 0.5, vec4(-1.0), mask);
  intersection2 = mix((-b + Q) * 0.5, vec4(-1.0), mask);
}

void raySphereIntersections(
  const vec3 origin,
  const vec3 direction,
  const vec4 radius,
  out vec4 intersection1,
  out vec4 intersection2
) {
  raySphereIntersections(origin, direction, vec3(0.0), radius, intersection1, intersection2);
}
`,oh=`vec3 screenToView(
  const vec2 uv,
  const float depth,
  const float viewZ,
  const mat4 projectionMatrix,
  const mat4 inverseProjectionMatrix
) {
  vec4 clip = vec4(vec3(uv, depth) * 2.0 - 1.0, 1.0);
  float clipW = projectionMatrix[2][3] * viewZ + projectionMatrix[3][3];
  clip *= clipW;
  return (inverseProjectionMatrix * clip).xyz;
}
`,sh=`// Reference: https://www.gamedev.net/tutorials/programming/graphics/contact-hardening-soft-shadows-made-fast-r4906/

vec2 vogelDisk(const int index, const int sampleCount, const float phi) {
  const float goldenAngle = 2.39996322972865332;
  float r = sqrt(float(index) + 0.5) / sqrt(float(sampleCount));
  float theta = float(index) * goldenAngle + phi;
  return r * vec2(cos(theta), sin(theta));
}
`,ch=.001,lh=new I;function uh(e,t,n,r){let i=n.projectOnSurface(e,lh);return i==null?r.setScalar(0):n.getOsculatingSphereCenter(i,t,r).negate()}typeof window<`u`&&window.requestIdleCallback!=null&&window.requestIdleCallback;var dh=`// Based on: https://github.com/ebruneton/precomputed_atmospheric_scattering/blob/master/atmosphere/functions.glsl

/**
 * Copyright (c) 2017 Eric Bruneton
 * All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 * 1. Redistributions of source code must retain the above copyright
 *    notice, this list of conditions and the following disclaimer.
 * 2. Redistributions in binary form must reproduce the above copyright
 *    notice, this list of conditions and the following disclaimer in the
 *    documentation and/or other materials provided with the distribution.
 * 3. Neither the name of the copyright holders nor the names of its
 *    contributors may be used to endorse or promote products derived from
 *    this software without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
 * AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
 * IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
 * ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE
 * LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
 * CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
 * SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
 * INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
 * CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
 * ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF
 * THE POSSIBILITY OF SUCH DAMAGE.
 *
 * Precomputed Atmospheric Scattering
 * Copyright (c) 2008 INRIA
 * All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 * 1. Redistributions of source code must retain the above copyright
 *    notice, this list of conditions and the following disclaimer.
 * 2. Redistributions in binary form must reproduce the above copyright
 *    notice, this list of conditions and the following disclaimer in the
 *    documentation and/or other materials provided with the distribution.
 * 3. Neither the name of the copyright holders nor the names of its
 *    contributors may be used to endorse or promote products derived from
 *    this software without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
 * AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
 * IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
 * ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE
 * LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
 * CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
 * SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
 * INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
 * CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
 * ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF
 * THE POSSIBILITY OF SUCH DAMAGE.
 */

Number ClampCosine(const Number mu) {
  return clamp(mu, Number(-1.0), Number(1.0));
}

Length ClampDistance(const Length d) {
  return max(d, 0.0 * m);
}

Length ClampRadius(const AtmosphereParameters atmosphere, const Length r) {
  return clamp(r, atmosphere.bottom_radius, atmosphere.top_radius);
}

Length SafeSqrt(const Area a) {
  return sqrt(max(a, 0.0 * m2));
}

Length DistanceToTopAtmosphereBoundary(const AtmosphereParameters atmosphere,
    const Length r, const Number mu) {
  assert(r <= atmosphere.top_radius);
  assert(mu >= -1.0 && mu <= 1.0);
  Area discriminant = r * r * (mu * mu - 1.0) +
      atmosphere.top_radius * atmosphere.top_radius;
  return ClampDistance(-r * mu + SafeSqrt(discriminant));
}

Length DistanceToBottomAtmosphereBoundary(const AtmosphereParameters atmosphere,
    const Length r, const Number mu) {
  assert(r >= atmosphere.bottom_radius);
  assert(mu >= -1.0 && mu <= 1.0);
  Area discriminant = r * r * (mu * mu - 1.0) +
      atmosphere.bottom_radius * atmosphere.bottom_radius;
  return ClampDistance(-r * mu - SafeSqrt(discriminant));
}

bool RayIntersectsGround(const AtmosphereParameters atmosphere,
    const Length r, const Number mu) {
  assert(r >= atmosphere.bottom_radius);
  assert(mu >= -1.0 && mu <= 1.0);
  return mu < 0.0 && r * r * (mu * mu - 1.0) +
      atmosphere.bottom_radius * atmosphere.bottom_radius >= 0.0 * m2;
}

Number GetTextureCoordFromUnitRange(const Number x, const int texture_size) {
  return 0.5 / Number(texture_size) + x * (1.0 - 1.0 / Number(texture_size));
}

vec2 GetTransmittanceTextureUvFromRMu(const AtmosphereParameters atmosphere,
    const Length r, const Number mu) {
  assert(r >= atmosphere.bottom_radius && r <= atmosphere.top_radius);
  assert(mu >= -1.0 && mu <= 1.0);
  // Distance to top atmosphere boundary for a horizontal ray at ground level.
  Length H = sqrt(atmosphere.top_radius * atmosphere.top_radius -
      atmosphere.bottom_radius * atmosphere.bottom_radius);
  // Distance to the horizon.
  Length rho =
      SafeSqrt(r * r - atmosphere.bottom_radius * atmosphere.bottom_radius);
  // Distance to the top atmosphere boundary for the ray (r,mu), and its minimum
  // and maximum values over all mu - obtained for (r,1) and (r,mu_horizon).
  Length d = DistanceToTopAtmosphereBoundary(atmosphere, r, mu);
  Length d_min = atmosphere.top_radius - r;
  Length d_max = rho + H;
  Number x_mu = (d - d_min) / (d_max - d_min);
  Number x_r = rho / H;
  return vec2(GetTextureCoordFromUnitRange(x_mu, TRANSMITTANCE_TEXTURE_WIDTH),
              GetTextureCoordFromUnitRange(x_r, TRANSMITTANCE_TEXTURE_HEIGHT));
}

DimensionlessSpectrum GetTransmittanceToTopAtmosphereBoundary(
    const AtmosphereParameters atmosphere,
    const TransmittanceTexture transmittance_texture,
    const Length r, const Number mu) {
  assert(r >= atmosphere.bottom_radius && r <= atmosphere.top_radius);
  vec2 uv = GetTransmittanceTextureUvFromRMu(atmosphere, r, mu);
  // @shotamatsuda: Added for the precomputation stage in half-float precision.
  #ifdef TRANSMITTANCE_PRECISION_LOG
  // Manually interpolate the transmittance instead of the optical depth.
  const vec2 size = vec2(TRANSMITTANCE_TEXTURE_WIDTH, TRANSMITTANCE_TEXTURE_HEIGHT);
  const vec3 texel_size = vec3(1.0 / size, 0.0);
  vec2 coord = (uv * size) - 0.5;
  vec2 i = (floor(coord) + 0.5) * texel_size.xy;
  vec2 f = fract(coord);
  vec4 t1 = exp(-texture(transmittance_texture, i));
  vec4 t2 = exp(-texture(transmittance_texture, i + texel_size.xz));
  vec4 t3 = exp(-texture(transmittance_texture, i + texel_size.zy));
  vec4 t4 = exp(-texture(transmittance_texture, i + texel_size.xy));
  return DimensionlessSpectrum(mix(mix(t1, t2, f.x), mix(t3, t4, f.x), f.y));
  #else // TRANSMITTANCE_PRECISION_LOG
  return DimensionlessSpectrum(texture(transmittance_texture, uv));
  #endif // TRANSMITTANCE_PRECISION_LOG
}

DimensionlessSpectrum GetTransmittance(
    const AtmosphereParameters atmosphere,
    const TransmittanceTexture transmittance_texture,
    const Length r, const Number mu, const Length d,
    const bool ray_r_mu_intersects_ground) {
  assert(r >= atmosphere.bottom_radius && r <= atmosphere.top_radius);
  assert(mu >= -1.0 && mu <= 1.0);
  assert(d >= 0.0 * m);

  Length r_d = ClampRadius(atmosphere, sqrt(d * d + 2.0 * r * mu * d + r * r));
  Number mu_d = ClampCosine((r * mu + d) / r_d);

  if (ray_r_mu_intersects_ground) {
    return min(
        GetTransmittanceToTopAtmosphereBoundary(
            atmosphere, transmittance_texture, r_d, -mu_d) /
        GetTransmittanceToTopAtmosphereBoundary(
            atmosphere, transmittance_texture, r, -mu),
        DimensionlessSpectrum(1.0));
  } else {
    return min(
        GetTransmittanceToTopAtmosphereBoundary(
            atmosphere, transmittance_texture, r, mu) /
        GetTransmittanceToTopAtmosphereBoundary(
            atmosphere, transmittance_texture, r_d, mu_d),
        DimensionlessSpectrum(1.0));
  }
}

DimensionlessSpectrum GetTransmittanceToSun(
    const AtmosphereParameters atmosphere,
    const TransmittanceTexture transmittance_texture,
    const Length r, const Number mu_s) {
  Number sin_theta_h = atmosphere.bottom_radius / r;
  Number cos_theta_h = -sqrt(max(1.0 - sin_theta_h * sin_theta_h, 0.0));
  return GetTransmittanceToTopAtmosphereBoundary(
          atmosphere, transmittance_texture, r, mu_s) *
      smoothstep(-sin_theta_h * atmosphere.sun_angular_radius / rad,
                 sin_theta_h * atmosphere.sun_angular_radius / rad,
                 mu_s - cos_theta_h);
}

InverseSolidAngle RayleighPhaseFunction(const Number nu) {
  InverseSolidAngle k = 3.0 / (16.0 * PI * sr);
  return k * (1.0 + nu * nu);
}

InverseSolidAngle MiePhaseFunction(const Number g, const Number nu) {
  InverseSolidAngle k = 3.0 / (8.0 * PI * sr) * (1.0 - g * g) / (2.0 + g * g);
  return k * (1.0 + nu * nu) / pow(1.0 + g * g - 2.0 * g * nu, 1.5);
}

vec4 GetScatteringTextureUvwzFromRMuMuSNu(const AtmosphereParameters atmosphere,
    const Length r, const Number mu, const Number mu_s, const Number nu,
    const bool ray_r_mu_intersects_ground) {
  assert(r >= atmosphere.bottom_radius && r <= atmosphere.top_radius);
  assert(mu >= -1.0 && mu <= 1.0);
  assert(mu_s >= -1.0 && mu_s <= 1.0);
  assert(nu >= -1.0 && nu <= 1.0);

  // Distance to top atmosphere boundary for a horizontal ray at ground level.
  Length H = sqrt(atmosphere.top_radius * atmosphere.top_radius -
      atmosphere.bottom_radius * atmosphere.bottom_radius);
  // Distance to the horizon.
  Length rho =
      SafeSqrt(r * r - atmosphere.bottom_radius * atmosphere.bottom_radius);
  Number u_r = GetTextureCoordFromUnitRange(rho / H, SCATTERING_TEXTURE_R_SIZE);

  // Discriminant of the quadratic equation for the intersections of the ray
  // (r,mu) with the ground (see RayIntersectsGround).
  Length r_mu = r * mu;
  Area discriminant =
      r_mu * r_mu - r * r + atmosphere.bottom_radius * atmosphere.bottom_radius;
  Number u_mu;
  if (ray_r_mu_intersects_ground) {
    // Distance to the ground for the ray (r,mu), and its minimum and maximum
    // values over all mu - obtained for (r,-1) and (r,mu_horizon).
    Length d = -r_mu - SafeSqrt(discriminant);
    Length d_min = r - atmosphere.bottom_radius;
    Length d_max = rho;
    u_mu = 0.5 - 0.5 * GetTextureCoordFromUnitRange(d_max == d_min ? 0.0 :
        (d - d_min) / (d_max - d_min), SCATTERING_TEXTURE_MU_SIZE / 2);
  } else {
    // Distance to the top atmosphere boundary for the ray (r,mu), and its
    // minimum and maximum values over all mu - obtained for (r,1) and
    // (r,mu_horizon).
    Length d = -r_mu + SafeSqrt(discriminant + H * H);
    Length d_min = atmosphere.top_radius - r;
    Length d_max = rho + H;
    u_mu = 0.5 + 0.5 * GetTextureCoordFromUnitRange(
        (d - d_min) / (d_max - d_min), SCATTERING_TEXTURE_MU_SIZE / 2);
  }

  Length d = DistanceToTopAtmosphereBoundary(
      atmosphere, atmosphere.bottom_radius, mu_s);
  Length d_min = atmosphere.top_radius - atmosphere.bottom_radius;
  Length d_max = H;
  Number a = (d - d_min) / (d_max - d_min);
  Length D = DistanceToTopAtmosphereBoundary(
      atmosphere, atmosphere.bottom_radius, atmosphere.mu_s_min);
  Number A = (D - d_min) / (d_max - d_min);
  // An ad-hoc function equal to 0 for mu_s = mu_s_min (because then d = D and
  // thus a = A), equal to 1 for mu_s = 1 (because then d = d_min and thus
  // a = 0), and with a large slope around mu_s = 0, to get more texture
  // samples near the horizon.
  Number u_mu_s = GetTextureCoordFromUnitRange(
      max(1.0 - a / A, 0.0) / (1.0 + a), SCATTERING_TEXTURE_MU_S_SIZE);

  Number u_nu = (nu + 1.0) / 2.0;
  return vec4(u_nu, u_mu_s, u_mu, u_r);
}

vec2 GetIrradianceTextureUvFromRMuS(const AtmosphereParameters atmosphere,
    const Length r, const Number mu_s) {
  assert(r >= atmosphere.bottom_radius && r <= atmosphere.top_radius);
  assert(mu_s >= -1.0 && mu_s <= 1.0);
  Number x_r = (r - atmosphere.bottom_radius) /
      (atmosphere.top_radius - atmosphere.bottom_radius);
  Number x_mu_s = mu_s * 0.5 + 0.5;
  return vec2(GetTextureCoordFromUnitRange(x_mu_s, IRRADIANCE_TEXTURE_WIDTH),
              GetTextureCoordFromUnitRange(x_r, IRRADIANCE_TEXTURE_HEIGHT));
}

IrradianceSpectrum GetIrradiance(
    const AtmosphereParameters atmosphere,
    const IrradianceTexture irradiance_texture,
    const Length r, const Number mu_s) {
  vec2 uv = GetIrradianceTextureUvFromRMuS(atmosphere, r, mu_s);
  return IrradianceSpectrum(texture(irradiance_texture, uv));
}
`,fh=`// Based on: https://github.com/ebruneton/precomputed_atmospheric_scattering/blob/master/atmosphere/definitions.glsl

/**
 * Copyright (c) 2017 Eric Bruneton
 * All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 * 1. Redistributions of source code must retain the above copyright
 *    notice, this list of conditions and the following disclaimer.
 * 2. Redistributions in binary form must reproduce the above copyright
 *    notice, this list of conditions and the following disclaimer in the
 *    documentation and/or other materials provided with the distribution.
 * 3. Neither the name of the copyright holders nor the names of its
 *    contributors may be used to endorse or promote products derived from
 *    this software without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
 * AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
 * IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
 * ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE
 * LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
 * CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
 * SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
 * INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
 * CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
 * ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF
 * THE POSSIBILITY OF SUCH DAMAGE.
 */

#define assert(x)

#define Length float
#define Wavelength float
#define Angle float
#define SolidAngle float
#define Power float
#define LuminousPower float

#define Number float
#define InverseLength float
#define Area float
#define Volume float
#define NumberDensity float
#define Irradiance float
#define Radiance float
#define SpectralPower float
#define SpectralIrradiance float
#define SpectralRadiance float
#define SpectralRadianceDensity float
#define ScatteringCoefficient float
#define InverseSolidAngle float
#define LuminousIntensity float
#define Luminance float
#define Illuminance float

// A generic function from Wavelength to some other type.
#define AbstractSpectrum vec3
// A function from Wavelength to Number.
#define DimensionlessSpectrum vec3
// A function from Wavelength to SpectralPower.
#define PowerSpectrum vec3
// A function from Wavelength to SpectralIrradiance.
#define IrradianceSpectrum vec3
// A function from Wavelength to SpectralRadiance.
#define RadianceSpectrum vec3
// A function from Wavelength to SpectralRadianceDensity.
#define RadianceDensitySpectrum vec3
// A function from Wavelength to ScatteringCoefficient.
#define ScatteringSpectrum vec3

// A position in 3D (3 length values).
#define Position vec3
// A unit direction vector in 3D (3 unit-less values).
#define Direction vec3
// A vector of 3 luminance values.
#define Luminance3 vec3
// A vector of 3 illuminance values.
#define Illuminance3 vec3

#define TransmittanceTexture sampler2D
#define AbstractScatteringTexture sampler3D
#define ReducedScatteringTexture sampler3D
#define ScatteringTexture sampler3D
#define ScatteringDensityTexture sampler3D
#define IrradianceTexture sampler2D

const Length m = 1.0;
const Wavelength nm = 1.0;
const Angle rad = 1.0;
const SolidAngle sr = 1.0;
const Power watt = 1.0;
const LuminousPower lm = 1.0;

#if !defined(PI)
const float PI = 3.14159265358979323846;
#endif // !defined(PI)

const Length km = 1000.0 * m;
const Area m2 = m * m;
const Volume m3 = m * m * m;
const Angle pi = PI * rad;
const Angle deg = pi / 180.0;
const Irradiance watt_per_square_meter = watt / m2;
const Radiance watt_per_square_meter_per_sr = watt / (m2 * sr);
const SpectralIrradiance watt_per_square_meter_per_nm = watt / (m2 * nm);
const SpectralRadiance watt_per_square_meter_per_sr_per_nm = watt / (m2 * sr * nm);
const SpectralRadianceDensity watt_per_cubic_meter_per_sr_per_nm = watt / (m3 * sr * nm);
const LuminousIntensity cd = lm / sr;
const LuminousIntensity kcd = 1000.0 * cd;
const Luminance cd_per_square_meter = cd / m2;
const Luminance kcd_per_square_meter = kcd / m2;

struct DensityProfileLayer {
  Length width;
  Number exp_term;
  InverseLength exp_scale;
  InverseLength linear_term;
  Number constant_term;
};

struct DensityProfile {
  DensityProfileLayer layers[2];
};

// See AtmosphereParameter.ts for further details.
struct AtmosphereParameters {
  IrradianceSpectrum solar_irradiance;
  Angle sun_angular_radius;
  Length bottom_radius;
  Length top_radius;
  DensityProfile rayleigh_density;
  ScatteringSpectrum rayleigh_scattering;
  DensityProfile mie_density;
  ScatteringSpectrum mie_scattering;
  ScatteringSpectrum mie_extinction;
  Number mie_phase_function_g;
  DensityProfile absorption_density;
  ScatteringSpectrum absorption_extinction;
  DimensionlessSpectrum ground_albedo;
  Number mu_s_min;
};
`,ph=`// Based on: https://github.com/ebruneton/precomputed_atmospheric_scattering/blob/master/atmosphere/functions.glsl

/**
 * Copyright (c) 2017 Eric Bruneton
 * All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 * 1. Redistributions of source code must retain the above copyright
 *    notice, this list of conditions and the following disclaimer.
 * 2. Redistributions in binary form must reproduce the above copyright
 *    notice, this list of conditions and the following disclaimer in the
 *    documentation and/or other materials provided with the distribution.
 * 3. Neither the name of the copyright holders nor the names of its
 *    contributors may be used to endorse or promote products derived from
 *    this software without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
 * AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
 * IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
 * ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE
 * LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
 * CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
 * SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
 * INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
 * CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
 * ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF
 * THE POSSIBILITY OF SUCH DAMAGE.
 *
 * Precomputed Atmospheric Scattering
 * Copyright (c) 2008 INRIA
 * All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 * 1. Redistributions of source code must retain the above copyright
 *    notice, this list of conditions and the following disclaimer.
 * 2. Redistributions in binary form must reproduce the above copyright
 *    notice, this list of conditions and the following disclaimer in the
 *    documentation and/or other materials provided with the distribution.
 * 3. Neither the name of the copyright holders nor the names of its
 *    contributors may be used to endorse or promote products derived from
 *    this software without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
 * AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
 * IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
 * ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE
 * LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
 * CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
 * SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
 * INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
 * CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
 * ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF
 * THE POSSIBILITY OF SUCH DAMAGE.
 */

#ifdef COMBINED_SCATTERING_TEXTURES
vec3 GetExtrapolatedSingleMieScattering(
    const AtmosphereParameters atmosphere, const vec4 scattering) {
  // Algebraically this can never be negative, but rounding errors can produce
  // that effect for sufficiently short view rays.
  // @shotamatsuda: Avoid division by infinitesimal values.
  // See https://github.com/takram-design-engineering/three-geospatial/issues/47
  if (scattering.r < 1e-5) {
    return vec3(0.0);
  }
  return scattering.rgb * scattering.a / scattering.r *
	    (atmosphere.rayleigh_scattering.r / atmosphere.mie_scattering.r) *
	    (atmosphere.mie_scattering / atmosphere.rayleigh_scattering);
}
#endif // COMBINED_SCATTERING_TEXTURES

IrradianceSpectrum GetCombinedScattering(
    const AtmosphereParameters atmosphere,
    const ReducedScatteringTexture scattering_texture,
    const ReducedScatteringTexture single_mie_scattering_texture,
    const Length r, const Number mu, const Number mu_s, const Number nu,
    const bool ray_r_mu_intersects_ground,
    out IrradianceSpectrum single_mie_scattering) {
  vec4 uvwz = GetScatteringTextureUvwzFromRMuMuSNu(
      atmosphere, r, mu, mu_s, nu, ray_r_mu_intersects_ground);
  Number tex_coord_x = uvwz.x * Number(SCATTERING_TEXTURE_NU_SIZE - 1);
  Number tex_x = floor(tex_coord_x);
  Number lerp = tex_coord_x - tex_x;
  vec3 uvw0 = vec3((tex_x + uvwz.y) / Number(SCATTERING_TEXTURE_NU_SIZE),
      uvwz.z, uvwz.w);
  vec3 uvw1 = vec3((tex_x + 1.0 + uvwz.y) / Number(SCATTERING_TEXTURE_NU_SIZE),
      uvwz.z, uvwz.w);
#ifdef COMBINED_SCATTERING_TEXTURES
  vec4 combined_scattering =
      texture(scattering_texture, uvw0) * (1.0 - lerp) +
      texture(scattering_texture, uvw1) * lerp;
  IrradianceSpectrum scattering = IrradianceSpectrum(combined_scattering);
  single_mie_scattering =
      GetExtrapolatedSingleMieScattering(atmosphere, combined_scattering);
#else // COMBINED_SCATTERING_TEXTURES
  IrradianceSpectrum scattering = IrradianceSpectrum(
      texture(scattering_texture, uvw0) * (1.0 - lerp) +
      texture(scattering_texture, uvw1) * lerp);
  single_mie_scattering = IrradianceSpectrum(
      texture(single_mie_scattering_texture, uvw0) * (1.0 - lerp) +
      texture(single_mie_scattering_texture, uvw1) * lerp);
#endif // COMBINED_SCATTERING_TEXTURES
  return scattering;
}

// @shotamatsuda: Added for reading higher-order scattering texture.
#ifdef HAS_HIGHER_ORDER_SCATTERING_TEXTURE
IrradianceSpectrum GetScattering(
    const AtmosphereParameters atmosphere,
    const ReducedScatteringTexture scattering_texture,
    const Length r, const Number mu, const Number mu_s, const Number nu,
    const bool ray_r_mu_intersects_ground) {
  vec4 uvwz = GetScatteringTextureUvwzFromRMuMuSNu(
      atmosphere, r, mu, mu_s, nu, ray_r_mu_intersects_ground);
  Number tex_coord_x = uvwz.x * Number(SCATTERING_TEXTURE_NU_SIZE - 1);
  Number tex_x = floor(tex_coord_x);
  Number lerp = tex_coord_x - tex_x;
  vec3 uvw0 = vec3((tex_x + uvwz.y) / Number(SCATTERING_TEXTURE_NU_SIZE),
      uvwz.z, uvwz.w);
  vec3 uvw1 = vec3((tex_x + 1.0 + uvwz.y) / Number(SCATTERING_TEXTURE_NU_SIZE),
      uvwz.z, uvwz.w);
  IrradianceSpectrum scattering = IrradianceSpectrum(
      texture(scattering_texture, uvw0) * (1.0 - lerp) +
      texture(scattering_texture, uvw1) * lerp);
  return scattering;
}
#endif // HAS_HIGHER_ORDER_SCATTERING_TEXTURE

RadianceSpectrum GetSkyRadiance(
    const AtmosphereParameters atmosphere,
    const TransmittanceTexture transmittance_texture,
    const ReducedScatteringTexture scattering_texture,
    const ReducedScatteringTexture single_mie_scattering_texture,
    Position camera, const Direction view_ray, const Length shadow_length,
    const Direction sun_direction,
    out DimensionlessSpectrum transmittance) {
  // Compute the distance to the top atmosphere boundary along the view ray,
  // assuming the viewer is in space (or NaN if the view ray does not intersect
  // the atmosphere).
  Length r = length(camera);
  Length rmu = dot(camera, view_ray);
  // @shotamatsuda: Use SafeSqrt instead.
  // See: https://github.com/takram-design-engineering/three-geospatial/pull/26
  Length distance_to_top_atmosphere_boundary = -rmu -
      SafeSqrt(rmu * rmu - r * r +
          atmosphere.top_radius * atmosphere.top_radius);
  // If the viewer is in space and the view ray intersects the atmosphere, move
  // the viewer to the top atmosphere boundary (along the view ray):
  if (distance_to_top_atmosphere_boundary > 0.0 * m) {
    camera = camera + view_ray * distance_to_top_atmosphere_boundary;
    r = atmosphere.top_radius;
    rmu += distance_to_top_atmosphere_boundary;
  } else if (r > atmosphere.top_radius) {
    // If the view ray does not intersect the atmosphere, simply return 0.
    transmittance = DimensionlessSpectrum(1.0);
    return RadianceSpectrum(0.0 * watt_per_square_meter_per_sr_per_nm);
  }
  // Compute the r, mu, mu_s and nu parameters needed for the texture lookups.
  Number mu = rmu / r;
  Number mu_s = dot(camera, sun_direction) / r;
  Number nu = dot(view_ray, sun_direction);

  // @shotamatsuda: For rendering points below the bottom atmosphere.
  #ifdef GROUND
  bool ray_r_mu_intersects_ground = RayIntersectsGround(atmosphere, r, mu);
  #else // GROUND
  bool ray_r_mu_intersects_ground = false;
  #endif // GROUND

  transmittance = ray_r_mu_intersects_ground ? DimensionlessSpectrum(0.0) :
      GetTransmittanceToTopAtmosphereBoundary(
          atmosphere, transmittance_texture, r, mu);
  IrradianceSpectrum single_mie_scattering;
  IrradianceSpectrum scattering;
  if (shadow_length == 0.0 * m) {
    scattering = GetCombinedScattering(
        atmosphere, scattering_texture, single_mie_scattering_texture,
        r, mu, mu_s, nu, ray_r_mu_intersects_ground,
        single_mie_scattering);
  } else {
    // Case of light shafts (shadow_length is the total length noted l in our
    // paper): we omit the scattering between the camera and the point at
    // distance l, by implementing Eq. (18) of the paper (shadow_transmittance
    // is the T(x,x_s) term, scattering is the S|x_s=x+lv term).
    Length d = shadow_length;
    Length r_p =
        ClampRadius(atmosphere, sqrt(d * d + 2.0 * r * mu * d + r * r));
    Number mu_p = (r * mu + d) / r_p;
    Number mu_s_p = (r * mu_s + d * nu) / r_p;

    scattering = GetCombinedScattering(
        atmosphere, scattering_texture, single_mie_scattering_texture,
        r_p, mu_p, mu_s_p, nu, ray_r_mu_intersects_ground,
        single_mie_scattering);
    DimensionlessSpectrum shadow_transmittance =
        GetTransmittance(atmosphere, transmittance_texture,
            r, mu, shadow_length, ray_r_mu_intersects_ground);
    // @shotamatsuda: Occlude only single Rayleigh scattering by the shadow.
#ifdef HAS_HIGHER_ORDER_SCATTERING_TEXTURE
    IrradianceSpectrum higher_order_scattering = GetScattering(
        atmosphere, higher_order_scattering_texture,
        r_p, mu_p, mu_s_p, nu, ray_r_mu_intersects_ground);
    IrradianceSpectrum single_scattering = scattering - higher_order_scattering;
    scattering = single_scattering * shadow_transmittance + higher_order_scattering;
#else // HAS_HIGHER_ORDER_SCATTERING_TEXTURE
    scattering = scattering * shadow_transmittance;
#endif // HAS_HIGHER_ORDER_SCATTERING_TEXTURE
    single_mie_scattering = single_mie_scattering * shadow_transmittance;
  }
  return scattering * RayleighPhaseFunction(nu) + single_mie_scattering *
      MiePhaseFunction(atmosphere.mie_phase_function_g, nu);
}

// @shotamatsuda: Returns the point on the ray closest to the origin.
vec3 ClosestPointOnRay(const Position camera, const Position point) {
  Position ray = point - camera;
  Number t = clamp(-dot(camera, ray) / dot(ray, ray), 0.0, 1.0);
  return camera + t * ray;
}

vec2 RaySphereIntersections(
    const Position camera, const Direction direction, const Length radius) {
  float b = 2.0 * dot(direction, camera);
  float c = dot(camera, camera) - radius * radius;
  float discriminant = b * b - 4.0 * c;
  float Q = sqrt(discriminant);
  return vec2(-b - Q, -b + Q) * 0.5;
}

// @shotamatsuda: Clip the view ray at the bottom atmosphere boundary.
bool ClipAtBottomAtmosphere(
    const AtmosphereParameters atmosphere,
    const Direction view_ray, inout Position camera, inout Position point) {
  const Length eps = 0.0;
  Length bottom_radius = atmosphere.bottom_radius + eps;
  Length r_camera = length(camera);
  Length r_point = length(point);
  bool camera_below = r_camera < bottom_radius;
  bool point_below = r_point < bottom_radius;

  vec2 t = RaySphereIntersections(camera, view_ray, bottom_radius);
  Position intersection = camera + view_ray * (camera_below ? t.y : t.x);
  camera = camera_below ? intersection : camera;
  point = point_below ? intersection : point;

  return camera_below && point_below;
}

RadianceSpectrum GetSkyRadianceToPoint(
    const AtmosphereParameters atmosphere,
    const TransmittanceTexture transmittance_texture,
    const ReducedScatteringTexture scattering_texture,
    const ReducedScatteringTexture single_mie_scattering_texture,
    Position camera, Position point, const Length shadow_length,
    const Direction sun_direction, out DimensionlessSpectrum transmittance) {
  // @shotamatsuda: Avoid artifacts when the ray does not intersect the top
  // atmosphere boundary.
  if (length(ClosestPointOnRay(camera, point)) > atmosphere.top_radius) {
    transmittance = vec3(1.0);
    return vec3(0.0);
  }

  Direction view_ray = normalize(point - camera);
  if (ClipAtBottomAtmosphere(atmosphere, view_ray, camera, point)) {
    transmittance = vec3(1.0);
    return vec3(0.0);
  }

  // Compute the distance to the top atmosphere boundary along the view ray,
  // assuming the viewer is in space (or NaN if the view ray does not intersect
  // the atmosphere).
  Length r = length(camera);
  Length rmu = dot(camera, view_ray);
  // @shotamatsuda: Use SafeSqrt instead.
  // See: https://github.com/takram-design-engineering/three-geospatial/pull/26
  Length distance_to_top_atmosphere_boundary = -rmu -
      SafeSqrt(rmu * rmu - r * r +
          atmosphere.top_radius * atmosphere.top_radius);
  // If the viewer is in space and the view ray intersects the atmosphere, move
  // the viewer to the top atmosphere boundary (along the view ray):
  if (distance_to_top_atmosphere_boundary > 0.0 * m) {
    camera = camera + view_ray * distance_to_top_atmosphere_boundary;
    r = atmosphere.top_radius;
    rmu += distance_to_top_atmosphere_boundary;
  }

  // Compute the r, mu, mu_s and nu parameters for the first texture lookup.
  Number mu = rmu / r;
  Number mu_s = dot(camera, sun_direction) / r;
  Number nu = dot(view_ray, sun_direction);
  Length d = length(point - camera);
  bool ray_r_mu_intersects_ground = RayIntersectsGround(atmosphere, r, mu);

  // @shotamatsuda: Hack to avoid rendering artifacts near the horizon, due to
  // finite atmosphere texture resolution and finite floating point precision.
  // See: https://github.com/ebruneton/precomputed_atmospheric_scattering/pull/32
  if (!ray_r_mu_intersects_ground) {
    Number mu_horizon = -SafeSqrt(1.0 -
        (atmosphere.bottom_radius * atmosphere.bottom_radius) / (r * r));
    const Number eps = 0.004;
    mu = max(mu, mu_horizon + eps);
  }

  transmittance = GetTransmittance(atmosphere, transmittance_texture,
      r, mu, d, ray_r_mu_intersects_ground);

  IrradianceSpectrum single_mie_scattering;
  IrradianceSpectrum scattering = GetCombinedScattering(
      atmosphere, scattering_texture, single_mie_scattering_texture,
      r, mu, mu_s, nu, ray_r_mu_intersects_ground,
      single_mie_scattering);

  // Compute the r, mu, mu_s and nu parameters for the second texture lookup.
  // If shadow_length is not 0 (case of light shafts), we want to ignore the
  // scattering along the last shadow_length meters of the view ray, which we
  // do by subtracting shadow_length from d (this way scattering_p is equal to
  // the S|x_s=x_0-lv term in Eq. (17) of our paper).
  d = max(d - shadow_length, 0.0 * m);
  Length r_p = ClampRadius(atmosphere, sqrt(d * d + 2.0 * r * mu * d + r * r));
  Number mu_p = (r * mu + d) / r_p;
  Number mu_s_p = (r * mu_s + d * nu) / r_p;

  IrradianceSpectrum single_mie_scattering_p;
  IrradianceSpectrum scattering_p = GetCombinedScattering(
      atmosphere, scattering_texture, single_mie_scattering_texture,
      r_p, mu_p, mu_s_p, nu, ray_r_mu_intersects_ground,
      single_mie_scattering_p);

  // Combine the lookup results to get the scattering between camera and point.
  DimensionlessSpectrum shadow_transmittance = transmittance;
  if (shadow_length > 0.0 * m) {
    // This is the T(x,x_s) term in Eq. (17) of our paper, for light shafts.
    shadow_transmittance = GetTransmittance(atmosphere, transmittance_texture,
        r, mu, d, ray_r_mu_intersects_ground);
  }
  // @shotamatsuda: Occlude only single Rayleigh scattering by the shadow.
#ifdef HAS_HIGHER_ORDER_SCATTERING_TEXTURE
  IrradianceSpectrum higher_order_scattering = GetScattering(
      atmosphere, higher_order_scattering_texture,
      r, mu, mu_s, nu, ray_r_mu_intersects_ground);
  IrradianceSpectrum single_scattering = scattering - higher_order_scattering;
  IrradianceSpectrum higher_order_scattering_p = GetScattering(
      atmosphere, higher_order_scattering_texture,
      r_p, mu_p, mu_s_p, nu, ray_r_mu_intersects_ground);
  IrradianceSpectrum single_scattering_p =
      scattering_p - higher_order_scattering_p;
  scattering =
      single_scattering - shadow_transmittance * single_scattering_p +
      higher_order_scattering - transmittance * higher_order_scattering_p;
#else // HAS_HIGHER_ORDER_SCATTERING_TEXTURE
  scattering = scattering - shadow_transmittance * scattering_p;
#endif // HAS_HIGHER_ORDER_SCATTERING_TEXTURE

  single_mie_scattering =
      single_mie_scattering - shadow_transmittance * single_mie_scattering_p;
#ifdef COMBINED_SCATTERING_TEXTURES
  single_mie_scattering = GetExtrapolatedSingleMieScattering(
      atmosphere, vec4(scattering, single_mie_scattering.r));
#endif // COMBINED_SCATTERING_TEXTURES

  // Hack to avoid rendering artifacts when the sun is below the horizon.
  single_mie_scattering = single_mie_scattering *
      smoothstep(Number(0.0), Number(0.01), mu_s);

  return scattering * RayleighPhaseFunction(nu) + single_mie_scattering *
      MiePhaseFunction(atmosphere.mie_phase_function_g, nu);
}

IrradianceSpectrum GetSunAndSkyIrradiance(
    const AtmosphereParameters atmosphere,
    const TransmittanceTexture transmittance_texture,
    const IrradianceTexture irradiance_texture,
    const Position point, const Direction normal, const Direction sun_direction,
    out IrradianceSpectrum sky_irradiance) {
  Length r = length(point);
  Number mu_s = dot(point, sun_direction) / r;

  // Indirect irradiance (approximated if the surface is not horizontal).
  sky_irradiance = GetIrradiance(atmosphere, irradiance_texture, r, mu_s) *
      (1.0 + dot(normal, point) / r) * 0.5;

  // Direct irradiance.
  return atmosphere.solar_irradiance *
      GetTransmittanceToSun(
          atmosphere, transmittance_texture, r, mu_s) *
      max(dot(normal, sun_direction), 0.0);
}

// @shotamatsuda: Added for the clouds.
IrradianceSpectrum GetSunAndSkyScalarIrradiance(
    const AtmosphereParameters atmosphere,
    const TransmittanceTexture transmittance_texture,
    const IrradianceTexture irradiance_texture,
    const Position point, const Direction sun_direction,
    out IrradianceSpectrum sky_irradiance) {
  Length r = length(point);
  Number mu_s = dot(point, sun_direction) / r;

  // Indirect irradiance. Integral over sphere yields 2π.
  sky_irradiance = GetIrradiance(atmosphere, irradiance_texture, r, mu_s) *
      2.0 * PI;

  // Direct irradiance. Omit the cosine term.
  return atmosphere.solar_irradiance *
      GetTransmittanceToSun(atmosphere, transmittance_texture, r, mu_s);
}

Luminance3 GetSolarLuminance() {
  return ATMOSPHERE.solar_irradiance /
      (PI * ATMOSPHERE.sun_angular_radius * ATMOSPHERE.sun_angular_radius) *
      SUN_SPECTRAL_RADIANCE_TO_LUMINANCE;
}

Luminance3 GetSkyLuminance(
    const Position camera, Direction view_ray, const Length shadow_length,
    const Direction sun_direction, out DimensionlessSpectrum transmittance) {
  return GetSkyRadiance(ATMOSPHERE, transmittance_texture,
      scattering_texture, single_mie_scattering_texture,
      camera, view_ray, shadow_length, sun_direction,
      transmittance) * SKY_SPECTRAL_RADIANCE_TO_LUMINANCE;
}

Luminance3 GetSkyLuminanceToPoint(
    const Position camera, const Position point, const Length shadow_length,
    const Direction sun_direction, out DimensionlessSpectrum transmittance) {
  return GetSkyRadianceToPoint(ATMOSPHERE, transmittance_texture,
      scattering_texture, single_mie_scattering_texture,
      camera, point, shadow_length, sun_direction, transmittance) *
      SKY_SPECTRAL_RADIANCE_TO_LUMINANCE;
}

Illuminance3 GetSunAndSkyIlluminance(
    const Position p, const Direction normal, const Direction sun_direction,
    out IrradianceSpectrum sky_irradiance) {
  IrradianceSpectrum sun_irradiance = GetSunAndSkyIrradiance(
      ATMOSPHERE, transmittance_texture, irradiance_texture, p, normal,
      sun_direction, sky_irradiance);
  sky_irradiance *= SKY_SPECTRAL_RADIANCE_TO_LUMINANCE;
  return sun_irradiance * SUN_SPECTRAL_RADIANCE_TO_LUMINANCE;
}

// @shotamatsuda: Added for the clouds.
Illuminance3 GetSunAndSkyScalarIlluminance(
    const Position p, const Direction sun_direction,
    out IrradianceSpectrum sky_irradiance) {
  IrradianceSpectrum sun_irradiance = GetSunAndSkyScalarIrradiance(
      ATMOSPHERE, transmittance_texture, irradiance_texture, p,
      sun_direction, sky_irradiance);
  sky_irradiance *= SKY_SPECTRAL_RADIANCE_TO_LUMINANCE;
  return sun_irradiance * SUN_SPECTRAL_RADIANCE_TO_LUMINANCE;
}

#define GetSolarRadiance GetSolarLuminance
#define GetSkyRadiance GetSkyLuminance
#define GetSkyRadianceToPoint GetSkyLuminanceToPoint
#define GetSunAndSkyIrradiance GetSunAndSkyIlluminance
#define GetSunAndSkyScalarIrradiance GetSunAndSkyScalarIlluminance
`,mh=new I(.2126,.7152,.0722),hh=[`solarIrradiance`,`sunAngularRadius`,`bottomRadius`,`topRadius`,`rayleighDensity`,`rayleighScattering`,`mieDensity`,`mieScattering`,`mieExtinction`,`miePhaseFunctionG`,`absorptionDensity`,`absorptionExtinction`,`groundAlbedo`,`muSMin`,`skyRadianceToLuminance`,`sunRadianceToLuminance`];function gh(e,t){if(t!=null)for(let n of hh){let r=t[n];r!=null&&(e[n]instanceof I?e[n].copy(r):e[n]=r)}}var _h=class{constructor(e,t,n,r,i){this.width=e,this.expTerm=t,this.expScale=n,this.linearTerm=r,this.constantTerm=i}toUniform(){return new P({width:this.width,exp_term:this.expTerm,exp_scale:this.expScale,linear_term:this.linearTerm,constant_term:this.constantTerm})}},eg=class{constructor(e){this.solarIrradiance=new I(1.474,1.8504,1.91198),this.sunAngularRadius=.004675,this.bottomRadius=636e4,this.topRadius=642e4,this.rayleighDensity=[new _h(0,0,0,0,0),new _h(0,1,-.125,0,0)],this.rayleighScattering=new I(.005802,.013558,.0331),this.mieDensity=[new _h(0,0,0,0,0),new _h(0,1,-.833333,0,0)],this.mieScattering=new I(.003996,.003996,.003996),this.mieExtinction=new I(.00444,.00444,.00444),this.miePhaseFunctionG=.8,this.absorptionDensity=[new _h(25,0,0,1/15,-2/3),new _h(0,0,0,-1/15,8/3)],this.absorptionExtinction=new I(65e-5,.001881,85e-6),this.groundAlbedo=new F().setScalar(.1),this.muSMin=Math.cos(sm(120)),this.sunRadianceToLuminance=new I(98242.786222,69954.398112,66475.012354),this.skyRadianceToLuminance=new I(114974.916437,71305.954816,65310.548555),this.sunRadianceToRelativeLuminance=new I,this.skyRadianceToRelativeLuminance=new I,gh(this,e);let t=mh.dot(this.sunRadianceToLuminance);this.sunRadianceToRelativeLuminance.copy(this.sunRadianceToLuminance).divideScalar(t),this.skyRadianceToRelativeLuminance.copy(this.skyRadianceToLuminance).divideScalar(t)}toUniform(){return new P({solar_irradiance:this.solarIrradiance,sun_angular_radius:this.sunAngularRadius,bottom_radius:this.bottomRadius*ch,top_radius:this.topRadius*ch,rayleigh_density:{layers:this.rayleighDensity.map(e=>e.toUniform().value)},rayleigh_scattering:this.rayleighScattering,mie_density:{layers:this.mieDensity.map(e=>e.toUniform().value)},mie_scattering:this.mieScattering,mie_extinction:this.mieExtinction,mie_phase_function_g:this.miePhaseFunctionG,absorption_density:{layers:this.absorptionDensity.map(e=>e.toUniform().value)},absorption_extinction:this.absorptionExtinction,ground_albedo:this.groundAlbedo,mu_s_min:this.muSMin})}};eg.DEFAULT=new eg;var tg=eg,ng=`precision highp sampler2DArray;

#include "core/depth"
#include "core/math"
#include "core/packing"
#include "core/transform"
#ifdef HAS_SHADOW
#include "core/raySphereIntersection"
#include "core/cascadedShadowMaps"
#include "core/interleavedGradientNoise"
#include "core/vogelDisk"
#endif // HAS_SHADOW

#include "bruneton/definitions"

uniform AtmosphereParameters ATMOSPHERE;
uniform vec3 SUN_SPECTRAL_RADIANCE_TO_LUMINANCE;
uniform vec3 SKY_SPECTRAL_RADIANCE_TO_LUMINANCE;

uniform sampler2D transmittance_texture;
uniform sampler3D scattering_texture;
uniform sampler2D irradiance_texture;
uniform sampler3D single_mie_scattering_texture;
uniform sampler3D higher_order_scattering_texture;

#include "bruneton/common"
#include "bruneton/runtime"

uniform sampler2D normalBuffer;

uniform mat4 projectionMatrix;
uniform mat4 viewMatrix;
uniform mat4 inverseProjectionMatrix;
uniform mat4 inverseViewMatrix;
uniform float bottomRadius;
uniform mat4 worldToECEFMatrix;
uniform float geometricErrorCorrectionAmount;
uniform vec3 sunDirection;
uniform float cosSunAngularRadius;
uniform vec3 moonDirection;
uniform float moonAngularRadius;
uniform float lunarRadianceScale;
uniform float albedoScale;

#include "sky"

#ifdef HAS_LIGHTING_MASK
uniform sampler2D lightingMaskBuffer;
#endif // HAS_LIGHTING_MASK

// prettier-ignore
#define LIGHTING_MASK_CHANNEL_ LIGHTING_MASK_CHANNEL

#ifdef HAS_OVERLAY
uniform sampler2D overlayBuffer;
#endif // HAS_OVERLAY

#ifdef HAS_SHADOW
uniform sampler2DArray shadowBuffer;
uniform vec2 shadowIntervals[SHADOW_CASCADE_COUNT];
uniform mat4 shadowMatrices[SHADOW_CASCADE_COUNT];
uniform mat4 inverseShadowMatrices[SHADOW_CASCADE_COUNT];
uniform float shadowFar;
uniform float shadowTopHeight;
uniform float shadowRadius;
uniform sampler3D stbnTexture;
uniform int frame;
#endif // HAS_SHADOW

#ifdef HAS_SHADOW_LENGTH
uniform sampler2D shadowLengthBuffer;
#endif // HAS_SHADOW_LENGTH

varying vec3 vCameraPosition;
varying vec3 vRayDirection;
varying vec3 vGeometryAltitudeCorrection;
varying vec3 vEllipsoidRadiiSquared;

vec3 readNormal(const vec2 uv, out bool degenerate) {
  vec3 normal = texture(normalBuffer, uv).xyz;
  degenerate = normal == vec3(0.0);
  #ifdef OCT_ENCODED_NORMAL
  return unpackVec2ToNormal(normal.xy);
  #else // OCT_ENCODED_NORMAL
  return 2.0 * normal - 1.0;
  #endif // OCT_ENCODED_NORMAL
}

void correctGeometricError(inout vec3 positionECEF, inout vec3 normalECEF) {
  // TODO: The error is pronounced at the edge of the ellipsoid due to the
  // large difference between the sphere position and the unprojected position
  // at the current fragment. Calculating the sphere position from the fragment
  // UV may resolve this.

  // Correct way is slerp, but this will be small-angle interpolation anyways.
  vec3 sphereNormal = normalize(positionECEF / vEllipsoidRadiiSquared);
  vec3 spherePosition = ATMOSPHERE.bottom_radius * sphereNormal;
  normalECEF = mix(normalECEF, sphereNormal, geometricErrorCorrectionAmount);
  positionECEF = mix(positionECEF, spherePosition, geometricErrorCorrectionAmount);
}

#if defined(SUN_LIGHT) || defined(SKY_LIGHT)

vec3 getSunSkyIrradiance(
  const vec3 positionECEF,
  const vec3 normal,
  const vec3 inputColor,
  const float sunTransmittance
) {
  // Assume lambertian BRDF. If both SUN_LIGHT and SKY_LIGHT are not defined,
  // regard the inputColor as radiance at the texel.
  vec3 diffuse = inputColor * albedoScale * RECIPROCAL_PI;
  vec3 skyIrradiance;
  vec3 sunIrradiance = GetSunAndSkyIrradiance(positionECEF, normal, sunDirection, skyIrradiance);

  #ifdef HAS_SHADOW
  sunIrradiance *= sunTransmittance;
  #endif // HAS_SHADOW

  #if defined(SUN_LIGHT) && defined(SKY_LIGHT)
  return diffuse * (sunIrradiance + skyIrradiance);
  #elif defined(SUN_LIGHT)
  return diffuse * sunIrradiance;
  #elif defined(SKY_LIGHT)
  return diffuse * skyIrradiance;
  #endif // defined(SUN_LIGHT) && defined(SKY_LIGHT)
}

#endif // defined(SUN_LIGHT) || defined(SKY_LIGHT)

#if defined(TRANSMITTANCE) || defined(INSCATTER)

void applyTransmittanceInscatter(const vec3 positionECEF, float shadowLength, inout vec3 radiance) {
  vec3 transmittance;
  vec3 inscatter = GetSkyRadianceToPoint(
    vCameraPosition,
    positionECEF,
    shadowLength,
    sunDirection,
    transmittance
  );
  #ifdef TRANSMITTANCE
  radiance = radiance * transmittance;
  #endif // TRANSMITTANCE
  #ifdef INSCATTER
  radiance = radiance + inscatter;
  #endif // INSCATTER
}

#endif // defined(TRANSMITTANCE) || defined(INSCATTER)

#ifdef HAS_SHADOW

float getSTBN() {
  ivec3 size = textureSize(stbnTexture, 0);
  vec3 scale = 1.0 / vec3(size);
  return texture(stbnTexture, vec3(gl_FragCoord.xy, float(frame % size.z)) * scale).r;
}

vec2 getShadowUv(const vec3 worldPosition, const int cascadeIndex) {
  vec4 clip = shadowMatrices[cascadeIndex] * vec4(worldPosition, 1.0);
  clip /= clip.w;
  return clip.xy * 0.5 + 0.5;
}

float getDistanceToShadowTop(const vec3 positionECEF) {
  // Distance to the top of the shadows along the sun direction, which matches
  // the ray origin of BSM.
  return raySphereSecondIntersection(
    positionECEF / METER_TO_LENGTH_UNIT, // TODO: Make units consistent
    sunDirection,
    vec3(0.0),
    bottomRadius + shadowTopHeight
  );
}

float readShadowOpticalDepth(const vec2 uv, const float distanceToTop, const int cascadeIndex) {
  // r: frontDepth, g: meanExtinction, b: maxOpticalDepth, a: maxOpticalDepthTail
  vec4 shadow = texture(shadowBuffer, vec3(uv, float(cascadeIndex)));
  // Omit adding maxOpticalDepthTail to avoid pronounced aliasing. Ground
  // shadow will be attenuated by inscatter anyways.
  return min(shadow.b, shadow.g * max(0.0, distanceToTop - shadow.r));
}

float sampleShadowOpticalDepthPCF(
  const vec3 worldPosition,
  const float distanceToTop,
  const float radius,
  const int cascadeIndex
) {
  vec2 uv = getShadowUv(worldPosition, cascadeIndex);
  if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
    return 0.0;
  }

  vec2 texelSize = vec2(1.0) / vec2(textureSize(shadowBuffer, 0).xy);
  float sum = 0.0;
  vec2 offset;
  #pragma unroll_loop_start
  for (int i = 0; i < 16; ++i) {
    #if UNROLLED_LOOP_INDEX < SHADOW_SAMPLE_COUNT
    offset = vogelDisk(
      UNROLLED_LOOP_INDEX,
      SHADOW_SAMPLE_COUNT,
      interleavedGradientNoise(gl_FragCoord.xy) * PI2
    );
    sum += readShadowOpticalDepth(uv + offset * radius * texelSize, distanceToTop, cascadeIndex);
    #endif // UNROLLED_LOOP_INDEX < SHADOW_SAMPLE_COUNT
  }
  #pragma unroll_loop_end
  return sum / float(SHADOW_SAMPLE_COUNT);
}

float sampleShadowOpticalDepth(
  const vec3 worldPosition,
  const vec3 positionECEF,
  const float radius,
  const float jitter
) {
  float distanceToTop = getDistanceToShadowTop(positionECEF);
  if (distanceToTop <= 0.0) {
    return 0.0;
  }
  int cascadeIndex = getFadedCascadeIndex(
    viewMatrix,
    worldPosition,
    shadowIntervals,
    cameraNear,
    shadowFar,
    jitter
  );
  return cascadeIndex >= 0
    ? sampleShadowOpticalDepthPCF(worldPosition, distanceToTop, radius, cascadeIndex)
    : 0.0;
}

float getShadowRadius(const vec3 worldPosition) {
  vec4 clip = shadowMatrices[0] * vec4(worldPosition, 1.0);
  clip /= clip.w;

  // Offset by 1px in each direction in shadow's clip coordinates.
  vec2 shadowSize = vec2(textureSize(shadowBuffer, 0));
  vec3 offset = vec3(2.0 / shadowSize, 0.0);
  vec4 clipX = clip + offset.xzzz;
  vec4 clipY = clip + offset.zyzz;

  // Convert back to world space.
  vec4 worldX = inverseShadowMatrices[0] * clipX;
  vec4 worldY = inverseShadowMatrices[0] * clipY;

  // Project into the main camera's clip space.
  mat4 viewProjectionMatrix = projectionMatrix * viewMatrix;
  vec4 projected = viewProjectionMatrix * vec4(worldPosition, 1.0);
  vec4 projectedX = viewProjectionMatrix * worldX;
  vec4 projectedY = viewProjectionMatrix * worldY;
  projected /= projected.w;
  projectedX /= projectedX.w;
  projectedY /= projectedY.w;

  // Take the mean of pixel sizes.
  vec2 center = (projected.xy * 0.5 + 0.5) * resolution;
  vec2 offsetX = (projectedX.xy * 0.5 + 0.5) * resolution;
  vec2 offsetY = (projectedY.xy * 0.5 + 0.5) * resolution;
  float size = max(length(offsetX - center), length(offsetY - center));

  return remapClamped(size, 10.0, 50.0, 0.0, shadowRadius);
}

#endif // HAS_SHADOW

void mainImage(const vec4 inputColor, const vec2 uv, out vec4 outputColor) {
  #if defined(HAS_LIGHTING_MASK) && defined(DEBUG_SHOW_LIGHTING_MASK)
  outputColor.rgb = vec3(texture(lightingMaskBuffer, uv).LIGHTING_MASK_CHANNEL_);
  outputColor.a = 1.0;
  return;
  #endif // defined(HAS_LIGHTING_MASK) && defined(DEBUG_SHOW_LIGHTING_MASK)

  float shadowLength = 0.0;
  #ifdef HAS_SHADOW_LENGTH
  shadowLength = texture(shadowLengthBuffer, uv).r;
  #endif // HAS_SHADOW_LENGTH

  #ifdef HAS_OVERLAY
  vec4 overlay = texture(overlayBuffer, uv);
  if (overlay.a == 1.0) {
    outputColor = overlay;
    return;
  }
  #endif // HAS_OVERLAY

  vec3 rayDirection = normalize(vRayDirection);
  vec3 dRDdx = dFdx(rayDirection);
  vec3 dRDdy = dFdy(rayDirection);
  float fragmentAngle = length(dRDdx + dRDdy) / length(rayDirection);

  float depth = readDepthValue(depthBuffer, uv);
  if (depth >= 1.0 - 1e-8) {
    #ifdef SKY
    outputColor.rgb = getSkyRadiance(
      vCameraPosition,
      rayDirection,
      shadowLength,
      sunDirection,
      moonDirection,
      moonAngularRadius,
      lunarRadianceScale,
      fragmentAngle
    );
    outputColor.a = 1.0;
    #else // SKY
    outputColor = inputColor;
    #endif // SKY

    #ifdef HAS_OVERLAY
    outputColor.rgb = outputColor.rgb * (1.0 - overlay.a) + overlay.rgb;
    #endif // HAS_OVERLAY
    return;
  }
  depth = reverseLogDepth(depth, cameraNear, cameraFar);

  // Reconstruct position and normal in world space.
  vec3 viewPosition = screenToView(
    uv,
    depth,
    getViewZ(depth),
    projectionMatrix,
    inverseProjectionMatrix
  );
  vec3 worldPosition = (inverseViewMatrix * vec4(viewPosition, 1.0)).xyz;
  vec3 positionECEF = (worldToECEFMatrix * vec4(worldPosition, 1.0)).xyz;
  positionECEF = positionECEF * METER_TO_LENGTH_UNIT + vGeometryAltitudeCorrection;

  vec3 viewNormal;
  bool degenerateNormal = false;
  #ifdef RECONSTRUCT_NORMAL
  vec3 dVPdx = dFdx(viewPosition);
  vec3 dVPdy = dFdy(viewPosition);
  viewNormal = normalize(cross(dVPdx, dVPdy));
  #elif defined(HAS_NORMALS)
  viewNormal = readNormal(uv, degenerateNormal);
  #endif // defined(HAS_NORMALS)

  #if defined(RECONSTRUCT_NORMAL) || defined(HAS_NORMALS)
  vec3 worldNormal = (inverseViewMatrix * vec4(viewNormal, 0.0)).xyz;
  vec3 normalECEF = (worldToECEFMatrix * vec4(worldNormal, 0.0)).xyz;
  #else // defined(RECONSTRUCT_NORMAL) || defined(HAS_NORMALS)
  vec3 normalECEF = normalize(positionECEF);
  #endif // defined(RECONSTRUCT_NORMAL) || defined(HAS_NORMALS)

  #ifdef CORRECT_GEOMETRIC_ERROR
  correctGeometricError(positionECEF, normalECEF);
  #endif // CORRECT_GEOMETRIC_ERROR

  #ifdef HAS_SHADOW
  float stbn = getSTBN();
  float radius = getShadowRadius(worldPosition);
  float opticalDepth = sampleShadowOpticalDepth(worldPosition, positionECEF, radius, stbn);
  float sunTransmittance = exp(-opticalDepth);
  #else // HAS_SHADOW
  float sunTransmittance = 1.0;
  #endif // HAS_SHADOW

  vec3 radiance;
  #if defined(SUN_LIGHT) || defined(SKY_LIGHT)
  // WORKAROUND: When both post-process lighting and sky options are enabled,
  // stars have degenerate normals. We use this to disable irradiance, which is
  // irrelevant for them.
  if (!degenerateNormal) {
    radiance = getSunSkyIrradiance(positionECEF, normalECEF, inputColor.rgb, sunTransmittance);
  } else {
    radiance = inputColor.rgb;
  }
  #ifdef HAS_LIGHTING_MASK
  float lightingMask = texture(lightingMaskBuffer, uv).LIGHTING_MASK_CHANNEL_;
  radiance = mix(inputColor.rgb, radiance, lightingMask);
  #endif // HAS_LIGHTING_MASK
  #else // defined(SUN_LIGHT) || defined(SKY_LIGHT)
  radiance = inputColor.rgb;
  #endif // defined(SUN_LIGHT) || defined(SKY_LIGHT)

  #if defined(TRANSMITTANCE) || defined(INSCATTER)
  applyTransmittanceInscatter(positionECEF, shadowLength, radiance);
  #endif // defined(TRANSMITTANCE) || defined(INSCATTER)

  outputColor = vec4(radiance, inputColor.a);

  #ifdef HAS_OVERLAY
  outputColor.rgb = outputColor.rgb * (1.0 - overlay.a) + overlay.rgb;
  #endif // HAS_OVERLAY
}
`,rg=`uniform mat4 inverseViewMatrix;
uniform mat4 inverseProjectionMatrix;
uniform vec3 cameraPosition;
uniform mat4 worldToECEFMatrix;
uniform vec3 altitudeCorrection;
uniform float geometricErrorCorrectionAmount;
uniform vec3 ellipsoidRadii;

varying vec3 vCameraPosition;
varying vec3 vRayDirection;
varying vec3 vGeometryAltitudeCorrection;
varying vec3 vEllipsoidRadiiSquared;

void getCameraRay(out vec3 origin, out vec3 direction) {
  bool isPerspective = inverseProjectionMatrix[2][3] != 0.0; // 4th entry in the 3rd column

  if (isPerspective) {
    // Calculate the camera ray for a perspective camera.
    vec4 viewPosition = inverseProjectionMatrix * vec4(position, 1.0);
    vec4 worldDirection = inverseViewMatrix * vec4(viewPosition.xyz, 0.0);
    origin = cameraPosition;
    direction = worldDirection.xyz;
  } else {
    // Unprojected points to calculate direction.
    vec4 nearPoint = inverseProjectionMatrix * vec4(position.xy, -1.0, 1.0);
    vec4 farPoint = inverseProjectionMatrix * vec4(position.xy, -0.9, 1.0);
    nearPoint /= nearPoint.w;
    farPoint /= farPoint.w;

    // Calculate world values.
    vec4 worldDirection = inverseViewMatrix * vec4(farPoint.xyz - nearPoint.xyz, 0.0);
    vec4 worldOrigin = inverseViewMatrix * nearPoint;

    // Outputs
    direction = worldDirection.xyz;
    origin = worldOrigin.xyz;
  }
}

void mainSupport() {
  vec3 direction, origin;
  getCameraRay(origin, direction);

  vec3 cameraPositionECEF = (worldToECEFMatrix * vec4(origin, 1.0)).xyz;
  vCameraPosition = (cameraPositionECEF + altitudeCorrection) * METER_TO_LENGTH_UNIT;
  vRayDirection = (worldToECEFMatrix * vec4(direction, 0.0)).xyz;

  vGeometryAltitudeCorrection = altitudeCorrection * METER_TO_LENGTH_UNIT;
  // Gradually turn off the altitude correction on geometries as the geometric
  // error correction takes effect, because that on the ideal sphere will be
  // over corrected.
  // See: https://github.com/takram-design-engineering/three-geospatial/pull/23#issuecomment-2542914656
  #ifdef CORRECT_GEOMETRIC_ERROR
  vGeometryAltitudeCorrection *= 1.0 - geometricErrorCorrectionAmount;
  #endif // CORRECT_GEOMETRIC_ERROR

  vec3 radii = ellipsoidRadii * METER_TO_LENGTH_UNIT;
  vEllipsoidRadiiSquared = radii * radii;
}
`,ig=`vec3 getLunarRadiance(const float moonAngularRadius) {
  // Not a physical number but the order of 10^-6 relative to the sun may fit.
  vec3 radiance =
    ATMOSPHERE.solar_irradiance *
    0.000002 /
    (PI * moonAngularRadius * moonAngularRadius) *
    SUN_SPECTRAL_RADIANCE_TO_LUMINANCE;
  return radiance;
}

float intersectSphere(const vec3 ray, const vec3 point, const float radius) {
  vec3 P = -point;
  float PoR = dot(P, ray);
  float D = dot(P, P) - radius * radius;
  return -PoR - sqrt(PoR * PoR - D);
}

float orenNayarDiffuse(const vec3 L, const vec3 V, const vec3 N) {
  float NoL = dot(N, L);
  float NoV = dot(N, V);
  float s = dot(L, V) - NoL * NoV;
  float t = mix(1.0, max(NoL, NoV), step(0.0, s));
  return max(0.0, NoL) * (0.62406015 + 0.41284404 * s / t);
}

vec3 getSkyRadiance(
  const vec3 cameraPosition,
  const vec3 rayDirection,
  const float shadowLength,
  const vec3 sunDirection,
  const vec3 moonDirection,
  const float moonAngularRadius,
  const float lunarRadianceScale,
  const float fragmentAngle
) {
  vec3 transmittance;
  vec3 radiance = GetSkyRadiance(
    cameraPosition,
    rayDirection,
    shadowLength,
    sunDirection,
    transmittance
  );

  // Rendering celestial objects without perspective doesn't make sense.
  #ifdef PERSPECTIVE_CAMERA

  #ifdef SUN
  float viewDotSun = dot(rayDirection, sunDirection);
  if (viewDotSun > cosSunAngularRadius) {
    float angle = acos(clamp(viewDotSun, -1.0, 1.0));
    float antialias = smoothstep(
      ATMOSPHERE.sun_angular_radius,
      ATMOSPHERE.sun_angular_radius - fragmentAngle,
      angle
    );
    radiance += transmittance * GetSolarRadiance() * antialias;
  }
  #endif // SUN

  #ifdef MOON
  float intersection = intersectSphere(rayDirection, moonDirection, moonAngularRadius);
  if (intersection > 0.0) {
    vec3 normal = normalize(moonDirection - rayDirection * intersection);
    float diffuse = orenNayarDiffuse(-sunDirection, rayDirection, normal);
    float viewDotMoon = dot(rayDirection, moonDirection);
    float angle = acos(clamp(viewDotMoon, -1.0, 1.0));
    float antialias = smoothstep(moonAngularRadius, moonAngularRadius - fragmentAngle, angle);
    radiance +=
      transmittance *
      getLunarRadiance(moonAngularRadius) *
      lunarRadianceScale *
      diffuse *
      antialias;
  }
  #endif // MOON

  #endif // PERSPECTIVE_CAMERA

  return radiance;
}
`,ag=Object.defineProperty,og=(e,t,n,r)=>{for(var i=void 0,a=e.length-1,o;a>=0;a--)(o=e[a])&&(i=o(t,n,i)||i);return i&&ag(t,n,i),i},sg=new I,cg=new I,lg=new ao,ug={blendFunction:W.NORMAL,octEncodedNormal:!1,reconstructNormal:!1,ellipsoid:to.WGS84,correctAltitude:!0,correctGeometricError:!0,sunLight:!1,skyLight:!1,transmittance:!0,inscatter:!0,albedoScale:1,sky:!1,sun:!0,moon:!0,moonAngularRadius:.0045,lunarRadianceScale:1,ground:!0},dg=class extends sa{constructor(e=new lt,t,n=tg.DEFAULT){let{blendFunction:r,normalBuffer:i=null,octEncodedNormal:a,reconstructNormal:o,irradianceTexture:s=null,scatteringTexture:c=null,transmittanceTexture:l=null,singleMieScatteringTexture:u=null,higherOrderScatteringTexture:d=null,ellipsoid:f,correctAltitude:p,correctGeometricError:m,sunDirection:h,sunLight:g,skyLight:_,transmittance:v,inscatter:y,albedoScale:b,sky:x,sun:S,moon:C,moonDirection:ee,moonAngularRadius:w,lunarRadianceScale:T,ground:E}={...ug,...t};super(`AerialPerspectiveEffect`,_m(mm(ng,{core:{depth:th,packing:ih,math:rh,transform:oh,raySphereIntersection:ah,cascadedShadowMaps:eh,interleavedGradientNoise:nh,vogelDisk:sh},bruneton:{common:dh,definitions:fh,runtime:ph},sky:ig})),{blendFunction:r,vertexShader:rg,attributes:ia.DEPTH,uniforms:new Map(Object.entries({normalBuffer:new P(i),projectionMatrix:new P(new sn),viewMatrix:new P(new sn),inverseProjectionMatrix:new P(new sn),inverseViewMatrix:new P(new sn),cameraPosition:new P(new I),bottomRadius:new P(n.bottomRadius),ellipsoidRadii:new P(new I),worldToECEFMatrix:new P(new sn),altitudeCorrection:new P(new I),geometricErrorCorrectionAmount:new P(0),sunDirection:new P(h?.clone()??new I),cosSunAngularRadius:new P(n.sunAngularRadius),albedoScale:new P(b),moonDirection:new P(ee?.clone()??new I),moonAngularRadius:new P(w),lunarRadianceScale:new P(T),overlayBuffer:new P(null),shadowBuffer:new P(null),shadowMapSize:new P(new ft),shadowIntervals:new P([]),shadowMatrices:new P([]),inverseShadowMatrices:new P([]),shadowFar:new P(0),shadowTopHeight:new P(0),shadowRadius:new P(3),stbnTexture:new P(null),frame:new P(0),shadowLengthBuffer:new P(null),lightingMaskBuffer:new P(null),ATMOSPHERE:n.toUniform(),SUN_SPECTRAL_RADIANCE_TO_LUMINANCE:new P(n.sunRadianceToRelativeLuminance),SKY_SPECTRAL_RADIANCE_TO_LUMINANCE:new P(n.skyRadianceToRelativeLuminance),irradiance_texture:new P(s),scattering_texture:new P(c),transmittance_texture:new P(l),single_mie_scattering_texture:new P(null),higher_order_scattering_texture:new P(null)})),defines:new Map([[`TRANSMITTANCE_TEXTURE_WIDTH`,256 .toFixed(0)],[`TRANSMITTANCE_TEXTURE_HEIGHT`,64 .toFixed(0)],[`SCATTERING_TEXTURE_R_SIZE`,32 .toFixed(0)],[`SCATTERING_TEXTURE_MU_SIZE`,128 .toFixed(0)],[`SCATTERING_TEXTURE_MU_S_SIZE`,32 .toFixed(0)],[`SCATTERING_TEXTURE_NU_SIZE`,8 .toFixed(0)],[`IRRADIANCE_TEXTURE_WIDTH`,64 .toFixed(0)],[`IRRADIANCE_TEXTURE_HEIGHT`,16 .toFixed(0)],[`METER_TO_LENGTH_UNIT`,ch.toFixed(7)]])}),this.camera=e,this.atmosphere=n,this.overlay=null,this.shadow=null,this.shadowLength=null,this.lightingMask=null,this.hasNormals=!1,this.combinedScatteringTextures=!1,this.hasHigherOrderScatteringTexture=!1,this.shadowSampleCount=8,this.octEncodedNormal=a,this.reconstructNormal=o,this.singleMieScatteringTexture=u,this.higherOrderScatteringTexture=d,this.ellipsoid=f,this.correctAltitude=p,this.correctGeometricError=m,this.sunLight=g,this.skyLight=_,this.transmittance=v,this.inscatter=y,this.sky=x,this.sun=S,this.moon=C,this.ground=E}get mainCamera(){return this.camera}set mainCamera(e){this.camera=e}copyCameraSettings(e){let{projectionMatrix:t,matrixWorldInverse:n,projectionMatrixInverse:r,matrixWorld:i}=e,a=this.uniforms;a.get(`projectionMatrix`).value.copy(t),a.get(`viewMatrix`).value.copy(n),a.get(`inverseProjectionMatrix`).value.copy(r),a.get(`inverseViewMatrix`).value.copy(i);let o=e.getWorldPosition(a.get(`cameraPosition`).value),s=a.get(`worldToECEFMatrix`).value,c=sg.copy(o).applyMatrix4(s);try{let e=lg.setFromECEF(c).height,n=cg.set(0,this.ellipsoid.maximumRadius,-Math.max(0,e)).applyMatrix4(t);a.get(`geometricErrorCorrectionAmount`).value=lm(cm(n.y,41.5,13.8,0,1))}catch{return}let l=a.get(`altitudeCorrection`);this.correctAltitude?uh(c,this.atmosphere.bottomRadius,this.ellipsoid,l.value):l.value.setScalar(0)}updateOverlay(){let e=!1,{uniforms:t,defines:n,overlay:r}=this,i=n.has(`HAS_OVERLAY`),a=r!=null;return a!==i&&(a?n.set(`HAS_OVERLAY`,`1`):(n.delete(`HAS_OVERLAY`),t.get(`overlayBuffer`).value=null),e=!0),a&&(t.get(`overlayBuffer`).value=r.map),e}updateShadow(){let e=!1,{uniforms:t,defines:n,shadow:r}=this,i=n.has(`HAS_SHADOW`),a=r!=null;return a!==i&&(a?n.set(`HAS_SHADOW`,`1`):(n.delete(`HAS_SHADOW`),t.get(`shadowBuffer`).value=null),e=!0),a&&(n.get(`SHADOW_CASCADE_COUNT`)!==`${r.cascadeCount}`&&(n.set(`SHADOW_CASCADE_COUNT`,r.cascadeCount.toFixed(0)),e=!0),t.get(`shadowBuffer`).value=r.map,t.get(`shadowMapSize`).value=r.mapSize,t.get(`shadowIntervals`).value=r.intervals,t.get(`shadowMatrices`).value=r.matrices,t.get(`inverseShadowMatrices`).value=r.inverseMatrices,t.get(`shadowFar`).value=r.far,t.get(`shadowTopHeight`).value=r.topHeight),e}updateShadowLength(){let e=!1,{uniforms:t,defines:n,shadowLength:r}=this,i=n.has(`HAS_SHADOW_LENGTH`),a=r!=null;return a!==i&&(a?n.set(`HAS_SHADOW_LENGTH`,`1`):(n.delete(`HAS_SHADOW_LENGTH`),t.get(`shadowLengthBuffer`).value=null),e=!0),a&&(t.get(`shadowLengthBuffer`).value=r.map),e}updateLightingMask(){let e=!1,{uniforms:t,defines:n,lightingMask:r}=this,i=n.has(`HAS_LIGHTING_MASK`),a=r!=null;if(a!==i&&(a?n.set(`HAS_LIGHTING_MASK`,`1`):(n.delete(`HAS_LIGHTING_MASK`),t.get(`lightingMaskBuffer`).value=null),e=!0),a){t.get(`lightingMaskBuffer`).value=r.map;let i=n.get(`LIGHTING_MASK_CHANNEL`),a=r.channel;a!==i&&(/^[rgba]$/.test(a)?(n.set(`LIGHTING_MASK_CHANNEL`,a),e=!0):console.error(`Expression validation failed: ${a}`))}return e}update(e,t,n){this.copyCameraSettings(this.camera);let r=!1;r||=this.updateOverlay(),r||=this.updateShadow(),r||=this.updateShadowLength(),(r||=this.updateLightingMask())&&this.setChanged(),++this.uniforms.get(`frame`).value}get normalBuffer(){return this.uniforms.get(`normalBuffer`).value}set normalBuffer(e){this.uniforms.get(`normalBuffer`).value=e,this.hasNormals=e!=null}get irradianceTexture(){return this.uniforms.get(`irradiance_texture`).value}set irradianceTexture(e){this.uniforms.get(`irradiance_texture`).value=e}get scatteringTexture(){return this.uniforms.get(`scattering_texture`).value}set scatteringTexture(e){this.uniforms.get(`scattering_texture`).value=e}get transmittanceTexture(){return this.uniforms.get(`transmittance_texture`).value}set transmittanceTexture(e){this.uniforms.get(`transmittance_texture`).value=e}get singleMieScatteringTexture(){return this.uniforms.get(`single_mie_scattering_texture`).value}set singleMieScatteringTexture(e){this.uniforms.get(`single_mie_scattering_texture`).value=e,this.combinedScatteringTextures=e==null}get higherOrderScatteringTexture(){return this.uniforms.get(`higher_order_scattering_texture`).value}set higherOrderScatteringTexture(e){this.uniforms.get(`higher_order_scattering_texture`).value=e,this.hasHigherOrderScatteringTexture=e!=null}get ellipsoid(){return this._ellipsoid}set ellipsoid(e){this._ellipsoid=e,this.uniforms.get(`ellipsoidRadii`).value.copy(e.radii)}get worldToECEFMatrix(){return this.uniforms.get(`worldToECEFMatrix`).value}get sunDirection(){return this.uniforms.get(`sunDirection`).value}get sunAngularRadius(){return this.uniforms.get(`ATMOSPHERE`).value.sun_angular_radius}set sunAngularRadius(e){this.uniforms.get(`ATMOSPHERE`).value.sun_angular_radius=e,this.uniforms.get(`cosSunAngularRadius`).value=Math.cos(e)}get albedoScale(){return this.uniforms.get(`albedoScale`).value}set albedoScale(e){this.uniforms.get(`albedoScale`).value=e}get moonDirection(){return this.uniforms.get(`moonDirection`).value}get moonAngularRadius(){return this.uniforms.get(`moonAngularRadius`).value}set moonAngularRadius(e){this.uniforms.get(`moonAngularRadius`).value=e}get lunarRadianceScale(){return this.uniforms.get(`lunarRadianceScale`).value}set lunarRadianceScale(e){this.uniforms.get(`lunarRadianceScale`).value=e}get stbnTexture(){return this.uniforms.get(`stbnTexture`).value}set stbnTexture(e){this.uniforms.get(`stbnTexture`).value=e}get shadowRadius(){return this.uniforms.get(`shadowRadius`).value}set shadowRadius(e){this.uniforms.get(`shadowRadius`).value=e}};og([um(`OCT_ENCODED_NORMAL`)],dg.prototype,`octEncodedNormal`),og([um(`RECONSTRUCT_NORMAL`)],dg.prototype,`reconstructNormal`),og([um(`HAS_NORMALS`)],dg.prototype,`hasNormals`),og([um(`COMBINED_SCATTERING_TEXTURES`)],dg.prototype,`combinedScatteringTextures`),og([um(`HAS_HIGHER_ORDER_SCATTERING_TEXTURE`)],dg.prototype,`hasHigherOrderScatteringTexture`),og([um(`CORRECT_GEOMETRIC_ERROR`)],dg.prototype,`correctGeometricError`),og([um(`SUN_LIGHT`)],dg.prototype,`sunLight`),og([um(`SKY_LIGHT`)],dg.prototype,`skyLight`),og([um(`TRANSMITTANCE`)],dg.prototype,`transmittance`),og([um(`INSCATTER`)],dg.prototype,`inscatter`),og([um(`SKY`)],dg.prototype,`sky`),og([um(`SUN`)],dg.prototype,`sun`),og([um(`MOON`)],dg.prototype,`moon`),og([um(`GROUND`)],dg.prototype,`ground`),og([function(e,{min:t=-(2**53-1),max:n=2**53-1}={}){return(r,i)=>{r instanceof an?Object.defineProperty(r,i,{enumerable:!0,get(){let t=this.defines?.[e];return t==null?0:dm(t)},set(r){r!==this[i]&&(this.defines??={},this.defines[e]=om(r,t,n).toFixed(0),this.needsUpdate=!0)}}):Object.defineProperty(r,i,{enumerable:!0,get(){let t=this.defines.get(e);return t==null?0:dm(t)},set(r){r!==this[i]&&(this.defines.set(e,om(r,t,n).toFixed(0)),this.setChanged())}})}}(`SHADOW_SAMPLE_COUNT`,{min:1,max:16})],dg.prototype,`shadowSampleCount`);var fg=Object.defineProperty,pg=(e,t,n,r)=>{for(var i=void 0,a=e.length-1,o;a>=0;a--)(o=e[a])&&(i=o(t,n,i)||i);return i&&fg(t,n,i),i},mg=new I;function hg(e,t){let n=``,r=``;for(let e=1;e<t;++e)n+=`layout(location = ${e}) out float renderTarget${e};
`,r+=`renderTarget${e} = 0.0;
`;return e.replace(`#include <mrt_layout>`,n).replace(`#include <mrt_output>`,r)}var gg={ellipsoid:to.WGS84,correctAltitude:!0,renderTargetCount:1},_g=class extends ht{constructor(e,t=tg.DEFAULT){let{irradianceTexture:n=null,scatteringTexture:r=null,transmittanceTexture:i=null,singleMieScatteringTexture:a=null,higherOrderScatteringTexture:o=null,ellipsoid:s,correctAltitude:c,sunDirection:l,sunAngularRadius:u,renderTargetCount:d,...f}={...gg,...e};super({toneMapped:!1,depthWrite:!1,depthTest:!1,...f,uniforms:{cameraPosition:new P(new I),worldToECEFMatrix:new P(new sn),altitudeCorrection:new P(new I),sunDirection:new P(l?.clone()??new I),cosSunAngularRadius:new P(t.sunAngularRadius),ATMOSPHERE:t.toUniform(),SUN_SPECTRAL_RADIANCE_TO_LUMINANCE:new P(t.sunRadianceToRelativeLuminance),SKY_SPECTRAL_RADIANCE_TO_LUMINANCE:new P(t.skyRadianceToRelativeLuminance),irradiance_texture:new P(n),scattering_texture:new P(r),transmittance_texture:new P(i),single_mie_scattering_texture:new P(null),higher_order_scattering_texture:new P(null),...f.uniforms},defines:{PI:`${Math.PI}`,TRANSMITTANCE_TEXTURE_WIDTH:256 .toFixed(0),TRANSMITTANCE_TEXTURE_HEIGHT:64 .toFixed(0),SCATTERING_TEXTURE_R_SIZE:32 .toFixed(0),SCATTERING_TEXTURE_MU_SIZE:128 .toFixed(0),SCATTERING_TEXTURE_MU_S_SIZE:32 .toFixed(0),SCATTERING_TEXTURE_NU_SIZE:8 .toFixed(0),IRRADIANCE_TEXTURE_WIDTH:64 .toFixed(0),IRRADIANCE_TEXTURE_HEIGHT:16 .toFixed(0),METER_TO_LENGTH_UNIT:ch.toFixed(7),...f.defines}}),this.atmosphere=t,this.combinedScatteringTextures=!1,this.hasHigherOrderScatteringTexture=!1,this.singleMieScatteringTexture=a,this.higherOrderScatteringTexture=o,this.ellipsoid=s,this.correctAltitude=c,u!=null&&(this.sunAngularRadius=u),this.renderTargetCount=d}copyCameraSettings(e){let t=this.uniforms,n=e.getWorldPosition(t.cameraPosition.value),r=mg.copy(n).applyMatrix4(t.worldToECEFMatrix.value),i=t.altitudeCorrection.value;this.correctAltitude?uh(r,this.atmosphere.bottomRadius,this.ellipsoid,i):i.setScalar(0)}onBeforeCompile(e,t){e.fragmentShader=hg(e.fragmentShader,this.renderTargetCount)}onBeforeRender(e,t,n,r,i,a){this.copyCameraSettings(n)}get irradianceTexture(){return this.uniforms.irradiance_texture.value}set irradianceTexture(e){this.uniforms.irradiance_texture.value=e}get scatteringTexture(){return this.uniforms.scattering_texture.value}set scatteringTexture(e){this.uniforms.scattering_texture.value=e}get transmittanceTexture(){return this.uniforms.transmittance_texture.value}set transmittanceTexture(e){this.uniforms.transmittance_texture.value=e}get singleMieScatteringTexture(){return this.uniforms.single_mie_scattering_texture.value}set singleMieScatteringTexture(e){this.uniforms.single_mie_scattering_texture.value=e,this.combinedScatteringTextures=e==null}get higherOrderScatteringTexture(){return this.uniforms.higher_order_scattering_texture.value}set higherOrderScatteringTexture(e){this.uniforms.higher_order_scattering_texture.value=e,this.hasHigherOrderScatteringTexture=e!=null}get worldToECEFMatrix(){return this.uniforms.worldToECEFMatrix.value}get sunDirection(){return this.uniforms.sunDirection.value}get sunAngularRadius(){return this.uniforms.ATMOSPHERE.value.sun_angular_radius}set sunAngularRadius(e){this.uniforms.ATMOSPHERE.value.sun_angular_radius=e,this.uniforms.cosSunAngularRadius.value=Math.cos(e)}get renderTargetCount(){return this._renderTargetCount}set renderTargetCount(e){e!==this.renderTargetCount&&(this._renderTargetCount=e,this.needsUpdate=!0)}};pg([um(`COMBINED_SCATTERING_TEXTURES`)],_g.prototype,`combinedScatteringTextures`),pg([um(`HAS_HIGHER_ORDER_SCATTERING_TEXTURE`)],_g.prototype,`hasHigherOrderScatteringTexture`);var e_;{let e=e_||={};e.Sun=`Sun`,e.Moon=`Moon`,e.Mercury=`Mercury`,e.Venus=`Venus`,e.Earth=`Earth`,e.Mars=`Mars`,e.Jupiter=`Jupiter`,e.Saturn=`Saturn`,e.Uranus=`Uranus`,e.Neptune=`Neptune`,e.Pluto=`Pluto`,e.SSB=`SSB`,e.EMB=`EMB`,e.Star1=`Star1`,e.Star2=`Star2`,e.Star3=`Star3`,e.Star4=`Star4`,e.Star5=`Star5`,e.Star6=`Star6`,e.Star7=`Star7`,e.Star8=`Star8`}e_.Star1,e_.Star2,e_.Star3,e_.Star4,e_.Star5,e_.Star6,e_.Star7,e_.Star8;var t_;{let e=t_||={};e[e.From2000=0]=`From2000`,e[e.Into2000=1]=`Into2000`}var n_;{let e=n_||={};e[e.Pericenter=0]=`Pericenter`,e[e.Apocenter=1]=`Apocenter`}var r_;{let e=r_||={};e.Penumbral=`penumbral`,e.Partial=`partial`,e.Annular=`annular`,e.Total=`total`}var i_;{let e=i_||={};e[e.Invalid=0]=`Invalid`,e[e.Ascending=1]=`Ascending`,e[e.Descending=-1]=`Descending`}1/Math.sqrt(Math.PI),Math.sqrt(3)/(2*Math.sqrt(Math.PI)),to.WGS84;var a_=`precision highp float;
precision highp sampler3D;

#define RECIPROCAL_PI 0.3183098861837907

#include "core/raySphereIntersection"

#include "bruneton/definitions"

uniform AtmosphereParameters ATMOSPHERE;
uniform vec3 SUN_SPECTRAL_RADIANCE_TO_LUMINANCE;
uniform vec3 SKY_SPECTRAL_RADIANCE_TO_LUMINANCE;

uniform sampler2D transmittance_texture;
uniform sampler3D scattering_texture;
uniform sampler2D irradiance_texture;
uniform sampler3D single_mie_scattering_texture;
uniform sampler3D higher_order_scattering_texture;

#include "bruneton/common"
#include "bruneton/runtime"

uniform vec3 sunDirection;
uniform float cosSunAngularRadius;
uniform vec3 moonDirection;
uniform float moonAngularRadius;
uniform float lunarRadianceScale;
uniform vec3 groundAlbedo;

#include "sky"

#ifdef HAS_SHADOW_LENGTH
uniform sampler2D shadowLengthBuffer;
#endif // HAS_SHADOW_LENGTH

in vec2 vUv;
in vec3 vCameraPosition;
in vec3 vRayDirection;

layout(location = 0) out vec4 outputColor;

#include <mrt_layout>

void main() {
  float shadowLength = 0.0;
  #ifdef HAS_SHADOW_LENGTH
  shadowLength = texture(shadowLengthBuffer, vUv).r;
  #endif // HAS_SHADOW_LENGTH

  vec3 cameraPosition = vCameraPosition;
  vec3 rayDirection = normalize(vRayDirection);
  vec3 dRDdx = dFdx(rayDirection);
  vec3 dRDdy = dFdy(rayDirection);
  float fragmentAngle = length(dRDdx + dRDdy) / length(rayDirection);

  #ifdef GROUND_ALBEDO

  float r = length(cameraPosition);
  float mu = dot(cameraPosition, rayDirection) / r;
  bool intersectsGround = RayIntersectsGround(ATMOSPHERE, r, mu);
  if (intersectsGround) {
    float distanceToGround = raySphereFirstIntersection(
      cameraPosition,
      rayDirection,
      ATMOSPHERE.bottom_radius
    );
    vec3 groundPosition = rayDirection * distanceToGround + cameraPosition;
    vec3 surfaceNormal = normalize(groundPosition);
    vec3 skyIrradiance;
    vec3 sunIrradiance = GetSunAndSkyIrradiance(
      cameraPosition,
      surfaceNormal,
      sunDirection,
      skyIrradiance
    );
    vec3 transmittance;
    vec3 inscatter = GetSkyRadianceToPoint(
      cameraPosition,
      ATMOSPHERE.bottom_radius * surfaceNormal,
      shadowLength,
      sunDirection,
      transmittance
    );
    vec3 radiance = groundAlbedo * RECIPROCAL_PI * (sunIrradiance + skyIrradiance);
    outputColor.rgb = radiance * transmittance + inscatter;
  } else {
    outputColor.rgb = getSkyRadiance(
      cameraPosition,
      rayDirection,
      shadowLength,
      sunDirection,
      moonDirection,
      moonAngularRadius,
      lunarRadianceScale,
      fragmentAngle
    );
  }

  #else // GROUND_ALBEDO

  outputColor.rgb = getSkyRadiance(
    cameraPosition,
    rayDirection,
    shadowLength,
    sunDirection,
    moonDirection,
    moonAngularRadius,
    lunarRadianceScale,
    fragmentAngle
  );

  #endif // GROUND_ALBEDO

  outputColor.a = 1.0;

  #include <mrt_output>
}
`,o_=`precision highp float;
precision highp sampler3D;

uniform mat4 inverseProjectionMatrix;
uniform mat4 inverseViewMatrix;
uniform vec3 cameraPosition;
uniform mat4 worldToECEFMatrix;
uniform vec3 altitudeCorrection;

layout(location = 0) in vec3 position;

out vec2 vUv;
out vec3 vCameraPosition;
out vec3 vRayDirection;

void getCameraRay(out vec3 origin, out vec3 direction) {
  bool isPerspective = inverseProjectionMatrix[2][3] != 0.0; // 4th entry in the 3rd column

  if (isPerspective) {
    // Calculate the camera ray for a perspective camera.
    vec4 viewPosition = inverseProjectionMatrix * vec4(position, 1.0);
    vec4 worldDirection = inverseViewMatrix * vec4(viewPosition.xyz, 0.0);
    origin = cameraPosition;
    direction = worldDirection.xyz;
  } else {
    // Unprojected points to calculate direction.
    vec4 nearPoint = inverseProjectionMatrix * vec4(position.xy, -1.0, 1.0);
    vec4 farPoint = inverseProjectionMatrix * vec4(position.xy, -0.9, 1.0);
    nearPoint /= nearPoint.w;
    farPoint /= farPoint.w;

    // Calculate world values
    vec4 worldDirection = inverseViewMatrix * vec4(farPoint.xyz - nearPoint.xyz, 0.0);
    vec4 worldOrigin = inverseViewMatrix * nearPoint;

    // Outputs
    direction = worldDirection.xyz;
    origin = worldOrigin.xyz;
  }
}

void main() {
  vUv = position.xy * 0.5 + 0.5;

  vec3 direction, origin;
  getCameraRay(origin, direction);

  vec3 cameraPositionECEF = (worldToECEFMatrix * vec4(origin, 1.0)).xyz;
  vCameraPosition = (cameraPositionECEF + altitudeCorrection) * METER_TO_LENGTH_UNIT;
  vRayDirection = (worldToECEFMatrix * vec4(direction, 0.0)).xyz;

  gl_Position = vec4(position.xy, 1.0, 1.0);
}
`,s_=Object.defineProperty,c_=(e,t,n,r)=>{for(var i=void 0,a=e.length-1,o;a>=0;a--)(o=e[a])&&(i=o(t,n,i)||i);return i&&s_(t,n,i),i},l_={...gg,sun:!0,moon:!0,moonAngularRadius:.0045,lunarRadianceScale:1,ground:!0,groundAlbedo:new F(0)},u_=class extends _g{constructor(e){let{sun:t,moon:n,moonDirection:r,moonAngularRadius:i,lunarRadianceScale:a,ground:o,groundAlbedo:s,...c}={...l_,...e};super({name:`SkyMaterial`,glslVersion:et,vertexShader:o_,fragmentShader:mm(a_,{core:{raySphereIntersection:ah},bruneton:{common:dh,definitions:fh,runtime:ph},sky:ig}),...c,uniforms:{inverseProjectionMatrix:new P(new sn),inverseViewMatrix:new P(new sn),moonDirection:new P(r?.clone()??new I),moonAngularRadius:new P(i),lunarRadianceScale:new P(a),groundAlbedo:new P(s.clone()),shadowLengthBuffer:new P(null),...c.uniforms},defines:{PERSPECTIVE_CAMERA:`1`},depthWrite:!1,depthTest:!0}),this.shadowLength=null,this.sun=t,this.moon=n,this.ground=o}onBeforeRender(e,t,n,r,i,a){super.onBeforeRender(e,t,n,r,i,a);let{uniforms:o,defines:s}=this;o.inverseProjectionMatrix.value.copy(n.projectionMatrixInverse),o.inverseViewMatrix.value.copy(n.matrixWorld);let c=s.PERSPECTIVE_CAMERA!=null,l=n.isPerspectiveCamera===!0;l!==c&&(l?s.PERSPECTIVE_CAMERA=`1`:delete s.PERSPECTIVE_CAMERA,this.needsUpdate=!0);let u=this.groundAlbedo,d=s.GROUND_ALBEDO!=null,f=u.r!==0||u.g!==0||u.b!==0;f!==d&&(f?this.defines.GROUND_ALBEDO=`1`:delete this.defines.GROUND_ALBEDO,this.needsUpdate=!0);let p=this.shadowLength,m=s.HAS_SHADOW_LENGTH!=null,h=p!=null;h!==m&&(h?s.HAS_SHADOW_LENGTH=`1`:(delete s.HAS_SHADOW_LENGTH,o.shadowLengthBuffer.value=null),this.needsUpdate=!0),h&&(o.shadowLengthBuffer.value=p.map)}get moonDirection(){return this.uniforms.moonDirection.value}get moonAngularRadius(){return this.uniforms.moonAngularRadius.value}set moonAngularRadius(e){this.uniforms.moonAngularRadius.value=e}get lunarRadianceScale(){return this.uniforms.lunarRadianceScale.value}set lunarRadianceScale(e){this.uniforms.lunarRadianceScale.value=e}get groundAlbedo(){return this.uniforms.groundAlbedo.value}};c_([um(`SUN`)],u_.prototype,`sun`),c_([um(`MOON`)],u_.prototype,`moon`),c_([um(`GROUND`)],u_.prototype,`ground`);var d_=`precision highp float;
precision highp sampler3D;

#include "bruneton/definitions"

uniform AtmosphereParameters ATMOSPHERE;
uniform vec3 SUN_SPECTRAL_RADIANCE_TO_LUMINANCE;
uniform vec3 SKY_SPECTRAL_RADIANCE_TO_LUMINANCE;

uniform sampler2D transmittance_texture;
uniform sampler3D scattering_texture;
uniform sampler2D irradiance_texture;
uniform sampler3D single_mie_scattering_texture;
uniform sampler3D higher_order_scattering_texture;

#include "bruneton/common"
#include "bruneton/runtime"

uniform vec3 sunDirection;

in vec3 vCameraPosition;
in vec3 vRayDirection;

layout(location = 0) out vec4 outputColor;

#include <mrt_layout>

in vec3 vColor;

void main() {
  #if !defined(PERSPECTIVE_CAMERA)
  outputColor = vec4(0.0);
  discard; // Rendering celestial objects without perspective doesn't make sense.
  #endif // !defined(PERSPECTIVE_CAMERA)

  #ifdef BACKGROUND
  vec3 rayDirection = normalize(vRayDirection);
  float r = length(vCameraPosition);
  float mu = dot(vCameraPosition, rayDirection) / r;

  if (RayIntersectsGround(ATMOSPHERE, r, mu)) {
    discard;
  }

  vec3 transmittance;
  vec3 radiance = GetSkyRadiance(
    vCameraPosition,
    normalize(vRayDirection),
    0.0, // Shadow length
    sunDirection,
    transmittance
  );
  radiance += transmittance * vColor;
  outputColor = vec4(radiance, 1.0);
  #else // BACKGROUND
  outputColor = vec4(vColor, 1.0);
  #endif // BACKGROUND

  #include <mrt_output>
}
`,f_=`precision highp float;
precision highp sampler3D;

#define saturate(x) clamp(x, 0.0, 1.0)

uniform mat4 projectionMatrix;
uniform mat4 modelViewMatrix;
uniform mat4 viewMatrix;
uniform mat4 matrixWorld;
uniform vec3 cameraPosition;
uniform float cameraFar;
uniform mat4 worldToECEFMatrix;
uniform vec3 altitudeCorrection;
uniform float pointSize;
uniform vec2 magnitudeRange;
uniform float intensity;

layout(location = 0) in vec3 position;
layout(location = 1) in float magnitude;
layout(location = 2) in vec3 color;

out vec3 vCameraPosition;
out vec3 vRayDirection;
out vec3 vEllipsoidCenter;
out vec3 vColor;

void main() {
  // Magnitude is stored between 0 to 1 within the given range.
  float m = mix(magnitudeRange.x, magnitudeRange.y, magnitude);
  vec3 v = pow(vec3(10.0), -vec3(magnitudeRange, m) / 2.5);
  vColor = vec3(intensity * color);
  vColor *= saturate((v.z - v.y) / (v.x - v.y));

  #ifdef BACKGROUND
  vec3 worldDirection = normalize(matrixWorld * vec4(position, 1.0)).xyz;
  vec3 cameraPositionECEF = (worldToECEFMatrix * vec4(cameraPosition, 1.0)).xyz;
  vCameraPosition = (cameraPositionECEF + altitudeCorrection) * METER_TO_LENGTH_UNIT;
  vRayDirection = (worldToECEFMatrix * vec4(worldDirection, 0.0)).xyz;
  gl_Position =
    projectionMatrix * viewMatrix * vec4(cameraPosition + worldDirection * cameraFar, 1.0);
  #else // BACKGROUND
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  #endif // BACKGROUND

  gl_PointSize = pointSize;
}
`,p_=Object.defineProperty,m_=(e,t,n,r)=>{for(var i=void 0,a=e.length-1,o;a>=0;a--)(o=e[a])&&(i=o(t,n,i)||i);return i&&p_(t,n,i),i},h_={...gg,pointSize:1,intensity:1,background:!0,ground:!0},g_=class extends _g{constructor(e){let{pointSize:t,intensity:n,background:r,ground:i,...a}={...h_,...e};super({name:`StarsMaterial`,glslVersion:et,vertexShader:f_,fragmentShader:mm(d_,{bruneton:{common:dh,definitions:fh,runtime:ph}}),...a,uniforms:{projectionMatrix:new P(new sn),modelViewMatrix:new P(new sn),viewMatrix:new P(new sn),matrixWorld:new P(new sn),cameraFar:new P(0),pointSize:new P(0),magnitudeRange:new P(new ft(-2,8)),intensity:new P(n),...a.uniforms},defines:{PERSPECTIVE_CAMERA:`1`},depthWrite:!0,depthTest:!0}),this.pointSize=t,this.background=r,this.ground=i}onBeforeRender(e,t,n,r,i,a){super.onBeforeRender(e,t,n,r,i,a);let o=this.uniforms;o.projectionMatrix.value.copy(n.projectionMatrix),o.modelViewMatrix.value.copy(n.modelViewMatrix),o.viewMatrix.value.copy(n.matrixWorldInverse),o.matrixWorld.value.copy(i.matrixWorld),o.cameraFar.value=n.far,o.pointSize.value=this.pointSize*e.getPixelRatio();let s=n.isPerspectiveCamera===!0;this.defines.PERSPECTIVE_CAMERA!=null!==s&&(s?this.defines.PERSPECTIVE_CAMERA=`1`:delete this.defines.PERSPECTIVE_CAMERA,this.needsUpdate=!0)}get magnitudeRange(){return this.uniforms.magnitudeRange.value}get intensity(){return this.uniforms.intensity.value}set intensity(e){this.uniforms.intensity.value=e}};m_([um(`BACKGROUND`)],g_.prototype,`background`),m_([um(`GROUND`)],g_.prototype,`ground`),to.WGS84;var __=ph,e1=dh,t1=fh,n1=6360,r1=8,i1=25,a1=15,o1=40,s1=[];{let e=(e,t,n,r)=>Math.exp(-.5*((e-t)/(e<t?n:r))**2),t=[[380,0],[440,.001],[460,.0029],[480,.0068],[500,.0109],[520,.016],[540,.0272],[560,.0357],[575,.0401],[590,.0381],[602,.0432],[620,.0357],[640,.0255],[660,.0177],[680,.0112],[700,.0071],[740,.0031],[780,.0014]];for(let n=380;n<=780;n+=10){let r=n/1e3,i=Math.max(1,t.findIndex(e=>e[0]>=n)),[a,o]=[t[i-1],t[i]],s=(1-.18*Math.exp(-(((n-392)/14)**2))-.08*Math.exp(-(((n-430)/12)**2)))/(r**5*(Math.exp(14.388/(r*5.772))-1)),c=1.056*e(n,599.8,37.9,31)+.362*e(n,442,16,26.7)-.065*e(n,501.1,20.4,26.2),l=.821*e(n,568.8,46.9,40.5)+.286*e(n,530.9,16.3,31.1),u=1.217*e(n,437,11.8,36)+.681*e(n,459,26,13.8);s1.push({air:.008569*r**-4*(1+.0113*r**-2+13e-5*r**-4),ozone:a[1]+(o[1]-a[1])*(n-a[0])/(o[0]-a[0]),haze:(r/.55)**-1.3,r:s*(3.2406*c-1.5372*l-.4986*u),g:s*(-.9689*c+1.8758*l+.0415*u),b:s*(.0557*c-.204*l+1.057*u)})}}var c1=[[0,.622],[.017,.657],[.035,.691],[.061,.74],[.087,.784],[.122,.831],[.156,.868],[.208,.907],[.259,.934],[.342,.963],[.469,.988],[.574,1]];function l1(e){let t=c1.findIndex(t=>t[0]>=e);if(t<0)return 1;if(!t)return c1[0][1];let[n,r]=[c1[t-1],c1[t]];return n[1]+(r[1]-n[1])*(e-n[0])/(r[0]-n[0])}function u1(e,t){let n=n1+Math.max(t,0)/1e3,r=-n*e+Math.sqrt(Math.max(0,n*n*(e*e-1)+6420**2)),i=0,a=0,o=0;for(let t=1;t<=o1;t++){let s=r*(t/o1)**2,c=(o+s)/2,l=Math.max(Math.sqrt(n*n+c*c+2*n*c*e)-n1,0);i+=Math.exp(-l/r1)*(s-o),a+=Math.max(0,1-Math.abs(l-i1)/a1)*(s-o),o=s}return[i/r1,a/a1]}function d1(e,t,n,r=new F){let[i,a]=u1(e,t),o=0,s=0,c=0;for(let e of s1){let t=Math.exp(-e.air*i-e.ozone*a-e.haze*n);o+=e.r*t,s+=e.g*t,c+=e.b*t}return r.setRGB(Math.max(o,0),Math.max(s,0),Math.max(c,0))}var f1=636e4,p1=2.5239,m1=1e-5,X=tg.DEFAULT,h1=e=>{let t=String(+e.toPrecision(9));return/[.e]/.test(t)?t:t+`.`},g1=e=>`vec3(${h1(e.x??e.r)}, ${h1(e.y??e.g)}, ${h1(e.z??e.b)})`,_1=e=>`DensityProfile(DensityProfileLayer[2](${e.map(e=>`DensityProfileLayer(${[e.width,e.expTerm,e.expScale,e.linearTerm,e.constantTerm].map(h1).join(`, `)})`).join(`, `)}))`,e0=`
#ifndef FA_ATMOSPHERE
#define FA_ATMOSPHERE
precision highp sampler3D;
#define TRANSMITTANCE_TEXTURE_WIDTH 256
#define TRANSMITTANCE_TEXTURE_HEIGHT 64
#define SCATTERING_TEXTURE_R_SIZE 32
#define SCATTERING_TEXTURE_MU_SIZE 128
#define SCATTERING_TEXTURE_MU_S_SIZE 32
#define SCATTERING_TEXTURE_NU_SIZE 8
#define IRRADIANCE_TEXTURE_WIDTH 64
#define IRRADIANCE_TEXTURE_HEIGHT 16
#define COMBINED_SCATTERING_TEXTURES
#define GROUND
${t1}
const AtmosphereParameters ATMOSPHERE = AtmosphereParameters(
  ${g1(X.solarIrradiance)}, ${h1(X.sunAngularRadius)}, ${h1(X.bottomRadius/1e3)}, ${h1(X.topRadius/1e3)},
  ${_1(X.rayleighDensity)}, ${g1(X.rayleighScattering)}, ${_1(X.mieDensity)}, ${g1(X.mieScattering)}, ${g1(X.mieExtinction)}, ${h1(X.miePhaseFunctionG)},
  ${_1(X.absorptionDensity)}, ${g1(X.absorptionExtinction)}, ${g1(X.groundAlbedo)}, ${h1(X.muSMin)});
const vec3 SUN_SPECTRAL_RADIANCE_TO_LUMINANCE = ${g1(X.sunRadianceToRelativeLuminance)};
const vec3 SKY_SPECTRAL_RADIANCE_TO_LUMINANCE = ${g1(X.skyRadianceToRelativeLuminance)};
uniform sampler2D transmittance_texture, irradiance_texture;
uniform sampler3D scattering_texture, single_mie_scattering_texture; // the second is part of the first and never read
${e1}
${__}
uniform vec3 uAtmLow;          // the same at the horizon
uniform vec3 uAtmTint;         // what three wavelengths miss: the ozone layer takes more red and orange from long twilight paths
uniform float uAtmScale;       // library units to scene units, with pre-exposure
uniform vec3 uAtmSun, uAtmMoon; // directions
uniform vec2 uAtmE;            // share of sunlight from the sun (falls to 0 in deep twilight, where the tables end) and from the moon (0 by day)
vec3 atmPos(vec3 p) { return vec3(p.x, p.y + ${h1(f1)}, p.z) * 1e-3; }
/** Radiance of the clear sky seen from p along d, and the transmittance to space. */
vec3 atmSky(vec3 p, vec3 d, out vec3 T) {
  vec3 c = atmPos(p), s = vec3(0.); T = vec3(1.);
  if (uAtmE.x > 0.) s = GetSkyRadiance(c, d, 0., uAtmSun, T) * uAtmE.x;
  if (uAtmE.y > 0.) s += GetSkyRadiance(c, d, 0., uAtmMoon, T) * uAtmE.y;
  return s * uAtmScale * mix(uAtmLow, uAtmTint, smoothstep(.0, .35, d.y));
}
#endif
`;function t0(e){let t=new Uint16Array(e),n=new Float32Array(t.length);for(let e=0;e<t.length;e++)n[e]=le.fromHalfFloat(t[e]);return n}var n0=class{uniforms={transmittance_texture:{value:null},irradiance_texture:{value:null},scattering_texture:{value:null},single_mie_scattering_texture:{value:null},uAtmLow:{value:new I(1,1,1)},uAtmScale:{value:p1},uAtmSun:{value:new I(0,1,0)},uAtmMoon:{value:new I(0,1,0)},uAtmE:{value:new ft(1,0)},uAtmTint:{value:new I(1,1,1)}};ready=!1;T=new Float32Array(4).fill(1);I=new Float32Array(4).fill(.1);fit=null;async load(e=`/lib/atmosphere/`){let t=async t=>{let n=await fetch(e+t+`.bin`);if(!n.ok)throw Error(`${e+t}.bin: ${n.status}`);return n.arrayBuffer()},[n,r,i]=await Promise.all([t(`transmittance`),t(`irradiance`),this.scattering().catch(()=>t(`scattering`))]),a=e=>(e.format=pe,e.type=A,e.minFilter=e.magFilter=ct,e.wrapS=e.wrapT=dt,e.generateMipmaps=!1,e.needsUpdate=!0,e);this.uniforms.transmittance_texture.value=a(new te(new Uint16Array(n),256,64)),this.uniforms.irradiance_texture.value=a(new te(new Uint16Array(r),64,16));let o=new me(new Uint16Array(i),256,128,32);o.wrapR=dt,this.uniforms.scattering_texture.value=this.uniforms.single_mie_scattering_texture.value=a(o),this.T=t0(n),this.I=t0(r),this.fit=null,this.ready=!0}partly=!1;async rest(e){if(!this.partly)return;this.partly=!1;let t=new Uint16Array(await this.scattering(!0)),n=this.uniforms.scattering_texture.value,r=e.getContext(),i=e.state;n.image.data.set(t);let a=e.properties.get(n).__webglTexture;if(a){for(let e=0;e<32;e+=4)i.activeTexture(r.TEXTURE0),i.bindTexture(r.TEXTURE_3D,a),i.pixelStorei(r.UNPACK_ALIGNMENT,4),i.pixelStorei(r.UNPACK_FLIP_Y_WEBGL,!1),i.pixelStorei(r.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),i.pixelStorei(r.UNPACK_ROW_LENGTH,0),i.pixelStorei(r.UNPACK_IMAGE_HEIGHT,0),i.pixelStorei(r.UNPACK_SKIP_PIXELS,0),i.pixelStorei(r.UNPACK_SKIP_ROWS,0),i.pixelStorei(r.UNPACK_SKIP_IMAGES,0),r.texSubImage3D(r.TEXTURE_3D,0,0,0,e,256,128,4,r.RGBA,r.HALF_FLOAT,t,e*131072),await new Promise(e=>requestAnimationFrame(e));i.unbindTexture()}}async scattering(e=!1){if(!e){let e=await fetch(l+`first/sky/scattering.z`).catch(()=>null);if(e?.ok&&!(e.headers.get(`content-type`)??``).startsWith(`text/html`)){let t=await d(await e.arrayBuffer()),n=131072,r=t.length/2/n,i=n*r/4,a=n*r,o=new Uint16Array(n*32);for(let e=0;e<4;e++)for(let n=0,r=e*i,s=e;n<i;n++,r++,s+=4)o[s]=t[r]|t[a+r]<<8;for(let e=r;e<32;e++)o.copyWithin(e*n,(r-1)*n,r*n);return this.partly=!0,o.buffer}}let t=await fetch(l+`sky/scattering.z`);if(!t.ok||!t.body||(t.headers.get(`content-type`)??``).startsWith(`text/html`))throw Error(`no packed table`);let n=await d(await t.arrayBuffer()),r=n.length/2,i=r/4,a=new Uint16Array(r);if(r!==4194304)throw Error(`packed table of another size`);for(let e=0;e<4;e++)for(let t=0,o=e*i,s=e;t<i;t++,o++,s+=4)a[s]=n[o]|n[r+o]<<8;return a.buffer}sample(e,t,n,r,i,a){if(e.length<t*n*4)return a.setRGB(e[0],e[1],e[2]);r=Math.min(Math.max(r,0),1)*(t-1),i=Math.min(Math.max(i,0),1)*(n-1);let o=Math.min(r|0,t-2),s=Math.min(i|0,n-2),c=r-o,l=i-s,u=(s*t+o)*4,d=[0,0,0];for(let n=0;n<3;n++)d[n]=(e[u+n]*(1-c)+e[u+4+n]*c)*(1-l)+(e[u+t*4+n]*(1-c)+e[u+t*4+4+n]*c)*l;return a.setRGB(d[0],d[1],d[2])}disc(e,t){let n=X.bottomRadius+Math.max(t,1),r=X.bottomRadius/n,i=-Math.sqrt(1-r*r),a=X.sunAngularRadius;return L.smoothstep(e-i,-r*a,r*a)}tableSun(e,t,n){let r=X.bottomRadius,i=X.topRadius,a=r+Math.max(t,1),o=Math.sqrt(i*i-r*r),s=Math.sqrt(a*a-r*r),c=Math.max(0,-a*e+Math.sqrt(Math.max(0,a*a*(e*e-1)+i*i))),l=i-a,u=s+o,d=X.solarIrradiance,f=X.sunRadianceToRelativeLuminance;return this.sample(this.T,256,64,(c-l)/(u-l),s/o,n),n.setRGB(n.r*d.x*f.x*p1,n.g*d.y*f.y*p1,n.b*d.z*f.z*p1)}sun(e,t,n=new F,r=0){if(!this.fit){let e=Math.sin(L.degToRad(35));this.fit=this.tableSun(e,250,new F);let t=d1(e,250,0);this.fit.setRGB(this.fit.r/t.r,this.fit.g/t.g,this.fit.b/t.b)}let i=this.disc(e,t);return i>0?d1(e,t,r,n).multiply(this.fit).multiplyScalar(i):n.setRGB(0,0,0)}sky(e,t,n=new F){this.sample(this.I,64,16,e*.5+.5,t/(X.topRadius-X.bottomRadius),n);let r=X.skyRadianceToRelativeLuminance;return n.setRGB(n.r*r.x*p1,n.g*r.y*p1,n.b*r.z*p1)}},r0=`
${e0}
${si}
uniform vec3 uGlow, uTownGlow, uEye; varying vec2 vUv;
void main(){ vec3 T, d = domeDir((vUv - .5) * ${(256/255).toFixed(6)} + .5); d = normalize(vec3(d.x, max(d.y, .0008), d.z)); float h = d.y;
  gl_FragColor = vec4(min(atmSky(uEye, d, T) + uGlow * (1. + 1.2 * exp(-h * 5.)) + uTownGlow * exp(-h * 7.), vec3(6e4)), 1.); }`,i0=`
${si}
#ifndef FA_AIR
#define FA_AIR
uniform sampler2D tSkyTable; uniform float uSkyGain;
/** Clean air seen from the eye towards the sky, no haze, no sun disc. */
vec3 clearSky(vec3 d) { return textureLod(tSkyTable, (domeUV(d) - .5) * ${(255/256).toFixed(6)} + .5, 0.).rgb * uSkyGain; }
uniform vec4 uHaze;      // x extinction per metre at the reference height, y scale height, z reference height, w forward lobe g
uniform vec3 uHazeSun;   // sun (or moon) irradiance that reaches the haze
uniform vec3 uHazeAmb, uTownAir;   // mean radiance around a point in the haze
uniform vec3 uKeyDir;    // direction of that sun or moon
float airHG(float mu, float g) { float k = 1. + g * g - 2. * g * mu; return (1. - g * g) / (12.56637 * k * sqrt(k)); }
/** Haze and mist droplets: a strong forward lobe, a broad one, a little backwards. */
float hazePhase(float mu) { return .55 * airHG(mu, uHaze.w) + .38 * airHG(mu, .35) + .07 * airHG(mu, -.3); }
float avgT(float t) { return t < 1e-3 ? 1. - .5 * t : (1. - exp(-t)) / t; }
vec3 avgT(vec3 t) { return mix((1. - exp(-t)) / max(t, 1e-6), 1. - .5 * t, vec3(lessThan(t, vec3(1e-3)))); }
/** Optical depth of a layer that thins out exponentially, from height y0 to y1 over length L. */
float expDepth(float y0, float y1, float L, float ref, float H) {
  float a = exp(-clamp((y0 - ref) / H, -6., 60.)), b = exp(-clamp((y1 - ref) / H, -6., 60.)), d = (y1 - y0) / H;
  return L * (abs(d) < 1e-3 ? .5 * (a + b) : (a - b) / d);
}
/** The same up to space along a direction, with the bend of the earth. */
float expDepthSky(float y0, float dy, float ref, float H) {
  float a = exp(-clamp((y0 - ref) / H, -6., 60.)), c = sqrt(H * 2. / (3.14159 * ${f1.toFixed(1)}));
  return a * H / sqrt(dy * dy * step(0., dy) + c * c) * (dy < 0. ? 1. + min(-dy, .05) * 20. : 1.);
}
/** Mean depth, 0..1 of the path, that light scattered by an even medium of optical depth t comes from. */
float meanDepth(float t) { return t < .05 ? .5 - t / 12. : 1. / t - exp(-t) / (1. - exp(-t)); }
uniform vec4 uSea;       // a sea of fog in the valley: extinction per metre, top (m above sea), height over which it thins out, waviness
/** Optical depth of a layer that is even below its top and thins out above it. */
float seaDepth(vec3 p, vec3 q, float L) {
  if (uSea.x <= 0.) return 0.; float top = uSea.y, H = uSea.z, a = min(p.y, q.y), b = max(p.y, q.y);
  if (a > top + 6. * H) return 0.;
  if (uSea.w > 0.) { vec3 r = q - p; float t = clamp((top - p.y) / (abs(r.y) < .01 ? -.01 : r.y), 0., 1.); vec2 c = (p + r * t).xz; top += uSea.w * (sin(c.x * .0051 + 1.3 * sin(c.y * .0032)) + sin(c.y * .0074 + 1.7 * sin(c.x * .0047)) + .5 * sin((c.x + c.y) * .019)); }
  float v = max(min(b, top) - min(a, top), 0.) + H * (exp(-max(a - top, 0.) / H) - exp(-max(b - top, 0.) / H)), dy = b - a;
  return uSea.x * (dy < .5 ? L * exp(-max(a - top, 0.) / H) : v * L / dy);
}
vec3 hazeSource(vec3 d) { return uHazeSun * hazePhase(dot(d, uKeyDir)) + uHazeAmb + uTownAir * (.55 - .45 * dot(d, vec3(.75, 0., -.66))) * exp(-7. * max(d.y, 0.)); }
const vec3 AIR_R = vec3(5.802e-6, 1.3558e-5, 3.31e-5); const float AIR_M = 4.44e-6;
/** What clean air lets through from space. */
vec3 skyT(vec3 p, vec3 d) { return exp(-AIR_R * expDepthSky(p.y, d.y, 0., 8000.) - AIR_M * expDepthSky(p.y, d.y, 0., 1200.)); }
/** Towards a low evening sun: what is bright is held back, its colour is not. x how much, y colour. */
uniform vec4 uHold;
vec3 skyHold(vec3 c) {
  if (uHold.x <= 0.) return c; float l = dot(c, vec3(.2126, .7152, .0722)); c *= pow(1. + uHold.x * l, -uHold.y);
  float w = clamp((c.r - c.b) / max(c.r + c.b, 1e-4) * 3., -1., 1.); l = dot(c, vec3(.2126, .7152, .0722)); return max(l + (c - l) * (1. + (w > 0. ? uHold.z : uHold.w) * abs(w)), vec3(0.));
}
/** Light added between p and q, and the share of q's light that arrives. The clean air part is the sky in that direction, as much of it as fits in the path:
    no difference of two large table values, so it stays clean over short paths and in deep twilight, and ends exactly in the sky. */
vec3 airTo(vec3 p, vec3 q, out vec3 T) {
  vec3 r = q - p; float L = length(r); vec3 d = r / max(L, 1e-4); float y1 = max(q.y, 0.);
  vec3 t = AIR_R * expDepth(p.y, y1, L, 0., 8000.) + AIR_M * expDepth(p.y, y1, L, 0., 1200.); T = exp(-t);
  vec3 u = normalize(vec3(d.x, max(d.y, .004), d.z)), s = clearSky(u), Ts = skyT(p, u);
  s *= min((1. - T) / max(1. - Ts, vec3(1e-3)), vec3(1.));
  float th = uHaze.x * expDepth(p.y, y1, L, uHaze.z, uHaze.y) + seaDepth(p, q, L), h = exp(-th);
  s = s * avgT(th) + hazeSource(d) * (1. - h) * exp(-t * meanDepth(th)); T *= h; return skyHold(s);
}
/** What haze does to a sky of colour c, of which the part air comes from clean air alone (Ts lets through). Ends as airTo ends for land at the horizon. */
vec3 hazeOver(vec3 p, vec3 d, vec3 c, vec3 air, vec3 Ts) {
  float L = expDepthSky(p.y, d.y, uHaze.z, uHaze.y), t = uHaze.x * L, h = exp(-t); vec3 k = (AIR_R + AIR_M) * L, f = air * min((1. - exp(-k)) / max(1. - Ts, vec3(1e-3)), vec3(1.));
  return max(c - f, vec3(0.)) * h + f * avgT(t) + hazeSource(d) * (1. - h) * exp(-k * meanDepth(t));
}
#endif
`,a0=`
${i0}
${ci}
#ifndef FA_SKY
#define FA_SKY
vec3 airT(vec3 p, float y1, float L) { return exp(-AIR_R * expDepth(p.y, y1, L, 0., 8000.) - AIR_M * expDepth(p.y, y1, L, 0., 1200.)); }
uniform float uRim;
vec3 skyAll(vec3 p, vec3 d, vec3 far) {
  vec3 Ts = skyT(p, d), s = clearSky(d), c = s + far * Ts; float mu = dot(d, uKeyDir);
  vec2 ci = cirrusAt(d, mu);
  if (ci.y < 1.) { float L = min(uCirrus.w / max(d.y, .02), 1.5e5); vec3 T = airT(p, p.y + uCirrus.w, L), f = s * min((1. - T) / max(1. - Ts, vec3(1e-3)), vec3(1.)); c = c * ci.y + f * (1. - ci.y) + T * (uCirrusSun * ci.x + uCloudSky * .22 * (1. - ci.y)); }
  if (uCloudsOn > 0.) { vec4 k = cloudsAt(d); float L = k.a; vec3 T = airT(p, p.y + L * d.y, L), f = s * min((1. - T) / max(1. - Ts, vec3(1e-3)), vec3(1.));
    c = c * k.b + f * (1. - k.b) + T * (uCloudSun * k.r + uCloudSky * k.g + uCloudTown * (1. - k.b));
    if (uRim > 0.) c += T * uCloudSun * uRim * (1. - k.b) * pow(max(k.b, 0.), .35) * pow(max(mu, 0.), 6.); }          // against a low sun the thin edges of a cloud light up
  return hazeOver(p, d, c, s, Ts);
}
#endif
`,o0=class{u={uHaze:{value:new N(5e-5,900,240,.78)},uHazeSun:{value:new F},uHazeAmb:{value:new F},uTownAir:{value:new F},uHold:{value:new N},uRim:{value:0},uKeyDir:{value:new I(0,1,0)},tSkyTable:{value:null},uSkyGain:{value:1},uSea:{value:new N(0,195,14,7)}}},s0=`
uniform int uFace;
vec3 faceDir(vec2 uv) { vec2 p = uv * 2. - 1.;
  return normalize(uFace == 0 ? vec3(1., -p.y, -p.x) : uFace == 1 ? vec3(-1., -p.y, p.x) : uFace == 2 ? vec3(p.x, 1., p.y) : uFace == 3 ? vec3(p.x, -1., -p.y) : uFace == 4 ? vec3(p.x, -p.y, 1.) : vec3(-p.x, -p.y, -1.)); }
`,c0=[(e,t)=>[1,-t,-e],(e,t)=>[-1,-t,e],(e,t)=>[e,1,t],(e,t)=>[e,-1,-t],(e,t)=>[e,-t,1],(e,t)=>[-e,-t,-1]],l0=16,u0=class{r;cube;sh=new it;small=new j(96,l0,{type:A,generateMipmaps:!1,minFilter:T,magFilter:T,depthBuffer:!1});pmrem;pmremRT;draw;copy;filter;buf=new Uint16Array(6144);busy=!1;constructor(e,t,n,r=128){this.r=e,this.cube=new o(r,{type:A,generateMipmaps:!0,minFilter:ut,magFilter:ct,depthBuffer:!1}),this.cube.texture.name=`sky-cube`,this.draw=new C(`sky-cube`,`#include <common>
${t}
${s0}
varying vec2 vUv; void main(){ gl_FragColor = vec4(min(skyRadianceEnv(faceDir(vUv)), vec3(6e4)), 1.); }`,{...n,uFace:{value:0}}),this.copy=new C(`sky-cube-small`,`${s0}
varying vec2 vUv; uniform samplerCube tCube; uniform float uLod; void main(){ gl_FragColor = textureLod(tCube, faceDir(vUv), uLod); }`,{tCube:{value:this.cube.texture},uFace:{value:0},uLod:{value:Math.log2(r/l0)}}),this.pmrem=new s(e),this.filter=new C(`sky-cube-filter`,`${s0}
varying vec2 vUv; uniform samplerCube tCube; uniform float uRough, uBias; uniform int uN;
      void main(){ vec3 N = faceDir(vUv); if (uRough < .001) { gl_FragColor = textureLod(tCube, N, 0.); return; }
        float a2 = uRough * uRough * uRough * uRough, w = 0.; vec3 up = abs(N.y) < .99 ? vec3(0., 1., 0.) : vec3(1., 0., 0.), t = normalize(cross(up, N)), b = cross(N, t), c = vec3(0.);
        for (int i = 0; i < uN; i++) { float x = (float(i) + .5) / float(uN), q = 1. / (1. - x + a2 * x), l = (1. - x - a2 * x) * q; if (l <= 0.) continue;
          float f = float(i) * 2.399963, s = sqrt(max(1. - l * l, 0.)); c += textureLod(tCube, N * l + (t * cos(f) + b * sin(f)) * s, max(log2(a2 * q) + uBias, 0.)).rgb * l; w += l; }
        gl_FragColor = vec4(c / w, 1.); }`,{tCube:{value:this.cube.texture},uFace:{value:0},uRough:{value:0},uBias:{value:0},uN:{value:24}})}face(e){this.draw.u.uFace.value=e,this.cube.texture.generateMipmaps=e===5,this.draw.render(this.r,this.cube,e)}reflections(){this.pmremRT??=this.pmrem.fromCubemap(this.cube.texture);for(let e=0;e<6;e++)this.refine(e);return this.pmremRT.texture}refine(e){let t=this.pmremRT,n=t.width,r=t.texture.mipmaps.length-1,i=this.filter.u,a=this.cube.width;i.uFace.value=e;for(let o=0;o<=r;o++){let s=1-Math.sqrt(1-o/r),c=o<3?24:40;i.uRough.value=s,i.uN.value=c,i.uBias.value=s>0?Math.log2(a)+.5*Math.log2(6/(c*s**4))+.5:0,t.viewport.set(0,0,n>>o,n>>o),this.filter.render(this.r,t,e,o)}t.viewport.set(0,0,n,n)}project(e,t){if(this.busy&&!e)return;let n=this.small,r=this.r.autoClear;this.r.autoClear=!1;for(let e=0;e<6;e++)this.copy.u.uFace.value=e,n.viewport.set(e*l0,0,l0,l0),this.copy.render(this.r,n);n.viewport.set(0,0,96,l0),this.r.autoClear=r,this.r.setRenderTarget(null),e?(this.r.readRenderTargetPixels(n,0,0,96,l0,this.buf),this.solve(),t(this.sh)):(this.busy=!0,this.r.readRenderTargetPixelsAsync(n,0,0,96,l0,this.buf).then(()=>{this.busy=!1,this.solve(),t(this.sh)},()=>{this.busy=!1}))}solve(){let e=this.sh.coefficients,t=Array(9).fill(0),n=new I,r=le.fromHalfFloat,i=0;for(let t of e)t.set(0,0,0);let a=this.buf;for(let o=0;o<6;o++)for(let s=0;s<l0;s++)for(let c=0;c<l0;c++){let l=(c+.5)/l0*2-1,u=(s+.5)/l0*2-1,d=1+l*l+u*u,f=4/(Math.sqrt(d)*d),p=(s*l0*6+o*l0+c)*4;n.fromArray(c0[o](l,u)).normalize(),it.getBasisAt(n,t),i+=f;let m=r(a[p])*f,h=r(a[p+1])*f,g=r(a[p+2])*f;for(let n=0;n<9;n++)e[n].x+=t[n]*m,e[n].y+=t[n]*h,e[n].z+=t[n]*g}for(let t of e)t.multiplyScalar(4*Math.PI/i)}},d0=173.1446326846693,f0=149597870.69098932,Z=.017453292519943295,p0=.26179938779914946,m0=57.29577951308232,h0=3.819718634205488,g0=365.24217,_0=new Date(`2000-01-01T12:00:00Z`),ev=2*Math.PI,tv=180/Math.PI*3600,nv=484813681109536e-20,rv=648e3,iv=2*rv,av=7292115e-11,ov=-.17-5*Math.log10(rv/Math.PI),sv=.996647180302104,cv=sv*sv,lv=6378.1366,uv=lv/f0,dv=.0002959122082855911,fv=2.825345909524226e-7,pv=8.459715185680659e-8,mv=1.292024916781969e-8,hv=1.524358900784276e-8;function gv(e){if(e!==!0&&e!==!1)throw console.trace(),`Value is not boolean: ${e}`;return e}function _v(e){if(!Number.isFinite(e))throw console.trace(),`Value is not a finite number: ${e}`;return e}function ey(e){return e-Math.floor(e)}function ty(e,t){let n=e.x*e.x+e.y*e.y+e.z*e.z;if(Math.abs(n)<1e-8)throw`AngleBetween: first vector is too short.`;let r=t.x*t.x+t.y*t.y+t.z*t.z;if(Math.abs(r)<1e-8)throw`AngleBetween: second vector is too short.`;let i=(e.x*t.x+e.y*t.y+e.z*t.z)/Math.sqrt(n*r);return i<=-1?180:i>=1?0:m0*Math.acos(i)}var Q;{let e=Q||={};e.Sun=`Sun`,e.Moon=`Moon`,e.Mercury=`Mercury`,e.Venus=`Venus`,e.Earth=`Earth`,e.Mars=`Mars`,e.Jupiter=`Jupiter`,e.Saturn=`Saturn`,e.Uranus=`Uranus`,e.Neptune=`Neptune`,e.Pluto=`Pluto`,e.SSB=`SSB`,e.EMB=`EMB`,e.Star1=`Star1`,e.Star2=`Star2`,e.Star3=`Star3`,e.Star4=`Star4`,e.Star5=`Star5`,e.Star6=`Star6`,e.Star7=`Star7`,e.Star8=`Star8`}var ny=[Q.Star1,Q.Star2,Q.Star3,Q.Star4,Q.Star5,Q.Star6,Q.Star7,Q.Star8],ry=[{ra:0,dec:0,dist:0},{ra:0,dec:0,dist:0},{ra:0,dec:0,dist:0},{ra:0,dec:0,dist:0},{ra:0,dec:0,dist:0},{ra:0,dec:0,dist:0},{ra:0,dec:0,dist:0},{ra:0,dec:0,dist:0}];function iy(e){let t=function(e){let t=ny.indexOf(e);return t>=0?ry[t]:null}(e);return t&&t.dist>0?t:null}var ay;{let e=ay||={};e[e.From2000=0]=`From2000`,e[e.Into2000=1]=`Into2000`}var oy={Mercury:[[[[4.40250710144,0,0],[.40989414977,1.48302034195,26087.9031415742],[.050462942,4.47785489551,52175.8062831484],[.00855346844,1.16520322459,78263.70942472259],[.00165590362,4.11969163423,104351.61256629678],[.00034561897,.77930768443,130439.51570787099],[7583476e-11,3.71348404924,156527.41884944518]],[[26087.90313685529,0,0],[.01131199811,6.21874197797,26087.9031415742],[.00292242298,3.04449355541,52175.8062831484],[.00075775081,6.08568821653,78263.70942472259],[.00019676525,2.80965111777,104351.61256629678]]],[[[.11737528961,1.98357498767,26087.9031415742],[.02388076996,5.03738959686,52175.8062831484],[.01222839532,3.14159265359,0],[.0054325181,1.79644363964,78263.70942472259],[.0012977877,4.83232503958,104351.61256629678],[.00031866927,1.58088495658,130439.51570787099],[7963301e-11,4.60972126127,156527.41884944518]],[[.00274646065,3.95008450011,26087.9031415742],[.00099737713,3.14159265359,0]]],[[[.39528271651,0,0],[.07834131818,6.19233722598,26087.9031415742],[.00795525558,2.95989690104,52175.8062831484],[.00121281764,6.01064153797,78263.70942472259],[.00021921969,2.77820093972,104351.61256629678],[4354065e-11,5.82894543774,130439.51570787099]],[[.0021734774,4.65617158665,26087.9031415742],[.00044141826,1.42385544001,52175.8062831484]]]],Venus:[[[[3.17614666774,0,0],[.01353968419,5.59313319619,10213.285546211],[.00089891645,5.30650047764,20426.571092422],[5477194e-11,4.41630661466,7860.4193924392],[3455741e-11,2.6996444782,11790.6290886588],[2372061e-11,2.99377542079,3930.2096962196],[1317168e-11,5.18668228402,26.2983197998],[1664146e-11,4.25018630147,1577.3435424478],[1438387e-11,4.15745084182,9683.5945811164],[1200521e-11,6.15357116043,30639.856638633]],[[10213.28554621638,0,0],[.00095617813,2.4640651111,10213.285546211],[7787201e-11,.6247848222,20426.571092422]]],[[[.05923638472,.26702775812,10213.285546211],[.00040107978,1.14737178112,20426.571092422],[.00032814918,3.14159265359,0]],[[.00287821243,1.88964962838,10213.285546211]]],[[[.72334820891,0,0],[.00489824182,4.02151831717,10213.285546211],[1658058e-11,4.90206728031,20426.571092422],[1378043e-11,1.12846591367,11790.6290886588],[1632096e-11,2.84548795207,7860.4193924392],[498395e-11,2.58682193892,9683.5945811164],[221985e-11,2.01346696541,19367.1891622328],[237454e-11,2.55136053886,15720.8387848784]],[[.00034551041,.89198706276,10213.285546211]]]],Earth:[[[[1.75347045673,0,0],[.03341656453,4.66925680415,6283.0758499914],[.00034894275,4.62610242189,12566.1516999828],[3417572e-11,2.82886579754,3.523118349],[3497056e-11,2.74411783405,5753.3848848968],[3135899e-11,3.62767041756,77713.7714681205],[2676218e-11,4.41808345438,7860.4193924392],[2342691e-11,6.13516214446,3930.2096962196],[1273165e-11,2.03709657878,529.6909650946],[1324294e-11,.74246341673,11506.7697697936],[901854e-11,2.04505446477,26.2983197998],[1199167e-11,1.10962946234,1577.3435424478],[857223e-11,3.50849152283,398.1490034082],[779786e-11,1.17882681962,5223.6939198022],[99025e-10,5.23268072088,5884.9268465832],[753141e-11,2.53339052847,5507.5532386674],[505267e-11,4.58292599973,18849.2275499742],[492392e-11,4.20505711826,775.522611324],[356672e-11,2.91954114478,.0673103028],[284125e-11,1.89869240932,796.2980068164],[242879e-11,.34481445893,5486.777843175],[317087e-11,5.84901948512,11790.6290886588],[271112e-11,.31486255375,10977.078804699],[206217e-11,4.80646631478,2544.3144198834],[205478e-11,1.86953770281,5573.1428014331],[202318e-11,2.45767790232,6069.7767545534],[126225e-11,1.08295459501,20.7753954924],[155516e-11,.83306084617,213.299095438]],[[6283.0758499914,0,0],[.00206058863,2.67823455808,6283.0758499914],[4303419e-11,2.63512233481,12566.1516999828]],[[8721859e-11,1.07253635559,6283.0758499914]]],[[],[[.00227777722,3.4137662053,6283.0758499914],[3805678e-11,3.37063423795,12566.1516999828]]],[[[1.00013988784,0,0],[.01670699632,3.09846350258,6283.0758499914],[.00013956024,3.05524609456,12566.1516999828],[308372e-10,5.19846674381,77713.7714681205],[1628463e-11,1.17387558054,5753.3848848968],[1575572e-11,2.84685214877,7860.4193924392],[924799e-11,5.45292236722,11506.7697697936],[542439e-11,4.56409151453,3930.2096962196],[47211e-10,3.66100022149,5884.9268465832],[8.5831e-7,1.27079125277,161000.6857376741],[5.7056e-7,2.01374292245,83996.84731811189],[5.5736e-7,5.2415979917,71430.69561812909],[174844e-11,3.01193636733,18849.2275499742],[243181e-11,4.2734953079,11790.6290886588]],[[.00103018607,1.10748968172,6283.0758499914],[1721238e-11,1.06442300386,12566.1516999828]],[[4359385e-11,5.78455133808,6283.0758499914]]]],Mars:[[[[6.20347711581,0,0],[.18656368093,5.0503710027,3340.6124266998],[.01108216816,5.40099836344,6681.2248533996],[.00091798406,5.75478744667,10021.8372800994],[.00027744987,5.97049513147,3.523118349],[.00010610235,2.93958560338,2281.2304965106],[.00012315897,.84956094002,2810.9214616052],[8926784e-11,4.15697846427,.0172536522],[8715691e-11,6.11005153139,13362.4497067992],[6797556e-11,.36462229657,398.1490034082],[7774872e-11,3.33968761376,5621.8429232104],[3575078e-11,1.6618650571,2544.3144198834],[4161108e-11,.22814971327,2942.4634232916],[3075252e-11,.85696614132,191.4482661116],[2628117e-11,.64806124465,3337.0893083508],[2937546e-11,6.07893711402,.0673103028],[2389414e-11,5.03896442664,796.2980068164],[2579844e-11,.02996736156,3344.1355450488],[1528141e-11,1.14979301996,6151.533888305],[1798806e-11,.65634057445,529.6909650946],[1264357e-11,3.62275122593,5092.1519581158],[1286228e-11,3.06796065034,2146.1654164752],[1546404e-11,2.91579701718,1751.539531416],[1024902e-11,3.69334099279,8962.4553499102],[891566e-11,.18293837498,16703.062133499],[858759e-11,2.4009381194,2914.0142358238],[832715e-11,2.46418619474,3340.5951730476],[83272e-10,4.49495782139,3340.629680352],[712902e-11,3.66335473479,1059.3819301892],[748723e-11,3.82248614017,155.4203994342],[723861e-11,.67497311481,3738.761430108],[635548e-11,2.92182225127,8432.7643848156],[655162e-11,.48864064125,3127.3133312618],[550474e-11,3.81001042328,.9803210682],[55275e-10,4.47479317037,1748.016413067],[425966e-11,.55364317304,6283.0758499914],[415131e-11,.49662285038,213.299095438],[472167e-11,3.62547124025,1194.4470102246],[306551e-11,.38052848348,6684.7479717486],[312141e-11,.99853944405,6677.7017350506],[293198e-11,4.22131299634,20.7753954924],[302375e-11,4.48618007156,3532.0606928114],[274027e-11,.54222167059,3340.545116397],[281079e-11,5.88163521788,1349.8674096588],[231183e-11,1.28242156993,3870.3033917944],[283602e-11,5.7688543494,3149.1641605882],[236117e-11,5.75503217933,3333.498879699],[274033e-11,.13372524985,3340.6797370026],[299395e-11,2.78323740866,6254.6266625236]],[[3340.61242700512,0,0],[.01457554523,3.60433733236,3340.6124266998],[.00168414711,3.92318567804,6681.2248533996],[.00020622975,4.26108844583,10021.8372800994],[3452392e-11,4.7321039319,3.523118349],[2586332e-11,4.60670058555,13362.4497067992],[841535e-11,4.45864030426,2281.2304965106]],[[.00058152577,2.04961712429,3340.6124266998],[.00013459579,2.45738706163,6681.2248533996]]],[[[.03197134986,3.76832042431,3340.6124266998],[.00298033234,4.10616996305,6681.2248533996],[.00289104742,0,0],[.00031365539,4.4465105309,10021.8372800994],[34841e-9,4.7881254926,13362.4497067992]],[[.00217310991,6.04472194776,3340.6124266998],[.00020976948,3.14159265359,0],[.00012834709,1.60810667915,6681.2248533996]]],[[[1.53033488271,0,0],[.1418495316,3.47971283528,3340.6124266998],[.00660776362,3.81783443019,6681.2248533996],[.00046179117,4.15595316782,10021.8372800994],[8109733e-11,5.55958416318,2810.9214616052],[7485318e-11,1.77239078402,5621.8429232104],[5523191e-11,1.3643630377,2281.2304965106],[382516e-10,4.49407183687,13362.4497067992],[2306537e-11,.09081579001,2544.3144198834],[1999396e-11,5.36059617709,3337.0893083508],[2484394e-11,4.9254563992,2942.4634232916],[1960195e-11,4.74249437639,3344.1355450488],[1167119e-11,2.11260868341,5092.1519581158],[1102816e-11,5.00908403998,398.1490034082],[899066e-11,4.40791133207,529.6909650946],[992252e-11,5.83861961952,6151.533888305],[807354e-11,2.10217065501,1059.3819301892],[797915e-11,3.44839203899,796.2980068164],[740975e-11,1.49906336885,2146.1654164752]],[[.01107433345,2.03250524857,3340.6124266998],[.00103175887,2.37071847807,6681.2248533996],[128772e-9,0,0],[.0001081588,2.70888095665,10021.8372800994]],[[.00044242249,.47930604954,3340.6124266998],[8138042e-11,.86998389204,6681.2248533996]]]],Jupiter:[[[[.59954691494,0,0],[.09695898719,5.06191793158,529.6909650946],[.00573610142,1.44406205629,7.1135470008],[.00306389205,5.41734730184,1059.3819301892],[.00097178296,4.14264726552,632.7837393132],[.00072903078,3.64042916389,522.5774180938],[.00064263975,3.41145165351,103.0927742186],[.00039806064,2.29376740788,419.4846438752],[.00038857767,1.27231755835,316.3918696566],[.00027964629,1.7845459182,536.8045120954],[.0001358973,5.7748104079,1589.0728952838],[8246349e-11,3.5822792584,206.1855484372],[8768704e-11,3.63000308199,949.1756089698],[7368042e-11,5.0810119427,735.8765135318],[626315e-10,.02497628807,213.299095438],[6114062e-11,4.51319998626,1162.4747044078],[4905396e-11,1.32084470588,110.2063212194],[5305285e-11,1.30671216791,14.2270940016],[5305441e-11,4.18625634012,1052.2683831884],[4647248e-11,4.69958103684,3.9321532631],[3045023e-11,4.31676431084,426.598190876],[2609999e-11,1.56667394063,846.0828347512],[2028191e-11,1.06376530715,3.1813937377],[1764763e-11,2.14148655117,1066.49547719],[1722972e-11,3.88036268267,1265.5674786264],[1920945e-11,.97168196472,639.897286314],[1633223e-11,3.58201833555,515.463871093],[1431999e-11,4.29685556046,625.6701923124],[973272e-11,4.09764549134,95.9792272178]],[[529.69096508814,0,0],[.00489503243,4.2208293947,529.6909650946],[.00228917222,6.02646855621,7.1135470008],[.00030099479,4.54540782858,1059.3819301892],[.0002072092,5.45943156902,522.5774180938],[.00012103653,.16994816098,536.8045120954],[6067987e-11,4.42422292017,103.0927742186],[5433968e-11,3.98480737746,419.4846438752],[4237744e-11,5.89008707199,14.2270940016]],[[.00047233601,4.32148536482,7.1135470008],[.00030649436,2.929777887,529.6909650946],[.00014837605,3.14159265359,0]]],[[[.02268615702,3.55852606721,529.6909650946],[.00109971634,3.90809347197,1059.3819301892],[.00110090358,0,0],[8101428e-11,3.60509572885,522.5774180938],[6043996e-11,4.25883108339,1589.0728952838],[6437782e-11,.30627119215,536.8045120954]],[[.00078203446,1.52377859742,529.6909650946]]],[[[5.20887429326,0,0],[.25209327119,3.49108639871,529.6909650946],[.00610599976,3.84115365948,1059.3819301892],[.00282029458,2.57419881293,632.7837393132],[.00187647346,2.07590383214,522.5774180938],[.00086792905,.71001145545,419.4846438752],[.00072062974,.21465724607,536.8045120954],[.00065517248,5.9799588479,316.3918696566],[.00029134542,1.67759379655,103.0927742186],[.00030135335,2.16132003734,949.1756089698],[.00023453271,3.54023522184,735.8765135318],[.00022283743,4.19362594399,1589.0728952838],[.00023947298,.2745803748,7.1135470008],[.00013032614,2.96042965363,1162.4747044078],[970336e-10,1.90669633585,206.1855484372],[.00012749023,2.71550286592,1052.2683831884],[7057931e-11,2.18184839926,1265.5674786264],[6137703e-11,6.26418240033,846.0828347512],[2616976e-11,2.00994012876,1581.959348283]],[[.0127180152,2.64937512894,529.6909650946],[.00061661816,3.00076460387,1059.3819301892],[.00053443713,3.89717383175,522.5774180938],[.00031185171,4.88276958012,536.8045120954],[.00041390269,0,0]]]],Saturn:[[[[.87401354025,0,0],[.11107659762,3.96205090159,213.299095438],[.01414150957,4.58581516874,7.1135470008],[.00398379389,.52112032699,206.1855484372],[.00350769243,3.30329907896,426.598190876],[.00206816305,.24658372002,103.0927742186],[792713e-9,3.84007056878,220.4126424388],[.00023990355,4.66976924553,110.2063212194],[.00016573588,.43719228296,419.4846438752],[.00014906995,5.76903183869,316.3918696566],[.0001582029,.93809155235,632.7837393132],[.00014609559,1.56518472,3.9321532631],[.00013160301,4.44891291899,14.2270940016],[.00015053543,2.71669915667,639.897286314],[.00013005299,5.98119023644,11.0457002639],[.00010725067,3.12939523827,202.2533951741],[5863206e-11,.23656938524,529.6909650946],[5227757e-11,4.20783365759,3.1813937377],[6126317e-11,1.76328667907,277.0349937414],[5019687e-11,3.17787728405,433.7117378768],[459255e-10,.61977744975,199.0720014364],[4005867e-11,2.24479718502,63.7358983034],[2953796e-11,.98280366998,95.9792272178],[387367e-10,3.22283226966,138.5174968707],[2461186e-11,2.03163875071,735.8765135318],[3269484e-11,.77492638211,949.1756089698],[1758145e-11,3.2658010994,522.5774180938],[1640172e-11,5.5050445305,846.0828347512],[1391327e-11,4.02333150505,323.5054166574],[1580648e-11,4.37265307169,309.2783226558],[1123498e-11,2.83726798446,415.5524906121],[1017275e-11,3.71700135395,227.5261894396],[848642e-11,3.1915017083,209.3669421749]],[[213.2990952169,0,0],[.01297370862,1.82834923978,213.299095438],[.00564345393,2.88499717272,7.1135470008],[.00093734369,1.06311793502,426.598190876],[.00107674962,2.27769131009,206.1855484372],[.00040244455,2.04108104671,220.4126424388],[.00019941774,1.2795439047,103.0927742186],[.00010511678,2.7488034213,14.2270940016],[6416106e-11,.38238295041,639.897286314],[4848994e-11,2.43037610229,419.4846438752],[4056892e-11,2.92133209468,110.2063212194],[3768635e-11,3.6496533078,3.9321532631]],[[.0011644133,1.17988132879,7.1135470008],[.00091841837,.0732519584,213.299095438],[.00036661728,0,0],[.00015274496,4.06493179167,206.1855484372]]],[[[.04330678039,3.60284428399,213.299095438],[.00240348302,2.85238489373,426.598190876],[.00084745939,0,0],[.00030863357,3.48441504555,220.4126424388],[.00034116062,.57297307557,206.1855484372],[.0001473407,2.11846596715,639.897286314],[9916667e-11,5.79003188904,419.4846438752],[6993564e-11,4.7360468972,7.1135470008],[4807588e-11,5.43305312061,316.3918696566]],[[.00198927992,4.93901017903,213.299095438],[.00036947916,3.14159265359,0],[.00017966989,.5197943111,426.598190876]]],[[[9.55758135486,0,0],[.52921382865,2.39226219573,213.299095438],[.01873679867,5.2354960466,206.1855484372],[.01464663929,1.64763042902,426.598190876],[.00821891141,5.93520042303,316.3918696566],[.00547506923,5.0153261898,103.0927742186],[.0037168465,2.27114821115,220.4126424388],[.00361778765,3.13904301847,7.1135470008],[.00140617506,5.70406606781,632.7837393132],[.00108974848,3.29313390175,110.2063212194],[.00069006962,5.94099540992,419.4846438752],[.00061053367,.94037691801,639.897286314],[.00048913294,1.55733638681,202.2533951741],[.00034143772,.19519102597,277.0349937414],[.00032401773,5.47084567016,949.1756089698],[.00020936596,.46349251129,735.8765135318],[9796004e-11,5.20477537945,1265.5674786264],[.00011993338,5.98050967385,846.0828347512],[208393e-9,1.52102476129,433.7117378768],[.00015298404,3.0594381494,529.6909650946],[6465823e-11,.17732249942,1052.2683831884],[.00011380257,1.7310542704,522.5774180938],[3419618e-11,4.94550542171,1581.959348283]],[[.0618298134,.2584351148,213.299095438],[.00506577242,.71114625261,206.1855484372],[.00341394029,5.79635741658,426.598190876],[.00188491195,.47215589652,220.4126424388],[.00186261486,3.14159265359,0],[.00143891146,1.40744822888,7.1135470008]],[[.00436902572,4.78671677509,213.299095438]]]],Uranus:[[[[5.48129294297,0,0],[.09260408234,.89106421507,74.7815985673],[.01504247898,3.6271926092,1.4844727083],[.00365981674,1.89962179044,73.297125859],[.00272328168,3.35823706307,149.5631971346],[.00070328461,5.39254450063,63.7358983034],[.00068892678,6.09292483287,76.2660712756],[.00061998615,2.26952066061,2.9689454166],[.00061950719,2.85098872691,11.0457002639],[.0002646877,3.14152083966,71.8126531507],[.00025710476,6.11379840493,454.9093665273],[.0002107885,4.36059339067,148.0787244263],[.00017818647,1.74436930289,36.6485629295],[.00014613507,4.73732166022,3.9321532631],[.00011162509,5.8268179635,224.3447957019],[.0001099791,.48865004018,138.5174968707],[9527478e-11,2.95516862826,35.1640902212],[7545601e-11,5.236265824,109.9456887885],[4220241e-11,3.23328220918,70.8494453042],[40519e-9,2.277550173,151.0476698429],[3354596e-11,1.0654900738,4.4534181249],[2926718e-11,4.62903718891,9.5612275556],[349034e-10,5.48306144511,146.594251718],[3144069e-11,4.75199570434,77.7505439839],[2922333e-11,5.35235361027,85.8272988312],[2272788e-11,4.36600400036,70.3281804424],[2051219e-11,1.51773566586,.1118745846],[2148602e-11,.60745949945,38.1330356378],[1991643e-11,4.92437588682,277.0349937414],[1376226e-11,2.04283539351,65.2203710117],[1666902e-11,3.62744066769,380.12776796],[1284107e-11,3.11347961505,202.2533951741],[1150429e-11,.93343589092,3.1813937377],[1533221e-11,2.58594681212,52.6901980395],[1281604e-11,.54271272721,222.8603229936],[1372139e-11,4.19641530878,111.4301614968],[1221029e-11,.1990065003,108.4612160802],[946181e-11,1.19253165736,127.4717966068],[1150989e-11,4.17898916639,33.6796175129]],[[74.7815986091,0,0],[.00154332863,5.24158770553,74.7815985673],[.00024456474,1.71260334156,1.4844727083],[9258442e-11,.4282973235,11.0457002639],[8265977e-11,1.50218091379,63.7358983034],[915016e-10,1.41213765216,149.5631971346]]],[[[.01346277648,2.61877810547,74.7815985673],[623414e-9,5.08111189648,149.5631971346],[.00061601196,3.14159265359,0],[9963722e-11,1.61603805646,76.2660712756],[992616e-10,.57630380333,73.297125859]],[[.00034101978,.01321929936,74.7815985673]]],[[[19.21264847206,0,0],[.88784984413,5.60377527014,74.7815985673],[.03440836062,.32836099706,73.297125859],[.0205565386,1.7829515933,149.5631971346],[.0064932241,4.52247285911,76.2660712756],[.00602247865,3.86003823674,63.7358983034],[.00496404167,1.40139935333,454.9093665273],[.00338525369,1.58002770318,138.5174968707],[.00243509114,1.57086606044,71.8126531507],[.00190522303,1.99809394714,1.4844727083],[.00161858838,2.79137786799,148.0787244263],[.00143706183,1.38368544947,11.0457002639],[.00093192405,.17437220467,36.6485629295],[.00071424548,4.24509236074,224.3447957019],[.00089806014,3.66105364565,109.9456887885],[.00039009723,1.66971401684,70.8494453042],[.00046677296,1.39976401694,35.1640902212],[.00039025624,3.36234773834,277.0349937414],[.00036755274,3.88649278513,146.594251718],[.00030348723,.70100838798,151.0476698429],[.00029156413,3.180563367,77.7505439839],[.00022637073,.72518687029,529.6909650946],[.00011959076,1.7504339214,984.6003316219],[.00025620756,5.25656086672,380.12776796]],[[.01479896629,3.67205697578,74.7815985673]]]],Neptune:[[[[5.31188633046,0,0],[.0179847553,2.9010127389,38.1330356378],[.01019727652,.48580922867,1.4844727083],[.00124531845,4.83008090676,36.6485629295],[.00042064466,5.41054993053,2.9689454166],[.00037714584,6.09221808686,35.1640902212],[.00033784738,1.24488874087,76.2660712756],[.00016482741,7727998e-11,491.5579294568],[9198584e-11,4.93747051954,39.6175083461],[899425e-10,.27462171806,175.1660598002]],[[38.13303563957,0,0],[.00016604172,4.86323329249,1.4844727083],[.00015744045,2.27887427527,38.1330356378]]],[[[.03088622933,1.44104372644,38.1330356378],[.00027780087,5.91271884599,76.2660712756],[.00027623609,0,0],[.00015355489,2.52123799551,36.6485629295],[.00015448133,3.50877079215,39.6175083461]]],[[[30.07013205828,0,0],[.27062259632,1.32999459377,38.1330356378],[.01691764014,3.25186135653,36.6485629295],[.00807830553,5.18592878704,1.4844727083],[.0053776051,4.52113935896,35.1640902212],[.00495725141,1.5710564165,491.5579294568],[.00274571975,1.84552258866,175.1660598002],[.0001201232,1.92059384991,1021.2488945514],[.00121801746,5.79754470298,76.2660712756],[.00100896068,.3770272493,73.297125859],[.00135134092,3.37220609835,39.6175083461],[7571796e-11,1.07149207335,388.4651552382]]]]},sy=function(e){var t,n,r,i,a,o,s;let c=2e3+(e-14)/g0;return c<-500?(t=(c-1820)/100,-20+32*t*t):c<500?(t=c/100,n=t*t,r=t*n,i=n*n,a=n*r,o=r*r,10583.6-1014.41*t+33.78311*n-5.952053*r-.1798452*i+.022174192*a+.0090316521*o):c<1600?(t=(c-1e3)/100,n=t*t,r=t*n,i=n*n,a=n*r,o=r*r,1574.2-556.01*t+71.23472*n+.319781*r-.8503463*i-.005050998*a+.0083572073*o):c<1700?(t=c-1600,n=t*t,r=t*n,120-.9808*t-.01532*n+r/7129):c<1800?(t=c-1700,n=t*t,r=t*n,i=n*n,8.83+.1603*t-.0059285*n+13336e-8*r-i/1174e3):c<1860?(t=c-1800,n=t*t,r=t*n,i=n*n,a=n*r,o=r*r,s=r*i,13.72-.332447*t+.0068612*n+.0041116*r-37436e-8*i+121272e-10*a-1.699e-7*o+875e-12*s):c<1900?(t=c-1860,n=t*t,r=t*n,i=n*n,a=n*r,7.62+.5737*t-.251754*n+.01680668*r-.0004473624*i+a/233174):c<1920?(t=c-1900,n=t*t,r=t*n,i=n*n,-2.79+1.494119*t-.0598939*n+.0061966*r-197e-6*i):c<1941?(t=c-1920,n=t*t,r=t*n,21.2+.84493*t-.0761*n+.0020936*r):c<1961?(t=c-1950,n=t*t,r=t*n,29.07+.407*t-n/233+r/2547):c<1986?(t=c-1975,n=t*t,r=t*n,45.45+1.067*t-n/260-r/718):c<2005?(t=c-2e3,n=t*t,r=t*n,i=n*n,a=n*r,63.86+.3345*t-.060374*n+.0017275*r+651814e-9*i+2373599e-11*a):c<2050?(t=c-2e3,62.92+.32217*t+.005589*t*t):c<2150?(t=(c-1820)/100,-20+32*t*t-.5628*(2150-c)):(t=(c-1820)/100,-20+32*t*t)};function cy(e){return e+sy(e)/86400}var ly=class e{constructor(t){if(t instanceof e){this.date=t.date,this.ut=t.ut,this.tt=t.tt;return}let n=864e5;if(t instanceof Date&&Number.isFinite(t.getTime()))this.date=t,this.ut=(t.getTime()-_0.getTime())/n,this.tt=cy(this.ut);else if(Number.isFinite(t))this.date=new Date(_0.getTime()+t*n),this.ut=t,this.tt=cy(this.ut);else throw`Argument must be a Date object, an AstroTime object, or a numeric UTC Julian date.`}static FromTerrestrialTime(t){let n=new e(t);for(;;){let e=t-n.tt;if(Math.abs(e)<1e-12)return n;n=n.AddDays(e)}}toString(){return this.date.toISOString()}AddDays(t){return new e(this.ut+t)}};function uy(e){return e instanceof ly?e:new ly(e)}function dy(e){function t(e){return e%iv*nv}let n=e.tt/36525,r=t(1287104.79305+n*129596581.0481),i=t(335779.526232+n*1739527262.8478),a=t(1072260.70369+n*1602961601.209),o=t(450160.398036-n*6962890.5431),s=Math.sin(o),c=Math.cos(o),l=(-0xa417da1-174666*n)*s+33386*c,u=(92052331+9086*n)*c+15377*s,d=2*(i-a+o);return s=Math.sin(d),c=Math.cos(d),l+=(-0xc8f8da-1675*n)*s-13696*c,u+=(5730336-3015*n)*c-4587*s,d=2*(i+o),s=Math.sin(d),c=Math.cos(d),l+=(-2276413-234*n)*s+2796*c,u+=(978459-485*n)*c+1374*s,d=2*o,s=Math.sin(d),c=Math.cos(d),l+=(2074554+207*n)*s-698*c,u+=(-897492+470*n)*c-291*s,s=Math.sin(r),c=Math.cos(r),l+=(1475877-3633*n)*s+11817*c,u+=(73871-184*n)*c-1924*s,{dpsi:-135e-6+l*1e-7,deps:388e-6+u*1e-7}}function fy(e){var t=e.tt/36525;return(((((-4.34e-8*t-576e-9)*t+.0020034)*t-1831e-7)*t-46.836769)*t+84381.406)/3600}var py;function my(e){if(!py||Math.abs(py.tt-e.tt)>1e-6){let t=dy(e),n=fy(e),r=n+t.deps/3600;py={tt:e.tt,dpsi:t.dpsi,deps:t.deps,ee:t.dpsi*Math.cos(n*Z)/15,mobl:n,tobl:r}}return py}var hy=0;function gy(e){++hy;let t=e.tt/36525;function n(e,t){let n=[],r=0;for(;r<=t-e;++r)n.push(0);return{min:e,array:n}}function r(e,t,r,i){let a=[];for(let o=0;o<=t-e;++o)a.push(n(r,i));return{min:e,array:a}}function i(e,t,n){let r=e.array[t-e.min];return r.array[n-r.min]}function a(e,t,n,r){let i=e.array[t-e.min];i.array[n-i.min]=r}let o,s,c,l,u,d,f,p,m,h,g,_,v,y,b,x,S,C,ee,w,T,E,D,te=r(-6,6,1,4),ne=r(-6,6,1,4);function re(e,t){return i(te,e,t)}function ie(e,t){return i(ne,e,t)}function O(e,t,n){return a(te,e,t,n)}function k(e,t,n){return a(ne,e,t,n)}function ae(e,t,n,r,i){i(e*n-t*r,t*n+e*r)}function A(e){return Math.sin(ev*e)}f=t*t,g=D=m=0,_=3422.7;var oe=A(.19833+.05611*t),se=A(.27869+.04508*t),ce=A(.16827-.36903*t),le=A(.34734-5.37261*t),ue=A(.10498-5.37899*t),de=A(.42681-.41855*t),fe=A(.14943-5.37511*t);for(C=.84*oe+.31*se+14.27*ce+7.26*le+.28*ue+.24*de,ee=2.94*oe+.31*se+14.27*ce+9.34*le+1.12*ue+.83*de,w=-6.4*oe-1.89*de,T=.21*oe+.31*se+14.27*ce-88.7*le-15.3*ue+.24*de-1.86*fe,E=C-w,p=-3332e-9*A(.59734-5.37261*t)-539e-9*A(.35498-5.37899*t)-64e-9*A(.39943-5.37511*t),v=ev*ey(.60643382+1336.85522467*t-313e-8*f)+C/tv,y=ev*ey(.37489701+1325.55240982*t+2565e-8*f)+ee/tv,b=ev*ey(.99312619+99.99735956*t-44e-8*f)+w/tv,x=ev*ey(.25909118+1342.2278298*t-892e-8*f)+T/tv,S=ev*ey(.82736186+1236.85308708*t-397e-8*f)+E/tv,u=1;u<=4;++u){switch(u){case 1:c=y,s=4,l=1.000002208;break;case 2:c=b,s=3,l=.997504612-.002495388*t;break;case 3:c=x,s=4,l=1.000002708+139.978*p;break;case 4:c=S,s=6,l=1;break;default:throw`Internal error: I = ${u}`}for(O(0,u,1),O(1,u,Math.cos(c)*l),k(0,u,0),k(1,u,Math.sin(c)*l),d=2;d<=s;++d)ae(re(d-1,u),ie(d-1,u),re(1,u),ie(1,u),(e,t)=>(O(d,u,e),k(d,u,t)));for(d=1;d<=s;++d)O(-d,u,re(d,u)),k(-d,u,-ie(d,u))}function pe(e,t,n,r){for(var i={x:1,y:0},a=[0,e,t,n,r],o=1;o<=4;++o)a[o]!==0&&ae(i.x,i.y,re(a[o],o),ie(a[o],o),(e,t)=>(i.x=e,i.y=t));return i}function j(e,t,n,r,i,a,o,s){var c=pe(i,a,o,s);m+=e*c.y,D+=t*c.y,g+=n*c.x,_+=r*c.x}j(13.902,14.06,-.001,.2607,0,0,0,4),j(.403,-4.01,.394,.0023,0,0,0,3),j(2369.912,2373.36,.601,28.2333,0,0,0,2),j(-125.154,-112.79,-.725,-.9781,0,0,0,1),j(1.979,6.98,-.445,.0433,1,0,0,4),j(191.953,192.72,.029,3.0861,1,0,0,2),j(-8.466,-13.51,.455,-.1093,1,0,0,1),j(22639.5,22609.07,.079,186.5398,1,0,0,0),j(18.609,3.59,-.094,.0118,1,0,0,-1),j(-4586.465,-4578.13,-.077,34.3117,1,0,0,-2),j(3.215,5.44,.192,-.0386,1,0,0,-3),j(-38.428,-38.64,.001,.6008,1,0,0,-4),j(-.393,-1.43,-.092,.0086,1,0,0,-6),j(-.289,-1.59,.123,-.0053,0,1,0,4),j(-24.42,-25.1,.04,-.3,0,1,0,2),j(18.023,17.93,.007,.1494,0,1,0,1),j(-668.146,-126.98,-1.302,-.3997,0,1,0,0),j(.56,.32,-.001,-.0037,0,1,0,-1),j(-165.145,-165.06,.054,1.9178,0,1,0,-2),j(-1.877,-6.46,-.416,.0339,0,1,0,-4),j(.213,1.02,-.074,.0054,2,0,0,4),j(14.387,14.78,-.017,.2833,2,0,0,2),j(-.586,-1.2,.054,-.01,2,0,0,1),j(769.016,767.96,.107,10.1657,2,0,0,0),j(1.75,2.01,-.018,.0155,2,0,0,-1),j(-211.656,-152.53,5.679,-.3039,2,0,0,-2),j(1.225,.91,-.03,-.0088,2,0,0,-3),j(-30.773,-34.07,-.308,.3722,2,0,0,-4),j(-.57,-1.4,-.074,.0109,2,0,0,-6),j(-2.921,-11.75,.787,-.0484,1,1,0,2),j(1.267,1.52,-.022,.0164,1,1,0,1),j(-109.673,-115.18,.461,-.949,1,1,0,0),j(-205.962,-182.36,2.056,1.4437,1,1,0,-2),j(.233,.36,.012,-.0025,1,1,0,-3),j(-4.391,-9.66,-.471,.0673,1,1,0,-4),j(.283,1.53,-.111,.006,1,-1,0,4),j(14.577,31.7,-1.54,.2302,1,-1,0,2),j(147.687,138.76,.679,1.1528,1,-1,0,0),j(-1.089,.55,.021,0,1,-1,0,-1),j(28.475,23.59,-.443,-.2257,1,-1,0,-2),j(-.276,-.38,-.006,-.0036,1,-1,0,-3),j(.636,2.27,.146,-.0102,1,-1,0,-4),j(-.189,-1.68,.131,-.0028,0,2,0,2),j(-7.486,-.66,-.037,-.0086,0,2,0,0),j(-8.096,-16.35,-.74,.0918,0,2,0,-2),j(-5.741,-.04,0,-9e-4,0,0,2,2),j(.255,0,0,0,0,0,2,1),j(-411.608,-.2,0,-.0124,0,0,2,0),j(.584,.84,0,.0071,0,0,2,-1),j(-55.173,-52.14,0,-.1052,0,0,2,-2),j(.254,.25,0,-.0017,0,0,2,-3),j(.025,-1.67,0,.0031,0,0,2,-4),j(1.06,2.96,-.166,.0243,3,0,0,2),j(36.124,50.64,-1.3,.6215,3,0,0,0),j(-13.193,-16.4,.258,-.1187,3,0,0,-2),j(-1.187,-.74,.042,.0074,3,0,0,-4),j(-.293,-.31,-.002,.0046,3,0,0,-6),j(-.29,-1.45,.116,-.0051,2,1,0,2),j(-7.649,-10.56,.259,-.1038,2,1,0,0),j(-8.627,-7.59,.078,-.0192,2,1,0,-2),j(-2.74,-2.54,.022,.0324,2,1,0,-4),j(1.181,3.32,-.212,.0213,2,-1,0,2),j(9.703,11.67,-.151,.1268,2,-1,0,0),j(-.352,-.37,.001,-.0028,2,-1,0,-1),j(-2.494,-1.17,-.003,-.0017,2,-1,0,-2),j(.36,.2,-.012,-.0043,2,-1,0,-4),j(-1.167,-1.25,.008,-.0106,1,2,0,0),j(-7.412,-6.12,.117,.0484,1,2,0,-2),j(-.311,-.65,-.032,.0044,1,2,0,-4),j(.757,1.82,-.105,.0112,1,-2,0,2),j(2.58,2.32,.027,.0196,1,-2,0,0),j(2.533,2.4,-.014,-.0212,1,-2,0,-2),j(-.344,-.57,-.025,.0036,0,3,0,-2),j(-.992,-.02,0,0,1,0,2,2),j(-45.099,-.02,0,-.001,1,0,2,0),j(-.179,-9.52,0,-.0833,1,0,2,-2),j(-.301,-.33,0,.0014,1,0,2,-4),j(-6.382,-3.37,0,-.0481,1,0,-2,2),j(39.528,85.13,0,-.7136,1,0,-2,0),j(9.366,.71,0,-.0112,1,0,-2,-2),j(.202,.02,0,0,1,0,-2,-4),j(.415,.1,0,.0013,0,1,2,0),j(-2.152,-2.26,0,-.0066,0,1,2,-2),j(-1.44,-1.3,0,.0014,0,1,-2,2),j(.384,-.04,0,0,0,1,-2,-2),j(1.938,3.6,-.145,.0401,4,0,0,0),j(-.952,-1.58,.052,-.013,4,0,0,-2),j(-.551,-.94,.032,-.0097,3,1,0,0),j(-.482,-.57,.005,-.0045,3,1,0,-2),j(.681,.96,-.026,.0115,3,-1,0,0),j(-.297,-.27,.002,-9e-4,2,2,0,-2),j(.254,.21,-.003,0,2,-2,0,-2),j(-.25,-.22,.004,.0014,1,3,0,-2),j(-3.996,0,0,4e-4,2,0,2,0),j(.557,-.75,0,-.009,2,0,2,-2),j(-.459,-.38,0,-.0053,2,0,-2,2),j(-1.298,.74,0,4e-4,2,0,-2,0),j(.538,1.14,0,-.0141,2,0,-2,-2),j(.263,.02,0,0,1,1,2,0),j(.426,.07,0,-6e-4,1,1,-2,-2),j(-.304,.03,0,3e-4,1,-1,2,0),j(-.372,-.19,0,-.0027,1,-1,-2,2),j(.418,0,0,0,0,0,4,0),j(-.33,-.04,0,0,3,0,2,0);function M(e,t,n,r,i){return e*pe(t,n,r,i).y}h=0,h+=M(-526.069,0,0,1,-2),h+=M(-3.352,0,0,1,-4),h+=M(44.297,1,0,1,-2),h+=M(-6,1,0,1,-4),h+=M(20.599,-1,0,1,0),h+=M(-30.598,-1,0,1,-2),h+=M(-24.649,-2,0,1,0),h+=M(-2,-2,0,1,-2),h+=M(-22.571,0,1,1,-2),h+=M(10.985,0,-1,1,-2),m+=.82*A(.7736-62.5512*t)+.31*A(.0466-125.1025*t)+.35*A(.5785-25.1042*t)+.66*A(.4591+1335.8075*t)+.64*A(.313-91.568*t)+1.14*A(.148+1331.2898*t)+.21*A(.5918+1056.5859*t)+.44*A(.5784+1322.8595*t)+.24*A(.2275-5.7374*t)+.28*A(.2965+2.6929*t)+.33*A(.3132+6.3368*t),o=x+D/tv;let me=(1.000002708+139.978*p)*(18518.511+1.189+g)*Math.sin(o)-6.24*Math.sin(3*o)+h;return{geo_eclip_lon:ev*ey((v+m/tv)/ev),geo_eclip_lat:Math.PI/648e3*me,distance_au:tv*uv/(.999953253*_)}}function _y(e,t){return[e.rot[0][0]*t[0]+e.rot[1][0]*t[1]+e.rot[2][0]*t[2],e.rot[0][1]*t[0]+e.rot[1][1]*t[1]+e.rot[2][1]*t[2],e.rot[0][2]*t[0]+e.rot[1][2]*t[1]+e.rot[2][2]*t[2]]}function e2(e,t,n){return _y(t2(t,n),e)}function t2(e,t){let n=e.tt/36525,r=84381.406,i=((((-9.51e-8*n+132851e-9)*n-.00114045)*n-1.0790069)*n+5038.481507)*n,a=((((3.337e-7*n-467e-9)*n-.00772503)*n+.0512623)*n-.025754)*n+r,o=((((-56e-9*n+170663e-9)*n-.00121197)*n-2.3814292)*n+10.556403)*n;r*=nv,i*=nv,a*=nv,o*=nv;let s=Math.sin(r),c=Math.cos(r),l=Math.sin(-i),u=Math.cos(-i),d=Math.sin(-a),f=Math.cos(-a),p=Math.sin(o),m=Math.cos(o),h=m*u-l*p*f,g=m*l*c+p*f*u*c-s*p*d,_=m*l*s+p*f*u*s+c*p*d,v=-p*u-l*m*f,y=-p*l*c+m*f*u*c-s*m*d,b=-p*l*s+m*f*u*s+c*m*d,x=l*d,S=-d*u*c-s*f,C=-d*u*s+f*c;if(t===ay.Into2000)return new d2([[h,g,_],[v,y,b],[x,S,C]]);if(t===ay.From2000)return new d2([[h,v,x],[g,y,S],[_,b,C]]);throw`Invalid precess direction`}var n2;function r2(e){if(!n2||n2.tt!==e.tt){let t=e.tt/36525,n=15*my(e).ee,r=function(e){let t=360*((.779057273264+.00273781191135448*e.ut+e.ut%1)%1);return t<0&&(t+=360),t}(e),i=((n+.014506+((((-3.68e-8*t-29956e-9)*t-44e-8)*t+1.3915817)*t+4612.156534)*t)/3600+r)%360/15;i<0&&(i+=24),n2={tt:e.tt,st:i}}return n2.st}function i2(e,t){let n=e.latitude*Z,r=Math.sin(n),i=Math.cos(n),a=1/Math.hypot(i,sv*r),o=cv*a,s=e.height/1e3,c=lv*a+s,l=lv*o+s,u=(15*t+e.longitude)*Z,d=Math.sin(u),f=Math.cos(u);return{pos:[c*i*f/f0,c*i*d/f0,l*r/f0],vel:[-7292115e-11*c*i*d*86400/f0,av*c*i*f*86400/f0,0]}}function a2(e,t,n){return _y(o2(t,n),e)}function o2(e,t){let n=my(e),r=n.mobl*Z,i=n.tobl*Z,a=n.dpsi*nv,o=Math.cos(r),s=Math.sin(r),c=Math.cos(i),l=Math.sin(i),u=Math.cos(a),d=Math.sin(a),f=u,p=-d*o,m=-d*s,h=d*c,g=u*o*c+s*l,_=u*s*c-o*l,v=d*l,y=u*o*l-s*c,b=u*s*l+o*c;if(t===ay.From2000)return new d2([[f,h,v],[p,g,y],[m,_,b]]);if(t===ay.Into2000)return new d2([[f,p,m],[h,g,_],[v,y,b]]);throw`Invalid precess direction`}function s2(e,t,n){return n===ay.Into2000?e2(a2(e,t,n),t,n):a2(e2(e,t,n),t,n)}var $=class{constructor(e,t,n,r){this.x=e,this.y=t,this.z=n,this.t=r}Length(){return Math.hypot(this.x,this.y,this.z)}},c2=class{constructor(e,t,n,r,i,a,o){this.x=e,this.y=t,this.z=n,this.vx=r,this.vy=i,this.vz=a,this.t=o}},l2=class{constructor(e,t,n){this.lat=_v(e),this.lon=_v(t),this.dist=_v(n)}},u2=class{constructor(e,t,n,r){this.ra=_v(e),this.dec=_v(t),this.dist=_v(n),this.vec=r}},d2=class{constructor(e){this.rot=e}},f2=class{constructor(e,t,n,r){this.azimuth=_v(e),this.altitude=_v(t),this.ra=_v(n),this.dec=_v(r)}},p2=class{constructor(e,t,n){this.vec=e,this.elat=_v(t),this.elon=_v(n)}};function m2(e,t){let n=function(e,t){return new $(e[0],e[1],e[2],t)}(e,t),r=n.x*n.x+n.y*n.y,i=Math.sqrt(r+n.z*n.z);if(r===0){if(n.z===0)throw`Indeterminate sky coordinates`;return new u2(0,n.z<0?-90:90,i,n)}let a=h0*Math.atan2(n.y,n.x);a<0&&(a+=24);let o=m0*Math.atan2(e[2],Math.sqrt(r));return new u2(a,o,i,n)}function h2(e,t){let n=e*Z,r=Math.cos(n),i=Math.sin(n);return[r*t[0]+i*t[1],r*t[1]-i*t[0],t[2]]}function g2(e,t,n,r,i){let a=uy(e);_2(t),_v(n),_v(r);let o=Math.sin(t.latitude*Z),s=Math.cos(t.latitude*Z),c=Math.sin(t.longitude*Z),l=Math.cos(t.longitude*Z),u=Math.sin(r*Z),d=Math.cos(r*Z),f=Math.sin(n*p0),p=Math.cos(n*p0),m=[s*l,s*c,o],h=[-o*l,-o*c,s],g=[c,-l,0],_=-15*r2(a),v=h2(_,m),y=h2(_,h),b=h2(_,g),x=[d*p,d*f,u],S=x[0]*v[0]+x[1]*v[1]+x[2]*v[2],C=x[0]*y[0]+x[1]*y[1]+x[2]*y[2],ee=x[0]*b[0]+x[1]*b[1]+x[2]*b[2],w=Math.hypot(C,ee),T;w>0?(T=-57.29577951308232*Math.atan2(ee,C))<0&&(T+=360):T=0;let E=m0*Math.atan2(w,S),D=n,te=r;if(i){let e=E,t=g6(i,90-E);if(E-=t,t>0&&E>3e-4){let t=Math.sin(E*Z),n=Math.cos(E*Z),r=Math.sin(e*Z),i=Math.cos(e*Z),a=[];for(let e=0;e<3;++e)a.push((x[e]-i*v[e])/r*t+v[e]*n);(w=Math.hypot(a[0],a[1]))>0?(D=h0*Math.atan2(a[1],a[0]))<0&&(D+=24):D=0,te=m0*Math.atan2(a[2],w)}}return new f2(T,90-E,D,te)}function _2(e){if(!(e instanceof e4))throw`Not an instance of the Observer class: ${e}`;if(_v(e.latitude),_v(e.longitude),_v(e.height),e.latitude<-90||e.latitude>90)throw`Latitude ${e.latitude} is out of range. Must be -90..+90.`;return e}var e4=class{constructor(e,t,n){this.latitude=e,this.longitude=t,this.height=n,_2(this)}};function t4(e,t,n,r,i){_2(n),gv(r),gv(i);let a=uy(t),o=function(e,t){return s2(i2(t,r2(e)).pos,e,ay.Into2000)}(a,n),s=a6(e,a,i),c=[s.x-o[0],s.y-o[1],s.z-o[2]];return m2(r?s2(c,a,ay.From2000):c,a)}function n4(e,t,n){let r=e.x,i=e.y*t+e.z*n,a=-e.y*n+e.z*t,o=Math.hypot(r,i),s=0;o>0&&(s=m0*Math.atan2(i,r))<0&&(s+=360);let c=m0*Math.atan2(a,o);return new p2(new $(r,i,a,e.t),c,s)}function r4(e){let t=my(e.t),[n,r,i]=a2(e2([e.x,e.y,e.z],e.t,ay.From2000),e.t,ay.From2000),a=new $(n,r,i,e.t),o=t.tobl*Z;return n4(a,Math.cos(o),Math.sin(o))}function i4(e){let t=uy(e),n=gy(t),r=n.distance_au*Math.cos(n.geo_eclip_lat),i=e2(function(e,t){return function(e,t){let n=e*Z,r=Math.cos(n),i=Math.sin(n);return[t[0],t[1]*r-t[2]*i,t[1]*i+t[2]*r]}(fy(e),t)}(t,[r*Math.cos(n.geo_eclip_lon),r*Math.sin(n.geo_eclip_lon),n.distance_au*Math.sin(n.geo_eclip_lat)]),t,ay.Into2000);return new $(i[0],i[1],i[2],t)}function a4(e){let t=uy(e),n=1e-5,r=t.AddDays(-1e-5),i=t.AddDays(1e-5),a=i4(r),o=i4(i);return new c2((a.x+o.x)/2,(a.y+o.y)/2,(a.z+o.z)/2,(o.x-a.x)/(2*n),(o.y-a.y)/(2*n),(o.z-a.z)/(2*n),t)}function o4(e){let t=uy(e),n=a4(t),r=82.30056;return new c2(n.x/r,n.y/r,n.z/r,n.vx/r,n.vy/r,n.vz/r,t)}function s4(e,t,n){let r=1,i=0;for(let a of e){let e=0;for(let[n,r,i]of a)e+=n*Math.cos(r+t*i);let o=r*e;n&&(o%=ev),i+=o,r*=t}return i}function c4(e,t){let n=1,r=0,i=0,a=0;for(let o of e){let e=0,s=0;for(let[n,r,i]of o){let o=r+t*i;e+=n*i*Math.sin(o),a>0&&(s+=n*Math.cos(o))}i+=a*r*s-n*e,r=n,n*=t,++a}return i}var l4=365250,u4=0,d4=1,f4=2;function p4(e){return new r3(e[0]+4.4036e-7*e[1]-1.90919e-7*e[2],-4.79966e-7*e[0]+.917482137087*e[1]-.397776982902*e[2],.397776982902*e[1]+.917482137087*e[2])}function m4(e,t,n){let r=n*Math.cos(t),i=Math.cos(e),a=Math.sin(e);return[r*i,r*a,n*Math.sin(t)]}function h4(e,t){let n=t.tt/l4;return p4(m4(s4(e[u4],n,!0),s4(e[d4],n,!1),s4(e[f4],n,!1))).ToAstroVector(t)}function g4(e,t){let n=t/l4,r=s4(e[u4],n,!0),i=s4(e[d4],n,!1),a=s4(e[f4],n,!1),o=c4(e[u4],n),s=c4(e[d4],n),c=c4(e[f4],n),l=Math.cos(r),u=Math.sin(r),d=Math.cos(i),f=Math.sin(i),p=+(c*d*l)-a*f*l*s-a*d*u*o,m=+(c*d*u)-a*f*u*s+a*d*l*o,h=+(c*f)+a*d*s,g=m4(r,i,a),_=[p/l4,m/l4,h/l4];return new i3(t,p4(g),p4(_))}function _4(e,t,n,r){let i=r/(r+dv),a=h4(oy[n],t);e.x+=i*a.x,e.y+=i*a.y,e.z+=i*a.z}var e3=29200,t3=146,n3=[[-73e4,[-26.118207232108,-14.376168177825,3.384402515299],[.0016339372163656,-.0027861699588508,-.0013585880229445]],[-700800,[41.974905202127,-.448502952929,-12.770351505989],[.00073458569351457,.0022785014891658,.00048619778602049]],[-671600,[14.706930780744,44.269110540027,9.353698474772],[-.00210001479998,.00022295915939915,.00070143443551414]],[-642400,[-29.441003929957,-6.43016153057,6.858481011305],[.00084495803960544,-.0030783914758711,-.0012106305981192]],[-613200,[39.444396946234,-6.557989760571,-13.913760296463],[.0011480029005873,.0022400006880665,.00035168075922288]],[-584e3,[20.2303809507,43.266966657189,7.382966091923],[-.0019754081700585,.00053457141292226,.00075929169129793]],[-554800,[-30.65832536462,2.093818874552,9.880531138071],[61010603013347e-18,-.0031326500935382,-.00099346125151067]],[-525600,[35.737703251673,-12.587706024764,-14.677847247563],[.0015802939375649,.0021347678412429,.00019074436384343]],[-496400,[25.466295188546,41.367478338417,5.216476873382],[-.0018054401046468,.0008328308359951,.00080260156912107]],[-467200,[-29.847174904071,10.636426313081,12.297904180106],[-.00063257063052907,-.0029969577578221,-.00074476074151596]],[-438e3,[30.774692107687,-18.236637015304,-14.945535879896],[.0020113162005465,.0019353827024189,-20937793168297e-19]],[-408800,[30.243153324028,38.656267888503,2.938501750218],[-.0016052508674468,.0011183495337525,.00083333973416824]],[-379600,[-27.288984772533,18.643162147874,14.023633623329],[-.0011856388898191,-.0027170609282181,-.00049015526126399]],[-350400,[24.519605196774,-23.245756064727,-14.626862367368],[.0024322321483154,.0016062008146048,-.00023369181613312]],[-321200,[34.505274805875,35.125338586954,.557361475637],[-.0013824391637782,.0013833397561817,.00084823598806262]],[-292e3,[-23.275363915119,25.818514298769,15.055381588598],[-.0016062295460975,-.0023395961498533,-.00024377362639479]],[-262800,[17.050384798092,-27.180376290126,-13.608963321694],[.0028175521080578,.0011358749093955,-.00049548725258825]],[-233600,[38.093671910285,30.880588383337,-1.843688067413],[-.0011317697153459,.0016128814698472,.00084177586176055]],[-204400,[-18.197852930878,31.932869934309,15.438294826279],[-.0019117272501813,-.0019146495909842,-19657304369835e-18]],[-175200,[8.528924039997,-29.618422200048,-11.805400994258],[.0031034370787005,.0005139363329243,-.00077293066202546]],[-146e3,[40.94685725864,25.904973592021,-4.256336240499],[-.00083652705194051,.0018129497136404,.0008156422827306]],[-116800,[-12.326958895325,36.881883446292,15.217158258711],[-.0021166103705038,-.001481442003599,.00017401209844705]],[-87600,[-.633258375909,-30.018759794709,-9.17193287495],[.0032016994581737,-.00025279858672148,-.0010411088271861]],[-58400,[42.936048423883,20.344685584452,-6.588027007912],[-.00050525450073192,.0019910074335507,.00077440196540269]],[-29200,[-5.975910552974,40.61180995846,14.470131723673],[-.0022184202156107,-.0010562361130164,.00033652250216211]],[0,[-9.875369580774,-27.978926224737,-5.753711824704],[.0030287533248818,-.0011276087003636,-.0012651326732361]],[29200,[43.958831986165,14.214147973292,-8.808306227163],[-.00014717608981871,.0021404187242141,.00071486567806614]],[58400,[.67813676352,43.094461639362,13.243238780721],[-.0022358226110718,-.00063233636090933,.00047664798895648]],[87600,[-18.282602096834,-23.30503958666,-1.766620508028],[.0025567245263557,-.0019902940754171,-.0013943491701082]],[116800,[43.873338744526,7.700705617215,-10.814273666425],[.00023174803055677,.0022402163127924,.00062988756452032]],[146e3,[7.392949027906,44.382678951534,11.629500214854],[-.002193281545383,-.00021751799585364,.00059556516201114]],[175200,[-24.981690229261,-16.204012851426,2.466457544298],[.001819398914958,-.0026765419531201,-.0013848283502247]],[204400,[42.530187039511,.845935508021,-12.554907527683],[.00065059779150669,.0022725657282262,.00051133743202822]],[233600,[13.999526486822,44.462363044894,9.669418486465],[-.0021079296569252,.00017533423831993,.00069128485798076]],[262800,[-29.184024803031,-7.371243995762,6.493275957928],[.00093581363109681,-.0030610357109184,-.0012364201089345]],[292e3,[39.831980671753,-6.078405766765,-13.909815358656],[.0011117769689167,.0022362097830152,.00036230548231153]],[321200,[20.294955108476,43.417190420251,7.450091985932],[-.0019742157451535,.00053102050468554,.00075938408813008]],[350400,[-30.66999230216,2.318743558955,9.973480913858],[45605107450676e-18,-.0031308219926928,-.00099066533301924]],[379600,[35.626122155983,-12.897647509224,-14.777586508444],[.0016015684949743,.0021171931182284,.00018002516202204]],[408800,[26.133186148561,41.232139187599,5.00640132622],[-.0017857704419579,.00086046232702817,.00080614690298954]],[438e3,[-29.57674022923,11.863535943587,12.631323039872],[-.00072292830060955,-.0029587820140709,-.000708242964503]],[467200,[29.910805787391,-19.159019294,-15.013363865194],[.0020871080437997,.0018848372554514,-38528655083926e-18]],[496400,[31.375957451819,38.050372720763,2.433138343754],[-.0015546055556611,.0011699815465629,.00083565439266001]],[525600,[-26.360071336928,20.662505904952,14.414696258958],[-.0013142373118349,-.0026236647854842,-.00042542017598193]],[554800,[22.599441488648,-24.508879898306,-14.484045731468],[.0025454108304806,.0014917058755191,-.00030243665086079]],[584e3,[35.877864013014,33.894226366071,-.224524636277],[-.0012941245730845,.0014560427668319,.00084762160640137]],[613200,[-21.538149762417,28.204068269761,15.321973799534],[-.001731211740901,-.0021939631314577,-.0001631691327518]],[642400,[13.971521374415,-28.339941764789,-13.083792871886],[.0029334630526035,.00091860931752944,-.00059939422488627]],[671600,[39.526942044143,28.93989736011,-2.872799527539],[-.0010068481658095,.001702113288809,.00083578230511981]],[700800,[-15.576200701394,34.399412961275,15.466033737854],[-.0020098814612884,-.0017191109825989,70414782780416e-18]],[73e4,[4.24325283709,-30.118201690825,-10.707441231349],[.0031725847067411,.0001609846120227,-.00090672150593868]]],r3=class e{constructor(e,t,n){this.x=e,this.y=t,this.z=n}clone(){return new e(this.x,this.y,this.z)}ToAstroVector(e){return new $(this.x,this.y,this.z,e)}static zero(){return new e(0,0,0)}quadrature(){return this.x*this.x+this.y*this.y+this.z*this.z}add(t){return new e(this.x+t.x,this.y+t.y,this.z+t.z)}sub(t){return new e(this.x-t.x,this.y-t.y,this.z-t.z)}incr(e){this.x+=e.x,this.y+=e.y,this.z+=e.z}decr(e){this.x-=e.x,this.y-=e.y,this.z-=e.z}mul(t){return new e(t*this.x,t*this.y,t*this.z)}div(t){return new e(this.x/t,this.y/t,this.z/t)}mean(t){return new e((this.x+t.x)/2,(this.y+t.y)/2,(this.z+t.z)/2)}neg(){return new e(-this.x,-this.y,-this.z)}},i3=class e{constructor(e,t,n){this.tt=e,this.r=t,this.v=n}clone(){return new e(this.tt,this.r,this.v)}sub(t){return new e(this.tt,this.r.sub(t.r),this.v.sub(t.v))}};function a3(e,t,n,r){let i=r/(r+dv),a=g4(oy[n],t);return e.r.incr(a.r.mul(i)),e.v.incr(a.v.mul(i)),a}function o3(e,t,n){let r=n.sub(e),i=r.quadrature();return r.mul(t/(i*Math.sqrt(i)))}var s3=class{constructor(e){let t=new i3(e,new r3(0,0,0),new r3(0,0,0));this.Jupiter=a3(t,e,Q.Jupiter,fv),this.Saturn=a3(t,e,Q.Saturn,pv),this.Uranus=a3(t,e,Q.Uranus,mv),this.Neptune=a3(t,e,Q.Neptune,hv),this.Jupiter.r.decr(t.r),this.Jupiter.v.decr(t.v),this.Saturn.r.decr(t.r),this.Saturn.v.decr(t.v),this.Uranus.r.decr(t.r),this.Uranus.v.decr(t.v),this.Neptune.r.decr(t.r),this.Neptune.v.decr(t.v),this.Sun=new i3(e,t.r.mul(-1),t.v.mul(-1))}Acceleration(e){let t=o3(e,dv,this.Sun.r);return t.incr(o3(e,fv,this.Jupiter.r)),t.incr(o3(e,pv,this.Saturn.r)),t.incr(o3(e,mv,this.Uranus.r)),t.incr(o3(e,hv,this.Neptune.r)),t}},c3=class e{constructor(e,t,n,r){this.tt=e,this.r=t,this.v=n,this.a=r}clone(){return new e(this.tt,this.r.clone(),this.v.clone(),this.a.clone())}},l3=class{constructor(e,t){this.bary=e,this.grav=t}};function u3(e,t,n,r){return new r3(t.x+e*(n.x+e*r.x/2),t.y+e*(n.y+e*r.y/2),t.z+e*(n.z+e*r.z/2))}function d3(e,t,n){return new r3(t.x+e*n.x,t.y+e*n.y,t.z+e*n.z)}function f3(e,t){let n=e-t.tt,r=new s3(e),i=u3(n,t.r,t.v,t.a),a=r.Acceleration(i).mean(t.a),o=u3(n,t.r,t.v,a);return new l3(r,new c3(e,o,t.v.add(a.mul(n)),r.Acceleration(o)))}var p3=[];function m3(e,t){let n=Math.floor(e);return n<0?0:n>=t?t-1:n}function h3(e){let t=function(e){let[t,[n,r,i],[a,o,s]]=e;return new i3(t,new r3(n,r,i),new r3(a,o,s))}(e),n=new s3(t.tt),r=t.r.add(n.Sun.r),i=t.v.add(n.Sun.v),a=n.Acceleration(r);return new l3(n,new c3(t.tt,r,i,a))}function g3(e,t){let n=n3[0][0];if(t<n||t>n3[50][0])return null;let r=m3((t-n)/e3,50);if(!e[r]){let t=e[r]=[];t[0]=h3(n3[r]).grav,t[200]=h3(n3[r+1]).grav;let n,a=t[0].tt;for(n=1;n<200;++n)t[n]=f3(a+=t3,t[n-1]).grav;a=t[200].tt;var i=[];for(i[200]=t[200],n=199;n>0;--n)i[n]=f3(a-=t3,i[n+1]).grav;for(n=199;n>0;--n){let e=n/200;t[n].r=t[n].r.mul(1-e).add(i[n].r.mul(e)),t[n].v=t[n].v.mul(1-e).add(i[n].v.mul(e)),t[n].a=t[n].a.mul(1-e).add(i[n].a.mul(e))}}return e[r]}function _3(e,t,n){let r=h3(e),i=Math.ceil((t-r.grav.tt)/n);for(let e=0;e<i;++e)r=f3(e+1===i?t:r.grav.tt+n,r.grav);return r}function e6(e,t){let n,r,i,a=g3(p3,e.tt);if(a){let t=m3((e.tt-a[0].tt)/t3,200),i=a[t],o=a[t+1],s=i.a.mean(o.a),c=u3(e.tt-i.tt,i.r,i.v,s),l=d3(e.tt-i.tt,i.v,s),u=u3(e.tt-o.tt,o.r,o.v,s),d=d3(e.tt-o.tt,o.v,s),f=(e.tt-i.tt)/t3;n=c.mul(1-f).add(u.mul(f)),r=l.mul(1-f).add(d.mul(f))}else{let t;t=e.tt<n3[0][0]?_3(n3[0],e.tt,-146):_3(n3[50],e.tt,146),n=t.grav.r,r=t.grav.v,i=t.bary}return t&&(i||=new s3(e.tt),n=n.sub(i.Sun.r),r=r.sub(i.Sun.v)),new c2(n.x,n.y,n.z,r.x,r.y,r.z,e)}new d2([[.999432765338654,-.0336771074697641,0],[.0303959428906285,.902057912352809,.430543388542295],[-.0144994559663353,-.430299169409101,.902569881273754]]);function t6(e,t){var n,r=uy(t);if(e in oy)return h4(oy[e],r);if(e===Q.Pluto){let e=e6(r,!0);return new $(e.x,e.y,e.z,r)}if(e===Q.Sun)return new $(0,0,0,r);if(e===Q.Moon){var i=h4(oy.Earth,r),a=i4(r);return new $(i.x+a.x,i.y+a.y,i.z+a.z,r)}if(e===Q.EMB){let e=h4(oy.Earth,r),t=i4(r),n=82.30056;return new $(e.x+t.x/n,e.y+t.y/n,e.z+t.z/n,r)}if(e===Q.SSB)return n=new $(0,0,0,r),_4(n,r,Q.Jupiter,fv),_4(n,r,Q.Saturn,pv),_4(n,r,Q.Uranus,mv),_4(n,r,Q.Neptune,hv),n;let o=iy(e);if(o)return function(e,t){t=uy(t);let n=e.lat*Z,r=e.lon*Z,i=e.dist*Math.cos(n);return new $(i*Math.cos(r),i*Math.sin(r),e.dist*Math.sin(n),t)}(new l2(o.dec,15*o.ra,o.dist),r);throw`HelioVector: Unknown body "${e}"`}function n6(e,t){let n=t,r=0;for(let i=0;i<10;++i){let i=e(n),a=i.Length()/d0;if(a>1)throw`Object is too distant for light-travel solver.`;let o=t.AddDays(-a);if((r=Math.abs(o.tt-n.tt))<1e-9)return i;n=o}throw`Light-travel time solver did not converge: dt = ${r}`}var r6=class{constructor(e,t,n,r){this.observerBody=e,this.targetBody=t,this.aberration=n,this.observerPos=r}Position(e){this.aberration&&(this.observerPos=t6(this.observerBody,e));let t=t6(this.targetBody,e);return new $(t.x-this.observerPos.x,t.y-this.observerPos.y,t.z-this.observerPos.z,e)}};function i6(e,t,n,r){gv(r);let i=uy(e),a;if(iy(n)){let e=t6(n,i);if(r){let n=s6(t,i),r=new $(e.x-n.x,e.y-n.y,e.z-n.z,i),a=d0/r.Length();return new $(r.x+n.vx/a,r.y+n.vy/a,r.z+n.vz/a,i)}let a=t6(t,i);return new $(e.x-a.x,e.y-a.y,e.z-a.z,i)}a=r?new $(0,0,0,i):t6(t,i);let o=new r6(t,n,r,a);return n6(e=>o.Position(e),i)}function a6(e,t,n){gv(n);let r=uy(t);switch(e){case Q.Earth:return new $(0,0,0,r);case Q.Moon:return i4(r);default:let t=i6(r,Q.Earth,e,n);return t.t=r,t}}function o6(e,t){return new c2(e.r.x,e.r.y,e.r.z,e.v.x,e.v.y,e.v.z,t)}function s6(e,t){let n=uy(t);switch(e){case Q.Sun:return new c2(0,0,0,0,0,0,n);case Q.SSB:let t=new s3(n.tt);return new c2(-t.Sun.r.x,-t.Sun.r.y,-t.Sun.r.z,-t.Sun.v.x,-t.Sun.v.y,-t.Sun.v.z,n);case Q.Mercury:case Q.Venus:case Q.Earth:case Q.Mars:case Q.Jupiter:case Q.Saturn:case Q.Uranus:case Q.Neptune:return o6(g4(oy[e],n.tt),n);case Q.Pluto:return e6(n,!0);case Q.Moon:case Q.EMB:let r=g4(oy.Earth,n.tt),i=e==Q.Moon?a4(n):o4(n);return new c2(i.x+r.r.x,i.y+r.r.y,i.z+r.r.z,i.vx+r.v.x,i.vy+r.v.y,i.vz+r.v.z,n);default:if(iy(e)){let t=t6(e,n);return new c2(t.x,t.y,t.z,0,0,0,n)}throw`HelioState: Unsupported body "${e}"`}}function c6(e,t,n,r){let i,a=0,o=0,s=0;switch(e){case Q.Mercury:i=-.6,a=4.98,o=-4.88,s=3.02;break;case Q.Venus:t<163.6?(i=-4.47,a=1.03,o=.57,s=.13):(i=.98,a=-1.02);break;case Q.Mars:i=-1.52,a=1.6;break;case Q.Jupiter:i=-9.4,a=.5;break;case Q.Uranus:i=-7.19,a=.25;break;case Q.Neptune:i=-6.87;break;case Q.Pluto:i=-1,a=4;break;default:throw`VisualMagnitude: unsupported body ${e}`}let c=t/100,l=i+c*(a+c*(o+c*s));return l+=5*Math.log10(n*r)}function l6(e,t,n,r,i){let a=r4(r),o=Z*28.06,s=Z*(169.51+382e-7*i.tt),c=Z*a.elat,l=Z*a.elon,u=Math.asin(Math.sin(c)*Math.cos(o)-Math.cos(c)*Math.sin(o)*Math.sin(l-s)),d=Math.sin(Math.abs(u)),f=-9+.044*e;return f+=d*(-2.6+1.2*d),f+=5*Math.log10(t*n),{mag:f,ring_tilt:m0*u}}var u6=class{constructor(e,t,n,r,i,a,o,s){this.time=e,this.mag=t,this.phase_angle=n,this.helio_dist=r,this.geo_dist=i,this.gc=a,this.hc=o,this.ring_tilt=s,this.phase_fraction=(1+Math.cos(Z*n))/2}};function d6(e,t){if(e===Q.Earth)throw`The illumination of the Earth is not defined.`;let n=uy(t),r=h4(oy.Earth,n),i,a,o,s;e===Q.Sun?(o=new $(-r.x,-r.y,-r.z,n),a=new $(0,0,0,n),i=0):(e===Q.Moon?(o=i4(n),a=new $(r.x+o.x,r.y+o.y,r.z+o.z,n)):(a=t6(e,t),o=new $(a.x-r.x,a.y-r.y,a.z-r.z,n)),i=ty(o,a));let c=o.Length(),l=a.Length(),u;if(e===Q.Sun)s=ov+5*Math.log10(c);else if(e===Q.Moon)s=function(e,t,n){let r=e*Z,i=r*r,a=i*i,o=-12.717+1.49*Math.abs(r)+.0431*a,s=n/(385000.6/f0);return o+=5*Math.log10(t*s)}(i,l,c);else if(e===Q.Saturn){let e=l6(i,l,c,o,n);s=e.mag,u=e.ring_tilt}else s=c6(e,i,l,c);return new u6(n,s,i,l,c,o,a,u)}var f6;{let e=f6||={};e[e.Pericenter=0]=`Pericenter`,e[e.Apocenter=1]=`Apocenter`}function p6(e){return new d2([[e.rot[0][0],e.rot[1][0],e.rot[2][0]],[e.rot[0][1],e.rot[1][1],e.rot[2][1]],[e.rot[0][2],e.rot[1][2],e.rot[2][2]]])}function m6(e,t){return new d2([[t.rot[0][0]*e.rot[0][0]+t.rot[1][0]*e.rot[0][1]+t.rot[2][0]*e.rot[0][2],t.rot[0][1]*e.rot[0][0]+t.rot[1][1]*e.rot[0][1]+t.rot[2][1]*e.rot[0][2],t.rot[0][2]*e.rot[0][0]+t.rot[1][2]*e.rot[0][1]+t.rot[2][2]*e.rot[0][2]],[t.rot[0][0]*e.rot[1][0]+t.rot[1][0]*e.rot[1][1]+t.rot[2][0]*e.rot[1][2],t.rot[0][1]*e.rot[1][0]+t.rot[1][1]*e.rot[1][1]+t.rot[2][1]*e.rot[1][2],t.rot[0][2]*e.rot[1][0]+t.rot[1][2]*e.rot[1][1]+t.rot[2][2]*e.rot[1][2]],[t.rot[0][0]*e.rot[2][0]+t.rot[1][0]*e.rot[2][1]+t.rot[2][0]*e.rot[2][2],t.rot[0][1]*e.rot[2][0]+t.rot[1][1]*e.rot[2][1]+t.rot[2][1]*e.rot[2][2],t.rot[0][2]*e.rot[2][0]+t.rot[1][2]*e.rot[2][1]+t.rot[2][2]*e.rot[2][2]]])}function h6(e){let t=e.x*e.x+e.y*e.y,n=Math.sqrt(t+e.z*e.z),r,i;if(t===0){if(e.z===0)throw`Zero-length vector not allowed.`;i=0,r=e.z<0?-90:90}else(i=m0*Math.atan2(e.y,e.x))<0&&(i+=360),r=m0*Math.atan2(e.z,Math.sqrt(t));return new l2(r,i,n)}function g6(e,t){let n;if(_v(t),t<-90||t>90)return 0;if(e===`normal`||e===`jplhor`){let r=t;r<-1&&(r=-1),n=1.02/Math.tan((r+10.3/(r+5.11))*Z)/60,e===`normal`&&t<-1&&(n*=(t+90)/89)}else if(!e)n=0;else throw`Invalid refraction option: ${e}`;return n}function _6(e,t){return new $(e.rot[0][0]*t.x+e.rot[1][0]*t.y+e.rot[2][0]*t.z,e.rot[0][1]*t.x+e.rot[1][1]*t.y+e.rot[2][1]*t.z,e.rot[0][2]*t.x+e.rot[1][2]*t.y+e.rot[2][2]*t.z,t.t)}function eb(e,t){e=uy(e);let n=Math.sin(t.latitude*Z),r=Math.cos(t.latitude*Z),i=Math.sin(t.longitude*Z),a=Math.cos(t.longitude*Z),o=[r*a,r*i,n],s=[-n*a,-n*i,r],c=[i,-a,0],l=-15*r2(e),u=h2(l,o),d=h2(l,s),f=h2(l,c);return new d2([[d[0],f[0],u[0]],[d[1],f[1],u[1]],[d[2],f[2],u[2]]])}function tb(e,t){return p6(function(e,t){return e=uy(e),m6(function(e,t){return p6(eb(e,t))}(e,t),function(e){return e=uy(e),m6(o2(e,ay.Into2000),t2(e,ay.Into2000))}(e))}(e,t))}var nb;{let e=nb||={};e.Penumbral=`penumbral`,e.Partial=`partial`,e.Annular=`annular`,e.Total=`total`}var rb;{let e=rb||={};e[e.Invalid=0]=`Invalid`,e[e.Ascending=1]=`Ascending`,e[e.Descending=-1]=`Descending`}var ib=class{constructor(e,t,n,r){this.ra=e,this.dec=t,this.spin=n,this.north=r}};function ab(e){let t=e2(a2([0,0,1],e,ay.Into2000),e,ay.Into2000),n=new $(t[0],t[1],t[2],e),r=function(e){let t=h6(e);return new u2(t.lon/15,t.lat,t.dist,e)}(n),i=190.41375788700253+360.9856122880876*e.ut;return new ib(r.ra,r.dec,i,n)}function ob(e,t){let n=uy(t),r=n.tt,i=r/36525,a,o,s;switch(e){case Q.Sun:a=286.13,o=63.87,s=84.176+14.1844*r;break;case Q.Mercury:a=281.0103-.0328*i,o=61.4155-.0049*i,s=329.5988+6.1385108*r+.01067257*Math.sin(Z*(174.7910857+4.092335*r))-.00112309*Math.sin(Z*(349.5821714+8.18467*r))-1104e-7*Math.sin(Z*(164.3732571+12.277005*r))-2539e-8*Math.sin(Z*(339.1643429+16.36934*r))-571e-8*Math.sin(Z*(153.9554286+20.461675*r));break;case Q.Venus:a=272.76,o=67.16,s=160.2-1.4813688*r;break;case Q.Earth:return ab(n);case Q.Moon:let t=Z*(125.045-.0529921*r),c=Z*(250.089-.1059842*r),l=Z*(260.008+13.0120009*r),u=Z*(176.625+13.3407154*r),d=Z*(357.529+.9856003*r),f=Z*(311.589+26.4057084*r),p=Z*(134.963+13.064993*r),m=Z*(276.617+.3287146*r),h=Z*(34.226+1.7484877*r),g=Z*(15.134-.1589763*r),_=Z*(119.743+.0036096*r),v=Z*(239.961+.1643573*r),y=Z*(25.053+12.9590088*r);a=269.9949+.0031*i-3.8787*Math.sin(t)-.1204*Math.sin(c)+.07*Math.sin(l)-.0172*Math.sin(u)+.0072*Math.sin(f)-.0052*Math.sin(g)+.0043*Math.sin(y),o=66.5392+.013*i+1.5419*Math.cos(t)+.0239*Math.cos(c)-.0278*Math.cos(l)+.0068*Math.cos(u)-.0029*Math.cos(f)+9e-4*Math.cos(p)+8e-4*Math.cos(g)-9e-4*Math.cos(y),s=38.3213+(13.17635815-14e-13*r)*r+3.561*Math.sin(t)+.1208*Math.sin(c)-.0642*Math.sin(l)+.0158*Math.sin(u)+.0252*Math.sin(d)-.0066*Math.sin(f)-.0047*Math.sin(p)-.0046*Math.sin(m)+.0028*Math.sin(h)+.0052*Math.sin(g)+.004*Math.sin(_)+.0019*Math.sin(v)-.0044*Math.sin(y);break;case Q.Mars:a=317.269202-.10927547*i+68e-6*Math.sin(Z*(198.991226+19139.4819985*i))+238e-6*Math.sin(Z*(226.292679+38280.8511281*i))+52e-6*Math.sin(Z*(249.663391+57420.7251593*i))+9e-6*Math.sin(Z*(266.18351+76560.636795*i))+.419057*Math.sin(Z*(79.398797+.5042615*i)),o=54.432516-.05827105*i+51e-6*Math.cos(Z*(122.433576+19139.9407476*i))+141e-6*Math.cos(Z*(43.058401+38280.8753272*i))+31e-6*Math.cos(Z*(57.663379+57420.7517205*i))+5e-6*Math.cos(Z*(79.476401+76560.6495004*i))+1.591274*Math.cos(Z*(166.325722+.5042615*i)),s=176.049863+350.891982443297*r+145e-6*Math.sin(Z*(129.071773+19140.0328244*i))+157e-6*Math.sin(Z*(36.352167+38281.0473591*i))+4e-5*Math.sin(Z*(56.668646+57420.929536*i))+1e-6*Math.sin(Z*(67.364003+76560.2552215*i))+1e-6*Math.sin(Z*(104.79268+95700.4387578*i))+.584542*Math.sin(Z*(95.391654+.5042615*i));break;case Q.Jupiter:let b=Z*(99.360714+4850.4046*i),x=Z*(175.895369+1191.9605*i),S=Z*(300.323162+262.5475*i),C=Z*(114.012305+6070.2476*i),ee=Z*(49.511251+64.3*i);a=268.056595-.006499*i+117e-6*Math.sin(b)+938e-6*Math.sin(x)+.001432*Math.sin(S)+3e-5*Math.sin(C)+.00215*Math.sin(ee),o=64.495303+.002413*i+5e-5*Math.cos(b)+404e-6*Math.cos(x)+617e-6*Math.cos(S)-13e-6*Math.cos(C)+926e-6*Math.cos(ee),s=284.95+870.536*r;break;case Q.Saturn:a=40.589-.036*i,o=83.537-.004*i,s=38.9+810.7939024*r;break;case Q.Uranus:a=257.311,o=-15.175,s=203.81-501.1600928*r;break;case Q.Neptune:let w=Z*(357.85+52.316*i);a=299.36+.7*Math.sin(w),o=43.46-.51*Math.cos(w),s=249.978+541.1397757*r-.48*Math.sin(w);break;case Q.Pluto:a=132.993,o=-6.163,s=302.695+56.3625225*r;break;default:throw`Invalid body: ${e}`}let c=o*Z,l=a*Z,u=Math.cos(c),d=new $(u*Math.cos(l),u*Math.sin(l),Math.sin(c),n);return new ib(a/15,o,s,d)}var sb=42.44757626,cb=-76.48505048,lb=new e4(sb,cb,244),ub={spring:[2026,4,30],summer:[2026,6,27],autumn:[2026,10,24],winter:[2027,1,20]};{let e=typeof location>`u`?null:/^(\d{4})-(\d\d?)-(\d\d?)$/.exec(new URLSearchParams(location.search).get(`date`)??``);if(e)for(let t in ub)ub[t]=[+e[1],+e[2],+e[3]]}var db=new Intl.DateTimeFormat(`en-US`,{timeZone:`America/New_York`,hourCycle:`h23`,year:`numeric`,month:`numeric`,day:`numeric`,hour:`numeric`,minute:`numeric`,second:`numeric`});function fb(e){let t={};for(let n of db.formatToParts(e))n.type!==`literal`&&(t[n.type]=+n.value);return Date.UTC(t.year,t.month-1,t.day,t.hour,t.minute,t.second)-Math.floor(e/1e3)*1e3}function pb(e,t){let[n,r,i]=ub[e],a=Date.UTC(n,r-1,i)+t*36e5,o=a-fb(a);return o=a-fb(o),new Date(o)}function mb(e,t,n){let r=t4(e,t,lb,!0,!0),i=g2(t,lb,r.ra,r.dec,`normal`),a=L.degToRad(i.azimuth),o=L.degToRad(i.altitude);return n.set(Math.sin(a)*Math.cos(o),Math.sin(o),-Math.cos(a)*Math.cos(o))}function hb(e,t=new I){return mb(Q.Sun,e,t)}function gb(e,t=new I){return mb(Q.Moon,e,t)}var _b=new e4(sb,cb,244),e8=(e,t=new I)=>t.set(-e.y,e.z,-e.x),t8=`
uniform vec3 uMoonRight, uMoonUp;
float moonHash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float moonNoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(moonHash(i), moonHash(i + vec2(1, 0)), f.x), mix(moonHash(i + vec2(0, 1)), moonHash(i + vec2(1, 1)), f.x), f.y); }
float moonSea(vec2 q, vec4 m) { vec2 d = (q - m.xy) / m.zw; return 1. - smoothstep(.75, 1.15, length(d)); }
/** Reflectance of the moon at a point of its disc, x to the right and y to its north, radius 1. Seas and bright craters stand where they do. */
float moonFace(vec2 p) {
  float z = sqrt(max(1. - dot(p, p), 0.)); vec2 q = vec2(atan(p.x, z), asin(clamp(p.y, -1., 1.))) * 57.2958;
  vec2 w = q + (vec2(moonNoise(q * .11), moonNoise(q * .11 + 40.)) - .5) * 11. + (vec2(moonNoise(q * .3), moonNoise(q * .3 + 9.)) - .5) * 5.;
  float s = max(moonSea(w, vec4(59, 17, 9, 7)), moonSea(w, vec4(17.5, 28, 11, 10))); s = max(s, moonSea(w, vec4(31, 8.5, 15, 11))); s = max(s, moonSea(w, vec4(51, -8, 9, 14))); s = max(s, moonSea(w, vec4(35, -15, 6, 6)));
  s = max(s, moonSea(w, vec4(-16, 33, 21, 17))); s = max(s, moonSea(w, vec4(-55, 20, 17, 28))); s = max(s, moonSea(w, vec4(-39, -24, 7, 7))); s = max(s, moonSea(w, vec4(-17, -20, 13, 10))); s = max(s, moonSea(w, vec4(-32, 4, 14, 10))); s = max(s, .7 * moonSea(w, vec4(0, 56, 42, 4.5))); s = max(s, .7 * moonSea(w, vec4(4, 13, 6, 5)));
  float a = mix(1., .52, s * (.85 + .3 * moonNoise(q * .5))) * (.9 + .2 * moonNoise(q * .22));
  vec2 t = q - vec2(-11, -43); float r = length(t); a += .35 * exp(-r * .22) + .16 * exp(-r * .03) * pow(.5 + .5 * sin(atan(t.y, t.x) * 9. + 2. * moonNoise(t * .1)), 6.);
  a += .3 * exp(-length(q - vec2(-20, 10)) * .3) + .22 * exp(-length(q - vec2(-38, 8)) * .4) + .3 * exp(-length(q - vec2(-47, 24)) * .6);
  return a;
}
/** Light of the moon in direction d, given its direction, the sun's, and the brightness of its full face. */
vec3 moonDisc(vec3 d, vec3 m, vec3 sun, vec3 full, float px) {
  const float R = .00452; vec2 p = vec2(dot(d, uMoonRight), dot(d, uMoonUp)) / R; float r = length(p); if (r > 1. + px / R || dot(d, m) < 0.) return vec3(0.);
  vec2 c = p / max(r, 1.); float z = sqrt(max(1. - dot(c, c), 0.)); vec3 n = uMoonRight * c.x + uMoonUp * c.y - m * z;
  float l = dot(n, sun), lit = smoothstep(-.02, .12, l) * mix(1., sqrt(max(l, 0.)), .45);
  return full * (moonFace(c) * lit + .0025 * vec3(.6, .8, 1.3)) * (1. - smoothstep(1. - px / R, 1. + px / R, r));
}
`,n8=[[Q.Venus,1,.97,.88],[Q.Jupiter,1,.93,.82],[Q.Mars,1,.62,.4],[Q.Saturn,1,.9,.7]],r8=class{points;uniforms={uMoonRight:{value:new I(1,0,0)},uMoonUp:{value:new I(0,1,0)}};rot={value:new at};gain={value:1};pixel={value:.001};geo=new rn;count=0;at=0;constructor(e,t){let n=new he({name:`stars`,transparent:!0,blending:5,blendEquation:100,blendSrc:201,blendDst:201,depthWrite:!1,depthTest:!0,toneMapped:!1,uniforms:{...e,uStarRot:this.rot,uStarGain:this.gain,uStarPixel:this.pixel,uTime:t},vertexShader:`#include <common>
        ${a0}
        attribute vec4 star; varying vec3 vC; uniform mat3 uStarRot; uniform float uStarGain, uStarPixel, uFarZ, uTime;
        void main(){ vec3 d = position; if (star.w >= 0.) d = uStarRot * d; vec4 v = projectionMatrix * vec4(mat3(viewMatrix) * d, 1.);
          float h = max(d.y, 0.), T = exp(-.28 / (h + .06)) * step(0., d.y); if (uCloudsOn > 0.) T *= max(cloudsAt(d).b, 0.); T *= cirrusAt(d, 0.).y;
          float s = 2.3, tw = 1. + .35 * exp(-h * 3.) * sin(uTime * (7. + 5. * fract(star.w * 7.3)) + star.w * 40.);
          vC = star.rgb * uStarGain * T * tw / (uStarPixel * uStarPixel * s * s * .55); if (max(vC.r, vC.b) < 2e-4 || v.w <= 0.) v = vec4(2., 2., 2., 1.);
          gl_Position = vec4(v.xy / v.w, uFarZ, 1.); gl_PointSize = s; }`,fragmentShader:`varying vec3 vC; void main(){ vec2 p = gl_PointCoord * 2. - 1.; gl_FragColor = vec4(min(vC * exp(-dot(p, p) * 2.2), vec3(60.)), 1.); }`});this.points=new _e(this.geo,n),this.points.frustumCulled=!1,this.points.renderOrder=1001,this.points.visible=!1,this.points.name=`stars`,this.points.raycast=()=>{}}async load(e=`/lib/atmosphere/stars.bin`){let t=await fetch(e);if(!t.ok)throw Error(e+`: `+t.status);let n=new DataView(await t.arrayBuffer()),r=n.byteLength/10,i=r+n8.length,a=new Float32Array(i*3),o=new Float32Array(i*4);for(let e=0;e<r;e++){let t=e*10;a.set([n.getInt16(t,!0)/32767,n.getInt16(t+2,!0)/32767,n.getInt16(t+4,!0)/32767],e*3);let r=this.lux(n.getUint8(t+6)/255*10-2),i=[n.getUint8(t+7),n.getUint8(t+8),n.getUint8(t+9)].map(e=>(e/255)**1.6),s=i[0]*.2126+i[1]*.7152+i[2]*.0722||1;o.set([i[0]/s*r,i[1]/s*r,i[2]/s*r,e%997/997],e*4)}this.count=r,this.geo.setAttribute(`position`,new _t(a,3)),this.geo.setAttribute(`star`,new _t(o,4)),this.at=0}lux(e){return 3556e-8*10**(-.31*e)/3e4}update(e,t,n,r,i){if(this.gain.value=t,this.pixel.value=n,this.points.visible=this.count>0&&r<-.08,Math.abs(e.getTime()-this.at)<2e4)return;this.at=e.getTime();let a=tb(e,_b),o=a.rot;this.rot.value.set(-o[0][1],-o[1][1],-o[2][1],o[0][2],o[1][2],o[2][2],-o[0][0],-o[1][0],-o[2][0]);let s=e8(_6(a,ob(Q.Moon,e).north));if(this.uniforms.uMoonUp.value.copy(s).addScaledVector(i,-s.dot(i)).normalize(),this.uniforms.uMoonRight.value.crossVectors(i,this.uniforms.uMoonUp.value).normalize(),!this.count)return;let c=this.geo.getAttribute(`position`),l=this.geo.getAttribute(`star`);n8.forEach(([t,n,r,i],a)=>{let o=t4(t,e,_b,!0,!0),s=g2(e,_b,o.ra,o.dec,`normal`),u=L.degToRad(s.azimuth),d=L.degToRad(s.altitude),f=this.lux(d6(t,e).mag),p=n*.2126+r*.7152+i*.0722;c.setXYZ(this.count+a,Math.sin(u)*Math.cos(d),Math.sin(d),-Math.cos(u)*Math.cos(d)),l.setXYZW(this.count+a,n/p*f,r/p*f,i/p*f,-.01-a*.1)}),c.needsUpdate=l.needsUpdate=!0}},i8=class{drops;flakes;group=new O;rain;snow;u;constructor(e,t=16e3,n=14e3){this.drops=t,this.flakes=n;let r=e;this.u={uTime:e.uTime,uWind:e.uWind,uSkyE:e.uSkyE,uSunE:e.uSunE,uMoonE:r.uMoonE,uSunDir:e.uSunDir,uFall:{value:0},uFlake:{value:1},uFrame:{value:.02},uPixel:{value:.001},uEye:{value:new I},uBox:{value:1}};let i=e=>{let t=new nt;t.setAttribute(`position`,new _t(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3)),t.setIndex([0,1,2,0,2,3]);let n=new Float32Array(e*4),r=12345,i=()=>(r=(r*0x41c64e6d+12345)%0x80000000)/0x80000000;for(let e=0;e<n.length;e++)n[e]=i();return t.setAttribute(`seed`,new rt(n,4)),t.instanceCount=e,t},a=(e,t,n)=>new he({name:e,uniforms:this.u,transparent:!0,depthWrite:!1,toneMapped:!1,side:2,blending:5,blendEquation:100,blendSrc:201,blendDst:205,vertexShader:`#include <common>
attribute vec4 seed; varying vec2 vP; varying float vA; uniform float uTime, uFall, uPixel, uFrame; uniform vec3 uWind, uEye;
${t}`,fragmentShader:`varying vec2 vP; varying float vA; uniform vec3 uSkyE, uSunE, uMoonE; uniform float uFlake; ${n}`});this.rain=new M(i(t),a(`rain`,`
      void main(){ const vec3 B = vec3(26., 15., 26.); float sp = 7.5 + 2.5 * seed.w; vec3 v = vec3(uWind.x * 3.2, -sp, uWind.z * 3.2);
        vec3 p = mod(seed.xyz * B + v * uTime - uEye, B) - B * .5; float r = length(p); vec3 w = uEye + p, s = v * .019;      // what a shutter of 1/50 s smears it to
        vec4 a = viewMatrix * vec4(w, 1.), b = viewMatrix * vec4(w + s, 1.); vec2 d = normalize(b.xy / -b.z - a.xy / -a.z + 1e-6), n = vec2(-d.y, d.x);
        float z = -a.z, thick = max(.0011, uPixel * z * .62); a.xyz = mix(a.xyz, b.xyz, position.y * .5 + .5); a.xy += n * position.x * thick;
        vP = position.xy; vA = step(seed.w * .999, uFall) * .0011 / thick * smoothstep(.35, 1.3, z) * (1. - smoothstep(10., 13., r)); gl_Position = vA > 0. ? projectionMatrix * a : vec4(2., 2., 2., 1.); }`,`void main(){ float e = (1. - vP.x * vP.x) * (1. - vP.y * vP.y * vP.y * vP.y), a = vA * e * .62; gl_FragColor = vec4((uSkyE * .42 + (uSunE + uMoonE) * .06) * a, a * .45); }`)),this.snow=new M(i(n),a(`snow`,`
      void main(){ const vec3 B = vec3(30., 17., 30.); float sp = .8 + .7 * seed.w, t = uTime; vec3 v = vec3(uWind.x * 1.6, -sp, uWind.z * 1.6);
        vec3 q = seed.xyz * B + v * t; q.xz += vec2(sin(t * (.7 + seed.w) + seed.x * 40.), cos(t * (.6 + seed.y) + seed.z * 40.)) * (.25 + .35 * seed.y); q.x += .8 * sin(q.y * .35 + t * .4); q.z += .8 * cos(q.y * .3 + t * .33);
        vec3 p = mod(q - uEye, B) - B * .5; float r = length(p); vec3 o = v; o.xz += vec2(cos(t * (.7 + seed.w) + seed.x * 40.) * (.7 + seed.w), -sin(t * (.6 + seed.y) + seed.z * 40.) * (.6 + seed.y)) * (.25 + .35 * seed.y);
        vec4 a = viewMatrix * vec4(uEye + p, 1.); vec2 way = (viewMatrix * vec4(o * uFrame, 0.)).xy * .5; float z = -a.z, size = mix(.0022, .0062, seed.w * seed.w), blur = .0016 * abs(1. / max(z, .05) - .12) * z * 3.;   // out of focus close by
        float s = max(size + blur, uPixel * z * .75); float len = length(way); vec2 e = len > 1e-5 ? way / len : vec2(0., 1.); a.xy += e * position.y * (s + len) + vec2(-e.y, e.x) * position.x * s; vP = position.xy; vA = step(fract(seed.w * 7.7), uFall) * min((size * size * 1.6) / (s * (s + len)), 1.) * smoothstep(.25, .9, z) * (1. - smoothstep(12., 15., r)); gl_Position = vA > 0.002 ? projectionMatrix * a : vec4(2., 2., 2., 1.); }`,`void main(){ float d = dot(vP, vP); if (d > 1.) discard; float a = vA * (1. - smoothstep(.45, 1., d)); gl_FragColor = vec4((uSkyE * uFlake * .34 + (uSunE + uMoonE) * .16) * a, a); }`));for(let e of[this.rain,this.snow])e.frustumCulled=!1,e.renderOrder=1010,e.visible=!1,e.raycast=()=>{},this.group.add(e);this.group.name=`fall`}update(e,t,n,r,i=1){if(this.u.uFlake.value=i,this.u.uEye.value.copy(e),this.u.uPixel.value=r,this.u.uFall.value=Math.max(t,n),this.rain.visible=t>.01,this.snow.visible=n>.01,this.rain.visible&&this.snow.visible){let e=t>=n;this.rain.visible=e,this.snow.visible=!e}}},a8=`
uniform vec2 uFalling; uniform vec3 uFallLight; uniform float uFallTime; uniform vec2 uFallWind;
float fallHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec3 fallOver(vec3 c, vec3 d, float dist) {
  if (uFalling.x + uFalling.y <= .01) return c; float az = atan(d.z, d.x), up = d.y / max(length(d.xz), .2), snow = step(uFalling.x, uFalling.y), k = max(uFalling.x, uFalling.y), sum = 0.;
  for (int i = 0; i < 4; i++) { float D = 15. * pow(1.9, float(i)); if (dist < D) break; float n = floor(6.2831853 * D / mix(.09, .22, snow)), cell = mix(1.5, .22, snow);
    vec2 q = vec2(az / 6.2831853 * n, up * D / cell); float sp = mix(8.2, 1.1, snow) / cell; q.x += uFallWind.x * (snow > .5 ? uFallTime * 1.5 / .22 : up * D * 1.4); float col = floor(q.x), h = fallHash(vec2(col, float(i) * 17.)); q.y += uFallTime * sp * (.85 + .3 * h) + h * 57.;
    vec2 id = vec2(col, floor(q.y)), f = fract(q); float e = fallHash(id + float(i) * 31.); vec2 o = vec2(.25 + .5 * fallHash(id + 3.), .3 + .4 * fallHash(id + 7.));
    float s = snow > .5 ? 1. - smoothstep(.05, .2, length((f - o) * vec2(1., 1.))) : (1. - smoothstep(.0, .09, abs(f.x - o.x))) * smoothstep(0., .1, f.y) * (1. - smoothstep(.16, .34, f.y)); sum += s * step(e, k * mix(.5, .34, snow)) * mix(.11, .5, snow) / (1. + .5 * float(i)); }
  float a = min(sum, .8) * mix(.55, 1., snow); return mix(c, uFallLight, a);
}
`,o8={clear:{base:1500,thick:900,cover:0,density:.03,stratus:0,detail:.7,soft:.22,cirrus:.34,haze:34e-6,hazeH:1100,mist:0,sun:1,rain:0,snow:0},fair:{base:1450,thick:1350,cover:.68,density:.07,stratus:0,detail:.75,soft:.6,cirrus:.4,haze:46e-6,hazeH:1e3,mist:0,sun:1,rain:0,snow:0},overcast:{base:1150,thick:900,cover:1.2,density:.024,stratus:1,detail:.7,soft:1.05,cirrus:0,haze:8e-5,hazeH:900,mist:.05,sun:.02,rain:0,snow:0},mist:{base:1300,thick:700,cover:1.1,density:.018,stratus:.8,detail:.6,soft:.9,cirrus:0,haze:.011,hazeH:70,mist:.35,sun:.35,rain:0,snow:0},rain:{base:800,thick:1300,cover:1.22,density:.026,stratus:1,detail:.8,soft:.95,cirrus:0,haze:4e-4,hazeH:800,mist:.3,sun:0,rain:1,snow:0},snow:{base:850,thick:1200,cover:1.25,density:.02,stratus:1,detail:.6,soft:1,cirrus:0,haze:.0012,hazeH:700,mist:.15,sun:0,rain:0,snow:1}},s8=Object.keys(o8.clear);function c8(e,t={...o8.fair}){let n=0;for(let t in o8)n+=e[t]??0;for(let r of s8){let i=0;for(let t in o8){let a=(e[t]??0)/(n||1),o=o8[t][r];i+=a*(r===`haze`?Math.log(o):o)}t[r]=r===`haze`?Math.exp(i):i}return t}var l8=e=>e.r*.2126+e.g*.7152+e.b*.0722,u8=new I(0,1,0),d8=e=>.1023-1.3945*e-.4002*e*e;function f8(e,t,n){let r=Math.log(Math.max(e,1e-9)/Math.max(t,1e-9)),i=Math.log(Math.max(n,1e-9)/Math.max(t,1e-9)),a=-.4,o=.6;for(let e=0;e<18;e++){let e=(a+o)/2;i-e>d8(Math.min(Math.max(r-e,-1.2),1.3))?a=e:o=e}return Math.exp((a+o)/2)}var p8=11e-5,m8=new F(.7,.85,1.25).multiplyScalar(6e-8),h8=new F(1.3,.95,.62).multiplyScalar(16e-8),g8=new F(.7,.95,1.42),_8=new F(.98,.97,1.03).multiplyScalar(21e-6),ex=new F(.94,.97,1.1).multiplyScalar(85e-7),tx=.2,nx=new F(1.35,.88,.5).multiplyScalar(21e-6),rx=new F,ix=new F,ax=m8.clone().multiplyScalar(Math.PI),ox=class{r;scene;g;atm=new n0;air=new o0;clouds;stars;fall;look={...o8.fair};mesh;probe;sun=new se(0xffffff,1);pre=1;level=1;scale=1;incident=new F(1,1,1);mist=0;jumped=!1;white=new I(1,1,1);uniforms;raw={sun:new F,moon:new F,sky:new F,est:new F};rawSH=new it;probed=new F;sh=new it;last={sun:new I(9,9,9),eye:new I,look:``};drawn={sun:new I(9,9,9),look:``,pre:1,light:1,fresh:-1};haveProbe=!1;table=b(256,256);tablePass;queue=0;get probeGain(){return this.pre/this.drawn.pre*this.fade}get fade(){return this.now/this.drawn.light}now=1;turn=0;around=0;town=new F(0,0,0);greyer=0;gold=0;held=0;was=0;turned=!1;gliding=!1;toDay=!1;changing=!1;hold=!1;hurry=0;constructor(e,t,n){this.r=e,this.scene=t,this.g=n;let r=n;r.uMoonE??={value:new F(0,0,0)},this.clouds=new di(e),this.tablePass=new C(`sky-table`,r0,{...this.atm.uniforms,uGlow:{value:new F},uTownGlow:{value:new F},uEye:{value:new I(0,250,0)}}),this.air.u.tSkyTable.value=this.table.texture,this.uniforms={...this.air.u,...this.clouds.uniforms,uSunDir:n.uSunDir,uMoonDir:n.uMoonDir,uEye:this.tablePass.u.uEye,uSunDisc:{value:new F},uMoonDisc:{value:new F},uGround:{value:new F},uFarZ:{value:+!e.capabilities.reversedDepthBuffer}},this.stars=new r8(this.uniforms,n.uTime),Object.assign(this.uniforms,this.stars.uniforms),t.add(this.stars.points),this.stars.load().catch(e=>console.warn(`[sky] `+e.message)),this.fall=new i8(n),t.add(this.fall.group);let i=new he({name:`sky`,depthWrite:!1,depthTest:!0,toneMapped:!1,uniforms:this.uniforms,vertexShader:`varying vec3 vRay; uniform float uFarZ;
        void main(){ vec2 p = position.xy; vec3 v = vec3((p + vec2(projectionMatrix[2][0], projectionMatrix[2][1])) / vec2(projectionMatrix[0][0], projectionMatrix[1][1]), -1.);
          vRay = transpose(mat3(viewMatrix)) * v; gl_Position = vec4(p, uFarZ, 1.); }`,fragmentShader:`#include <common>
        ${a0}
        ${t8}
        varying vec3 vRay; uniform vec3 uSunDir, uMoonDir, uSunDisc, uMoonDisc, uGround;
        void main(){ vec3 d = normalize(vRay), far = vec3(0.);
          float a = length(cross(d, uSunDir)), px = fwidth(a);
          if (dot(d, uSunDir) > 0.) { float x = min(a / .00465, 1.), limb = 1. - .6 * (1. - sqrt(1. - x * x)); far += uSunDisc * limb * (1. - smoothstep(.00465 - px, .00465 + px, a)); }
          far += moonDisc(d, uMoonDir, uSunDir, uMoonDisc, fwidth(a));
          vec3 c;
          if (d.y < -.004) { // where the world has no ground (yet): land, far off, in the same air
            vec3 q = cameraPosition + d * min((cameraPosition.y - 60.) / -d.y, 9e4), T, s = airTo(cameraPosition, q, T); c = uGround * T + s; }
          else c = skyHold(skyAll(cameraPosition, normalize(vec3(d.x, max(d.y, .0005), d.z)), far));
          gl_FragColor = vec4(min(c, vec3(6e4)), 1.); }`}),a=new rn;a.setAttribute(`position`,new _t(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3)),this.mesh=new M(a,i),this.mesh.name=`sky`,this.mesh.frustumCulled=!1,this.mesh.renderOrder=1e3,this.mesh.visible=!1,this.mesh.raycast=()=>{},t.add(this.mesh),this.probe=new u0(e,`${a0}
      uniform vec3 uEye, uGround; vec3 skyRadianceEnv(vec3 d) { return d.y > -.02 ? skyAll(uEye, normalize(vec3(d.x, max(d.y, .001), d.z)), vec3(0.)) : uGround; }`,this.uniforms);let o=this.sun;o.castShadow=!0,o.shadow.mapSize.set(4096,4096),o.shadow.bias=-4e-4,o.shadow.normalBias=.08,t.add(o,o.target),this.atm.load().then(()=>{this.mesh.visible=!0,this.last.sun.set(9,9,9)},e=>console.error(`[sky] `+e.message))}busy(){return!this.atm.ready||!this.haveProbe}update(e,t,n,r,i,a){let o=this.g,s=o.uSunDir.value,c=o.uMoonDir.value,l=this.raw,u=Math.max(e.position.y,116),d=this.uniforms,f=this.atm,p=this.air.u,m=this.look;c8(i,m);let h=o.uSeason.value,g=L.smoothstep(s.y,-.2,0)*(1-L.smoothstep(s.y,.1,.3))*(a.hour<12);this.mist=Math.max(m.mist,.75*g*(1-m.cover*m.stratus)*(.45*h.x+.5*h.y+h.z+.25*h.w)),p.uHaze.value.set(m.haze*(1+.6*this.mist),m.hazeH,240,.78),p.uSea.value.x=.012*L.smoothstep(this.mist,.15,.8),p.uSea.value.y=178+22*this.mist;let _=e=>m.haze*m.hazeH*Math.exp(-(u-240)/m.hazeH)/Math.max(e,.02);f.sun(s.y,u,l.sun,_(s.y)),f.sun(c.y,u,l.moon,_(c.y)).multiplyScalar(m1).multiply(g8);let v=s.y<-.33?0:10**(18*Math.min(s.y+.2,0)),y=s.y<-.05&&c.y>-.2?m1:0,b=new F;f.sky(s.y,u,l.est).multiplyScalar(s.y<-.2?v:1).add(f.sky(c.y,u,b).multiplyScalar(y)).add(ax);let x=L.smoothstep(-s.y,-.16,.06),S=f.uniforms.uAtmTint.value.set(1-.5*x**.6,1-.06*x,1+.08*x),C=L.smoothstep(s.y,-.035,.03);S.set(L.lerp(S.x,l1(s.y),C),L.lerp(S.y,1,C),L.lerp(S.z,1+.06*x,C)),l.est.r*=S.x,l.est.g*=S.y,l.est.b*=S.z;let ee=L.smoothstep(-s.y,-.02,.05)*(1-L.smoothstep(-s.y,.2,.33));if(ee>0){let e=1;for(let t=0;t<24&&f8(l.est.r*e,l.est.g,l.est.b)>1.01;t++)e*=.96;e=1+(e-1)*ee,S.x*=e,l.est.r*=e}{let e=f.uniforms.uAtmLow.value.set(1,1,1).lerp(S,.3),t=L.smoothstep(s.y,-.17,-.06);e.set(L.lerp(e.x,l1(s.y),t),L.lerp(e.y,1,t),L.lerp(e.z,S.z,t))}let w=Math.min(1,m.cover*m.stratus),T=b.copy(l.sun).multiplyScalar(Math.max(s.y,0)).add(l.est).multiplyScalar(.36);l.est.lerp(T,w),l.sun.multiplyScalar(m.sun),l.moon.multiplyScalar(m.sun);let E=w*o.uNight.value*(1-L.smoothstep(s.y,-.2,-.05));l.est.add(b.copy(_8).multiplyScalar(Math.PI*E*tx)),this.around=E*.8*1.75,this.now=Math.max(l8(l.est),1e-12),this.haveProbe&&l.sky.copy(this.probed).multiplyScalar(this.fade);let D=Math.max(s.y,0),te=Math.max(c.y,0);this.incident.copy(l.est),this.incident.r+=l.sun.r*D+l.moon.r*te,this.incident.g+=l.sun.g*D+l.moon.g*te,this.incident.b+=l.sun.b*D+l.moon.b*te;let ne=(l8(l.est)+l8(l.sun)*.6+l8(l.moon)*.6)*.55,re=Math.max(ne,p8),ie=-1.15*L.smoothstep(-Math.log2(re/.35),0,6.5)-.4*w,O=this.pre=Math.PI/re*2**ie,k=l8(ex)*Math.PI*(1-w)*o.uNight.value*(1-L.smoothstep(s.y,-.2,-.05))+l8(_8)*Math.PI*this.around;this.level=2**ie*(ne+k*.55)/re,this.hold=this.gliding&&(s.y<.1&&(this.toDay||s.y>-.15)||this.changing&&s.y<.2&&s.y>-.15&&a.hour>12),this.hurry=this.gliding?1.5:Math.max(0,this.hurry-r),p.uTownAir.value.copy(nx).multiplyScalar(O*E*.3),this.gold=a.hour>12?(1-w)*(1-L.smoothstep(s.y,.12,.26))*L.smoothstep(s.y,-.14,-.02):0,this.held=r===0||this.last.sun.distanceTo(s)>.12?this.gold:this.held+(this.gold-this.held)*(1-Math.exp(-r/.9)),this.held<.001&&(this.held=0),p.uHold.value.set(3*this.held,.55,.35*this.held,.4*this.held),p.uRim.value=.3*this.held,o.uDusk.value=this.gold,f.uniforms.uAtmScale.value=p1*O,f.uniforms.uAtmSun.value.copy(s),f.uniforms.uAtmMoon.value.copy(c),f.uniforms.uAtmE.value.set(v,y),o.uNits.value=O/3e4,o.uSunE.value.copy(l.sun).multiplyScalar(O),o.uMoonE.value.copy(l.moon).multiplyScalar(O);let ae=l8(l.moon)>l8(l.sun)||s.y<-.1,A=ae?c:s;p.uKeyDir.value.copy(A),p.uHazeSun.value.copy(ae?l.moon:l.sun).multiplyScalar(O),this.tablePass.u.uGlow.value.copy(m8).multiplyScalar(O),this.tablePass.u.uTownGlow.value.copy(h8).multiplyScalar(O*o.uNight.value);let oe=p.uHazeAmb.value.copy(l.est);if(this.haveProbe){let e=l8(l.est)/Math.max(l8(l.sky),1e-12),t=.75;oe.setRGB(oe.r+(l.sky.r*e-oe.r)*t,oe.g+(l.sky.g*e-oe.g)*t,oe.b+(l.sky.b*e-oe.b)*t)}oe.multiplyScalar(.5/Math.PI).add(b.copy(this.incident).multiplyScalar(.065/Math.PI)).multiplyScalar(O),d.uEye.value.set(e.position.x,u,e.position.z),d.uGround.value.copy(this.incident).multiplyScalar(O*.1/Math.PI);let se=1/(Math.PI*.00465*.00465);d.uSunDisc.value.copy(f.sun(1,8e4)).multiplyScalar(se*O),d.uMoonDisc.value.setRGB(1,.95,.86).multiplyScalar(Math.min(.15*O,5));let ce=2*Math.tan(L.degToRad(e.fov/2))/Math.max(this.r.domElement.height*this.scale,1);this.stars.update(pb(a.season,a.hour),O,ce,s.y,c),this.fall.update(e.position,m.rain,m.snow,ce,1-.5*Math.min(1,this.around));let le=ae?m1:1;if(d.uCloudSun.value.copy(f.sun(A.y,m.base+m.thick*.6)).multiplyScalar(le*O),d.uCirrusSun.value.copy(f.sun(A.y,9e3)).multiplyScalar(le*O),ae&&(d.uCloudSun.value.multiply(g8),d.uCirrusSun.value.multiply(g8)),d.uCloudSky.value.copy(f.sky(s.y,2e3)),d.uCloudSky.value.r*=S.x,d.uCloudSky.value.g*=S.y,d.uCloudSky.value.b*=S.z,d.uCloudSky.value.multiplyScalar(s.y<-.2?v:1).add(f.sky(c.y,2e3,b).multiplyScalar(y)).add(ax).multiplyScalar(O),E){let e=1-.8*E;d.uCloudSun.value.multiplyScalar(e),d.uCloudSky.value.multiplyScalar(e),d.uCirrusSun.value.multiplyScalar(e)}d.uCloudTown.value.copy(h8).multiplyScalar(O*o.uNight.value*1.5).add(b.copy(_8).multiplyScalar(O*E*tx));{let e=this.gliding&&r>0&&Math.abs(w-this.was)>1e-5,t=this.clouds;this.turned&&!e&&t.renew(),this.turned=e,this.was=w,t.open=r===0?0:t.open+(+e-t.open)*(1-Math.exp(-r/(e?.3:.9))),t.open<.001&&(t.open=0)}let ue=[m.base,m.thick,m.cover,m.stratus,m.cirrus].map(e=>e.toFixed(2)).join(),de=this.last;Object.assign(this.clouds.look,{base:m.base,thick:m.thick,cover:m.cover,density:m.density,stratus:m.stratus,detail:m.detail,soft:m.soft,cirrus:m.cirrus});let fe=de.sun.distanceTo(s),pe=f.ready&&(fe>.12||de.eye.distanceTo(e.position)>1200||r===0&&de.look!==ue||Math.abs(+de.look.split(`,`)[2]-m.cover)>.3);if(f.ready){let t=this.r.getRenderTarget();this.tablePass.render(this.r,this.table),this.clouds.update(r,e.position,A,o.uWind.value,pe,fe>2e-4||de.look!==ue?4:1),this.r.setRenderTarget(t)}de.sun.copy(s),de.eye.copy(e.position),de.look=ue,this.jumped=pe,this.updateProbe(pe,ue);let j=0;if(this.town.setRGB(0,0,0),this.haveProbe){for(let e=0;e<9;e++)this.sh.coefficients[e].copy(this.rawSH.coefficients[e]).multiplyScalar(O*this.fade);let e=(1-w)*o.uNight.value*(1-L.smoothstep(s.y,-.2,-.05))*O,t=this.sh.coefficients[0];t.x+=ex.r*e*3.545,t.y+=ex.g*e*3.545,t.z+=ex.b*e*3.545,j=e;let r=this.around*O*3.545;t.x+=_8.r*r,t.y+=_8.g*r,t.z+=_8.b*r,this.town.copy(ex).multiplyScalar(e).add(b.copy(_8).multiplyScalar(this.around*O));let i=this.greyer=.45*(1-o.uSnow.value)*L.smoothstep(s.y,-.05,.05);if(i)for(let e of this.sh.coefficients){let t=e.x*.2126+e.y*.7152+e.z*.0722;e.x+=(t-e.x)*i,e.y+=(t-e.y)*i,e.z+=(t-e.z)*i}n?.setSky(this.sh),this.scene.environmentIntensity=this.probeGain}o.uSkyE.value.copy(this.haveProbe?l.sky:l.est).multiplyScalar(O).add(b.copy(ex).multiplyScalar(Math.PI*j)).add(b.copy(_8).multiplyScalar(Math.PI*this.around*O)),this.balance(D,w);{let e=w*(1-L.smoothstep(s.y,.2,.5))*L.smoothstep(s.y,-.12,.02),t=a.hour>12?e:0,n=e-t,r=this.white;r.x*=1+.13*t-.05*n,r.y*=1-.01*t+.005*n,r.z*=1-.17*t+.09*n,r.multiplyScalar(1-.24*t-.03*n)}let M=this.sun,me=Math.min(1400,Math.max(60,e.position.distanceTo(t)*1.3)),he=e.getWorldDirection(new I),ge=e.position.clone().addScaledVector(he,me*.6).setY(t.y);M.color.copy(o.uSunE.value),M.intensity=1,M.target.position.copy(ge),M.position.copy(ge).addScaledVector(s,2500),M.target.updateMatrixWorld();let _e=M.shadow.camera;_e.left=_e.bottom=-me,_e.right=_e.top=me,_e.near=10,_e.far=6e3,_e.updateProjectionMatrix()}balance(e,t){let n=this.g,r=n.uSunDir.value.y,i=L.smoothstep,a=rx.copy(this.haveProbe?this.raw.sky:this.raw.est),o=this.raw.sun,s=this.raw.moon,c=Math.max(n.uMoonDir.value.y,0);a.add(ix.copy(ex).multiplyScalar(Math.PI*(1-t)*n.uNight.value*(1-i(r,-.2,-.05))*i(r,-.3,-.2))),a.add(ix.copy(_8).multiplyScalar(Math.PI*this.around));let l=a.r+o.r*e+s.r*c,u=a.g+o.g*e+s.g*c,d=a.b+o.b*e+s.b*c,f=l*.2126+u*.7152+d*.0722,p=1-i(r,-.24,-.1),m=L.lerp(.52,.36,i(r,-.05,.06)),h=L.lerp(m,.93,i(r,.1,.48));h=L.lerp(h,Math.max(h,L.lerp(.6,.85,i(r,.12,.45))),t)+.24*n.uSnow.value*(1-t)*i(r,.08,.2)*(1-i(r,.25,.5)),h=L.lerp(h,.11,p);let g=this.white.set((f/l)**h,(f/u)**h,(f/d)**h),_=f8(a.r*g.x,a.g*g.y,a.b*g.z)**.95;g.y*=_,g.multiplyScalar((l*g.x*.2126+u*g.y*.7152/_+d*g.z*.0722)/(l*g.x*.2126+u*g.y*.7152+d*g.z*.0722))}updateProbe(e,t){if(!this.atm.ready)return;let n=this.drawn,r=this.r.getRenderTarget(),i=this.probe,a=n.pre/this.pre/this.fade,o=n.sun.distanceTo(this.g.uSunDir.value)>.004||n.look!==t||this.clouds.fresh>n.fresh+3,s=(e,t,n=this.turn)=>{if(n!==this.turn)return;for(let n=0;n<9;n++)this.rawSH.coefficients[n].copy(e.coefficients[n]).multiplyScalar(1/t);let r=this.rawSH.getIrradianceAt(u8,new I);this.probed.setRGB(Math.max(r.x,0),Math.max(r.y,0),Math.max(r.z,0)),this.raw.sky.copy(this.probed).multiplyScalar(this.fade)},c=()=>{n.sun.copy(this.g.uSunDir.value),n.look=t,n.fresh=this.clouds.fresh};if(e||!this.haveProbe||a>2.5||a<.4){c(),this.turn++,n.pre=this.pre,n.light=this.now;for(let e=0;e<6;e++)i.face(e);i.project(!0,e=>s(e,n.pre)),this.scene.environment=i.reflections(),this.haveProbe=!0,this.queue=0}else if(this.queue===0)o&&(c(),this.queue=1);else{let e=this.queue++,t=this.uniforms,r=[t.uSkyGain,t.uHazeSun,t.uHazeAmb,t.uTownAir,t.uGround,t.uCloudSun,t.uCloudSky,t.uCloudTown,t.uCirrusSun],o=e=>{for(let t of r)typeof t.value==`number`?t.value*=e:t.value.multiplyScalar(e)};if(e<=6)o(a),i.face(e-1),o(1/a);else if(e===7){let e=n.pre,t=this.turn;i.project(!1,n=>s(n,e,t))}else i.refine(e-8),e===13&&(this.queue=0)}this.r.setRenderTarget(r)}},sx=[3.5,.6,1.2,.85,7,.35,.8,2.2],cx=(e,t)=>{let n=1,r=0;for(;e>0;)n/=t,r+=e%t*n,e=Math.floor(e/t);return r},lx=`
// History lives in a space where a lamp counts for as much as the screen can show of it, so that one bright sample cannot make an edge crawl.
float lum(vec3 c) { return dot(c, vec3(.25, .5, .25)); }
vec3 squash(vec3 c) { return c / (4. + lum(c)); }      // 4: a lamp of 2000 still keeps its brightness in half floats
vec3 unsquash(vec3 c) { return 4. * c / max(1. - lum(c), 5e-4); }
vec3 toY(vec3 c) { return vec3(dot(c, vec3(.25, .5, .25)), .5 * (c.r - c.b), dot(c, vec3(-.25, .5, -.25))); }
vec3 fromY(vec3 y) { return vec3(y.x + y.y - y.z, y.x + y.z, y.x - y.y - y.z); }
`,ux=`
precision highp float; precision highp sampler2D;
layout(location = 0) out vec4 oColor; layout(location = 1) out vec4 oDist;
in vec2 vUv;
uniform sampler2D tColor, tDepth, tHist, tDist;
uniform vec4 uIn, uOut;        // size and 1 / size of the scene target and of the picture
uniform vec2 uJit;             // where this frame stands inside the pixel, in scene pixels
uniform vec4 uProj, uDepthK;   // projection without the jitter; depth to distance
uniform mat3 uRot; uniform mat4 uPrev; uniform vec3 uShift;   // view to world, world directions to last frame's clip space, how far the eye moved
uniform float uGlide;          // hour or weather are gliding
uniform float uKeep, uGain;    // longest memory in frames, change of exposure
uniform vec4 uTa, uTb;         // tuned by eye and by measure, see TUNE
${lx}
${dn}
bool sky(float d) { return uDepthK.z > .5 ? d <= 0. : d >= 1.; }
float dist(float d) { return sky(d) ? 1e5 : uDepthK.y / (d + uDepthK.x); }
vec3 ray(vec2 uv) { return uRot * vec3((uv * 2. - 1. + uProj.zw) / uProj.xy, -1.); }

vec3 catmull(vec2 uv) {
  vec2 p = uv * uOut.xy - .5, c = floor(p), f = p - c; c += .5;
  vec2 w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f), w12 = w1 + w2, o = w2 / w12;
  vec2 a = (c - 1.) * uOut.zw, b = (c + o) * uOut.zw, d = (c + 2.) * uOut.zw;
  vec4 s = vec4(textureLod(tHist, vec2(b.x, a.y), 0.).rgb, 1.) * (w12.x * w0.y) + vec4(textureLod(tHist, vec2(a.x, b.y), 0.).rgb, 1.) * (w0.x * w12.y) + vec4(textureLod(tHist, b, 0.).rgb, 1.) * (w12.x * w12.y)
    + vec4(textureLod(tHist, vec2(d.x, b.y), 0.).rgb, 1.) * (w3.x * w12.y) + vec4(textureLod(tHist, vec2(b.x, d.y), 0.).rgb, 1.) * (w12.x * w3.y);
  return max(s.rgb / s.a, vec3(0.));
}

// Where a point seen at uv, z metres away, stood in the last picture. zw: its distance then.
vec2 before(vec2 uv, float z, out float zw) { vec3 P = ray(uv) * z; vec4 c = uPrev * vec4(z > 9e4 ? P : P + uShift, z > 9e4 ? 0. : 1.); zw = c.w; return c.w > 0. ? c.xy / c.w * .5 + .5 : vec2(9.); }
bool inside(vec2 u) { return all(greaterThanEqual(u, vec2(0.))) && all(lessThanEqual(u, vec2(1.))); }

void main() {
  vec2 at = vUv * uIn.xy; ivec2 k = ivec2(floor(at + uJit)), top = ivec2(uIn.xy) - 1; float ratio = uOut.x * uIn.z;
  // The present: nine samples around this pixel, the nearer the more they count.
  vec3 m1 = vec3(0.), m2 = vec3(0.), lo = vec3(1e9), hi = vec3(-1e9), sum = vec3(0.), soft = vec3(0.); float ws = 0., wt = 0., conf = 0., go = 0., dn = 1e9, zc = 1e9, best = 1e9, limb = 0.; vec2 un = vUv, uc = vUv;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    ivec2 q = clamp(k + ivec2(x, y), ivec2(0), top); vec4 c4 = texelFetch(tColor, q, 0); vec3 c = toY(squash(max(c4.rgb, vec3(0.)))); go = max(go, c4.a); float z = dist(texelFetch(tDepth, q, 0).r);
    vec2 d = vec2(q) + .5 - uJit - at; float r = dot(d, d) * ratio * ratio, w = exp(-uTa.x * r) + 1e-4;
    sum += c * w; ws += w; { float g = exp(-uTb.y * r / (ratio * ratio)); soft += c * g; wt += g; } conf = max(conf, exp(-uTa.y * r)); m1 += c; m2 += c * c; lo = min(lo, c); hi = max(hi, c);
    if (z < dn) { dn = z; limb = c4.a; un = (vec2(q) + .5 - uJit) * uIn.zw; }
    if (r < best) { best = r; zc = z; uc = (vec2(q) + .5 - uJit) * uIn.zw; }
  }
  vec3 now = sum / ws; soft /= wt; m1 /= 9.; m2 = sqrt(max(m2 / 9. - m1 * m1, vec3(0.)));
  // Open sky has no edges to gather. While it changes, every pixel takes the smooth present with the same weight: otherwise neighbours show it at different ages, as a fine screen.
  if (uGlide > .5 && dn > 9e4) { now = soft; conf = 1.; }
  // Where was it? The nearest thing around decides, so that an edge moves with what is in front.
  bool mine = motionIn(limb); go = min(go, 1.);      // a person says exactly where each point of the body was
  float zw; vec2 mv = un - before(un, dn, zw), uv = vUv - mv; if (mine) { mv = un - before(un, dn, zw) - motionOf(limb); uv = vUv - mv; } float zt = dn;
  vec3 h = inside(uv) ? catmull(uv) : vec3(0.); if (uGain != 1.) h = squash(unsquash(h) * uGain); h = toY(h);
  // Behind a railing or a branch both things may be right: what is in front, or what is seen past it. Take the one that looks like the present.
  if (!mine && dn < zc * .92 && uKeep > 0.) {
    float z2; vec2 m2v = uc - before(uc, zc, z2), u2 = vUv - m2v;
    if (inside(u2) && length((m2v - mv) * uOut.xy) > .25) { vec3 g = catmull(u2); if (uGain != 1.) g = squash(unsquash(g) * uGain); g = toY(g); if (!inside(uv) || dot(abs(g - now), vec3(1., .7, .7)) * 1.15 < dot(abs(h - now), vec3(1., .7, .7))) { h = g; uv = u2; mv = m2v; zw = z2; zt = zc; } }
  }
  float px = length(mv * uOut.xy), still = 1. - smoothstep(.02, .6, px);
  // What moves by itself (leaves, people) says so, here or in the last few frames: its past is somewhere else.
  float gone = inside(uv) ? textureLod(tDist, uv, 0.).g : 0.; oDist = vec4(min(zc, 6e4), mine ? 2. : max(go, min(gone, 1.) - .2), 0., 1.); go = mine ? .3 : max(go, min(gone, 1.)); still *= 1. - go;
  if (uKeep <= 0. || !inside(uv)) { oColor = vec4(fromY(soft), conf); return; }
  // Was it hidden then? Only if everything around that spot was clearly nearer.
  float far = 0.; vec2 e = uOut.zw * 1.2;
  vec4 f4 = vec4(textureLod(tDist, uv + vec2(e.x, e.y), 0.).r, textureLod(tDist, uv + vec2(-e.x, e.y), 0.).r, textureLod(tDist, uv + vec2(e.x, -e.y), 0.).r, textureLod(tDist, uv - e, 0.).r); float f0 = textureLod(tDist, uv, 0.).r, close = min(min(min(f4.x, f4.y), min(f4.z, f4.w)), f0); far = max(max(max(f4.x, f4.y), max(f4.z, f4.w)), f0);
  float hidden = zt > 9e4 ? step(far, 5e4) : smoothstep(.03, .08, (zw - far) / zw);
  // Sky where a moment ago the edge of something stood: that edge must not stay behind as a line. A thing in front that is still here keeps its memory, since the nearest around decides.
  // While one walks straight on, the sky itself does not move: how far the eye went decides, not how far the sky did. At rest nothing is taken away, or branches would flicker.
  float edge = zt > 9e4 && close < 5e4 ? smoothstep(.002, .01, length(uShift)) : 0.;
  float W = textureLod(tHist, uv, 0.).a;
  // Has the place changed? Compare a patch then with a patch now: a wire that the samples keep missing changes one pixel, a passing person changes the patch.
  vec2 g = uOut.xy * uIn.zw * uOut.zw; vec3 h0 = textureLod(tHist, uv + g * vec2(.75, .25), 0.).rgb, h1 = textureLod(tHist, uv + g * vec2(-.25, .75), 0.).rgb, h2 = textureLod(tHist, uv + g * vec2(-.75, -.25), 0.).rgb, h3 = textureLod(tHist, uv + g * vec2(.25, -.75), 0.).rgb;
  vec3 hm = toY((h0 + h1 + h2 + h3) * .25), df = abs(hm - m1); vec4 hl = vec4(lum(h0), lum(h1), lum(h2), lum(h3));
  float hs = max(max(hl.x, hl.y), max(hl.z, hl.w)) - min(min(hl.x, hl.y), min(hl.z, hl.w)); hs = max(hs, abs(h.x - hm.x));
  float change = smoothstep(.6, 1.7, max(df.x, max(df.y, df.z) * 1.5) / (max(m2.x, .7 * hs) + .02 * m1.x + .0008));
  // The past may not stray further from the present than its own spread allows.
  vec3 s = m2 * mix(uTa.z, 1.6, still) + .0005, a = max(m1 - s, lo - m2 * .25), b = min(m1 + s, hi + m2 * .25), v = h - m1, u = abs(v) / max(mix(m1 - a, b - m1, step(0., v)), 1e-5);
  float over = max(u.x, max(u.y, u.z)); vec3 hc = over > 1. ? m1 + v / over : h;
  bool open_ = uGlide > .5 && dn > 9e4;
  if (!open_) h = mix(h, hc, clamp(mix(mix(uTa.w, 1., go), 0., still) + change + edge, 0., 1.));
  W *= 1. - hidden; W *= mix(1., .3, max(change, edge)); W = min(W, mix(uTb.x, uKeep, still)); if (go > .2) W = min(W, mine ? 9. : 3.5);
  if (open_) W = 5. * (1. - hidden);
  now = mix(soft, now, smoothstep(.5, 4., W));      // little past to lean on: one frame alone is a staircase, so take it wider
  float al = conf / (W + conf); vec3 o = mix(h, now, clamp(al, 0., 1.));
  oColor = vec4(max(fromY(o), vec3(0.)), W + conf);
}`,dx=`
uniform sampler2D tHist, tDist; uniform vec2 uCrisp; uniform float uReach; ${lx}
vec3 sharpened() {
  ivec2 p = ivec2(gl_FragCoord.xy), t = textureSize(tHist, 0) - 1;
  // The softness left is as wide as a pixel of the scene, so the neighbours to compare with stand that far away.
  vec4 ew = texelFetch(tHist, p, 0); vec2 one = uReach / vec2(t + 1), at = gl_FragCoord.xy / vec2(t + 1); vec3 e = ew.rgb, b = textureLod(tHist, at + vec2(0., one.y), 0.).rgb, d = textureLod(tHist, at - vec2(one.x, 0.), 0.).rgb, f = textureLod(tHist, at + vec2(one.x, 0.), 0.).rgb, h = textureLod(tHist, at - vec2(0., one.y), 0.).rgb;
  // Few frames gathered here (the walking student, a leaf, what just came out from behind): smooth along the edge instead.
  float few = 1. - smoothstep(3., 7., ew.a);
  // The outline of a person (2 in the second channel) against what is behind: the eye rests on it, so it is always smoothed.
  vec2 z0 = texelFetch(tDist, p, 0).rg;
  if (z0.g > 1.5) { vec4 z4 = vec4(texelFetch(tDist, clamp(p + ivec2(1, 0), ivec2(0), t), 0).r, texelFetch(tDist, clamp(p - ivec2(1, 0), ivec2(0), t), 0).r, texelFetch(tDist, clamp(p + ivec2(0, 1), ivec2(0), t), 0).r, texelFetch(tDist, clamp(p - ivec2(0, 1), ivec2(0), t), 0).r); if (max(max(z4.x, z4.y), max(z4.z, z4.w)) > 1.1 * min(min(z4.x, z4.y), min(z4.z, z4.w))) few = 1.; }
  if (few > 0.) {
    // Leaves are small: with a step as wide as the scene's pixels a crown smeared into strokes at scooter speed. For them one pixel of the picture, as it was.
    vec2 px = (z0.g > .02 && z0.g < 1.5 ? min(uReach, 1.) : uReach) / vec2(t + 1), q = gl_FragCoord.xy / vec2(t + 1); float le = lum(e)     /* a stair step is as tall as a pixel of the scene */, n0 = lum(textureLod(tHist, q + px * vec2(-1., -1.), 0.).rgb), n1 = lum(textureLod(tHist, q + px * vec2(1., -1.), 0.).rgb), n2 = lum(textureLod(tHist, q + px * vec2(-1., 1.), 0.).rgb), n3 = lum(textureLod(tHist, q + px, 0.).rgb);
    float mn = min(le, min(min(n0, n1), min(n2, n3))), mx = max(le, max(max(n0, n1), max(n2, n3)));
    if (mx - mn > .12 * mx) {
      vec2 dir = vec2(n2 + n3 - n0 - n1, n0 + n2 - n1 - n3); dir = clamp(dir / (min(abs(dir.x), abs(dir.y)) + (n0 + n1 + n2 + n3) * .03 + 1e-5), -6., 6.) * px;
      vec3 A = .5 * (textureLod(tHist, q - dir / 6., 0.).rgb + textureLod(tHist, q + dir / 6., 0.).rgb), B = A * .5 + .25 * (textureLod(tHist, q - dir * .5, 0.).rgb + textureLod(tHist, q + dir * .5, 0.).rgb); float lb = lum(B);
      e = mix(e, lb < mn || lb > mx ? A : B, few);
    }
  }
  vec3 lo = min(min(b, d), min(f, h)), hi = max(max(b, d), max(f, h)), l3 = min(lo, e) / (4. * hi + 1e-4), h3 = (1. - max(hi, e)) / (4. * lo - 4. - 1e-4), k = max(-l3, h3);
  float w = max(-.1875, min(max(k.r, max(k.g, k.b)), 0.)) * mix(uCrisp.y, uCrisp.x, smoothstep(10., 18., ew.a)) * (1. - .9 * few);
  // Strong edges are sharp enough by themselves, and near leaves (they say how lively they are in the second channel) would look etched.
  { float a = lum(lo), z = lum(hi); w *= mix(1., .45, smoothstep(.3, .8, (z - a) / (z + a + 1e-4))) * (z0.g > .02 && z0.g < 1.5 ? .6 : 1.); }
  vec3 c = max((w * (b + d + f + h) + e) / (4. * w + 1.), vec3(0.)); float l = lum(c); return unsquash(l > .9995 ? c * (.9995 / l) : c);   /* by brightness, never channel by channel: a warm lamp has red above 1 */
}`,fx=class{reversed;mode;scale=1;version=0;keep=20;tune=[...sx];crisp={value:new ft};reach={value:1};get gathered(){return this.hist[this.side]}w=4;h=4;jitter=new ft;W=4;H=4;n=0;fresh=!0;exposure=1;level=1;hist=[];out=b(4,4);side=0;gather;sharpen;p=new N;prevVP=new sn;prevPos=new I;rot=new tt;prevRot=new tt;saved=new N;on=!1;constructor(e,t){this.reversed=e,this.mode=t??(new URLSearchParams(location.search).get(`aa`)||`temporal`);let n=new URLSearchParams(location.search).get(`aascale`);n&&(this.scale=+n);let r={glslVersion:et,vertexShader:`out vec2 vUv; void main(){ vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }`};this.gather=new C(`aa-gather`,ux,{tColor:{value:null},tDepth:{value:null},tHist:{value:null},tDist:{value:null},uIn:{value:new N},uOut:{value:new N},uJit:{value:this.jitter},uProj:{value:new N},uDepthK:{value:new N},uRot:{value:new at},uPrev:{value:new sn},uShift:{value:new I},uKeep:{value:0},uGlide:{value:0},uGain:{value:1},uTa:{value:new N},uTb:{value:new N}},r),this.sharpen=new C(`aa-sharpen`,`precision highp float; in vec2 vUv; out vec4 o;
`+dx+`
void main() { o = vec4(sharpened(), 1.); }`,{tHist:{value:null},tDist:{value:null},uCrisp:this.crisp,uReach:this.reach},r)}get samples(){return this.mode===`msaa`?4:0}setSize(e,t){if(this.w=this.mode===`temporal`?Math.max(1,Math.round(e*this.scale)):e,this.h=this.mode===`temporal`?Math.max(1,Math.round(t*this.scale)):t,e!==this.W||t!==this.H||!this.hist.length){this.W=e,this.H=t;for(let e of this.hist)e.dispose();if(this.hist=[],this.mode===`temporal`){for(let n=0;n<2;n++){let n=b(e,t,{count:2}),r=n.textures[1];r.format=gt,r.type=A,r.minFilter=r.magFilter=T,this.hist.push(n)}this.out.setSize(e,t)}this.fresh=!0}return{w:this.w,h:this.h,samples:this.samples}}setScale(e){e=Math.min(1,Math.max(.4,e)),Math.abs(e-this.scale)>.001&&(this.scale=e,this.version++)}setMode(e){e!==this.mode&&(this.mode=e,this.hist.forEach(e=>e.dispose()),this.hist=[],this.version++,this.fresh=!0)}reset(){this.fresh=!0}begin(e){if(this.mode!==`temporal`)return;let t=e.projectionMatrix.elements,n=Math.max(8,Math.ceil(8/(this.scale*this.scale))),r=this.n++%n+1;this.saved.set(t[8],t[9],0,0),this.jitter.set(cx(r,2)-.5,cx(r,3)-.5),t[8]-=2*this.jitter.x/this.w,t[9]-=2*this.jitter.y/this.h,e.projectionMatrixInverse.copy(e.projectionMatrix).invert(),this.on=!0}end(e){if(!this.on)return;let t=e.projectionMatrix.elements;t[8]=this.saved.x,t[9]=this.saved.y,e.projectionMatrixInverse.copy(e.projectionMatrix).invert(),this.on=!1}resolve(e,t,n=!0){if(this.mode!==`temporal`)return t.color;this.end(t.camera);let r=this.gather.u,i=t.camera,a=i.projectionMatrix.elements,o=i.matrixWorld,s=new I().setFromMatrixPosition(o),c=this.hist[this.side],l=this.hist[this.side^=1],u=t.exposure??1;this.rot.setFromRotationMatrix(o),(s.distanceTo(this.prevPos)>15||this.rot.angleTo(this.prevRot)>.45)&&(this.fresh=!0),r.tColor.value=t.color.texture,r.tDepth.value=t.depth,r.tHist.value=c.textures[0],r.tDist.value=c.textures[1];let d=t.color.width,f=t.color.height;r.uIn.value.set(d,f,1/d,1/f),r.uOut.value.set(this.W,this.H,1/this.W,1/this.H),r.uProj.value.set(a[0],a[5],a[8],a[9]),this.reversed?r.uDepthK.value.set(a[10],a[14],1,i.far):r.uDepthK.value.set((a[10]-1)*.5,a[14]*.5,0,i.far),r.uRot.value.setFromMatrix4(o),r.uShift.value.copy(s).sub(this.prevPos),r.uPrev.value.copy(this.prevVP);let p=t.level??1,m=Math.abs(Math.log2(u/this.exposure));r.uGlide.value=+!!t.glide,r.uKeep.value=this.fresh?0:Math.min(t.glide?6:1e3,Math.max(3,this.keep/(1+70*m))),r.uGain.value=this.fresh?1:p/this.level;let h=this.tune;r.uTa.value.set(h[0],h[1],h[2],h[3]),r.uTb.value.set(h[4],h[7],0,0),this.gather.render(e,l),this.sharpen.u.tHist.value=l.textures[0],this.sharpen.u.tDist.value=l.textures[1];{let e=Math.min(1,(1-this.scale)*2.2);this.reach.value=Math.max(1,Math.min(2,(this.tune[8]??.85)/this.scale)),this.crisp.value.set(this.tune[5]+.4*e,this.tune[6])}n&&this.sharpen.render(e,this.out);let g=i.matrixWorldInverse.clone();return g.elements[12]=g.elements[13]=g.elements[14]=0,this.prevVP.multiplyMatrices(i.projectionMatrix,g),this.prevPos.copy(s),this.prevRot.copy(this.rot),this.exposure=u,this.level=t.level??1,this.fresh=!1,this.out}dispose(){this.hist.forEach(e=>e.dispose()),this.out.dispose()}},px=`
uniform vec3 uWhite;
uniform sampler2D tLocal; uniform float uLift;
/** Lifts what lies in broad shade, as eyes and phones do. Read from a wide mean that leaves the sky out, so nothing glows along the skyline. */
// The mean's second channel says how much of the surroundings it speaks for. On snow or against the sky that can be one dark figure or a roof alone, and what is
// bright beside it is not in its shade: lifting that drew a pale halo round the student. Dark places keep their lift whole.
// steady.ts reckons with the same rule: change both together.
float localGain(vec2 uv, vec3 c) { vec2 l = texture(tLocal, uv).rg; float own = log2(max(dot(c, vec3(.2126, .7152, .0722)), 1e-4)) - l.r;
  return exp2(clamp((-2.45 - l.r) * uLift, 0., .9) * mix(1., smoothstep(.4, .9, l.g), smoothstep(1., 2.2, own))); }
const mat3 F_2020 = mat3(vec3(.6274, .0691, .0164), vec3(.3293, .9195, .0880), vec3(.0433, .0113, .8956));
const mat3 F_709 = mat3(vec3(1.6605, -.1246, -.0182), vec3(-.5876, 1.1329, -.1006), vec3(-.0728, -.0083, 1.1187));
// A little of each colour spills into the others before the curve and most of it is taken back after: bright saturated light pales towards white instead of clipping.
const mat3 F_IN = mat3(vec3(.856627153315983, .137318972929847, .11189821299995), vec3(.0951212405381588, .761241990602591, .0767994186031903), vec3(.0482516061458583, .101439036467562, .811302368396859));
const mat3 F_OUT = mat3(vec3(1.1271005818144368, -.1413297634984383, -.14132976349843826), vec3(-.11060664309660323, 1.157823702216272, -.11060664309660294), vec3(-.016493938717834573, -.016493938717834257, 1.2519364065950405));
// The curve of a camera's own JPEGs, fitted to daylight photographs of the quad: 0.18 stays 0.18, about 1.4 times the contrast of the scene around it,
// white is near at three and a half stops above, black fades out over six below. Encoded values, input in stops from grey.
vec3 filmTone(vec3 c) {
  vec3 t = log2(max(c, vec3(1e-7)) / .18) * .192, up = max(t, vec3(0.)), dn = max(-t, vec3(0.));
  return .4587 + up / pow(1. + pow(up / .5413, vec3(2.5)), vec3(.4)) - dn / pow(1. + pow(dn / .4587, vec3(1.65)), vec3(.60606));
}
vec3 filmCurve(vec3 c) {
  c = max(c, vec3(0.));
  // Cameras know a few colours by heart. The blue of the sky is one: they give it about half as much colour again.
  float blue = smoothstep(.12, .62, (c.b - max(c.r, c.g)) / max(c.b, 1e-6)), l = dot(c, vec3(.2126, .7152, .0722)); c = max(l + (c - l) * (1. + .5 * blue), c * .2);
  c = filmTone(F_IN * (F_2020 * c)); l = dot(c, vec3(.2126, .7152, .0722)); c = l + (c - l) * 1.05;
  return clamp(F_709 * pow(max(F_OUT * c, vec3(0.)), vec3(2.2)), 0., 1.);
}
float filmHash(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
vec3 film(vec3 c, vec2 uv, vec2 size, float t) {
  vec2 q = (uv - .5) * vec2(size.x / size.y, 1.); c *= mix(1., .84, smoothstep(.35, 1.15, length(q)));
  c = filmCurve(c * uWhite);
  c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c));
  float n = filmHash(vec3(gl_FragCoord.xy, floor(t * 24.))) + filmHash(vec3(gl_FragCoord.yx + 17., floor(t * 24.) + 3.)) - 1.;
  float l = dot(c, vec3(.3, .6, .1)); c += n * (.004 + .012 * l * (1. - l) * 4. * .6);
  return c;
}
`,mx=`
uniform sampler2D tBasin; uniform vec4 uBasin;     // smoothed ground height; xz origin, 1 / size
uniform vec4 uMist;                                // extinction per metre, height over which it thins out, height above the smoothed ground where that begins, patchiness
uniform vec3 uMistMove; uniform highp sampler3D tShape;
float mistAt(vec3 p) {
  vec2 b = texture(tBasin, (p.xz - uBasin.xy) * uBasin.zw).rg;           // r: broad mean of the ground, g: how deep this place lies below it
  float h = p.y - b.r - uMist.z, d = exp(-max(h, 0.) / uMist.y) * (1. + .9 * smoothstep(2., 18., b.g)); if (d < .01) return 0.;
  vec3 q = p - uMistMove; float n = texture(tShape, q * vec3(1., 2.2, 1.) / 640.).r * .62 + texture(tShape, q.zxy * vec3(1.6, 1., 1.) / 171. + .4).r * .38;
  return d * mix(1., smoothstep(.34, .72, n) * 1.7, uMist.w * smoothstep(-10., 8., h));
}
`,hx=class{r;cam;get texture(){return this.hist[0].texture}depth;amount=0;uniforms;hist;raw;down;march;blend;frame=0;age=0;move=new I;constructor(e,t,n){this.r=e,this.cam=t;let r={magFilter:ct,minFilter:ct};this.hist=[b(4,4,r),b(4,4,r)],this.raw=b(4,4,r),this.depth=b(4,4,{format:ce,type:E,minFilter:T,magFilter:T}),this.uniforms={tBasin:{value:null},uBasin:{value:new N},uMist:{value:new N(0,10,2,.8)},uMistMove:{value:this.move},tShape:{value:null}},this.down=new C(`mist-depth`,`${S} uniform highp sampler2D tDepth; void main(){ ivec2 p = ivec2(gl_FragCoord.xy) * 4, s = textureSize(tDepth, 0) - 1; float a = -1., b = 1e9;
      for (int i = 0; i < 4; i++) { float d = viewDist(texelFetch(tDepth, min(p + ivec2(1 + (i & 1) * 2, 1 + (i >> 1) * 2), s), 0).r); a = max(a, d); b = min(b, d); }
      ivec2 c = ivec2(gl_FragCoord.xy); gl_FragColor = vec4(((c.x + c.y) & 1) == 0 ? a : b); }`,{tDepth:{value:n},...t.u}),this.blend=new C(`mist-blend`,`${S} varying vec2 vUv; uniform sampler2D tRaw, tHist; uniform highp sampler2D tZ; uniform mat4 uPrevViewProj; uniform float uKeep;
      void main(){ ivec2 c = ivec2(gl_FragCoord.xy), top = textureSize(tRaw, 0) - 1; vec4 m = vec4(0.), lo = vec4(1e9), hi = vec4(-1e9), v = texelFetch(tRaw, c, 0);
        for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec4 q = texelFetch(tRaw, clamp(c + ivec2(x, y), ivec2(0), top), 0); lo = min(lo, q); hi = max(hi, q); }
        float z = min(texelFetch(tZ, c, 0).r * .5, 160.); vec3 w = uCamPos + worldRay(vUv) * z; vec4 p = uPrevViewProj * vec4(w, 1.); vec2 u = p.xy / p.w * .5 + .5;
        float k = uKeep * step(abs(u.x - .5), .5) * step(abs(u.y - .5), .5); vec4 h = texture(tHist, u), pad = (hi - lo) * .35 + .002; h = clamp(h, lo - pad, hi + pad); gl_FragColor = mix(v, h, k); }`,{tRaw:{value:this.raw.texture},tHist:{value:null},tZ:{value:this.depth.texture},uKeep:{value:.9},...t.u})}setTerrain(e){let t=3400,n=new Float32Array(65536),r=t/256,i=-1700,a=-1700;for(let t=0;t<256;t++)for(let o=0;o<256;o++)n[t*256+o]=e.height(i+(o+.5)*r,a+(t+.5)*r);let o=(e,t)=>{let n=new Float32Array(e.length),r=new Float32Array(e.length),i=e=>Math.min(Math.max(e,0),255);for(let r=0;r<256;r++){let a=0;for(let n=-t;n<=t;n++)a+=e[r*256+i(n)];for(let o=0;o<256;o++)n[r*256+o]=a/(2*t+1),a+=e[r*256+i(o+t+1)]-e[r*256+i(o-t)]}for(let e=0;e<256;e++){let a=0;for(let r=-t;r<=t;r++)a+=n[i(r)*256+e];for(let o=0;o<256;o++)r[o*256+e]=a/(2*t+1),a+=n[i(o+t+1)*256+e]-n[i(o-t)*256+e]}return r},s=o(o(n,1),1),c=o(o(n,5),5),l=new Uint16Array(262144),u=le.toHalfFloat;for(let e=0;e<65536;e++)l[e*4]=u(Math.min(s[e]+2,c[e])),l[e*4+1]=u(Math.max(c[e]-s[e],0)),l[e*4+3]=u(1);let d=new te(l,256,256,pe,A);d.minFilter=d.magFilter=ct,d.needsUpdate=!0,this.uniforms.tBasin.value=d,this.uniforms.uBasin.value.set(i,a,1/t,1/t)}get ready(){return!!this.uniforms.tBasin.value}setSize(e,t){let n=Math.ceil(e/4),r=Math.ceil(t/4);for(let e of[...this.hist,this.raw,this.depth])e.setSize(n,r);this.age=0}reset(){this.age=0}render(e,t,n,r){this.amount<=.002||!this.ready||(this.march??=new C(`mist`,`#include <common>
${S}
${i0}
${t?y:`float faSunShadowFast(vec3 p) { return 1.; }`}
${mx}
      varying vec2 vUv; uniform highp sampler2D tZ; uniform float uFrame, uPreMist;
      void main(){ float z = texelFetch(tZ, ivec2(gl_FragCoord.xy), 0).r; vec3 ray = worldRay(vUv); float l = length(ray), far = min(z * l, 2600.); vec3 d = ray / l;
        float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy + uFrame * 5.588238, vec2(.06711056, .00583715))));
        const int N = 22; const float A = 6.; float k = log(far / A + 1.) / float(N), t0 = 0., T = 1.; vec3 s = vec3(0.);
        float mu = dot(d, uKeyDir), ph = .62 * airHG(mu, .82) + .3 * airHG(mu, .4) + .08 * airHG(mu, -.25);
        for (int i = 0; i < N; i++) { float t1 = A * (exp(k * float(i + 1)) - 1.), ds = t1 - t0, t = t0 + ds * j; t0 = t1; vec3 p = uCamPos + d * t; float m = mistAt(p); if (m <= 0.) continue;
          float e = m * uMist.x, sh = faSunShadowFast(p), a = exp(-e * ds); 
          s += T * (1. - a) * (uHazeSun * (ph * sh + .035 * mix(.35, 1., sh)) + uHazeAmb * mix(.75, 1.15, sh)); T *= a; if (T < .01) break; }
        gl_FragColor = vec4(s, T); }`,{tZ:{value:this.depth.texture},uFrame:{value:0},...this.cam.u,...e,...this.uniforms,...t??{}}),this.move.x+=r.x*n*1.1,this.move.z+=r.z*n*1.1,this.move.y+=n*.12,this.march.u.uFrame.value=this.frame=(this.frame+1)%64,this.down.render(this.r,this.depth),this.march.render(this.r,this.raw),this.blend.u.tHist.value=this.hist[0].texture,this.blend.u.uKeep.value=this.age===0?0:Math.min(this.age/(this.age+1),.93),this.age++,this.blend.render(this.r,this.hist[1]),this.hist.reverse())}},gx=`
uniform sampler2D tMist; uniform highp sampler2D tMistZ; uniform float uMistOn;
vec4 mistOver(vec2 uv, float z) {
  if (uMistOn < .5) return vec4(0., 0., 0., 1.);
  vec2 n = vec2(textureSize(tMist, 0)), p = uv * n - .5, f = fract(p); ivec2 i = ivec2(floor(p)), top = ivec2(n) - 1; vec4 s = vec4(0.); float w = 0.;
  for (int k = 0; k < 4; k++) { ivec2 o = ivec2(k & 1, k >> 1), q = clamp(i + o, ivec2(0), top); float b = (o.x == 0 ? 1. - f.x : f.x) * (o.y == 0 ? 1. - f.y : f.y), y = texelFetch(tMistZ, q, 0).r;
    float c = (b + .02) / (.02 + abs(log(max(y, .1)) - log(max(z, .1)))); s += texelFetch(tMist, q, 0) * c; w += c; }
  return s / w;
}
`,_x=class{r;n;levels=[];ups=[];first;down;up;mean;wide;local=[b(4,4,{format:gt}),b(4,4,{format:gt})];constructor(e,t=6){this.r=e,this.n=t;for(let e=0;e<t;e++)this.levels.push(b(4,4,e===4?{}:x)),e<t-1&&this.ups.push(b(4,4,x));let n=e=>`varying vec2 vUv; uniform sampler2D tIn; uniform vec2 uPx; uniform float uGain, uPacked;
      vec3 S(float x, float y) { vec3 c = texture(tIn, vUv + vec2(x, y) * uPx).rgb; ${e?`if (uPacked > .5) c = 4. * c / max(1. - dot(c, vec3(.25, .5, .25)), 5e-4);`:``} return min(c * uGain, vec3(900.)); } float W(vec3 c) { return ${e?`1. / (1. + max(c.r, max(c.g, c.b)))`:`1.`}; }
      void main(){ vec3 a = S(-2., 2.), b = S(0., 2.), c = S(2., 2.), d = S(-2., 0.), e = S(0., 0.), f = S(2., 0.), g = S(-2., -2.), h = S(0., -2.), i = S(2., -2.), j = S(-1., 1.), k = S(1., 1.), l = S(-1., -1.), m = S(1., -1.);
        vec3 A = (j + k + l + m) * .25, B = (a + b + d + e) * .25, C = (b + c + e + f) * .25, D = (d + e + g + h) * .25, E = (e + f + h + i) * .25;
        vec4 s = vec4(A, 1.) * .5 * W(A) + (vec4(B, 1.) * W(B) + vec4(C, 1.) * W(C) + vec4(D, 1.) * W(D) + vec4(E, 1.) * W(E)) * .125; gl_FragColor = vec4(s.rgb / s.a, 1.); }`,r=()=>({tIn:{value:null},uPx:{value:new ft},uGain:{value:1},uPacked:{value:0}});this.first=new C(`bloom-first`,n(!0),r()),this.down=new C(`bloom-down`,n(!1),r()),this.up=new C(`bloom-up`,`varying vec2 vUv; uniform sampler2D tIn, tSame; uniform vec2 uPx; uniform float uMix;
      vec3 S(float x, float y) { return texture(tIn, vUv + vec2(x, y) * uPx).rgb; }
      void main(){ vec3 s = (S(-1., 1.) + S(1., 1.) + S(-1., -1.) + S(1., -1.) + 2. * (S(0., 1.) + S(0., -1.) + S(-1., 0.) + S(1., 0.)) + 4. * S(0., 0.)) / 16.; gl_FragColor = vec4(mix(texture(tSame, vUv).rgb, s, uMix), 1.); }`,{tIn:{value:null},tSame:{value:null},uPx:{value:new ft},uMix:{value:.6}}),this.mean=new C(`around`,`varying vec2 vUv; uniform sampler2D tIn; void main(){ float l = dot(textureLod(tIn, vUv, 0.).rgb, vec3(.2126, .7152, .0722)), w = 1. / (1. + pow(l / .34, 5.)) + 1e-3; gl_FragColor = vec4(log2(max(l, 1e-4)) * w, w, 0., 1.); }`,{tIn:{value:null}}),this.wide=new C(`around-wide`,`varying vec2 vUv; uniform sampler2D tIn; uniform vec2 uStep; uniform float uLast; void main(){ vec2 s = vec2(0.); float t = 0.; for (int i = -6; i < 7; i++) { float x = float(i), g = exp(-x * x / 14.); s += texture(tIn, vUv + uStep * x * 1.5).rg * g; t += g; } s /= t; gl_FragColor = uLast > .5 ? vec4(s.r / s.g, s.g, 0., 1.) : vec4(s, 0., 1.); }`,{tIn:{value:null},uStep:{value:new ft},uLast:{value:0}})}get texture(){return this.ups[0].texture}get around(){return this.local[0].texture}get fine(){return this.levels[Math.min(1,this.n-1)]}get small(){return this.levels[Math.min(4,this.n-1)]}setSize(e,t){for(let n=0;n<this.n;n++){let r=n?2:4;if(e=Math.max(2,Math.round(e/r)),t=Math.max(2,Math.round(t/r)),this.levels[n].setSize(e,t),this.ups[n]?.setSize(e,t),n===2)for(let n of this.local)n.setSize(e,t)}}render(e,t,n=!1){let r=e;this.first.u.uPacked.value=+!!n,this.levels.forEach((e,n)=>{let i=n?this.down:this.first;i.u.tIn.value=r.texture,i.u.uPx.value.set((n?1:2)/r.width,(n?1:2)/r.height),i.u.uGain.value=n?1:t,i.render(this.r,e),r=e});let i=this.local[0],a=this.local[1],o=this.wide.u;this.mean.u.tIn.value=this.levels[2].texture,this.mean.render(this.r,i),o.tIn.value=i.texture,o.uStep.value.set(1/i.width,0),o.uLast.value=0,this.wide.render(this.r,a),o.tIn.value=a.texture,o.uStep.value.set(0,1/i.height),o.uLast.value=1,this.wide.render(this.r,i);for(let e=this.n-2;e>=0;e--)this.up.u.tIn.value=r.texture,this.up.u.uPx.value.set(1/r.width,1/r.height),this.up.u.tSame.value=this.levels[e].texture,this.up.u.uMix.value=.62,this.up.render(this.r,this.ups[e]),r=this.ups[e]}},e5=28,t5=18,n5=class{r;a=b(1,1,{type:E});b=b(1,1,{type:E});idle=9;on=!1;clean=!1;at=b(e5,t5,{type:E,format:ce,minFilter:T,magFilter:T});curve=b(64,1,{type:E,format:ce,minFilter:T,magFilter:T});places;means;pass;constructor(e){this.r=e,this.places=new C(`steady-places`,`varying vec2 vUv; uniform sampler2D tSmall, tLocal; uniform float uLift, uExp; uniform vec3 uWhite;
      void main(){ vec3 q = textureLod(tSmall, vUv, 0.).rgb; vec2 l = textureLod(tLocal, vUv, 0.).rg; float own = log2(max(dot(q, vec3(.2126, .7152, .0722)), 1e-4)) - l.r, x = dot(q * uWhite, vec3(.2126, .7152, .0722)) * uExp * exp2(clamp((-2.45 - l.r) * uLift, 0., .9) * mix(1., smoothstep(.4, .9, l.g), smoothstep(1., 2.2, own)));
        gl_FragColor = vec4(log2(max(x, 1e-7) / .18), 0., 0., 1.); }`,{tSmall:{value:null},tLocal:{value:null},uLift:{value:0},uWhite:{value:new I(1,1,1)},uExp:{value:1}}),this.means=new C(`steady-means`,`uniform highp sampler2D tAt;
      void main(){ float c = -7. + 14. * floor(gl_FragCoord.x) / 63., m = 0.; for (int j = 0; j < ${t5}; j++) for (int i = 0; i < ${e5}; i++) { float t = (texelFetch(tAt, ivec2(i, j), 0).r + c) * .192, u = max(t, 0.), d = max(-t, 0.); m += .4587 + u / pow(1. + pow(u / .5413, 2.5), .4) - d / pow(1. + pow(d / .4587, 1.65), .60606); } gl_FragColor = vec4(m / 504., 0., 0., 1.); }`,{tAt:{value:this.at.texture}}),this.pass=new C(`steady`,`uniform highp sampler2D tOld, tCurve; uniform float uHold, uEase; float at(int i) { return texelFetch(tCurve, ivec2(i, 0), 0).r; }
      void main(){ vec4 o = texelFetch(tOld, ivec2(0), 0); float c = o.g * uEase;
        if (uHold > .5) { int lo = 0, hi = 63; for (int k = 0; k < 6; k++) { if (hi - lo < 2) break; int m = (lo + hi) / 2; if (at(m) < o.r) lo = m; else hi = m; } float p = at(lo), q = at(hi); gl_FragColor = vec4(o.r, -7. + 14. * (float(lo) + clamp((o.r - p) / max(q - p, 1e-6), 0., 1.)) / 63., 0., 1.); return; }
        float x = clamp((c + 7.) / 14. * 63., 0., 63. - .001); int i = int(x); gl_FragColor = vec4(mix(at(i), at(i + 1), fract(x)), c, 0., 1.); }`,{tOld:{value:null},tCurve:{value:this.curve.texture},uHold:{value:0},uEase:{value:0}})}get texture(){return this.a.texture}update(e,t,n,r,i,a,o,s,c){if(!a&&this.idle>3){if(this.on=!1,this.clean)return;this.clean=!0}else this.clean=!1;let l=a&&!this.on;a&&(this.on=!0);let u=this.places.u,d=this.pass.u;u.tSmall.value=e,u.tLocal.value=t,u.uLift.value=n,u.uWhite.value.copy(r),u.uExp.value=i,d.tOld.value=this.a.texture,d.uHold.value=o&&!c&&!l?1:0,d.uEase.value=c||l||this.clean?0:Math.exp(-s/.42),this.idle=a?0:c?9:this.idle+s,this.places.render(this.r,this.at),this.means.render(this.r,this.curve),this.pass.render(this.r,this.b),[this.a,this.b]=[this.b,this.a]}},r5=class{r;get texture(){return this.out.texture}strength=1;z;raw;out;down;find;blur;frame=0;constructor(e,t,n){this.r=e;let r={minFilter:T,magFilter:T};this.z=b(4,4,{...r,format:ce,type:E}),this.raw=b(4,4,{...r,format:gt}),this.out=b(4,4,{...r,format:gt}),this.down=new C(`ao-depth`,`${S} uniform highp sampler2D tDepth; void main(){ ivec2 c = ivec2(gl_FragCoord.xy), p = c * 2 + ivec2((c.y & 1), (c.x & 1)); gl_FragColor = vec4(viewDist(texelFetch(tDepth, min(p, textureSize(tDepth, 0) - 1), 0).r)); }`,{tDepth:{value:n},...t.u}),this.find=new C(`ao`,`${S} varying vec2 vUv; uniform highp sampler2D tZ; uniform float uFrame; uniform vec2 uCount;
      const float PI = 3.14159265; ivec2 S; vec2 N;
      float Z(ivec2 c) { return texelFetch(tZ, clamp(c, ivec2(0), S), 0).r; }
      vec3 P(vec2 px, float z) { return viewRay(px / N) * z; }
      void main(){ ivec2 c = ivec2(gl_FragCoord.xy); S = textureSize(tZ, 0) - 1; N = vec2(S + 1); float z = Z(c); if (z > 900.) { gl_FragColor = vec4(1., z, 0., 1.); return; }
        vec2 f = gl_FragCoord.xy; vec3 p = P(f, z);
        // Normal from the nearer neighbour on each axis, so that edges do not bend it.
        float l = Z(c - ivec2(1, 0)), r = Z(c + ivec2(1, 0)), d = Z(c - ivec2(0, 1)), u = Z(c + ivec2(0, 1)), l2 = Z(c - ivec2(2, 0)), r2 = Z(c + ivec2(2, 0)), d2 = Z(c - ivec2(0, 2)), u2 = Z(c + ivec2(0, 2));
        vec3 dx = abs(2. * l - l2 - z) < abs(2. * r - r2 - z) ? p - P(f - vec2(1, 0), l) : P(f + vec2(1, 0), r) - p, dy = abs(2. * d - d2 - z) < abs(2. * u - u2 - z) ? p - P(f - vec2(0, 1), d) : P(f + vec2(0, 1), u) - p;
        vec3 n = normalize(cross(dx, dy)), v = normalize(-p);
        float R = mix(.5, 1.3, smoothstep(12., 160., z)), px = R * uProj.y * N.y * .5 / z; if (px < 1.3) { gl_FragColor = vec4(1., z, 0., 1.); return; } px = min(px, N.y * .16);
        float e1 = fract(52.9829189 * fract(dot(f + uFrame * 5.588238, vec2(.06711056, .00583715)))), e2 = fract(.7548777 * f.x + .5698403 * f.y + uFrame * .6180340), open = 0.; int slices = int(uCount.x), steps = int(uCount.y);
        for (int s = 0; s < slices; s++) {
          float a = (float(s) + e1) * PI / float(slices); vec2 w = vec2(cos(a), sin(a)); vec3 D = vec3(w, 0.), ax = normalize(cross(D, v)), o = D - v * dot(D, v), pn = n - ax * dot(n, ax);
          float ln = length(pn), cn = clamp(dot(pn, v) / max(ln, 1e-4), -1., 1.), g = sign(dot(o, pn)) * acos(cn); vec2 h = vec2(cos(g + PI * .5), cos(g - PI * .5)), low = h;
          for (int k = 0; k < steps; k++) { float t = (float(k) + e2) / float(steps); t = t * t * px + 1.1; vec2 q = round(w * t);
            for (int m = 0; m < 2; m++) { vec2 b = f + (m == 0 ? q : -q); vec3 x = P(b, Z(ivec2(b))) - p; float len = length(x), fall = clamp(1. - (len - R * .35) / (R * .65), 0., 1.); h[m] = max(h[m], mix(low[m], dot(x, v) / max(len, 1e-4), fall)); } }
          float h0 = -acos(clamp(h.y, -1., 1.)), h1 = acos(clamp(h.x, -1., 1.)); open += ln * (cn + 2. * h0 * sin(g) - cos(2. * h0 - g) + cn + 2. * h1 * sin(g) - cos(2. * h1 - g)) * .25; }
        gl_FragColor = vec4(mix(1., clamp(open / float(slices), 0., 1.), smoothstep(1.3, 3.5, px)), z, 0., 1.); }`,{tZ:{value:this.z.texture},uFrame:{value:0},uCount:{value:new ft(2,5)},...t.u}),this.blur=new C(`ao-blur`,`uniform highp sampler2D tIn; void main(){ ivec2 c = ivec2(gl_FragCoord.xy), S = textureSize(tIn, 0) - 1; vec2 m = texelFetch(tIn, c, 0).rg; float s = m.x * 1.2, w = 1.2;
      for (int y = -2; y < 3; y++) for (int x = -2; x < 3; x++) { if ((x == 0 && y == 0) || (abs(x) == 2 && abs(y) == 2)) continue; vec2 q = texelFetch(tIn, clamp(c + ivec2(x, y), ivec2(0), S), 0).rg; float k = exp(-abs(q.y - m.y) / (m.y * .012 + .01)) * (abs(x) + abs(y) > 2 ? .5 : 1.); s += q.x * k; w += k; } gl_FragColor = vec4(s / w, m.y, 0., 1.); }`,{tIn:{value:this.raw.texture}})}setSize(e,t){for(let n of[this.z,this.raw,this.out])n.setSize(Math.ceil(e/2),Math.ceil(t/2))}setCount(e,t){this.find.u.uCount.value.set(e,t)}render(){this.find.u.uFrame.value=this.frame=(this.frame+1)%32,this.down.render(this.r,this.z),this.find.render(this.r,this.raw),this.blur.render(this.r,this.out)}},i5=`
uniform highp sampler2D tAO; uniform float uAO;
float contact(vec2 uv, float z) {
  if (uAO <= 0. || z > 900.) return 1.; vec2 n = vec2(textureSize(tAO, 0)), p = uv * n - .5, f = fract(p); ivec2 i = ivec2(floor(p)), S = ivec2(n) - 1; float s = 0., w = 0.;
  for (int k = 0; k < 4; k++) { ivec2 o = ivec2(k & 1, k >> 1); vec2 q = texelFetch(tAO, clamp(i + o, ivec2(0), S), 0).rg; float b = (o.x == 0 ? 1. - f.x : f.x) * (o.y == 0 ? 1. - f.y : f.y); b = (b + .01) / (.004 + abs(q.y - z) / z); s += q.x * b; w += b; }
  return mix(1., s / w, uAO);
}
`,a5=class{r;half=b(4,4);blurred=b(4,4);out=b(4,4);pre;gather;join;constructor(e,t,n){this.r=e;let r=`uniform vec3 uLens; float coc(float z) { return clamp(uLens.x * (1. - uLens.y / max(z, .05)), -uLens.z, uLens.z); }`,i=()=>({tIn:{value:null},tDepth:{value:n},uLens:{value:new I},...t.u});this.pre=new C(`lens-pre`,`${S} ${r} varying vec2 vUv; uniform sampler2D tIn; uniform highp sampler2D tDepth; void main(){ ivec2 p = ivec2(gl_FragCoord.xy) * 2, S = textureSize(tDepth, 0) - 1; vec4 s = vec4(0.); float c = 1e9;
      for (int i = 0; i < 4; i++) { ivec2 q = min(p + ivec2(i & 1, i >> 1), S); vec3 v = min(texelFetch(tIn, q, 0).rgb, vec3(400.)); float w = 1. / (1. + max(v.r, max(v.g, v.b)) * .15); s += vec4(v, 1.) * w; float k = coc(viewDist(texelFetch(tDepth, q, 0).r)); if (abs(k) < abs(c)) c = k; } gl_FragColor = vec4(s.rgb / s.a, c); }`,i()),this.gather=new C(`lens-gather`,`varying vec2 vUv; uniform sampler2D tIn; uniform vec3 uLens; void main(){ vec2 px = 1. / vec2(textureSize(tIn, 0)); vec4 m = textureLod(tIn, vUv, 0.); vec3 s = m.rgb; float w = 1., R = uLens.z * .5, me = abs(m.a) * .5, near = 0.;
      float rot = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2831853; const int N = 96;
      for (int i = 0; i < N; i++) { float r = sqrt((float(i) + .5) / float(N)) * R, a = float(i) * 2.399963 + rot; vec4 q = textureLod(tIn, vUv + vec2(cos(a), sin(a)) * r * px, 0.); float c = abs(q.a) * .5; if (q.a > m.a + 1.) c = min(c, me * 1.5); float k = smoothstep(r - 1., r + 1., c); s += mix(s / w, q.rgb, k); w += 1.; if (q.a < -1.) near += k; }
      gl_FragColor = vec4(s / w, clamp(near / float(N) * 3., 0., 1.)); }`,{tIn:{value:null},uLens:{value:new I}}),this.join=new C(`lens-join`,`${S} ${r} varying vec2 vUv; uniform sampler2D tIn, tBlur; uniform highp sampler2D tDepth; void main(){ vec3 c = texture2D(tIn, vUv).rgb; vec4 b = texture2D(tBlur, vUv); float k = abs(coc(viewDist(texture2D(tDepth, vUv).r))); gl_FragColor = vec4(mix(c, b.rgb, max(smoothstep(.6, 2.4, k), b.a)), 1.); }`,{...i(),tBlur:{value:this.blurred.texture}})}setSize(e,t){this.half.setSize(e>>1,t>>1),this.blurred.setSize(e>>1,t>>1),this.out.setSize(e,t)}render(e,t){let n=t.focalLength,r=Math.max(t.focus,.2),i=n*n/Math.max(t.aperture,.7)/(r*1e3-n)/36*e.width;for(let t of[this.pre,this.gather,this.join])t.u.uLens.value.set(i,r,Math.min(e.width*.022,64));return this.pre.u.tIn.value=e.texture,this.pre.render(this.r,this.half),this.gather.u.tIn.value=this.half.texture,this.gather.render(this.r,this.blurred),this.join.u.tIn.value=e.texture,this.join.render(this.r,this.out),this.out}},o5=class{r;value=1;seen=NaN;top=NaN;want=1;share=0;used=0;since=0;snow=0;white=new I(1,1,1);shade=new F(1,1,1);buf;busy=!1;wait=0;constructor(e){this.r=e}every=6;update(e,t,n,r=0,i,a,o=!1){if(this.snow=r,i&&this.white.copy(i),a&&this.shade.copy(a).multiplyScalar(.8/Math.PI),this.since=n?1/0:this.since+t,n){let t=this.alloc(e);this.r.setRenderTarget(null),this.r.readRenderTargetPixels(e,0,0,e.width,e.height,t),this.solve(t,e.width,e.height),this.value=this.want;return}if(!this.busy&&--this.wait<0){this.wait=this.every,this.busy=!0;let t=this.alloc(e),n=e.width,r=e.height;this.r.setRenderTarget(null),this.r.readRenderTargetPixelsAsync(e,0,0,n,r,t).then(()=>{this.busy=!1,t.length===n*r*4&&this.solve(t,n,r)},()=>{this.busy=!1})}let s=Math.log2(this.want/this.value);this.value*=2**(s*(1-Math.exp(-t/(s<0?.7:1.6)*(o?4:1))))}alloc(e){let t=e.width*e.height*4;return this.buf?.length!==t&&(this.buf=new Uint16Array(t)),this.buf}solve(e,t,n){let r=le.fromHalfFloat,i=[],a=[],o=L.smoothstep,s=this.white,c=this.shade,l=c.r*.2126+c.g*.7152+c.b*.0722,u=0,d=0,f=(e,t,n,i,a)=>(n*=r(e[t]),i*=r(e[t+1]),a*=r(e[t+2]),1-Math.min(n,i,a)/Math.max(n,i,a,1e-6));for(let p=0;p<n;p++)for(let m=0;m<t;m++){let h=(p*t+m)*4,g=r(e[h])*.2126+r(e[h+1])*.7152+r(e[h+2])*.0722,_=(m+.5)/t-.5,v=(p+.5)/n-.42,y=Math.exp(-(_*_*5+v*v*7));if(Number.isFinite(g)){let t=Math.log2(Math.max(g,1e-4));i.push([t,y]),a.push(t),u+=y,this.snow>0&&(d+=y*o(g,.45*l,.9*l)*(1-o(Math.min(f(e,h,s.x,s.y,s.z),f(e,h,l/c.r,l/c.g,l/c.b)),.2,.36)))}}if(!i.length)return;i.sort((e,t)=>e[0]-t[0]);let p=0,m=0,h=0;for(let[e,t]of i){let n=h/u;h+=t,n>.1&&n<.9&&(p+=e*t,m+=t)}a.sort((e,t)=>e-t);let g=a[Math.floor(a.length*.88)]+2.47;this.seen=p/m,this.top=g,this.share=d/u,this.used+=(o(this.share,.03,.3)-this.used)*(1-Math.exp(-this.since/3)),this.since=0;let _=this.snow*this.used;this.want=2**Math.max(-1.3,Math.min(.9,Math.min((-2.1+1.5*_-this.seen)*.42,.9+(1.75+1.2*_-g)*.75)))}},s5=class{renderer;globals;target;lens=null;bias=0;exposure=1;cam;aa;size=[4,4];aaVersion=0;air;airRT=b(4,4);film;filmed;mist;bloom;contact;blur;meter;steady;shadow=null;terrain=null;after=null;afterOn=()=>!0;fresh=3;settling=!1;depthTex=new mt(4,4,E);constructor(e,t){this.renderer=e,this.globals=t,this.cam=new ee(e.capabilities.reversedDepthBuffer),this.aa=new fx(e.capabilities.reversedDepthBuffer),this.target=new j(4,4,{type:A,samples:this.aa.samples,depthTexture:this.depthTex,depthBuffer:!0}),this.bloom=new _x(e),this.meter=new o5(e),this.steady=new n5(e),this.contact=new r5(e,this.cam,this.depthTex),this.blur=new a5(e,this.cam,this.depthTex),this.mist=new hx(e,this.cam,this.depthTex),this.film=new C(`film`,`#include <common>
${px}
varying vec2 vUv; uniform sampler2D tColor, tBloom; uniform sampler2D tSteady; uniform float uExposure, uTime, uBloom; uniform vec2 uSize;
      void main(){ vec3 c = mix(texture2D(tColor, vUv).rgb, texture2D(tBloom, vUv).rgb, uBloom); gl_FragColor = vec4(film(c * uExposure * exp2(texelFetch(tSteady, ivec2(0), 0).g) * localGain(vUv, c), vUv, uSize, uTime), 1.); }`,{tColor:{value:this.airRT.texture},tBloom:{value:null},tLocal:{value:null},tSteady:{value:null},uLift:{value:.3},uBloom:{value:.035},uExposure:{value:1},uSize:{value:new ft},uTime:t.uTime,uWhite:{value:new I(1,1,1)}}),this.filmed=new C(`film-sharp`,`#include <common>
${dx}
${px}
varying vec2 vUv; uniform sampler2D tBloom; uniform sampler2D tSteady; uniform float uExposure, uTime, uBloom; uniform vec2 uSize;
      void main(){ vec3 c = mix(sharpened(), texture2D(tBloom, vUv).rgb, uBloom); gl_FragColor = vec4(film(c * uExposure * exp2(texelFetch(tSteady, ivec2(0), 0).g) * localGain(vUv, c), vUv, uSize, uTime), 1.); }`,{...this.film.u,tHist:{value:null},tDist:{value:null},uCrisp:this.aa.crisp,uReach:this.aa.reach})}get depth(){return this.depthTex}setSize(e,t){this.size=[e,t];let{w:n,h:r,samples:i}=this.aa.setSize(e,t);this.aaVersion=this.aa.version,this.target.samples!==i&&(this.target.samples=i,this.target.dispose()),this.target.setSize(n,r),this.airRT.setSize(n,r),this.mist.setSize(n,r),this.bloom.setSize(e,t),this.contact.setSize(n,r),this.blur.setSize(e,t),this.film.u.uSize.value.set(e,t)}warm(e){let t=this.mist,n=t.amount,r=this.renderer.getRenderTarget();!t.ready&&this.terrain?.ready&&t.setTerrain(this.terrain),t.amount=1;try{t.render(e.uniforms,this.shadow,0,this.globals.uWind.value)}finally{t.amount=n,t.reset(),this.renderer.setRenderTarget(r)}}render(e,t,n,r=0){let i=this.renderer;this.air??=new C(`air`,`#include <common>
${S}
${i0}
${gx}
${i5}
${a8}
${pn}
varying vec2 vUv; uniform float uShow; uniform sampler2D tColor; uniform highp sampler2D tDepth;
      void main(){ vec4 t = texture2D(tColor, vUv); float told = t.a, moves = floor(max(t.a, 0.) * .5); t.a = moves > 13.5 ? .4 : t.a - 2. * moves; /* from 28 on: where this point was, see motion.ts */ vec3 c = vec3(t.r > 0. ? t.r : 0., t.g > 0. ? t.g : 0., t.b > 0. ? t.b : 0.); // also drops NaN, which would otherwise bloom
        float d = texture2D(tDepth, vUv).r;
        if (!isSky(d)) { // alpha: how much of this light is ambient, the only part that things close by can take away. 1 means nobody said.
          float o = contact(vUv, viewDist(d)); c *= mix(1., o, t.a > .998 ? .6 : t.a); if (uShow > 0.) c = vec3(o * .7); vec3 p = uCamPos + worldRay(vUv) * viewDist(d), T, s = airTo(uCamPos, p, T); c = c * T + s; }
        vec4 m = mistOver(vUv, viewDist(d)); c = c * m.a + m.rgb; vec3 w = worldRay(vUv); float l = length(w); c += fogGlow(uCamPos, w / l, viewDist(d) * l); gl_FragColor = vec4(fallOver(c, w / l, viewDist(d) * l), moves > 13.5 ? told : moves / 7.); }`,{uFalling:{value:new ft},uFallLight:{value:new F},uFallTime:this.globals.uTime,uFallWind:{value:new ft},tMist:{value:null},tMistZ:{value:this.mist.depth.texture},uMistOn:{value:0},tAO:{value:this.contact.texture},uAO:{value:1},uShow:{value:+(new URLSearchParams(location.search).get(`post`)===`ao`)},tColor:{value:this.target.texture},tDepth:{value:this.depthTex},...this.cam.u,...n.uniforms,...mn}),fn(t.position,n.uniforms.uHaze.value,n.mist),this.aa.version!==this.aaVersion&&this.setSize(this.size[0],this.size[1]),this.aa.begin(t),this.cam.update(t),i.setRenderTarget(this.target),i.clear(),i.render(e,t),this.contact.strength>0&&this.contact.render(),this.air.u.uAO.value=this.contact.strength;let a=this.mist;a.amount=n.mist,!a.ready&&this.terrain?.ready&&a.setTerrain(this.terrain),a.uniforms.uMist.value.set(.0085*n.mist,9+5*n.mist,1.5,.85),a.uniforms.tShape.value=n.clouds.shape,n.jumped&&a.reset(),a.render(n.uniforms,this.shadow,r,this.globals.uWind.value),this.air.u.uMistOn.value=a.amount>.002&&a.ready?1:0,this.air.u.tMist.value=a.texture;let o=this.air.u,s=this.globals;o.uFalling.value.set(n.look.rain,n.look.snow),o.uFallLight.value.copy(s.uSkyE.value).multiplyScalar((n.look.snow>n.look.rain?.36:.4)*(1-.75*Math.min(1,n.around))),o.uFallWind.value.set(s.uWind.value.x,s.uWind.value.z),this.air.render(i,this.airRT),this.aa.end(t),n.jumped&&this.aa.reset();let c=this.aa.mode===`temporal`&&!this.lens&&(!this.after||!this.afterOn()),l=this.aa.resolve(i,{color:this.airRT,depth:this.depthTex,camera:t,exposure:n.pre,level:n.level,glide:n.gliding},!c),u=this.lens?this.blur.render(l,this.lens):l,d=c?this.aa.gathered:this.after?this.after(u):u;this.bloom.render(d,1,c),this.film.u.tColor.value=d.texture,this.film.u.tBloom.value=this.bloom.texture,this.film.u.tLocal.value=this.bloom.around,this.film.u.uLift.value=.3-.2*this.globals.uNight.value,this.fresh=n.jumped?3:this.fresh-1,this.meter.update(this.bloom.small,r,this.fresh>0||r===0||this.settling,this.globals.uSnow.value*(1-this.globals.uNight.value),n.white,s.uSkyE.value,n.hurry>0),this.exposure=this.meter.value,this.film.u.uExposure.value=this.exposure*2**this.bias,this.steady.update(this.bloom.fine.texture,this.bloom.around,this.film.u.uLift.value,n.white,this.film.u.uExposure.value,n.gliding,n.hold,r,n.jumped&&!n.gliding||r===0),this.film.u.tSteady.value=this.steady.texture,this.film.u.uBloom.value=.03+.03*this.globals.uNight.value,this.film.u.uWhite.value.copy(n.white),c?(this.filmed.u.tHist.value=d.textures[0],this.filmed.u.tDist.value=d.textures[1],this.filmed.render(i,null)):this.film.render(i,null)}},c5=864e5;function l5(e,t,n,r,i,a){let o=null;try{o=JSON.parse(e??`null`)}catch{return null}if(!o||typeof o!=`object`||o.card!==t||typeof o.px!=`number`||typeof o.t!=`number`||!Number.isInteger(o.rung))return null;let s=o.rung;return s<0||s>a||!(Math.abs(o.px/n-1)<.1)||!(r-o.t>=0&&r-o.t<14*c5)?null:Math.min(a,Math.max(i,r-o.t>c5?s-1:s))}var u5=(e,t)=>Math.min(t,e+1),d5={low:{shadows:{levels:5,size:2048,taps:16},scale:[.5,.7,.7],dpr:1.25},medium:{shadows:{levels:6,size:3072,taps:16},scale:[.5,.7,.8],dpr:1.5},high:{shadows:{levels:6,size:3072,taps:16},scale:[.55,.75,1],dpr:1.5},ultra:{shadows:{levels:6,size:4096,taps:24},scale:[.8,1,1],dpr:2}},f5=class{r;gl;parts={};total=0;works;ext;free=[];busy=[];now=[];open=!1;cur=``;t0=0;c0=0;constructor(e,t=e.getContext()){this.r=e,this.gl=t;let n=t.getExtension(`WEBGL_debug_renderer_info`),r=n?String(t.getParameter(n.UNMASKED_RENDERER_WEBGL)):``;this.ext=/vulkan/i.test(r)?null:t.getExtension(`EXT_disjoint_timer_query_webgl2`),this.works=!!this.ext}count(){let e=this.r.info.render,t=this.parts[this.cur];t&&(t.tris+=e.triangles-this.t0,t.calls+=e.calls-this.c0),this.t0=e.triangles,this.c0=e.calls}mark(e){if(this.count(),this.cur=e,this.parts[e]??={ms:0,low:1e9,tris:0,calls:0},!this.works)return;this.open&&this.gl.endQuery(this.ext.TIME_ELAPSED_EXT);let t=this.free.pop()??this.gl.createQuery();this.gl.beginQuery(this.ext.TIME_ELAPSED_EXT,t),this.now.push({q:t,name:e}),this.open=!0}begin(){for(let e in this.parts)this.parts[e].tris=this.parts[e].calls=0;this.t0=this.r.info.render.triangles,this.c0=this.r.info.render.calls,this.cur=``}end(){if(this.count(),this.cur=``,this.works)for(this.open&&=(this.gl.endQuery(this.ext.TIME_ELAPSED_EXT),!1),this.now.length&&this.busy.push({slots:this.now}),this.now=[];this.busy.length;){let e=this.busy[0],t=e.slots[e.slots.length-1];if(!this.gl.getQueryParameter(t.q,this.gl.QUERY_RESULT_AVAILABLE)){if(this.busy.length>12){for(let t of e.slots)this.gl.deleteQuery(t.q);this.busy.shift();continue}break}this.busy.shift();let n=this.gl.getParameter(this.ext.GPU_DISJOINT_EXT),r={},i=0;for(let t of e.slots){let e=this.gl.getQueryParameter(t.q,this.gl.QUERY_RESULT)/1e6;this.free.push(t.q),r[t.name]=(r[t.name]??0)+e,i+=e}if(!n){for(let e in r){let t=this.parts[e];t&&(t.ms=t.ms?t.ms+(r[e]-t.ms)*.1:r[e],t.low=Math.min(t.low,r[e]))}this.total=this.total?this.total+(i-this.total)*.12:i}}}reset(){for(let e in this.parts)this.parts[e].ms=0,this.parts[e].low=1e9;this.total=0}},p5=class e{r;shadows;level=d5.high;clock;budget=14;adaptive=!0;fps=60;times=[];wait=4;aa=null;constructor(e,t){this.r=e,this.shadows=t,this.clock=new f5(e)}attach(e){this.aa=e,this.apply()}start(){if(!this.adaptive||!this.apply2)return;let t=this.r.getContext(),n=t.getExtension(`WEBGL_debug_renderer_info`),r=String(t.getParameter(n?n.UNMASKED_RENDERER_WEBGL:t.RENDERER)),i=/Apple M\d+(?! (Pro|Max|Ultra))|Apple GPU|Intel|Iris|UHD|Radeon\(TM\) Graphics|Mali|Adreno/i.test(r),a=new URLSearchParams(location.search).get(`step`);try{let e=JSON.parse(localStorage.getItem(`far-above sharp`)??`null`);e&&e.card===r&&e.scale>=.4&&e.scale<=1&&this.know(e.scale)}catch{}if(a!==null)this.go(L.clamp(a|0,0,e.LADDER.length-1),2);else if(this.top)this.go(4,2);else if(/Apple M5(?! (Pro|Max|Ultra))/.test(r)){let t=4;for(;t<e.LADDER.length-1&&this.m5(t)>16.3;)t++;this.top=t,this.go(t,2)}else i&&this.go(5,2);if(a===null&&!this.measured)try{let t=l5(localStorage.getItem(`far-above step`),r,innerWidth*innerHeight,Date.now(),this.top,e.LADDER.length-1);t!==null&&(this.once=!0,t!==this.rung&&this.go(t,2))}catch{}this.top&&(this.once=!0),this.began=this.rung,this.keep=a===null,this.card=r;let o=new URLSearchParams(location.search).get(`sharp`);(o===`1`||o===`2`)&&(this.go(4,1e9),this.adaptive=!1,o===`2`&&this.aa.setScale(.67)),this.rung&&(this.level=d5[e.LADDER[this.rung].q],this.shadows.configure(this.level.shadows))}set(e){this.level=d5[e],this.shadows.configure(this.level.shadows),this.wait=1,this.apply()}apply(){this.aa?.setScale(this.level.scale[1])}get scale(){return this.aa?.scale??1}static FIXED=8.2;m5(t){let n=e.LADDER[t],r=innerWidth*innerHeight/1e6*Math.min(n.out,devicePixelRatio||1)**2;return e.FIXED+(n.q===`low`?0:n.q===`medium`?1.5:3)+1.35*r+7.2*r*n.scale**2}static LADDER=[{q:`high`,scale:.67,grass:1,blades:1,shadows:1,out:1.5},{q:`high`,scale:.6,grass:.85,blades:1,shadows:1.5,out:1.5},{q:`high`,scale:.56,grass:.7,blades:.85,shadows:2,out:1.5},{q:`medium`,scale:.53,grass:.6,blades:.75,shadows:2.5,out:1.5},{q:`low`,scale:.5,grass:.5,blades:.65,shadows:3,out:1.5},{q:`low`,scale:.5,grass:.5,blades:.6,shadows:4,out:1.25},{q:`low`,scale:.45,grass:.45,blades:.55,shadows:5,out:1.25},{q:`low`,scale:.5,grass:.4,blades:.5,shadows:5,out:1.1}];output=1.5;rung=0;apply2=null;arriving=()=>!1;card=``;held=0;began=0;keep=!1;measured=!1;once=!1;tried=!1;from=-1;doubt=0;strain=0;came=-9;dirty=!1;good=0;bad=Array(12).fill(-1e9);clockTime=0;late=0;tick(t){let n=t*1e3;if(n<=0||n>250||(this.fps+=(1e3/n-this.fps)*.05,this.clockTime+=t,this.late=this.late*.9+ +(n>=48),(n<48||this.late>2.5)&&this.times.push(n),this.times.length>40&&this.times.shift(),!this.apply2||!this.adaptive))return;if((this.wait-=t)>0){this.times.length=0,this.late=0;return}if(this.times.length<24)return;let r=[...this.times].sort((e,t)=>e-t),i=r[r.length>>1],a=r[Math.floor(r.length*.8)],o=e.LADDER;this.arriving()&&(this.came=this.clockTime);let s=this.clockTime-this.came<2,c=i>18.2||a>21&&!s;if(s)this.dirty=!0;else if(this.dirty){this.dirty=!1,this.times.length=0;return}if(!(c&&s&&(this.strain+=t)<(i>30?2.5:5))){if(c||(this.strain=Math.max(0,this.strain-t*2)),this.held=c&&this.rung<o.length-1||s?0:this.held+t,this.held>30&&(this.held=-1e9,this.from=-1,this.keep))try{localStorage.setItem(`far-above step`,JSON.stringify({card:this.card,px:innerWidth*innerHeight,rung:u5(this.began,this.rung),t:Date.now()}))}catch{}if(!(c&&this.from>=0&&(this.doubt+=t)<2)){if(c){if(this.good=this.rung>=o.length-1?Math.max(0,this.good-t*11):0,this.strain=0,this.from>=0){let e=this.from;this.from=-1,this.go(e,1);return}if(this.rung>=o.length-1)return;this.clockTime>40&&(this.bad[this.rung]=this.clockTime),this.go(Math.min(o.length-1,this.rung+(i>30?3:i>22?2:1)),.7)}else(this.good+=t)>(this.once?60:12)&&this.rung>this.top&&!(this.once&&this.tried)&&this.clockTime-this.bad[this.rung-1]>600&&(this.good=0,this.once&&(this.tried=!0,this.from=this.rung,this.doubt=0),this.go(this.rung-1,this.once?1:1.5))}}}go(t,n){this.rung=t,this.held=0;let r=e.LADDER[t];this.aa.setScale(r.scale),this.apply2(r),this.wait=n,this.times.length=0,this.clock.total=0}top=0;know(t){this.top=4,this.measured=!0,e.LADDER[4]={...e.LADDER[4],scale:t}}settle4(){this.go(4,3)}fresh(){this.times.length=0,this.late=0,this.wait=3}report(){return{fps:Math.round(this.fps),scale:+this.scale.toFixed(3),gpu:+this.clock.total.toFixed(2),parts:Object.fromEntries(Object.entries(this.clock.parts).map(([e,t])=>[e,{ms:+t.ms.toFixed(2),low:t.low>1e8?0:+t.low.toFixed(2),tris:t.tris,calls:t.calls}]))}}},m5=10,h5=1<<29,g5=e=>(e.geometry?.index?.count??0)>=24e3&&!(e.isBatchedMesh&&!e.userData.bounds),_5=class{scene;camera;boxes=new URLSearchParams(location.search).get(`boxes`)!==`0`;box=new Map;room=new O;geo=new ot;mat=new D({colorWrite:!1,depthWrite:!1,transparent:!0});fr=new ge;m4=new sn;was=new I(1e9,0,0);wide=new tn;wide2=new tn;turns=0;on=!0;count=0;items=new Map;frame=0;gl;constructor(e,t,n){this.scene=t,this.camera=n,this.gl=e.getContext()}show(e){e.layers.mask&1||(e.layers.mask=(e.layers.mask|1)&~h5)}take(e){let t=this.gl,n=t.ANY_SAMPLES_PASSED_CONSERVATIVE,r={q:t.createQuery(),state:0,until:0,drawn:-9,none:0,before:e.onBeforeRender,after:e.onAfterRender},{before:i,after:a}=r;this.items.set(e,r),e.onBeforeRender=(a,o,s,c,l,u)=>{i.call(e,a,o,s,c,l,u),s===this.camera&&(r.drawn=this.frame,this.on&&r.state===0&&(t.beginQuery(n,r.q),r.state=1))},e.onAfterRender=(i,o,s,c,l,u)=>{r.state===1&&(t.endQuery(n),r.state=2),a.call(e,i,o,s,c,l,u)}}put(e){let t=this.gl,n=t.ANY_SAMPLES_PASSED_CONSERVATIVE,r=new tn,i=new M(this.geo,this.mat),a={mesh:i,q:t.createQuery(),state:0,none:0,turn:this.turns++,b:r};i.name=`hidden box`,i.renderOrder=40,i.matrixAutoUpdate=!1,i.frustumCulled=!1,i.visible=!1,i.raycast=()=>{},this.room.add(i),this.box.set(e,a),i.onBeforeRender=(e,r,i)=>{i===this.camera&&a.state===0&&(t.beginQuery(n,a.q),a.state=1)},i.onAfterRender=()=>{a.state===1&&(t.endQuery(n),a.state=2)}}withBoxes(e){let t=this.gl,n=this.camera,r=n.position;if(this.room.parent||(this.room.name=`hidden boxes`,this.scene.add(this.room),this.mat.name=`hidden-box`),e%45==1){let e=new Set;this.scene.traverse(t=>{let n=t;!n.isMesh||n.isInstancedMesh||n.isSkinnedMesh||n.frustumCulled===!1||n.renderOrder>=40||n.material?.transparent||!(n.layers.mask&1||this.box.has(n))||!g5(n)||(e.add(n),this.box.has(n)||this.put(n))});for(let[n,r]of this.box)e.has(n)||(t.deleteQuery(r.q),this.room.remove(r.mesh),this.box.delete(n),this.show(n))}n.updateMatrixWorld(),this.fr.setFromProjectionMatrix(this.m4.multiplyMatrices(n.projectionMatrix,n.matrixWorldInverse),n.coordinateSystem,n.reversedDepth);let i=Math.min(3,r.distanceTo(this.was)),a=i>2.9,o=.4+i*6;this.was.copy(r),this.count=0;let s=Math.tan(n.fov*Math.PI/360)/(n.zoom||1),c=n.near*Math.hypot(1,s,s*n.aspect)+.25,l=this.wide2;for(let[n,i]of this.box){i.state===2&&t.getQueryParameter(i.q,t.QUERY_RESULT_AVAILABLE)&&(i.state=0,i.none=t.getQueryParameter(i.q,t.QUERY_RESULT)?0:i.none+1);let s=n.userData.bounds;if(s)i.b.copy(s);else{let e=n.geometry;e.boundingBox||e.computeBoundingBox(),i.b.copy(e.boundingBox).applyMatrix4(n.matrixWorld)}this.wide.copy(i.b).expandByScalar(o),l.copy(this.wide).expandByScalar(c);let u=!0;for(let e=n;e;e=e.parent)if(!e.visible){u=!1;break}this.on&&!a&&u&&!i.b.isEmpty()&&Number.isFinite(i.b.min.x+i.b.max.y)&&this.fr.intersectsBox(i.b)&&!l.containsPoint(r)||(i.none=0);let d=i.none>1,f=this.on&&u&&i.state===0&&(e+i.turn)%(d?3:9)==0&&this.fr.intersectsBox(i.b)&&!l.containsPoint(r);d?(n.layers.mask=n.layers.mask&-2|h5,this.count++):n.layers.mask&1||(n.layers.mask=(n.layers.mask|1)&~h5),i.mesh.visible=f,f&&(this.wide.getCenter(i.mesh.position),this.wide.getSize(i.mesh.scale),i.mesh.updateMatrix(),i.mesh.matrixWorld.copy(i.mesh.matrix))}}update(){let e=this.gl,t=++this.frame,n=0;if(this.boxes&&(this.withBoxes(t),n=this.count),t%45==1){let t=new Set;this.scene.traverse(e=>{let n=e;!n.isMesh||this.boxes&&g5(n)||n.isInstancedMesh||n.isSkinnedMesh||n.frustumCulled===!1||n.renderOrder>=50||n.material?.transparent||!(n.layers.mask&1||this.items.has(n))||(n.onBeforeRender===fe.prototype.onBeforeRender||this.items.has(n))&&(t.add(n),this.items.has(n)||this.take(n))});for(let[n,r]of this.items)t.has(n)||(e.deleteQuery(r.q),this.items.delete(n),n.onBeforeRender=r.before,n.onAfterRender=r.after,this.show(n))}this.count=n;for(let[n,r]of this.items)n.layers.mask&1||(t>=r.until||!this.on?n.layers.mask=(n.layers.mask|1)&~h5:this.count++),r.state===2&&e.getQueryParameter(r.q,e.QUERY_RESULT_AVAILABLE)&&(r.state=0,r.none=e.getQueryParameter(r.q,e.QUERY_RESULT)?0:r.none+1,this.on&&r.none>1&&r.drawn>=t-3&&(n.layers.mask=n.layers.mask&-2|h5,r.until=t+m5+n.id%5,this.count++))}},e7=Object.fromEntries(Object.entries({_:`Camera viewpoints. pos and look are [east, north, elevation] in campus metres. If elevation is a string like '+1.7' it is height above ground. hour is local clock time.`,signature:{pos:[-330,-60,262],look:[20,30,262],fov:38,hour:16.9,season:`autumn`,note:`Tower and stone row over Libe Slope from the west, low sun`},"to-the-lake":{pos:[330,-120,330],look:[-700,420,215],fov:50,hour:17.4,season:`autumn`,note:`Over the tower to Cayuga Lake at sunset`},"arts-quad-south":{pos:[38,72,`+1.7`],look:[70,330,252],fov:62,hour:10.5,season:`autumn`,note:`Eye level from Olin's corner, looking north to Sibley`},"stone-row":{pos:[70,200,`+1.7`],look:[-30,205,254],fov:65,hour:10,season:`autumn`,note:`McGraw Hall with Morrill and White, from the quad`},"goldwin-smith":{pos:[40,172,`+1.7`],look:[130,170,252],fov:62,hour:15.5,season:`autumn`,note:`West front and A. D. White statue`},"tower-ho-plaza":{pos:[8,-80,`+1.7`],look:[0,0,272],fov:60,hour:14,season:`autumn`,note:`The clock tower from Ho Plaza`},"uris-terrace":{pos:[-55,-35,`+1.7`],look:[-600,150,190],fov:65,hour:17.5,season:`autumn`,note:`Down the slope and over the valley`},"libe-slope-up":{pos:[-205,10,`+1.7`],look:[-10,10,262],fov:60,hour:16.8,season:`autumn`,note:`From West Campus up the slope`},"sage-chapel":{pos:[92,-78,`+1.7`],look:[48,-42,252],fov:62,hour:15,season:`autumn`,note:`Chapel from the south-east`},"ho-plaza":{pos:[6,-150,`+1.7`],look:[2,0,256],fov:66,hour:12.5,season:`autumn`,note:`North along Ho Plaza, Straight on the left`},"eng-quad":{pos:[120,-330,`+1.7`],look:[260,-400,256],fov:66,hour:15,season:`summer`,note:`Engineering Quad towards Duffield and Upson`},bailey:{pos:[405,118,`+1.7`],look:[407,185,256],fov:62,hour:13,season:`spring`,note:`Bailey Hall and plaza from the south`},"ag-quad":{pos:[520,130,`+1.7`],look:[725,128,262],fov:62,hour:14,season:`summer`,note:`Ag Quad east to Mann Library`},"west-campus":{pos:[-190,60,`+1.7`],look:[-260,95,220],fov:66,hour:9.5,season:`autumn`,note:`Gothic halls and the War Memorial`},"beebe-lake":{pos:[470,560,262],look:[820,560,244],fov:55,hour:17,season:`autumn`,note:`Beebe Lake eastwards`},"triphammer-falls":{pos:[330,545,252],look:[430,505,236],fov:60,hour:13,season:`summer`,note:`Falls below Beebe dam`},"suspension-bridge":{pos:[-36,470,233],look:[-84,500,224],fov:62,hour:15,season:`autumn`,note:`Bridge over Fall Creek gorge`},"north-campus":{pos:[250,720,290],look:[520,960,262],fov:55,hour:16,season:`autumn`,note:`Risley, Balch and the residence halls`},schoellkopf:{pos:[380,-560,330],look:[560,-380,258],fov:55,hour:14,season:`autumn`,note:`Stadium and crescent`},"johnson-museum":{pos:[-190,330,`+1.7`],look:[-96,371,262],fov:62,hour:17,season:`autumn`,note:`Museum from the slope`},collegetown:{pos:[0,-640,`+1.7`],look:[-30,-540,250],fov:66,hour:18.6,season:`autumn`,note:`College Avenue at dusk towards the gorge`},"drone-high":{pos:[-900,-700,620],look:[200,100,240],fov:45,hour:16.5,season:`autumn`,note:`Whole campus from the south-west`},"straight-down":{pos:[60,160,900],look:[60,161,240],fov:45,hour:12,season:`summer`,note:`Plan view, compare with the aerial`},"winter-quad":{pos:[30,90,`+1.7`],look:[-20,230,256],fov:62,hour:15.8,season:`winter`,note:`Snow on the quad`},"night-tower":{pos:[8,-80,`+1.7`],look:[0,0,270],fov:60,hour:20.5,season:`winter`,note:`Lit clock face and windows`},"dawn-mist":{pos:[-420,180,285],look:[100,60,248],fov:42,hour:7.9,season:`autumn`,note:`First light, mist in the valley`},"close-tower-base":{pos:[1.5,-12,`+1.7`],look:[.2,-3.8,247.5],fov:55,hour:13,season:`autumn`,note:`8 m from the south foot of McGraw Tower`},"close-mcgraw-hall-door":{pos:[-4,205,`+1.7`],look:[-14,208,246.5],fov:58,hour:10,season:`autumn`,note:`9 m from the east entrance of McGraw Hall`},"close-goldwin-portico":{pos:[97,163,`+1.7`],look:[110,170,251.5],fov:62,hour:15.5,season:`autumn`,note:`13 m from the portico of Goldwin Smith`},"close-bailey":{pos:[402,146,`+1.7`],look:[405.5,158,270],fov:62,hour:14,season:`autumn`,note:`12 m from the front of Bailey Hall`},"close-lawn":{pos:[60,180,`+1.6`],look:[60.8,181.6,245],fov:60,hour:15,season:`autumn`,note:`Looking down at the lawn of the Arts Quad`},"close-tree":{pos:[11,131.3,`+1.6`],look:[6.5,133.5,244.4],fov:58,hour:15,season:`autumn`,note:`5 m from the 119 cm red oak on the Arts Quad`},"today-west":{pos:[52.75,204.75,`+1.7`],look:[2.78,203,247.61],fov:80,hour:16.4,season:`winter`,snow:0,note:`The client's reference, March 2019: Stone Row. Bare trees, no snow, brown grass, low western sun`},"today-north":{pos:[52.75,204.75,`+1.7`],look:[51,254.72,247.61],fov:80,hour:16.4,season:`winter`,snow:0,note:`The client's reference, March 2019: Sibley and Lincoln. Bare trees, no snow, brown grass, low western sun`},"today-east":{pos:[52.75,204.75,`+1.7`],look:[102.72,206.5,247.61],fov:80,hour:16.4,season:`winter`,snow:0,note:`The client's reference, March 2019: Goldwin Smith and Lincoln. Bare trees, no snow, brown grass, low western sun`},"today-south":{pos:[52.75,204.75,`+1.7`],look:[54.5,154.78,247.61],fov:80,hour:16.4,season:`winter`,snow:0,note:`The client's reference, March 2019: Olin, tower, Uris, Morrill. Bare trees, no snow, brown grass, low western sun`},"today-from-south":{pos:[28,78.1,`+1.7`],look:[32.36,127.91,247.05],fov:80,hour:13.5,season:`summer`,note:`The client's reference, August 2021: from beside Morrill to Goldwin Smith`}}).filter(([e,t])=>!e.startsWith(`_`)&&t?.pos));function t7(e,t,n=new I){let r=+e[0],i=-e[1],a=e[2];return n.set(r,typeof a==`string`&&/^[+-]/.test(a)?t(r,i)+parseFloat(a):+a,i)}var n7=[`spring`,`summer`,`autumn`,`winter`],r7=[`clear`,`fair`,`overcast`,`mist`,`rain`,`snow`],i7={spring:.75,summer:1,autumn:.9,winter:0},a7={spring:0,summer:0,autumn:0,winter:.85},o7={clear:0,fair:0,overcast:.04,mist:.22,rain:1,snow:.12},s7={clear:.55,fair:.75,overcast:.9,mist:.12,rain:1.2,snow:.7},c7=class{g;hour=16.9;season=`autumn`;weather={now:`fair`,mix:{clear:0,fair:1,overcast:0,mist:0,rain:0,snow:0}};rate=0;onChange=()=>{};h=null;n=null;lying=a7.winter;s=null;w=null;leaf=1;snow=0;wet=0;dirs=new Map;a=new I;b=new I;dirty=!0;constructor(e){this.g=e}get goal(){return this.h?(this.h.to[0]%24+24)%24:this.hour}get busy(){return!!(this.h||this.s||this.w||this.n)}get changing(){return!!this.w}setHour(e,t=0){if(e=(e%24+24)%24,t<=0){this.h=null,this.hour=e,this.dirty=!0,this.onChange(`time`,e);return}let n=e-this.hour;n>12&&(n-=24),n<-12&&(n+=24),this.h={t:0,T:t,from:[this.hour],to:[this.hour+n]}}setSeason(e,t=0){if(!n7.includes(e))throw Error(`unknown season `+e);let n=this.season,r=e===`winter`?this.lying:a7[e];this.season=e,this.n=null;let i=n7.map(t=>+(t===e)),a=this.g.uSeason.value;t<=0?(this.s=null,a.fromArray(i),this.leaf=i7[e],this.snow=r,this.dirty=!0):this.s={t:0,T:t,from:[...a.toArray(),this.leaf,this.snow],to:[...i,i7[e],r]},(n!==e||t<=0)&&this.onChange(`season`,e)}setSnow(e,t=0){e=V(+e||0,0,1),this.season===`winter`&&(this.lying=e),t<=0?(this.n=null,this.s?this.s.to[5]=e:this.snow=e,this.dirty=!0):this.s?this.s.to[5]=e:this.n={t:0,T:t,from:[this.snow],to:[e]},this.onChange(`season`,this.season)}get snowAsked(){return this.s?this.s.to[5]:this.n?this.n.to[0]:this.snow}setWeather(e,t=0){if(!r7.includes(e))throw Error(`unknown weather `+e);let n=this.weather.mix;if(this.weather.now=e,t<=0){this.w=null;for(let t of r7)n[t]=+(t===e);this.wet=o7[e],this.dirty=!0}else this.w={t:0,T:t,from:r7.map(e=>n[e]),to:r7.map(t=>+(t===e))};this.onChange(`weather`,e)}sunAt(e,t=this.season){let n=hb(pb(t,e),this.a);return{az:(L.radToDeg(Math.atan2(n.x,-n.z))+360)%360,alt:L.radToDeg(Math.asin(V(n.y,-1,1)))}}date(){return ub[this.season]}update(e){let t=t=>t?(t.t=Math.min(t.t+e,t.T),t.t/t.T):-1,n=t(this.h);if(n>=0){let e=this.h;this.hour=(B(e.from[0],e.to[0],rr(n))%24+24)%24,n>=1&&(this.h=null),this.dirty=!0,this.onChange(`time`,this.hour)}else this.rate&&(this.hour=(this.hour+e*this.rate/3600+24)%24,this.dirty=!0,this.onChange(`time`,this.hour));if((n=t(this.s))>=0){let e=this.s,t=this.g.uSeason.value,r=rr(n);t.set(B(e.from[0],e.to[0],r),B(e.from[1],e.to[1],r),B(e.from[2],e.to[2],r),B(e.from[3],e.to[3],r));let i=tr(n/.62),a=tr((n-.38)/.62);this.leaf=B(e.from[4],e.to[4],e.to[4]<e.from[4]?i:a),this.snow=B(e.from[5],e.to[5],e.to[5]>e.from[5]?a:i),n>=1&&(this.s=null),this.dirty=!0}if((n=t(this.n))>=0){let e=this.n;this.snow=B(e.from[0],e.to[0],rr(n)),n>=1&&(this.n=null),this.dirty=!0}if((n=t(this.w))>=0){let e=this.w,t=rr(n);r7.forEach((n,r)=>{this.weather.mix[n]=B(e.from[r],e.to[r],t)}),n>=1&&(this.w=null),this.dirty=!0}let r=this.weather.mix,i=0,a=0;for(let e of r7)i+=r[e]*o7[e],a+=r[e]*s7[e];Math.abs(i-this.wet)>.001&&(this.wet+=V(i-this.wet,-e/14,e/4)),this.g.uWet.value=this.wet;let o=this.g.uWind.value,s=Math.hypot(o.x,o.z)||1;o.x=.94*a,o.z=.34*a,s<0&&(o.y=0),this.dirty&&(this.dirty=!1,this.apply())}apply(){let e=this.g,t=e.uSeason.value.toArray(),n=this.a.set(0,0,0),r=this.b.set(0,0,0),i=new I;n7.forEach((e,a)=>{if(t[a]>1e-4){let o=pb(e,this.hour);n.addScaledVector(hb(o,i),t[a]),r.addScaledVector(gb(o,i),t[a])}}),e.uSunDir.value.copy(n.lengthSq()>1e-6?n.normalize():hb(pb(this.season,this.hour),i)),e.uMoonDir.value.copy(r.lengthSq()>.001?r.normalize():gb(pb(this.season,this.hour),i));let a=this.weather.mix,o=L.radToDeg(Math.asin(V(e.uSunDir.value.y,-1,1)))-2.5*(a.overcast+a.rain+a.snow);e.uNight.value=1-L.smoothstep(o,-5,1.5),e.uLeaf.value=this.leaf,e.uSnow.value=Math.max(this.snow,.6*this.weather.mix.snow)}now(){this.dirty=!0,this.update(0)}},l7=Math.sin(10*U),u7=-89.6*U,d7=62*U,f7=class{rig;input;space;eyes;act=`none`;v={x:0,y:0,z:0};w={yaw:0,pitch:0};onGround=()=>{};a=null;wall=!1;pivot=null;cur={x:0,y:0,dx:0,dy:0};zq=0;za=null;zx=-1;zy=-1;zt=-1e9;sq=0;tq=0;kv={x:0,y:0,z:0,turn:0};rise=0;idle=0;pair={d:0,a:0,x:0,y:0,d0:0,x0:0,y0:0,a0:0,sure:!1,zv:0,tv:0};constructor(e,t,n,r){this.rig=e,this.input=t,this.space=n,this.eyes=r}get busy(){return this.act!==`none`||Math.abs(this.zq)>.001||Math.hypot(this.v.x,this.v.y,this.v.z)>.02||Math.abs(this.w.yaw)+Math.abs(this.w.pitch)>.001||Math.hypot(this.kv.x,this.kv.y,this.kv.z)>.02}enter(e,t){this.rest(),e&&(this.v.x=e.x,this.v.y=e.y,this.v.z=e.z),t&&(this.w.yaw=t.yaw,this.w.pitch=t.pitch)}rest(){this.act=`none`,this.a=this.pivot=this.za=null,this.v.x=this.v.y=this.v.z=this.w.yaw=this.w.pitch=this.zq=this.sq=this.tq=this.kv.x=this.kv.y=this.kv.z=this.kv.turn=this.rise=this.pair.zv=this.pair.tv=0}height(){return Math.max(.5,this.rig.y-this.space.floor(this.rig.x,this.rig.z,this.rig.y+1))}px(){return 2*Math.tan(this.rig.fov*U/2)/this.eyes.size().h}dir(e,t){let n=this.rig,{w:r,h:i}=this.eyes.size(),a=Math.tan(n.fov*U/2),o=(e/r*2-1)*a*(r/i),s=(1-t/i*2)*a,c=Math.cos(n.yaw),l=Math.sin(n.yaw),u=Math.cos(n.pitch),d=Math.sin(n.pitch),f=l*u+c*o-l*d*s,p=d+u*s,m=-c*u+l*o+c*d*s,h=Math.hypot(f,p,m);return{x:f/h,y:p/h,z:m/h}}far(e){return Math.hypot(e.x-this.rig.x,e.y-this.rig.y,e.z-this.rig.z)}down(e,t){this.v.x=this.v.y=this.v.z=this.w.yaw=this.w.pitch=0,this.zq=this.sq=0,this.pair.zv=this.pair.tv=0;let n=t.filter(e=>e.touch);if(n.length===2)return this.pairStart(n[0],n[1]);n.length>2||(this.cur.x=e.x,this.cur.y=e.y,this.cur.dx=this.cur.dy=0,this.input.axes().any?this.act=`look`:e.turn?(this.act=`orbit`,this.pivot=this.middle(),this.top=Math.max(this.rig.pitch,-2.5*U)):this.grab(e.x,e.y))}grab(e,t){let n=this.eyes.hit(e,t),r=this.height();if(!n||this.far(n)>Math.max(500,45*r)){this.act=`look`,this.a=null;return}this.act=`pan`,this.a=n;let i=-this.dir(e,t).y;this.wall=i<Math.sin(12*U)&&n.y-this.space.floor(n.x,n.z,n.y+1)>1.8}middle(){let e=this.height(),t=this.eyes.centre(),n=Math.max(140,6.5*e),r=this.rig;if(t&&this.far(t)<n)return t;if(r.pitch>-7*U)return null;let{w:i,h:a}=this.eyes.size(),o=this.dir(i/2,a/2),s=Math.min(e/-o.y,n);return{x:r.x+o.x*s,y:r.y+o.y*s,z:r.z+o.z*s}}calm(e,t){let n=this.pivot;if(!n||t<=0)return e;let r=Math.hypot(n.x-this.rig.x,n.z-this.rig.z)*Math.abs(e)/t,i=30+5.5*this.height();return r>i?e*i/r:e}top=d7;move(e,t){t.filter(e=>e.touch).length>=2||(this.cur.x=e.x,this.cur.y=e.y,this.cur.dx+=e.dx,this.cur.dy+=e.dy,this.idle=0)}up(e,t){let n=t.filter(e=>e.touch);n.length===1&&(this.act===`pair`||this.act===`tilt`)?(this.act=`none`,this.cur.x=n[0].x,this.cur.y=n[0].y,this.cur.dx=this.cur.dy=0,this.grab(n[0].x,n[0].y)):t.length||(this.idle>.06&&(this.v.x=this.v.y=this.v.z=this.w.yaw=this.w.pitch=0,this.pair.zv=this.pair.tv=0),this.act=`none`,this.a=null)}look(e,t){this.rig.yaw+=e*.0021,this.rig.pitch=V(this.rig.pitch-t*.0021,u7,d7)}wheel(e,t,n,r){let i=performance.now();n&&((i-this.zt>260||Math.hypot(e-this.zx,t-this.zy)>6)&&(this.za=this.eyes.hit(e,t),this.zx=e,this.zy=t),this.zt=i,this.zq=V(this.zq+n,-1.6,1.6),this.v.x*=.6,this.v.y*=.6,this.v.z*=.6),r&&(Math.abs(this.sq)<.001&&(this.pivot=this.middle()),this.sq+=r*.0019)}twist(e,t,n){Math.abs(this.tq)<1e-4&&(this.pivot=this.eyes.hit(e,t)??this.middle()),this.tq-=n}pairStart(e,t){this.act=`pair`;let n=this.pair;n.sure=!1,n.x=n.x0=(e.x+t.x)/2,n.y=n.y0=(e.y+t.y)/2,n.d=n.d0=Math.max(20,Math.hypot(e.x-t.x,e.y-t.y)),n.a=n.a0=Math.atan2(t.y-e.y,t.x-e.x),this.a=this.eyes.hit(n.x,n.y),this.wall=!1,this.cur.dx=this.cur.dy=0,this.fingers=[e,t]}fingers=[];update(e){let t=this.rig,n=this.cur,r=this.px(),i=t.x,a=t.y,o=t.z,s=t.yaw,c=t.pitch,l=this.height(),u=0,d=0,f=0;this.idle+=e;let p=z(e,.034),m=this.act!==`none`;if(this.act===`pan`&&this.a){let t=this.slide(n.x,n.y,n.dx*p,n.dy*p,r),i=t.exact?p:1,a=Math.hypot(t.x,t.z)*i,o=(30+9*l)*e,s=a>o?o/a:1;u+=t.x*i*s,d+=t.y,f+=t.z*i*s,t.exact?n.dx=n.dy=0:(n.dx=V(n.dx*(1-p*s),-160,160),n.dy=V(n.dy*(1-p*s),-160,160))}else if(this.act===`look`){let e=this.input.axes().any?1.35:1,i=n.dx*p,a=n.dy*p;n.dx-=i,n.dy-=a;let o=1/Math.max(.35,Math.cos(t.pitch));t.yaw-=i*r*e*Math.min(o,1.8),t.pitch=V(t.pitch+a*r*e,u7,d7)}else if(this.act===`orbit`){let t=this.calm(n.dx*p*.0044,e),r=n.dy*p;n.dx=V(n.dx-t/.0044,-140,140),n.dy-=r,this.swing(t,-r*.0036,this.top)}else(this.act===`pair`||this.act===`tilt`)&&this.pairMove(e,r);if(!m){let t=Math.exp(-e/.34),n=Math.exp(-e/.22);u+=this.v.x*e,d+=this.v.y*e,f+=this.v.z*e,this.v.x*=t,this.v.y*=t,this.v.z*=t,Math.hypot(this.v.x,this.v.y,this.v.z)<.012*Math.max(1,l*.1)&&(this.v.x=this.v.y=this.v.z=0),(this.w.yaw||this.w.pitch)&&(this.swing(this.w.yaw*e,this.w.pitch*e,this.top),this.w.yaw*=n,this.w.pitch*=n,Math.abs(this.w.yaw)+Math.abs(this.w.pitch)<.002&&(this.w.yaw=this.w.pitch=0));let r=this.pair;Math.abs(r.zv)>.01&&(this.zoom(this.a??this.za,r.zv*e),r.zv*=n)}if(this.zq){let t=Math.abs(this.zq)<5e-4?this.zq:this.zq*z(e,.095);this.zq-=t,this.zoom(this.za,t)}if(this.sq){let t=Math.abs(this.sq)<2e-4?this.sq:this.calm(this.sq*z(e,.08),e);this.sq=V(this.sq-t,-.5,.5),this.swing(t,0)}if(this.tq){let t=Math.abs(this.tq)<2e-4?this.tq:this.tq*z(e,.05);this.tq-=t,this.swing(t,0)}let h=this.input.axes(),g=V(.85*l+5,8,420)*(h.run?3:1),_=Math.hypot(h.x,h.z)||1,v=Math.cos(t.yaw),y=Math.sin(t.yaw),b=z(e,h.any?.2:.26);this.kv.x+=((v*h.x+y*h.z)/_*g-this.kv.x)*b,this.kv.z+=((y*h.x-v*h.z)/_*g-this.kv.z)*b,this.kv.y+=(h.y*g*.55-this.kv.y)*b,this.kv.turn+=(h.turn*52*U-this.kv.turn)*z(e,.12);for(let e of[`x`,`y`,`z`,`turn`])!h.any&&Math.abs(this.kv[e])<(e===`turn`?4e-4:.01)&&(this.kv[e]=0);if(u+=this.kv.x*e,d+=this.kv.y*e,f+=this.kv.z*e,t.yaw+=this.kv.turn*e,u+=t.x-i,d+=t.y-a,f+=t.z-o,t.x=i,t.y=a,t.z=o,u||d||f||this.rise){if(d<0){let t=Math.max(0,l-1.6);d=Math.max(d,-t*z(e,.13)-.002)}let n=this.lift(u,d,f,e,l);d+=n,l>260&&t.y+d>520?(t.x+=u,t.y+=d,t.z+=f):this.space.glide(t,u,d,f,1.3,1.5+Math.min(3.5,Math.hypot(u,f)/e*.03));let r=Math.hypot(t.x,t.z);r>9e3&&(t.x*=9e3/r,t.z*=9e3/r),t.y=Math.min(t.y,5200)}if(t.yaw=_n(t.yaw),m&&e>0){let n=z(e,.045),r=this.v;r.x+=((t.x-i)/e-r.x)*n,r.y+=((t.y-a)/e-r.y)*n,r.z+=((t.z-o)/e-r.z)*n,this.w.yaw+=(_n(t.yaw-s)/e-this.w.yaw)*n,this.w.pitch+=((t.pitch-c)/e-this.w.pitch)*n,this.act===`orbit`||this.act===`tilt`?r.x=r.y=r.z=0:this.act===`pan`?this.w.yaw=this.w.pitch=0:this.act===`look`&&(r.x=r.y=r.z=0,this.pivot=null,this.top=d7)}}slide(e,t,n,r,i){let a=this.a,o=this.rig,s=this.dir(e,t),c=Math.cos(o.yaw),l=Math.sin(o.yaw),u=Math.cos(o.pitch),d=Math.sin(o.pitch),f=Math.max(1,(a.x-o.x)*l*u+(a.y-o.y)*d-(a.z-o.z)*c*u);if(this.wall){let e=-n*i*f,t=r*i*f;return a.x+=0,{x:c*e,y:t,z:l*e,exact:!1}}if(-s.y>l7&&a.y<o.y-.5){let e=(a.y-o.y)/s.y;return{x:a.x-(o.x+s.x*e),y:0,z:a.z-(o.z+s.z*e),exact:!0}}let p=Math.min(f,7*this.height()+40),m=-n*i*p,h=r*i*p/l7*.55,g={x:c*m+l*h,y:0,z:l*m-c*h,exact:!1},_=this.far(a);return a.x=o.x+g.x+s.x*_,a.y=o.y+s.y*_,a.z=o.z+g.z+s.z*_,g}swing(e,t,n=d7){let r=this.rig;this.pivot?this.turn(this.pivot,e,t,n):(r.yaw+=e,r.pitch=V(r.pitch+t,u7,Math.max(n,d7)))}turn(e,t,n,r=d7){let i=this.rig;n=V(i.pitch+n,u7,Math.max(r,i.pitch))-i.pitch;let a=i.x-e.x,o=i.y-e.y,s=i.z-e.z;if(t){let e=Math.cos(t),n=Math.sin(t),r=a*e-s*n;s=a*n+s*e,a=r,i.yaw+=t}if(n){let t=Math.cos(i.yaw),r=Math.sin(i.yaw),c=a*r-s*t,l=Math.cos(n),u=Math.sin(n),d=c*l-o*u,f=c*u+o*l;(n<0||e.y+f>this.space.floor(i.x,i.z,i.y+1)+1.7)&&(a+=r*(d-c),s-=t*(d-c),o=f),i.pitch+=n}i.x=e.x+a,i.y=e.y+o,i.z=e.z+s}zoom(e,t){let n=this.rig,r=this.height();if(!e){let e=this.dir(this.zx<0?this.eyes.size().w/2:this.zx,this.zy<0?this.eyes.size().h/2:this.zy),i=V(2.2*r,18,900)*t;if(n.x+=e.x*i,n.y+=e.y*i*(i>0?1:-.2),n.z+=e.z*i,i<0){n.y-=i*.35;let e=-(6+12*H(r,40,300))*U;n.pitch>e&&(n.pitch+=Math.max(e-n.pitch,.4*t))}return}let i=n.x-e.x,a=n.y-e.y,o=n.z-e.z,s=Math.hypot(i,a,o)||1,c=3.2,l=t>0?s<=c?s:Math.max(c,s*Math.exp(-t)):Math.min(s*Math.exp(-t),9e3),u=l/s;if(n.x=e.x+i*u,n.y=e.y+a*u,n.z=e.z+o*u,t<0){let r=Math.asin(V((n.y-e.y)/l,-1,1)),i=(14*H(l,12,90)+20*H(l,80,900))*U;r<i&&this.turn(e,0,-Math.min(i-r,.42*-t))}else if(r<22){let e=(1-H(r,5,22))*z(t,.7);n.pitch<-3*U&&(n.pitch+=(-3*U-n.pitch)*e),r<3.4&&this.zq>.02&&(this.zq=0,this.onGround())}}pairMove(e,t){let[n,r]=this.fingers,i=this.pair,a=(n.x+r.x)/2,o=(n.y+r.y)/2,s=Math.max(20,Math.hypot(n.x-r.x,n.y-r.y)),c=Math.atan2(r.y-n.y,r.x-n.x);if(!i.sure){let e=o-i.y0,t=a-i.x0,n=Math.abs(Math.log(s/i.d0)),r=Math.abs(_n(c-i.a0));if(Math.abs(e)>14&&Math.abs(e)>Math.abs(t)*1.6&&n<.1&&r<.12)this.act=`tilt`,this.pivot=this.middle(),this.top=Math.max(this.rig.pitch,-2.5*U),i.sure=!0;else if(n>.06||r>.08||Math.abs(t)>14)i.sure=!0,i.x=a,i.y=o,i.d=s,i.a=c,this.a=this.eyes.hit(a,o);else return}if((a!==i.x||o!==i.y||s!==i.d||c!==i.a)&&(this.idle=0),this.act===`tilt`){this.swing(0,-(o-i.y)*.0046,this.top),i.x=a,i.y=o,i.d=s,i.a=c;return}let l=Math.log(s/i.d),u=_n(c-i.a),d=z(e,.05);if(i.zv+=(l/Math.max(e,.001)-i.zv)*d,this.a){let e={...this.a};u&&this.turn(this.a,-u,0),l&&this.zoom(this.a,l),this.a=e;let n=this.slide(a,o,a-i.x,o-i.y,t);this.rig.x+=n.x,this.rig.y+=n.y,this.rig.z+=n.z}else this.rig.yaw-=(a-i.x)*t+u,this.rig.pitch=V(this.rig.pitch+(o-i.y)*t,u7,d7),this.zx=a,this.zy=o,l&&this.zoom(null,l);i.x=a,i.y=o,i.d=s,i.a=c}lift(e,t,n,r,i){let a=Math.hypot(e,n)/Math.max(r,.001),o=0;if(a>14&&i<140){let t=this.rig,i=e/r,s=n/r,c=H(a,14,34);for(let e of[.18,.4,.7,1.05,1.4]){let n=this.space.crest(t.x+i*e,t.z+s*e)+5-t.y;n>0&&(o=Math.max(o,n/Math.max(e,.25)))}o=Math.min(o*c,a*.9)}return this.rise+=(o-this.rise)*z(r,o>this.rise?.12:.3),this.rise<.03&&!o&&(this.rise=0),Math.max(0,this.rise*r-Math.max(0,t))}},p7=new Set([`KeyW`,`KeyA`,`KeyS`,`KeyD`,`KeyQ`,`KeyE`,`ArrowUp`,`ArrowDown`,`ArrowLeft`,`ArrowRight`,`PageUp`,`PageDown`,`ShiftLeft`,`ShiftRight`]),m7=class{el;hands=null;enabled=!0;locked=!1;pointer={x:-1,y:-1,t:-1e9,over:!1};onAct=()=>{};onTap=()=>{};onJump=()=>{};onRide=()=>{};walking=!1;keys=new Set;down1=new Set;ptrs=new Map;wheelT=-1e9;wheelAxis=null;wheelDead=!1;wheelSum={x:0,y:0};skipLook=0;tapT=-1e9;tapX=0;tapY=0;off=[];constructor(e){this.el=e;let t=(e,t,n,r={})=>{e.addEventListener(t,n,r),this.off.push(()=>e.removeEventListener(t,n,r))};t(e,`pointerdown`,e=>this.down(e)),t(e,`pointermove`,e=>this.move(e)),t(e,`pointerup`,e=>this.up(e)),t(e,`pointercancel`,e=>this.up(e,!0)),t(e,`lostpointercapture`,e=>this.up(e,!0)),t(e,`pointerleave`,()=>{this.pointer.over=!1}),t(e,`contextmenu`,e=>e.preventDefault()),t(e,`dragstart`,e=>e.preventDefault()),t(e,`wheel`,e=>this.wheel(e),{passive:!1}),t(e,`touchstart`,e=>{e.cancelable&&e.preventDefault()},{passive:!1}),t(e,`touchmove`,e=>{e.cancelable&&e.preventDefault()},{passive:!1});let n=1,r=0;t(e,`gesturestart`,e=>{e.preventDefault(),n=e.scale,r=e.rotation},{passive:!1}),t(e,`gesturechange`,t=>{if(t.preventDefault(),!this.enabled||[...this.ptrs.values()].some(e=>e.touch))return;let i=e.getBoundingClientRect(),a=t.clientX-i.left,o=t.clientY-i.top,s=Math.log(t.scale/n),c=(t.rotation-r)*Math.PI/180;n=t.scale,r=t.rotation,this.onAct(`wheel`),this.hands?.wheel(a,o,s,0,!0),Math.abs(c)>5e-4&&this.hands?.twist(a,o,c)},{passive:!1}),t(e,`gestureend`,e=>e.preventDefault(),{passive:!1}),t(window,`keydown`,e=>this.key(e,!0)),t(window,`keyup`,e=>this.key(e,!1)),t(window,`blur`,()=>{this.down1.clear(),this.release()}),t(document,`visibilitychange`,()=>{document.hidden&&this.release()}),t(document,`pointerlockchange`,()=>{if(this.locked=document.pointerLockElement===e,this.skipLook=2,this.locked)for(let e of[...this.ptrs.values()])this.drop(e)}),t(document,`mousemove`,e=>{this.locked&&this.enabled&&(this.skipLook>0?this.skipLook--:Math.abs(e.movementX)>400||Math.abs(e.movementY)>400||(e.movementX||e.movementY)&&(this.onAct(`look`),this.hands?.look(e.movementX,e.movementY)))})}dispose(){this.off.forEach(e=>e()),this.off=[]}release(){this.keys.clear();for(let e of[...this.ptrs.values()])this.drop(e)}setEnabled(e){if(this.enabled=e,e)for(let e of this.down1)this.keys.add(e);e||(this.release(),this.locked&&document.exitPointerLock?.())}settleWheel(){this.wheelDead=!0}pauseWheel(e){this.wheelDead=!0,this.wheelHold=performance.now()+e}wheelHold=0;async lock(){if(this.locked)return!0;if(!this.el.requestPointerLock)return!1;try{return await this.el.requestPointerLock(),!0}catch{return!1}}unlock(){this.locked&&document.exitPointerLock()}held(e){return this.keys.has(e)}axes(){let e=(e,t=``)=>this.keys.has(e)||this.keys.has(t)?1:0,t=e(`KeyD`)-e(`KeyA`),n=e(`KeyW`,`ArrowUp`)-e(`KeyS`,`ArrowDown`),r=e(`KeyE`,`PageUp`)-e(`KeyQ`,`PageDown`),i=e(`ArrowRight`)-e(`ArrowLeft`);return{x:t,z:n,y:r,turn:i,run:this.keys.has(`ShiftLeft`)||this.keys.has(`ShiftRight`),any:!!(t||n||r||i)}}get dragging(){return this.ptrs.size>0}key(e,t){if(e.code===`Space`&&!/^(INPUT|TEXTAREA)$/.test(e.target?.tagName??``)){e.preventDefault(),t&&!e.repeat&&this.enabled&&this.onJump();return}if(e.code===`KeyE`&&this.walking){!t||e.repeat||!this.enabled||e.metaKey||e.ctrlKey||e.altKey||/^(INPUT|TEXTAREA)$/.test(e.target?.tagName??``)||this.onRide();return}if(!t){this.keys.delete(e.code),this.down1.delete(e.code),(e.key===`Meta`||e.key===`Control`)&&(this.keys.clear(),this.down1.clear());return}if(!p7.has(e.code)||e.metaKey||e.ctrlKey||e.altKey||/^(INPUT|TEXTAREA|SELECT)$/.test(e.target?.tagName??``)||this.down1.add(e.code),!p7.has(e.code)||!this.enabled||e.metaKey||e.ctrlKey||e.altKey)return;let n=e.target;n&&(n.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(n.tagName))||(e.code.startsWith(`Shift`)||e.preventDefault(),this.keys.has(e.code)||(this.keys.add(e.code),e.code.startsWith(`Shift`)||this.onAct(`key`)))}at(e){let t=this.el.getBoundingClientRect();return{x:e.clientX-t.left,y:e.clientY-t.top}}down(e){let{x:t,y:n}=this.at(e);if(this.pointer={x:t,y:n,t:e.timeStamp,over:!0},this.wheelDead=!0,!this.enabled)return;if(document.activeElement?.blur?.(),this.locked){e.button===0&&this.onTap({x:this.el.clientWidth/2,y:this.el.clientHeight/2,button:0,touch:!1,locked:!0,double:!1});return}let r=e.pointerType===`touch`,i={id:e.pointerId,touch:r,x:t,y:n,x0:t,y0:n,t0:e.timeStamp,t:e.timeStamp,dx:0,dy:0,turn:!r&&(e.button!==0||e.ctrlKey||e.shiftKey||e.altKey||e.metaKey),moved:!1,button:e.button};if(r||!this.ptrs.size){this.ptrs.set(i.id,i);try{this.el.setPointerCapture(e.pointerId)}catch{}this.onAct(`press`),this.hands?.down(i,[...this.ptrs.values()])}}move(e){let{x:t,y:n}=this.at(e);this.locked||(this.pointer.x=t,this.pointer.y=n,this.pointer.t=e.timeStamp,this.pointer.over=!0);let r=this.ptrs.get(e.pointerId);r&&this.enabled&&(r.dx=t-r.x,r.dy=n-r.y,r.x=t,r.y=n,r.t=e.timeStamp,!r.moved&&Math.hypot(t-r.x0,n-r.y0)>(r.touch?9:4)&&(r.moved=!0),r.dx||r.dy)&&this.hands?.move(r,[...this.ptrs.values()])}up(e,t=!1){let n=this.ptrs.get(e.pointerId);if(!n)return;let r=this.ptrs.size===1;if(n.t=e.timeStamp,this.drop(n),t||n.moved||!r||e.timeStamp-n.t0>400)return;let i=e.timeStamp-this.tapT<330&&Math.hypot(n.x-this.tapX,n.y-this.tapY)<28;this.tapT=i?-1e9:e.timeStamp,this.tapX=n.x,this.tapY=n.y,this.onTap({x:n.x,y:n.y,button:n.button,touch:n.touch,locked:!1,double:i})}drop(e){this.ptrs.delete(e.id),this.hands?.up(e,[...this.ptrs.values()])}wheel(e){if(e.preventDefault(),!this.enabled)return;let t=e.timeStamp-this.wheelT;if(this.wheelT=e.timeStamp,t>160&&(this.wheelAxis=null,this.wheelSum.x=this.wheelSum.y=0,this.wheelDead=!1),this.wheelHold>performance.now()){this.wheelDead=!0;return}if(this.wheelDead)return;let{x:n,y:r}=this.at(e),i=e.deltaMode===1?18:e.deltaMode===2?500:1,a=e.deltaX*i,o=e.deltaY*i;t>160&&this.onAct(`wheel`),e.ctrlKey?this.hands?.wheel(n,r,-V(o,-28,28)*.0125,0,!0):(e.shiftKey&&!a&&(a=o,o=0),this.wheelSum.x+=Math.abs(a),this.wheelSum.y+=Math.abs(o),!this.wheelAxis&&this.wheelSum.x+this.wheelSum.y>6&&(this.wheelAxis=this.wheelSum.x>this.wheelSum.y*1.4?`x`:`y`),this.wheelAxis===`x`?this.hands?.wheel(n,r,0,V(a,-160,160),!1):this.hands?.wheel(n,r,-V(o,-160,160)*.002,0,!1))}},h7=1.68,g7=.3,_7=1.78,e9=.42,t9=3.4,n9=11.5,r9=15,i9=.22,a9=.15,o9=.11,s9=.62,c9=class{s;x=0;y=0;z=0;vx=0;vz=0;vy=0;eye=h7;surface=`grass`;grounded=!0;bob={y:0,x:0,roll:0};bobbing=1;onStep=()=>{};climb=e9;fall=1.05;jump(){this.asked=a9}asked=0;loose=0;leapt=!1;ev=0;slope=0;stride=0;amp=0;dip=0;dv=0;going=0;front=0;hx=0;hz=-1;out={x:0,z:0};constructor(e){this.s=e}place(e,t,n){this.x=e,this.y=t,this.z=n,this.vx=this.vz=this.vy=this.ev=this.slope=this.amp=this.dip=this.dv=this.going=this.front=this.asked=this.loose=0,this.leapt=!1,this.grounded=!0,this.eye=t+h7,this.bob.x=this.bob.y=this.bob.roll=0,this.surface=this.s.surface(e,n,t+e9)}pace={walk:[1.9,2.75],run:[4.6,7.2]};get rise(){return this.slope}get speed(){return Math.hypot(this.vx,this.vz)}step(e,t,n,r){let i=Math.min(1,Math.hypot(t,n));this.going=i>.1?this.going+e:Math.max(0,this.going-e*4);let a=this.pace,o=r?B(a.run[0],a.run[1],H(this.going,.2,2.2)):B(a.walk[0],a.walk[1],H(this.going,1.6,4.5)),s=Math.hypot(t,n)||1,c=Math.max(this.front,this.slope),l=Math.max(-this.front,-this.slope),u=V(Math.min(1-Math.max(0,this.slope)*.5,2/(o*Math.max(c,.01)),2.7/(o*Math.max(l,.01))),.25,1),d=t/s*i*o*u,f=n/s*i*o*u,p=z(e,this.grounded?i>.1?r?.2:.13:.09:i>.1?.4:1.2);this.vx+=(d-this.vx)*p,this.vz+=(f-this.vz)*p,i<.05&&this.speed<.02&&(this.vx=this.vz=0),this.asked-=e,this.loose=this.grounded?0:this.loose+e,this.asked>0&&!this.leapt&&(this.grounded||this.loose<o9)&&(this.asked=0,this.leapt=!0,this.grounded=!1,this.vy=t9*(1+.05*H(this.speed,2.5,5)),this.ev=this.vy);let m=this.x,h=this.z,g=this.speed*e,_=V(Math.ceil(g/.09),1,24),v=e/_;if(g>1e-5||!this.grounded)for(let e=0;e<_;e++)this.advance(v);else this.settle();let y=Math.hypot(this.x-m,this.z-h),b=y/Math.max(e,1e-4);if(this.slip=Math.max(0,this.slip-e),this.jam=i>.1&&b<.2&&this.grounded?this.jam+e:0,b<this.speed*.98){let e=b/Math.max(this.speed,.001),t=Math.max(e,.12);if(y>1e-5){let e=(this.x-m)/y,n=(this.z-h)/y;this.vx=B(this.vx*t,e*b,.6),this.vz=B(this.vz*t,n*b,.6)}else this.vx*=t,this.vz*=t}this.head(e,b,r)}glide(e){this.asked-=e,this.loose=this.grounded?0:this.loose+e,this.asked>0&&!this.leapt&&(this.grounded||this.loose<o9)&&(this.asked=0,this.leapt=!0,this.grounded=!1,this.vy=t9*(.68+.3*H(this.speed,4,15)),this.ev=this.vy);let t=this.x,n=this.z;if(this.speed>1e-4||!this.grounded){let t=Math.max(1,Math.ceil(this.speed*e/.09));for(let n=0;n<t;n++)this.advance(e/t)}else this.settle();this.head(e,Math.hypot(this.x-t,this.z-n)/e,!1,0)}shove(e,t){let n=this.x+e,r=this.z+t;return this.inside(n,r)||this.hit(n,r)>this.hit(this.x,this.z)||this.grounded&&Math.abs(this.ground(n,r)-this.y)>this.climb+.02?!1:(this.x=n,this.z=r,!0)}ground(e,t,n=this.y){return this.s.floor(e,t,n+this.climb+.05)}advance(e){let t=this.vx*e,n=this.vz*e,r=this.x+t,i=this.z+n;if(this.grounded&&!this.open(r,i,t,n)){let e=Math.hypot(t,n),a=!1;for(let o of[.35,-.35,.8,-.8,1.25,-1.25,1.5,-1.5]){let s=Math.cos(o),c=Math.sin(o),l=(t*s-n*c)*s,u=(t*c+n*s)*s;if(this.open(this.x+l,this.z+u,l,u)){r=this.x+l,i=this.z+u,a=e>0;break}}if(e>1e-6&&Math.hypot(r-this.x,i-this.z)<e*.45||!a&&e>1e-6)for(let o of[1,-1]){let s=-n/e*o,c=t/e*o,l=.34;if(!this.hit(this.x+s*l+t/e*.2,this.z+c*l+n/e*.2)&&this.open(this.x+s*e*.6,this.z+c*e*.6,s*e,c*e)){r=this.x+s*e*.6,i=this.z+c*e*.6,a=!0;break}}a||(r=this.x,i=this.z)}let a=this.out;a.x=r,a.z=i,this.s.solids.resolve(a,this.y,g7,_7,this.climb);let o=a.x-r,s=a.z-i,c=Math.hypot(o,s),l=.02+9*e;c>l&&(a.x=r+o/c*l,a.z=i+s/c*l),this.grounded&&c>1e-4&&!this.open(a.x,a.z,a.x-this.x,a.z-this.z)&&(a.x=this.x,a.z=this.z),!this.grounded&&(this.inside(a.x,a.z)||this.hit(a.x,a.z)>this.hit(this.x,this.z))&&(a.x=this.x,a.z=this.z,this.vx*=.5,this.vz*=.5),this.x=a.x,this.z=a.z,this.settle(e)}settle(e=0){let t=this.s.ground.sample(this.x,this.z,this.y+(this.grounded?this.climb+.05:i9));this.surface=t.surface;let n=this.s.ground.map.ready?this.s.ground.map.height(this.x,this.z)-this.y:0;this.grounded&&n>.42&&n<1.35&&!(this.s.ground.map.flags(this.x,this.z)&7)?(this.y+=Math.min(n,3*e+.002),this.surface=t.surface):(this.grounded&&(this.y-t.y>.3?(this.grounded=!1,this.vy=0):this.y=t.y),this.grounded||(this.vy-=(this.vy>0?n9:r9)*e,this.y+=this.vy*e,this.y<=t.y&&this.vy<=0&&(this.leapt=!1,this.vx*=.88,this.vz*=.88,this.dv-=Math.min(1.1,-this.vy*.22),this.y=t.y,this.vy=0,this.grounded=!0,this.onStep(0,3,this.surface))))}hit(e,t){let n=this.s.ground.map;if(!n.ready)return 0;let r=0,i=this.grounded?this.climb+.02:i9;for(let a=0;a<9;a++){let o=a?.24:0,s=a*.7854,c=e+Math.cos(s)*o,l=t+Math.sin(s)*o,u=n.height(c,l)-this.y;(u>i&&u<1.35||n.flags(c,l)&1&&u<.9)&&r++}return r}inside(e,t){let n=this.s.ground.map;if(!n.ready)return!1;let r=(e,t)=>!!(n.flags(e,t)&1)&&n.height(e,t)-this.y<.9&&n.height(e,t)-this.y>-.5;return r(e,t)&&!r(this.x,this.z)}squeeze(e,t){if(this.slip<=0&&this.jam<.3)return!1;let n=this.s.ground.map,r=Math.hypot(e,t);if(!n.ready||r<1e-7)return!1;let i=e/r,a=t/r;for(let e=.04;e<.44;e+=.04){let t=this.x+i*e,r=this.z+a*e,o=n.height(t,r)-this.y;if(n.flags(t,r)&1||!(Math.abs(o)<=this.climb))return!1}return!this.hit(this.x+i*.44,this.z+a*.44)&&(this.slip<=0&&(this.slip=.7),!0)}jam=0;slip=0;open(e,t,n,r){if(this.inside(e,t))return!1;let i=this.hit(e,t);if(i&&i>this.hit(this.x,this.z)&&!this.squeeze(n,r))return!1;let a=this.s.ground.sample(e,t,this.y+this.climb+.05),o=Math.hypot(n,r)||1;if(a.y-this.y>this.climb+.02||a.surface===`water`&&this.surface!==`water`)return!1;let s=this.ground(e+n/o*.45,t+r/o*.45)-this.y;return!(s>(this.climb<.42?.3:s9)||this.y-a.y>this.fall||s<-this.fall&&this.y-this.ground(e+n/o*.9,t+r/o*.9)>this.fall*1.5)}head(e,t,n,r=1){let i=this.speed;i>.15&&(this.hx=this.vx/i,this.hz=this.vz/i);let a=this.y,o=1,s=0,c=0,l=0,u=n?1.15:.66;for(let e=1;e<=4;e++)for(let t of[1,-1]){let n=u*e/4,r=this.ground(this.x+this.hx*n*t,this.z+this.hz*n*t)-this.y,i=(1-.72*e/4)*(1-H(Math.abs(r)-n*.95-.1,0,.35));a+=(r+this.y)*i,o+=i,s+=r*n*t*i,c+=n*n*i,t>0&&e>1&&i>.05&&(l=Math.abs(r/n)>Math.abs(l)?r/n:l)}this.front+=(l-this.front)*z(e,.05);let d=c>.02?s/c:0,f=d-V(d,-.025,.025);this.slope+=(f-this.slope)*z(e,.15);let p=a/o+h7,m=this.slope*t;if(!this.grounded)this.eye+=this.vy*e,this.ev=this.vy;else{let n=Math.max(1,Math.ceil(e/.008)),r=e/n;for(let e=0;e<n;e++)this.ev+=(81*(p-this.eye)+18*(m-this.ev))*r,this.eye+=this.ev*r;t<.01&&Math.abs(p-this.eye)<3e-4&&Math.abs(this.ev)<.002&&(this.eye=p,this.ev=0);let i=this.y+h7-.6,a=this.y+h7+.6;this.eye<i?(this.eye=i,this.ev=Math.max(0,this.ev)):this.eye>a&&(this.eye=a,this.ev=Math.min(0,this.ev))}let h=Math.max(1,Math.ceil(e/.008));for(let t=0;t<h;t++){let t=e/h;this.dv+=(-this.dip*180-this.dv*22)*t,this.dip+=this.dv*t}let g=t<.3?0:t<3?1.3+.34*t:2.32+.09*(t-3),_=!r||t<.3||!this.grounded?0:n?1:V(t/2.2,.3,1);Math.abs(this.dip)<2e-4&&Math.abs(this.dv)<.002&&(this.dip=this.dv=0),this.amp+=(_-this.amp)*z(e,.18),!_&&this.amp<.004&&(this.amp=0);let v=this.stride;this.stride+=g*e,r&&Math.floor(v)!==Math.floor(this.stride)&&this.grounded&&t>.3&&this.onStep(Math.floor(this.stride)&1,t,this.surface);let y=this.amp*this.bobbing,b=H(t,3,6.5),x=this.stride*Math.PI;this.bob.y=-Math.cos(x*2)*B(.0125,.026,b)*y+this.dip*.1,this.bob.x=Math.sin(x)*B(.011,.016,b)*y,this.bob.roll=Math.sin(x)*B(9e-4,.0018,b)*y}},l9=1.56,u9=.55,d9=.2,f9=1.3,p9=7,m9=3.5,h9=[[-11,.45],[11,.45],[-24,.18],[24,.18]].map(([e,t])=>[e*U,t]),g9=class{space;third=!1;extra=0;t=1;goal=m9;out=m9;side=u9;clear=0;settled=!0;turn=!0;c={x:0,y:0,z:0,vy:0};c0={x:0,y:0,z:0};f={x:0,y:0,z:0};o={x:0,y:0,z:0};r={x:0,y:0,z:0};moving=!1;constructor(e){this.space=e}get share(){return rr(this.t)}get busy(){return this.moving||(this.third?this.t<1||!this.settled:this.t>0)}reset(e,t){let n=this.c;n.x=e.x,n.y=e.eye,n.z=e.z,n.vy=0,Object.assign(this.c0,{x:n.x,y:n.y,z:n.z}),this.t=this.third&&!t?1:0,this.out=-1,this.turn=!0,this.side=u9,this.clear=0}zoom(e){this.goal=V(this.goal*Math.exp(-e*.8),f9,p9)}step(e,t){let n=this.c,r=this.c0,i=z(e,.085/(1+Math.max(0,t.speed-4)/6));r.x=n.x,r.y=n.y,r.z=n.z,n.x+=(t.x-n.x)*i,n.z+=(t.z-n.z)*i,n.vy+=(49*(t.eye-n.y)-14*n.vy)*e,n.y+=n.vy*e,Math.abs(t.eye-n.y)>.5&&(n.y=t.eye-Math.sign(t.eye-n.y)*.5),this.moving=Math.hypot(t.x-n.x,t.z-n.z)>.001||Math.abs(t.eye-n.y)>.001}lift=0;gone=!1;free(e,t,n,r,i){this.r.x=t,this.r.y=n,this.r.z=r;let a=this.space.ray(e,this.r,i+d9,.1);return a?Math.max(0,a.distance-d9):i}update(e,t,n,r){this.t=V(this.t+(this.third?e:-e)/.62,0,1);let i=this.share;if(R.on=this.third||this.t>0,!i){R.fade=0,t.x=n.x,t.y=n.eye,t.z=n.z,this.moving=!1;return}this.turn&&(this.turn=!1,R.face=Math.PI-t.yaw);let a=B(this.c0.x,this.c.x,r),o=B(this.c0.y,this.c.y,r),s=B(this.c0.z,this.c.z,r),c=this.goal+this.extra,l=hn(t,this.f),u=Math.cos(t.yaw),d=Math.sin(t.yaw),f=this.o,p=o-1.68,m=this.out;f.x=n.x,f.z=n.z,f.y=p+l9;let h=u9*(m<0?1:H(m,.3,2.2)),g=Math.min(h,this.free(f,u,0,d,u9));this.side+=(g-this.side)*(g<this.side?1:z(e,.25));let _=a+u*this.side,v=s+d*this.side,y=.1*c;f.x+=u*this.side,f.z+=d*this.side;let b=this.free(f,-l.x,-l.y,-l.z,c),x=0;if(b<c*.7)for(let e of[.4,.8]){let t=-l.y*c+e,n=Math.hypot(l.x*c,t,l.z*c);if(this.free(f,-l.x*c/n,t/n,-l.z*c/n,n)>b*1.5+.4){x=e;break}}this.lift=m<0?x:this.lift+(x-this.lift)*z(e,.16),this.lift<.001&&(this.lift=0);let S=-l.y*c+this.lift,C=Math.hypot(l.x*c,S,l.z*c),ee=l.x*c/C,w=-S/C,T=l.z*c/C,E=this.lift?this.free(f,-ee,-w,-T,c):b,D=E;for(let[e,t]of h9){let n=Math.cos(e),r=Math.sin(e),i=this.free(f,-(ee*n-T*r),-w,-(ee*r+T*n),c);D=Math.min(D,B(c,i,t))}this.out<0?this.out=D:D<this.out?(this.clear=0,this.out+=(D-this.out)*z(e,.09)):((this.clear+=e)>.2||D-this.out<.25)&&(this.out+=(D-this.out)*z(e,.28)),this.out>E&&(this.out=E),this.settled=Math.abs(this.out-m)<5e-4&&Math.abs(D-this.out)<.01&&Math.abs(x-this.lift)<.01;let te=f.y-w*this.out+y*H(this.out,.8,3)+.42*(1-H(this.out,.5,1.5)),ne=_-ee*this.out,re=v-T*this.out,ie=Math.max(te,this.space.floor(ne,re,te+1.2)+.28),O=ne,k=ie,ae=re;{let e=n.x,t=n.eye-.12,r=n.z,i=ne-e,a=ie-t,o=re-r,s=Math.hypot(i,a,o);if(s>.05){this.o.x=e,this.o.y=t,this.o.z=r;let n=this.free(this.o,i/s,a/s,o/s,s);if(n<s){let c=n/s;O=e+i*c,k=t+a*c,ae=r+o*c,this.out=Math.max(.05,this.out*Math.max(c,.2))}}}let A=this.space.ground.map;if(A.ready)for(let e=0;e<24&&(A.flags(O,ae)&3)==3&&k<A.height(O,ae)+2.4;e++)O+=(n.x-O)*.12,ae+=(n.z-ae)*.12,k+=(n.eye-.05-k)*.12,this.out*=.9;t.x=B(n.x,O,i),t.y=B(n.eye,k,i),t.z=B(n.z,ae,i),R.away=Math.hypot(t.x-n.x,t.y-(p+1.3),t.z-n.z),this.gone=R.away<(this.gone?1.12:.92),R.fade=i<1?H(R.away,.5,.62):V(R.fade+(this.gone?-e:e)/.12,0,1)}wall=(e,t)=>{let n=this.space.ground.map;return n.ready&&!!(n.flags(e,t)&1)};tell(e,t,n,r){R.dt=e,R.x=n.x,R.z=n.z,R.y=r.climb<.2?R.y:n.eye-1.68,R.wall=this.wall,R.ground=r.y,R.climb=r.climb,R.air=!r.grounded,R.vy=r.vy,R.vx=r.vx,R.vz=r.vz,R.slope=r.speed>.2?r.rise:0,R.look=Math.PI-t.yaw,R.up=t.pitch}},_9=38/3.6,eS=60/3.6,tS=1.02,nS=tS/2,rS=.66,iS=9.81,aS=14*U,oS=class{s;on=!1;v=0;yaw=0;steer=0;roll=0;pitch=0;dist=0;push=0;y=0;sway=0;bite=0;rate=0;front=0;rear=0;bumpT=0;constructor(e){this.s=e}stands(e,t,n,r=0){let i=Math.sin(t)*n,a=-Math.cos(t)*n,o=e.x+i*(rS+r),s=e.z+a*(rS+r),c=this.s.ground.map;if(c.ready){let t=c.height(o,s)-e.y;if(t>.165&&t<1.35&&this.edge(e.x,e.z,i,a,rS+r)||c.flags(o,s)&1&&t<.9||e.grounded&&t<-.2&&this.edge(e.x,e.z,i,a,rS+r,-1))return!0}return this.p.x=o,this.p.z=s,this.s.solids.resolve(this.p,e.y,.06,1.2,.165)}p={x:0,z:0};edge(e,t,n,r,i,a=1){let o=this.s.ground.map;for(let s=i;s>.3;s-=.12)if((o.height(e+n*s,t+r*s)-o.height(e+n*(s-.24),t+r*(s-.24)))*a>(a>0?.12:.18))return!0;return!1}free(e,t,n){let r=Math.min(.1,.04+n*.04);for(let i=0;i<n;i+=r)if(this.stands(e,this.yaw,t,i))return Math.max(0,i-r);return 1/0}start(e,t){for(let n=0;n<24;n++){let r=t+Math.ceil(n/2)*(n%2?1:-1)*15*U;if(!this.stands(e,r,1)&&!this.stands(e,r,-1)){t=r;break}}this.on=!0,this.yaw=t,this.v=Math.max(0,e.vx*Math.sin(t)-e.vz*Math.cos(t)),this.steer=this.roll=this.rate=this.push=0,this.y=this.front=this.rear=e.y,this.pitch=0,e.climb=.14,e.fall=.32}stop(e){this.on=!1,e.climb=.42,e.fall=1.05}step(e,t,n,r,i){let a=t.surface===`grass`||t.surface===`dirt`,o=(i?eS:_9)*(a?.92:1)*V(1-1.6*Math.max(0,this.pitch),.45,1),s=this.v,c=0;this.bite=n<0&&this.v>.05?Math.min(1,this.bite+e/.18):0,t.grounded&&(c=n>0?this.v<o?this.v<0?5:7.6*n*(1-(this.v/o)**2*.86):-1.6:n<0?this.v>.05?-9.5*(.35+.65*this.bite):this.v>-1.3?1.6*n:0:-Math.sign(this.v)*Math.min(Math.abs(this.v)/e,.55+.02*this.v*this.v+(a?.7:0)),c-=iS*Math.sin(this.pitch)*.35*(Math.abs(this.v)>.3||n?1:0),n<0&&s>.05&&s+c*e<0&&(c=-s/e)),this.v+=c*e;let l=Math.abs(this.v),u=r*Math.min(38*U,Math.atan(tS*B(4.6,6.4,H(l,4,11))/Math.max(l*l,.3)));this.steer+=(u-this.steer)*z(e,B(.12,.24,H(l,1,14))),t.grounded&&(this.rate=this.v/tS*Math.tan(this.steer));let d=_n(this.yaw+this.rate*e);if(this.stands(t,d,1)&&!this.stands(t,this.yaw,1)||this.stands(t,d,-1)&&!this.stands(t,this.yaw,-1)?(this.rate=0,this.v*=.9):this.yaw=d,this.v){let e=Math.sign(this.v),n=this.free(t,e,Math.abs(this.v)*.1+.05),r=n===0&&this.stands(t,this.yaw,-e);t.climb=r?.42:.14,r&&e<0?this.v=Math.max(this.v,-.9):n<1/0&&(this.v=e*Math.min(Math.abs(this.v),n/.09))}this.roll+=(aS*Math.tanh((Math.atan(this.v*this.rate/iS)*.6+this.sway*.05)/aS)-this.roll)*z(e,.14);let f=Math.sin(this.yaw),p=-Math.cos(this.yaw),m=t.x,h=t.z;if(t.vx=f*this.v,t.vz=p*this.v,t.glide(e),t.grounded){let n=this.stands(t,this.yaw,1,-.05);if(n!==this.stands(t,this.yaw,-1,-.05)){let r=(n?-1:1)*1.6*e;t.shove(f*r,p*r)}}let g=((t.x-m)*f+(t.z-h)*p)/e;l>.05&&Math.abs(g)<l*.9&&(this.v+=(g-this.v)*z(e,.05)),this.dist+=g*e,this.push+=((this.v-s)/e-this.push)*z(e,.1);let _=e=>{let n=this.s.floor(t.x+f*e,t.z+p*e,t.y+.42);return n-t.y>.4?t.y:n},v=z(e,.02/(1+l/4));if(t.grounded){let e=_(nS),n=_(-.51);this.front+=(V(e,t.y-.36,t.y+.4)-this.front)*v,this.rear+=(V(n,t.y-.36,t.y+.4)-this.rear)*v}else this.front=t.y+(this.front-this.rear)*.5*(1-2*e),this.rear=2*t.y-this.front;this.pitch+=(Math.atan((this.front-this.rear)/tS)-this.pitch)*z(e,.05/(1+l/6)),this.bumpT+=l*e;let y=a&&t.grounded?.003*H(l,.5,5)*(Math.sin(this.bumpT*9.1)+.7*Math.sin(this.bumpT*14.7+1.3)):0;this.y=(this.front+this.rear)/2+y}},sS=1/120,cS=-84*U,lS=80*U,uS=class{rig;input;size;body;follow;ride;lens=62;stick=null;onLeave=()=>{};lx=0;ly=0;wx=0;wy=0;turn=0;idle=0;zq=0;back=0;hand=!1;fov=0;pinch=0;was={x:0,z:0,eye:0,bx:0,by:0,roll:0};left=0;fresh=!0;now={x:0,z:0,eye:0,bx:0,by:0,roll:0};constructor(e,t,n,r){this.rig=e,this.input=t,this.size=r,this.body=new c9(n),this.follow=new g9(n),this.ride=new oS(n)}enter(e,t,n,r=!1){this.ride.on&&this.ride.stop(this.body),this.body.place(e,t,n),this.follow.reset(this.body,r),this.fresh=!0,this.rest(),this.fov=this.rig.fov}rest(){this.lx=this.ly=this.wx=this.wy=this.turn=this.zq=this.back=0,this.stick=null,this.hand=!1}get busy(){return this.body.speed>.05||this.wide>.01||this.follow.busy||Math.abs(this.lx)+Math.abs(this.ly)>.001||Math.abs(this.wx)+Math.abs(this.wy)>.001||Math.abs(this.turn)>.001||Math.abs(this.zq)>.001}scooter(){let e=this.ride,t=this.body;if(e.on){e.stop(t);let n=.45;t.vx*=n,t.vz*=n}else t.grounded&&e.start(t,t.speed>.5?Math.atan2(t.vx,-t.vz):this.rig.yaw);return e.on}wide=0;setThird(e){this.follow.third=e,this.body.pace=e?{walk:[1.65,2.05],run:[3.9,4.9]}:{walk:[1.9,2.75],run:[4.6,7.2]}}setLens(e){this.lens=e,this.fov=e,this.zq=0}px(){return 2*Math.tan(this.rig.fov*U/2)/this.size().h}down(e,t){this.wx=this.wy=0,this.idle=1;let{w:n,h:r}=this.size();if(e.touch&&!this.stick&&e.x<n*.42&&e.y>r*.45){this.stick={id:e.id,x:e.x,y:e.y,tx:e.x,ty:e.y};return}let i=t.filter(e=>e.touch&&e.id!==this.stick?.id);this.pinch=i.length===2?Math.hypot(i[0].x-i[1].x,i[0].y-i[1].y):0,this.hand=!0}move(e,t){if(this.stick?.id===e.id){let t=this.stick;t.tx=e.x,t.ty=e.y;let n=Math.hypot(t.tx-t.x,t.ty-t.y);n>76&&(t.x+=(t.tx-t.x)*(1-76/n),t.y+=(t.ty-t.y)*(1-76/n));return}let n=t.filter(e=>e.touch&&e.id!==this.stick?.id);if(n.length===2){let e=Math.hypot(n[0].x-n[1].x,n[0].y-n[1].y);this.pinch>0&&this.wheel(0,0,Math.log(e/this.pinch),0),this.pinch=e;return}let r=this.px()*(e.touch?1.6:1.3)/Math.max(.5,Math.cos(this.rig.pitch));this.lx-=e.dx*r,this.ly+=e.dy*this.px()*(e.touch?1.4:1.2),this.idle=0}up(e,t){this.stick?.id===e.id?this.stick=null:(this.pinch=0,t.some(e=>e.id!==this.stick?.id)||(this.hand=!1,this.idle>.06&&(this.wx=this.wy=0)))}look(e,t){this.idle=0;let n=.00205*(this.rig.fov/62);this.lx+=e*n,this.ly-=t*n,this.wx=this.wy=0}wheel(e,t,n,r){r?this.lx+=r*.0022:this.follow.third?this.follow.zoom(n):(this.zq+=n*.55,n<0&&this.rig.fov>this.lens-1&&this.zq<0?(this.back-=n,this.back>.9&&(this.back=0,this.zq=0,this.onLeave())):n>0&&(this.back=0))}twist(e,t,n){this.lx-=n}aside(e){let t=R.others,n=this.ride,r=this.was,i=.54;n.on&&this.weave(e,n,Math.abs(n.v));let a=e.x-r.x,o=e.z-r.z,s=Math.hypot(a,o);if(s<1e-6)return;let c=!1;for(let e=0;e<t.length;e+=2){let n=r.x-t[e],l=r.z-t[e+1],u=Math.hypot(n,l),d=Math.hypot(n+a,l+o);if(d>=i||d>=u||u<.001)continue;n/=u,l/=u;let f=Math.max(0,-(a*n+o*l)-Math.max(0,u-i)),p=-a*l+o*n;Math.abs(p)>s*.15&&(this.round=Math.sign(p)),a+=n*f-l*this.round*f*.8,o+=l*f+n*this.round*f*.8,c=!0}if(!c)return;let l=e.x,u=e.z;e.x=r.x,e.z=r.z;let d=!0;for(let e=0;e<t.length;e+=2){let n=Math.hypot(r.x-t[e],r.z-t[e+1]),i=Math.hypot(r.x+a-t[e],r.z+o-t[e+1]);i<.52&&i<n&&(d=!1)}d&&e.shove(a,o)||(e.vx*=.85,e.vz*=.85,n.on&&(n.v*=.9)),Math.hypot(e.x-l,e.z-u)>.3&&(e.x=l,e.z=u)}round=1;weave(e,t,n){let r=R.others,i=0,a=!1;if(n>1.5){let o=Math.sign(t.v),s=Math.sin(t.yaw)*o,c=-Math.cos(t.yaw)*o;for(let t=0;t<r.length;t+=2){let o=r[t]-e.x,l=r[t+1]-e.z,u=o*s+l*c,d=-o*c+l*s,f=Math.abs(d);u<-.2||u>n*.9+1||f>.95||(i-=(d<0?-1:1)*Math.min(4.5,(.95-f)/Math.max(u/n,.12)),f<.4&&u<n*.3+.9&&(a=!0))}i=V(i,-4.5,4.5)*o,a&&n>2&&(t.v-=Math.sign(t.v)*14*sS)}t.sway+=(i-t.sway)*z(sS,.07),Math.abs(t.sway)>.02&&e.shove(Math.cos(t.yaw)*t.sway*sS,Math.sin(t.yaw)*t.sway*sS)}update(e){let t=this.rig,n=this.input.axes();this.idle+=e,this.back=Math.max(0,this.back-e*.5);let r=+this.lx,i=+this.ly;this.lx-=r,this.ly-=i;let a=r,o=i;if(Math.abs(this.lx)+Math.abs(this.ly)<2e-6&&(this.lx=this.ly=0),this.hand&&e>0){let t=z(e,.05);this.wx+=(r/e-this.wx)*t,this.wy+=(i/e-this.wy)*t}else{a+=this.wx*e,o+=this.wy*e;let t=Math.exp(-e/.2);this.wx*=t,this.wy*=t,Math.abs(this.wx)+Math.abs(this.wy)<.002&&(this.wx=this.wy=0)}this.turn+=((this.ride.on?0:n.turn)*82*U-this.turn)*z(e,n.turn?.14:.09),!n.turn&&Math.abs(this.turn)<.001&&(this.turn=0);let s=n.y*45*U*e;t.yaw=_n(t.yaw+a+this.turn*e);let c=this.ride;if(c.on&&(t.yaw=_n(t.yaw+c.rate*e*.8+_n(c.yaw-t.yaw)*z(e,.55)*H(this.idle,.7,1.8)*H(Math.abs(c.v),.4,2))),t.pitch=V(t.pitch+o+s,cS,this.follow.third?42*U:lS),this.zq){let t=Math.abs(this.zq)<.001?this.zq:this.zq*z(e,.09);this.zq-=t,this.fov=V(this.fov*Math.exp(-t),18,this.lens)}this.body.speed>.6&&this.fov<this.lens?this.fov+=(this.lens-this.fov)*z(e,.7):(this.fov>this.lens||this.fov<this.lens&&this.fov>this.lens-.4)&&(this.fov+=(this.lens-this.fov)*z(e,.6)),Math.abs(this.fov-this.lens)<.002&&(this.fov=this.lens),this.wide+=((c.on?10*Math.min(1,Math.abs(c.v)/16.7)**1.2:0)-this.wide)*z(e,.5),this.wide<.001&&(this.wide=0),t.fov=this.fov+this.wide;let l=n.x,u=n.z,d=n.run,f=this.stick;if(f){let e=(f.tx-f.x)/58,t=(f.y-f.ty)/58,n=Math.hypot(e,t),r=n<.14?0:H(n,.1,1);n>0&&(l+=e/n*r,u+=t/n*r),d||=n>1.24}let p=Math.cos(t.yaw),m=Math.sin(t.yaw),h=this.body,g=this.was,_=()=>{g.x=h.x,g.z=h.z,g.eye=h.eye,g.bx=h.bob.x,g.by=h.bob.y,g.roll=h.bob.roll};for(this.fresh&&(this.fresh=!1,this.left=0,_()),this.left+=e;this.left>=sS;)this.left-=sS,_(),c.on?c.step(sS,h,V(u,-1,1),V(l+n.turn,-1,1),d):h.step(sS,p*l+m*u,m*l-p*u,d),this.aside(h),this.follow.step(sS,h);let v=this.left/sS,y=this.now;y.x=B(g.x,h.x,v),y.z=B(g.z,h.z,v),y.eye=B(g.eye,h.eye,v),y.bx=B(g.bx,h.bob.x,v),y.by=B(g.by,h.bob.y,v),y.roll=B(g.roll,h.bob.roll,v),this.follow.extra+=((c.on?.35+1.1*Math.min(1,Math.abs(c.v)/16.7):0)-this.follow.extra)*z(e,.45),this.follow.update(e,t,y,v),this.follow.tell(e,t,y,h),R.ride=c.on?c:null,c.on&&(R.y=c.y)}},dS=class{camera;space;rig={x:0,y:300,z:0,yaw:0,pitch:0,fov:50};mode=`fly`;input;fly;walk;onMode=()=>{};onTap=()=>{};onHour=()=>{};lockOnClick=!0;groundFov=62;still=matchMedia(`(prefers-reduced-motion: reduce)`).matches;run=null;base=`fly`;last=new Float64Array(8);vel={x:0,y:0,z:0,yaw:0,pitch:0};off={x:0,y:0,z:0,yaw:0,pitch:0,t:1,T:1};constructor(e,t,n,r){this.camera=e,this.space=n,this.input=new m7(t),this.fly=new f7(this.rig,this.input,n,r),this.walk=new uS(this.rig,this.input,n,()=>r.size()),this.walk.body.bobbing=this.still?0:.4,this.input.hands=this.hands(),this.eyes=r,this.input.onAct=e=>{let t=this.run;t&&(t.then!==`walk`||e===`wheel`)&&this.interrupt(e)},this.input.onTap=e=>{let t=!e.locked&&e.button===0,n=this.mode===`walk`&&!e.touch&&t&&(this.lockOnClick||e.double);this.onTap(e),n?this.input.lock():this.mode===`fly`&&t&&e.double&&this.approach(e.x,e.y)},this.input.onJump=()=>this.jump(),this.input.onRide=()=>this.scooter(),this.fly.onGround=()=>{this.land(),this.input.pauseWheel(900)},document.addEventListener(`pointerlockchange`,()=>{this.mode!==`walk`&&this.input.unlock()})}eyes;get now(){return this.base===`walk`?this.walk:this.fly}hands(){let e=this;return{down:(t,n)=>e.now.down(t,n),move:(t,n)=>e.now.move(t,n),up:(t,n)=>{e.now.up(t,n)},look:(t,n)=>e.now.look(t,n),wheel:(t,n,r,i,a)=>e.now.wheel(t,n,r,i,a),twist:(t,n,r)=>e.now.twist(t,n,r)}}get moving(){return!!this.run||this.off.t<this.off.T||(this.base===`walk`?this.walk.busy:this.fly.busy)||this.input.axes().any||this.input.dragging}get flying(){return!!this.run}update(e){let t=this.camera,n=this.last;if((t.position.x!==n[0]||t.position.y!==n[1]||t.position.z!==n[2]||t.quaternion.x!==n[3]||t.quaternion.y!==n[4]||t.quaternion.z!==n[5]||t.quaternion.w!==n[6]||t.fov!==n[7])&&this.adopt(),e<=0)return;e=this.even(e);let r=this.rig,i=r.x,a=r.y,o=r.z,s=r.yaw,c=r.pitch,l=0,u=0,d=0;if(this.run)this.play1(e);else if(this.base===`walk`){this.walk.update(e);let t=this.walk.now,n=1-this.walk.follow.share;l=t.roll*n,u=t.bx*n,d=t.by*n}else this.fly.update(e);let f=this.run?1:z(e,.05),p=this.vel;p.x+=((r.x-i)/e-p.x)*f,p.y+=((r.y-a)/e-p.y)*f,p.z+=((r.z-o)/e-p.z)*f,p.yaw+=(_n(r.yaw-s)/e-p.yaw)*f,p.pitch+=((r.pitch-c)/e-p.pitch)*f;let m=this.off;if(m.t<m.T){m.t+=e;let t=1-rr(m.t/m.T);this.write({x:r.x+m.x*t,y:r.y+m.y*t,z:r.z+m.z*t,yaw:r.yaw+m.yaw*t,pitch:r.pitch+m.pitch*t,fov:r.fov},l,u,d)}else this.write(r,l,u,d)}past=[];debt=0;even(e){let t=this.past;if(e>.09)return t.length=0,this.debt=0,e;t.push(e),t.length>9&&t.shift();let n=t.reduce((e,t)=>e+t,0)/t.length;this.debt+=e-n;let r=V(this.debt*.12,-n*.1,n*.1);return this.debt-=r,n+r}write(e,t=0,n=0,r=0){er(this.camera,e,t,n,r);let i=this.camera,a=this.last;a[0]=i.position.x,a[1]=i.position.y,a[2]=i.position.z,a[3]=i.quaternion.x,a[4]=i.quaternion.y,a[5]=i.quaternion.z,a[6]=i.quaternion.w,a[7]=i.fov}adopt(){this.camera.updateMatrixWorld(),Object.assign(this.rig,gn(this.camera,this.rig.yaw)),this.end(!1),this.off.t=this.off.T,this.fly.rest(),this.walk.rest();let e=this.rig,t=e.y-this.space.floor(e.x,e.z,e.y+.3);t>.9&&t<2.6?(this.base=`walk`,this.walk.enter(e.x,e.y-t,e.z),this.walk.lens=V(e.fov,40,75),this.walk.body.eye=e.y):this.base=`fly`,this.setName(this.base),this.write(e)}setName(e){this.input.walking=e===`walk`,e!==this.mode&&(this.mode=e,e!==`walk`&&this.walk.ride.on&&this.walk.scooter(),e!==`walk`&&this.input.unlock(),this.onMode(e))}play1(e){let t=this.run;t.t=Math.min(t.t+e,t.flight.duration);let n=t.flight.at(t.t),r=this.rig,i=t.blend>0?1-rr(t.t/t.blend):0,a=.4*(1-Math.exp(-t.t/.4))*(1-rr(t.t/Math.min(t.flight.duration,2.5))),o=t.v;if(r.x=n.x+t.from.x*i+o.x*a,r.y=n.y+t.from.y*i+o.y*a,r.z=n.z+t.from.z*i+o.z*a,r.yaw=_n(n.yaw+t.from.yaw*i+o.yaw*a),r.pitch=n.pitch+t.from.pitch*i+o.pitch*a,r.fov=n.fov+t.from.fov*i,!t.track&&t.t<t.flight.duration){let e=this.space.floor(r.x,r.z,r.y+1.2)+1.62;r.y<e&&(r.y=e)}n.hour!==void 0&&this.onHour(n.hour),t.onTime?.(t.t),t.t>=t.flight.duration&&this.run===t&&(this.handOver(t.then,!1),this.finish(t,!0))}finish(e,t){this.run===e&&(this.run=null),e.done(t)}end(e){let t=this.run;t&&(this.run=null,t.done(e))}start(e,t={}){this.end(!1),this.input.settleWheel(),this.off.t=this.off.T,this.fly.rest();let n=e.at(0),r=this.rig,i={x:r.x-n.x,y:r.y-n.y,z:r.z-n.z,yaw:_n(r.yaw-n.yaw),pitch:r.pitch-n.pitch,fov:r.fov-n.fov},a=Math.hypot(i.x,i.y,i.z),o=t.blend??(a<.001&&Math.abs(i.yaw)<.001?0:a<25?V(.6+a*.06,.6,Math.min(2.2,e.duration*.5)):0);return new Promise(n=>{this.run={flight:e,t:0,done:n,onTime:t.onTime,from:i,blend:o,then:t.then??`auto`,track:!!t.cut,v:t.cut?{x:0,y:0,z:0,yaw:0,pitch:0}:{...this.vel}},this.setName(`path`)})}play(e,t){return this.start(or(e),{onTime:t,blend:0,cut:!0})}approach(e,t){let n=this.eyes.hit(e,t),r=this.rig;if(!n)return;let i=r.x-n.x,a=r.y-n.y,o=r.z-n.z,s=Math.hypot(i,a,o),c=Math.max(.4,Math.min(1,9/s)),l={x:n.x+i*c,y:n.y+a*c,z:n.z+o*c};l.y=Math.max(l.y,this.space.floor(l.x,l.z,l.y+2)+2.5),this.travel(l,V(.5+s*.0012,.5,1.3),`fly`)}stop(){this.run&&this.interrupt(`key`)}interrupt(e){let t=this.run;this.run=null,this.handOver(t.then===`walk`?`auto`:t.then,!0),t.done(!1)}handOver(e,t){let n=this.rig,r=this.space.floor(n.x,n.z,n.y+.3),i=n.y-r,a=this.vel;if(e===`walk`||e===`auto`&&i>.6&&i<3&&Math.hypot(a.x,a.y,a.z)<4.5){let e=n.y;this.base=`walk`,this.walk.enter(n.x,r,n.z,!0),this.walk.body.eye=V(e,r+.6,r+3),t&&(this.walk.body.vx=a.x,this.walk.body.vz=a.z)}else this.base=`fly`,this.fly.enter(t?{x:a.x,y:a.y,z:a.z}:void 0,t?{yaw:a.yaw*.7,pitch:a.pitch*.7}:void 0);this.setName(this.base)}travel(e,t,n=`auto`){let r={...this.rig,...e};return r.yaw=this.rig.yaw+_n(r.yaw-this.rig.yaw),this.still||t===0?(this.place(r),Promise.resolve(!0)):this.start(lr(this.space,{...this.rig},r,t),{then:n,blend:0})}place(e){this.end(!1),Object.assign(this.rig,e),this.write(this.rig),this.adopt()}setFov(e){this.rig.fov=e,this.walk.setLens(e)}setMode(e,t){if(e===`walk`){if(this.base===`walk`&&!this.run)return;this.land(t)}else{if(this.base===`fly`&&!this.run)return;this.lift(t)}}land(e){let t={...this.rig},n=t.y-this.space.floor(t.x,t.z,t.y+.5),r=hn(t,{x:0,y:0,z:0}),i=t.x+this.vel.x*.35,a=t.z+this.vel.z*.35;if(n>7){let e=this.eyes.centre(),o=e?Math.hypot(e.x-t.x,e.z-t.z):1/0,s=e&&o<700?o:V(n*1.6,0,160),c=V(s*.12,0,14),l=Math.hypot(r.x,r.z)||1;i+=r.x/l*Math.max(0,s-c),a+=r.z/l*Math.max(0,s-c)}let o=this.space.stand(i,a,90)??this.space.stand(t.x,t.z,200)??{x:i,y:this.space.floor(i,a),z:a},s={x:o.x,y:o.y+h7,z:o.z,yaw:t.yaw,pitch:V(t.pitch,-4*U,14*U),fov:this.walk.lens=this.groundFov};this.still||e===0?(this.end(!1),Object.assign(this.rig,s),this.base=`walk`,this.walk.enter(o.x,o.y,o.z),this.setName(`walk`),this.write(this.rig)):this.start(lr(this.space,t,s,e),{then:`walk`,blend:0})}lift(e){let t={...this.rig},n=Math.cos(t.yaw),r=Math.sin(t.yaw),i=t.x-r*26,a=t.z+n*26,o=Math.max(this.space.crest(i,a)+6,this.space.crest(t.x,t.z)+5,t.y+24);this.travel({x:i,z:a,y:o,pitch:-Math.atan2(o-t.y-2,52),fov:52},e,`fly`)}scooter(){this.mode===`walk`&&this.walk.scooter()}jump(){this.mode===`walk`&&this.walk.body.jump()}get third(){return this.walk.follow.third}setThird(e){this.walk.setThird(e)}reset(){this.input.release(),this.adopt()}},fS=class{ground;solids;top;constructor(e,t){this.ground=e,this.solids=t}async loadMap(e){let t=await e.json(`nav/quad.json`);await this.ground.map.load(t,await e.bin(`nav/quad.bin.z?`+t.v))}async load(e){let t=await e.bin(`nav/top.bin`),n=new DataView(t);if(n.getUint32(0,!0)!==0x504f5446)throw Error(`nav/top.bin: bad magic`);let r=n.getUint16(4,!0),i=n.getUint16(6,!0);this.top={w:r,h:i,x0:n.getFloat32(8,!0),z0:n.getFloat32(12,!0),step:n.getFloat32(16,!0),y0:n.getFloat32(20,!0),dy:n.getFloat32(24,!0),d:new Uint16Array(t,28,r*i)}}floor(e,t,n=1/0){return this.ground.sample(e,t,n).y}surface(e,t,n=1/0){return this.ground.sample(e,t,n).surface}crest(e,t){let n=this.top;if(!n)return Math.max(this.floor(e,t),this.roof(e,t,2));let r=Math.floor((e-n.x0)/n.step),i=Math.floor((t-n.z0)/n.step);return r<0||i<0||r>=n.w||i>=n.h?this.floor(e,t)+24:n.y0+n.d[i*n.w+r]*n.dy}roof(e,t,n){let r=-1/0;for(let i of this.solids.near(e,t,n)){let a=this.solids.list[i];a.y1>r&&this.depth(i,e,t)<n&&(r=a.y1)}return r}n={x:0,z:0};depth(e,t,n){let r=this.solids.list[e].poly,i=!1,a=1/0,o=0,s=0;for(let e=0,c=r.length-1;e<r.length;c=e++){let l=r[c][0],u=r[c][1],d=r[e][0]-l,f=r[e][1]-u;r[e][1]>n!=u>n&&t<(l-r[e][0])*(n-r[e][1])/(u-r[e][1])+r[e][0]&&(i=!i);let p=V(((t-l)*d+(n-u)*f)/(d*d+f*f||1),0,1),m=l+d*p,h=u+f*p,g=(t-m)**2+(n-h)**2;g<a&&(a=g,o=m,s=h)}let c=Math.sqrt(a)||1e-6,l=i?-1:1;return this.n.x=(t-o)/c*l,this.n.z=(n-s)/c*l,c*l}ray(e,t,n=6e3,r=0){let i=null,a=(n,r)=>({x:e.x+t.x*n,y:e.y+t.y*n,z:e.z+t.z*n,distance:n,solid:r}),o=0,s=0;for(let r=0;r<400&&o<n;r++){let n=e.x+t.x*o,r=e.y+t.y*o,c=e.z+t.z*o,l=r-this.floor(n,c,r+.5);if(l<=0){let n=s,r=o;for(let i=0;i<14;i++){let i=(n+r)/2;e.y+t.y*i-this.floor(e.x+t.x*i,e.z+t.z*i,e.y+t.y*i+.5)<=0?r=i:n=i}i=a(r,-1);break}if(r>420&&t.y>=0)break;s=o,o+=Math.max(.4+o*.002,l/(Math.max(-t.y,0)+.5)*.8)}let c=this.ground.map,l=Math.min(n,9,i?i.distance:9);if(r&&c.ready){for(let n=.3;n<l;n+=.08)if((c.flags(e.x+t.x*n,e.z+t.z*n)&3)==3){i=a(n,-1);break}}let u=i?i.distance:Math.min(n,3e3),d=Math.hypot(t.x,t.z),f=new Set,p=u,m=-1;for(let n=0;;n+=8){let i=d>1e-6?n/d:0;if(i>p)break;for(let n of this.solids.near(e.x+t.x*i,e.z+t.z*i,8)){if(f.has(n))continue;f.add(n);let i=this.solids.list[n],a=i.poly;if(!(r&&(i.x1-i.x0)*(i.z1-i.z0)<r)){if(t.y<0&&e.y>i.y1){let r=(i.y1-e.y)/t.y;r<p&&this.depth(n,e.x+t.x*r,e.z+t.z*r)<=0&&(p=r,m=n)}for(let r=0,o=a.length-1;r<a.length;o=r++){let s=a[r][0]-a[o][0],c=a[r][1]-a[o][1],l=t.x*c-t.z*s;if(Math.abs(l)<1e-9)continue;let u=a[o][0]-e.x,d=a[o][1]-e.z,f=(u*c-d*s)/l,h=(u*t.z-d*t.x)/l;if(f>0&&f<p&&h>=0&&h<=1){let r=e.y+t.y*f;r>=i.y0&&r<=i.y1&&(p=f,m=n)}}}}if(d<=1e-6)break}return m>=0?a(p,m):i}stand(e,t,n=60,r=1/0){for(let i=0,a=0;i<=n;i+=i<6?.75:2){let n=i===0?1:Math.max(8,Math.ceil(i*6.283/2.5));for(let o=0;o<n;o++,a++){let a=o/n*6.283+i,s=e+Math.cos(a)*i,c=t+Math.sin(a)*i,l=this.ground.sample(s,c,r);if(l.surface===`water`||l.surface===`roof`)continue;let u=.6;if(Math.max(Math.abs(this.floor(s+u,c,l.y+1)-l.y),Math.abs(this.floor(s-u,c,l.y+1)-l.y),Math.abs(this.floor(s,c+u,l.y+1)-l.y),Math.abs(this.floor(s,c-u,l.y+1)-l.y))>.55)continue;let d=!0;for(let e of this.solids.near(s,c,.7)){let t=this.solids.list[e];if(t.y1>l.y+.4&&t.y0<l.y+1.9&&this.depth(e,s,c)<.6){d=!1;break}}if(d)return{x:s,y:l.y,z:c}}}return null}glide(e,t,n,r,i=1.3,a=1.5){let o=Math.hypot(t,n,r),s=V(Math.ceil(o/.7),1,40),c=t/s,l=n/s,u=r/s,d=!1,f=Math.max(.08,o/s*1.05);for(let t=0;t<s;t++){let t=e.y;e.x+=c,e.y+=l,e.z+=u;for(let n=0;n<3;n++){let n=!1;for(let r of this.solids.near(e.x,e.z,i)){let a=this.solids.list[r];if(e.y>=a.y1+i||e.y<=a.y0-i||(a.x1-a.x0)*(a.z1-a.z0)<2)continue;let o=this.depth(r,e.x,e.z);if(o>=i)continue;let s=i-o,p=a.y1+i-e.y,m=e.y-(a.y0-i);if(t>=a.y1+i-.02||p<=s&&p<=m)e.y+=Math.min(p,f);else if(t<=a.y0-i+.02||m<s)e.y-=Math.min(m,f);else{let t=this.n.x,n=this.n.z,r=Math.max(0,-(c*t+u*n)),i=Math.hypot(c-t*-r,u-n*-r);e.x+=t*Math.min(s,f),e.z+=n*Math.min(s,f),r>i*.6&&l>-r*.5&&(e.y+=r*.9)}n=d=!0}if(!n)break}let n=.9,r=e.y+.6,o=a-.3,s=Math.max(this.floor(e.x,e.z,r)+a,this.floor(e.x+n,e.z,r)+o,this.floor(e.x-n,e.z,r)+o,this.floor(e.x,e.z+n,r)+o,this.floor(e.x,e.z-n,r)+o);e.y<s&&(e.y=Math.min(s,e.y+Math.max(f,.5)),e.y<s-1.1&&(e.y=s-1.1),d=!0)}return d}},pS=32,mS=22,hS=16,gS=class{r;space;el;grid=new Float32Array(672).fill(1/0);centre=null;under=null;underAt={x:-1,y:-1};fresh=0;rt=new j(pS,mS,{type:E,format:pe,minFilter:T,magFilter:T,depthBuffer:!1});mat=new he({uniforms:{tDepth:{value:null},uPtr:{value:new ft(-1,-1)},uRes:{value:new ft(1,1)}},vertexShader:`void main(){ gl_Position = vec4(position.xy, 0., 1.); }`,fragmentShader:`uniform highp sampler2D tDepth; uniform vec2 uPtr, uRes;
      void main(){ ivec2 p = ivec2(gl_FragCoord.xy); vec2 uv;
        if (p.y == 0) { int k = p.x % ${hS}; float a = float(k) * 2.39996, r = sqrt(float(k) / 15.) * 7.; uv = (p.x < ${hS} ? uPtr : vec2(.5)) + vec2(cos(a), sin(a)) * r / uRes; }
        else uv = (vec2(p.x, p.y - 1) + .5) / vec2(${pS}., 21.);
        gl_FragColor = vec4(uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1. ? 0. : texture2D(tDepth, uv).r, 0., 0., 1.); }`,depthTest:!1,depthWrite:!1,blending:0});scene=new ae;cam=new ie(-1,1,1,-1,0,1);ring=[];next=0;data=new Float32Array(2816);v=new N;constructor(e,t,n){this.r=e,this.space=t,this.el=n;let r=new M(new un(2,2),this.mat);r.frustumCulled=!1,this.scene.add(r);let i=e.getContext();for(let e=0;e<3;e++){let e=i.createBuffer();i.bindBuffer(i.PIXEL_PACK_BUFFER,e),i.bufferData(i.PIXEL_PACK_BUFFER,11264,i.STREAM_READ),this.ring.push({buf:e,sync:null,inv:new sn,cam:new sn,px:-1,py:-1,t:0})}i.bindBuffer(i.PIXEL_PACK_BUFFER,null)}draw(e,t,n){let r=this.mat.uniforms,i=e.image;r.tDepth.value=e,r.uPtr.value.set(t/this.el.clientWidth,1-n/this.el.clientHeight),r.uRes.value.set(i?.width||1280,i?.height||720);let a=this.r.getRenderTarget(),o=this.r.autoClear;this.r.autoClear=!1,this.r.setRenderTarget(this.rt),this.r.render(this.scene,this.cam),this.r.autoClear=o,this.r.setRenderTarget(a)}beat=0;rest=0;after(e,t,n,r){if(!e)return;let i=performance.now(),a=this.r.getContext();for(let e=1;e<=this.ring.length;e++){let t=this.ring[(this.next+e)%this.ring.length];if(!t.sync)continue;if(i-t.t>600){a.deleteSync(t.sync),t.sync=null;continue}let n=a.clientWaitSync(t.sync,0,0);(n===a.ALREADY_SIGNALED||n===a.CONDITION_SATISFIED)&&(a.deleteSync(t.sync),t.sync=null,a.bindBuffer(a.PIXEL_PACK_BUFFER,t.buf),a.getBufferSubData(a.PIXEL_PACK_BUFFER,0,this.data),a.bindBuffer(a.PIXEL_PACK_BUFFER,null),this.take(t))}if(this.beat++%4||this.rest>performance.now())return;let o=this.ring[this.next];if(o.sync)return;this.next=(this.next+1)%this.ring.length,this.draw(e,n,r),o.inv.copy(t.projectionMatrixInverse),o.cam.copy(t.matrixWorld),o.px=n,o.py=r,o.t=i;let s=this.r.getRenderTarget();this.r.setRenderTarget(this.rt),a.bindBuffer(a.PIXEL_PACK_BUFFER,o.buf),a.readPixels(0,0,pS,mS,a.RGBA,a.FLOAT,0),a.bindBuffer(a.PIXEL_PACK_BUFFER,null),o.sync=a.fenceSync(a.SYNC_GPU_COMMANDS_COMPLETE,0),this.r.setRenderTarget(s)}take(e){let t=this.data,n=this.el.clientWidth,r=this.el.clientHeight;this.under=e.px<0?null:this.group(t,0,e.px/n,1-e.py/r,e),this.underAt.x=e.px,this.underAt.y=e.py,this.centre=this.group(t,hS,.5,.5,e);for(let n=1,r=0;n<mS;n++)for(let i=0;i<pS;i++,r++){let a=t[(n*pS+i)*4];if(a<=0){this.grid[r]=1/0;continue}let o=this.v.set((i+.5)/pS*2-1,(n-.5)/21*2-1,a,1).applyMatrix4(e.inv);this.grid[r]=-o.z/o.w}this.fresh=performance.now()}world(e,t,n,r,i){let a=this.v.set(e*2-1,t*2-1,n,1).applyMatrix4(r),o=a.w;a.set(a.x/o,a.y/o,a.z/o,1);let s=Math.hypot(a.x,a.y,a.z);return a.applyMatrix4(i),{x:a.x,y:a.y,z:a.z,distance:s}}group(e,t,n,r,i){let a=[];for(let n=0;n<hS;n++){let r=e[(t+n)*4];r>0&&a.push(r)}return a.length<3?null:(a.sort((e,t)=>t-e),this.world(n,r,a[Math.floor(a.length*.4)],i.inv,i.cam))}at(e,t,n,r,i=!1){if(r){let a=this.r.getContext(),o=this.data;this.draw(r,e,t);let s=this.r.getRenderTarget();this.r.setRenderTarget(this.rt),a.readPixels(0,0,pS,1,a.RGBA,a.FLOAT,o),this.r.setRenderTarget(s);let c=e/this.el.clientWidth,l=1-t/this.el.clientHeight,u={inv:n.projectionMatrixInverse,cam:n.matrixWorld};return i&&o[0]>0?this.world(c,l,o[0],u.inv,u.cam):this.group(o,0,c,l,u)}let a=n.position,o=new I(e/this.el.clientWidth*2-1,1-t/this.el.clientHeight*2,.5).unproject(n).sub(a).normalize();return this.space.ray(a,o)}};function _S(e,t){let n=null,r=1/0;for(let i of e){let e=1/0;if(i.poly){if(t.y<(i.y0??-1e9)-1.5||t.y>(i.y1??1e9)+1.5||!eC(i.poly,t.x,t.z,1.2))continue;let n=0;for(let e=0,t=i.poly.length-1;e<i.poly.length;t=e++)n+=i.poly[t][0]*i.poly[e][1]-i.poly[e][0]*i.poly[t][1];e=Math.abs(n)/2*Math.max(1,(i.y1??20)-(i.y0??0))}else{let n=i.box??(i.object?i.box=new tn().setFromObject(i.object):null);if(!n||t.x<n.min.x-.6||t.x>n.max.x+.6||t.y<n.min.y-1||t.y>n.max.y+1||t.z<n.min.z-.6||t.z>n.max.z+.6)continue;e=(n.max.x-n.min.x)*(n.max.y-n.min.y)*(n.max.z-n.min.z)}e<r&&(r=e,n=i)}return n}function eC(e,t,n,r){let i=!1;for(let a=0,o=e.length-1;a<e.length;o=a++){let[s,c]=e[o],[l,u]=e[a],d=l-s,f=u-c;u>n!=c>n&&t<(s-l)*(n-u)/(c-u)+l&&(i=!i);let p=Math.min(1,Math.max(0,((t-s)*d+(n-c)*f)/(d*d+f*f||1)));if((t-s-d*p)**2+(n-c-f*p)**2<r*r)return!0}return i}function tC(e,t){let n=t>=1?36/t:36;return L.radToDeg(2*Math.atan(n/2/e))}function nC(e,t,n=2){let r=Math.floor((t.w-1)/n)+1,i=Math.floor((t.h-1)/n)+1,a=new Float32Array(r*i*3),o=new Uint32Array((r-1)*(i-1)*6);for(let e=0,o=0;e<i;e++)for(let i=0;i<r;i++,o+=3)a[o]=t.x0+(i*n+.5)*t.res,a[o+1]=t.data[e*n*t.w+i*n],a[o+2]=t.zN+(e*n+.5)*t.res;for(let e=0,t=0;e<i-1;e++)for(let n=0;n<r-1;n++){let i=e*r+n;o[t++]=i,o[t++]=i+r,o[t++]=i+1,o[t++]=i+1,o[t++]=i+r,o[t++]=i+r+1}let s=new rn;s.setAttribute(`position`,new _t(a,3)),s.setIndex(new _t(o,1)),s.computeVertexNormals();let c=new M(s,e.shade(new ue({color:new F(.1,.12,.06),roughness:.95})));return c.name=`grey-terrain`,c.receiveShadow=!0,c.castShadow=!0,c}async function rC(e){let t=await e.assets.json(`greybox.json`),n=[];for(let r of t){let t=r.p.map(([e,t])=>new ft(e,t));k.isClockWise(t)&&t.reverse();for(let e=0;e<t.length;e++){let i=t[e],a=t[(e+1)%t.length],o=r.g-1;n.push(i.x,o,-i.y,a.x,o,-a.y,a.x,r.t,-a.y,i.x,o,-i.y,a.x,r.t,-a.y,i.x,r.t,-i.y)}for(let[e,i,a]of k.triangulateShape(t,[]))for(let o of[t[e],t[i],t[a]])n.push(o.x,r.t,-o.y);e.addCollider({poly:t.map(e=>[e.x,-e.y]),y0:r.g-2,y1:r.t})}let r=new rn;r.setAttribute(`position`,new ln(n,3)),r.computeVertexNormals();let i=new M(r,e.shade(new ue({color:new F(.32,.3,.27),roughness:.9})));return i.name=`grey-buildings`,i.castShadow=i.receiveShadow=!0,i}lt.prototype.updateProjectionMatrix??=function(){};var iC=()=>new Promise(e=>{let t=new MessageChannel;t.port1.onmessage=()=>{t.port1.close(),e()},t.port2.postMessage(0)}),aC=/(^|\/)(bridges|gorge|town|water)\.ts$/,oC=/(^|\/)(valley)\.ts$/,sC=class{el;flags=new URLSearchParams(location.search);scene=new ae;camera=new oe(50,1,.1,12e4);renderer;assets;ground=new fr;colliders=new pr;pickables=[];events=new mr;globals;ctx;sky;light;shadows;pipeline;quality;uploads;hidden;modules=new Map;state={hour:16.9,season:`autumn`,quality:`high`,view:``};clock;space;controls;probe;get weather(){return this.clock.weather}target=new I(0,250,0);still=null;shot;driven=!0;last=0;pageMs=0;fps=0;grey=[];worldDone=!1;beat=0;beat2=0;quiet=!1;home=`signature`;onPart=()=>{};constructor(e){this.el=e,this.shot=this.flags.has(`shot`),this.driven=!this.shot||this.flags.has(`drive`);let t=this.renderer=new i({antialias:!1,alpha:!1,depth:!1,stencil:!1,powerPreference:`high-performance`,reversedDepthBuffer:!0,preserveDrawingBuffer:this.shot});t.shadowMap.enabled=!0,t.shadowMap.type=1,t.info.autoReset=!1,t.toneMapping=0,e.appendChild(t.domElement),this.assets=new u(t),this.globals={uTime:{value:0},uSunDir:{value:new I(0,1,0)},uSunE:{value:new F(1,1,1)},uSkyE:{value:new F(.2,.2,.3)},uMoonDir:{value:new I(0,1,0)},uNight:{value:0},uDusk:{value:0},uSeason:{value:new N(0,0,1,0)},uLeaf:{value:1},uSnow:{value:0},uWet:{value:0},uWind:{value:new I(.7,0,.25)},uNits:{value:1/3e4},uMove:{value:0},uSharp:{value:1},uMe:{value:new I},uFrame:{value:0}},this.light=ii(this.globals,{nits:this.globals.uNits});let n=t.shadowMap.render;this.shadows=new v(t,this.globals),ar(()=>import(`./still-D2cdDLaf.js`).then(e=>{this.still=new e.Still(this,n)}),__vite__mapDeps([0,1,2,3])).catch(e=>console.warn(`[still]`,e));let{shade:r}=ta(this.globals,this.light.uniforms,this.shadows.uniforms,()=>this.sky.clouds.shadow);this.hidden=new _5(t,this.scene,this.camera),this.hidden.on=!this.flags.has(`nohide`),this.uploads=new _(t),this.uploads.add(this.light.uniforms),this.uploads.add(this.shadows.uniforms),this.scene.matrixWorldAutoUpdate=!1,t.debug.checkShaderErrors=this.shot,this.pipeline=new s5(t,this.globals),this.quality=new p5(t,this.shadows),this.quality.adaptive=!this.shot&&!this.flags.has(`aascale`),this.flags.has(`aascale`)||this.quality.attach(this.pipeline.aa),this.flags.has(`quality`)||(this.quality.apply2=e=>{e.q!==this.state.quality&&(this.state.quality=e.q,this.adapt=[...[...this.modules.values()].filter(e=>e.state===`ready`).map(e=>()=>e.mod?.setQuality?.(this.state.quality,this.ctx)),()=>this.events.emit(`quality`,this.state.quality)]),this.shadows.pace=e.shadows,e.out!==this.quality.output&&!this.flags.has(`dpr`)&&(this.quality.output=e.out,this.resize())}),this.quality.arriving=()=>this.assets.pending>0||this.adapt.length>0,this.sky=new ox(t,this.scene,this.globals),this.scene.remove(this.sky.sun,this.sky.sun.target);let a=this;this.ctx={prepare:(...e)=>this.prepare(e),scene:this.scene,camera:this.camera,renderer:t,globals:this.globals,get quality(){return a.state.quality},flags:this.flags,assets:this.assets,shade:r,heightAt:(e,t,n)=>this.ground.sample(e,t,n).y,surfaceAt:(e,t)=>this.ground.sample(e,t).surface,addGround:(e,t)=>this.ground.add(e,t),addCollider:e=>this.colliders.add(e),addPickable:e=>{this.pickables.push(e)},on:(e,t)=>{this.events.on(e,t)},emit:(e,t)=>this.events.emit(e,t)},this.clock=new c7(this.globals),this.clock.onChange=(e,t)=>{e===`time`?this.state.hour=t:e===`season`&&(this.state.season=t),this.events.emit(e,t)},this.space=new fS(this.ground,this.colliders),this.probe=new gS(t,this.space,t.domElement);let o={size:()=>({w:Math.max(1,e.clientWidth),h:Math.max(1,e.clientHeight)}),hit:(e,t)=>this.surface(e,t),centre:()=>this.surface(e.clientWidth/2,e.clientHeight/2)},s=this.controls=new dS(this.camera,t.domElement,this.space,o);s.onMode=e=>this.events.emit(`mode`,e),s.onTap=e=>this.events.emit(`tap`,e),s.onHour=e=>this.clock.setHour(e),s.walk.body.onStep=(e,t,n)=>this.events.emit(`step`,{foot:e,speed:t,surface:n}),new ResizeObserver(()=>this.resize()).observe(e),this.resize()}resize(){let e=Math.max(1,this.el.clientWidth),t=Math.max(1,this.el.clientHeight),n=+(this.flags.get(`dpr`)??Math.min(devicePixelRatio,this.quality?.output??1.5));this.renderer.setPixelRatio(n),this.renderer.setSize(e,t,!1);let r=this.renderer.getDrawingBufferSize(new ft);this.pipeline.setSize(r.x,r.y),this.camera.aspect=e/t,this.camera.updateProjectionMatrix()}async start(e){let t=this.flags;if(this.covered=this.quiet&&!t.has(`covered`),await ir(this.assets).then(e=>this.ground.lite.from(e)).catch(()=>this.assets.bin(`terrain-lite.bin`).then(e=>this.ground.lite.parse(e))).catch(e=>console.warn(e.message)),h(this.ctx,2e3).then(()=>this.space.load(this.assets)).catch(e=>console.warn(e.message)),h(this.ctx,2600).then(()=>this.sky.atm?.rest?.(this.renderer)).catch(e=>console.warn(`[sky] `+e.message)),t.has(`nomap`)||this.space.loadMap(this.assets).catch(e=>console.warn(`[walk map] `+e.message)),this.setSeason(t.get(`season`)??`autumn`),this.setHour(+(t.get(`hour`)??16.9)),this.setQuality(t.get(`quality`)??`high`),this.setWeather(t.get(`weather`)??`fair`),this.quality.start(),this.assets.lean=this.quality.rung>2,await this.assets.findFirsts(),t.has(`snow`)&&this.setSnow(+t.get(`snow`)),this.setView(t.get(`view`)??this.home),this.shot||(this.last=performance.now(),this.renderer.setAnimationLoop(e=>{if(e-this.last<14)return;let t=Math.min(.1,(e-this.last)/1e3);if(this.last=e,this.paused||this.quiet&&!this.worldDone&&++this.beat%(this.flags.has(`covered`)?15:3))return;this.fps+=((t>0?1/t:0)-this.fps)*.05,this.worldDone&&!this.quiet&&this.controls.input.enabled&&!document.hidden&&!this.still?.state.active&&this.quality.tick(t);let n=performance.now();this.frame(t),this.pageMs+=(performance.now()-n-this.pageMs)*.1})),this.shadows.sample,this.covered){let e=this.renderer,t=e.getRenderTarget();try{this.pipeline.warm(this.sky)}catch(e){console.warn(`[engine] warm-up`,e)}finally{e.setRenderTarget(t)}}this.light.load(this.assets);let n=t.get(`only`)?.split(`,`).filter(Boolean),r=t.get(`skip`)?.split(`,`)??[],i=(e,t=this.ctx)=>Promise.all(e.map(async([e,i])=>{let a=e.replace(/^.*\//,``).replace(/\.ts$/,``);if(n&&!n.includes(a)||r.includes(a)){this.modules.set(a,{state:`skipped`,progress:1});return}let o={state:`loading`,progress:0},s=performance.now();try{let e=(await i()).default;if(typeof e?.load!=`function`)return;this.modules.set(a,o),o.mod=e,await e.load(t,e=>{o.progress=e,this.onPart(a,e),this.events.emit(`progress`,this.progress())}),e.setQuality?.(this.state.quality,t),o.state=`ready`,t===this.ctx&&this.order()}catch(e){this.modules.set(a,o),o.state=`error`,o.error=String(e?.stack??e),console.error(`[world/${a}]`,e)}o.progress=1,o.ms=Math.round(performance.now()-s),this.onPart(a,1)})),a=Object.entries(e),o=this.quiet&&!t.has(`view`),s=o?a.filter(([e])=>oC.test(e)):[],c=o?a.filter(([e])=>aC.test(e)):[];for(let[e]of[...s,...c])this.modules.set(e.replace(/^.*\//,``).replace(/\.ts$/,``),{state:`loading`,progress:0});await i(a.filter(e=>!c.includes(e)&&!s.includes(e))),await this.greyWorld(),t.has(`lab`)&&(await ar(async()=>{let{default:e}=await import(`./shadows-lab-BFEGQ1ke.js`);return{default:e}},__vite__mapDeps([4,2]))).default(this.ctx),this.worldDone=!0,performance.mark(`start: world here`),this.shot||this.warmUp(),performance.mark(`start: shaders ordered`),this.events.emit(`ready`),this.drawn(2).then(async()=>{(this.quiet||c.length)&&await this.calm(),this.assets.release(),this.events.emit(`near`),s.length&&(await new Promise(e=>setTimeout(e,500)),await this.behind(e=>i(s,e))),c.length&&(await this.assets.quiet(),await this.behind(e=>i(c,e)))})}ordered=new WeakSet;order(){if(!this.quiet||this.worldDone)return;let e=this.scene.children.filter(e=>!this.ordered.has(e));for(let t of e)this.ordered.add(t);e.length&&this.prepare(e)}warming=0;adapt=[];warmUp(){let e=this.renderer,t=e.getRenderTarget(),n=performance.now();try{this.pipeline.warm(this.sky),e.setRenderTarget(this.pipeline.target),e.compile(this.scene,this.camera),this.warmShadows()}catch(e){console.warn(`[engine] warm-up`,e)}finally{e.setRenderTarget(t)}this.warming=1;let r=()=>{performance.now()-n>5e3||e.info.programs.every(e=>e.isReady())?(this.warming=0,performance.mark(`start: shaders built`)):setTimeout(r,50)};setTimeout(r,50)}warmShadows(){let e=this.renderer,t=new Set,n=new ae,r=[];this.scene.traverse(e=>{let n=e;if(!n.isMesh||!n.customDepthMaterial||!n.castShadow)return;let i=n.customDepthMaterial.uuid+(n.isInstancedMesh?`i`:``)+(n.isBatchedMesh?`b`:``);t.has(i)||(t.add(i),r.push(n))}),e.setRenderTarget(this.shadows.sample);for(let t of r){let r=t.material,i=t.customDepthMaterial;t.material=i,i.side=r.shadowSide??[1,0,2][r.side],i.alphaTest=r.alphaToCoverage?.5:r.alphaTest,i.alphaMap=r.alphaMap??null,i.map=r.map??null;try{e.compile(t,this.camera,n)}finally{t.material=r}}}prepared=new WeakMap;async prepare(e){let t=this.renderer,n=new Set,r=e=>e.isMesh?[e.material].flat():[];for(let i of e){let e=[];i.traverse(t=>{let i=`${+!!t.isBatchedMesh}${+!!t.isInstancedMesh}${+!!t.isSkinnedMesh}`;for(let a of r(t)){let r=i+a.version;this.prepared.get(a)!==r&&(this.prepared.set(a,r),n.add(a),e.push(t))}});for(let n of e){let e=t.getRenderTarget();try{t.setRenderTarget(this.pipeline.target),t.compile(n,this.camera,this.scene)}catch(e){console.warn(`[engine] prepare`,e)}finally{t.setRenderTarget(e)}f.walking&&await this.drawn(1)}}if(!f.walking)return;let i=performance.now(),a=e=>t.properties.get(e).currentProgram?.isReady()??!0;for(;performance.now()-i<4e3&&![...n].every(a);)await this.drawn(1)}async behind(e){let t=new O,n=this.scene,r=this.renderer,i=!0;t.visible=!1,n.add(t),await e(Object.create(this.ctx,{scene:{get:()=>i?t:n}}));let a=r.getRenderTarget();try{r.setRenderTarget(this.pipeline.target);for(let e of[...t.children])r.setRenderTarget(this.pipeline.target),r.compile(e,this.camera,n),r.setRenderTarget(a),await this.drawn(1)}catch(e){console.warn(`[engine] behind`,e)}finally{r.setRenderTarget(a)}let o=performance.now();for(;performance.now()-o<8e3&&!r.info.programs.every(e=>e.isReady());)await this.drawn(2);let s=new Set;t.traverse(e=>{let t=e;t.isMesh&&t.geometry?.attributes&&s.add(t.geometry)});for(let e of s)await g(r,e).catch(()=>{});i=!1;for(let e of[...t.children])n.add(e),await this.drawn(1);n.remove(t)}async greyWorld(){let e=this.flags.get(`grey`);if(e===`0`)return;let t=e=>[...this.modules].some(([t,n])=>e.test(t)&&n.state===`ready`);e!==`1`&&t(/^(terrain|ground)/)||this.grey.push(nC(this.ctx,this.ground.lite)),(e===`1`||!this.flags.has(`only`)&&!t(/^(buildings|heroes)/))&&await rC(this.ctx).then(e=>this.grey.push(e)).catch(e=>console.warn(e.message)),this.grey.length&&this.scene.add(...this.grey)}progress(){let e=[...this.modules.values()].filter(e=>e.state!==`skipped`);return e.length?e.reduce((e,t)=>e+t.progress,0)/e.length:1}setHour(e,t=0){this.clock.setHour(e,t),t||this.clock.now()}setSeason(e,t=0){this.clock.setSeason(e,t),t||this.clock.now()}setSnow(e,t=0){this.clock.setSnow(e,t),t||this.clock.now()}setWeather(e,t=0){this.clock.setWeather(e,t),t||this.clock.now()}setQuality(e){this.state.quality=e,this.quality.set(e);for(let t of this.modules.values())t.state===`ready`&&t.mod?.setQuality?.(e,this.ctx);this.events.emit(`quality`,e)}setView(e){let t=typeof e==`string`?e7[e]:e;if(!t)throw Error(`unknown view "${e}". Known: ${Object.keys(e7).join(`, `)}`);typeof e==`string`&&(this.state.view=e),t.season&&this.setSeason(t.season),(t.season===`winter`||t.snow!==void 0)&&this.setSnow(t.snow??.85),t.hour!==void 0&&this.setHour(t.hour);let n=(e,t,n)=>this.ground.sample(e,t,n).y;t7(t.pos,n,this.camera.position),t7(t.look,n,this.target),t.fov&&(this.camera.fov=t.fov,this.camera.updateProjectionMatrix()),this.camera.lookAt(this.target),this.camera.updateMatrixWorld(),this.controls.adopt()}setMode(e,t){this.controls.setMode(e,t)}asked=-1e9;surface(e,t){let n=this.probe,r=performance.now(),i=n.underAt;if(this.asked=r,r-n.fresh<120){if(Math.hypot(e-i.x,t-i.y)<2.5)return n.under;if(Math.hypot(e-this.el.clientWidth/2,t-this.el.clientHeight/2)<2)return n.centre}return n.at(e,t,this.camera,this.pipeline.depth)}pick(e,t){let n=this.probe.at(e,t,this.camera,this.pipeline.depth,!0);if(!n)return null;let r=_S(this.pickables,n);return{...n,id:r?.id??``,name:r?.name??``}}project(e,t,n){let r=new I(e,t,n).project(this.camera),i=this.el.clientWidth,a=this.el.clientHeight,o=new I(e,t,n).applyMatrix4(this.camera.matrixWorldInverse).z<0;return{x:(r.x+1)/2*i,y:(1-r.y)/2*a,visible:o&&Math.abs(r.x)<=1&&Math.abs(r.y)<=1}}setLens(e){let t=this.controls;e&&!this.lens&&(this.eyeFov=t.rig.fov),this.lens=e,t.setFov(e?tC(e.focalLength,this.camera.aspect):this.eyeFov),e||(this.pipeline.lens=null),this.focus=0}lens=null;eyeFov=50;focus=0;paused=!1;async photo(e,t,n=`image/png`,r=.95){for(;this.paused;)await new Promise(e=>setTimeout(e,50));let i=this.renderer,a=i.domElement,o=this.camera,s=Math.min(i.capabilities.maxTextureSize,8192),c=Math.min(1,s/Math.max(e,t));e=Math.max(16,Math.round(e*c)),t=Math.max(16,Math.round(t*c)),this.frame(0);let l=document.createElement(`canvas`);l.width=a.width,l.height=a.height,l.getContext(`2d`).drawImage(a,0,0),l.style.cssText=`position:absolute;inset:0;width:100%;height:100%;pointer-events:none`,this.el.appendChild(l),this.paused=!0;try{i.setPixelRatio(1),i.setSize(e,t,!1),this.pipeline.setSize(e,t),o.aspect=e/t,this.lens&&(o.fov=tC(this.lens.focalLength,o.aspect)),o.updateProjectionMatrix();for(let e=0;e<24;e++)this.frame(0),e%4==3&&await iC();return this.frame(0),await new Promise((e,t)=>a.toBlob(n=>n?e(n):t(Error(`the picture could not be written`)),n,r))}finally{o.fov=this.controls.rig.fov,this.resize(),this.paused=!1,this.frame(0),l.remove()}}drawn(e=1){return new Promise(t=>{let n=this.onFrame(()=>{--e<=0&&(n(),t())})})}hooks=new Set;onFrame(e){return this.hooks.add(e),()=>{this.hooks.delete(e)}}frame(e){let n=e,r=this.still;if(r&&(e=r.pace(n)),this.renderer.info.reset(),this.globals.uTime.value+=e,this.globals.uFrame.value=this.pipeline.aa?.mode===`temporal`?(this.globals.uFrame.value+1)%64:0,this.globals.uMove.value=this.pipeline.aa.mode===`temporal`?this.pipeline.aa.h/(2*Math.tan(this.camera.fov*Math.PI/360))/60:0,this.globals.uSharp.value=this.sky.scale=this.pipeline.aa.mode===`temporal`?this.pipeline.aa.scale:1,this.clock.update(this.clock.busy?n:e),this.driven&&this.controls.update(n),r?.hold(n))return this.drew(n);e||=n*1e-4,c(this.camera.position,e);for(let[t,n]of this.modules)if(n.state===`ready`&&n.mod?.update)try{n.mod.update(this.ctx,e)}catch(e){n.state=`error`,n.error=String(e?.stack??e),console.error(`[world/${t}] update`,e)}if(this.sky.gliding=this.clock.busy,this.sky.changing=this.clock.changing,this.sky.toDay=this.clock.busy&&this.clock.sunAt(this.clock.goal).alt>3,this.sky.update(this.camera,this.target,this.light,e,this.weather.mix,this.state),this.light.update(this.renderer),t.update(this.camera,Math.max(this.globals.uNight.value,.3*this.globals.uDusk.value),this.globals.uNits.value),this.scene.updateMatrixWorld(),m(this.uploads),this.uploads.check(),r?.draw()||this.covered&&!this.started&&(!this.worldDone||this.warming>0))return this.drew(n);this.shadows.update(this.scene,this.camera,this.camera.position.y-this.ground.sample(this.camera.position.x,this.camera.position.z).y,e);{let e=p5.LADDER[this.quality.rung];if(this.quality.apply2)for(let t of Object.values(this.modules.get(`grass`)?.mod?.fields??{}))t.reach=e.grass,t.share=e.blades}if(this.adapt.shift()?.(),f.walking=this.worldDone&&this.controls.input.enabled,this.uploads.check(),this.hidden.update(),this.globals.uMe.value.set(R.x,R.z,+!!R.on),this.pipeline.settling=this.covered&&!this.started,this.pipeline.terrain=this.ground.lite,this.pipeline.shadow=this.shadows.uniforms,this.pipeline.render(this.scene,this.camera,this.sky,e),this.lens){let t=this.lens.focus??this.probe.centre?.distance??50;this.focus=this.focus&&e?this.focus*(t/this.focus)**(1-Math.exp(-e/.18)):this.focus||t,this.pipeline.lens={focalLength:this.lens.focalLength,aperture:this.lens.aperture,focus:this.focus}}this.drew(n)}drew(e){this.assets.pending>0&&(this.probe.rest=performance.now()+1500),!this.shot&&!this.paused&&(this.lens||performance.now()-this.asked<2e3)&&++this.beat2%9==0&&this.probe.after(this.pipeline.depth,this.camera,this.controls.input.pointer.x,this.controls.input.pointer.y);for(let t of this.hooks)try{t(e)}catch(e){console.error(`[frame hook]`,e)}}far01=0;needs=null;loading(){if(this.started)return 1;this.needs||(this.needs={low:16e7,high:26e7},fetch(this.assets.url(`first/start.json`)).then(e=>e.ok?e.json():null).then(e=>{e?.low&&e?.high&&(this.needs=e)}).catch(()=>{}));let e=this.assets.got/(this.assets.lean?this.needs.low:this.needs.high),t=[...this.modules].filter(([e])=>!aC.test(e+`.ts`)&&!oC.test(e+`.ts`)),n=t.reduce((e,[,t])=>e+(t.state===`loading`?t.progress:1),0)/Math.max(1,t.length);return this.far01=Math.max(this.far01,Math.min(.99,.8*Math.min(1,e)+.2*n))}started=!1;covered=!1;unready(){return!this.worldDone||this.warming>0||this.assets.pending>this.assets.late||this.sky.busy()||[...this.modules].some(([e,t])=>!aC.test(e+`.ts`)&&!oC.test(e+`.ts`)&&!/^(heroes|valley)$/.test(e)&&(t.state===`loading`||t.state===`ready`&&(t.mod?.pending?.()??0)>0))}async calm(e=2500){try{await this.whole(e)}finally{this.started=!0,this.assets.counting=!1}}async whole(e){let t=performance.now(),n=0,r=t,i=0;for(;;){await this.drawn(1);let a=performance.now();if(this.unready()&&a-t<12e4)i=n=0;else if(i||performance.mark(`start: nothing missing`),i||=a,(n=a-r<45?n+1:0)>=6||a-i>e)return;r=a}}busy(){return!this.worldDone||this.warming>0||this.assets.pending>0||this.sky.busy()||[...this.modules.values()].some(e=>e.state===`loading`||e.state===`ready`&&(e.mod?.pending?.()??0)>0)}async settle(e={}){let t=performance.now(),n=0;for(;n<5&&performance.now()-t<(e.timeout??6e4);)this.frame(1/60),await iC(),this.busy()?(n=0,await new Promise(e=>setTimeout(e,15))):n++;for(let t=0;t<(e.frames??(this.pipeline.aa.mode===`temporal`?24:4));t++)this.frame(1/60),await iC()}capture(e=`image/jpeg`,t=.93){return this.frame(0),this.renderer.domElement.toDataURL(e,t)}px=new Uint8Array(4);sync(){let e=this.renderer.getContext();this.renderer.setRenderTarget(null),e.readPixels(0,0,1,1,e.RGBA,e.UNSIGNED_BYTE,this.px)}measure(e=12){this.sync();let t=performance.now();for(let t=0;t<e;t++)this.frame(1/60),this.sync();return(performance.now()-t)/e}stats(){let e=this.renderer,t=e.getContext(),n=t.getExtension(`WEBGL_debug_renderer_info`),r=[];for(let n of e.info.programs??[]){let e=0,i=t.getProgramParameter(n.program,t.ACTIVE_UNIFORMS)??0;for(let r=0;r<i;r++){let i=t.getActiveUniform(n.program,r);[t.SAMPLER_2D,t.SAMPLER_3D,t.SAMPLER_CUBE,t.SAMPLER_2D_SHADOW,t.SAMPLER_2D_ARRAY,t.SAMPLER_2D_ARRAY_SHADOW,t.SAMPLER_CUBE_SHADOW,t.INT_SAMPLER_2D,t.INT_SAMPLER_3D,t.INT_SAMPLER_2D_ARRAY,t.UNSIGNED_INT_SAMPLER_2D,t.UNSIGNED_INT_SAMPLER_3D,t.UNSIGNED_INT_SAMPLER_2D_ARRAY].includes(i.type)&&(e+=i.size)}r.push({name:n.name||n.type||`?`,n:e})}return r.sort((e,t)=>t.n-e.n),{renderer:n?t.getParameter(n.UNMASKED_RENDERER_WEBGL):`unknown`,size:[e.domElement.width,e.domElement.height],fps:Math.round(this.fps),triangles:e.info.render.triangles,calls:e.info.render.calls,points:e.info.render.points,programs:e.info.programs?.length,geometries:e.info.memory.geometries,textures:e.info.memory.textures,megabytes:Math.round(this.assets.bytes/1e5)/10,missing:[...this.assets.missing],samplers:r.slice(0,3),glError:t.getError(),modules:Object.fromEntries([...this.modules].filter(([,e])=>e.state!==`skipped`).map(([e,t])=>[e,t.state===`error`?`ERROR `+t.error:`${t.state}${t.ms?` ${t.ms} ms`:``}`])),state:{...this.state}}}};export{sC as Engine,hr as t};