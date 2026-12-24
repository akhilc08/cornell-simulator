import{_r as e,g as t,gr as n,yt as r}from"./three.core-H9HhZSc1.js";var i={at:new n,color:new t(0,0,0),through:1},a={uFogGlowP:{value:new e},uFogGlowC:{value:new t}};function o(e,t,n){let o=i,s=a,c=e.distanceTo(o.at),l=(e.y+o.at.y)/2,u=t.x*Math.exp(-(l-t.z)/t.y)+.0035*n;o.through=Math.exp(-u*c);let d=r.smoothstep(u,4e-4,.009),f=o.color.r>0&&d>.01;s.uFogGlowP.value.set(o.at.x,o.at.y,o.at.z,f?5+7*d:0),f&&s.uFogGlowC.value.copy(o.color).multiplyScalar(.5*Math.min(1,c/120)*d*o.through**.45)}var s=`
uniform vec4 uFogGlowP; uniform vec3 uFogGlowC;   // w: size of the glow in metres, 0 = none
/** d: direction of the pixel, L: metres to what it shows. */
vec3 fogGlow(vec3 eye, vec3 d, float L) {
  if (uFogGlowP.w <= 0.) return vec3(0.); vec3 q = uFogGlowP.xyz - eye; float b = dot(q, d); if (b <= 0.) return vec3(0.);
  q -= d * b; float r = dot(q, q) / (uFogGlowP.w * uFogGlowP.w); return uFogGlowC * smoothstep(-14., -2., L - b) / ((1. + r) * sqrt(1. + r));
}
`;export{o as i,s as n,a as r,i as t};