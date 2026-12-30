"""Linh vật: ngựa, lừa (4 chân) và gà con. Cùng giao diện với Char."""
import bpy, math
import numpy as np
from .geo import *
from . import mat as M, hair as HR
from .face import Face
from .rig import Rig
from .body import chain_w, swirl
from .char import Char, ALL, nv
g = M.get; PI = math.pi
class QRig(Rig):
    def __init__(s, bones, chains, name, legs):
        s.par = {b: p for b, (p, h, t) in bones.items()}; s.h = {b: np.asarray(h, float) for b, (p, h, t) in bones.items()}; s.t = {b: np.asarray(t, float) for b, (p, h, t) in bones.items()}; s.chains = {}; s.legs = legs
        for nm, (par, pts) in chains.items():
            L = []
            for i in range(len(pts) - 1): b = f'{nm}{i}'; s.par[b] = par if i == 0 else L[-1]; s.h[b], s.t[b] = np.asarray(pts[i], float), np.asarray(pts[i+1], float); L.append(b)
            s.chains[nm] = L
        s.order = []
        def visit(b):
            if b in s.order: return
            if s.par[b]: visit(s.par[b])
            s.order.append(b)
        for b in s.par: visit(b)
        s.name = name; s.state = {}
    def solve(s, c, dt=1/30, sim=True):
        g_ = lambda k, d=(0, 0, 0): np.asarray(c.get(k, d), float); W = {}; W['body'] = (eul(*g_('hip_r')), s.h['body'] + g_('hip'))
        for b in s.order:
            if b in W or any(b in L for L in s.chains.values()) or b[:3] in ('leg', 'shi', 'hof'): continue
            pr, pp = W[s.par[b]]; W[b] = (pr @ eul(*g_(b)), pp + pr @ (s.h[b] - s.h[s.par[b]]))
        for i in range(s.legs):
            pr, pp = W[s.par[f'leg{i}']]; S = pp + pr @ (s.h[f'leg{i}'] - s.h[s.par[f'leg{i}']]); K0, A0 = s.h[f'shi{i}'], s.h[f'hof{i}']; l1, l2 = np.linalg.norm(K0 - s.h[f'leg{i}']), np.linalg.norm(A0 - K0); T = A0 + g_(f'f{i}'); d0, d1 = norm(K0 - s.h[f'leg{i}']), norm(A0 - K0); pole = V(0, -1 if i < 2 and s.legs == 4 else 1, .1); K, A, p = s.two(S, T, l1, l2, pole); n0 = pole
            W[f'leg{i}'] = (s.fr(K - S, p) @ s.fr(d0, n0).T, S); W[f'shi{i}'] = (s.fr(A - K, p) @ s.fr(d1, n0).T, K); W[f'hof{i}'] = (eul(*g_(f'fr{i}')), A)
        wind = g_('wind'); base = g_('root'); RY = eul(0, 0, c.get('yaw', 0.))
        for nm, L in s.chains.items():
            pr, pp = W[s.par[L[0]]]; p = pp + pr @ (s.h[L[0]] - s.h[s.par[L[0]]]); st = s.state.get(nm); new = []
            for i, b in enumerate(L):
                v0 = s.t[b] - s.h[b]; ln = np.linalg.norm(v0); goal = norm(pr @ v0 * .8 + V(0, 0, -1) * ln * .2) * ln
                if sim and st is not None: tip = RY.T @ (st[i][0] - base); vel = RY.T @ st[i][1]; vel = vel + ((p + goal - tip) * 80 - vel * 9 + wind * 7) * dt; d = norm(tip + vel * dt - p) * ln
                else: d = goal; vel = V(0, 0, 0)
                a, q = norm(v0), norm(pr.T @ d); ax = np.cross(a, q); an = math.atan2(np.linalg.norm(ax), a @ q); W[b] = (pr @ (rot(ax, an) if an > 1e-4 else np.eye(3)), p); tp = p + d; new.append((base + RY @ tp, RY @ vel)); p = tp
            s.state[nm] = new
        return W

