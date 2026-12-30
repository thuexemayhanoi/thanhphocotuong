"""Thân, trang phục, giáp. Mỗi hàm thêm mảnh vào Part và tự tính trọng số xương."""
import math, os
import numpy as np
from .geo import *
from . import mat as M
from . import rig as RG

def chain_w(names, pts, bl=.035):
    """trọng số theo chuỗi xương dọc đường gấp khúc"""
    pts = [np.asarray(p, float) for p in pts]; cum = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])])])
    def f(v):
        best = np.full(len(v), 1e9); s = np.zeros(len(v))
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            d = b - a; L = np.linalg.norm(d); t = (v - a) @ d / L / L; t0 = np.clip(t, 0 if i else -9, 1 if i < len(pts) - 2 else 9); q = np.linalg.norm(v - a - np.clip(t, 0, 1)[:, None] * d, axis=1); u = q < best; best[u] = q[u]; s[u] = (cum[i] + t0 * L)[u]
        w = {}; prev = np.ones(len(v))
        for i, n in enumerate(names):
            nxt = smooth(cum[i+1] - bl, cum[i+1] + bl, s) if i < len(names) - 1 else np.zeros(len(v)); k = prev * (1 - nxt); w[n] = w.get(n, 0) + k; prev = prev * nxt
        return w
    return f

