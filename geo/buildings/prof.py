import sys, json, time, cProfile, pstats, roofs as R
R.init(); B = {b["id"]: b for b in json.load(open(R.S+"/footprints.json"))}
R.one(B["w545214402"])
for i in sys.argv[1:]:
    t = time.time(); r = R.one(B[i], keep=True); ft = r["_"][3]; print(i, round(time.time()-t, 2), "s", "points", len(ft.U), "blocks", len(ft.B), "lines", [len(l) for l in ft.lines], r["fit"][4], flush=True)
p = cProfile.Profile(); p.enable(); R.one(B[sys.argv[1]]); p.disable(); pstats.Stats(p).sort_stats("tottime").print_stats(14)
