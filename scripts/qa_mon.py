"""Ảnh kiểm từng món: đạo cụ, binh khí, kiến trúc. python scripts/qa_mon.py --ra out [--ds KT001,...]"""
import sys, os, argparse, traceback
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import numpy as np, bpy
from kq import stage as S, arch as AR, arch2, arch3, arch4, arch5, props as PR
p = argparse.ArgumentParser(); p.add_argument('--ds', default=''); p.add_argument('--ra', default='out'); p.add_argument('--spp', type=int, default=8); a = p.parse_args(); os.makedirs(a.ra, exist_ok=True)
S.new(); S.studio('#d8cdb8'); S.cam(50); L = {**{k: v[2] for k, v in PR.LIB.items()}, **{k: v[2] for k, v in AR.LIB.items()}}; pr = None
for k in [x for x in a.ds.split(',') if x] or sorted(L):
    if pr: bpy.data.objects.remove(pr)
    pr = None
    try: pr = AR.inst(k, (0, 0, 0), fn=L[k])
    except Exception: print(k, traceback.format_exc()[-400:]); continue
    v = np.array(pr.bound_box); c = (v.min(0)+v.max(0))/2; f = .9/(np.linalg.norm(v.max(0)-v.min(0))/2); pr.scale = (f,)*3; pr.location = (-c[0]*f, -c[1]*f, -v.min(0)[2]*f); S.look((1.7, -3.2, 1.7), (0, 0, (v.max(0)[2]-v.min(0)[2])*f*.48)); S.shot(os.path.abspath(f'{a.ra}/{k}.png'), 256, 224, a.spp)