class Body:
    def __init__(s, J, chest=(.165, .125), waist=(.150, .115), belly=0., hip=(.160, .130), sh=.19, armr=.060, legr=.080, e=2.5, hs=1.22):
        s.J = J; s.__dict__.update(chest=chest, waist=waist, belly=belly, hip=hip, sh=sh, armr=armr, legr=legr, e=e, hs=hs); z = lambda k: J[k][2]; b = belly
        s.Z = np.array([z('hips') - .09, z('hips'), z('hips') + .10, z('chest') - .02, z('chest') + .09, z('arm.L') - .01, z('neck') - .02, z('neck') + .02])
        s.RX = np.array([hip[0] * 1.0, hip[0] + b * .25, waist[0] + b * .75, waist[0] * .4 + chest[0] * .6 + b * .7, chest[0] + b * .22, chest[0] * .93, chest[0] * .52, .075])
        s.RY = np.array([hip[1] * 1.0, hip[1] + b * .35, waist[1] + b * .85, waist[1] * .4 + chest[1] * .6 + b * .75, chest[1] + b * .2, chest[1] * .80, chest[1] * .60, .070])
        s.CY = np.array([0, -b * .22, -b * .55, -b * .50, -b * .1, .0, .005, .005])
        s.wt = lambda v: s._wt(v)
        s.J_arm = {n: [J['arm.' + n], J['fore.' + n], J['hand.' + n], J['tip.' + n]] for n in 'LR'}; s.J_leg = {n: [J['leg.' + n], J['shin.' + n], J['foot.' + n]] for n in 'LR'}
    def _wt(s, v):
        z = v[:, 2]; J = s.J; a = smooth(J['spine'][2] - .06, J['spine'][2] + .05, z); b = smooth(J['chest'][2] - .06, J['chest'][2] + .06, z); w = {'hips': 1 - a, 'spine': a * (1 - b), 'chest': a * b}
        for n, sg in (('L', 1), ('R', -1)):
            k = smooth(s.sh * .80, s.sh * 1.18, v[:, 0] * sg) * smooth(J['arm.L'][2] - .13, J['arm.L'][2] - .03, z) * .65; w['arm.' + n] = k; 
        t = w['arm.L'] + w['arm.R']
        for k in ('hips', 'spine', 'chest'): w[k] = w[k] * (1 - t)
        return w
    def wskirt(s, v, k=.75):
        z0 = s.J['hips'][2]; t = smooth(z0 + .0, z0 - .22, v[:, 2]) * k; l = smooth(-.07, .07, v[:, 0]); u = s._wt(v); w = {a: b * (1 - t) for a, b in u.items()}
        w['leg.L'] = t * l; w['leg.R'] = t * (1 - l); return w
    def dims(s, z):
        f = lambda A: np.interp(z, s.Z, A) if False else _cub(z, s.Z, A)
        return f(s.RX), f(s.RY), f(s.CY)
    def tor(s, th, z, off=0.):
        """điểm trên thân: th=0 phía trước, dương sang trái nhân vật"""
        th, z = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float)); rx, ry, cy = s.dims(z); S, C = np.sin(th), np.cos(th); k = (np.abs(S) ** s.e + np.abs(C) ** s.e) ** (-1 / s.e)
        n = norm(np.stack([S / np.maximum(rx, .02), -C / np.maximum(ry, .02), np.zeros_like(S)], -1)); return np.stack([S * k * rx, cy - C * k * ry, z], -1) + n * off[..., None] if np.ndim(off) else np.stack([S * k * rx, cy - C * k * ry, z], -1) + n * off
    def fr(s, th, z):
        """hệ trục tại điểm trên thân: cột x ngang, y pháp tuyến ngoài→−, z dọc"""
        p = s.tor(th, z); a = s.tor(th + .02, z) - s.tor(th - .02, z); b = s.tor(th, z + .01) - s.tor(th, z - .01); x = norm(a); zz = norm(b - x * (b @ x)); return p, np.stack([x, np.cross(zz, x), zz], 1)
    # ---- áo ----
    def torso(s, A, m, off=.0, z0=None, z1=None, open_=False):
        zs = np.linspace(s.Z[0] if z0 is None else z0, s.Z[-1] if z1 is None else z1, 16); th = np.linspace(0, 2*math.pi, 40, endpoint=False); A.loft([s.tor(th, z, off) for z in zs], m, wfun=s.wt)
    def collar(s, A, m, off=.012, w=.045, m2=None, z1=None, x=.03):
        """vạt cổ chéo, trái đè phải"""
        zt = s.J['neck'][2] + .008; zb = s.J['spine'][2] + .06 if z1 is None else z1
        for k, (sg, mm, o) in enumerate(((-1, m2 or m, off * .6), (1, m, off))):
            q = []
            for t in np.linspace(0, 1, 14):
                th = sg * (1.9 * (1 - t) ** 1.6 - .42 * t); z = zt - .012 * math.sin(min(t * 3, 1) * math.pi) + (zb - zt) * t ** 1.35; q.append((th, z))
            q = np.array(q); d = np.gradient(q, axis=0); G = []
            for i, (th, z) in enumerate(q):
                p, F = s.fr(th, z); dv = norm(s.tor(th + d[i, 0] * .1, z + d[i, 1] * .1) - p); n = -F[:, 1]; y = norm(np.cross(n, dv)) * sg; G.append([p + y * w * u + n * (o + .004 * math.sin((u + .5) * math.pi)) for u in (-.5, -.25, 0, .25, .5)])
            A.sheet(G, mm, th=.014, wfun=s.wt)
    def belt(s, A, z, h, m, off=.016, buckle=None, bs=.055, e2=None):
        th = np.linspace(0, 2*math.pi, 40, endpoint=False); A.loft([s.tor(th, z - h/2, off - .008), s.tor(th, z - h/2 + .006, off + .004), s.tor(th, z, off + .008), s.tor(th, z + h/2 - .006, off + .004), s.tor(th, z + h/2, off - .008)], m, wfun=s.wt, cap=(0, 0))
        if e2:
            for q in (-1, 1): A.loft([s.tor(th, z + q*h/2 + d, off + o) for d, o in ((-.005, -.004), (-.004, .009), (.004, .009), (.005, -.004))], e2, wfun=s.wt, cap=(0, 0))
        if buckle:
            p, F = s.fr(0, z); q = p - F[:, 1] * -1 * 0 + V(0, -off - .014, 0); A.box(q, (bs * 1.5, .022, bs * 1.1), buckle, wfun=s.wt, b=.010); A.box(q + V(0, -.008, 0), (bs * 1.15, .020, bs * .74), buckle, wfun=s.wt, b=.012); swirl(A, q + V(0, -.020, 0), bs * .42, buckle, wfun=s.wt, r=.0042)
    def sash(s, A, z, m, h=.07, off=.02, knot=True, side=0., ln=.26, w=.07):
        th = np.linspace(0, 2*math.pi, 48, endpoint=False); rg = []
        for t in np.linspace(-1, 1, 11): rg.append(s.tor(th, z + t * h/2, off + .012 * (1 - t*t) + .0045 * math.sin(t * 9)))
        A.loft(rg, m, wfun=s.wt, cap=(0, 0))
        if knot:
            p, F = s.fr(side, z); n = -F[:, 1]; c = p + n * (off + .026); A.ball(c, (.036, .026, .032), m, wfun=s.wt, R=F, seg=14); X = F[:, 0]
            for sg in (-1, 1): 
                G = [[c + X * sg * (.006 + .012*t + u * w * (.35 + .65*t)) + n * (.004 + .014*math.sin(t*5 + u*3) - .02*t) + V(0, 0, -.01 - ln * t * (1 if sg > 0 else .82) - .01 * abs(u)) for u in np.linspace(-.5, .5, 6)] for t in np.linspace(0, 1, 10)]; A.sheet(G, m, th=.010, wfun=lambda v: s.wskirt(v, .55))
                for a, b in ((.030, .024),): A.tube([c + X*sg*.012, c + X*sg*(.05) + V(0, 0, .030), c + X*sg*.082 + V(0, 0, .004), c + X*sg*.045 + V(0, 0, -.022), c + X*sg*.010], lambda t: .013 + .009*math.sin(t*math.pi), m, flat=.6, wfun=s.wt, up=n)
    def skirt(s, A, z0, z1, m, flare=1.3, off=.026, trim=None, folds=9, amp=.010, split=0., th=.012, back=1.0, k=.75, tw=.028):
        n = 72; a = np.linspace(-math.pi + split, math.pi - split, n) + math.pi if split else np.linspace(0, 2*math.pi, n, endpoint=False); rows = []; T = np.linspace(0, 1, 13); rx0, ry0, cy0 = s.dims(max(z0, s.Z[0]))
        def ring(t, o):
            z = z0 + (z1 - z0) * t; b = s.tor(a, np.full(n, max(z, s.Z[0])), off + o); f = 1 + (flare - 1) * t ** 1.15; w = amp * t * np.sin(a * folds) + amp * .5 * t * np.sin(a * folds * 2.3 + 1); q = b.copy(); q[:, 0] = b[:, 0] * f + np.sin(a) * w; q[:, 1] = (b[:, 1] - cy0) * f * np.where(b[:, 1] > cy0, back, 1) + cy0 - np.cos(a) * w; q[:, 2] = z + .006 * np.sin(a * folds) * t; return q
        W = lambda v: s.wskirt(v, k)
        if split: A.sheet([ring(t, 0) for t in T], m, th=th, wfun=W)
        else: A.loft([ring(t, 0) for t in T] + [ring(1, -th), ring(.9, -th), ring(.5, -th)], m, wfun=W, cap=(0, 0))
        if trim:
            H = abs(z1 - z0); tt = np.linspace(1 - tw / H, 1.004, 4)
            if split: A.sheet([ring(t, .006) for t in tt], trim, th=.012, wfun=W)
            else: A.loft([ring(tt[0], -.002)] + [ring(t, .007) for t in tt] + [ring(1.0, -.012)], trim, wfun=W, cap=(0, 0))
    def panel(s, A, th0, wd, z0, z1, m, trim=None, off=.035, flare=1.25, emblem=None, k=.7, tw=.014, tatter=0, taper=1.0, fringe_=None):
        """vạt trước/sau/bên có viền và hoa văn"""
        W = lambda v: s.wskirt(v, k); rng = np.random.default_rng(int(abs(th0) * 100 + wd * 1000))
        def pt(u, t, o): 
            z = z0 + (z1 - z0) * t; zz = max(z, s.Z[0]); p = s.tor(th0, zz); q, F = s.fr(th0, zz); f = 1 + (flare - 1) * t ** 1.2; r = p * V(f, f, 1); r[2] = z; hw = u * wd * (1 + (taper - 1) * t); c = s.tor(th0 + hw / max(np.linalg.norm(p[:2]), .08), zz); cv = (c - p) @ F[:, 1]; return r + F[:, 0] * hw - F[:, 1] * (off + o + .003 * math.sin(t * 7 + u * 9)) + F[:, 1] * np.clip(cv, 0, .05) * .8
        us = np.linspace(-.5, .5, 7); ts = np.linspace(0, 1, 11); tj = rng.uniform(-1, 1, 7) * tatter
        A.sheet([[pt(u, t + (tj[j] * t if t == 1 else 0), 0) for j, u in enumerate(us)] for t in ts], m, th=.012, wfun=W)
        if trim:
            for u in (-1, 1): A.sheet([[pt(u * (.5 - q * tw / wd), t, .008) for q in (-.15, .5, 1.1)] for t in ts], trim, th=.010, wfun=W)
            h = abs(z1 - z0); A.sheet([[pt(u, 1 - q * tw / h, .008) for u in us] for q in (-.15, .5, 1.1)], trim, th=.010, wfun=W)
        if emblem:
            c = pt(0, .52, .012); p, F = s.fr(th0, max((z0 + z1) / 2, s.Z[0])); swirl(A, c, min(wd * .30, abs(z1 - z0) * .22), emblem, wfun=W, R=F, r=.0048)
            c = pt(0, .80, .012); swirl(A, c, min(wd * .22, .03), emblem, wfun=W, R=F, r=.004, n=2)
        if fringe_:
            for u in np.linspace(-.46, .46, 9): A.tube([pt(u, .99, 0), pt(u, 1.0, 0) + V(0, 0, -.03)], .005, fringe_, wfun=W, seg=5)
    # ---- giáp phiến ----
    def lamellar(s, A, z0, z1, rows, cols, m, trim=None, rivet=None, off=.016, gap=.94, arc=math.pi, skip=None, lace=None):
        h = (z1 - z0) / rows
        for r in range(rows):
            z = z0 + h * (r + .5); L = np.linalg.norm(s.tor(.01, z) - s.tor(-.01, z)) / .02
            th = np.linspace(-arc, arc, 400); P = s.tor(th, np.full(400, z), off); sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = cols; w = sl[-1] / n
            for c in range(n):
                t = float(np.interp((c + .5) * w, sl, th))
                if skip and skip(t, z): continue
                p, F = s.fr(t, z); q = p - F[:, 1] * (off + .003 * (r % 2)); A.box(q, (w * gap, .016, h * 1.10), m, wfun=s.wt, R=F @ rot((1, 0, 0), -.10), b=.0055)
                if rivet and (c % 2 == 0): A.ball(q - F[:, 1] * .011 + F[:, 2] * h * .22, .0052, rivet, wfun=s.wt, seg=6)
                if lace and abs(t) < 1.5 and c % 2: A.tube([q - F[:, 1]*.010 + F[:, 2]*h*.45, q - F[:, 1]*.017 + F[:, 2]*h*.60, q - F[:, 1]*.010 + F[:, 2]*h*.75], .0032, lace, wfun=s.wt, seg=5, n=5)
            if trim and r in (0, rows - 1):
                a = np.linspace(0, 2*math.pi, 40, endpoint=False); zz = z0 if r == 0 else z1
                if arc > 3: A.loft([s.tor(a, zz + d, off + o) for d, o in ((-.011, -.004), (-.009, .011), (.009, .011), (.011, -.004))], trim, wfun=s.wt, cap=(0, 0))
    def breast(s, A, m, trim, z0, z1, off=.02, half=1.25, emblem=None, seg=1):
        """giáp ngực tấm liền"""
        for sg in ((1,) if seg == 1 else (1,)):
            th = np.linspace(-half, half, 17); zs = np.linspace(z0, z1, 9); G = [[s.tor(t * (1 - .28 * smooth(.55, 1, (z - z0) / (z1 - z0))), z, off + .010 * math.cos(t)) for t in th] for z in zs]; A.sheet(G, m, th=.016, wfun=s.wt); E = [g for g in G[0]] + [g[-1] for g in G[1:]] + [g for g in G[-1][::-1]] + [g[0] for g in G[::-1][1:]]; A.tube(np.array(E) , .0085, trim, wfun=s.wt, n=70, seg=7)
        if emblem: p, F = s.fr(0, z0 * .45 + z1 * .55); swirl(A, p + V(0, -off - .016, 0), .055, emblem, wfun=s.wt, r=.006)
    def tassets(s, A, z0, z1, m, trim, rivet, n=6, rows=3, off=.030, flare=1.35, arc=math.pi, phase=.5, cols=4):
        """váy giáp chia mảng"""
        for i in range(n):
            t0 = -arc + 2 * arc * (i + phase) / n; p, F = s.fr(t0, max(z0, s.Z[0])); wd = 2 * arc / n * np.linalg.norm(p[:2]) * .98; h = (z0 - z1) / rows; W = lambda v: s.wskirt(v, .62)
            tilt = rot((1, 0, 0), -math.atan((flare - 1) * np.linalg.norm(p[:2]) / (z0 - z1)) if True else 0); B = F @ tilt; o = p * V(1, 1, 0) + V(0, 0, z0) - F[:, 1] * off; cw = wd * 1.10 / cols
            for r in range(rows):
                k = 1 + .07 * r
                for c in range(cols): A.box(o + B @ V((c - (cols-1)/2) * cw * k, -.004 * r, -h * (r + .5)), (cw * k * .95, .015, h * 1.10), m, wfun=W, R=B @ rot((1, 0, 0), .06), b=.0055)
                if rivet:
                    for c in (0, cols - 1): A.ball(o + B @ V((c - (cols-1)/2) * cw * k, -.004 * r - .012, -h * (r + .3)), .006, rivet, wfun=W, seg=6)
            if trim:
                kw = (cols * cw) * .5; H = z0 - z1; k = 1 + .07 * (rows - 1); q = [V(-kw, -.004, 0), V(-kw * k, -.012, -H - .008), V(kw * k, -.012, -H - .008), V(kw, -.004, 0)]; q = [o + B @ x for x in q]
                for a, b in zip(q, q[1:]): A.cyl(a, b, .0085, trim, wfun=W, seg=8)
    # ---- tay ----
    def warm(s, n): return chain_w(['arm.' + n, 'fore.' + n, 'hand.' + n], s.J_arm[n], .032)
    def armpt(s, n, t):
        """t 0..1 vai→cổ tay"""
        a, b, c, _ = s.J_arm[n]; return a + (b - a) * t * 2 if t < .5 else b + (c - b) * (t * 2 - 1)
    def arm(s, A, m, n, t0=0., t1=1.02, r=None):
        r = s.armr * .82 if r is None else r; A.tube([s.armpt(n, t) if t <= 1 else s.armpt(n, 1) + (s.J_arm[n][3] - s.J_arm[n][2]) * (t - 1) for t in np.linspace(t0, t1, 7)], lambda t: r * (1.10 - .22 * (t0 + t * (t1 - t0)) + .06 * math.sin(t * math.pi)), m, seg=16, n=16, wfun=s.warm(n), up=(0, 1, 0))
    def sleeve(s, A, m, n, t1=.80, r0=None, r1=None, cuff=None, wide=0., cl=.05, inner=None, puff=.0):
        """tay áo; wide>0 là ống rộng rủ xuống"""
        r0 = s.armr * 1.28 if r0 is None else r0; r1 = r0 * .95 if r1 is None else r1; sg = 1 if n == 'L' else -1; w = s.warm(n); ax = norm(s.J_arm[n][2] - s.J_arm[n][0]); dn = norm(V(0, 0, -1) - ax * (V(0, 0, -1) @ ax)); fw = V(0, -1, 0); a = np.linspace(0, 2*math.pi, 26, endpoint=False); rg = []; N = 17
        def ring(t, k=1., dd=0.):
            c = s.armpt(n, min(t, 1)) + ax * max(t - 1, 0) * .33 + ax * dd; q = max(t / t1, 0); r = (r0 + (r1 - r0) * q + puff * math.sin(q * math.pi)) * k * (1 + .05 * math.sin(t * 34) * (q > .1)); dr = wide * q ** 1.7
            low = np.clip(np.cos(a), 0, 1); return c + np.cos(a)[:, None] * dn * r + np.sin(a)[:, None] * fw * r * (1 + wide * .8 * q) + low[:, None] ** .8 * dn * dr * k - 0
        T = np.linspace(-.10, t1, N); rg = [ring(max(t, -.1)) for t in T]; A.loft(rg + [ring(t1, .88), ring(t1 * .9, .84), ring(t1 * .6, .7)], m, wfun=w, cap=(1, 0))
        if cuff:
            L = .325; dt = cl / L; tt = [t1 - dt, t1 - dt * .9, t1 - dt * .5, t1 + .01, t1 + .025, t1 + .02, t1 - .02]; A.loft([ring(t, k) for t, k in zip(tt, (1.0, 1.09, 1.12, 1.10, 1.02, .90, .84))], cuff, wfun=w, cap=(0, 0))
        if inner: A.loft([ring(t1 * .5, .72), ring(t1 * .9, .80), ring(t1 + .01, .86), ring(t1 + .03, .84), ring(t1 + .02, .78), ring(t1 * .7, .7)], inner, wfun=w, cap=(0, 0))
    def bracer(s, A, m, n, trim=None, t0=.60, t1=.92, r=None, emblem=None, wraps=0):
        r = s.armr * 1.12 if r is None else r; w = s.warm(n); a, b = s.armpt(n, t0), s.armpt(n, t1)
        if wraps:
            d = norm(b - a); L = np.linalg.norm(b - a); F = frame(d, (0, 1, 0))
            for i in range(wraps): A.torus(a + d * L * (i + .5) / wraps, r * (.93 - .06 * i / wraps), L / wraps * .62, m, wfun=w, R=F @ eul(.12 * (-1) ** i, .1, 0), seg=18, s2=6)
            return
        A.cyl(a, b, r * 1.05, m, wfun=w, seg=24, r2=r * .92, bev=.004)
        if trim:
            d = norm(b - a); F = frame(d, (0, 1, 0))
            for p, k in ((a, 1.07), (b, .95)): A.torus(p, r * k, .0085, trim, wfun=w, R=F, seg=24, s2=6)
        if emblem: c = (a + b) / 2; o = norm(V(1 if n == 'L' else -1, -.8, .75)); o = norm(o - norm(b-a) * (o @ norm(b-a))); F = np.stack([np.cross(-o, norm(a-b)) * -1, -o, norm(a - b)], 1); swirl(A, c + o * r * 1.02, .024, emblem, wfun=w, R=F, r=.0042, n=2)
    def pauldron(s, A, m, n, trim=None, rivet=None, layers=3, sz=1., fur=None, cols=4, plain=False, k=.8):
        sg = 1 if n == 'L' else -1; p = s.J['arm.' + n]; wf = lambda v: {'arm.' + n: np.full(len(v), .62), 'chest': np.full(len(v), .38)}; R0 = s.armr * 1.62 * sz; d = norm(V(sg * k, 0, -.55)); e = V(0, 1, 0); u = np.cross(d, e) * sg; u = u * np.sign(u[2])
        for i in range(layers):
            t = i / max(layers, 1); r = R0 * (1.0 + .10 * i); c = p + d * (.004 + .052 * sz * i) + V(0, 0, .010); hw = 1.35; G = []
            for q in (0, .33, .66, 1.0): G.append([c + d * (q * .066 * sz) + (e * math.sin(a) + u * math.cos(a)) * (r * (.90 + .13 * q)) for a in np.linspace(-hw, hw, 13)])
            if plain or cols == 0: A.sheet(np.array(G)[:, ::sg], m, th=.013, wfun=wf)
            else:
                for j in range(cols + 1):
                    a0, a1 = -hw + 2*hw*j/(cols+1), -hw + 2*hw*(j+.93)/(cols+1); A.sheet(np.array([[c + d * (q * .066 * sz) + (e * math.sin(a) + u * math.cos(a)) * (r * (.90 + .13 * q)) for a in np.linspace(a0, a1, 4)] for q in (0, .5, 1.0)])[:, ::sg], m, th=.013, wfun=wf)
            if trim: A.tube(G[-1], .0072, trim, wfun=wf, seg=7, n=22)
            if rivet:
                for a in np.linspace(-hw*.85, hw*.85, 4): A.ball(c + d * .046 * sz + (e * math.sin(a) + u * math.cos(a)) * (r * 1.04), .006, rivet, wfun=wf, seg=6)
        if fur:
            rng = np.random.default_rng(4)
            from .hair import clump
            for i in range(26): a = rng.uniform(-1.7, 1.7); q = rng.uniform(0, 1); c = p + d * (q * .05 - .03) + (e * math.sin(a) + u * math.cos(a)) * R0 * .98; o = norm(e * math.sin(a) + u * math.cos(a)); clump(A, [c, c + o * .025 + d * .03, c + o * .02 + d * .085 + e * rng.normal(0, .015)], .024, .018, fur, o, seed=i, wfun=wf, n=7)
    # ---- chân ----
    def wleg(s, n): return chain_w(['leg.' + n, 'shin.' + n, 'foot.' + n], s.J_leg[n] + [s.J['toe.' + n]], .04)
    def legpt(s, n, t): a, b, c = s.J_leg[n]; return a + (b - a) * t * 2 if t < .5 else b + (c - b) * (t * 2 - 1)
    def pants(s, A, m, t1=.72, r0=None, puff=.03, r1=.055):
        r0 = s.legr * 1.35 if r0 is None else r0
        for n in 'LR':
            w0 = s.wleg(n); top = s.J['hips'][2] + .04
            def wf(v, w0=w0): w = w0(v); k = smooth(s.J['hips'][2] - .10, s.J['hips'][2] + .02, v[:, 2]) * .8; w = {a: b * (1 - k) for a, b in w.items()}; w['hips'] = k; return w
            P = [s.legpt(n, t) for t in np.linspace(0, t1, 6)]; P[0] = P[0] + V(0, 0, .06); f = lambda t: (r0 * (1 - .10 * t) + puff * math.sin(min(t * 1.18, 1) ** 1.6 * math.pi) ) * (1 if t < .86 else 1 - (t - .86) / .14 * (1 - r1 / (r0 * .9))) * (1 + .028 * math.sin(t * 24)); A.tube(P, f, m, seg=26, n=22, wfun=wf, up=(0, 1, 0))
        th = np.linspace(0, 2*math.pi, 32, endpoint=False); A.loft([s.tor(th, z, 0) * V(k, k, 1) for z, k in ((s.Z[0] - .05, .35), (s.Z[0] - .02, .8), (s.Z[0], .96), (s.Z[1], .97), (s.Z[2], .95))], m, wfun=s.wt)
    def calf(s, A, m, t0=.62, t1=1.0, r=.050, wraps=6):
        for n in 'LR':
            w = s.wleg(n); a, b = s.legpt(n, t0), s.legpt(n, t1); d = norm(b - a); L = np.linalg.norm(b - a); F = frame(d, (0, 1, 0)); A.cyl(a, b, r * 1.0, m, wfun=w, r2=r * .90, seg=18)
            for i in range(wraps): A.torus(a + d * L * (i + .5) / wraps, r * (1.0 - .10 * i / wraps), L / wraps * .60, m, wfun=w, R=F @ eul(.20 * (-1) ** i, .07, 0), seg=20, s2=6)
    def shoes(s, A, m, sole, trim=None, patch=None, k=1., boot=None, plate=None, up=0.):
        for n in 'LR':
            sg = 1 if n == 'L' else -1; an = s.J['foot.' + n]; W = chain_w(['foot.' + n, 'toe.' + n], [an * V(1, 1, 0) + V(0, .10, .03), an * V(1, 1, 0) + V(0, -.105, .03), an * V(1, 1, 0) + V(0, -.2, .03)], .03); L = .225 * k; c = an * V(1, 1, 0) + V(sg * .004, -.045 * k, 0); a = np.linspace(0, 2*math.pi, 24, endpoint=False)
            def sec(y, hw, z0, h, e=2.6): C, S = np.cos(a), np.sin(a); q = (np.abs(C)**e + np.abs(S)**e) ** (-1/e); return np.stack([c[0] + C*q*hw, np.full(24, c[1] + y*k), z0 + h/2 + S*q*h/2], 1)
            pr = [(.120, .030, .055), (.112, .050, .085), (.085, .064, .118), (.045, .068, .125), (.0, .070, .112), (-.045, .076, .098), (-.09, .080, .088), (-.125, .073, .078), (-.148, .052, .060), (-.158, .025, .035)]
            A.loft([sec(y, hw*k, .022 + up * max(0, -y - .07), h*k) for y, hw, h in pr], m, wfun=W)
            sl = []
            for z, o in ((0, -.004), (.004, .004), (.022, .006), (.028, -.002)): sl.append(np.stack([c[0] + np.cos(a) * (.080*k + o) * (1 - .10 * np.clip(-np.sin(a), 0, 1) * 0 + .06 * np.clip(-np.sin(a), -1, 1)), c[1] - .018*k + np.sin(a) * (.146*k + o), np.full(24, z)], 1))
            A.loft(np.array(sl), sole, wfun=W)
            if boot: A.tube([an + V(0, .012, -.02), an + V(0, .012, .05), an + V(0, .008, .05 + boot)], lambda t: .058*k*(1 + .22*t), m, wfun=s.wleg(n), seg=20, up=(0, 1, 0)); 
            if trim:
                h = an[2] + .012 + (boot or 0); F = np.eye(3); A.torus(V(an[0], an[1] + .008, h + (.03 if boot else 0)), .060*k*(1.2 if boot else 1.0), .010, trim, wfun=s.wleg(n), seg=22, s2=6)
                A.tube([V(c[0] - .074*k, c[1] + .0, .070*k), V(c[0] - .05*k, c[1] - .015, .118*k), V(c[0], c[1] - .02, .130*k), V(c[0] + .05*k, c[1] - .015, .118*k), V(c[0] + .074*k, c[1], .070*k)], .0095, trim, wfun=W, flat=.5)
            if plate: A.sheet([[V(c[0] + x*k, c[1] + y*k, (.118 - (abs(x) / .078) ** 2.6 * .05 - max(0, -y - .06) * .42)*k + .006) for x in np.linspace(-.066, .066, 7)] for y in (-.055, -.085, -.115, -.142)], plate, th=.012, wfun=W)
            if patch:
                A.sheet([[V(c[0] + sg*.012 + x*k, c[1] + y*k, (.115 - (abs(x + sg*.012) / .080) ** 2.4 * .045 - max(0, -y - .055) * .40)*k + .007) for x in np.linspace(-.036, .036, 6)] for y in (-.05, -.075, -.10, -.125)], patch, th=.008, wfun=W); st = M.get('cloth', '#d8c08a')
                for x, y in ((-.04, -.06), (-.04, -.09), (-.04, -.115), (.04, -.06), (.04, -.09), (.04, -.115), (-.02, -.045), (.01, -.045)): A.tube([V(c[0] + sg*.012 + (x - .009)*k, c[1] + y*k, .1), V(c[0] + sg*.012 + (x + .009)*k, c[1] + (y + .003)*k, .1)] - np.array([0, 0, (abs(x) / .08) ** 2.4 * .045*k + max(0, -y - .055)*.40*k - .022*k]), .0038, st, wfun=W, seg=5, n=3)
    # ---- áo choàng, khăn, túi ----
    def cape(s, A, m, ln=.62, trim=None, tatter=.0, w=1.5, chain='cape', z=None, lift=.10):
        """áo choàng, trả về điểm chuỗi xương"""
        z0 = s.J['arm.L'][2] + .02 if z is None else z; cy = s.dims(z0)[1] + .02; rng = np.random.default_rng(3); N = 25; us = np.linspace(-1, 1, N); T = np.linspace(0, 1, 15); j = rng.uniform(-1, .3, N) * tatter
        def p(u, t): sp = (s.sh * 1.05 + .10 * t * w); fold = .018 * t * math.sin(u * 11) + .010 * t * math.sin(u * 23 + 1); y = .055 + (1 - abs(u) ** 2.2) * (cy - .055 + .03) + lift * t + fold; return V(u * sp * (1 + .04 * math.sin(t * 5)), y, z0 - ln * t + .012 * (1 - abs(u)) * (1 - t))
        pts = [p(0, t) for t in (0, .33, .66, 1.0)]
        def W(v):
            t = np.clip((z0 - v[:, 2]) / ln, 0, 1) * 3; w_ = {'chest': np.clip(1 - t / .55, 0, 1)}; r = 1 - w_['chest']
            for i in range(3): w_[f'{chain}{i}'] = r * np.clip(1 - np.abs(t - (i + .5)), 0, 1)
            w_[f'{chain}2'] = w_[f'{chain}2'] + r * np.clip(t - 2.5, 0, 1); w_[f'{chain}0'] = w_[f'{chain}0'] + r * np.clip(.5 - t, 0, 1); return w_
        A.sheet([[p(u, t + (j[k] if t == 1 else 0)) for k, u in enumerate(us)] for t in T][::-1], m, th=.012, wfun=W)
        if trim: A.sheet([[p(u, 1 - q) + V(0, .008, 0) for u in us] for q in (-.005, .03, .07)], trim, th=.010, wfun=W)
        return ('chest', pts)
    def scarf(s, A, m, r=.030, z=None):
        z = s.J['neck'][2] + .008 if z is None else z
        for i, (k, dz) in enumerate(((1.0, 0), (.90, .024), (1.10, -.020))): A.torus(V(0, -.004, z + dz), .098 * k, r * (1 - .1*i), m, w='chest', R=eul(.16 - .1*i, .05 * (-1) ** i, 0), seg=30, s2=9, sc=(1.12, .95))
    def neck(s, A, m): A.tube([s.J['neck'] - V(0, 0, .05), s.J['head'] + V(0, 0, .06)], .062, m, wfun=chain_w(['chest', 'neck', 'head'], [s.J['chest'], s.J['neck'], s.J['head'], s.J['headc']], .02), seg=18)
    def pouch(s, A, m, th, z, sz=1., strap=None, tie=None, box=False):
        p, F = s.fr(th, z); n = -F[:, 1]; c = p + n * (.05 * sz) - V(0, 0, .055 * sz); W = lambda v: s.wskirt(v, .35)
        if box: A.box(c, (.095*sz, .05*sz, .088*sz), m, wfun=W, R=F, b=.012); A.box(c + n*.012 + V(0, 0, .018*sz), (.100*sz, .056*sz, .055*sz), m, wfun=W, R=F, b=.010); A.box(c + n*.040*sz + V(0, 0, -.004), (.026*sz, .010, .030*sz), tie or m, wfun=W, R=F, b=.003); return
        A.lathe([(.012, -.055), (.040, -.050), (.056, -.022), (.052, .008), (.028, .034), (.018, .042), (.030, .062), (.034, .072), (.006, .058)], m, wfun=W, c=c, R=np.eye(3) * sz, seg=22)
        if tie: A.torus(c + V(0, 0, .042*sz), .021*sz, .0065, tie, wfun=W, seg=16, s2=6)

