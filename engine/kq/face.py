"""Khuôn mặt: đầu có miệng mở thật, mắt, mí, mày, răng, lưỡi. Mọi biểu cảm là morph tính từ cùng một hàm bề mặt."""
import math
import numpy as np
from .geo import Part, norm, smooth, bez, V
from . import mat as M

NEU = dict(w=.062, hu=.0022, hl=.0022, c=.004, sk=0., puck=0., jaw=0., cl=0., cr=0., cu=0., e=.9, ox=0., tu=.34, tl=0.)
# 20 khẩu hình tiếng Việt: w nửa rộng, hu/hl mở lên/xuống, c khoé, puck chu môi, jaw hạ hàm, tu/tl răng trên/dưới
VIS = {
 'v_nghi': {}, 'v_a': dict(w=.066, hu=.014, hl=.075, jaw=.030), 'v_aw': dict(w=.060, hu=.013, hl=.060, jaw=.022), 'v_e': dict(w=.076, hu=.010, hl=.046, c=.008, jaw=.014),
 'v_ee': dict(w=.080, hu=.008, hl=.034, c=.010, jaw=.008), 'v_i': dict(w=.088, hu=.007, hl=.022, c=.013, jaw=.003, tu=.55), 'v_o': dict(w=.040, hu=.020, hl=.050, puck=.012, jaw=.022, tu=.12),
 'v_oo': dict(w=.034, hu=.018, hl=.036, puck=.018, jaw=.012, tu=0), 'v_ow': dict(w=.046, hu=.014, hl=.040, puck=.006, jaw=.014, tu=.2), 'v_u': dict(w=.022, hu=.012, hl=.018, puck=.024, tu=0),
 'v_uw': dict(w=.070, hu=.006, hl=.018, c=-.002, tu=.6), 'v_bmp': dict(w=.054, hu=.0005, hl=.0005, c=-.002, puck=-.003), 'v_fv': dict(w=.060, hu=.010, hl=.004, tu=.95), 'v_l': dict(w=.062, hu=.010, hl=.034, jaw=.008, tu=.4),
 'v_tdn': dict(w=.066, hu=.007, hl=.018, tu=.75), 'v_sx': dict(w=.070, hu=.008, hl=.014, tu=.55, tl=.5, c=.004), 'v_ch': dict(w=.044, hu=.012, hl=.018, puck=.012, tu=.5, tl=.4), 'v_kg': dict(w=.064, hu=.009, hl=.030, jaw=.008),
 'v_nh': dict(w=.074, hu=.006, hl=.016, c=.008, tu=.7), 'v_h': dict(w=.058, hu=.010, hl=.026, jaw=.006)}
MOU = {
 'm_cuoi': dict(w=.092, hu=.003, hl=.003, c=.026, cu=.6), 'm_cuoi_to': dict(w=.100, hu=.004, hl=.088, c=.030, jaw=.020, cu=1, tu=.3), 'm_nhech': dict(w=.082, hu=.003, hl=.003, c=.012, sk=.24, ox=.012), 'm_cuoi_rang': dict(w=.104, hu=.012, hl=.026, c=.024, cu=.8, tu=.98),
 'm_het': dict(w=.090, hu=.026, hl=.098, c=-.006, jaw=.040, tu=.22, tl=.16), 'm_gian': dict(w=.092, hu=.020, hl=.024, c=-.012, tu=.52, tl=.5), 'm_meu': dict(w=.066, hu=.003, hl=.003, c=-.024), 'm_khoc': dict(w=.082, hu=.024, hl=.060, c=-.030, jaw=.022, tu=.25),
 'm_o': dict(w=.036, hu=.026, hl=.052, jaw=.026, tu=0), 'm_so': dict(w=.076, hu=.022, hl=.040, c=-.018, jaw=.012, tu=.3), 'm_phong': dict(w=.040, hu=.002, hl=.002, cl=1, cr=1), 'm_nhai_t': dict(w=.052, hu=.003, hl=.003, cl=1.25, sk=.05), 'm_nhai_p': dict(w=.052, hu=.003, hl=.003, cr=1.25, sk=-.05), 'm_chu': dict(w=.020, hu=.004, hl=.004, puck=.022)}

