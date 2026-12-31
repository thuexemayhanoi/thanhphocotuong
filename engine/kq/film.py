"""Dựng phim từ kịch bản JSON: bối cảnh → nhân vật → thoại → chuyển động → máy quay → ánh sáng → kỹ xảo → khung hình."""
import bpy, json, math, os
import numpy as np
from . import stage as S, env as E, moves as MV, expr as EX, cam as CM, vfx as FX
from .geo import V, eul, norm
from . import cast, env2, env3, env4, mat as M_
from .beast import make
SR = 48000
def envl(wav, fps=100):
    from scipy.io import wavfile
    sr, x = wavfile.read(wav); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x; n = sr//fps; k = len(x)//n; e = np.sqrt((x[:k*n].reshape(k, n)**2).mean(1)); return np.convolve(e, np.ones(5)/5, 'same'), fps
class Actor:
    def __init__(s, d, voices, words=None):
        s.d = d; M_.NHUOM = d.get('mau'); s.c = make(d['ma']); M_.NHUOM = None; s.key = d.get('ten', d['ma']); s.seed = sum(map(ord, s.key)); s.pos = np.array(list(d['o'])+[0]*(3-len(d['o'])), float); s.yaw = d.get('huong', 0.); s.tr = d['dien']; s.lib = MV.LIB if s.c.human else MV.QL; s.say = []; s.ride = d.get('cuoi')
        for l in [l for l in d.get('thoai', []) if l['id'] in voices or not os.environ.get('UOC')]: e, f = envl(voices[l['id']]); s.say.append((l['t'], len(e)/f, EX.lips(l['loi'], e, f, 0, None)))
        s.last = None; s.t = 0.; s.nhe_duoc = True
    def seg(s, t):
        i = max(j for j, q in enumerate(s.tr) if q[0] <= t+1e-6); return i, s.tr[i]
    def step(s, t, dt, horse=None, nhe=False):
        i, q = s.seg(t); m = s.lib[q[1]]; o = q[2] if len(q) > 2 else {}; tm = (t-q[0])*o.get('toc', 1.)+o.get('lech', 0.); c = m['fn'](tm)
        if i and t-q[0] < .28: p = s.tr[i-1]; po = p[2] if len(p) > 2 else {}; c = MV.mix(s.lib[p[1]]['fn']((t-p[0])*po.get('toc', 1.)+po.get('lech', 0.)), c, MV.ez(0, .28, t-q[0]))
        if 'huong' in o: pv = s.tr[i-1][2].get('huong', s.d.get('huong', 0.)) if i and len(s.tr[i-1]) > 2 else s.d.get('huong', 0.); s.yaw = pv+(o['huong']-pv)*MV.ez(0, .45, t-q[0])
        v = m['v']*o.get('toc', 1.)*s.d.get('buoc', 1.)*s.c.H; ng = m.get('ngang', 0.); s.pos = s.pos+eul(0, 0, s.yaw)@V(-ng, -(1-abs(ng)), 0)*v*dt; z = 0.
        for a, b in s.d.get('do_cao', []): pass
        if 'cao' in s.d: hs = s.d['cao']; s.pos[2] = float(np.interp(s.pos[1], [h[0] for h in hs], [h[1] for h in hs]))
        c = dict(c); c.update({k: v for k, v in o.items() if k not in ('toc', 'lech', 'huong')})
        look = [l for l in s.d.get('nhin', []) if l[0] <= t]
        if look and s.c.human: hy, hp = look[-1][1:3]; k = MV.ez(0, .3, t-look[-1][0]); h = np.asarray(c.get('head', (0, 0, 0)), float); c['head'] = tuple(h*(1-.6*k)+V(hp, 0, hy)*k)
        L = next(((a, d, f) for a, d, f in s.say if a-.05 <= t <= a+d+.1), None); lip = (lambda q_: L[2](q_-L[0])) if L else None
        if L and s.c.human: b = math.sin((t-L[0])*7.3)*.5+math.sin((t-L[0])*11.9)*.3; h = np.asarray(c.get('head', (0, 0, 0)), float); c['head'] = tuple(h+V(.05*b, .02*b, .03*math.sin((t-L[0])*3.1)))
        if not s.c.human and L: c['jaw'] = (.55*sum(L[2](t-L[0]).values()), 0, 0)
        if nhe and s.nhe_duoc: s.pos_nhe = True; return
        if horse is not None: hs = horse; W = hs.c.W['body']; s.yaw = hs.yaw; s.pos = hs.pos+eul(0, 0, hs.yaw)@(W[1]*hs.c.H+W[0]@V(0, .08, .34)*hs.c.H)-V(0, 0, s.c.rig.J['hips'][2]*s.c.H)+V(0, 0, .02)
        c['root'] = tuple(s.pos); c['yaw'] = s.yaw; c.setdefault('wind', tuple(eul(0, 0, -s.yaw)@V(.5+.4*math.sin(t*1.3), .5*math.sin(t*.9), 0))); s.c.pose(c, dt)
        x = [f for f in s.d.get('mat', [[0, 'BC01']]) if f[0] <= t]; fx, f0 = x[-1], (x[-2] if len(x) > 1 else x[-1]); k = MV.ez(0, .18, t-fx[0]); ex = [(f0[1], 1-k), (fx[1], k)] if fx is not f0 else [(fx[1], 1.)]; extra = {}
        if c.get('_nhai'): extra = {'m_nhai_t': .7*c['_nhai']*max(0, math.sin(t*9)), 'm_nhai_p': .7*c['_nhai']*max(0, -math.sin(t*9))} if not L else {}
        if c.get('_can'): extra['v_a'] = .8*c['_can']
        if s.c.human: s.c.face(EX.face(ex, t, lip, s.seed, extra))
        else: s.c.face({k2: v for k2, v in EX.face(ex, t, None, s.seed).items() if k2[:2] in ('l_', 'b_', 'g_')})
