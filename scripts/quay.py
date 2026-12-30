"""Render khung hình một kịch bản. python scripts/quay.py CL01 --ra out/CL01 [--khung 0,20] (chạy lại sẽ bỏ qua khung đã có)"""
import sys, os, argparse, json
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, G+'/engine')
from kq import film
p = argparse.ArgumentParser(); p.add_argument('ma'); p.add_argument('--ra'); p.add_argument('--giong', default=G+'/audio/thoai'); p.add_argument('--fps', type=int, default=15); p.add_argument('--w', type=int, default=540); p.add_argument('--h', type=int, default=960); p.add_argument('--spp', type=int, default=10); p.add_argument('--khung', default=''); p.add_argument('--tu', type=int, default=0); p.add_argument('--den', type=int); a = p.parse_args()
v = {f[:-4]: os.path.join(a.giong, f) for f in os.listdir(a.giong) if f.endswith('.wav')}; film.run(f'{G}/scripts/kichban/{a.ma}.json', a.ra or f'{G}/out/{a.ma}', v, a.tu, a.den, a.fps, a.w, a.h, a.spp, set(map(int, a.khung.split(','))) if a.khung else None)
