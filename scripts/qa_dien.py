"""Ảnh kiểm chuyển động, biểu cảm, khẩu hình, máy quay, kỹ xảo. python scripts/qa_dien.py --loai chuyendong|bieucam|camera|kyxao --ra out"""
import sys, os, argparse, math, traceback
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import numpy as np, bpy
from kq import stage as S, env as E, moves as MV, expr as EX, cam as CM, vfx as FX, cast
from kq.beast import make
from kq.geo import V
p = argparse.ArgumentParser(); p.add_argument('--loai', required=True); p.add_argument('--ra', default='out'); p.add_argument('--ds', default=''); a = p.parse_args(); os.makedirs(a.ra, exist_ok=True); D = [x for x in a.ds.split(',') if x]; sh = lambda n, w, h, s=6: S.shot(os.path.abspath(f'{a.ra}/{n}.png'), w, h, s)
if a.loai == 'chuyendong':
    S.new(); S.studio(); S.cam(60); c = make('NV01'); [setattr(o, 'hide_render', True) for o in c.objs if 'banh' in o.name]
    for k, m in sorted(MV.LIB.items()):
        if D and k not in D: continue
        sp = k in ('CD014', 'CD018') or (m['loai'] == 'vo_thuat' and k in ('VT005', 'VT006', 'VT007', 'VT008', 'VT009', 'VT012', 'VT017')); [setattr(o, 'hide_render', not sp) for o in c.objs if 'cam_R' in o.name]; c.rig.reset()
        n = 5; T = m['dai']; ts = [T*i/(n if m['lap'] else n-1) for i in range(n)]; t = 0.; j = 0
        for q in range(int(T*30)+2):
            t = q/30; x = dict(m['fn'](t)); x['yaw'] = .55; c.pose(x)
            while j < n and t >= ts[j]-1e-3: S.look((0, -5.6, 1.25), (0, 0, .80)); sh(f'{k}_{j}', 128, 160, 4); j += 1
elif a.loai == 'bieucam':
    S.new(); S.studio(); S.cam(85); c = make('NV01'); c.rig.reset(); [c.pose(dict(yaw=.18)) for _ in range(9)]; z = c.world('head', (0, 0, .26))
    for k, (n, f) in sorted(EX.EX.items()): c.face(f); S.look((0, -3.1, z[2]+.02), (0, 0, z[2]-.01)); sh(k, 170, 170, 8)
    from kq.face import VIS
    for i, k in enumerate(VIS): c.face({k: 1.} if VIS[k] else {}); S.look((0, -2.2, z[2]-.05), (0, 0, z[2]-.09)); sh(f'KH{i+1:03d}', 150, 130, 8)
elif a.loai == 'camera':
    S.new(); S.cam(40); E.load('BC02'); c = make('NV01'); h = make('NV02'); 
    for k, (n, g, f) in sorted(CM.L.items()):
        for j, u in enumerate((.05, .95)):
            c.pose({**MV.LIB['CD022']['fn'](1.), 'root': (0, -3, 0)}, sim=False); h.pose({**MV.LIB['CD021']['fn'](1.), 'root': (1.7, -1.6, 0), 'yaw': -.6}, sim=False); l, t, ln, r = f(u, V(0, -3, 0), 0., 1.); S.look(l, t, r, ln); sh(f'{k}_{j}', 160, 100, 5)
else:
    S.new(); S.studio('#6b6258'); S.cam(45); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .35
    for k, (n, g, du, f) in sorted(FX.L.items()):
        x = f(at=(0, 0, 1.0 if g in ('khoi', 'lua', 'hai', 'kiem') and k not in ('KX002', 'KX005', 'KX006') else 0.)); L = x.a if isinstance(x, FX.Multi) else (x,)
        for j, u in enumerate((.3, .7)): x.up(du*u if du > .3 else .1+.05*j); S.look((0, -4.6, 1.9), (0, -.4, .75)); sh(f'{k}_{j}', 180, 150, 8)
        [bpy.data.objects.remove(o) for q in L for o in q.O]