def tui(A):
    """túi bạc vải buộc dây"""
    from . import mat as M
    m = M.get('cloth', '#b8893e'); A.lathe([(.01, 0), (.15, .005), (.215, .06), (.225, .14), (.185, .22), (.10, .275), (.062, .30), (.075, .33), (.125, .385), (.105, .39), (.02, .345)], m, seg=28); A.torus((0, 0, .30), .068, .018, M.get('cloth', '#a3261d'), seg=20); A.ball((0, -.215, .13), (.055, .02, .055), M.get('gloss', '#f2c94c', r=.25), seg=14)
def nen_nha(bc):
    """phòng trong nhà chỉ có sàn hẹp: thêm sàn gỗ rộng để máy lùi xa không thấy khoảng trống"""
    from .geo import Part
    from .arch import wood
    if E.SETS[bc]['mood'] != 'trong_nha' and bc not in ('BC25', 'BC58', 'BC60', 'BC73', 'BC74'): return
    A = Part('san_rong'); [A.box((0, -20+1.0*i, -.24), (40, .985, .06), wood('#4a2a1a', 'X'), b=.006) for i in range(32)]; A.make()
def vat(ma, o, rz=0., k=1.):
    from . import arch as AR, arch2, arch3, arch4, arch5, props as PR
    return AR.inst(ma, tuple(o), rz, k, tui if ma == 'TUI' else (AR.LIB.get(ma) or PR.LIB[ma])[2])
def thoang(tg, loc, A):
    """máy không được xuyên tường: bắn tia từ điểm nhìn ra máy, gặp vật cảnh thì kéo máy lại trước vật đó"""
    from mathutils import Vector
    dg = bpy.context.evaluated_depsgraph_get(); o = Vector(tuple(map(float, tg))); d = Vector(tuple(map(float, loc)))-o; L = d.length; d.normalize(); ng = {q.name for a in A.values() for q in getattr(a.c, 'objs', [])}; di = .0
    for _ in range(12):
        ok, p, n, i, ob, m = bpy.context.scene.ray_cast(dg, o+d*(di+.02), d, distance=max(L+.25-di, .01))
        if not ok: return 1.
        di = (p-o).length
        if ob.name in ng or di < .55: continue
        return max(min((di-.22)/L, 1.), .30)
    return 1.
