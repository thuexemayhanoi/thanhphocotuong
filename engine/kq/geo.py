"""Khối cơ bản. Mọi lưới dồn vào `Part` (đỉnh, mặt, vật liệu, trọng số xương) rồi mới tạo object Blender."""
import bpy, math
import numpy as np
from . import mat as M

V = lambda *a: np.array(a, float)
def norm(v):
    v = np.asarray(v, float); n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-9)
def rot(axis, a):
    x, y, z = norm(axis); c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s], [y*x*C + z*s, c + y*y*C, y*z*C - x*s], [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])
def eul(x=0, y=0, z=0):
    return rot((0, 0, 1), z) @ rot((0, 1, 0), y) @ rot((1, 0, 0), x)
def frame(d, up=(0, 0, 1)):
    """ma trận cột (x, y, z) với z theo hướng d"""
    z = norm(d); x = np.cross(up, z)
    if np.linalg.norm(x) < 1e-3: x = np.cross((0, -1, 0), z)
    x = norm(x); return np.stack([x, np.cross(z, x), z], 1)
def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bez(p, n):
    """Catmull-Rom qua các điểm p"""
    p = np.asarray(p, float); k = len(p)
    if k == 2: return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for t in np.linspace(0, k - 1, n):
        i = min(int(t), k - 2); f = t - i; a, b, c, d = q[i:i + 4]
        out.append(.5 * ((2*b) + (-a + c) * f + (2*a - 5*b + 4*c - d) * f*f + (-a + 3*b - 3*c + d) * f**3))
    return np.array(out)