class Beast(Char):
    human = False
    def __init__(s, code, coll=None):
        s.code = code; s.name, kw, fn = ALL[code]; s.coll = coll or bpy.data.collections.new(code)
        if not s.coll.users: bpy.context.scene.collection.children.link(s.coll)
        s.kw = kw; s.parts = {}; s.chains = {}; s.objs = []; s.H = kw.get('H', 1.); s.sub = {}; s.facep = []; s.keys = {}; s.prev = {}; fn(s); s.bighead(kw.get('dau', 1.0))
        s.rig = QRig(s.bones, s.chains, 'xuong_' + code, s.nleg); s.arm = s.rig.build(s.coll); s.fobj = [p.make(1, s.coll, arm=s.arm) for p in s.facep]; s.objs = list(s.fobj) + [p.make(s.sub.get(n, 0), s.coll, arm=s.arm) for n, p in s.parts.items() if p.n]
        for o in s.objs: o.name = f'{code}_{o.name}'
        for o in s.fobj:
            if o.data.shape_keys:
                for k in o.data.shape_keys.key_blocks[1:]: s.keys.setdefault(k.name, []).append(k)
        s.arm.scale = (s.H,) * 3
def _bighead(s, k):
    """phóng đầu quanh gốc cổ, giữ trọng số"""
    if k == 1: return
    P = np.array(s.bones['head'][1]) - V(0, 0, .03); isin = lambda n: n in ('head', 'jaw', 'earL', 'earR'); f = lambda v, w=1.: v + (v - P) * (k - 1) * np.asarray(w).reshape(-1, 1) if np.ndim(v) == 2 else v + (v - P) * (k - 1)
    for p in list(s.parts.values()) + s.facep:
        M_ = p.verts(); o = 0; W = np.zeros(len(M_))
        for a0, n, w in p.w: W[a0:a0+n] = float(isin(w)) if isinstance(w, str) else sum((np.asarray(q) for b, q in (w or {}).items() if isin(b)), np.zeros(n))
        p.keys = {a: f(q, W) for a, q in p.keys.items()}; q = f(M_, W); L = []
        for v in p.v: L.append(q[o:o+len(v)]); o += len(v)
        p.v = L
    s.bones = {b: ((a, f(np.array(h)) if b in ('jaw', 'earL', 'earR') else h, f(np.array(t_)) if isin(b) else t_)) for b, (a, h, t_) in s.bones.items()}
Beast.bighead = _bighead
def eyeset(s, F, iris='#3a1f12', brow='#1c1412', br={}, lid='#ffffff', kind='fur'):
    G = lambda c, **k: g('gloss', c, **k); s.F = F; s.facep += [F.eyes(G('#fdfaf4', r=.1), G(iris, r=.12), G('#080404', r=.1), g('glow', '#ffffff', e=2.2)), *F.lids(g(kind, lid), g('plain', '#160c0a')), *F.brows(g('hair', brow), **br)]