def do_nen():
    """dò mặt nền thật của bối cảnh: chân nhân vật và đạo cụ luôn đặt đúng trên nền, không lún, không bay"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); nho = {}
    def g(x, y):
        k = (round(float(x), 2), round(float(y), 2))
        if k not in nho:
            h = []
            for dx, dy in ((0, 0), (.14, 0), (-.14, 0), (0, .14), (0, -.14)):
                ok, q, *_ = bpy.context.scene.ray_cast(dg, (k[0]+dx, k[1]+dy, .75), (0, 0, -1))
                if ok: h.append(q[2])
            m = float(np.median(h)) if h else 0.; nho[k] = m if -.5 < m < .55 else 0.
        return nho[k]
    return g
def run(js, out, voices, f0=0, f1=None, fps=15, w=540, h=960, spp=10, still=None):
    K = json.load(open(js)) if isinstance(js, str) else js; S.new(); S.cam(40); E.load(K['boi_canh'], K.get('troi')); nen_nha(K['boi_canh']); K = json.loads(json.dumps(K)); g = do_nen()
    for a in K['vai']:
        if len(a['o']) < 3 and not a.get('cuoi'): a['o'] = [a['o'][0], a['o'][1], g(*a['o'][:2])]
    for v in K.get('vat', []):
        for q in ('o', 'den'):
            if v.get(q) is not None: v[q][2] += g(*v[q][:2])
        v['dat'] = g(*(v.get('den') or v['o'])[:2])
    for x in K.get('ky_xao', []):
        if not x.get('theo') and x.get('o'): x['o'] = [x['o'][0], x['o'][1], (x['o'][2] if len(x['o']) > 2 else 0.)+g(*x['o'][:2])]
    off = V(*K.get('goc', [0, 0]), 0) if K.get('goc') else V(0, 0, 0); A = {a.get('ten', a['ma']): Actor(a, voices) for a in K['vai']}; X = []
    for x in K.get('ky_xao', []): p = x.get('theo'); X.append((x, FX.L[x['ma']][3](at=x.get('o', (0, 0, 0)), t0=x['t'], yaw=x.get('huong', 0.), **x.get('ts', {})))); [setattr(q, 'k', x.get('k', 1.)) for q in (X[-1][1].a if isinstance(X[-1][1], FX.Multi) else (X[-1][1],))]
    fill = S.light('AREA', (0, -5, 2), 100, '#fff1de', 1.1)
    lt = K.get('den', []); [S.light(l[0], l[1], l[2], l[3], l[4], l[5]) for l in lt]; sub = max(1, int(round(30/fps))); dt = 1/30; N = int(round(K['dai']*fps)); f1 = N if f1 is None else min(f1, N); os.makedirs(out, exist_ok=True); sc = bpy.context.scene; log = []
    for a in A.values(): a.cao_dau = (a.c.rig.J['head'][2]*a.c.H if a.c.human else 0.)
    DO = [(v, vat(v['ma'], v['o'], v.get('rz', 0.), v.get('k', 1.))) for v in K.get('vat', [])]
    can = [n for n in range(f0, f1) if not (still and n not in still) and not os.path.exists(f'{out}/{n:05d}.png')]; dau = min(can)/fps-1.2 if can else 1e9; cuoi = max(can) if can else -1
    for fr in range(0, (cuoi+1)*sub):
        t = fr/30; nhe = t < dau or bool(still) and min(abs(n-t*fps) for n in still) > 1.2*fps  # chưa tới đoạn cần quay: chỉ cập nhật vị trí, bỏ giải xương
        for a in A.values():
            if a.ride: continue
            a.step(t, dt, None, nhe)
        for a in A.values():
            if a.ride and not nhe: a.step(t, dt, A[a.ride])
        if fr % sub: continue
        n = fr//sub
        if n < f0 or (still and n not in still) or os.path.exists(f'{out}/{n:05d}.png'): continue
        for v, ob in DO:
            on = v['t'] <= t < v.get('het', 1e9); ob.hide_render = not on
            if v.get('den') is not None:
                z = min(max((t-v['t'])/v['tg'], 0), 1); p0, p1 = V(*v['o']), V(*v['den']); roi = abs(p1[2]-p0[2]) > .25; e_ = z*z if roi else 1-(1-z)**1.6; ob.location = tuple(p0+(p1-p0)*e_)
                if not roi: ob.rotation_euler = (0, 0, 0); ob.rotation_euler = (math.radians(0), float(np.linalg.norm((p1-p0)[:2])*e_/max(p0[2], .05)), math.atan2(*(p1-p0)[:2][::-1])+0) if z < 1 else (math.pi/2*0+1.45, .1, .4); (z >= 1) and setattr(ob, 'location', (p1[0], p1[1], v['dat']+.03 if p1[2]-v['dat'] < .2 else p1[2]))
        c = next(q for q in K['may'] if q['t'][0] <= t < q['t'][1]+1e-6); u = (t-c['t'][0])/(c['t'][1]-c['t'][0]); P = [A[k] for k in c['vai']]; hs = np.mean([a.c.kw.get('cao', 1.) if a.c.human else c.get('h', 1.) for a in P]); p = np.mean([a.pos if not a.ride else a.pos*V(1, 1, 0) for a in P], 0)+V(*c.get('lech', (0, 0, 0)))
        if c.get('co_dinh'): 
            c.setdefault('_p', p); p = c['_p']
        loc, tg, ln, ro = CM.L[c['ma']][2](min(max(u, 0), 1), np.asarray(p, float), c.get('huong', P[0].yaw), c.get('h', hs)*c.get('xa', 1.) if c.get('xa') else c.get('h', hs)); 
        if c.get('xa'): tg = np.asarray(p, float)+(tg-p)/c['xa']*1.0; 
        if K.get('tranh', 1):
            tg = np.asarray(tg, float); loc = np.asarray(loc, float)
            if len(P) == 1 and P[0].c.human and not P[0].ride and CM.L[c['ma']][1] in ('can', 'trung', 'dolly', 'hai', 'goc_thap'):
                a = P[0]; dz = float(np.clip(a.c.world('head', (0, 0, 0))[2]-a.pos[2]-a.cao_dau, -1.0, .35)); c['_dz'] = dz if '_dz' not in c else c['_dz']+(dz-c['_dz'])*.18; dz = c['_dz']; dz = 0. if abs(dz) < .06 else dz; tg = tg+V(0, 0, dz*.9); loc = loc+V(0, 0, dz*.7); loc[2] = max(loc[2], a.pos[2]+.12)
            if '_goc' not in c: c['_goc'] = max(((min(thoang(tg, tg+eul(0, 0, g)@(loc-tg), A), .92)-abs(g)*.05, g) for g in (0, .25, -.25, .5, -.5, .8, -.8, 1.1, -1.1)))[1]
            loc = tg+eul(0, 0, c['_goc'])@(loc-tg); q = c.setdefault('_tr', {}); b = int(u*4)
            if b not in q: q[b] = thoang(tg, loc, A)
            loc = tg+(loc-tg)*min(q.values())
        for r in K.get('rung', []):
            if r[0] <= t < r[0]+r[1]: loc = loc+CM.rung(t, r[2]*(1-(t-r[0])/r[1]))
        S.look(loc, tg, ro, c.get('lens', ln)); dd = np.linalg.norm(np.asarray(loc)-tg); fill.location = tuple(np.asarray(loc)+V(0, 0, .5)); fill.rotation_euler = sc.camera.rotation_euler; fill.data.energy = min(K.get('bu', 9.)*dd*dd, 520); [x.up(t if t < i.get('het', 1e9) else -1) for i, x in X if not i.get('theo')]
        for i, x in X:
            if i.get('theo'):
                a = A[i['theo'][0]]; at = a.c.world(i['theo'][1] if i['theo'][1] in a.c.W else ('head' if 'head' in a.c.W else next(iter(a.c.W))), i['theo'][2]); L = x.a if isinstance(x, FX.Multi) else (x,)
                for q in L: q.at = at
                x.up(t if t < i.get('het', 1e9) else -1)
        S.shot(os.path.abspath(f'{out}/{n:05d}.png'), w, h, spp)
    return N
