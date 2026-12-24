"""Join the downloaded pieces (2016 capture, stream a from 1.3e9, stream b from 2.5e9) into one readable tar stream and unpack the photos
that are complete.  Run it as often as you like while the streams are still arriving."""
import os, tarfile, io, sys
Q = os.path.expanduser("~/data/quad"); IMG = f"{Q}/img"; S = [(0, f"{Q}/ArtsQuad_2016.tar"), (1300000000, f"{Q}/st/a"), (2500000000, f"{Q}/st/b")]
def pieces():
    out = []
    for o, f in S:
        for g in (f, f + ".part"):
            if os.path.exists(g) and os.path.getsize(g): out.append((o, g)); o += os.path.getsize(g)
    return out
class Joined(io.RawIOBase):
    def __init__(s): s.p = pieces(); s.pos = 0; s.fh = {}
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.pos
    def seek(s, o, w=0): s.pos = o if w == 0 else s.pos + o; return s.pos
    def read(s, n=-1):
        out = b""
        while n > 0:
            for o, f in reversed(s.p):
                z = os.path.getsize(f)
                if o <= s.pos < o + z:
                    h = s.fh.setdefault(f, open(f, "rb")); h.seek(s.pos - o); b = h.read(min(n, o + z - s.pos)); break
            else: return out
            if not b: return out
            out += b; n -= len(b); s.pos += len(b)
        return out
if __name__ == "__main__":
    P = pieces(); print([(o, os.path.basename(f), os.path.getsize(f)) for o, f in P]); a, b = open(P[0][1], "rb"), open(next(f for o, f in P if o == 1300000000), "rb"); a.seek(1300000000); n = min(os.path.getsize(P[0][1]) - 1300000000, 60 << 20)
    if n > 0: print("overlap of the two captures identical:", a.read(n) == b.read(n), n >> 20, "MB")
    j = Joined(); have = {f: os.path.getsize(f"{IMG}/{f}") for f in os.listdir(IMG)}; new = tot = 0; h = None
    try:
        t = tarfile.open(fileobj=j, mode="r:")
        for h in t:
            if not h.name.endswith(".jpg"): continue
            f = os.path.basename(h.name); tot += 1
            if have.get(f) == h.size: continue
            d = t.extractfile(h).read()
            if len(d) < h.size: print("stopped inside", f); break
            open(f"{IMG}/{f}.tmp", "wb").write(d); os.replace(f"{IMG}/{f}.tmp", f"{IMG}/{f}"); new += 1
            for x in (f"{Q}/seg/{f[:-4]}.png", f"{Q}/sfm/feat/{f}.npz"):
                if f in have and os.path.exists(x): os.remove(x)      # it was a cut-off copy before
    except (tarfile.TarError, EOFError) as e: print("end of data:", repr(e)[:100])
    print("photos in reach", tot, "new", new, "on disk", len(os.listdir(IMG)), "read to", j.pos)
