"""Dựng phim từ kịch bản JSON: bối cảnh → nhân vật → thoại → chuyển động → máy quay → ánh sáng → kỹ xảo → khung hình."""
import bpy, json, math, os
import numpy as np
from . import stage as S, env as E, moves as MV, expr as EX, cam as CM, vfx as FX
from .geo import V, eul, norm
from . import cast, env2, env3, env4
from .beast import make
SR = 48000
def envl(wav, fps=100):
    from scipy.io import wavfile
    sr, x = wavfile.read(wav); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x; n = sr//fps; k = len(x)//n; e = np.sqrt((x[:k*n].reshape(k, n)**2).mean(1)); return np.convolve(e, np.ones(5)/5, 'same'), fps
class Actor:
    def __init__(s, d, voices, words=None):
        s.d = d; s.c = make(d['ma']); s.key = d.get('ten', d['ma']); s.seed = sum(map(ord, s.key)); s.pos = np.array(list(d['o'])+[0]*(3-len(d['o'])), float); s.yaw = d.get('huong', 0.); s.tr = d['dien']; s.lib = MV.LIB if s.c.human else MV.QL; s.say = []; s.ride = d.get('cuoi')
        for l in d.get('thoai', []): e, f = envl(voices[l['id']]); s.say.append((l['t'], len(e)/f, EX.lips(l['loi'], e, f, 0, None)))
        s.last = None; s.t = 0.
    def seg(s, t):
        i = max(j for j, q in enumerate(s.tr) if q[0] <= t+1e-6); return i, s.tr[i]
    def step(s, t, dt, horse=None):
        i, q = s.seg(t); m = s.lib[q[1]]; o = q[2] if len(q) > 2 else {}; tm = (t-q[0])*o.get('toc', 1.)+o.get('lech', 0.); c = m['fn'](tm)
        if i and t-q[0] < .28: p = s.tr[i-1]; po = p[2] if len(p) > 2 else {}; c = MV.mix(s.lib[p[1]]['fn']((t-p[0])*po.get('toc', 1.)+po.get('lech', 0.)), c, MV.ez(0, .28, t-q[0]))
        if 'huong' in o: pv = s.tr[i-1][2].get('huong', s.d.get('huong', 0.)) if i and len(s.tr[i-1]) > 2 else s.d.get('huong', 0.); s.yaw = pv+(o['huong']-pv)*MV.ez(0, .45, t-q[0])
        v = m['v']*o.get('toc', 1.)*s.c.H; ng = m.get('ngang', 0.); s.pos = s.pos+eul(0, 0, s.yaw)@V(-ng, -(1-abs(ng)), 0)*v*dt; z = 0.
        for a, b in s.d.get('do_cao', []): pass
        if 'cao' in s.d: hs = s.d['cao']; s.pos[2] = float(np.interp(s.pos[1], [h[0] for h in hs], [h[1] for h in hs]))
        c = dict(c); c.update({k: v for k, v in o.items() if k not in ('toc', 'lech', 'huong')})
        look = [l for l in s.d.get('nhin', []) if l[0] <= t]
        if look and s.c.human: hy, hp = look[-1][1:3]; k = MV.ez(0, .3, t-look[-1][0]); h = np.asarray(c.get('head', (0, 0, 0)), float); c['head'] = tuple(h*(1-.6*k)+V(hp, 0, hy)*k)
        L = next(((a, d, f) for a, d, f in s.say if a-.05 <= t <= a+d+.1), None); lip = (lambda q_: L[2](q_-L[0])) if L else None
        if L and s.c.human: b = math.sin((t-L[0])*7.3)*.5+math.sin((t-L[0])*11.9)*.3; h = np.asarray(c.get('head', (0, 0, 0)), float); c['head'] = tuple(h+V(.05*b, .02*b, .03*math.sin((t-L[0])*3.1)))
        if not s.c.human and L: c['jaw'] = (.55*sum(L[2](t-L[0]).values()), 0, 0)
        if horse is not None: hs = horse; W = hs.c.W['body']; s.yaw = hs.yaw; s.pos = hs.pos+eul(0, 0, hs.yaw)@(W[1]*hs.c.H+W[0]@V(0, .08, .34)*hs.c.H)-V(0, 0, s.c.rig.J['hips'][2]*s.c.H)+V(0, 0, .02)
        c['root'] = tuple(s.pos); c['yaw'] = s.yaw; c.setdefault('wind', tuple(eul(0, 0, -s.yaw)@V(.5+.4*math.sin(t*1.3), .5*math.sin(t*.9), 0))); s.c.pose(c, dt)
        x = [f for f in s.d.get('mat', [[0, 'BC01']]) if f[0] <= t]; fx, f0 = x[-1], (x[-2] if len(x) > 1 else x[-1]); k = MV.ez(0, .18, t-fx[0]); ex = [(f0[1], 1-k), (fx[1], k)] if fx is not f0 else [(fx[1], 1.)]; extra = {}
        if c.get('_nhai'): extra = {'m_nhai_t': .7*c['_nhai']*max(0, math.sin(t*9)), 'm_nhai_p': .7*c['_nhai']*max(0, -math.sin(t*9))} if not L else {}
        if c.get('_can'): extra['v_a'] = .8*c['_can']
        if s.c.human: s.c.face(EX.face(ex, t, lip, s.seed, extra))
        else: s.c.face({k2: v for k2, v in EX.face(ex, t, None, s.seed).items() if k2[:2] in ('l_', 'b_', 'g_')})
