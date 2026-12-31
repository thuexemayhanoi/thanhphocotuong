"""Dựng một tập Shorts 160–175 giây từ kịch bản san_xuat/tap/<MÃ>.txt.
python scripts/tap.py dung CT01             chia cảnh, khớp giọng, chọn máy → san_xuat/canh/CT01/nn.json
python scripts/tap.py quay CT01 --canh 3 [--khung 0,20] [--tu 0 --den 90]   render khung hình
python scripts/tap.py bia  CT01             thumbnail 1080×1920
python scripts/tap.py ghep CT01             MP4 + SRT + JSON SEO + QA
Cú pháp kịch bản: xem san_xuat/README.md"""
import sys, os, re, json, math, argparse, subprocess, hashlib, glob, shutil
import numpy as np
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, G+'/engine'); FPS = 15
HE = {}
GIONG = {'NV01': ('Quốc Tuấn', 1.5), 'NV02': ('Đoan Trang', 0), 'NV03': ('Đức Trí', -2), 'NV04': ('Adam bựa', -1), 'NV05': ('Minh Đức', 0), 'NV06': ('Thái Sơn', -3), 'NV07': ('Hải Đăng', -1), 'NV08': ('Xuân Vĩnh', 0), 'NV09': ('Thiền Tâm Đức', -1), 'NV10': ('Ngọc Huyền', 0), 'NV11': ('Quang Sơn', -3), 'NV12': ('Adam', -2), 'NV13': ('Trúc Ly', 1), 'NV14': ('Phạm Tuyên', 1), 'NV15': ('Minh Triết', 0), 'NV16': ('Xuân Vĩnh', 1), 'NV17': ('Thái Sơn', -1), 'NV18': ('Mai Anh', 0), 'NV19': ('Đức Trí', -3), 'NV20': ('Thiền Tâm Đức', 0), 'NV21': ('Minh Đức', 1), 'NV22': ('Phạm Tuyên', -1), 'NV23': ('Mỹ Duyên', 0), 'NV24': ('Adam', 0), 'NV25': ('Xuân Vĩnh', -2), 'NV26': ('Kim Thanh', 0), 'NV27': ('Adam bựa', 1), 'NV28': ('Thái Sơn', 0), 'NV29': ('Thùy Dung', 0), 'NV30': ('Thanh Bình', -2), 'NV31': ('Thiện Minh', 2), 'NV32': ('Thục Đoan', 1), 'NV33': ('Hải Đăng', 1), 'NV34': ('Phạm Tuyên', 2), 'NV35': ('Quỳnh Anh', 1), 'NV36': ('Ngọc Linh', 1), 'NV37': ('Ngọc Trân', 1), 'NV38': ('Ngọc Trân', 0), 'NV39': ('Trúc Ly', 3), 'NV40': ('Quỳnh Anh', 3), 'NV41': ('Đoan Trang', 3), 'NV42': ('Trúc Ly', 4), 'NV43': ('Thiền Tâm Đức', 1), 'NV44': ('Kim Thanh', -1), 'NV45': ('Thiện Minh', -2), 'NV46': ('Ngọc Linh', 3), 'KE': ('Thiện Minh', 0)}
DAU = {'KX011': (0, 0, .78), 'KX012': (.05, 0, .8), 'KX010': (.34, -.12, .42), 'KX009': (0, -.1, .3), 'KX008': (0, 0, .5), 'KX043': (0, 0, .85), 'KX044': (0, 0, .95), 'KX083': (0, 0, .8), 'KX041': (.2, 0, .6), 'KX020': (0, -.25, .2), 'KX080': (0, -.3, .2), 'KX042': (0, 0, .6), 'KX085': (.2, 0, .6), 'KX084': (0, 0, .85), 'KX086': (0, 0, 1.0), 'KX088': (0, -.3, 0)}
TIENG = {'KX011': ('SFX106', .30), 'KX012': ('SFX108', .16), 'KX008': ('SFX109', .4), 'KX043': ('SFX111', .45), 'KX003': ('SFX036', .6), 'KX026': ('SFX100', .5), 'KX025': ('SFX056', .5), 'KX086': ('SFX020', .5), 'KX041': ('SFX118', .5), 'KX016': ('SFX102', .5), 'KX017': ('SFX104', .55), 'KX019': ('SFX105', .5), 'KX036': ('SFX083', .45), 'KX021': ('SFX089', .3), 'KX027': ('SFX101', .5), 'KX013': ('SFX099', .4), 'KX033': ('SFX090', .6), 'KX007': ('SFX076', .3), 'KX081': ('SFX055', .5)}
BUOC = {'CD001', 'CD002', 'CD007', 'CD008', 'CD009', 'CD010', 'CD011', 'CD014', 'CD015', 'CD016', 'CD017', 'CD019', 'CD072'}; CHAY = {'CD004', 'CD005', 'CD018', 'CD020'}
HAITAY = {'CD004', 'CD005', 'CD013', 'CD025', 'CD026', 'CD028', 'CD029', 'CD032', 'CD033', 'CD036', 'CD038', 'CD039', 'CD043', 'CD044', 'CD045', 'CD046', 'CD051', 'CD054', 'CD057', 'CD066', 'CD067', 'CD069', 'CD102', 'CD107', 'CD111'}
CAM_GIAO = dict(hR=[-.55, -.35, -.25], gR=.92, aimR=[0, -.1, 1]); CAO = {'NV47': .42, 'NV48': 1.3, 'NV49': 1.3, 'NV50': 1.15}
DOI = {'BC06': -2.6, 'BC07': -2.6, 'BC25': .9, 'BC26': .9, 'BC31': .9, 'BC33': .9, 'BC60': .9}  # trong nhà: đứng hẳn trên sàn
def ma_thoai(ai, loi): p = GIONG[ai]; return hashlib.sha1(f'{p[0]}|{p[1]}|{loi}'.encode()).hexdigest()[:10]
def tk(s): 
    d = {}
    for q in re.split(r'\s+(?=[\w]+=)', s.strip()): 
        if '=' in q: k, v = q.split('=', 1); d.setdefault(k, []).append(v.strip())
    return d
