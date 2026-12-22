"""Dirt Town .mesh (DIGM v2) writer and a few flat-shaded primitives. +x left, +y up, +z forward, metres."""
import math, struct
import numpy as np

class Part:
    def __init__(self, name, at=(0, 0, 0), parent=None):
        self.name, self.at, self.parent, self.tris = name, np.array(at, float), parent, []   # `at` in item frame

    def quad(self, a, b, c, d, col): self.tris += [(a, b, c, col), (a, c, d, col)]

    def convex(self, faces, col):
        """Faces as point loops; each is wound to look away from the solid's middle."""
        mid = np.mean([p for f in faces for p in f], axis=0)
        for f in faces:
            f = [np.array(p, float) for p in f]
            n = sum(np.cross(f[i] - f[0], f[i + 1] - f[0]) for i in range(1, len(f) - 1))
            if np.dot(n, np.mean(f, axis=0) - mid) < 0: f = f[::-1]
            for i in range(1, len(f) - 1): self.tris.append((f[0], f[i], f[i + 1], col))

    def box(self, at, half, col):
        x, y, z = at; a, b, c = half
        self.prism([(z - c, y - b), (z + c, y - b), (z + c, y + b), (z - c, y + b)], x - a, x + a, col)

    def prism(self, zy, x0, x1, col):
        """A convex side profile of (z, y) points run from x0 to x1."""
        L = [(x0, y, z) for z, y in zy]; R = [(x1, y, z) for z, y in zy]; n = len(zy)
        self.convex([L, R] + [[L[i], L[(i + 1) % n], R[(i + 1) % n], R[i]] for i in range(n)], col)

    def tube(self, a, b, r, col, n=16, r2=None):
        a, b = np.array(a, float), np.array(b, float); w = (b - a) / np.linalg.norm(b - a)
        u = np.cross(w, (0, 1, 0) if abs(w[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(w, u)
        ring = [math.cos(t) * u + math.sin(t) * v for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        A = [a + r * q for q in ring]; B = [b + (r if r2 is None else r2) * q for q in ring]
        self.convex([A, B] + [[A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]] for i in range(n)], col)

def write_mesh(path, parts):
    index = {p.name: i for i, p in enumerate(parts)}
    head, subs, verts, count = b'', b'', [], 0
    for i, p in enumerate(parts):
        par = index[p.parent] if p.parent else -1
        assert par < i, p.name
        rel = p.at - (parts[par].at if p.parent else 0)
        head += p.name.encode().ljust(32, b'\0') + struct.pack('<i7f', par, *rel, 0, 0, 0, 1)
        subs += struct.pack('<5I', i, 10, count, 3 * len(p.tris), 0)
        for a, b, c, col in p.tris:
            n = np.cross(np.subtract(b, a), np.subtract(c, a)); n = n / max(np.linalg.norm(n), 1e-12)
            for q in (a, b, c): verts.append(struct.pack('<6f4B', *(np.array(q, float) - p.at), *n, *col, 255))
        count += 3 * len(p.tris)
    with open(path, 'wb') as f:
        f.write(b'DIGM' + struct.pack('<5I', 2, len(parts), len(parts), count, count) + head + subs
                + b''.join(verts) + np.arange(count, dtype='<u4').tobytes())
    return count // 3
