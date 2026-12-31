"""Ghép phim: khung hình + thoại + SFX + nhạc hạ dưới lời → MP4 1080×1920 30 fps, −14 LUFS, SRT, JPG, JSON SEO. python scripts/ghep.py CL01 --khung out/CL01"""
import sys, os, json, argparse, subprocess, re
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); SR = 48000
p = argparse.ArgumentParser(); p.add_argument('ma'); p.add_argument('--khung', default=''); p.add_argument('--fps', type=int, default=15); p.add_argument('--ra', default=G+'/evidence/clip'); p.add_argument('--tieng', type=int, default=0, help='1: chỉ thay tiếng, giữ nguyên hình của MP4 đã có'); a = p.parse_args(); K = json.load(open(f'{G}/scripts/kichban/{a.ma}.json')); D = K['dai']; du = int(D*a.fps) if a.tieng else sum(f.endswith('.png') for f in os.listdir(a.khung)); assert du >= int(D*a.fps), f'thiếu khung: {du}/{int(D*a.fps)}'; n = int(D*SR); os.makedirs(a.ra, exist_ok=True); T = '/tmp/ghep_'+a.ma; os.makedirs(T, exist_ok=True)
def ff(*q): r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *q], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]; return r.stderr
def rd(f):
    w = T+'/x.wav'; ff('-i', f, '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', w); return wavfile.read(w)[1].astype(float)/32768
def put(b, x, t, g=1.): i = int(t*SR); m = min(len(x), len(b)-i); (m > 0) and b.__setitem__(slice(i, i+m), b[i:i+m]+x[:m]*g)
vo, fx, mu = np.zeros(n), np.zeros(n), np.zeros(n); subs = [];
for v in K['vai']:
    for l in v.get('thoai', []):
        x = rd(f"{G}/audio/thoai/{l['id']}.wav"); put(vo, x, l['t'], 1.); subs.append((l['t'], l['t']+len(x)/SR, l['loi']))
