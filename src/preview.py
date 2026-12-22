"""Tiny z-buffer renderer that reads the built .mesh back and poses the booms."""
import struct, sys, zlib, numpy as np
def rot(ax, d):
    ax = np.array(ax, float); t = np.radians(d); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def load(p):
    b = open(p, 'rb').read(); _, v, n, ns, nv, ni = struct.unpack_from('<4s5I', b); o = 24; P = []
    for i in range(n): P.append((b[o:o + 32].split(b'\0')[0].decode(), *struct.unpack_from('<i7f', b, o + 32))); o += 64
    S = [struct.unpack_from('<5I', b, o + 20 * i) for i in range(ns)]; o += 20 * ns
    V = np.frombuffer(b, np.dtype([('p', '<3f4'), ('n', '<3f4'), ('c', 'u1', 4)]), nv, o); I = np.frombuffer(b, '<u4', ni, o + 28 * nv); assert o + 28 * nv + 4 * ni == len(b)
    return P, S, V, I
def pose(P, S, V, I, a=0, b=0, out=0, slew=0, leg=0, turn={}):
    W = {}; T = []; C = []
    J = {'turret': rot((0, 1, 0), slew), 'lower': rot((1, 0, 0), a), 'upper': rot((-1, 0, 0), b), 'basket': rot((1, 0, 0), b - a), **turn}
    for i, (n, par, x, y, z, *q) in enumerate(P):
        R0, t0 = W[par] if par >= 0 else (np.eye(3), np.zeros(3)); off = np.array([x, y, z])
        if n == 'tip': off[2] += out
        if n[:4] == 'leg_': off += leg * np.array([.35 * np.sign(x), -.9367, 0])
        W[i] = (R0 @ J.get(n, np.eye(3)), R0 @ off + t0)
    names = {p[0]: i for i, p in enumerate(P)}
    A, B = W[names['lift_barrel']][1], W[names['lift_rod']][1]
    for i, f, t in ((names['lift_barrel'], A, B), (names['lift_rod'], B, A)):
        w = (t - f) / np.linalg.norm(t - f); x = W[names['turret']][0] @ np.array([1, 0, 0]); W[i] = (np.stack([x, np.cross(w, x), w], 1), f)
    for pi, m, f, c, _ in S:
        v = V[I[f:f + c]]; T.append((v['p'] @ W[pi][0].T + W[pi][1]).reshape(-1, 3, 3)); C.append(v['c'][::3, :3])
    return np.concatenate(T), np.concatenate(C), W, names, np.linalg.norm(A - B)
def draw(T, C, eye, at, w=760, h=560, f=2.1):
    eye, at = np.array(eye, float), np.array(at, float); z = at - eye; z /= np.linalg.norm(z); x = np.cross(z, (0, 1, 0)); x /= np.linalg.norm(x); y = np.cross(x, z)
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; keep = ((T - eye) @ z > .02).all(1) & (np.einsum('ij,ij->i', N, T[:, 0] - eye) < 0)
    T, C, N = T[keep], C[keep], N[keep]; L = np.array([.45, .8, .4]); L /= np.linalg.norm(L); col = C * (.45 + .55 * np.clip(N @ L, 0, 1))[:, None]
    Q = T - eye; cx, cy, cz = Q @ x, Q @ y, Q @ z; X = w / 2 + cx / cz * f * h / 2; Y = h / 2 - cy / cz * f * h / 2; img = np.full((h, w, 3), (176, 198, 214), float); zb = np.zeros((h, w))
    for i in range(len(T)):
        px, py, iz = X[i], Y[i], 1 / cz[i]; x0, x1, y0, y1 = max(int(px.min()), 0), min(int(px.max()) + 1, w - 1), max(int(py.min()), 0), min(int(py.max()) + 1, h - 1)
        if x0 > x1 or y0 > y1: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); d = (px[1] - px[0]) * (py[2] - py[0]) - (px[2] - px[0]) * (py[1] - py[0])
        if abs(d) < 1e-9: continue
        u = ((gx - px[0]) * (py[2] - py[0]) - (px[2] - px[0]) * (gy - py[0])) / d; v = ((px[1] - px[0]) * (gy - py[0]) - (gx - px[0]) * (py[1] - py[0])) / d
        q = iz[0] + u * (iz[1] - iz[0]) + v * (iz[2] - iz[0]); zz = zb[y0:y1 + 1, x0:x1 + 1]; m = (u >= 0) & (v >= 0) & (u + v <= 1) & (q > zz); zz[m] = q[m]; img[y0:y1 + 1, x0:x1 + 1][m] = col[i]
    return img.clip(0, 255).astype('u1')
def png(p, a):
    h, w, _ = a.shape; raw = b''.join(b'\0' + a[i].tobytes() for i in range(h)); c = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d)); open(p, 'wb').write(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>2I5B', w, h, 8, 2, 0, 0, 0)) + c(b'IDAT', zlib.compress(raw)) + c(b'IEND', b''))
if __name__ == '__main__':
    M = load(sys.argv[1]); out = []
    for kw, eye, at in (({}, (7.2, 3.8, 9), (0, 1.75, 0.2)), ({}, (7.2, 5, -9.5), (0, 1.75, -.6)), (dict(a=70, b=120, out=2, slew=0, leg=.5), (15, 5, 11), (0, 5.8, 0)), (dict(a=45, b=60, out=3, slew=80, leg=.5), (10, 7, 13), (2.5, 4, 0))):
        T, C, W, n, r = pose(*M, **kw); out.append(draw(T, C, eye, at)); print(kw, 'bucket pin', W[n['basket']][1].round(2), 'lift ram pin to pin %.2f' % r)
    png(sys.argv[2], np.concatenate([np.concatenate(out[:2], 1), np.concatenate(out[2:], 1)]))
