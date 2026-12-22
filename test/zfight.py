"""Finds faces of two colours lying in one plane over each other, which flicker in the game: python3 test/zfight.py file.mesh"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from preview import load
GAP, AREA = .0025, 2e-5                                     # metres apart, square metres shared

def clip(A, B):
    """Area two flat triangles share (Sutherland-Hodgman)."""
    def ccw(T): return T if np.cross(T[1] - T[0], T[2] - T[0]) > 0 else T[::-1]
    P, B = list(ccw(A)), ccw(B)
    for i in range(3):
        a, e = B[i], B[(i + 1) % 3] - B[i]; Q = []; s = [e[0] * (p[1] - a[1]) - e[1] * (p[0] - a[0]) for p in P]
        for j in range(len(P)):
            k = (j + 1) % len(P)
            if s[j] >= 0: Q.append(P[j])
            if s[j] * s[k] < 0: Q.append(P[j] + (P[k] - P[j]) * s[j] / (s[j] - s[k]))
        P = Q
        if len(P) < 3: return 0
    P = np.array(P); return abs(np.dot(P[:, 0], np.roll(P[:, 1], -1)) - np.dot(P[:, 1], np.roll(P[:, 0], -1))) / 2

def find(path):
    P, S, V, I = load(path); W = []; out = {}
    for n, par, x, y, z, *q in P: W.append(np.array([x, y, z]) + (W[par] if par >= 0 else 0))
    for pi, m, f, c, _ in S:
        v = V[I[f:f + c]]; T = (v['p'] + W[pi]).reshape(-1, 3, 3).astype(float); C = v['c'][::3, :3].astype(int)
        N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(N, axis=1); ok = L > 1e-7; T, C, N = T[ok], C[ok], N[ok] / L[ok][:, None]
        D = np.einsum('ij,ij->i', N, T[:, 0]); lo, hi = T.min(1), T.max(1)
        for i in range(len(T)):
            j = np.arange(i + 1, len(T)); j = j[(np.abs(D[j] - D[i]) < GAP) & (N[j] @ N[i] > .9998) & (C[j] != C[i]).any(1) & (lo[j] < hi[i] + 1e-6).all(1) & (hi[j] > lo[i] - 1e-6).all(1)]
            if not len(j): continue
            ax = np.argsort(np.abs(N[i]))[:2]
            for k in j:
                a = clip(T[i][:, ax], T[k][:, ax])
                if a > AREA: key = (P[pi][0], tuple(C[i]), tuple(C[k]), tuple(N[i].round(1) + 0.)); g = out.setdefault(key, [0, T[i].mean(0).round(2)]); g[0] += a
    return out
if __name__ == '__main__':
    r = find(sys.argv[1])
    for k, (a, at) in sorted(r.items(), key=lambda x: -x[1][0]): print('FAIL  flicker on %s: %s over %s facing %s, %.0f cm2 near %s' % (*k, a * 1e4, at))
    print('ok    no flickering faces' if not r else '%d places' % len(r)); sys.exit(bool(r))
