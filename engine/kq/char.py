"""Lắp nhân vật: thân + mặt + tóc + trang phục + đồ cầm, trả về đối tượng Char điều khiển được."""
import bpy, math
import numpy as np
from .geo import *
from . import mat as M, hair as HR
from .face import Face
from .body import Body, swirl, add_hand, chain_w
from .rig import Rig, joints

ALL = {}
def nv(code, name, **kw):
    def d(f): ALL[code] = (name, kw, f); return f
    return d

class Char:
    human = True
    def __init__(s, code, coll=None):
        s.code = code; s.name, kw, fn = ALL[code]; s.coll = coll or bpy.data.collections.new(code)
        if not s.coll.users: bpy.context.scene.collection.children.link(s.coll)
        s.kw = kw; s.parts = {}; s.chains = {}; s.extra = []; s.objs = []; s.H = kw.get('H', 1.0)
        fk = dict(kw.get('face', {})); bk = dict(kw.get('body', {})); jk = dict(kw.get('joint', {})); c = fk.get('c', .275); jk.setdefault('headc', c); jk.setdefault('sh', bk.get('sh', .19)); s.J = joints(**jk); s.B = Body(s.J, **bk)
        s.female = fk.get('female', False); s.F = Face(C=s.J['headc'], **fk); s.skin = M.get('skin', kw.get('skin', '#f0b07e')); s.hair = M.get('hair', kw.get('hair', '#241713')); s.brow = M.get('hair', kw.get('brow', kw.get('hair', '#1a100d')))
        s.fingers = {}; s.A = s.P('than'); s.T = s.P('toc'); s.sub = {'than': 0, 'toc': 1}
        dark = M.get('plain', '#160c0a'); eo = kw.get('eyes_only'); G = lambda c, **k: M.get('gloss', c, **k)
        s.facep = [s.F.head(s.skin, M.get('plain', '#4a0f0e')), s.F.teeth(G('#f6f1e6', r=.3), G('#cf4c46', r=.38)), s.F.eyes(G('#fdfaf4', r=.10), G(kw.get('iris', '#4a2412'), r=.12), G('#080404', r=.1), M.get('glow', '#ffffff', e=2.2), only=eo), *s.F.lids(s.skin, dark, only=eo), *s.F.brows(s.brow, only=eo, **kw.get('brows', {}))]
        if not kw.get('noear'): s.facep.append(s.F.ears(s.skin, sz=kw.get('ear', 1.)))
        for n in 'LR': s.hand_done = False
        fn(s); s.finish()
    def P(s, nm):
        if nm not in s.parts: s.parts[nm] = Part(nm)
        return s.parts[nm]
    def hands(s, glove=None, tint=None):
        A = s.P('tay')
        for n in 'LR':
            s.fingers[n] = add_hand(A, s.B, n, s.skin, tint, glove)
        s.sub['tay'] = 0
    def hp(s, x, z, off=0.): return s.F.front(x, z, off) + s.F.C
    def hd(s, az, el, off=0.): d = HR.sph(az, el); return s.F.surf(d) + d * off + s.F.C
    def hold(s, n, fn, axis=(0, 0, 0), off=(0, 0, 0), name=None, sc=1., bone=None):
        """gắn đạo cụ vào nắm tay. Trục Z của đạo cụ chạy dọc nắm tay về phía ngón cái"""
        A = s.P(name or f'cam_{n}'); i0 = len(A.v); fn(A); sg = 1 if n == 'L' else -1; J = s.J; ax = norm(J['tip.L'] - J['hand.L']); X = norm(np.cross(V(0, 1, 0), -ax)); Rh = np.stack([X, V(0, 1, 0), -ax], 1); G = np.stack([V(-1, 0, 0), V(0, 0, -1), V(0, -1, 0)], 1); R = Rh @ G @ eul(*axis); t = Rh @ (V(-.024, 0, -.094) * s.B.hs) + J['hand.L']
        for i in range(i0, len(A.v)):
            q = (A.v[i] * sc + np.asarray(off)) @ R.T + t; A.v[i] = q * V(sg, 1, 1); a0, k, w = A.w[i]; A.w[i] = (a0, k, bone or 'hand.' + n)
        if sg < 0:
            k0 = A.w[i0][0] if i0 < len(A.w) else 0; A.f = [q[::-1] if min(q) >= k0 else q for q in A.f]
        s.sub[name or f'cam_{n}'] = 0; return A
    def worn(s, nm, fn, at, R=None, bone='chest', sc=1.):
        A = s.P(nm); i0 = len(A.v); fn(A)
        for i in range(i0, len(A.v)): A.v[i] = A.v[i] * sc @ (np.eye(3) if R is None else R).T + at; a0, k, w = A.w[i]; A.w[i] = (a0, k, bone)
        s.sub.setdefault(nm, 0); return A
    def ribbon(s, A, base, d, ln, wd, m, chain, par='head', n=3, up=(0, 1, 0), wav=.02):
        """dải lụa có chuỗi xương riêng"""
        base = np.asarray(base, float); d = norm(d); X = norm(np.cross(d, up)); Nn = np.cross(X, d); pts = [base + d * ln * i / n for i in range(n + 1)]
        def W(v):
            t = np.clip((v - base) @ d / ln, 0, 1) * n; w = {f'{chain}{i}': np.clip(1 - np.abs(t - (i + .5)), 0, 1) for i in range(n)}; w[f'{chain}0'] += np.clip(.5 - t, 0, 1); w[f'{chain}{n-1}'] += np.clip(t - n + .5, 0, 1); return w
        A.sheet([[base + d * ln * t + X * u * wd * (.55 + .55 * min(t * 1.6, 1)) + Nn * wav * math.sin(t * 7 + u) * t + d * (abs(u) * -.03 if t == 1 else 0) for u in (-.5, -.25, 0, .25, .5)] for t in np.linspace(0, 1, 12)], m, th=.009, wfun=W); s.chains[chain] = (par, pts); return W
    def chainw(s, chain, pts):
        """trọng số theo chuỗi điểm"""
        pts = [np.asarray(p, float) for p in pts]; n = len(pts) - 1; d = pts[-1] - pts[0]; L = d @ d
        def W(v):
            t = np.clip((v - pts[0]) @ d / L, 0, 1) * n; w = {f'{chain}{i}': np.clip(1 - np.abs(t - (i + .5)), 0, 1) for i in range(n)}; w[f'{chain}0'] += np.clip(.5 - t, 0, 1); w[f'{chain}{n-1}'] += np.clip(t - n + .5, 0, 1); return w
        return W
    def tassel(s, A, p, m, bead=None, ln=.10, w=None, wfun=None, r=.016):
        p = np.asarray(p, float); k = dict(w=w, wfun=wfun)
        if bead: A.ball(p, r * .95, bead, seg=10, **k)
        A.ball(p - V(0, 0, r * 1.6), (r * .9, r * .9, r * 1.0), m, seg=10, **k)
        for i in range(9): a = i / 9 * 2 * math.pi; o = V(math.cos(a), math.sin(a), 0); A.tube([p + o * r * .5 - V(0, 0, r*1.8), p + o * r * .95 - V(0, 0, r*2.4 + ln*.4), p + o * r * 1.0 - V(0, 0, r*2 + ln)], r * .36, m, seg=5, n=6, **k)
        A.ball(p - V(0, 0, r*2 + ln*.5), (r*.85, r*.85, ln*.45), m, seg=8, **k)
    def stache(s, kind, m=None, k=1.):
        """râu, bám theo miệng"""
        m = m or s.brow; F = s.F; A = Part('rau'); mz = F.mz
        def T(pts, r, st, flat=.7): P = np.array([F.front(x, z, o) for x, z, o in pts]); A.tube(P + F.C, r, m, 'head', seg=10, n=16, flat=flat, up=(0, -1, 0), strand=st)
        for sg in (1, -1):
            if kind == 'venh': T([(sg*.004, mz+.040, .010), (sg*.05*k, mz+.034, .022), (sg*.105*k, mz-.002, .026), (sg*.150*k, mz+.012, .030), (sg*.155*k, mz+.050, .030), (sg*.125*k, mz+.056, .030)], lambda t: .005 + .021*k*math.sin(min(t*1.6+.25, 1.57))*(1-t**2.2), .3*sg+.4)
            elif kind == 'mong': T([(sg*.006, mz+.036, .008), (sg*.045, mz+.034, .014), (sg*.095*k, mz+.018, .014), (sg*.115*k, mz+.030, .014)], lambda t: .004 + .010*math.sin(min(t*2+.3, 1.57))*(1-t**2), .3*sg+.4)
            elif kind == 'ru': T([(sg*.006, mz+.036, .010), (sg*.060, mz+.030, .022), (sg*.105*k, mz-.02, .024), (sg*.118*k, mz-.105, .016)], lambda t: .005 + .017*k*math.sin(min(t*2+.3, 1.57))*(1-t**1.8), .3*sg+.4)
            elif kind == 'ria': T([(sg*.012, mz+.034, .006), (sg*.040, mz+.034, .009), (sg*.070, mz+.022, .008), (sg*.082, mz-.004, .006)], lambda t: .003 + .006*(1-t**2), .3*sg+.4)
        s._warp(A)
    def beard(s, kind, m=None, k=1.):
        m = m or s.brow; F = s.F; A = Part('rau_cam'); mz = F.mz; rng = np.random.default_rng(8)
        if kind == 'de':
            for i, (x, L, w) in enumerate(((0, .105, .030), (-.024, .075, .022), (.024, .075, .022))): p = F.front(x, mz-.062, .006); HR.clump(A, np.array([p, F.front(x*1.1, mz-.095, .022), p + V(-x*.4, -.020, -.055*k-.4*L*k), p + V(-x*.8, .004, -L*k-.01)]) + F.C, w*k**.5, .024, m, V(0, -1, .2), seed=i, root=.55)
        elif kind == 'dai':
            for i in range(11): x = (i - 5) / 5 * .075; L = (.30 - abs(x) * 1.2) * k * rng.uniform(.9, 1.1); p = F.front(x, mz-.048-abs(x)*-.15, .004); HR.clump(A, np.array([p, p + V(x*.2, -.040, -.06), p + V(-x*.2, -.035, -L*.6), p + V(-x*.7, -.005, -L)]) + F.C, .034, .026, m, V(x*3, -1, .1), seed=i, root=.6)
        elif kind == 'quai':
            for r, (el, off, L) in enumerate(((-.02, .012, .09), (-.12, .020, .10), (-.21, .024, .105))):
                n = 15
                for i in range(n):
                    a = -1.55 + 3.1 * i / (n - 1) + (r % 2) * .1
                    if r == 0 and abs(a) < .62: continue
                    if r == 1 and abs(a) < .22 and False: continue
                    z = -.10 + el * .9 - .035 * math.cos(a) * (r > 0); d = norm(V(math.sin(a) * F.a, -math.cos(a) * F.b, z)); p = F.surf(d); HR.clump(A, np.array([p - V(0, 0, -.02), p + d * off + V(0, 0, -L*.3*k), p + d * (off + .008) + V(0, 0, -L*.75*k), p + d * .004 + V(0, 0, -L*1.12*k)]) + F.C, .046, .024, m, d, seed=i + r*20, root=.7)
        elif kind == 'ngan':
            for i in range(13): a = -1.2 + 2.4 * i / 12; d = norm(V(math.sin(a) * F.a, -math.cos(a) * F.b, -.205)); p = F.surf(d); HR.clump(A, np.array([p + V(0, 0, .03), p + d*.012, p + d*.010 + V(0, 0, -.045)]) + F.C, .036, .016, m, d, seed=i, root=.7)
        s._warp(A)
    def _warp(s, A):
        """tạo morph để râu đi theo miệng"""
        from .face import VIS, MOU
        P = A.verts() - s.F.C; Q = P - norm(P) * .02
        for k, p in {**VIS, **MOU}.items():
            if p: A.keys[k] = P + (s.F.warp(Q, p) - Q) + s.F.C
        s.facep.append(A)
    def finish(s):
        if not s.fingers: s.hands()
        s.rig = Rig(s.J, s.fingers, s.chains, 'xuong_' + s.code); s.arm = s.rig.build(s.coll); s.arm.show_in_front = False; s.fobj = []
        for p in s.facep: o = p.make(1, s.coll, arm=s.arm); o['mat_part'] = 1; s.fobj.append(o); s.objs.append(o)
        for nm, p in s.parts.items():
            if p.n: s.objs.append(p.make(s.sub.get(nm, 0), s.coll, arm=s.arm))
        for o in s.objs: o.name = f'{s.code}_{o.name}'
        s.keys = {}
        for o in s.fobj:
            if o.data.shape_keys:
                for k in o.data.shape_keys.key_blocks[1:]: s.keys.setdefault(k.name, []).append(k)
        for v in s.keys.values():
            for k in v: k.slider_min, k.slider_max = -.5, 1.5
        s.prev = {}
        s.arm.scale = (s.H,) * 3
    def face(s, d):
        for k in set(s.prev) | set(d):
            for q in s.keys.get(k, ()): q.value = d.get(k, 0)
        s.prev = dict(d)
    def pose(s, c, dt=1/30, sim=True):
        r = s.rig; c = dict(c); root = np.asarray(c.get('root', (0, 0, 0)), float); yaw = c.get('yaw', 0.); W = r.solve(c, dt, sim); r.apply(W, root, yaw); s.W = W; s.root = root; s.yaw = yaw; return W
    def world(s, bone, local=(0, 0, 0)):
        """toạ độ thế giới của điểm gắn trên xương"""
        R, p = s.W[bone]; return s.root + eul(0, 0, s.yaw) @ (p + R @ np.asarray(local, float)) * s.H
    def show(s, nm, on=True):
        for o in s.objs:
            if o.name.startswith(f'{s.code}_{nm}'): o.hide_render = not on
