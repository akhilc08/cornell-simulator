import{V as e,Yn as t,_r as n,gr as r,xt as i}from"./three.core-H9HhZSc1.js";var a=Array.from({length:4},()=>new n),o=Array.from({length:4},()=>new n),s=Array.from({length:4},()=>new n),c=new n,l=new n,u=new r,d=.06,f={faLampAt:{value:a},faLampEnd:{value:o},faLampHow:{value:s},faLampAll:{value:c},faLampOn:{value:l}},p=[1,.42,.07],m=175,h=130,g=globalThis.__lampList=[],_=[],v=new r(1e9,0,0),y=new r,b=new i,x=new e,S=new t,C=new t,w=0,T=e=>e.b?y.copy(e.a).lerp(e.b,.5):e.a;function E(e,t){return e>.01?Math.sqrt(e)*t/(t+.0015)*(1+.7/(1+t/.03)):0}var D={add(e){g.push(e)},count:()=>g.length,strongest(e,t,n,r,i=0){if(!l.w)return 0;let c=Math.max(.004,i/Math.max(l.y,1e-9));for(let e of r)e.e=0;for(let i=0;i<l.w;i++){let l=a[i],u=o[i],d=s[i],f=l.x-e,p=l.y-t,m=l.z-n,h=Math.min(1,Math.max(0,-(f*u.x+p*u.y+m*u.z)*u.w));f+=u.x*h,p+=u.y*h,m+=u.z*h;let g=f*f+p*p+m*m,_=Math.max(1-g*d.x,0),v=l.w*_*_/(g+d.y)*Math.max(p,0)/Math.sqrt(g+.001);c+=v;let y=r[0];if(v>y.e)r[1]&&Object.assign(r[1],y);else if(!(y=r[1])||v<=y.e)continue;y.x=e+f,y.y=t+p,y.z=n+m,y.e=v}return c},update(e,t,n){let r=E(t,n),i=e.position;if(!r||!g.length||globalThis.__lampsOff){l.w=0,u.set(0,0,0);return}if(w!==g.length){w=g.length,_.length=0;for(let e of g)_.push({l:e,d:0,k:0});v.x=1e9}if(v.distanceToSquared(i)>.05){v.copy(i);for(let e of _)e.d=Math.max(0,i.distanceTo(T(e.l))-(e.l.lead??0));_.sort((e,t)=>e.d-t.d);let e=Math.min(_[4]?.d??h,h);_.forEach((t,n)=>{t.k=n<4?Math.min(1,(e-t.d)/Math.max(8,e*.2)):0})}b.multiplyMatrices(e.projectionMatrix,e.matrixWorldInverse),x.setFromProjectionMatrix(b,e.coordinateSystem,e.reversedDepth);let f=0;for(let e=0;e<_.length&&e<4;e++){let{l:t,k:n}=_[e];if(n<=.004)break;if(S.center.copy(T(t)),S.radius=t.reach+(t.b?t.a.distanceTo(t.b)/2:0),!x.intersectsSphere(S))continue;let r=t.b??t.a,i=r.distanceToSquared(t.a);a[f].set(t.a.x,t.a.y,t.a.z,n*t.power),o[f].set(r.x-t.a.x,r.y-t.a.y,r.z-t.a.z,i>.01?1/i:0),s[f].set(1/(t.reach*t.reach),t.soft??.02,+!!t.post,0),f?C.union(S):C.copy(S),f++}for(let e=f;e<4;e++)a[e].set(0,-1e4,0,0),s[e].set(1,1,0,0);f&&c.set(C.center.x,C.center.y,C.center.z,C.radius*C.radius);let y=m*r;l.set(y*p[0],y*p[1],y*p[2],f),u.set(l.x,l.y,l.z).multiplyScalar(d)}},O=e=>Array.from({length:4},(t,n)=>e(n)).join(`
  `),k=`
uniform vec4 faLampAt[4], faLampEnd[4], faLampHow[4];   // place and share of light; way to the other end, 1 / its length squared; 1 / reach squared, softness, 1 = lantern on a post
uniform vec4 faLampOn, faLampAll;                                            // light of one lantern, number of lamps (0 by day); ball around all they reach
float faLamp1(vec3 P, vec3 N, vec4 A, vec4 B, vec4 H) {
  vec3 d = A.xyz - P; d += B.xyz * clamp(-dot(d, B.xyz) * B.w, 0., 1.); float r2 = dot(d, d) + 1e-3, w = max(1. - r2 * H.x, 0.), q = inversesqrt(r2), up = d.y * q;
  return A.w * w * w / (r2 + H.y) * max(dot(N, d) * q, 0.) * (1. - H.z * (1. - clamp(up * 2. + 1.5, 0., 1.) * (1. - .7 * clamp((up - .8) * 5.3, 0., 1.))));
}
float faLamp0(vec3 P, vec4 A, vec4 B, vec4 H) {
  vec3 d = A.xyz - P; d += B.xyz * clamp(-dot(d, B.xyz) * B.w, 0., 1.); float r2 = dot(d, d), w = max(1. - r2 * H.x, 0.);
  return A.w * w * w / (r2 + H.y + .8) * .24 * (1. - H.z * .5 * clamp((d.y * d.y - .64 * r2) * 5., 0., 1.));
}
/** Light of the nearest lamps on a surface. */
vec3 faLamps(vec3 P, vec3 N) {
  vec3 c = P - faLampAll.xyz; if (faLampOn.w < .5 || dot(c, c) > faLampAll.w) return vec3(0.); float e = 0.;
  ${O(e=>`e += faLamp1(P, N, faLampAt[${e}], faLampEnd[${e}], faLampHow[${e}]);`)}
  return faLampOn.rgb * e;
}
/** The same for leaves and grass, from all sides. */
vec3 faLampsLeaf(vec3 P) {
  vec3 c = P - faLampAll.xyz; if (faLampOn.w < .5 || dot(c, c) > faLampAll.w) return vec3(0.); float e = 0.;
  ${O(e=>`e += faLamp0(P, faLampAt[${e}], faLampEnd[${e}], faLampHow[${e}]);`)}
  return faLampOn.rgb * e;
}
`;export{E as a,p as i,u as n,D as o,f as r,k as t};