def doc(ma):
    T = dict(ma=ma, canh=[], seo={}, bia={}); C = None
    for so, l in enumerate(open(f'{G}/san_xuat/tap/{ma}.txt', encoding='utf-8'), 1):
        l = l.split('#!')[0].rstrip()
        if not l.strip() or l.startswith('//'): continue
        o = tk(re.search(r'\{(.*)\}\s*$', l).group(1)) if re.search(r'\{(.*)\}\s*$', l) else {}; b = re.sub(r'\s*\{.*\}\s*$', '', l).strip(); k = b.split()[0]
        if k == 'TAP': T['ten'] = b.split('|', 1)[1].strip()
        elif k in ('TIEUDE', 'MOTA', 'THE', 'HASHTAG'): T['seo'][k] = b.split(None, 1)[1].strip()
        elif k == 'BIA': T['bia'] = {q: v[0] for q, v in o.items()}; T['bia']['chu'] = b.split(None, 1)[1].strip()
        elif k == 'CANH': C = dict(bc=b.split()[1], o={q: v[0] for q, v in o.items()}, vai=[], nhip=[]); T['canh'].append(C)
        elif k == 'V': q = b.split(); C['vai'].append(dict(ma=q[1], o=[float(q[2]), float(q[3])], huong=float(q[4]), cd=q[5], mat=q[6], op={u: v[0] for u, v in o.items()}))
        else:
            loi = None
            if ':' in b and re.match(r'(NV\d\d|KE)\b', b): b, loi = b.split(':', 1); loi = loi.strip()
            q = b.split(); n = dict(so=so, ai=q[0], loi=loi, o=o, dai=None, dien=[])
            if q[0] == '-': n['dai'] = float(q[1]); n['dien'] = [p.split() for p in ' '.join(q[2:]).split(';') if p.strip()]
            elif len(q) > 1: n['dien'] = [q]
            if loi: n['id'] = ma_thoai(q[0], loi)
            C['nhip'].append(n)
    return T
def giay(i, loi=''):
    from scipy.io import wavfile
    f = f'{G}/audio/thoai/tap/wav/{i}.wav'
    if os.environ.get('UOC') and not os.path.exists(f): return len(re.findall(r'\w+', loi))/4.85+.1  # UOC=1: chưa thu giọng thì ước lượng để xem thử hình
    sr, x = wavfile.read(f); return len(x)/sr
