"""Dựng toàn bộ SFX và nhạc, kèm đo QA. python scripts/dung_am.py"""
import sys, os, json, subprocess, hashlib, csv
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import numpy as np
from scipy.io import wavfile
from am import sfx, nhac
from am.syn import SR, fin
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); os.makedirs(G+'/audio/sfx', exist_ok=True); os.makedirs(G+'/music', exist_ok=True); os.makedirs('/tmp/am', exist_ok=True)
def ff(*a): return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *a], capture_output=True, text=True).stderr
def lufs(p): 
    o = ff('-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'); s = o[o.rfind('Summary'):]; f = lambda k: float(next(l for l in s.splitlines() if k in l).split(':')[1].split()[0]); return f('I:'), f('Peak:')
def spec(x):
    X = np.abs(np.fft.rfft(np.pad(x, (0, max(0, SR*2-len(x))))[:SR*2])); e = np.geomspace(40, 16000, 49); fr = np.fft.rfftfreq(SR*2, 1/SR); s = np.array([X[(fr >= a) & (fr < b)].sum() for a, b in zip(e, e[1:])]); m = np.abs(x); k = len(m)//24+1; en = np.array([m[i*k:(i+1)*k].mean() if i*k < len(m) else 0 for i in range(24)]); return np.concatenate([s/np.linalg.norm(s), en/np.linalg.norm(en)*.7])
rows = []; sp = {}
if 'nhac' not in sys.argv[1:]:
    for i, (c, (nm, g, f)) in enumerate(sfx.L.items()):
        x = fin(f(np.random.default_rng(500+i))); w = f'/tmp/am/{c}.wav'; wavfile.write(w, SR, (x*32767).astype(np.int16)); o = f'{G}/audio/sfx/{c}.ogg'; ff('-i', w, '-c:a', 'libvorbis', '-q:a', '5', o); sp[c] = spec(x); rows.append(dict(ma=c, ten=nm, nhom=g, giay=round(len(x)/SR, 2), dinh=round(float(np.abs(x).max()), 3), rms_db=round(20*np.log10(np.sqrt((x**2).mean())+1e-9), 1), nan=bool(np.isnan(x).any())))
    K = list(sp); M = np.array([sp[k] for k in K]); C = M@M.T/np.outer(np.linalg.norm(M, axis=1), np.linalg.norm(M, axis=1)); np.fill_diagonal(C, 0)
    for r, j, v in zip(rows, C.argmax(1), C.max(1)): r['giong_nhat'] = K[j]; r['do_giong'] = round(float(v), 3); r['dat_do_may'] = bool(not r['nan'] and r['dinh'] < .95 and r['rms_db'] > -45 and v < .985)
    json.dump(rows, open(G+'/audio/qa-sfx.json', 'w'), ensure_ascii=False, indent=1); print('SFX', len(rows), 'đạt đo', sum(r['dat_do_may'] for r in rows), [(r['ma'], r['giong_nhat'], r['do_giong']) for r in rows if not r['dat_do_may']])
R = []; ch = {}
for i in range(len(nhac.S_)):
    x, m = nhac.song(i); c = f'NH{i+1:03d}'; w = f'/tmp/am/{c}.wav'; wavfile.write(w, SR, (x*.8*32767).astype(np.int16)); I, P = lufs(w); g = min(-18-I, -1.5-P); y = x*.8*10**(g/20); wavfile.write(w, SR, (y*32767).astype(np.int16)); o = f'{G}/music/{c}.ogg'; ff('-i', w, '-c:a', 'libvorbis', '-q:a', '5', o); I, P = lufs(o); seam = float(abs(y[0]-y[-1])); loc = float(np.abs(np.diff(y)).max()); n = len(y)//64; F = np.abs(np.fft.rfft(y[:n*64].reshape(64, n), axis=1)); fr = np.fft.rfftfreq(n, 1/SR); k = (fr > 110) & (fr < 1800); pc = (np.round(12*np.log2(fr[k]/440)).astype(int) % 12); chroma = np.array([F[:, k][:, pc == q].sum(1) for q in range(12)]).ravel(); ch[c] = chroma/np.linalg.norm(chroma); R.append(dict(ma=c, **m, lufs=I, dinh_db=P, moi_noi=round(seam, 4), nhay_max=round(loc, 4)))
K = list(ch); M = np.array([ch[k] for k in K]); C = M@M.T; np.fill_diagonal(C, 0)
for r, j, v in zip(R, C.argmax(1), C.max(1)): r['giong_nhat'] = K[j]; r['do_giong'] = round(float(v), 3); r['dat_do_may'] = bool(r['dinh_db'] <= -1 and -21 < r['lufs'] < -15 and r['moi_noi'] <= r['nhay_max'] and v < .97)
json.dump(R, open(G+'/music/qa-nhac.json', 'w'), ensure_ascii=False, indent=1); print('NHAC', len(R), 'đạt đo', sum(r['dat_do_may'] for r in R), [(r['ma'], r['lufs'], r['dinh_db'], r['do_giong']) for r in R if not r['dat_do_may']])