def quad(s, coat, mane, hoof='#2e2624', muz=None, k=1.0, ear=.16, legr=.075, neckl=1., fur=False, muzl=1., tail='long'):
    """thân bốn chân, trả về hàm bề mặt lưng"""
    c = g('fur', coat); mz = g('fur', muz or coat); m = g('hair', mane); A = s.P('than'); s.sub['than'] = 1; HC = V(0, -.70, 1.52) * V(1, 1, 1); NB = V(0, -.33, .92); NT = V(0, -.60, 1.40)
    B = {'body': (None, (0, .05, .82), (0, -.30, .82)), 'neck': ('body', NB, (NB+NT)/2), 'neck2': ('neck', (NB+NT)/2, NT), 'head': ('neck2', NT, HC + V(0, 0, .2)), 'jaw': ('head', HC + V(0, -.02, -.12), HC + V(0, -.22, -.24))}
    for i, (x, y) in enumerate(((.13, -.30), (-.13, -.30), (.14, .36), (-.14, .36))): B[f'leg{i}'] = ('body', (x, y, .74), (x, y+(-.01 if i < 2 else .03), .42)); B[f'shi{i}'] = (f'leg{i}', (x, y+(-.01 if i < 2 else .03), .42), (x, y, .14)); B[f'hof{i}'] = (f'shi{i}', (x, y, .14), (x, y-.04, .0))
    for n, sg in (('L', 1), ('R', -1)): B['ear' + n] = ('head', HC + V(sg*.085, .03, .17), HC + V(sg*.13, .04, .17+ear))
    s.bones = B; s.nleg = 4; a = np.linspace(0, 2*PI, 28, endpoint=False); Y = [(-.52, .10, .86), (-.49, .19, .87), (-.40, .245, .86), (-.24, .26, .83), (-.04, .245, .80), (.16, .245, .81), (.34, .265, .84), (.46, .235, .86), (.54, .15, .87), (.57, .06, .87)]
    def wb(v):
        w = {'body': np.ones(len(v))}
        for i in range(4): h = np.array(B[f'leg{i}'][1]); q = np.exp(-(np.linalg.norm((v-h)*V(1, 1, .8), axis=1)/.17)**2)*.55; w[f'leg{i}'] = q; w['body'] = w['body']-q
        w['body'] = np.maximum(w['body'], .1); return w
    A.loft([np.stack([np.cos(a)*r*.92, np.full(28, y), z+np.sin(a)*r*1.02], 1) for y, r, z in Y], c, wfun=wb)
    wn = chain_w(['body', 'neck', 'neck2', 'head'], [V(0, -.10, .85), NB, (NB+NT)/2, NT, HC], .07); A.tube([V(0, -.24, .84), V(0, -.40, 1.0), V(0, -.52, 1.20), V(0, -.60, 1.40), HC], lambda t: (.225-.115*min(t*1.25, 1)**.8), c, seg=22, n=20, wfun=wn, up=(0, 1, 0))
    for i in range(4):
        h, kn, an = (np.array(B[f'{q}{i}'][1]) for q in ('leg', 'shi', 'hof')); W = chain_w([f'leg{i}', f'shi{i}', f'hof{i}'], [h, kn, an, an*V(1, 1, 0)], .05); top = .135 if i < 2 else .165; A.tube([h+V(0, 0, .05), (h+kn)/2, kn, (kn+an)/2, an+V(0, 0, .02), an-V(0, 0, .03)], lambda t: legr*(1.0+(top/legr-1)*(1-t)**2.2*1.0+.12*math.exp(-((t-.55)/.10)**2)+.28*max(t-.8, 0)/.2), c, seg=18, n=22, wfun=W, up=(0, 1, 0)); q = an*V(1, 1, 0); P = s.P('mong'); P.lathe([(.095, .0), (.105, .008), (.100, .04), (.083, .125), (.06, .135)], g('wood', hoof), f'hof{i}', c=q-V(0, .012, 0), seg=24)
    F = Face(a=.150, b=.150, c=.185, n=2.5, jaw=.86, top=.92, eye=(.068, .055), er=(.060, .072), iris=.022, nose=(.01, .01, .0), mz=-.10, lid0=.08, C=HC); s.F = F; th = np.linspace(0, 2*PI, 36, endpoint=False); H = Part('dau'); H.ball(HC, (.150, .152, .188), c, 'head', seg=28, e=2.4); s.parts['dau'] = H; s.sub['dau'] = 1
    # mõm
    dm = norm(V(0, -.80, -.60)); up = norm(np.cross(dm, V(-1, 0, 0))); X = V(1, 0, 0); L = .27 * muzl; st = HC + V(0, -.03, -.085)
    def sec(t, w, h0, h1, lo): 
        cc = st + dm*L*t; z = np.sin(th); return cc + np.cos(th)[:, None]*X*w + np.where(z > 0, z*h0, z*h1)[:, None]*up
    H.loft([sec(t, w, u, d, 0) for t, w, u, d in ((-.15, .115, .10, .075), (.15, .115, .10, .050), (.45, .100, .088, .030), (.72, .106, .088, .022), (.92, .108, .080, .020), (1.05, .088, .060, .016), (1.10, .05, .035, .010))], mz, 'head')
    H.loft([sec(t, w, u, d, 0) - up*.028 for t, w, u, d in ((-.10, .09, .02, .075), (.2, .092, .018, .070), (.55, .082, .016, .058), (.85, .086, .014, .055), (.98, .07, .010, .042), (1.02, .04, .006, .02))], mz, 'jaw'); dk = g('plain', '#5a1a16'); H.loft([sec(t, w, u, d, 0) - up*.018 for t, w, u, d in ((0, .080, .006, .008), (.5, .076, .006, .008), (.92, .074, .006, .008))], dk, 'jaw'); H.ball(st + dm*L*.62 - up*.018, (.045, .09, .014), g('gloss', '#c9524a', r=.35), 'jaw', R=np.stack([X, -dm, up], 1), seg=14); tw = g('gloss', '#f2ecdc', r=.3)
    for i in range(6): x = (i-2.5)*.024; H.box(st + dm*(L*(.97-.045*abs(i-2.5)**1.3*.5)) - up*.018 + X*x, (.022, .016, .034), tw, 'head', R=np.stack([X, -dm, up], 1), b=.006); H.box(st + dm*(L*(.90-.045*abs(i-2.5)**1.3*.5)) - up*.026 + X*x*.92, (.020, .016, .026), tw, 'jaw', R=np.stack([X, -dm, up], 1), b=.006)
    for sg in (-1, 1): H.ball(st + dm*L*1.035 + X*sg*.046 + up*.028, (.017, .012, .021), g('plain', '#4a2a26'), 'head', R=np.stack([X, -dm, up], 1), seg=10)
    for n, sg in (('L', 1), ('R', -1)):
        b0, b1 = np.array(B['ear'+n][1]), np.array(B['ear'+n][2]); d = norm(b1-b0); fr = norm(V(sg*.35, -1, .1)); fr = norm(fr-d*(fr@d)); sd = np.cross(d, fr); ln = np.linalg.norm(b1-b0); wd = .045 if ear < .25 else .07; G = lambda k, o: [[b0 + d*ln*t + sd*u*wd*k*(math.sin(min(t*1.9+.35, PI-.25))) + fr*(-.028*(1-u*u)*k+o) for u in np.linspace(-1, 1, 7)] for t in np.linspace(-.05, 1, 9)]; H.sheet(G(1, 0), c, 'ear'+n, th=.016); H.sheet(G(.70, .010), g('plain', '#d98a78'), 'ear'+n, th=.004)
    # bờm
    T = s.P('toc'); s.sub['toc'] = 1; rng = np.random.default_rng(3); path = bez([HC+V(0, .06, .19), HC+V(0, .16, .06), V(0, -.42, 1.33), V(0, -.27, 1.17), V(0, -.13, 1.05)], 15)
    if tail == 'long':
        for i, p in enumerate(path):
            w = 'head' if i < 4 else ('neck2' if i < 9 else 'neck')
            for sg in (-1, 1): o = V(sg*.04, .03, .0); L2 = rng.uniform(.17, .25); HR.clump(T, [p+o*.3, p+o+V(0, .07, .05), p+V(sg*.09, .15, .02), p+V(sg*.11, .17+rng.normal(0, .02), -L2*.8)], .058, .040, m, norm(V(sg, .5, .5)), w, seed=i*2+sg, n=10)
        for i, x in enumerate((-.07, -.02, .03, .08)): HR.clump(T, [HC+V(x*.4, .06, .19), HC+V(x*.8, -.05, .245), HC+V(x*1.6+.03, -.15, .22), HC+V(x*2.0+.05, -.20, .15)], .055, .035, m, V(0, -.5, 1), 'head', seed=i, n=10)
    else:
        for i, p in enumerate(path):
            for sg in (-1, 1): HR.clump(T, [p, p+V(sg*.03, .035, .05), p+V(sg*.05, .06, .085)], .035, .028, m, V(sg, .5, .5), 'head' if i < 4 else ('neck2' if i < 9 else 'neck'), seed=i, n=7)
    tp = [V(0, .54, .92), V(0, .68, .92), V(0, .78, .72), V(0, .80, .46)]; s.chains['duoi'] = ('body', tp); W = s.chainw('duoi', tp)
    if tail == 'long':
        for i in range(15): an = i*2.4; r = .075*math.sqrt((i+.5)/15); o = V(math.cos(an)*r, 0, math.sin(an)*r); HR.clump(T, [tp[0]+o*.3, tp[1]+o+V(0, 0, .03), tp[2]+o*1.7, tp[3]+o*1.6+V(0, rng.normal(0, .04), -.12*rng.uniform(0, 1))], .062, .045, m, norm(o+V(0, .3, .2)), seed=i, wfun=W, n=13)
    else: T.tube(tp, .018, c, wfun=W, n=18); [HR.clump(T, [tp[3], tp[3]+V(.03*math.cos(q), .03*math.sin(q), -.06), tp[3]+V(.01*math.cos(q), .01*math.sin(q), -.16)], .035, .03, m, V(math.cos(q), math.sin(q), 0), 'duoi2', seed=int(q*3), n=7) for q in np.linspace(0, 5, 5)]
    s.back = lambda x, y, off=0.: V(x*(.24+off), y, .82 + math.sqrt(max(1-x*x*.92, .02))*(.262+off)); return HC, st, dm, up, L