def wavs(): 
    os.makedirs(G+'/audio/thoai/tap/wav', exist_ok=True)
    for f in glob.glob(G+'/audio/thoai/tap/*.ogg'):
        w = f"{G}/audio/thoai/tap/wav/{os.path.basename(f)[:-4]}.wav"
        if not os.path.exists(w): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ar', '48000', '-ac', '1', w], check=True)
def dung(ma):
    from kq import moves as MV, cam as CM, moves2; wavs(); T = doc(ma); D = f'{G}/san_xuat/canh/{ma}'; shutil.rmtree(D, ignore_errors=True); os.makedirs(D); tong = 0.; canh_bao = []; lam_lai = []
    LIB = {**MV.LIB, **MV.QL}; NOI = ['MQ005', 'MQ007', 'MQ004', 'MQ050', 'MQ019', 'MQ014', 'MQ006', 'MQ034']; RONG = ['MQ003', 'MQ028', 'MQ002', 'MQ020', 'MQ029', 'MQ012']; dem = [0, 0]; truoc = ['']
    for ci, C in enumerate(T['canh']):
        dy = float(C['o'].get('doi', DOI.get(C['bc'], 0.)))  # dời cả nhóm diễn ra khỏi vật lớn giữa sân
        A = {}; t = .12 if ci == 0 else .2; may = []; fx = []; sfx = []; rung = []; vat = []; vt = {}; yaw = {}
        for v in C['vai']:
            op = v['op']; k = op.get('ten', v['ma']); a = dict(ma=v['ma'], ten=k, o=[v['o'][0], v['o'][1]+dy]+([float(op['z'])] if 'z' in op else []), huong=v['huong'], dien=[[0, v['cd']]], mat=[[0, v['mat']]], thoai=[], nhin=[])
            if 'cuoi' in op: a['cuoi'] = op['cuoi']
            if 'mau' in op: a['mau'] = op['mau']
            if 'cao' in op: a['cao'] = json.loads(op['cao'])
            if (ma, ci, k) in HE: a['buoc'] = HE[ma, ci, k]
            A[k] = a; vt[k] = np.array(a['o'][:2], float); yaw[k] = v['huong']; giao(a, a['dien'][0])
        def di(t0, t1):  # cập nhật vị trí gần đúng để chọn máy không bị che
            for k, a in A.items():
                m = LIB.get(a['dien'][-1][1]); op = a['dien'][-1][2] if len(a['dien'][-1]) > 2 else {}
                if m: ng = m.get('ngang', 0.); y = yaw[k]; d = np.array([-ng, -(1-abs(ng))]); R = np.array([[math.cos(y), -math.sin(y)], [math.sin(y), math.cos(y)]]); vt[k] = vt[k]+R@d*m['v']*op.get('toc', 1.)*a.get('buoc', 1.)*(t1-t0)
        def dat(k, q, t):  # q: [mã, CDxxx, BCxx, yaw]
            a = A[k]
            for w in q:
                if re.match(r'(CD|VT|GA|MA)\d+$', w): a['dien'].append([round(t, 3), w]); giao(a, a['dien'][-1])
                elif re.match(r'BC\d\d$', w): a['mat'].append([round(max(t-.05, 0), 3), w])
                elif re.match(r'-?[\d.]+$', w):
                    if a['dien'][-1][0] < t-1e-6: a['dien'].append([round(t, 3), a['dien'][-1][1], dict(a['dien'][-1][2]) if len(a['dien'][-1]) > 2 else {}])
                    e = a['dien'][-1]; (len(e) < 3) and e.append({}); e[2]['huong'] = float(w); yaw[k] = float(w)
                elif w[0] == 'x': e = a['dien'][-1]; (len(e) < 3) and e.append({}); e[2]['toc'] = float(w[1:])
                else: raise SystemExit(f'{ma}: không hiểu "{w}"')
        def cuoi(k, d): m = LIB.get(A[k]['dien'][-1][1]); y = yaw[k]; ng = m.get('ngang', 0.) if m else 0.; return vt[k] if not m else vt[k]+np.array([[math.cos(y), -math.sin(y)], [math.sin(y), math.cos(y)]])@np.array([-ng, -(1-abs(ng))])*m['v']*A[k].get('buoc', 1.)*d
        def che(vai, m, goc, xa, h, t0=0, t1=0):
            p = np.mean([vt[k] for k in vai], 0); p3 = np.array([p[0], p[1], 0.]); x = 0
            for u in (.05, .5, .95):
                L = CM.L[m][2](u, p3, goc, h*xa)[0][:2]
                if L[1] > p[1]+.8 and abs(goc) < 1.5: x += 2
                for k, q in list(vt.items())+[(k, cuoi(k, t1-t0)) for k in vt]:
                    if k in vai or A[k].get('cuoi') in vai or k in [A[j].get('cuoi') for j in vai]: continue
                    s = L-p; z = np.clip((q-p)@s/max(s@s, 1e-6), 0, 1); d = np.linalg.norm(p+s*z-q); r = .42*CAO.get(A[k]['ma'], 1.)
                    if d < r and z > .12: x += 3
                    if np.linalg.norm(L-q) < .9: x += 3
                    D_ = np.linalg.norm(s); w = -s/max(D_, 1e-6); sau = (q-L)@w; ben = abs((q-L)@np.array([-w[1], w[0]]))  # người khác thò vào sát ống kính
                    if .2 < sau < D_-.45 and ben-.40*CAO.get(A[k]['ma'], 1.) < sau*.20: x += 1.6
            return x
        def chon(vai, lo, o, t0, t1, lan=0):
            goc = o.get('goc'); h = float(o['h'][0]) if 'h' in o else (CAO.get(A[vai[0]]['ma'], 1.) if A[vai[0]]['ma'] in CAO else 1.); xa = float(o['xa'][0]) if 'xa' in o else 1.; y0 = yaw[vai[0]]; gs = [float(goc[0])] if goc else [max(min(y0, 1.3), -1.3)*k for k in (.6, .2, 1., -.3)] if abs(y0) < 2 else [y0, y0*.7, 0]
            if len(vai) > 1:
                P = np.array([vt[k] for k in vai]); rong = np.ptp(P[:, 0])+1.1; gs = gs if goc else [0., .25, -.25]; xa = xa if 'xa' in o else max(1., rong/2.15)
            if o.get('cam'): ds = [o['cam'][0]]
            else: i = 0 if lo is NOI else 1; ds = [lo[(dem[i]+j) % len(lo)] for j in range(len(lo))]; ds = [m for m in ds if m != truoc[0]] or ds
            if len(vai) > 1 and not o.get('cam'): ds = ['MQ049']
            b = min(((che(vai, m, g, xa, h, t0, t1), j*.35+i*.5, m, g) for j, m in enumerate(ds) for i, g in enumerate(gs)))
            if b[0] >= 1.5 and o.get('cam') and len(vai) == 1 and lo is NOI and not goc: b = min([b]+[(che(vai, m, g, xa, h, t0, t1), 1+j*.35+abs(g)*.2, m, g) for j, m in enumerate(['MQ014', 'MQ019', 'MQ007', 'MQ005']) for g in (0., y0*.5, y0, -y0*.6, y0*1.5)])
            if 1: pass
            dem[0 if lo is NOI else 1] += 1; truoc[0] = b[2]
            if b[0] >= 3: canh_bao.append(f'cảnh {ci+1} t={t0:.1f}: máy {b[2]} có thể bị che')
            s = dict(t=[round(t0, 3), round(t1, 3)], ma=b[2], vai=vai, huong=round(b[3], 3))
            if xa != 1: s['xa'] = round(xa, 3)
            if A[vai[0]]['ma'] in CAO or 'h' in o: s['h'] = h
            if 'lens' in o: s['lens'] = float(o['lens'][0])
            if 'codinh' in o: s['co_dinh'] = 1
            if 'lech' in o: s['lech'] = json.loads(o['lech'][0])
            may.append(s)
        for ni, n in enumerate(C['nhip']):
            o = n['o']; dl = giay(n['id'], n['loi']) if n['loi'] else n['dai']; ng = float(o['nghi'][0]) if 'nghi' in o else (.24 if n['loi'] else 0.); t1 = t+dl+ng
            for q in n['dien']: q[0] in A and dat(q[0], q[1:], t)  # người nói ngoài khung hình thì chỉ có tiếng
            for k in list(o):
                if re.match(r'(NV|gc)\w*$', k) and k in A:
                    for v in o[k]: x = v.split('/'); tr = 0.; (x[-1][0] == '@') and (tr := float(x.pop()[1:])); dat(k, x, t+tr)
            if n['loi']:
                (A[n['ai']]['thoai'] if n['ai'] in A else C.setdefault('ke', [])).append(dict(id=n['id'], t=round(t, 3), loi=n['loi']))
            di(t, t+min(dl*.5, 1.2)); vai = o['vai'][0].split('+') if 'vai' in o else [n['ai']] if n['ai'] in A else [n['dien'][0][0]] if n['dien'] else list(A)
            lo = NOI if n['ai'] in A else RONG
            if 'cat' in o or (dl > 4.3 and 'cam' not in o and 'vai' not in o and n['ai'] in A):  # câu dài: cắt sang người nghe rồi trở lại
                ng_ = o['cat'][0].split('+') if 'cat' in o else [min((k for k in A if k != n['ai']), key=lambda k: np.linalg.norm(vt[k]-vt[n['ai']]))] if len(A) > 1 else vai
                m = t+dl*(.55 if 'cat' in o or len(A) > 1 else .5); chon(vai, lo, o, t, m); chon(ng_, NOI, {}, m, t1)
            else: chon(vai, lo, o, t, t1)
            for v in o.get('fx', []):
                for w in v.split('+'):
                    m, _, r = w.partition('@'); r, _, tre = r.partition('>'); tf = t+(float(tre) if tre else .05); e = dict(ma=m, t=round(tf, 3))
                    if r and re.match(r'-?[\d.]+,', r): e['o'] = [float(x) for x in r.split(',')]; e['o'][1] += dy
                    else: k, _, x = (r or n['ai']).partition('.'); e['theo'] = [k, x or 'head', list(DAU.get(m, (0, 0, .4)))]; e['het'] = round(t1, 3)
                    if m in ('KX016', 'KX018', 'KX021', 'KX014', 'KX073', 'KX100'): e['het'] = round(t1, 3)
                    fx.append(e); (m in TIENG) and sfx.append([TIENG[m][0], round(tf, 3), TIENG[m][1]])
            for v in o.get('sfx', []):
                for w in v.split('+'): m = re.match(r'(SFX\d+)(?::([\d.]+))?(?:>([\d.]+))?', w); sfx.append([m[1], round(t+float(m[3] or 0), 3), float(m[2] or .5)])
            for v in o.get('vat', []):  # vat=TUI@x,y,z[,k][>trễ][~x,y,z,giây][!]
                for w in v.split('+'):
                    m = re.match(r'(\w+)@([-\d.,]+)(?:>([\d.]+))?(?:~([-\d.,]+))?(!?)$', w); q = [float(x) for x in m[2].split(',')]; q[1] += dy; e = dict(ma=m[1], o=q[:3], k=q[3] if len(q) > 3 else 1., t=round(t+float(m[3] or 0), 3)); r = [float(x) for x in m[4].split(',')] if m[4] else None
                    if r: r[1] += dy; e['den'] = r[:3]; e['tg'] = r[3]
                    if m[5]: e['het'] = round(t1, 3)
                    tinh = [v_ for v_ in vat if v_['ma'] == e['ma'] and v_['t'] < e['t']-.01 and 'den' not in v_ and 'het' not in v_] if 'den' not in e else []
                    if any(v_['o'] == e['o'] and v_.get('k') == e.get('k') for v_ in tinh) and 'het' not in e: continue  # đã đứng sẵn đúng chỗ ấy: khai lại là hai khối trùng nhau, quay ra mảng đen
                    if len(tinh) == 1: tinh[0]['het'] = e['t']  # cùng món, chỗ mới: cất cái cũ
                    vat.append(e)
            for v in o.get('rung', []): rung.append([round(t+float(v.split(',')[0]), 3), .45, float((v.split(',')+['.03'])[1])])
            di(t+min(dl*.5, 1.2), t1); t = t1
        t += float(C['o'].get('duoi', .15)); may[-1]['t'][1] = round(t, 3); may[0]['t'][0] = 0.
        for k, a in A.items():
            xa_ = float(np.linalg.norm(vt[k]-np.array(a['o'][:2])))
            if xa_ > 3.4 and (ma, ci, k) not in HE: HE[ma, ci, k] = round(3./xa_, 3); lam_lai.append(k)  # chạy quá mép sân: thu bước chân lại
            for i, e in enumerate(a['dien']):
                z = a['dien'][i+1][0] if i+1 < len(a['dien']) else t; tc = (e[2] if len(e) > 2 else {}).get('toc', 1.)
                if e[1] in BUOC or e[1] in CHAY:
                    x = e[0]
                    while x < z-.4: sfx.append(['SFX007' if e[1] in CHAY else 'SFX001', round(x, 3), .24]); x += 1.95
            for k in ('nhin', 'thoai'): (not a[k]) and a.pop(k)
        K = dict(ma=f'{ma}_{ci+1:02d}', ten=T['ten'], boi_canh=C['bc'], dai=round(math.ceil(t*FPS)/FPS, 4), vai=list(A.values()), may=may, ky_xao=fx, sfx=sfx, rung=rung, vat=vat, ke=C.get('ke', []), nhac=[C['o'].get('nhac', 'NH001'), 0])
        if C['bc'] in ('BC48', 'BC57', 'BC05', 'BC70'): C['o'].setdefault('troi', 'ngay')  # trời chiều của các cảnh này làm nền đất quá tối
        if C['o'].get('troi') == 'hoang_hon' and C['bc'] in ('BC48', 'BC57', 'BC05'): C['o']['troi'] = 'binh_minh'
        for k in ('troi', 'bu'): (k in C['o']) and K.__setitem__(k, C['o'][k] if k == 'troi' else float(C['o'][k]))
        may[-1]['t'][1] = K['dai']+.01; json.dump(K, open(f'{D}/{ci+1:02d}.json', 'w'), ensure_ascii=False, indent=1); tong += K['dai']
    if lam_lai: return dung(ma)
    n = sum(len(re.findall(r'\w+', x['loi'])) for c in T['canh'] for x in c['nhip'] if x['loi']); L = sum(giay(x['id']) for c in T['canh'] for x in c['nhip'] if x['loi'])
    print(f"{ma} {T['ten']}: {len(T['canh'])} cảnh, {tong:.1f} giây, {n} chữ, lời chiếm {L/tong:.0%}, {sum(len(json.load(open(f))['may']) for f in glob.glob(D+'/*.json'))} góc máy"); [print('  !', x) for x in canh_bao]
    return tong