def run(js, out, voices, f0=0, f1=None, fps=15, w=540, h=960, spp=10, still=None):
    K = json.load(open(js)) if isinstance(js, str) else js; S.new(); S.cam(40); E.load(K['boi_canh'], K.get('troi')); off = V(*K.get('goc', [0, 0]), 0) if K.get('goc') else V(0, 0, 0); A = {a.get('ten', a['ma']): Actor(a, voices) for a in K['vai']}; X = []
    for x in K.get('ky_xao', []): p = x.get('theo'); X.append((x, FX.L[x['ma']][3](at=x.get('o', (0, 0, 0)), t0=x['t'], yaw=x.get('huong', 0.), **x.get('ts', {})))); [setattr(q, 'k', x.get('k', 1.)) for q in (X[-1][1].a if isinstance(X[-1][1], FX.Multi) else (X[-1][1],))]
    fill = S.light('AREA', (0, -5, 2), 100, '#fff1de', 1.1)
    lt = K.get('den', []); [S.light(l[0], l[1], l[2], l[3], l[4], l[5]) for l in lt]; sub = max(1, int(round(30/fps))); dt = 1/30; N = int(K['dai']*fps); f1 = N if f1 is None else min(f1, N); os.makedirs(out, exist_ok=True); sc = bpy.context.scene; log = []
    for fr in range(0, f1*sub):
        t = fr/30
        for a in A.values():
            if a.ride: continue
            a.step(t, dt)
        for a in A.values():
            if a.ride: a.step(t, dt, A[a.ride])
        if fr % sub: continue
        n = fr//sub
        if n < f0 or (still and n not in still) or os.path.exists(f'{out}/{n:05d}.png'): continue
        c = next(q for q in K['may'] if q['t'][0] <= t < q['t'][1]+1e-6); u = (t-c['t'][0])/(c['t'][1]-c['t'][0]); P = [A[k] for k in c['vai']]; hs = np.mean([a.c.kw.get('cao', 1.) if a.c.human else c.get('h', 1.) for a in P]); p = np.mean([a.pos if not a.ride else a.pos*V(1, 1, 0) for a in P], 0)+V(*c.get('lech', (0, 0, 0)))
        if c.get('co_dinh'): 
            c.setdefault('_p', p); p = c['_p']
        loc, tg, ln, ro = CM.L[c['ma']][2](min(max(u, 0), 1), np.asarray(p, float), c.get('huong', P[0].yaw), c.get('h', hs)*c.get('xa', 1.) if c.get('xa') else c.get('h', hs)); 
        if c.get('xa'): tg = np.asarray(p, float)+(tg-p)/c['xa']*1.0; 
        for r in K.get('rung', []):
            if r[0] <= t < r[0]+r[1]: loc = loc+CM.rung(t, r[2]*(1-(t-r[0])/r[1]))
        S.look(loc, tg, ro, c.get('lens', ln)); dd = np.linalg.norm(np.asarray(loc)-tg); fill.location = tuple(np.asarray(loc)+V(0, 0, .5)); fill.rotation_euler = sc.camera.rotation_euler; fill.data.energy = min(K.get('bu', 9.)*dd*dd, 520); [x.up(t if t < i.get('het', 1e9) else -1) for i, x in X if not i.get('theo')]
        for i, x in X:
            if i.get('theo'):
                a = A[i['theo'][0]]; at = a.c.world(i['theo'][1], i['theo'][2]); L = x.a if isinstance(x, FX.Multi) else (x,)
                for q in L: q.at = at
                x.up(t if t < i.get('het', 1e9) else -1)
        S.shot(os.path.abspath(f'{out}/{n:05d}.png'), w, h, spp)
    return N