class Part:
    """một object: nhiều mảnh, nhiều vật liệu, có trọng số xương và morph"""
    def __init__(s, name):
        s.name = name; s.v = []; s.f = []; s.m = []; s.mats = []; s.w = []; s.attr = {}; s.keys = {}; s.n = 0; s.sub = 0; s.flat = set()
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s, v, f, m, w=None, strand=None, tint=None):
        """w: tên xương, hoặc dict xương→mảng trọng số"""
        v = np.asarray(v, float); k = len(v); i = s.mi(m)
        s.v.append(v); s.f += [tuple(int(a) + s.n for a in q) for q in f]; s.m += [i] * len(f)
        s.w.append((s.n, k, w))
        for nm, val, dv in (('strand', strand, 0.), ('tint', tint, 1.)):
            s.attr.setdefault(nm, []).append(np.full((k, 3), dv) if val is None else np.asarray(val, float))
        a = s.n; s.n += k; return a, k
    def verts(s): return np.vstack(s.v) if s.v else np.zeros((0, 3))
    # --- khối ---
    def loft(s, rings, m, w=None, cap=(1, 1), closed=True, strand=False, wfun=None):
        R = np.asarray(rings, float); a, b, _ = R.shape; v = R.reshape(-1, 3); f = []
        for i in range(a - 1):
            for j in range(b if closed else b - 1):
                k = (j + 1) % b; f.append((i*b + j, i*b + k, (i+1)*b + k, (i+1)*b + j))
        if closed and cap[0]:
            v = np.vstack([v, R[0].mean(0)]); c = len(v) - 1; f += [(c, (j+1) % b, j) for j in range(b)]
        if closed and cap[1]:
            v = np.vstack([v, R[-1].mean(0)]); c = len(v) - 1; f += [(c, (a-1)*b + j, (a-1)*b + (j+1) % b) for j in range(b)]
        st = None
        if strand is not False:
            st = np.zeros((len(v), 3)); g = np.stack(np.meshgrid(np.arange(b) / b, np.linspace(0, 1, a)), -1).reshape(-1, 2)
            st[:len(g), 0] = np.abs(g[:, 0] * 2 - 1) + strand * 7.31; st[:len(g), 1] = g[:, 1] + strand * 3.7
        ww = wfun(v) if wfun else w
        return s.add(v, f, m, ww, st)
    def tube(s, pts, r, m, w=None, seg=10, n=None, flat=1.0, up=(0, 0, 1), strand=False, cap=(1, 1), wfun=None, tw=0):
        """ống theo đường cong; r là số hoặc hàm t→bán kính; flat <1 làm dẹt"""
        P = bez(pts, n or max(6, len(pts) * 5)); k = len(P); T = norm(np.gradient(P, axis=0)); F = frame(T[0], up); rings = []
        for i in range(k):
            x = F[:, 0] - T[i] * (F[:, 0] @ T[i]); x = norm(x); y = np.cross(T[i], x); F = np.stack([x, y, T[i]], 1)
            t = i / (k - 1); rr = r(t) if callable(r) else r
            fl = flat(t) if callable(flat) else flat
            a = np.linspace(0, 2 * math.pi, seg, endpoint=False) + tw * t
            rings.append(P[i] + rr * (np.cos(a)[:, None] * x + fl * np.sin(a)[:, None] * y))
        return s.loft(rings, m, w, cap, True, strand, wfun)
    def ball(s, c, r, m, w=None, seg=16, R=None, e=2.0, wfun=None):
        """ellipsoid; e>2 thành khối bo góc"""
        r = np.broadcast_to(np.asarray(r, float), (3,)); rg = []
        for a in np.linspace(-math.pi/2, math.pi/2, seg // 2 + 1)[1:-1]:
            t = np.linspace(0, 2*math.pi, seg, endpoint=False)
            d = np.stack([np.cos(a)*np.cos(t), np.cos(a)*np.sin(t), np.full(seg, math.sin(a))], 1)
            d = d * (np.abs(d)**e).sum(1, keepdims=True)**(-1/e); rg.append(d * r)
        rg = np.array(rg); top = np.array([[0, 0, r[2]]]); 
        v = rg.reshape(-1, 3); n = len(rg); f = [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(n-1) for j in range(seg)]
        v = np.vstack([v, -top, top]); L = len(v)
        f += [(L-2, (j+1) % seg, j) for j in range(seg)] + [(L-1, (n-1)*seg+j, (n-1)*seg+(j+1) % seg) for j in range(seg)]
        if R is not None: v = v @ np.asarray(R).T
        v = v + c
        return s.add(v, f, m, wfun(v) if wfun else w)
    def box(s, c, d, m, w=None, R=None, b=None, taper=(1, 1), wfun=None):
        """hộp vát cạnh thật (24 đỉnh); d là kích thước đầy đủ"""
        d = np.asarray(d, float) / 2; b = min(d) * .28 if b is None else min(b, min(d) * .98); v = []; idx = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    for ax in range(3):
                        p = np.array([sx, sy, sz]) * (d - b); p[ax] = (sx, sy, sz)[ax] * d[ax]
                        idx[(sx, sy, sz, ax)] = len(v); v.append(p)
        v = np.array(v); f = []
        for ax in range(3):
            o = [i for i in range(3) if i != ax]
            for sg in (-1, 1):
                q = []
                for a, c2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    k = [0, 0, 0]; k[ax] = sg; k[o[0]] = a; k[o[1]] = c2; q.append(idx[(*k, ax)])
                f.append(q)
            for a in (-1, 1):
                for c2 in (-1, 1):
                    k1 = [0]*3; k2 = [0]*3; k1[ax] = -1; k2[ax] = 1
                    for k in (k1, k2): k[o[0]] = a; k[o[1]] = c2
                    f.append([idx[(*k1, o[0])], idx[(*k2, o[0])], idx[(*k2, o[1])], idx[(*k1, o[1])]])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1): f.append([idx[(sx, sy, sz, a)] for a in range(3)])
        out = []
        for q in f:
            P = v[q]; nn = np.cross(P[1] - P[0], P[2] - P[0]); out.append(q if nn @ P.mean(0) > 0 else q[::-1])
        t = (v[:, 2] / d[2] + 1) / 2
        v[:, 0] *= 1 + (taper[0] - 1) * t; v[:, 1] *= 1 + (taper[1] - 1) * t
        if R is not None: v = v @ np.asarray(R).T
        v = v + c
        return s.add(v, out, m, wfun(v) if wfun else w)
    def cyl(s, a, b, r, m, w=None, seg=20, r2=None, bev=None, wfun=None):
        """trụ vát mép từ a tới b"""
        a, b = np.asarray(a, float), np.asarray(b, float); r2 = r if r2 is None else r2; L = np.linalg.norm(b - a); F = frame(b - a)
        bev = min(r, r2, L) * .18 if bev is None else bev; t = np.linspace(0, 2*math.pi, seg, endpoint=False); C = np.cos(t)[:, None]*F[:, 0] + np.sin(t)[:, None]*F[:, 1]
        R = [a + C * (r - bev), a + C * (r - bev * .3) + F[:, 2] * bev * .3, a + C * r + F[:, 2] * bev, b + C * r2 - F[:, 2] * bev, b + C * (r2 - bev * .3) - F[:, 2] * bev * .3, b + C * (r2 - bev)]
        return s.loft(R, m, w, wfun=wfun)
    def lathe(s, prof, m, w=None, c=(0, 0, 0), R=None, seg=28, cap=(1, 1), wfun=None):
        """tiện tròn: prof = [(r, z)...]"""
        t = np.linspace(0, 2*math.pi, seg, endpoint=False); rg = [np.stack([r*np.cos(t), r*np.sin(t), np.full(seg, z)], 1) for r, z in prof]
        rg = np.array(rg)
        if R is not None: rg = rg @ np.asarray(R).T
        return s.loft(rg + np.asarray(c), m, w, cap, wfun=wfun)
    def torus(s, c, r, r2, m, w=None, R=None, seg=28, s2=8, sc=(1, 1), wfun=None):
        t = np.linspace(0, 2*math.pi, seg, endpoint=False); u = np.linspace(0, 2*math.pi, s2, endpoint=False)
        T, U = np.meshgrid(t, u, indexing='ij'); v = np.stack([(r + r2*np.cos(U))*np.cos(T)*sc[0], (r + r2*np.cos(U))*np.sin(T)*sc[1], r2*np.sin(U)], -1).reshape(-1, 3)
        f = [(i*s2+j, ((i+1) % seg)*s2+j, ((i+1) % seg)*s2+(j+1) % s2, i*s2+(j+1) % s2) for i in range(seg) for j in range(s2)]
        if R is not None: v = v @ np.asarray(R).T
        v = v + c; return s.add(v, f, m, wfun(v) if wfun else w)
    def sheet(s, G, m, w=None, th=.012, wfun=None):
        """tấm vải dày từ lưới điểm G[a][b]"""
        G = np.asarray(G, float); a, b, _ = G.shape; du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0); N = norm(np.cross(du, dv)) * th / 2
        A = (G + N); B = (G - N); rg = [np.vstack([A[i], B[i][::-1]]) for i in range(a)]
        v = np.array(rg); k = 2 * b
        f = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(a-1) for j in range(k)]
        f += [(j, k-1-j, k-2-j, j+1) for j in range(b-1)] + [((a-1)*k+j+1, (a-1)*k+k-2-j, (a-1)*k+k-1-j, (a-1)*k+j) for j in range(b-1)]
        v = v.reshape(-1, 3); return s.add(v, [q[::-1] for q in f], m, wfun(v) if wfun else w)
    # --- xuất ra Blender ---
    def make(s, sub=0, coll=None, smooth_=True, arm=None):
        me = bpy.data.meshes.new(s.name); v = s.verts(); me.from_pydata(v.tolist(), [], s.f); 
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m)
        me.polygons.foreach_set('use_smooth', [smooth_] * len(s.f))
        a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', v.ravel())
        for nm in ('strand', 'tint'):
            d = np.vstack(s.attr[nm])
            if nm == 'strand' and d.any():
                a = me.attributes.new(nm, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', d.ravel())
            if nm == 'tint':
                a = me.color_attributes.new(nm, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.hstack([d, np.ones((len(d), 1))]).ravel())
        me.validate(); me.update()
        o = bpy.data.objects.new(s.name, me); (coll or bpy.context.scene.collection).objects.link(o)
        if arm is not None:
            groups = {}
            for a0, k, w in s.w:
                if w is None: continue
                if isinstance(w, str): groups.setdefault(w, []).append((a0, np.ones(k)))
                else:
                    for bn, arr in w.items(): groups.setdefault(bn, []).append((a0, np.asarray(arr)))
            for bn, L in groups.items():
                g = o.vertex_groups.new(name=bn)
                for a0, arr in L:
                    q = np.round(arr, 2)
                    for val in np.unique(q):
                        if val > 0: g.add((np.nonzero(q == val)[0] + a0).tolist(), float(val), 'REPLACE')
            o.parent = arm; md = o.modifiers.new('rig', 'ARMATURE'); md.object = arm
        if s.keys:
            o.shape_key_add(name='Basis')
            for nm, kv in s.keys.items():
                k = o.shape_key_add(name=nm); k.data.foreach_set('co', kv.ravel()); k.value = 0
        if sub:
            md = o.modifiers.new('sub', 'SUBSURF'); md.levels = md.render_levels = sub
        return o
