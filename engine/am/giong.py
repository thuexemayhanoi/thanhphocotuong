"""Xử lý lời thoại theo công thức giọng kênh bi-video: đọc nhanh gọn, rút chỗ nghỉ, dày tiếng, −15 LUFS. python engine/am/giong.py [C1a …]
Bản gốc của TTS nằm ở audio/thoai/goc/, bản dùng để khớp môi và ghép phim nằm ở audio/thoai/."""
import sys, os, json, glob, re, shutil, subprocess, tempfile
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); SR = 48000
NHIP, KEO_MAX, NGHI_MAX, LUFS = 5.08, 1.25, .26, -15.  # chữ mỗi giây, tăng tốc tối đa, nghỉ trong câu tối đa (giây)
CHAM = {'Thiền Tâm Đức': .90, 'Đức Trí': .95, 'Ngọc Trân': .92}  # vai già, vai to con đọc chậm hơn một chút
def ff(*q): r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *q], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-600:]; return r.stderr
def doc(f, t): ff('-i', f, '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', t); return wavfile.read(t)[1].astype(float)/32768
def ghi(f, x): wavfile.write(f, SR, (np.clip(x, -1, 1)*32767).astype(np.int16))
def rut(x):
    h = SR//100; n = len(x)//h; e = 20*np.log10(np.sqrt((x[:n*h].reshape(n, h)**2).mean(1))+1e-9); im = e < np.percentile(e, 95)-36; ra = []; i = 0
    while i < n:
        j = i
        while j < n and im[j] == im[i]: j += 1
        d = x[i*h:j*h]; dai = (j-i)*.01
        if im[i]:
            giu = .14 if i == 0 else .06 if j == n else min(dai, NGHI_MAX)
            if giu < dai: m = max(1, int(giu*SR/2)); d = np.concatenate([d[:m], d[-m:]]) if i else d[-2*m:]
        ra.append(d); i = j
    return np.concatenate(ra)
def xu_ly(goc, ra, text, voice, cao, cham=1.):
    with tempfile.TemporaryDirectory() as T:
        x = rut(doc(goc, T+'/a.wav')); so = len(re.findall(r'\w+', text)); cu = so/(len(x)/SR); ti = float(np.clip(NHIP*CHAM.get(voice, 1)*cham/cu, 1, KEO_MAX*cham)); s = cao
        ghi(T+'/b.wav', x/np.abs(x).max()*.7)
        ff('-i', T+'/b.wav', '-af', f'rubberband=tempo={ti:.4f}:pitch={2**(s/12):.4f}:formant=preserved,highpass=f=75,equalizer=f=210:t=q:w=0.8:g=2.2,equalizer=f=420:t=q:w=1.2:g=-1.5,equalizer=f=3000:t=q:w=1.1:g=2.5,deesser=i=0.25,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=2', '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_f32le', T+'/c.wav')
        z = wavfile.read(T+'/c.wav')[1].astype(float); z = z/np.abs(z).max()*.7; z = .7*z+.24*np.tanh(2.2*z)/np.tanh(2.2)
        t = np.arange(int(.35*SR))/SR; ir = sosfilt(butter(2, [250, 5200], 'band', fs=SR, output='sos'), np.random.default_rng(1).standard_normal(len(t))*np.exp(-18*t)); ir /= np.sqrt((ir**2).sum()); z = z+fftconvolve(z, ir)[:len(z)]*10**(-22/20)
        f = int(.04*SR); z[-f:] *= np.linspace(1, 0, f); ghi(T+'/d.wav', z/np.abs(z).max()*.8); g = 0.
        for _ in range(3): af = f'volume={g:.2f}dB,alimiter=limit=0.84:attack=2:release=50:level=0'; q = [l for l in re.findall(r'I:\s+(-?[\d.]+) LUFS', ff('-stream_loop', '3', '-i', T+'/d.wav', '-af', af+',ebur128', '-f', 'null', '-'))]; g += LUFS-float(q[-1])
        ff('-i', T+'/d.wav', '-af', af, '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', ra)
    return ti, so
def lam(k, W, PIT):
    goc = f'{G}/audio/thoai/goc/{k}.wav'; ra = f'{G}/audio/thoai/{k}.wav'; os.makedirs(os.path.dirname(goc), exist_ok=True)
    if not os.path.exists(goc): shutil.copy(ra, goc)
    ti, so = xu_ly(goc, ra, W['text'], W['voice'], PIT.get(W['voice'], 0))
    n = len(wavfile.read(ra)[1])/SR; r = dict(ma=k, nhanh=round(ti, 2), giay=round(n, 2), chu_moi_giay=round(so/n, 2), chu_moi_giay_cu=round(so/(len(wavfile.read(goc)[1])/wavfile.read(goc)[0]), 2)); print(r); return r
if __name__ == '__main__' and sys.argv[1:2] == ['--tep']: g, r, t, v, c = sys.argv[2:7]; print(xu_ly(g, r, t, v, float(c), float((sys.argv[7:]+['1'])[0])))
elif __name__ == '__main__':
    W = {l['id']: l for l in json.load(open(G+'/scripts/kichban/thoai.json'))}; PIT = {g['preset']: g['cao_do'] for g in json.load(open(G+'/audio/giong/giong.json'))}
    D = sys.argv[1:] or sorted(k for k in W if k.startswith('C') and os.path.exists(f'{G}/audio/thoai/{k}.wav')); json.dump([lam(k, W[k], PIT) for k in D], open(G+'/audio/thoai/nhip.json', 'w'), ensure_ascii=False, indent=1)