def tack(s, HC, st, dm, up, L, lea, cloth, metal, tas, plate=None, chest=True):
    """yên, cương, giáp ngực"""
    A = s.P('yen'); X = V(1, 0, 0); th = np.linspace(-1.75, 1.75, 21); bk = lambda a, y, o: V(math.sin(a)*(.252+o), y, .815+math.cos(a)*(.275+o)); A.sheet([[bk(a, y, .012) for a in th] for y in np.linspace(-.10, .32, 9)][::-1], cloth, 'body', th=.016)
    for y in (-.10, .32): A.tube([bk(a, y, .020) for a in th], .012, metal, 'body', n=36)
    for sg in (-1, 1): A.tube([bk(sg*1.75, y, .020) for y in (-.10, .11, .32)], .012, metal, 'body'); swirl(A, bk(sg*1.25, .12, .026), .085, metal, w='body', R=eul(-(PI/2-1.25)*0, 0, sg*PI/2) , r=.0085); [s.tassel(A, bk(sg*1.72, y, .03)-V(0, 0, .02), tas, gold_(), .09, 'body', r=.017) for y in (-.06, .11, .28)]
    A.sheet([[V(x*.15*(1-.15*abs(y-.10)/.2), y, 1.10+.055*(abs(y-.10)/.18)**2.2-.10*abs(x)**2.2) for x in np.linspace(-1, 1, 11)] for y in np.linspace(-.07, .27, 9)][::-1], lea, 'body', th=.040); A.tube([V(x, .27-.02*abs(x)*5, 1.165-.10*(abs(x)/.15)**2.2) for x in np.linspace(-.13, .13, 9)], .018, metal, 'body')
    A.torus(V(0, -.02, .82), .262, .020, lea, 'body', R=eul(PI/2, 0, 0), sc=(.95, 1.02), seg=40)
    if chest:
        P = [V(math.sin(a)*.245, -.36-math.cos(a)*.165, .90-.07*math.cos(a)) for a in np.linspace(-2.1, 2.1, 25)]
        A.tube(P, .040, lea, 'body', flat=.30, up=(0, 0, 1), n=50); A.ball(V(0, -.545, .83), (.058, .026, .064), metal, 'body'); swirl(A, V(0, -.575, .83), .04, metal, w='body', r=.007); [s.tassel(A, V(math.sin(a)*.262, -.36-math.cos(a)*.18, .83), tas, gold_(), .11, 'body', r=.020) for a in (-1.0, -.5, .5, 1.0)]
    if plate:
        for r in range(3):
            for i in range(9): a = -1.3+2.6*(i+.5*(r % 2))/8.5; p = V(math.sin(a)*(.262+.008*r), -.35-math.cos(a)*(.185+.004*r), .985-.075*r); A.box(p, (.080, .018, .088), plate, 'body', R=eul(-.12, 0, a), b=.007)
    for t, q in ((.56, .012), (.02, .030)): c_ = st+dm*L*t; A.tube([c_+math.cos(a)*X*(.112+q*.5)+math.sin(a)*up*(.098 if math.sin(a) > 0 else .055) for a in np.linspace(-.3, PI+.3, 15)], .014, lea, 'head', flat=.5, up=dm, n=26)
    for sg in (-1, 1): p0, p1 = st+dm*L*.56+X*sg*.120, HC+V(sg*.150, .02, .02); A.tube([p0, (p0+p1)/2+X*sg*.012, p1, HC+V(sg*.12, .03, .15)], .013, lea, 'head', flat=.5, up=X, n=18); [A.ball(p, (.012, .026, .026), metal, 'head', seg=10) for p in (p0, p1)]
    A.tube([HC+V(x, -.10+.9*x*x, .165) for x in np.linspace(-.13, .13, 9)], .014, lea, 'head', flat=.5, n=16); A.ball(HC+V(0, -.128, .160), (.040, .016, .045), metal, 'head')
    rp = [st+dm*L*.56+V(.125, 0, 0), V(.17, -.50, 1.22), V(.10, -.20, 1.16), V(0, -.06, 1.15), V(-.10, -.20, 1.16), V(-.17, -.50, 1.22), st+dm*L*.56-V(.125, 0, 0)]; A.tube(rp, .010, lea, wfun=chain_w(['body', 'neck', 'neck2', 'head'], [V(0, 0, 1.1), V(0, -.25, 1.15), V(0, -.42, 1.2), V(0, -.52, 1.25), HC], .05), n=60, flat=.6)
    for i in range(4): q = np.array(s.bones[f'hof{i}'][1])*V(1, 1, 0); A.lathe([(.088, .128), (.100, .130), (.103, .15), (.100, .172), (.086, .176)], metal, f'hof{i}', c=q-V(0, .006, 0), cap=(0, 0))
