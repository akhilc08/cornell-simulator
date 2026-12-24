"""The atmosphere's scattering table (half floats, from the @takram/three-atmosphere package) with its bytes sorted, then deflated: 8.4 -> 3.9 MB, exact.
Layout: for each of the four channels all low bytes in order, then for each channel all high bytes. Read by core/sky-atmosphere.ts. Run again when the package is updated."""
import os, zlib, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../web'); a = np.fromfile(os.path.join(R, 'node_modules/@takram/three-atmosphere/assets/scattering.bin'), np.uint16)
q = np.moveaxis(a.reshape(-1, 4), 1, 0).reshape(-1); v = np.concatenate([(q & 255).astype(np.uint8), (q >> 8).astype(np.uint8)]); o = os.path.join(R, 'public/gen/sky'); os.makedirs(o, exist_ok=True); z = zlib.compress(v.tobytes(), 9)
open(os.path.join(o, 'scattering.z'), 'wb').write(z); b = np.frombuffer(zlib.decompress(z), np.uint8); n = a.size; back = (b[:n].astype(np.uint16) | b[n:].astype(np.uint16) << 8).reshape(4, -1).T.reshape(-1); assert np.array_equal(a, back); print(len(a) * 2, '->', len(z))
