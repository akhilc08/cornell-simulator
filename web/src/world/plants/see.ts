// Shared by the trees of the quad and the forest: what stands between the camera and the visitor's own figure thins out.
/** How much of what is here still shows when it comes between the camera and the visitor's own figure (qtMe: its x and z, and whether it is there). */
export const SEE = /* glsl */`uniform vec3 qtMe; uniform float qtSnow;
float qtSee(vec3 p, float least) {
  if (qtMe.z < .5) return 1.; vec3 a = cameraPosition, d = vec3(qtMe.x, a.y - .75, qtMe.y) - a; float L = max(length(d), .5), t = dot(p - a, d) / (L * L); if (t > .95 || t < -.4) return 1.;
  float far = length(p - a - d * clamp(t, 0., 1.)), w = smoothstep(0., .75, far - mix(.45, .7, clamp(t, 0., 1.))); return mix(least, 1., max(w, smoothstep(.8, .95, t)));
}
`

/** For plants with a shader of their own: call it last in onBeforeCompile of a material that goes through ctx.shade(). `at` is where colour is made. Pixels are only marked there and dropped at the very end. */
export function seeThrough(s: { uniforms: Record<string, any>; fragmentShader: string }, globals: Record<string, any>, least = .1): void {
  Object.assign(s.uniforms, { qtMe: globals.uMe, qtSnow: globals.uSnow, seeFrame: globals.uFrame })
  s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${SEE}uniform float seeFrame; float seeDrop = 0.;`)
    .replace('#include <normal_fragment_begin>', `{ float w = qtSee(vFaPos, ${least.toFixed(2)}); if (w < .999 && fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * seeFrame, vec2(.06711056, .00583715)))) >= w) seeDrop = 1.; }\n#include <normal_fragment_begin>`)
    .replace('#include <dithering_fragment>', '#include <dithering_fragment>\nif (seeDrop > .5) discard;')
}