def _cub(x, X, Y):
    """nội suy Hermite trơn không vọt"""
    x = np.clip(np.asarray(x, float), X[0], X[-1]); i = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2); h = np.diff(X); d = np.diff(Y) / h; m = np.zeros(len(X)); m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / (d[:-1] + d[1:] + 1e-12), 0); m[0], m[-1] = d[0], d[-1]
    t = (x - X[i]) / h[i]; a, b = Y[i], Y[i+1]; return (2*t**3 - 3*t*t + 1) * a + (t**3 - 2*t*t + t) * h[i] * m[i] + (-2*t**3 + 3*t*t) * b + (t**3 - t*t) * h[i] * m[i+1]

def swirl(A, c, sz, m, wfun=None, w=None, R=None, r=.005, n=3):
    """hoa văn mây cuộn nổi, mặt phẳng XZ của R"""
    R = np.eye(3) if R is None else R; c = np.asarray(c, float)
    def sp(o, k, fl, a0=0): t = np.linspace(0, 1, 16); a = a0 + t * 2.4 * math.pi; q = k * (1 - t * .82); return [c + R @ V(o[0] + fl * q_ * math.cos(a_), 0, o[1] + q_ * math.sin(a_)) for q_, a_ in zip(q, a)]
    L = [((-.52, -.10), .46, 1, 0), ((.52, -.10), .46, -1, 0), ((0, .34), .42, 1, 1.2), ((0, -.5), .3, -1, 2.0)][:n]
    for o, k, fl, a in L: A.tube(np.array(sp((o[0]*sz, o[1]*sz), k*sz, fl, a)), lambda t: r * (1 - .45 * t), m, w=w, wfun=wfun, seg=6, n=26)