class Face:
    def __init__(s, a=.27, b=.25, c=.275, n=3.2, jaw=.92, top=.94, eye=(.098, .030), er=(.066, .062), iris=.027, nose=(.020, .030, .020), mz=-.120, cheek=0., lid0=.10, female=False, chin=0., C=(0, 0, 0)):
        s.__dict__.update(locals()); s.C = np.asarray(C, float); s.b2 = b
        s.m = norm(V(0, -b, mz * 1.02)); s.X = V(1, 0, 0); s.Z = norm(np.cross(s.m, s.X)); s.Z *= np.sign(s.Z[2]); s.rho = math.hypot(b, mz)
    def aw(s, z):
        t = z / s.c
        return np.where(t < 0, 1 + (s.jaw - 1) * smooth(0, 1, -t), 1 + (s.top - 1) * smooth(0, 1, t))
    def disp(s, x, z, f, p=None):
        """độ lồi theo hướng ra ngoài: mũi, má"""
        p = {**NEU, **(p or {})}; nw, nh, no = s.nose; g = lambda x0, z0, sx, sz: np.exp(-((x - x0) / sx) ** 2 - ((z - z0) / sz) ** 2)
        k = no * g(0, -.030, nw, nh) + no * .32 * g(0, .0, nw * .75, nh * 1.7)
        ck = s.cheek
        k = k + (ck + .055 * p['cl']) * g(s.a * .62, -.105, .085, .075) + (ck + .055 * p['cr']) * g(-s.a * .62, -.105, .085, .075)
        k = k + .013 * p['cu'] * (g(s.a * .55, -.062, .06, .035) + g(-s.a * .55, -.062, .06, .035)) + s.chin * g(0, -s.c * .82, .07, .05)
        k = k + p['puck'] * 1.3 * g(p['ox'], s.mz, .045, .04)
        return k * f
    def surf(s, d, p=None):
        d = norm(d); lo = np.zeros(d.shape[:-1]); hi = np.full(d.shape[:-1], .6)
        for _ in range(26):
            r = (lo + hi) / 2; q = d * r[..., None]; w = s.aw(q[..., 2])
            f = np.abs(q[..., 0] / (s.a * w)) ** s.n + np.abs(q[..., 1] / (s.b * (1 + (w - 1) * .6))) ** s.n + np.abs(q[..., 2] / s.c) ** s.n
            lo = np.where(f < 1, r, lo); hi = np.where(f < 1, hi, r)
        q = d * lo[..., None]; fr = smooth(.02, -.10, q[..., 1]); k = s.disp(q[..., 0], q[..., 2], fr, p)
        o = norm(d * V(1, 1, .55) + V(0, 0, 0)); return q + o * k[..., None]
    def front(s, x, z, off=0.):
        """điểm mặt trước tại (x, z), nhô ra thêm off"""
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); w = s.aw(z)
        t = 1 - np.abs(x / (s.a * w)) ** s.n - np.abs(z / s.c) ** s.n; y = -s.b * (1 + (w - 1) * .6) * np.maximum(t, 1e-4) ** (1 / s.n)
        return np.stack([x, y - s.disp(x, z, 1.) * .95 - off, z], -1)
    def lip(s, th, p):
        C, S = np.cos(th), np.sin(th); x = p['w'] * np.sign(C) * np.abs(C) ** p['e']; h = np.where(S > 0, p['hu'], p['hl'])
        z = h * np.sign(S) * np.abs(S) ** .72 + p['c'] * (np.abs(x) / max(p['w'], 1e-4)) ** 2.2 + p['sk'] * x
        return np.stack([(x + p['ox']) / s.rho, z / s.rho], -1)
    def d3(s, uv):
        ph = np.linalg.norm(uv, axis=-1, keepdims=True); k = np.where(ph < 1e-6, 1, np.sin(ph) / np.maximum(ph, 1e-6))
        return np.cos(ph) * s.m + k * (uv[..., :1] * s.X + uv[..., 1:] * s.Z)
    def uv(s, P):
        d = norm(P); c = np.clip(d @ s.m, -1, 1); ph = np.arccos(c); t = np.stack([d @ s.X, d @ s.Z], -1); return norm(t) * ph[..., None]
    def warp(s, P, p, base=None):
        """dời điểm gần mặt theo miệng/hàm/má"""
        p = {**NEU, **p}; u = s.uv(P) if base is None else base; th = np.arctan2(u[..., 1], u[..., 0]) if base is None else s._th
        l0 = s.lip(th, NEU); dl = s.lip(th, p) - l0; ph = np.maximum(np.linalg.norm(u, axis=-1) - np.linalg.norm(l0, axis=-1), 0)
        up = u[..., 1] > 0; f = np.exp(-(ph / np.where(up, .16, .34)) ** 1.6)
        n = u + dl * f[..., None]; Q = P + s.surf(s.d3(n), p) - s.surf(s.d3(u))
        j = p['jaw'] * smooth(s.mz + .02, s.mz - .10, P[..., 2]) * smooth(.16, -.06, P[..., 1]); Q[..., 2] -= j; return Q
    # ---- lưới đầu ----
    def head(s, skin, mouth, w='head'):
        N = 72; th = np.linspace(0, 2 * math.pi, N, endpoint=False); ph = np.concatenate([[0, .016, .04, .075, .12, .17, .23, .3, .38, .47, .57], np.linspace(.68, 3.05, 24)])
        T, F = np.meshgrid(th, ph); s._th = T; l0 = s.lip(T, NEU); u = l0 * (1 - smooth(0, .62, F))[..., None] + F[..., None] * np.stack([np.cos(T), np.sin(T)], -1)
        P0 = s.surf(s.d3(u)); K = {**VIS, **MOU}
        def full(p):
            Q = s.warp(P0, p, u) if p else P0.copy(); L = Q[0]; c = L.mean(0); inn = []
            Q[1] = Q[1] + V(0, -.0035, 0)
            for dy, sc in ((.010, .985), (.035, 1.06), (.085, 1.0), (.12, .6)): inn.append(c + (L - c) * V(sc, 1, sc) + V(0, dy, 0))
            I = np.array(inn)[::-1]; return np.vstack([I.reshape(-1, 3), Q.reshape(-1, 3)])
        base = full(None); R = len(ph) + 4; f = [(i*N+j, i*N+(j+1) % N, (i+1)*N+(j+1) % N, (i+1)*N+j) for i in range(R-1) for j in range(N)]
        A = Part('dau'); tint = np.ones((len(base), 3)); x, y, z = base.T; g = lambda x0, z0, a, b: np.exp(-((np.abs(x) - x0) / a) ** 2 - ((z - z0) / b) ** 2) * (y < 0)
        bl = g(s.a * .60, -.085, .055, .042) * (.55 if s.female else .38); tint *= 1 - bl[:, None] * V(.0, .42, .40)
        ns = np.exp(-(x / .035) ** 2 - ((z + .03) / .035) ** 2) * (y < 0) * .30; tint *= 1 - ns[:, None] * V(0, .4, .42)
        li = np.zeros(len(base)); li[3*N:5*N] = 1; li[5*N:6*N] = .55; tint *= 1 - li[:, None] * (V(.05, .52, .48) if s.female else V(.10, .38, .38))
        fm = [q for q in f if q[0] < 3 * N]; fs = [q for q in f if q[0] >= 3 * N]
        A.add(base + s.C, f, skin, w, None, tint); im = A.mi(mouth); A.m = [im if q[0] < 3 * N else 0 for q in A.f]
        L = len(base); A.add(np.array([base[:N].mean(0), base[-N:].mean(0)]) + s.C, [], skin, w)
        A.f += [(L, (j+1) % N, j) for j in range(N)] + [(L+1, L-N+j, L-N+(j+1) % N) for j in range(N)]; A.m += [im]*N + [0]*N
        def pack(p):
            v = full(p); return np.vstack([v, v[:N].mean(0), v[-N:].mean(0)]) + s.C
        A.keys = {k: pack(p) for k, p in K.items() if p}; return A
    def teeth(s, white, tong, w='head'):
        A = Part('rang_luoi'); n = 13; t = np.linspace(-1, 1, n)
        def shp(p):
            p = {**NEU, **p}; op = p['hu'] + p['hl']; o = []; zl = lambda x, up: s.mz + p['c'] * np.abs(x) ** 2.2 + p['sk'] * x * p['w'] + (p['hu'] if up else -p['hl']) * np.maximum(1 - x*x, 0) ** .36
            for up, h in ((True, p['tu']), (False, p['tl'])):
                xx = t * .93; z0 = zl(xx, up); z1 = zl(xx, not up); H = np.clip(np.abs(z0 - z1) * (h if h else .02), .0004, .05); sg = -1 if up else 1
                for zz, dy in ((z0 - sg * .006, .010), (z0 + sg * H * .5, .008), (z0 + sg * H * .93, .009), (z0 + sg * H, .016)):
                    q = s.front(xx * p['w'] + p['ox'], np.clip(zz, -s.c * .9, 0)); q[..., 1] += dy + (.03 if h == 0 else 0); q[..., 1] = np.maximum(q[..., 1], q[n // 2, 1]) ; o.append(q)
            tn = []
            for r in np.linspace(0, 1, 6):
                a = np.linspace(0, 2*math.pi, 14, endpoint=False); tw = p['w'] * .62; thh = max(p['hl'] * .40, .001); cz = s.mz - p['hl'] * .66
                q = np.stack([p['ox'] + r * tw * np.cos(a), np.full(14, 0.), cz + r * thh * np.sin(a) * 1.05], 1); y0 = s.front(p['ox'], s.mz)[1]; q[:, 1] = np.maximum(y0 + .052 - .016 * (1 - r*r), s.front(np.full(14, float(p['ox'])), np.clip(q[:, 2], -s.c * .9, 0))[..., 1] + .024) + (0 if op > .02 else .04); tn.append(q)
            return np.array(o).reshape(-1, 3), np.array(tn).reshape(-1, 3)
        a, b = shp({}); f = []
        for g in range(2): f += [(g*4*n + i*n + j, g*4*n + (i+1)*n + j, g*4*n + (i+1)*n + j+1, g*4*n + i*n + j+1) for i in range(3) for j in range(n-1)]
        A.add(a + s.C, f, white, w); A.add(b + s.C, [(i*14+j, i*14+(j+1) % 14, (i+1)*14+(j+1) % 14, (i+1)*14+j) for i in range(5) for j in range(14)], tong, w)
        A.keys = {k: np.vstack(shp(p)) + s.C for k, p in {**VIS, **MOU}.items() if p}; return A
    # ---- mắt ----
    def dome(s, x, z, cx):
        r2 = ((x - cx) / s.er[0]) ** 2 + ((z - s.eye[1]) / s.er[1]) ** 2; return .016 * np.sqrt(np.maximum(1 - r2, 0))
    def eyes(s, white, iris, black, spark, w='head', only=None):
        A = Part('mat'); n = 32; a = np.linspace(0, 2*math.pi, n, endpoint=False); L = []
        G = {'g_trai': (.030, 0), 'g_phai': (-.030, 0), 'g_len': (0, .024), 'g_xuong': (0, -.024)}
        for sd in (1, -1):
            if only and sd != only: continue
            cx = sd * s.eye[0]; rg = []
            for r in (0.001, .3, .55, .75, .9, 1.0, 1.05):
                x = cx + r * s.er[0] * np.cos(a); z = s.eye[1] + r * s.er[1] * np.sin(a); q = s.front(x, z, s.dome(x, z, cx) + (.0 if r < 1 else -.004)); rg.append(q)
            A.loft(np.array(rg) + s.C, white, w, (1, 0))
            def ir(g, R, hl=None, cx=cx):
                gx, gz = cx + g[0] + (0 if hl is None else hl[0]), s.eye[1] - .003 + g[1] + (0 if hl is None else hl[1]); o = []
                for r in (.001, .5, 1.0, 1.06):
                    x = gx + r * R * np.cos(a); z = gz + r * R * np.sin(a); lim = (x - cx) / s.er[0]; o.append(s.front(x, z, s.dome(x, z, cx) + (.0016 if hl is None else .0030) + (.002 * (1 - r*r) if hl is None else .001) - (.004 if r > 1 else 0)))
                return np.array(o)
            I = s.iris
            for R, m, hl in ((I, iris, None), (I * .60, black, (0, 0)), (I * .28, spark, (I * .34, I * .40)), (I * .13, spark, (-I * .38, -I * .36))):
                k0 = A.n; A.loft(ir((0, 0), R, hl) + s.C, m, w, (1, 0)); L.append((k0, A.n, ir, R, hl))
        base = A.verts(); K = {}
        for nm, g in G.items():
            v = base.copy()
            for a0, a1, fn, R, hl in L: q = fn(g, R, hl).reshape(-1, 3) + s.C; v[a0:a0 + len(q)] = q; v[a0 + len(q)] = q[:n].mean(0)
            K[nm] = v
        for a0, a1, fn, R, hl in L: base[a0 + 4*n] = base[a0:a0+n].mean(0)
        A.keys = K; return A
    def lids(s, skin, dark, w='head', only=None):
        out = []
        for sd, nm in ((1, 'T'), (-1, 'P')):
            if only and sd != only: continue
            A = Part('mi_' + nm); nu = 21; u = np.linspace(-1, 1, nu); cx = sd * s.eye[0]; ex = 1.07
            def line(l, tilt=0): r = np.sqrt(np.maximum(1 - u*u, 0)); return np.clip((1 - 2*l) * r + tilt * u * sd, -r, r)
            def shp(l=None, tilt=0, low=1.0, joy=False):
                l = s.lid0 if l is None else l; r = np.sqrt(np.maximum(1 - u*u, 0)); X = cx + u * s.er[0] * ex; zz = lambda q: s.eye[1] + q * s.er[1] * ex
                up = line(l, tilt); lo = -r * low
                if joy: up = .95 * r - .42; up = np.clip(up, -r, r); lo = up - .02
                lo = np.minimum(lo, up); rows = []
                off = lambda q, k: s.front(X, zz(q), s.dome(X, zz(q), cx) + k)
                for t in np.linspace(0, 1, 10): q = r + (up - r) * t; rows.append(off(q, -.003 if t == 0 else .0062))
                rows.append(off(up, .0005)); lw = []
                for t in (0, .5, 1.0): q = -r + (lo + r) * t; lw.append(off(q, -.003 if t == 0 else .0045))
                lw.append(off(lo, 0.)); th = (.0075 if s.female else .0052) * (1.15 if joy else 1); ls = []
                for t, k in ((0, .0035), (.35, .0095), (.8, .0085), (1, .001)):
                    wd = th * (1 - .75 * np.abs(u) ** 6) ; q = off(up, k); q[..., 2] += (t - .35) * wd * 2 - (.004 if joy else 0)
                    if s.female: q[..., 0] += sd * .013 * smooth(.62, 1, u * sd); q[..., 2] += .010 * smooth(.62, 1, u * sd)
                    ls.append(q)
                return np.array(rows), np.array(lw), np.array(ls)
            def pack(*a, **k): return np.vstack([q.reshape(-1, 3) for q in shp(*a, **k)]) + s.C
            r, l, d = shp(); g = lambda k, off=0: [(i*nu+j, (i+1)*nu+j, (i+1)*nu+j+1, i*nu+j+1) for i in range(k-1) for j in range(nu-1)]
            A.add(r.reshape(-1, 3) + s.C, g(11), skin, w, None, np.full((11*nu, 3), .96)); A.add(l.reshape(-1, 3) + s.C, g(4), skin, w, None, np.full((4*nu, 3), .97)); A.add(d.reshape(-1, 3) + s.C, g(4), dark, w)
            A.keys = {'l_35_' + nm: pack(.38), 'l_70_' + nm: pack(.68), 'l_100_' + nm: pack(.93), 'l_gian_' + nm: pack(.30, .42), 'l_buon_' + nm: pack(.30, -.40), 'l_mo_' + nm: pack(0.), 'l_nheo_' + nm: pack(.36, 0, .35), 'l_vui_' + nm: pack(joy=True)}
            out.append(A)
        return out
    def brows(s, hair, w='head', th=.017, ln=.120, z=.034, tilt=0., only=None):
        out = []
        for sd, nm in ((1, 'T'), (-1, 'P')):
            if only and sd != only: continue
            A = Part('may_' + nm); n = 9; t = np.linspace(0, 1, n); x0 = s.eye[0] - ln * .54; zb = s.eye[1] + s.er[1] + z - .012
            def shp(dz=0, tl=0, arc=.012, dx=0):
                X = x0 + ln * t - dx; Z = zb + dz + (tl + tilt) * (t - .45) + arc * np.sin(t * math.pi); H = th * (.80 + .35 * np.sin(np.minimum(t * 2.2, math.pi) ) ) * (1 - .62 * t ** 3); o = []
                for k, a in enumerate(np.linspace(0, 2*math.pi, 8, endpoint=False)):
                    q = s.front(sd * X, Z + H * math.sin(a) * .5, .008 + .010 * math.cos(a)); o.append(q)
                return np.array(o).transpose(1, 0, 2)
            A.loft(shp() + s.C, hair, w, strand=.3 + .2 * sd)
            def pk(**k): q = shp(**k) + s.C; return np.vstack([q.reshape(-1, 3), q[0].mean(0), q[-1].mean(0)])
            A.keys = {'b_len_' + nm: pk(dz=.030, arc=.020), 'b_gian_' + nm: pk(dz=-.014, tl=.062, arc=.004, dx=.010), 'b_buon_' + nm: pk(dz=.010, tl=-.058, arc=.004, dx=.004), 'b_xuong_' + nm: pk(dz=-.018, arc=.004)}
            out.append(A)
        return out
    def ears(s, skin, w='head', sz=1.0):
        A = Part('tai')
        for sd in (1, -1):
            c = V(sd * (s.a * .985 + .012 * sz), .030, -.020); R = np.array([[.30 * sd, .0, sd * .95], [.95, 0, -.30], [0, 1, 0]]).astype(float)
            n = 22; a = np.linspace(0, 2*math.pi, n, endpoint=False); sh = np.stack([np.cos(a) * .043 * (1 + .12*np.sin(a)), np.sin(a) * .058 - .0], 1) * sz; rg = []
            for k, h in ((.55, -.030), (.80, -.014), (.99, .006), (1.0, .018), (.86, .026), (.70, .018), (.48, .008), (.2, .006)):
                q = np.stack([sh[:, 0]*k, sh[:, 1]*k, np.full(n, h*sz)], 1); rg.append(q @ np.array([[0, .94*1, 0], [0, 0, 1], [sd, -.32, 0]]) + c)
            rg = np.array(rg); tn = np.ones((len(rg)*n + 2, 3)); tn[4*n:] *= V(.95, .70, .66)
            A.loft(rg + s.C, skin, w); A.attr['tint'][-1] = tn
        return A
