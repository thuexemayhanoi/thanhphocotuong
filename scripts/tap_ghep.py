"""Ghép một tập: các cảnh → MP4 1080×1920 30 fps, −14 LUFS, lời luôn trên nhạc 24 dB, phụ đề, nút Đăng ký, SRT, JSON SEO, QA."""
import os, re, json, glob, math, subprocess, shutil, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt
from PIL import Image, ImageDraw, ImageFont
import tap as TP
G, FPS, SR = TP.G, TP.FPS, 48000; FT = G+'/san_xuat/phong/Montserrat.ttf'

def font(z, w=800):
    f = ImageFont.truetype(FT, z)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def ff(*q): r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *q], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-1200:]; return r.stderr
def rd(f, T): w = T+'/x.wav'; ff('-i', f, '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', w); return wavfile.read(w)[1].astype(float)/32768
def put(b, x, t, g=1.):
    i = int(t*SR); m = min(len(x), len(b)-i)
    if m > 0: b[i:i+m] += x[:m]*g
rms = lambda x: float(np.sqrt((x**2).mean())+1e-9); db = lambda x: 20*np.log10(x+1e-9)
def tieng(CC, D, T):
    """trộn: lời −15 LUFS đứng trước, nhạc dưới lời 24 dB, hiệu ứng dưới lời ≥12 dB khi có người nói"""
    n = int(D*SR); vo, fx, mu = np.zeros(n), np.zeros(n), np.zeros(n); subs = []; bo = {}
    for t0, K in CC:
        for ai, l in [(v['ten'], l) for v in K['vai'] for l in v.get('thoai', [])]+[('KE', l) for l in K.get('ke', [])]:
            x = rd(f"{G}/audio/thoai/tap/wav/{l['id']}.wav", T); put(vo, x, t0+l['t']); subs.append((t0+l['t'], t0+l['t']+len(x)/SR, l['loi'], ai))
        for c, t, g in K['sfx']:
            if c not in bo: bo[c] = rd(f'{G}/audio/sfx/{c}.ogg', T)
            x = bo[c]; m = int(max(0.1, K['dai']-t)*SR); x = x[:m].copy(); f = min(len(x), int(.12*SR)); x[-f:] *= np.linspace(1, 0, f); put(fx, x, t0+t, g*.55)
    subs.sort(); BP = butter(2, [250, 5000], 'bandpass', fs=SR, output='sos'); HP = butter(2, 110, 'highpass', fs=SR, output='sos'); noi = np.zeros(n); Z = []
    for u, w, *_ in subs: (Z[-1].__setitem__(1, max(w, Z[-1][1])) if Z and u-Z[-1][1] < 1.2 else Z.append([u, w]))
    for u, w in Z: noi[max(0, int((u-.35)*SR)):int((w+.45)*SR)] = 1
    act = np.convolve(np.abs(vo), np.ones(SR//20)/(SR//20), 'same') > .02; muc = rms(sosfiltfilt(BP, vo)[act]); k = int(SR*.15); w_ = np.hanning(2*k+1); mo = np.convolve(np.pad(noi, k, 'edge'), w_/w_.sum(), 'same')[k:-k][:n]
    i = 0
    while i < len(CC):  # cảnh liền nhau cùng bài thì nối một mạch
        j = i
        while j+1 < len(CC) and CC[j+1][1]['nhac'][0] == CC[i][1]['nhac'][0]: j += 1
        a, b = CC[i][0], CC[j][0]+CC[j][1]['dai']; m = rd(f"{G}/music/{CC[i][1]['nhac'][0]}.ogg", T); L = int((b-a+.4)*SR); m = np.tile(m, L//len(m)+1)[:L]; m = sosfiltfilt(HP, m); e = np.sqrt(np.convolve(sosfiltfilt(BP, m)**2, np.ones(SR)/SR, 'same'))+1e-6; m = m*np.minimum(np.median(e)/e, 1.5); m *= muc/rms(sosfiltfilt(BP, m)); f = int(.4*SR); m[:f] *= np.linspace(0, 1, f); m[-f:] *= np.linspace(1, 0, f); put(mu, m, a); i = j+1
    mu *= 10**(-(15+9*mo)/20)*np.minimum(1, (n-np.arange(n))/(SR*.8)); ef = np.sqrt(np.convolve(sosfiltfilt(BP, fx)**2, np.ones(SR//10)/(SR//10), 'same'))+1e-9; g = np.where(mo > .02, np.minimum(1, muc*10**(-12/20)/ef)*mo+(1-mo), 1.); z = SR//20; g = np.convolve(np.pad(g, z, 'edge'), np.ones(2*z+1)/(2*z+1), 'same')[z:-z][:n]; tr = np.minimum(1, muc*1.1/ef); fx = fx*np.minimum(g, tr)
    do = lambda x: db(muc)-db(rms(sosfiltfilt(BP, x)[act])); a, b = do(mu), do(fx); assert a >= 20, f'nhạc còn át lời: {a:.1f} dB'
    mix = vo+fx+mu; L = np.stack([mix, mix], 1); wavfile.write(T+'/mix.wav', SR, (L/max(1, np.abs(L).max()/.99)*32767).astype(np.int16)); G0 = 0.
    for _ in range(4): ln = f'volume={G0:.2f}dB,alimiter=limit=0.80:attack=2:release=60:level=0'; o = ff('-i', T+'/mix.wav', '-af', ln+',ebur128', '-f', 'null', '-'); G0 += -14.-float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])
    return subs, ln, a, b
def chia(s, mx=30):
    """cắt câu dài thành từng cụm dễ đọc, ưu tiên cắt ở dấu câu"""
    R = []; q = ''
    for w in s.split():
        if q and (len(q)+len(w)+1 > mx or (q[-1] in '.!?,' and len(q) > 13)): R.append(q); q = w
        else: q = (q+' '+w).strip()
    if q: (R.append(q) if not R or len(q) > 6 or len(R[-1])+len(q) > mx+8 else R.__setitem__(-1, R[-1]+' '+q))
    return R
def phu_de(subs):
    R = []
    for u, w, s, ai in subs:
        P = chia(s); L = [len(p)+3 for p in P]; t = u
        for p, l in zip(P, L): d = (w-u)*l/sum(L); R.append((t, t+d, p, ai)); t += d
    return [(a, min(b+.12, R[i+1][0]) if i+1 < len(R) else b+.12, p, ai) for i, (a, b, p, ai) in enumerate(R)]
tc = lambda s: f'{int(s//3600):02d}:{int(s//60)%60:02d}:{int(s)%60:02d},{int(round(s%1*1000))%1000:03d}'; ta = lambda s: f'{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}'
def nut(T, giay=4.2):
    """nút ĐĂNG KÝ bật lên, con trỏ bấm, đổi sang ĐÃ ĐĂNG KÝ kèm chuông rung"""
    d = T+'/nut'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); f = font(66)
    for i in range(int(giay*30)):
        t = i/30; I = Image.new('RGBA', (1080, 360), (0, 0, 0, 0)); k = 1-math.exp(-t*9)*math.cos(t*16); bam = 1.7 < t < 1.86; da = t >= 1.86; k *= .93 if bam else 1; W, H = 640, 132; B = Image.new('RGBA', (1000, 300), (0, 0, 0, 0)); q = ImageDraw.Draw(B); x0, y0 = 500-W//2, 150-H//2
        q.rounded_rectangle((x0+6, y0+10, x0+W+6, y0+H+10), 66, fill=(0, 0, 0, 90)); q.rounded_rectangle((x0, y0, x0+W, y0+H), 66, fill=(90, 90, 96, 255) if da else (226, 24, 24, 255), outline=(255, 255, 255, 255), width=5); s = 'ĐÃ ĐĂNG KÝ' if da else 'ĐĂNG KÝ'; bb = q.textbbox((0, 0), s, font=f); tw = bb[2]-bb[0]; cx = 500+(-50 if da else 0); q.text((cx-tw/2-bb[0], 150-(bb[3]+bb[1])/2), s, font=f, fill='white')
        if da:
            a = math.sin((t-1.86)*26)*.35*math.exp(-(t-1.86)*1.4); C = Image.new('RGBA', (110, 110), (0, 0, 0, 0)); e = ImageDraw.Draw(C); e.pieslice((25, 16, 85, 86), 180, 360, fill='white'); e.rectangle((25, 50, 85, 76), fill='white'); e.rounded_rectangle((15, 72, 95, 84), 6, fill='white'); e.ellipse((47, 82, 63, 98), fill='white'); C = C.rotate(math.degrees(a), resample=Image.BICUBIC); B.alpha_composite(C, (x0+W-128, 95))
        if .9 < t < 2.5:
            u = min((t-.9)/.7, 1); u = u*u*(3-2*u); px, py = 860-300*u, 285-105*u; q.polygon([(px, py), (px, py+74), (px+18, py+58), (px+31, py+86), (px+45, py+79), (px+32, py+52), (px+56, py+50)], fill='white', outline=(30, 30, 30, 255), width=4)
        k = max(k, .02); B = B.resize((max(1, int(1000*k)), max(1, int(300*k))), Image.LANCZOS); o = 255 if t < giay-.25 else int(255*(giay-t)/.25); I.alpha_composite(B.crop((max(0, (B.width-1080)//2), 0, min(B.width, (B.width+1080)//2), B.height)), (max(0, (1080-B.width)//2), max(0, (360-B.height)//2))); (o < 255) and I.putalpha(I.getchannel('A').point(lambda v: v*o//255)); I.save(f'{d}/{i:04d}.png')
    return d
def the_ten(T, s, tap):
    I = Image.new('RGBA', (1080, 300), (0, 0, 0, 0)); q = ImageDraw.Draw(I); z = 62; L = [s]
    while True:
        f = font(z); w = lambda x: q.textlength(x, font=f)
        if w(s) > 880: P = s.split(); L = min(([' '.join(P[:i]), ' '.join(P[i:])] for i in range(1, len(P))), key=lambda l: max(map(w, l)))
        if max(map(w, L)) <= 900: break
        z -= 3
    h = 30+int(z*1.22)*len(L); W = max(map(w, L))+80; q.rounded_rectangle((540-W/2, 60, 540+W/2, 60+h), 30, fill=(126, 22, 18, 235), outline=(247, 206, 106, 255), width=5)
    for i, l in enumerate(L): q.text((540, 60+15+int(z*1.22)*(i+.5)), l, font=f, fill=(255, 244, 214), anchor='mm')
    g = font(34, 700); t = f'TIỂU TỐT GIANG HỒ · TẬP {tap}'; tw = q.textlength(t, font=g)+50; q.rounded_rectangle((540-tw/2, 14, 540+tw/2, 66), 26, fill=(247, 206, 106, 255)); q.text((540, 40), t, font=g, fill=(90, 14, 10), anchor='mm'); I.save(T+'/ten.png')
def ghep(ma, ra):
    TP.wavs(); X = TP.doc(ma); C = [json.load(open(f)) for f in sorted(glob.glob(f'{G}/san_xuat/canh/{ma}/*.json'))]; T = f'/tmp/tap_{ma}'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T+'/k'); CC = []; t = 0.; n = 0
    for i, K in enumerate(C):
        N = int(round(K['dai']*FPS)); d = f'{ra}/{ma}/{i+1:02d}'; co = [j for j in range(N) if not (os.path.exists(f'{d}/{j:05d}.png') or os.path.exists(f'{d}/{j:05d}.jpg'))]; assert not co or co == [N-1], f'{ma} cảnh {i+1} thiếu {len(co)}/{N} khung'
        for j in range(N): f = f'{d}/{min(j, N-1-len(co)):05d}.png'; f = f if os.path.exists(f) else f[:-4]+'.jpg'; os.symlink(f, f'{T}/k/{n+j:06d}{f[-4:]}')
        CC.append((n/FPS, K)); n += N
    D = n/FPS; du = glob.glob(T+'/k/*')[0][-4:]; subs, ln, tn, ts = tieng(CC, D, T); P = phu_de(subs); O = f'{G}/san_xuat/phim/{ma}'; os.makedirs(O, exist_ok=True); open(f'{O}/{ma}.srt', 'w', encoding='utf-8').write('\n'.join(f'{i+1}\n{tc(a)} --> {tc(b)}\n{p}\n' for i, (a, b, p, _) in enumerate(P)))
    A = """[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"""
    A += 'Style: V,Montserrat ExtraBold,74,&H00FFFFFF,&H00140A06,&H80000000,1,1,6,2,2,90,90,470\nStyle: K,Montserrat ExtraBold,70,&H0078DCFF,&H00140A06,&H80000000,1,1,6,2,2,90,90,470\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n'+''.join(f"Dialogue: 0,{ta(a)},{ta(b)},{'K' if ai == 'KE' else 'V'},{{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}}{p}\n" for a, b, p, ai in P); open(T+'/p.ass', 'w', encoding='utf-8').write(A)
    d = nut(T); the_ten(T, X['ten'].upper(), int(ma[2:])); out = f'{ra}/{ma}/{ma}.mp4'; z = max(D-4.2, subs[-1][1]-1.2)
    ff('-framerate', str(FPS), '-i', f'{T}/k/%06d{du}', '-i', T+'/mix.wav', '-framerate', '30', '-i', d+'/%04d.png', '-loop', '1', '-t', '3', '-i', T+'/ten.png', '-filter_complex', f"[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.55,fps=30,subtitles={T}/p.ass:fontsdir={os.path.dirname(FT)}[a];[2:v]setpts=PTS+{z:.3f}/TB[n];[3:v]format=rgba,fade=out:st=2.4:d=0.35:alpha=1[t];[a][t]overlay=0:150:eof_action=pass[b];[b][n]overlay=0:1010:eof_action=pass,format=yuv420p[v]", '-map', '[v]', '-map', '1:a', '-af', ln, '-ar', '48000', '-c:v', 'libx264', '-crf', '21', '-maxrate', '4300k', '-bufsize', '8600k', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', f'{D:.3f}', '-movflags', '+faststart', out)
    o = ff('-i', out, '-af', 'ebur128=peak=true', '-vf', 'freezedetect=n=0.0005:d=0.8,blackdetect=d=0.1', '-f', 'null', '-'); s = o[o.rfind('Summary'):]; g = lambda k: float(next(l for l in s.splitlines() if k in l).split(':')[1].split()[0]); pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', out], capture_output=True, text=True).stdout); V = pr['streams'][0]; ng = json.load(open(G+'/audio/thoai/tap/nghe.json')); ids = [x['id'] for c in X['canh'] for x in c['nhip'] if x['loi']]
    R = dict(ma=ma, ten=X['ten'], giay=round(float(pr['format']['duration']), 2), kich_thuoc=f"{V['width']}x{V['height']}", fps=V['r_frame_rate'], mb=round(int(pr['format']['size'])/1e6, 1), lufs=g('I:'), dinh_db=g('Peak:'), loi_tren_nhac_db=round(float(tn), 1), loi_tren_sfx_db=round(float(ts), 1), khung_den=o.count('black_start'), dung_hinh=o.count('freeze_start'), so_cau=len(ids), may_nghe_duoi_08=[ng[i]['loi'] for i in ids if ng.get(i, {}).get('khop', 1) < .8])
    R['dat_ky_thuat'] = bool(R['kich_thuoc'] == '1080x1920' and 150 <= R['giay'] <= 178 and abs(R['lufs']+14) <= 1 and R['dinh_db'] <= -1 and R['loi_tren_nhac_db'] >= 20 and not R['khung_den']); json.dump(R, open(f'{O}/{ma}.qa.json', 'w'), ensure_ascii=False, indent=1); seo(ma, X, O, R); print(json.dumps(R, ensure_ascii=False))
def seo(ma, X, O, R=None):
    S = X['seo']; h = S.get('HASHTAG', '#cotuong #hoathinh3d #tieutotgiangho'); tap = int(ma[2:]); lich = json.load(open(G+'/san_xuat/lich.json')) if os.path.exists(G+'/san_xuat/lich.json') else {}
    mt = f"{S['MOTA']}\n\nTiểu Tốt Giang Hồ là loạt hoạt hình 3D hài cổ trang, mỗi tập một luật cờ tướng gây chuyện dở khóc dở cười ở Thành Phố Cờ Tướng. Tập {tap}: {X['ten']}.\n\nBấm Đăng ký kênh Kỳ Đài Phong Vân để xem tập mới lúc 17 giờ mỗi ngày: https://www.youtube.com/@kydaiphongvan\n\nHình dựng bằng đồ họa 3D, giọng đọc tổng hợp bằng AI. Nhạc và tiếng động nguyên bản.\n\n{h}"; tg = [q.strip() for q in S['THE'].split(',')]
    assert len(S['TIEUDE']) <= 100, f"tiêu đề dài {len(S['TIEUDE'])} ký tự"; assert sum(len(q)+(2 if ' ' in q else 0) for q in tg)+len(tg) <= 500, 'thẻ quá 500 ký tự'
    json.dump(dict(ma=ma, tap=tap, title=S['TIEUDE'], description=mt, tags=tg, hashtags=h.split(), language='vi', categoryId='1', madeForKids=False, channel='@kydaiphongvan', publishAt=lich.get(ma, {}).get('gio'), files=dict(video=ma+'.mp4', srt=ma+'.srt', thumbnail=ma+'.jpg'), duration=(R or {}).get('giay'), aspect='9:16', cta='nút Đăng ký ở cuối phim'), open(f'{O}/{ma}.json', 'w'), ensure_ascii=False, indent=1)
def bia(ma, ra):
    """ảnh bìa: quay lại đúng một khung ở độ phân giải đủ rồi viết chữ lớn"""
    from kq import film; TP.wavs(); X = TP.doc(ma); B = X['bia']; c = int(B.get('canh', 1)); K = json.load(open(f'{G}/san_xuat/canh/{ma}/{c:02d}.json')); n = int(float(B.get('t', 1))*FPS); d = f'{ra}/{ma}/bia'; f = f'{d}/{n:05d}.png'
    if not os.path.exists(f): film.run(K, d, {os.path.basename(q)[:-4]: q for q in glob.glob(G+'/audio/thoai/tap/wav/*.wav')}, 0, None, FPS, 1080, 1920, int(B.get('spp', 20)), {n})
    I = Image.open(f).convert('RGB').resize((1080, 1920)); q = ImageDraw.Draw(I, 'RGBA'); s = B['chu'].upper(); P = s.split(); z = 210
    while True:
        F = font(z, 900); w = lambda x: q.textlength(x, font=F); L = []; u = ''
        for p in P:
            if u and w(u+' '+p) > 940: L.append(u); u = p
            else: u = (u+' '+p).strip()
        L.append(u)
        if len(L) <= 2 and max(map(w, L)) <= 960: break
        z -= 6
    y = 210
    for i, l in enumerate(L): q.text((540, y+z*.55), l, font=F, fill=(255, 222, 60) if i == 0 else (255, 255, 255), stroke_width=16, stroke_fill=(110, 12, 8), anchor='mm'); y += int(z*1.08)
    g = font(44, 800); t = f'TIỂU TỐT GIANG HỒ · TẬP {int(ma[2:])}'; tw = q.textlength(t, font=g)+60; q.rounded_rectangle((540-tw/2, 118, 540+tw/2, 188), 34, fill=(247, 206, 106, 255)); q.text((540, 153), t, font=g, fill=(90, 14, 10), anchor='mm'); O = f'{G}/san_xuat/phim/{ma}'; os.makedirs(O, exist_ok=True); I.save(f'{O}/{ma}.jpg', quality=88); print('bìa', f'{O}/{ma}.jpg')