_hand = None
def hand_mesh():
    """bàn tay trái chuẩn: cổ tay ở gốc, ngón dọc −Z, lòng bàn tay hướng −X, ngón cái phía −Y; làm trơn bằng voxel remesh"""
    global _hand
    if _hand: return _hand
    fp = os.path.join(os.path.dirname(__file__), 'hand.npz'); K = 1.0
    fg = [(V(.004, -.050, -.050), V(-.022, -.078, -.082), V(-.034, -.088, -.112), .0195)]
    for i, (y, L) in enumerate(((-.034, .070), (-.0115, .078), (.011, .074), (.033, .060))): b = V(.004, y, -.088 + (.006 if i == 3 else 0)); fg.append((b, b + V(-.004, y * .10, -L * .52), b + V(-.013, y * .16, -L), .0185 - .0015 * (i == 3)))
    if not os.path.exists(fp):
        P = Part('h'); mm = M.get('plain', '#ffffff'); P.box(V(.003, -.001, -.048), (.046, .098, .096), mm, b=.021); P.cyl(V(0, 0, .03), V(0, 0, -.03), .036, mm); P.ball(V(-.008, -.034, -.034), (.024, .024, .034), mm)
        for a, b, c, r in fg:
            P.tube([a + (a - b) * .35, a, b, c], lambda t, r=r: r * (1.03 - .10 * t), mm, seg=12, n=14, up=(0, 1, 0)); P.ball(c, r * .93, mm, seg=12); P.ball(b, r * 1.04, mm, seg=12)
        o = P.make(); md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .0042; sm = o.modifiers.new('s', 'SMOOTH'); sm.iterations = 7; sm.factor = .5; dc = o.modifiers.new('d', 'DECIMATE'); dc.ratio = .42
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = np.zeros(len(e.vertices) * 3); e.vertices.foreach_get('co', v); f = [tuple(q.vertices) for q in e.polygons]; np.savez_compressed(fp, v=v.reshape(-1, 3), f=np.array([list(q) + [-1] * (4 - len(q)) for q in f])); bpy.data.objects.remove(o)
    d = np.load(fp); _hand = (d['v'], [tuple(int(x) for x in q if x >= 0) for q in d['f']], fg); return _hand
