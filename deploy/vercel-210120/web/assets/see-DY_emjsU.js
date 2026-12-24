var e=`uniform vec3 qtMe; uniform float qtSnow;
float qtSee(vec3 p, float least) {
  if (qtMe.z < .5) return 1.; vec3 a = cameraPosition, d = vec3(qtMe.x, a.y - .75, qtMe.y) - a; float L = max(length(d), .5), t = dot(p - a, d) / (L * L); if (t > .95 || t < -.4) return 1.;
  float far = length(p - a - d * clamp(t, 0., 1.)), w = smoothstep(0., .75, far - mix(.45, .7, clamp(t, 0., 1.))); return mix(least, 1., max(w, smoothstep(.8, .95, t)));
}
`;function t(t,n,r=.1){Object.assign(t.uniforms,{qtMe:n.uMe,qtSnow:n.uSnow,seeFrame:n.uFrame}),t.fragmentShader=t.fragmentShader.replace(`#include <common>`,`#include <common>
${e}uniform float seeFrame; float seeDrop = 0.;`).replace(`#include <normal_fragment_begin>`,`{ float w = qtSee(vFaPos, ${r.toFixed(2)}); if (w < .999 && fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * seeFrame, vec2(.06711056, .00583715)))) >= w) seeDrop = 1.; }
#include <normal_fragment_begin>`).replace(`#include <dithering_fragment>`,`#include <dithering_fragment>
if (seeDrop > .5) discard;`)}export{t as n,e as t};