def giao(a, e):
    if a['ma'] in ('NV01', 'NV14') and e[1] not in HAITAY and not e[1].startswith('VT'): (len(e) < 3) and e.append({}); e[2].update(CAM_GIAO)
def quay(ma, canh, ra, khung=None, tu=0, den=None, w=414, h=736, spp=7):
    from kq import film; wavs(); v = {os.path.basename(f)[:-4]: f for f in glob.glob(G+'/audio/thoai/tap/wav/*.wav')}
    return film.run(f'{G}/san_xuat/canh/{ma}/{canh:02d}.json', f'{ra}/{ma}/{canh:02d}', v, tu, den, FPS, w, h, spp, khung)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('lenh'); p.add_argument('ma'); p.add_argument('--canh', type=int, default=0); p.add_argument('--ra', default='/home/claude/khung'); p.add_argument('--khung', default=''); p.add_argument('--tu', type=int, default=0); p.add_argument('--den', type=int); p.add_argument('--w', type=int, default=540); p.add_argument('--h', type=int, default=960); p.add_argument('--spp', type=int, default=4); a = p.parse_args()
    if a.lenh == 'dung': dung(a.ma)
    elif a.lenh == 'loi': [print(json.dumps(dict(id=n['id'], voice=GIONG[n['ai']][0], cao=GIONG[n['ai']][1], text=n['loi']), ensure_ascii=False)) for c in doc(a.ma)['canh'] for n in c['nhip'] if n['loi']]
    elif a.lenh == 'quay':
        for c in ([a.canh] if a.canh else range(1, len(glob.glob(f'{G}/san_xuat/canh/{a.ma}/*.json'))+1)): quay(a.ma, c, a.ra, set(map(int, a.khung.split(','))) if a.khung else None, a.tu, a.den, a.w, a.h, a.spp)
    else: import tap_ghep; getattr(tap_ghep, a.lenh)(a.ma, a.ra)