def gold_(): return g('metal', '#b98a3c')
QB = dict(th=.022, ln=.085, z=.030, tilt=.06)
@nv('NV48', 'Bạch Phong', cao=1.12, dau=1.32)
def nv48(s): d = quad(s, '#efe6da', '#2a2422', muz='#f0d8cc'); eyeset(s, s.F, br=QB, lid='#efe6da'); tack(s, *d, g('leather', '#2a2320'), g('cloth', '#123f45'), g('metal', '#a3a09a'), g('cloth', '#1c6068'))
@nv('NV49', 'Xích Vân', cao=1.12, dau=1.32)
def nv49(s): d = quad(s, '#8f3f1e', '#241614', muz='#7a3a2a'); eyeset(s, s.F, iris='#6a3014', br=QB, lid='#8f3f1e'); tack(s, *d, g('leather', '#4a2c20'), g('cloth', '#6b1f1a'), g('metal', '#a8874e'), g('cloth', '#b0261e'), plate=g('metal', '#a8874e'))
@nv('NV50', 'Lừa Cà Rốt', cao=1.0, dau=1.32, H=.86)
def nv50(s):
    d = quad(s, '#a89a88', '#2b2523', muz='#e0c4b4', ear=.34, legr=.078, muzl=.92, tail='tuft'); eyeset(s, s.F, br=dict(th=.022, ln=.085, z=.030, tilt=-.03), lid='#a89a88'); A = s.P('yen'); HC = d[0]; lea = g('leather', '#6b4a30'); tack_ = g('cloth', '#5e6b3a'); bk = lambda a, y, o: V(math.sin(a)*(.252+o), y, .815+math.cos(a)*(.275+o)); A.sheet([[bk(a, y, .012) for a in np.linspace(-1.6, 1.6, 19)] for y in np.linspace(-.12, .22, 7)][::-1], tack_, 'body', th=.016); A.sheet([[V(x*.14, y, 1.10+.06*(abs(y-.05)/.15)**2.2-.10*abs(x)**2.2) for x in np.linspace(-1, 1, 9)] for y in np.linspace(-.09, .19, 7)][::-1], lea, 'body', th=.045); A.torus(V(0, -.02, .82), .262, .018, lea, 'body', R=eul(PI/2, 0, 0), sc=(.95, 1.02), seg=40); A.tube([V(math.sin(a)*.245, -.36-math.cos(a)*.165, .92-.09*math.cos(a)) for a in np.linspace(-2.1, 2.1, 25)], .034, lea, 'body', flat=.32, n=46); A.lathe([(.055, -.05), (.050, -.04), (.036, .0), (.028, .025), (.01, .034)], gold_(), 'body', c=(0, -.56, .76)); A.ball((0, -.56, .705), .016, gold_(), 'body'); bag = g('cloth', '#b09a78')
    for sg in (-1, 1):
        c = V(sg*.36, .24, .82); A.lathe([(.01, -.20), (.10, -.19), (.150, -.10), (.150, .04), (.125, .13), (.135, .15), (.12, .155), (.10, .10), (.01, .09)], bag, 'body', c=c, R=np.diag([.82, 1.1, 1]), seg=26); [A.cyl(c+V(sg*.118, y, -.14), c+V(sg*.112, y, .10), .010, lea, 'body') for y in (-.07, .07)]
        for i in range(9): q = c+V((i % 3-1)*.055, (i//3-1)*.075, .13+.02*math.sin(i*3)); R = eul(.4*math.sin(i*2), .4*math.cos(i*3), 0); A.lathe([(.004, -.13), (.018, -.06), (.030, .02), (.026, .042), (.01, .05)], g('food', '#e0701c'), 'body', c=q, R=R, seg=12); [A.tube([q+R@V(0, 0, .045), q+R@V(.02*math.cos(b), .02*math.sin(b), .085), q+R@V(.035*math.cos(b), .035*math.sin(b), .10)], .009, g('leaf', '#4f8a2c'), 'body', seg=5) for b in (0, 1.6, 3.1, 4.7)]
@nv('NV47', 'Gà Hạt Tiêu', cao=.36, H=1.0)
def nv47(s):
    """gà con cao ~0,30 m"""
    y = g('fur', '#f7b21a'); o = g('gloss', '#d9691c', r=.4); C = V(0, 0, .185); s.bones = {'body': (None, (0, 0, .09), (0, 0, .28)), 'wingL': ('body', (.105, 0, .20), (.20, 0, .21)), 'wingR': ('body', (-.105, 0, .20), (-.20, 0, .21)), 'jaw': ('body', (0, -.085, .195), (0, -.15, .18))}; s.nleg = 2
    for i, sg in enumerate((1, -1)): s.bones.update({f'leg{i}': ('body', (sg*.045, 0, .085), (sg*.047, .012, .052)), f'shi{i}': (f'leg{i}', (sg*.047, .012, .052), (sg*.050, 0, .018)), f'hof{i}': (f'shi{i}', (sg*.050, 0, .018), (sg*.050, -.04, .0))})
    A = s.P('than'); s.sub['than'] = 1; A.ball(C, (.115, .105, .125), y, 'body', seg=26, e=2.2); rng = np.random.default_rng(1)
    for i in range(150):
        z = 1-2*(i+.5)/150; a = i*2.39996; d = V(math.sqrt(1-z*z)*math.cos(a), math.sqrt(1-z*z)*math.sin(a), z)
        if d[1] < -.55 and abs(d[0]) < .75 and -.28 < z < .75: continue
        p = C+d*V(.112, .102, .121); HR.clump(A, [p, p+d*.010+V(0, 0, -.008), p+d*.012+V(0, 0, -.030)], .017, .008, y, d, 'body', seed=i, n=6)
    [HR.clump(A, [C+V(0, .01, .12), C+V(.012*k, .01, .155), C+V(.035*k, .02+.008*abs(k), .175)], .016, .012, y, V(0, -1, .2), 'body', seed=k+5, n=7) for k in (-2, -1, 0, 1, 2)]
    for n, sg in (('wingL', 1), ('wingR', -1)):
        for i in range(5): b = -.7+.40*i; p = V(sg*.10, .0, .20); d = V(sg*math.cos(b), .05, math.sin(b)); L = .105-.012*abs(i-2.4); HR.clump(A, [p, p+d*L*.5, p+d*L], .026, .014, y, V(0, -1, 0), n, seed=i, n=8, root=.8, sharp=3)
    F = Face(a=.115, b=.105, c=.125, n=2.2, jaw=.98, top=.98, eye=(.040, .035), er=(.033, .033), iris=.013, nose=(.01, .01, 0), mz=-.02, lid0=.1, C=C); F.dome = (lambda x, z, cx, F=F: .008*np.sqrt(np.maximum(1-((x-cx)/F.er[0])**2-((z-F.eye[1])/F.er[1])**2, 0))); eyeset(s, F, br=dict(th=.014, ln=.050, z=.016, tilt=.05), lid='#f7b21a', brow='#3a2214'); B = s.P('mo'); s.sub['mo'] = 1; B.lathe([(.024, 0), (.019, .016), (.008, .030), (.001, .034)], o, 'body', c=C+V(0, -.100, .008), R=eul(PI/2+.10, 0, 0) @ np.diag([1, .62, 1]), seg=14); B.lathe([(.019, 0), (.014, .012), (.004, .022)], o, 'jaw', c=C+V(0, -.098, -.008), R=eul(PI/2+.30, 0, 0) @ np.diag([1, .5, 1]), seg=14)
    for i, sg in enumerate((1, -1)): h, k, an = (np.array(s.bones[f'{q}{i}'][1]) for q in ('leg', 'shi', 'hof')); A.tube([h+V(0, 0, .02), k, an], .0085, o, wfun=chain_w([f'leg{i}', f'shi{i}'], [h, k, an], .01), seg=8, n=10); [A.tube([an, an+V(.03*math.sin(b), -.03*math.cos(b), -.006), an+V(.052*math.sin(b), -.052*math.cos(b), -.011)], lambda t: .0085-.003*t, o, f'hof{i}', seg=7, n=8) for b in (-.55, 0, .55, PI)]
def make(code, coll=None): return (Beast if code in ('NV47', 'NV48', 'NV49', 'NV50') else Char)(code, coll)
