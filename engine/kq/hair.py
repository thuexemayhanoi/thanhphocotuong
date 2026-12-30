"""Tóc khối: mũ tóc ôm sọ + lọn tóc vuốt có vân sợi."""
import math
import numpy as np
from .geo import Part, norm, smooth, bez, V

def sph(az, el):
    """az 0 = trước mặt (−Y), dương sang trái nhân vật (+X)"""
    return V(math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))
def clump(A, pts, wd, th, m, out, w='head', n=11, seed=0., root=.55, wfun=None, sharp=1.5):
    """lọn tóc: pts đường giữa, out hướng pháp tuyến ngoài"""
    P = bez(pts, n); T = norm(np.gradient(P, axis=0)); rg = []
    for i in range(n):
        t = i / (n - 1); o = out[min(i, len(out)-1)] if np.ndim(out) == 2 and len(out) == n else out
        y = norm(o - T[i] * (T[i] @ o)); x = np.cross(y, T[i]); k = (root + (1 - root) * math.sin(min(t * 2.4, math.pi/2))) * (1 - t ** sharp) ** .8 + .015
        a = np.linspace(0, 2*math.pi, 10, endpoint=False); ca, sa = np.cos(a), np.sin(a)
        prof = np.where(sa > 0, sa ** .8 if False else np.abs(sa) ** .85, -.35 * np.abs(sa))
        rg.append(P[i] + (ca * wd * k)[:, None] * x + (prof * th * (k ** .7))[:, None] * y)
    A.loft(np.array(rg), m, w, strand=.05 + (seed * .6180339) % 1 * 4, wfun=wfun)

def cap(A, F, m, line, th=.022, w='head', crown=(0., .06, 1.)):
    """mũ tóc: line(az) → góc nâng của chân tóc"""
    N = 56; az = np.linspace(-math.pi, math.pi, N, endpoint=False); rg = []; c = norm(V(*crown))
    end = np.array([norm(F.surf(sph(a, line(a)))) for a in az])
    for t in np.linspace(.02, 1, 13):
        d = norm(c * (1 - t) + end * t + c * .35 * math.sin(t * math.pi)); rg.append(F.surf(d) + d * th * (1 - .55 * t ** 6) + F.C)
    rg.append(F.surf(end) - end * .01 + F.C); R = np.array(rg); k0 = A.n
    A.loft(R, m, w, (1, 0), strand=.2); st = A.attr['strand'][-1]; g = np.stack(np.meshgrid(np.arange(N) / N * 5, np.linspace(0, 1, len(R))), -1).reshape(-1, 2); st[:len(g), 0] = np.abs(g[:, 0] - 2.5); st[:len(g), 1] = g[:, 1]

def male_line(front=.50, side=.12, back=-.62):
    def f(a):
        t = abs(a); return front + (side - front) * smooth(.75, 1.25, t) + (back - side) * smooth(1.55, 2.2, t)
    return f
def spikes(A, F, m, rows, seed=1, w='head', crown=None):
    """rows: (el gốc, số lọn, dài, rộng, vểnh, az0, az1)"""
    rng = np.random.default_rng(seed); i = 0
    for el, n, ln, wd, lift, a0, a1 in rows:
        for k in range(n):
            a = a0 + (a1 - a0) * (k + .5) / n + rng.normal(0, .05); d = sph(a, el); P0 = F.surf(d) + d * .004
            dn = norm(V(math.sin(a) * .35, -math.cos(a) * .35, -1)); L = ln * rng.uniform(.82, 1.2); sw = np.cross(d, dn) * rng.normal(0, .22)
            p1 = P0 + (dn * .45 + d * .22 + sw * .3) * L; p2 = P0 + (dn * .95 + d * lift + sw) * L
            st = P0 - dn * L * .35; st = F.surf(norm(st)) + d * .012
            clump(A, np.array([st, P0 + d * .020, p1, p2]) + F.C, wd * rng.uniform(.85, 1.15), .026, m, d, w, seed=i + seed); i += 1
def fringe(A, F, m, locks, w='head', seed=5):
    """mái trước: (x gốc, x ngọn, z ngọn, rộng)"""
    for i, (x0, x1, z1, wd) in enumerate(locks):
        z0 = F.c * .80; q = [F.front(x0 * .6, F.c * .93, .012) + V(0, .03, .012), F.front(x0, z0 * .82, .030), F.front((x0 + x1) / 2, (z0 * .7 + z1) / 2 + .02, .046), F.front(x1, z1, .026)]
        clump(A, np.array(q) + F.C, wd, .026, m, V(0, -1, .25), w, seed=i + seed, sharp=1.8)
def swept(A, F, m, knot, line, n=17, wd=.055, th=.026, w='head', seed=3, bulge=.05):
    """tóc chải ngược về búi `knot` (toạ độ cục bộ đầu)"""
    kd = norm(knot)
    for i in range(n):
        a = -math.pi + 2 * math.pi * (i + .5) / n; d0 = sph(a, line(a) + .02); pts = []; ds = []
        for t in np.linspace(0, 1, 6):
            d = norm(d0 * (1 - t) + kd * t + 1e-3); p = F.surf(d); pts.append(p + d * (.006 + bulge * math.sin(t * math.pi) ** .8)); ds.append(d)
        pts[-1] = np.asarray(knot) * .93; O = bez(ds, 13); clump(A, np.array(pts) + F.C, wd * (1.1 if abs(a) < 1.2 else 1.25), th, m, O, w, n=13, seed=i + seed, root=.75, sharp=5)
def bun(A, c, r, m, w='head', seed=1, sq=.9):
    c = np.asarray(c, float); A.ball(c, (r * .92, r * .92, r * sq * .92), m, w, 14)
    for i in range(7):
        a = i / 7 * 2 * math.pi; q = [c + V(math.cos(a + k * 1.5) * r * math.cos(e), math.sin(a + k * 1.5) * r * math.cos(e), r * sq * math.sin(e)) for k, e in ((0, -1.1), (.35, -.4), (.7, .35), (1, 1.15))]
        clump(A, q, r * .52, r * .26, m, norm(q[1] - c), w, seed=i + seed, root=.6, sharp=4)
def tail(A, base, dirs, n, ln, wd, m, w='head', seed=2, spread=.35, wfun=None, droop=0.):
    """đuôi tóc: chùm lọn từ base theo dirs"""
    rng = np.random.default_rng(seed); base = np.asarray(base, float); D = norm(V(*dirs)); X = norm(np.cross(D, V(0, 1, .2))); Y = np.cross(D, X)
    for i in range(n):
        a = i * 2.399; r = math.sqrt((i + .3) / n) * spread; d = norm(D + (math.cos(a) * X + math.sin(a) * Y) * r); L = ln * rng.uniform(.78, 1.12)
        g = V(0, 0, -1) * droop; q = [base, base + d * L * .3 + V(0, 0, .02), base + d * L * .66 + g * L * .28, base + d * L * .95 + g * L * .85 + X * rng.normal(0, .05)]
        clump(A, q, wd, wd * .62, m, norm(d * .2 + math.cos(a) * X + math.sin(a) * Y), w, seed=i + seed, root=.4, wfun=wfun, sharp=1.7)
