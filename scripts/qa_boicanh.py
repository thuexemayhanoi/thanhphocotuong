"""Ảnh kiểm bối cảnh. python scripts/qa_boicanh.py --ds BC01 --ra out [--doc 1]"""
import sys, os, time, argparse, traceback
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from kq import stage as S, env as E, env2, env3, env4
p = argparse.ArgumentParser(); p.add_argument('--ds', default=''); p.add_argument('--ra', default='out'); p.add_argument('--manh', default='0/1'); p.add_argument('--w', type=int, default=640); p.add_argument('--h', type=int, default=360); p.add_argument('--spp', type=int, default=16); p.add_argument('--troi', default=''); a = p.parse_args()
i, n = map(int, a.manh.split('/')); os.makedirs(a.ra, exist_ok=True)
for c in ([x for x in a.ds.split(',') if x] or sorted(E.SETS)+['TP'])[i::n]:
    try:
        t = time.time(); S.new(); S.cam(32)
        if c == 'TP': E.city(); S.look((-128, -205, 118), (0, -8, 0), lens=36)
        else: d = E.load(c, a.troi or None); S.look(d['cam'], d['tgt'], lens=d['lens'])
        t1 = time.time(); S.shot(os.path.abspath(f"{a.ra}/{c}{'_'+a.troi if a.troi else ''}.png"), a.w, a.h, a.spp); print(c, round(t1-t, 1), round(time.time()-t1, 1), flush=True)
    except Exception: print(c, traceback.format_exc()[-700:], flush=True)
