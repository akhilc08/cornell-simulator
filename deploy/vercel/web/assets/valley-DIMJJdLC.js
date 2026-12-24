import{D as e,G as t,I as n,Pn as r,Qt as i,St as a,Un as o,W as s,_r as c,dt as l,ft as u,g as d,gr as f,hr as p,l as m,sr as h,u as g}from"./three.core-H9HhZSc1.js";import{a as _}from"./three.module-Tq7XGFHq.js";function v(e,t){let n=e*e+t*t,r=Math.min(1,Math.max(0,(Math.sqrt(n)-2400)/1800));return n/149e5*r*r*(3-2*r)}var y=class{z0;zs;levels=[];constructor(e,t){this.z0=e,this.zs=t}add(e,t,n,r,i){this.levels.push({x0:e,y1:t,r:n/r,n:r,a:i})}height(e,t){for(let n of this.levels){let r=(e-n.x0)/n.r-.5,i=(t+n.y1)/n.r-.5;if(r<0||i<0||r>=n.n-1.001||i>=n.n-1.001)continue;let a=r|0,o=i|0,s=r-a,c=i-o,l=o*n.n+a,u=n.a;return this.z0+this.zs*((u[l]*(1-s)+u[l+1]*s)*(1-c)+(u[l+n.n]*(1-s)+u[l+n.n+1]*s)*c)-v(e,t)}return null}},b=class{r;w;h;layers;internal;levels;tex=new n;handle;gl;target;constructor(e,t,n,r,i,a,o={}){this.r=e,this.w=t,this.h=n,this.layers=r,this.internal=i,this.levels=a;let s=this.gl=e.getContext(),c=this.target=r?s.TEXTURE_2D_ARRAY:s.TEXTURE_2D;this.handle=s.createTexture(),this.bind(),r?s.texStorage3D(c,a,i,t,n,r):s.texStorage2D(c,a,i,t,n);let l=o.linear!==!1;s.texParameteri(c,s.TEXTURE_MAG_FILTER,l?s.LINEAR:s.NEAREST),s.texParameteri(c,s.TEXTURE_MIN_FILTER,a>1?s.LINEAR_MIPMAP_LINEAR:l?s.LINEAR:s.NEAREST),s.texParameteri(c,s.TEXTURE_WRAP_S,s.CLAMP_TO_EDGE),s.texParameteri(c,s.TEXTURE_WRAP_T,s.CLAMP_TO_EDGE),s.texParameteri(c,s.TEXTURE_MAX_LEVEL,a-1);let u=s.getExtension(`EXT_texture_filter_anisotropic`);u&&o.aniso&&s.texParameterf(c,u.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(o.aniso,s.getParameter(u.MAX_TEXTURE_MAX_ANISOTROPY_EXT))),this.unbind(),this.tex.sourceTexture=this.handle}bind(){let e=this.r.state,t=this.gl;e.activeTexture(t.TEXTURE0),e.bindTexture(this.target,this.handle);let n=(n,r)=>e.pixelStorei?e.pixelStorei(n,r):t.pixelStorei(n,r);n(t.UNPACK_FLIP_Y_WEBGL,!1),n(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),n(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,t.NONE),n(t.UNPACK_ALIGNMENT,1),n(t.UNPACK_ROW_LENGTH,0),n(t.UNPACK_IMAGE_HEIGHT,0),n(t.UNPACK_SKIP_PIXELS,0),n(t.UNPACK_SKIP_ROWS,0),n(t.UNPACK_SKIP_IMAGES,0)}unbind(){this.r.state.unbindTexture()}put(e,t,n,r,i,a,o,s=0){let c=this.gl;this.bind(),this.layers?c.texSubImage3D(this.target,0,e,t,s,n,r,1,i,a,o):c.texSubImage2D(this.target,0,e,t,n,r,i,a,o),this.unbind()}compressed(e,t=0,n=0){let r=this.gl;this.bind();let a=e.format===i;e.mipmaps.slice(0,this.levels).forEach((e,i)=>{this.layers?a?r.texSubImage3D(this.target,i,0,0,0,e.width,e.height,this.layers,r.RGBA,r.UNSIGNED_BYTE,e.data):r.compressedTexSubImage3D(this.target,i,0,0,0,e.width,e.height,this.layers,this.internal,e.data):a?r.texSubImage2D(this.target,i,t>>i,n>>i,e.width,e.height,r.RGBA,r.UNSIGNED_BYTE,e.data):r.compressedTexSubImage2D(this.target,i,t>>i,n>>i,e.width,e.height,this.internal,e.data)}),this.unbind()}mips(){this.bind(),this.gl.generateMipmap(this.target),this.unbind()}dispose(){this.gl.deleteTexture(this.handle)}},x=class{w=[];next=0;wait=new Map;id=0;constructor(e){for(let t=0;t<e;t++){let e=new Worker(new URL(`/assets/decode.worker-DyJia7Jv.js`,``+import.meta.url),{type:`module`});e.onmessage=e=>{let t=this.wait.get(e.data.id);this.wait.delete(e.data.id),e.data.error?t.no(Error(e.data.error)):t.ok(e.data)},e.onerror=e=>{for(let t of this.wait.values())t.no(Error(`valley worker: `+e.message));this.wait.clear()},this.w.push(e)}}run(e,t){let n=++this.id;return new Promise((r,i)=>{this.wait.set(n,{ok:r,no:i}),this.w[this.next++%this.w.length].postMessage({...e,id:n},t)})}end(){this.w.forEach(e=>e.terminate())}},S=()=>{let t=new e(new Uint8Array([90,90,90,255]),1,1);return t.needsUpdate=!0,t},C=e=>Math.floor(Math.log2(e))+1,w=class{r;assets;index;uniforms;ground;hull=[];waiting=0;tex={};rows=new Int32Array(12);dirty=!1;pool=new x(3);tiles;constructor(e,t,n){this.r=e,this.assets=t,this.index=n,this.tiles=12288/n.tile,this.ground=new y(n.z0,n.zs);let r=n.levels,i=(e,t)=>new c(e[0],e[3],1/(e[2]-e[0]),(e[2]-e[0])/t),a={value:null};this.uniforms={vG0:{...a},vG12:{...a},vC0:{...a},vC1:{...a},vC2:{...a},vA0:{...a},vA12:{...a},vK0:{...a},vK1:{...a},vS:{...a},vM:{...a},vL:{value:[i(r.L0,6144),i(r.L1,4096),i(r.L2,4096)]},vHave:{value:this.rows},vTrees:{value:new c(n.trees[0],n.trees[1],n.trees[2],n.trees[3])}}}url(e){return`valley/${e}?v=${this.index.stamp}`}forget(e){this.assets.forget?.(e)}async height(e,t){let n=await this.assets.bin(this.url(e+`.bin.z`));return this.pool.run({kind:`height`,buf:n,n:t,z0:this.index.z0,zs:this.index.zs},[n])}async picture(e){let t=(await this.assets.image(this.url(e),{mips:!1})).image;for(let t of[`${this.url(e)}|000`])this.forget(t);if(/^c[12]\./.test(e)&&t.width<4096){let e=await createImageBitmap(t,{resizeWidth:4096,resizeHeight:4096,resizeQuality:`high`,colorSpaceConversion:`none`,premultiplyAlpha:`none`});return t.close(),e}return t}async base(e){let t=this.r.getContext(),n=this.index.levels,r=this.tex,i=0,a=t=>t.then(t=>(e(++i/11),t));t.getExtension(`EXT_color_buffer_float`),t.getExtension(`EXT_color_buffer_half_float`),r.g12=new b(this.r,2048,2048,2,t.R16F,C(2048)),r.g0=new b(this.r,3072,3072,0,t.R16F,C(3072)),r.c0=new b(this.r,6144,6144,0,t.R8,C(6144)),r.c1=new b(this.r,4096,4096,0,t.R8,C(4096)),r.c2=new b(this.r,4096,4096,0,t.R8,C(4096)),r.m=new b(this.r,3072,1024,0,t.R8,1,{linear:!1});let o=a(this.picture(`c1.webp`)),s=a(this.picture(`c2.webp`)),c=this.picture(`m.webp`),l=Promise.all([a(this.height(`g0`,3072)),a(this.height(`g1`,2048)),a(this.height(`g2`,2048))]),u=(e,n,i,o,s=0)=>a(this.assets.ktx2(this.url(e))).then(a=>{let c=a.image.width;i>>=s;for(let e=c;e>i;e>>=1)a.mipmaps=a.mipmaps.slice(1);i=Math.min(i,c);let l=new _(t,this.r.extensions).convert(a.format,a.colorSpace),u=a.format===1023?a.colorSpace===`srgb`?t.SRGB8_ALPHA8:t.RGBA8:l,d=r[n]=new b(this.r,i,i,o,u,Math.min(a.mipmaps.length,C(i)),{aniso:8});return d.compressed(a),this.forget(this.url(e)),a.dispose(),d}),d=u(`a12.ktx2`,`a12`,4096,2),f=Promise.all([u(`k0.ktx2`,`k0`,3072,0),u(`k1.ktx2`,`k1`,2048,0)]),p=u(`s.ktx2`,`s`,2048,12,1),m=a(this.assets.bin(this.url(`mesh.bin.z`))).then(e=>this.pool.run({kind:`mesh`,buf:e,head:this.index.mesh},[e])),[h,g,v]=await l;r.g0.put(0,0,3072,3072,t.RED,t.HALF_FLOAT,h.h),r.g12.put(0,0,2048,2048,t.RED,t.HALF_FLOAT,g.h,0),r.g12.put(0,0,2048,2048,t.RED,t.HALF_FLOAT,v.h,1),r.g0.mips(),r.g12.mips(),this.ground.add(n.L0[0],n.L0[3],n.L0[2]-n.L0[0],3072,h.q),this.ground.add(n.L1[0],n.L1[3],n.L1[2]-n.L1[0],2048,g.q),this.ground.add(n.L2[0],n.L2[3],n.L2[2]-n.L2[0],2048,v.q);let y=await o,x=await s,w=await c;r.m.put(0,0,3072,1024,t.RED,t.UNSIGNED_BYTE,w),w.close(),r.c1.put(0,0,4096,4096,t.RED,t.UNSIGNED_BYTE,y),r.c2.put(0,0,4096,4096,t.RED,t.UNSIGNED_BYTE,x),r.c1.mips(),r.c2.mips(),y.close(),x.close(),this.seed(),await d,await f,await p,this.hull=(await m).out;let T=this.uniforms;T.vG0.value=r.g0.tex,T.vG12.value=r.g12.tex,T.vC0.value=r.c0.tex,T.vC1.value=r.c1.tex,T.vC2.value=r.c2.tex,T.vA12.value=r.a12.tex,T.vK0.value=r.k0.tex,T.vK1.value=r.k1.tex,T.vS.value=r.s.tex,T.vM.value=r.m.tex,T.vA0.value=S()}seed(){let e=this.index.levels,t=this.r.getContext(),n=this.r.state,r=(e.L0[0]-e.L1[0])/8,i=(e.L1[3]-e.L0[3])/8,a=(e.L0[2]-e.L0[0])/8,o=t.createFramebuffer(),s=t.createFramebuffer();n.bindFramebuffer(t.READ_FRAMEBUFFER,o),t.framebufferTexture2D(t.READ_FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,this.tex.c1.handle,0),n.bindFramebuffer(t.DRAW_FRAMEBUFFER,s),t.framebufferTexture2D(t.DRAW_FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,this.tex.c0.handle,0),t.blitFramebuffer(r,i,r+a,i+a,0,0,6144,6144,t.COLOR_BUFFER_BIT,t.LINEAR),n.bindFramebuffer(t.READ_FRAMEBUFFER,null),n.bindFramebuffer(t.DRAW_FRAMEBUFFER,null),n.bindFramebuffer(t.FRAMEBUFFER,null),t.deleteFramebuffer(o),t.deleteFramebuffer(s),this.r.setRenderTarget(this.r.getRenderTarget()),this.tex.c0.mips()}async fine(e){let t=this.r.getContext(),n=this.index.tile,[r,,,i]=this.index.levels.L0,a=this.tex,o=[...this.index.canopy.map(e=>({n:e,k:`c`})),...this.index.colour.map(e=>({n:e,k:`a`}))].map(e=>{let[t,a]=e.n.split(`_`).map(Number);return{...e,c:t,r:a,x:r+(t+.5)*n,z:-(i-(a+.5)*n)}});this.waiting=o.length;let s=async()=>{for(;o.length;){let r=e(),i=0,s=1/0;o.forEach((e,t)=>{let n=Math.hypot(e.x-r.x,e.z-r.z)+(e.k===`a`?300:0);n<s&&(s=n,i=t)});let c=o.splice(i,1)[0];try{if(c.k===`c`){let e=n/2,r=await this.picture(`c/${c.n}.webp`);a.c0.put(c.c*e,c.r*e,e,e,t.RED,t.UNSIGNED_BYTE,r),r.close(),this.dirty=!0}else{let e=this.url(`a/${c.n}.ktx2`),r=await this.assets.ktx2(e);if(!a.a0){let e=new _(t,this.r.extensions).convert(r.format,r.colorSpace);a.a0=new b(this.r,6144,6144,0,r.format===1023?t.SRGB8_ALPHA8:e,8,{aniso:8}),this.uniforms.vA0.value=a.a0.tex}r.mipmaps=r.mipmaps.slice(1),a.a0.compressed(r,c.c*n/2,c.r*n/2),this.forget(e),r.dispose(),this.rows[c.r]|=1<<c.c}}catch(e){console.warn(`[valley]`,c.k,c.n,e?.message??e)}this.waiting--}};await Promise.all([s(),s(),s(),s(),s(),s()]),this.flush(),this.pool.end()}last=0;flush(e=1/0){this.dirty&&e-this.last>.4&&(this.tex.c0.mips(),this.dirty=!1,this.last=e)}dispose(){Object.values(this.tex).forEach(e=>e.dispose()),this.pool.end()}};function T(t=256){let n=7,a=()=>(n=n*16807%0x7fffffff)/0x7fffffff,o=e=>{let t=new Float32Array(e*e*3);for(let n=0;n<e*e;n++)t[n*3]=a(),t[n*3+1]=a(),t[n*3+2]=.65+.35*a();return(n,r)=>{let i=n*e,a=r*e,o=Math.floor(i),s=Math.floor(a),c=0;for(let n=-1;n<=1;n++)for(let r=-1;r<=1;r++){let l=(s+n+e)%e*e+(o+r+e)%e,u=o+r+t[l*3]-i,d=s+n+t[l*3+1]-a,f=1-(u*u+d*d)*1.25;f>0&&(c=Math.max(c,Math.sqrt(f)*t[l*3+2]))}return c}},s=o(13),c=o(31),d=o(61),f=new Float32Array(t*t),p=new Float32Array(t*t),m=new Uint8Array(t*t*4),g=e=>Math.max(0,Math.min(255,Math.round(e*255)));for(let e=0,n=0;e<t;e++)for(let r=0;r<t;r++,n++){let i=(r+.5)/t,a=(e+.5)/t;f[n]=s(i,a)*.68+c(i,a)*.32,p[n]=c(i,a)*.45+d(i,a)*.55}for(let e=0,n=0;e<t;e++)for(let r=0;r<t;r++,n++){let i=(e,n)=>f[(n+t)%t*t+(e+t)%t],a=t/2/32;m[n*4]=g(f[n]),m[n*4+1]=g(p[n]),m[n*4+2]=g(.5+.5*(i(r+1,e)-i(r-1,e))*a*.7),m[n*4+3]=g(.5+.5*(i(r,e+1)-i(r,e-1))*a*.7)}let _=new e(m,t,t,i,h);return _.wrapS=_.wrapT=r,_.minFilter=u,_.magFilter=l,_.generateMipmaps=!0,_.anisotropy=4,_.needsUpdate=!0,_.name=`valley-clumps`,_}var E=`
varying vec3 vP;
void main() { vP = position; gl_Position = projectionMatrix * (viewMatrix * vec4(position, 1.)); }`,D=`
#include <common>
varying vec3 vP;
uniform highp sampler2D vG0, vC0, vC1, vC2, vM; uniform sampler2D vN; uniform highp sampler2DArray vG12;
uniform sampler2D vA0, vK0, vK1, vFar; uniform sampler2DArray vA12, vS;
uniform vec4 vL[3], vTrees, vFarK; uniform int vHave[12];
uniform vec3 uSunDir, uSunE, uSkyE, uMoonDir, uMoonE; uniform vec4 uSeason; uniform float uLeaf, uSnow, uWet, uTime;
uniform float uPix; uniform int uDbg; uniform mat4 projectionMatrix; uniform vec3 vKeyDir, vKeyE;

float valleyDrop(vec2 p) { float d2 = dot(p, p), t = clamp((sqrt(d2) - 2400.) / 1800., 0., 1.); return d2 / 14.9e6 * t * t * (3. - 2. * t); }


// ------------------------------------------------------------------------------------------------ maps. p = east, north
int LV; float LODG, LODC, LODN;                 // level and mips used by this pixel
bool FINE;                                      // close enough for clumps of leaves
vec2 uvL(vec2 p) { vec4 l = vL[LV]; return vec2(p.x - l.x, l.y - p.y) * l.z; }
float ground(vec2 p) { vec2 u = uvL(p); return 240. + (LV == 0 ? textureLod(vG0, u, LODG).r : textureLod(vG12, vec3(u, float(LV - 1)), LODG).r); }
float groundL(vec2 p, float lod) { vec2 u = uvL(p); return 240. + (LV == 0 ? textureLod(vG0, u, lod).r : textureLod(vG12, vec3(u, float(LV - 1)), lod).r); }
const float CLUMP = 40.;
float rawCanopy(vec2 p, float lod) { vec2 u = uvL(p); return 51. * (LV == 0 ? textureLod(vC0, u, lod).r : LV == 1 ? textureLod(vC1, u, lod).r : textureLod(vC2, u, lod).r); }
/** Measured height of trees and houses, with clumps of leaves on the crowns when the eye is near enough. */
float canopyL(vec2 p, float lod) { float c = rawCanopy(p, lod); if (FINE && lod < 1.01) c += (textureLod(vN, p / CLUMP, LODN).r - .52) * 2.2 * smoothstep(2., 6., c); return c; }
/** Nothing within one cell of p stands higher than this above the ground at p. */
float reach(vec2 p) { vec2 u = uvL(p); if (min(u.x, u.y) < 0. || max(u.x, u.y) >= 1.) return 51.; return 51. * texelFetch(vM, ivec2(u * 1024.) + ivec2(LV * 1024, 0), 0).r; }
bool planted(vec2 p) { return p.x > vTrees.x && p.y > vTrees.y && p.x < vTrees.z && p.y < vTrees.w; }     // here the trees are real ones, drawn elsewhere
float canopy(vec2 p) { float c = canopyL(p, LODC); return planted(p) ? 0. : c; }
bool have(vec2 p) { ivec2 t = ivec2(floor(uvL(p) * 12.)); return LV == 0 && t.x >= 0 && t.y >= 0 && t.x < 12 && t.y < 12 && (vHave[t.y] >> t.x & 1) == 1; }

vec3 autumnAt(vec2 p, vec2 gx, vec2 gy, float lod) {
  vec2 u = uvL(p); float k = vL[LV].z; gx = vec2(gx.x, -gx.y) * k; gy = vec2(gy.x, -gy.y) * k;
  if (have(p)) return textureGrad(vA0, u, gx, gy).rgb;
  vec2 q = LV == 0 ? vec2(p.x - vL[1].x, vL[1].y - p.y) * vL[1].z : u; float s = LV == 0 ? vL[1].z / k : 1.;
  return textureGrad(vA12, vec3(q, LV == 2 ? 1. : 0.), gx * s, gy * s).rgb;
}
vec3 kindAt(vec2 p) { return LV == 0 ? textureLod(vK0, uvL(p), max(LODC - 1., 0.)).rgb : textureLod(vK1, vec2(p.x - vL[1].x, vL[1].y - p.y) * vL[1].z, max(LODC - 1., 0.)).rgb; }
vec3 seasonAt(vec2 p, float layer) { bool far = LV == 2; vec4 l = far ? vL[2] : vL[1]; return textureLod(vS, vec3(vec2(p.x - l.x, l.y - p.y) * l.z, layer + (far ? 6. : 0.)), 0.).rgb; }

// ------------------------------------------------------------------------------------------------ light
float topAt(vec2 p) { return ground(p) + canopyL(p, LODC); }
vec3 normalAt(vec2 p, float e) { return normalize(vec3(topAt(p - vec2(e, 0.)) - topAt(p + vec2(e, 0.)), topAt(p - vec2(0., e)) - topAt(p + vec2(0., e)), 2. * e)); }
vec3 groundNormal(vec2 p, float e) { float l = max(LODG, log2(e / (vL[LV].w * 2.))); return normalize(vec3(groundL(p - vec2(e, 0.), l) - groundL(p + vec2(e, 0.), l), groundL(p - vec2(0., e), l) - groundL(p + vec2(0., e), l), 2. * e)); }
float openness(vec2 p, float h) { return clamp(1. - .045 * max(canopyL(p, LODC + 2.) - h, 0.) - .022 * max(canopyL(p, LODC + 4.) - h, 0.), .22, 1.); }
/** Crowns, hedges and buildings between here and the sun. */
float shadow(vec3 q, float tx) {
  vec3 s = vec3(vKeyDir.x, -vKeyDir.z, vKeyDir.y); float hz = max(length(s.xy), .08); s /= hz;
  float d = max(tx, 2.), t = d * .75, v = 1., keep = LODC;
  for (int i = 0; i < 12; i++) {
    vec3 r = q + s * t; float c = r.z - ground(r.xy); if (c > 42.) break;
    v = min(v, (c - canopyL(r.xy, LODC)) / (.9 + t * .035) + 1.); if (v <= 0.) { v = 0.; break; }
    t += d; d *= 1.22; LODC += .16;
  }
  LODC = keep; return clamp(v, 0., 1.);
}

struct Spot { vec3 q; float h; float tree; };
float grey(vec3 c) { return dot(c, vec3(.3, .55, .15)); }
vec3 around(vec2 p) { vec4 l = LV == 2 ? vL[2] : vL[1]; return textureLod(vA12, vec3(vec2(p.x - l.x, l.y - p.y) * l.z, LV == 2 ? 1. : 0.), 3.).rgb; }      // mean colour of the neighbourhood
vec3 lit(Spot s, vec3 rd, float fp, float tx) {
  vec2 p = s.q.xy; vec4 S = uSeason; vec3 sun = vec3(vKeyDir.x, -vKeyDir.z, vKeyDir.y), col, n; float w = 0., ao = openness(p, s.h), up = 1., deep = 1.;
  if (s.tree > .5) {
    // The flank of a crown has the colour of the crown, not of the thin ring where the map drops to the ground.
    n = normalAt(p, FINE ? 1.4 : tx); vec2 g = -n.xy / max(n.z, .04); float steep = smoothstep(.9, 3.5, length(g)); vec2 pc = p + normalize(g + 1e-5) * steep * 2.4;
    float r = fp * exp2(steep * (FINE ? 1.8 : .6)); vec3 A = autumnAt(pc, vec2(r, 0.), vec2(0., r), 0.), K = kindAt(pc); float ev = K.r;
    vec3 other = seasonAt(p, 0.) * S.x + seasonAt(p, 2.) * S.y + seasonAt(p, 4.) * S.w; other *= mix(1., clamp(grey(A) / max(grey(around(p)), .004), .5, 1.8), .5);
    col = A * S.z + other; col = mix(col, min(A, vec3(.07, .075, .04)) * vec3(.9, 1.05, 1.), ev * (1. - S.z));
    if (FINE) {     // clumps of leaves: lumps that catch the light on top and are dark underneath
      float k = 1. - smoothstep(2.4, 4., fp); vec3 an = pow(abs(n), vec3(2.)); an /= an.x + an.y + an.z; vec3 u = s.q / CLUMP * 1.35;
      vec4 t = textureLod(vN, u.xy, LODN), a = textureLod(vN, u.yz + .37, LODN), b = textureLod(vN, u.xz + .71, LODN), N = t * an.z + a * an.x + b * an.y;
      vec3 bump = vec3((t.b - .5) * an.z + (b.b - .5) * an.y, (t.a - .5) * an.z + (a.b - .5) * an.x, (a.a - .5) * an.x + (b.a - .5) * an.y); n = normalize(n - bump * 1.9 * k);
      col *= mix(1., .62 + .76 * N.g, k); ao *= mix(1., .45 + .95 * N.r, k);
    }
    float rel = clamp(s.h / max(max(canopyL(pc, LODC + 1.), canopyL(p, LODC)), 2.), 0., 1.); ao *= mix(.32, 1., smoothstep(.05, .85, rel)); deep = mix(.45, 1., smoothstep(.1, .8, rel));      // low branches stand in the shade of the crown
    w = .35; up = mix(.16, .3, ev);
  } else {
    n = groundNormal(p, max(8., fp)); float nv = max(-dot(rd, n), .06); vec2 along = normalize(rd.xy + 1e-5), across = vec2(-along.y, along.x);
    vec3 A = autumnAt(p, across * fp, along * min(fp / nv, fp * 16.), 0.), K = kindAt(p), other = seasonAt(p, 1.) * S.x + seasonAt(p, 3.) * S.y + seasonAt(p, 5.) * S.w;
    other *= mix(1., clamp(grey(A) / max(grey(around(p)), .004), .5, 1.8), .6); col = A * S.z + mix(other, A * (1. - S.z), K.g);
  }
  float nl = clamp((dot(n, sun) + w) / (1. + w), 0., 1.), v = nl > 0. ? shadow(s.q + vec3(0., 0., .15 + .5 * s.tree), tx) : 0.;
  col = mix(col, vec3(.8, .83, .88), uSnow * up);
  vec3 E = vKeyE * nl * v * deep + uSkyE * ao * (.55 + .45 * n.z) + (vKeyE * max(vKeyDir.y, 0.) + uSkyE) * .05 * ao;
  return col * E * RECIPROCAL_PI;
}

layout(location = 0) out highp vec4 outColor;
#ifdef VALLEY_EARLY   // the spot found always lies behind the hull
  #ifdef USE_REVERSED_DEPTH_BUFFER
    layout(depth_less) out highp float gl_FragDepth;
  #else
    layout(depth_greater) out highp float gl_FragDepth;
  #endif
#endif
void main() {
  vec3 r = vP - cameraPosition; float dist = length(r); vec3 rd = vec3(r.x, -r.z, r.y) / dist; vec2 p0 = vec2(vP.x, -vP.z); float z0 = vP.y + valleyDrop(p0);
  // level of the maps: the 12 km square, the 33 km square, the rest. Near each edge the finer one has faded to the resolution of the next.
  vec2 a = p0 - vec2(vL[0].x, vL[0].y - 1. / vL[0].z), b = vec2(vL[0].x + 1. / vL[0].z, vL[0].y) - p0; float e0 = min(min(a.x, a.y), min(b.x, b.y));
  a = p0 - vec2(vL[1].x, vL[1].y - 1. / vL[1].z); b = vec2(vL[1].x + 1. / vL[1].z, vL[1].y) - p0; float e1 = min(min(a.x, a.y), min(b.x, b.y));
  LV = e0 > 60. ? 0 : e1 > 200. ? 1 : 2; float edge = LV == 0 ? 2. * (1. - smoothstep(80., 1100., e0)) : LV == 1 ? 2. * (1. - smoothstep(250., 3500., e1)) : 0.;
  float tx0 = LV == 0 ? 2. : LV == 1 ? 8. : 32., fp = dist * uPix; LODC = max(log2(fp / tx0), edge); LODC = max(LODC, 0.); LODG = max(LODC - 1., 0.); float tx = tx0 * exp2(LODC);
  FINE = LV == 0 && fp < 4.; LODN = max(log2(fp * 256. / CLUMP), 0.);
  // along the ray: long steps where nothing can be in the way, short ones close to crowns, then halving until the spot is found
  float base = max(tx, 2.6) * .9, cell = (LV == 0 ? 12. : LV == 1 ? 32. : 128.) * .95 / max(length(rd.xy), .05), t = 0., was = 0.; vec3 q; Spot s; bool hit = false; int used = 0;
  for (int i = 0; i < STEPS; i++) {
    used = i;
    q = vec3(p0, z0) + rd * t; float g = ground(q.xy), c = canopy(q.xy), h = q.z - g;
    if (h < c) { hit = true; break; }
    if (h > 60.) break;
    float free = (h - reach(q.xy)) / max(-rd.z, .004); was = t; t += free > base ? min(free, cell) : max(base, (h - c) * .4);
  }
  if (!hit) { if (rd.z > -.002 || q.z - ground(q.xy) > 60.) {   // nothing here: leave the pixel to the sky. No discard, it would switch the early depth test off.
    outColor = vec4(0., 0., 0., 1.);
    #ifdef USE_REVERSED_DEPTH_BUFFER
      gl_FragDepth = 0.;
    #else
      gl_FragDepth = 1.;
    #endif
    return; } }
  else if (t > 0.) for (int i = 0; i < 6; i++) { float m = .5 * (was + t); q = vec3(p0, z0) + rd * m; if (q.z - ground(q.xy) < canopy(q.xy)) t = m; else was = m; }
  q = vec3(p0, z0) + rd * t; s.q = q; s.h = max(q.z - ground(q.xy), 0.); float c = canopy(q.xy); s.tree = c > 1.2 && s.h > .15 ? 1. : 0.;
  vec3 col = lit(s, rd, fp, tx);
  vec3 sc = vec3(q.x, q.z - valleyDrop(q.xy), -q.y); vec4 cp = projectionMatrix * (viewMatrix * vec4(sc, 1.));
  #ifdef USE_REVERSED_DEPTH_BUFFER
    gl_FragDepth = cp.z / cp.w;
  #else
    gl_FragDepth = cp.z / cp.w * .5 + .5;
  #endif
  if (uDbg == 1) col = uSkyE * vec3(float(used) / float(STEPS), hit ? .2 : 0., hit ? 0. : 1.); if (uDbg == 2) col = uSkyE * (LV == 0 ? vec3(.5, 0., 0.) : LV == 1 ? vec3(0., .5, 0.) : vec3(0., 0., .5)) * (s.tree + .3); if (uDbg == 3) col = autumnAt(q.xy, vec2(fp, 0.), vec2(0., fp), 0.) * (uSkyE + uSunE) * .3; if (uDbg == 4) col = uSkyE * (normalAt(q.xy, tx) * .5 + .5) * .5;
  outColor = vec4(col, 1.);
}`;function O(t,n,r=!1){let i=new e(new Uint8Array([255,255,255,255]),1,1);i.needsUpdate=!0;let a=new o({name:`valley`,glslVersion:s,vertexShader:E,fragmentShader:D,defines:{STEPS:96,...r?{VALLEY_EARLY:``}:{}},uniforms:{...t,...n,uPix:{value:.001},uDbg:{value:0},vKeyDir:{value:new f(0,1,0)},vKeyE:{value:new d},vN:{value:T()},vFar:{value:i},vFarK:{value:new c}}});return a.toneMapped=!1,a}var k,A,j,M=new p,N={name:`valley`,async load(e,n){let r=await e.assets.json(`valley/index.json`),i=k=new w(e.renderer,e.assets,r),o=e.renderer.getContext(),s=!!o.getExtension(`EXT_conservative_depth`);if(s){let e=o.shaderSource;o.shaderSource=(t,n)=>e.call(o,t,n.includes(`VALLEY_EARLY`)?n.replace(`#version 300 es`,`#version 300 es
#extension GL_EXT_conservative_depth : require`):n)}await i.base(n),A=O(e.globals,i.uniforms,s),j=new t,j.name=`valley`,A.uniforms.uDbg.value=+(e.flags.get(`vdbg`)??0),i.hull.forEach((e,t)=>{let n=new g;n.setAttribute(`position`,new m(e.pos,3)),n.setIndex(new m(e.idx,1)),n.computeBoundingSphere();let r=new a(n,A);r.name=`valley-`+t,r.matrixAutoUpdate=!1,r.renderOrder=40,j.add(r)}),e.scene.add(j);let c=r.core;e.addGround((e,t)=>{if(e>c[0]&&e<c[2]&&-t>c[1]&&-t<c[3])return null;let n=i.ground.height(e,t);return n===null?null:{y:n,surface:`grass`}},{base:!0}),i.fine(()=>e.camera.position).catch(e=>console.warn(`[valley]`,e)),globalThis.__valley={store:k,material:A,group:j}},update(e){let t=e.globals,n=A.uniforms,r=e.camera;k.flush(performance.now()/1e3),e.renderer.getDrawingBufferSize(M),n.uPix.value=2*Math.tan(r.fov*Math.PI/360)/M.y;let i=t.uSunE.value.g*Math.max(t.uSunDir.value.y,0)>=(t.uMoonE?.value.g??0)*Math.max(t.uMoonDir.value.y,0);n.vKeyDir.value.copy(i?t.uSunDir.value:t.uMoonDir.value),n.vKeyE.value.copy(i?t.uSunE.value:t.uMoonE.value)},pending(){return k?.waiting??0},dispose(){k?.dispose()}};export{N as default};