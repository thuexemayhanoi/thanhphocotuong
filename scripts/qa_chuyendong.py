"""Đo máy: trượt chân, chân chui đất, khớp giật cho mọi chuyển động; vẽ dải khung hình nếu --anh 1."""
import sys, os, json, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import numpy as np
from kq.rig import Rig, joints
from kq import moves as MV
from kq.geo import eul
p = argparse.ArgumentParser(); p.add_argument('--ra', default='out/chuyendong.json'); a = p.parse_args(); r = Rig(joints()); leg = r.J['hips'][2]; out = {}
for c, m in sorted(MV.LIB.items()):
    n = 60; T = m['dai']*(2 if m['lap'] else 1); dt = T/(n*2); pos = {'L': [], 'R': []}; jmp = 0; pv = None; nan = False
    for i in range(n*2+1):
        t = i*dt; W = r.solve(m['fn'](t), sim=False); root = np.array([0, 0, 0.]); d = m['v']*t; ng = m.get('ngang', 0); root = np.array([-d*ng, -d*(1-abs(ng)), 0]); 
        for s in 'LR':
            R, q = W[f'foot.{s}']; h = q+R@(np.array([0, .105, .0])-np.array([0, r.J['foot.L'][1], r.J['foot.L'][2]])); tt = q+R@(np.array([0, -.16, .0])-np.array([0, r.J['foot.L'][1], r.J['foot.L'][2]])); cp = h if h[2] < tt[2] else tt; pos[s].append((cp+root, cp[2], h[2] < tt[2]))
        v = np.concatenate([W[b][0].ravel() for b in ('chest', 'fore.L', 'fore.R', 'leg.L', 'leg.R', 'head')]); nan |= bool(np.isnan(v).any())
        if pv is not None: jmp = max(jmp, float(np.abs(v-pv).max())/dt)
        pv = v
    sl = 0; lo = 0
    for s in 'LR':
        P = np.array([q[0] for q in pos[s]]); z = np.array([q[1] for q in pos[s]]); lo = min(lo, float(z.min())); hh = np.array([q[2] for q in pos[s]]); k = (z[1:] < .010) & (z[:-1] < .010) & (hh[1:] == hh[:-1]); dd = np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1)/dt; 
        if m['loai'] == 'di' and k.any(): sl = max(sl, float(np.percentile(dd[k], 80))/max(abs(m['v']), .1))
    gay = jmp > (75 if m['loai'] == 'vo_thuat' else 55); out[c] = dict(ten=m['ten'], loai=m['loai'], dai=m['dai'], truot=round(sl, 3), chui_dat=round(-lo, 3), giat=round(jmp, 1), loi=nan, dat=bool(not nan and sl < .35 and -lo < .035 and not gay))
os.makedirs(os.path.dirname(a.ra), exist_ok=True); json.dump(out, open(a.ra, 'w'), ensure_ascii=False, indent=1); bad = {k: v for k, v in out.items() if not v['dat']}; print(len(out), 'chuyển động,', len(out)-len(bad), 'đạt đo máy'); [print(k, v) for k, v in bad.items()]