for c, t, g in K['sfx']: put(fx, rd(f'{G}/audio/sfx/{c}.ogg'), t, g*.55)
# Lời luôn đứng trước. Nhạc và SFX đặt theo mức đo được của lời ở dải nghe rõ tiếng nói, không theo hệ số cảm tính.
NEN_KHI_NOI, NEN_KHI_NGHI, SFX_KHI_NOI = 24., 15., 12.  # dB dưới giọng
from scipy.signal import butter, sosfiltfilt
BP = butter(2, [250, 5000], 'bandpass', fs=SR, output='sos'); BASS = butter(2, 110, 'highpass', fs=SR, output='sos'); rms = lambda x: float(np.sqrt((x**2).mean())+1e-9); db = lambda x: 20*np.log10(x+1e-9)
if subs:
    noi = np.zeros(n); Q = sorted(q[:2] for q in subs); Z = [list(Q[0])]
    for u, w in Q[1:]: (Z[-1].__setitem__(1, max(w, Z[-1][1])) if u-Z[-1][1] < 1.2 else Z.append([u, w]))
    for u, w in Z: noi[max(0, int((u-.35)*SR)):int((w+.45)*SR)] = 1
    act = np.convolve(np.abs(vo), np.ones(SR//20)/(SR//20), 'same') > .02; muc = rms(sosfiltfilt(BP, vo)[act])
else: noi = np.zeros(n); act = noi > 0; muc = .08
k = int(SR*.15); mo = np.convolve(np.pad(noi, k, 'edge'), np.hanning(2*k+1)/np.hanning(2*k+1).sum(), 'same')[k:-k][:n]
m = rd(f"{G}/music/{K['nhac'][0]}.ogg"); m = np.tile(m, int(np.ceil((n+K['nhac'][1]*SR)/len(m))))[int(K['nhac'][1]*SR):][:n]; m = sosfiltfilt(BASS, m)
e = np.sqrt(np.convolve(sosfiltfilt(BP, m)**2, np.ones(SR)/SR, 'same'))+1e-6; m = m*np.minimum(np.median(e)/e, 1.5)  # san phẳng chỗ nhạc vọt to
m *= muc/rms(sosfiltfilt(BP, m)); fo = np.minimum(1, (n-np.arange(n))/(SR*.6)); mu = m*10**(-(NEN_KHI_NGHI+(NEN_KHI_NOI-NEN_KHI_NGHI)*mo)/20)*fo
ef = np.sqrt(np.convolve(sosfiltfilt(BP, fx)**2, np.ones(SR//10)/(SR//10), 'same'))+1e-9; tran = muc*10**(-SFX_KHI_NOI/20); g_ = np.where(mo > .02, np.minimum(1, tran/ef)*mo+(1-mo), 1.); w_ = SR//20; g_ = np.convolve(np.pad(g_, w_, 'edge'), np.ones(2*w_+1)/(2*w_+1), 'same')[w_:-w_][:n]; fx = fx*g_
mix = vo+fx+mu; do = lambda x: db(muc)-db(rms(sosfiltfilt(BP, x)[act])) if subs else 99.; tren_nhac, tren_sfx = do(mu), do(fx); assert not subs or tren_nhac >= 20, f'nhạc còn át lời: {tren_nhac:.1f} dB'
L = np.stack([mix, mix], 1); wavfile.write(T+'/mix.wav', SR, (L/max(1, np.abs(L).max()/.99)*32767).astype(np.int16)); G0 = 0.
for _ in range(4):  # gain cố định rồi chặn đỉnh; không dùng loudnorm động vì nó kéo nhạc lên ở chỗ nghỉ
    ln = f'volume={G0:.2f}dB,alimiter=limit=0.80:attack=2:release=60:level=0'; o = ff('-i', T+'/mix.wav', '-af', ln+',ebur128', '-f', 'null', '-'); I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]); G0 += -14.-I
tc = lambda s: f'{int(s//3600):02d}:{int(s//60)%60:02d}:{int(s)%60:02d},{int(round(s%1*1000))%1000:03d}'; srt = f'{a.ra}/{a.ma}.srt'; subs.sort(); open(srt, 'w').write('\n'.join(f'{i+1}\n{tc(s)} --> {tc(z)}\n{x}\n' for i, (s, z, x) in enumerate(subs)))
st = "FontName=DejaVu Sans,FontSize=11,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00201008,BorderStyle=1,Outline=1.6,Shadow=0,MarginV=42,Alignment=2"
out = f'{a.ra}/{a.ma}.mp4'
if a.tieng: ff('-i', out, '-i', T+'/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', ln, '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-t', str(D), '-movflags', '+faststart', T+'/moi.mp4'); __import__('shutil').move(T+'/moi.mp4', out)
else: ff('-framerate', str(a.fps), '-i', f'{a.khung}/%05d.png', '-i', T+'/mix.wav', '-vf', f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.55,fps=30,subtitles={srt}:force_style='{st}'", '-af', ln, '-ar', '48000', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', str(D), '-movflags', '+faststart', out)
ff('-ss', str(D*.42), '-i', out, '-frames:v', '1', '-q:v', '3', f'{a.ra}/{a.ma}.jpg'); o = ff('-i', out, '-af', 'ebur128=peak=true', '-vf', 'freezedetect=n=0.0005:d=0.6,blackdetect=d=0.1', '-f', 'null', '-'); s = o[o.rfind('Summary'):]; g = lambda k: float(next(l for l in s.splitlines() if k in l).split(':')[1].split()[0]); pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', out], capture_output=True, text=True).stdout); V = pr['streams'][0]
R = dict(ma=a.ma, ten=K['ten'], giay=round(float(pr['format']['duration']), 2), kich_thuoc=f"{V['width']}x{V['height']}", fps=V['r_frame_rate'], lufs=g('I:'), dinh_db=g('Peak:'), loi_tren_nhac_db=round(float(tren_nhac), 1), loi_tren_sfx_db=round(float(tren_sfx), 1), khung_den=o.count('black_start'), dung_hinh=o.count('freeze_start')); json.dump(R, open(f'{a.ra}/{a.ma}.qa.json', 'w'), ensure_ascii=False, indent=1); json.dump(dict(title=f"{K['ten']} | Tiểu Tốt Giang Hồ", description=f"{K['ten']}. Clip thử của loạt hoạt hình 3D cổ trang hài Thành Phố Cờ Tướng. Giọng đọc tổng hợp bằng AI.", tags=['tiểu tốt giang hồ', 'thành phố cờ tướng', 'hoạt hình 3d', 'cờ tướng', 'hài cổ trang'], ngon_ngu='vi', nhan_ai=True, trang_thai='clip thử, chưa đăng'), open(f'{a.ra}/{a.ma}.seo.json', 'w'), ensure_ascii=False, indent=1); print(R)