def add_hand(A, B, n, m, tint=None, glove=None):
    """gắn bàn tay vào cổ tay, trả về khớp ngón"""
    v, f, fg = hand_mesh(); sg = 1 if n == 'L' else -1; k = B.hs; o = B.J['hand.' + n]; ax = norm(B.J['tip.L'] - B.J['hand.L']); X = norm(np.cross(V(0, 1, 0), -ax)); R = np.stack([X, V(0, 1, 0), -ax], 1); T = lambda q: ((np.asarray(q) * k) @ R.T) * V(sg, 1, 1) + o
    P = T(v); D = []; seg = []
    for i, (a, b, c, r) in enumerate(fg):
        for nm, p, q in ((f'f{i}a.{n}', a, b), (f'f{i}b.{n}', b, c)):
            t = np.clip((v - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1); D.append(np.linalg.norm(v - p - t[:, None] * (q - p), axis=1) - r); seg.append(nm)
    pd = np.linalg.norm(np.maximum(np.abs(v - V(.003, -.001, -.044)) - V(.012, .034, .040), 0), axis=1) - .018; D.append(pd); seg.append('hand.' + n); w = np.exp(-np.maximum(np.array(D), -.004) / .0045); w = w ** 1.5; w /= w.sum(0); W = {k2: w[i] for i, k2 in enumerate(seg)}
    if sg < 0: f = [q[::-1] for q in f]
    A.add(P, f, glove or m, W, None, tint); return [(T(a), T(b), T(c)) for a, b, c, r in fg]
