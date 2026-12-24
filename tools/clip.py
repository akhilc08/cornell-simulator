"""Measures flicker between consecutive frames: what is left after camera motion is cancelled with optical flow and slow change is removed."""
import sys, json, glob, subprocess, numpy as np, cv2
cv2.setNumThreads(6)
d, j = sys.argv[1], json.loads(sys.argv[2]); F = sorted(glob.glob(d+"/f/*.jpg")); name = (j.get("view") or "clip") + "-" + ("play" if j.get("play") else j["move"]) + (("-"+j["tag"]) if j["tag"] else "")
if len(F) < 5: sys.exit("too few frames")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "12" if j.get("play") and not j.get("smooth") else str(60/float(j.get("every", 2))) if j.get("smooth") else "30", "-i", d+"/f/%04d.jpg", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", f"{d}/{name}.mp4"])
if j.get("play"):
    T = np.array(json.load(open(d+"/track.json")), float); T = T[np.r_[True, np.diff(T[:, 0]) > 0.5]]; dt = np.diff(T[:, 0])/1000; P = T[:, 1:4]; D = np.diff(P, axis=0); step = np.linalg.norm(D[:, [0, 2]], axis=1); mv = step > 1e-3
    print(f"played {len(T)} frames in {(T[-1,0]-T[0,0])/1000:.1f} s; travelled {step.sum():.1f} m; frame ms median {1000*np.median(dt):.1f}, 99% {1000*np.percentile(dt,99):.1f}, worst {1000*dt.max():.0f}")
    print(f"eye above ground {T[:,4].min():.2f} to {T[:,4].max():.2f} m; biggest single jump sideways {step.max():.2f} m, up or down {np.abs(D[:,1]).max():.2f} m; stood still {100*(1-mv.mean()):.0f}% of frames")
    if T.shape[1] > 6:
        V = D/dt[:, None]; sp = np.linalg.norm(V, axis=1); h = np.maximum(T[1:, 4], 1.7); yaw = np.unwrap(np.radians(T[:, 6]))*57.3; w = np.abs(np.diff(yaw))/dt; wp = np.abs(np.diff(T[:, 7]))/dt; rel = sp/h
        # A jolt: speed that changes within one frame by more than a hand or a leg could do, measured against the height (what the eye sees of it).
        j = np.linalg.norm(np.diff(V, axis=0), axis=1)/h[1:]; ok = (dt[1:] < .03) & (dt[:-1] < .03); jolts = np.where(ok & (j > 1.2))[0]; turnj = np.where(ok & (np.abs(np.diff(np.diff(yaw)/dt)) > 60))[0]
        print(f"speed: median while moving {np.median(sp[mv]) if mv.any() else 0:.1f}, max {sp.max():.1f} m/s ({rel.max():.1f} heights/s); turning max {w.max():.0f} deg/s, tilting max {wp.max():.0f} deg/s; jolts {len(jolts)} in motion {[round(float(T[k,0]-T[0,0])/1000,1) for k in jolts[:8]]}, {len(turnj)} in turning {[round(float(T[k,0]-T[0,0])/1000,1) for k in turnj[:8]]}")
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        t = (T[:, 0]-T[0, 0])/1000; fig, ax = plt.subplots(5, 1, figsize=(13, 11), sharex=True, constrained_layout=True)
        ax[0].plot(t, T[:, 2], lw=1, label="camera y"); ax[0].plot(t, T[:, 2]-T[:, 4], lw=1, label="ground"); ax[1].plot(t[1:], sp, lw=.8, label="speed m/s"); ax[1].plot(t[1:], V[:, 1], lw=.8, label="vertical m/s"); ax[2].plot(t, yaw, lw=1, label="heading deg"); ax[2].plot(t, T[:, 7], lw=1, label="tilt deg"); ax[2].plot(t, T[:, 8], lw=1, label="fov")
        ax[3].plot(t, T[:, 1], lw=1, label="east"); ax[3].plot(t, -T[:, 3], lw=1, label="north"); ax[4].plot(t[1:], dt*1000, lw=.8, label="frame ms"); ax[4].plot(t[2:], j*10, lw=.8, label="jolt x10")
        for a in ax: a.legend(loc="upper right", fontsize=8); a.grid(alpha=.3)
        fig.savefig(f"{d}/{name}-track.png", dpi=80)
    I = [cv2.imread(F[k]) for k in np.linspace(0, len(F)-1, 9).astype(int)]; h = 360; I = [cv2.resize(i, (int(i.shape[1]*h/i.shape[0]), h)) for i in I]
    cv2.imwrite(f"{d}/{name}-sheet.jpg", np.vstack([np.hstack(I[r*3:r*3+3]) for r in range(3)]), [1, 88]); sys.exit()
C = [cv2.imread(f) for f in F]; G = [cv2.cvtColor(c, cv2.COLOR_BGR2GRAY) for c in C]; H, W = G[0].shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); still = j["move"] == "still"
fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); g2 = None if still else [cv2.resize(g, (W//2, H//2), interpolation=cv2.INTER_AREA) for g in G]; acc = np.zeros((H, W), np.float32); per = []
def warp(a, b):
    if still: return G[b].astype(np.float32)
    f = cv2.resize(fl.calc(g2[a], g2[b], None), (W, H))*2; return cv2.remap(G[b], xx+f[..., 0], yy+f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
for t in range(1, len(G)-1):
    p, n, c = warp(t, t-1), warp(t, t+1), G[t].astype(np.float32); lo, hi = np.minimum(p, n), np.maximum(p, n)
    e = np.maximum(np.maximum(c-hi, lo-c), 0); e[:8] = e[-8:] = 0; e[:, :8] = e[:, -8:] = 0; acc += e; per.append(float(e.mean()))   # a value outside both neighbours blinked
acc /= len(per); per = np.array(per); S = cv2.GaussianBlur(acc, (0, 0), 12)
med = np.median(per); pops = [int(i+1) for i in np.where(per > med*3+0.15)[0]]
print(f"flicker mean {acc.mean():.3f}, worst 1% of picture {np.percentile(acc,99):.2f}, share of picture blinking more than 4 levels {100*(acc>4).mean():.2f}%   (guide: calm below 0.15 / 2 / 0.2%)")
print("sudden change (pop) at frames:", pops or "none")
heat = cv2.applyColorMap(np.clip(acc*32, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO); ov = cv2.addWeighted(C[len(C)//2], .45, heat, .9, 0)
cv2.imwrite(f"{d}/{name}-sheet.jpg", np.vstack([np.hstack([C[0], C[-1]]), np.hstack([C[len(C)//2], ov])]), [1, 88]); Q, rows = S.copy(), []
for k in range(3):
    y, x = np.unravel_index(Q.argmax(), Q.shape); s = 48; y, x = int(np.clip(y, s, H-s)), int(np.clip(x, s, W-s)); print(f"worst place {k+1}: pixel {x},{y} strength {Q[y,x]:.2f}")
    m = pops[0] if pops and k == 0 else len(C)//2; m = int(np.clip(m, 3, len(C)-5)); rows.append(np.hstack([cv2.resize(C[i][y-s:y+s, x-s:x+s], (224, 224), interpolation=cv2.INTER_NEAREST) for i in range(m-2, m+4)])); cv2.circle(Q, (x, y), 110, 0, -1)
cv2.imwrite(f"{d}/{name}-worst.jpg", np.vstack(rows), [1, 90])
