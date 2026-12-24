"""Download the full Arts Quad tarball from the one archived capture that serves byte ranges, a few patient connections at a time.
The archive takes one to two minutes before the first byte, so pieces are large and every piece resumes where it stopped."""
import subprocess, os, sys, time, threading, queue
U = "https://web.archive.org/web/20201027234807id_/http://vision.soic.indiana.edu/disco_files/ArtsQuad_dataset.tar"
SIZE = 8718817280; STEP = 192 << 20; D = os.path.expanduser("~/data/quad/parts"); os.makedirs(D, exist_ok=True)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6; first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
q = queue.Queue(); todo = [(i, a, min(a + STEP, SIZE)) for i, a in enumerate(range(0, SIZE, STEP)) if a + STEP > first]
for j in todo: q.put(j)
lock = threading.Lock(); done = [0]
def log(*a):
    with lock: print(time.strftime("%T"), *a, flush=True)
def work(k):
    time.sleep(k * 4)
    while True:
        try: i, a, b = q.get_nowait()
        except queue.Empty: return
        f = f"{D}/p{i:03d}"; n = 0
        while True:
            have = os.path.getsize(f) if os.path.exists(f) else 0
            if have >= b - a: break
            n += 1; t = time.time()
            with open(f, "ab") as h: r = subprocess.run(["curl", "-sSf", "-L", "--connect-timeout", "60", "--max-time", "3600", "--speed-limit", "1000", "--speed-time", "400", "-r", f"{a+have}-{b-1}", U], stdout=h, stderr=subprocess.PIPE, text=True)
            got = os.path.getsize(f) - have; log(f"part {i} try {n} got {got>>20} MB in {time.time()-t:.0f} s", r.stderr.strip()[-120:])
            if got == 0: time.sleep(min(30 * n, 180))
        if os.path.getsize(f) > b - a: os.remove(f); q.put((i, a, b)); continue
        done[0] += 1; log(f"part {i} complete, {done[0]} of {len(todo)}")
T = [threading.Thread(target=work, args=(k,)) for k in range(N)]; [t.start() for t in T]; [t.join() for t in T]; print("ALL_PARTS", flush=True)
