"""40 bản nhạc nền nguyên bản, nhạc cụ tổng hợp, lặp liền mạch. Giai điệu sinh từ động cơ (motif) viết tay cho từng bài."""
from .syn import *
from .sfx import drum, gong, ring_, modes, thud
PI = np.pi; SC = {'cung': (0, 2, 4, 7, 9), 'thuong': (0, 2, 5, 7, 10), 'giac': (0, 3, 5, 8, 10), 'chuy': (0, 2, 5, 7, 9), 'vu': (0, 3, 5, 7, 10), 'oan': (0, 3, 5, 6, 10)}
hz = lambda m: 440*2**((m-69)/12)
def deg(sc, root, n): s = SC[sc]; return root+12*(n//5)+s[n % 5]
def erhu(f, d, r): t = T(d); v = 1+.007*np.sin(2*PI*5.6*t)*np.minimum(t*3, 1); g = 1-.05*np.exp(-t*18); ph = 2*PI*np.cumsum(f*v*g)/SR; x = sum(np.sin(k*ph)*a for k, a in zip(range(1, 13), (1, .9, .7, .75, .4, .35, .22, .18, .12, .1, .06, .05))); return (bp(x, 250, 5200)+.05*bp(nz(d, r), 1500, 6000))*np.minimum(t/.07, 1)*np.minimum((d-t)/.09, 1).clip(0)*.34
def flute(f, d, r): t = T(d); v = 1+.006*np.sin(2*PI*5.1*t+.4)*np.minimum(t*2.5, 1); ph = 2*PI*np.cumsum(f*v)/SR; x = np.sin(ph)+.38*np.sin(2*ph)+.18*np.sin(3*ph)+.07*np.sin(4*ph); return (x+.22*bp(nz(d, r), f*.9, f*3.2))*np.minimum(t/.05, 1)*np.minimum((d-t)/.07, 1).clip(0)*.30
def zheng(f, d, r): return pluck(f, max(d, 1.5), r, .62, .9975)*.75
def pipa(f, d, r): return pluck(f, max(min(d, .9), .5), r, .85, .990)*.75
def xiao(f, d, r): return lp(flute(f, d, r), 1500)*1.2
def suona(f, d, r): t = T(d); ph = 2*PI*np.cumsum(f*(1+.008*np.sin(2*PI*6*t)))/SR; x = sum(np.sin(k*ph)/k**.35 for k in range(1, 15)); return bp(x, 700, 4800)*np.minimum(t/.03, 1)*np.minimum((d-t)/.05, 1).clip(0)*.12
def pad(f, d, r): t = T(d); return sum(np.sin(2*PI*f*q*t+i)+.3*np.sin(4*PI*f*q*t) for i, q in enumerate((.997, 1, 1.003)))*np.sin(np.linspace(0, PI, len(t)))**.5*.10
IN = dict(erhu=erhu, sao=flute, tranh=zheng, tyba=pipa, tieu=xiao, ken=suona)
# mã, tên, tính chất, thang, gốc, bpm, dẫn, đệm, motif (bậc, phách), trống, nhịp đệm
S_ = [
('Tiểu Tốt lên đường', 'hai', 'cung', 62, 112, 'tyba', 'tranh', [(5, .5), (6, .5), (7, 1), (5, .5), (4, .5), (2, 1)], 'hai', 'nay'), ('Mùi bánh bao', 'hai', 'chuy', 64, 104, 'sao', 'tyba', [(7, 1), (6, .5), (5, .5), (7, .5), (8, .5), (6, 1)], 'nhe', 'nay'),
('Pháo Đại Ca nổi nóng', 'hai', 'vu', 57, 126, 'ken', 'tyba', [(5, .5), (5, .5), (7, .5), (5, .5), (8, 1), (7, 1)], 'tran', 'don'), ('Gà Hạt Tiêu không sợ ai', 'hai', 'cung', 67, 138, 'tyba', 'tyba', [(9, .25), (9, .25), (8, .5), (7, .5), (9, .5), (5, 1), (6, 1)], 'hai', 'nay'),
('Quan đếm tiền', 'hai', 'thuong', 60, 96, 'tyba', 'tranh', [(4, .5), (5, .25), (4, .25), (2, .5), (4, .5), (5, 1), (7, 1)], 'go', 'nay'), ('Rón rén trong ngõ', 'hai', 'giac', 55, 88, 'tieu', 'tyba', [(5, .5), (0, .5), (6, .5), (0, .5), (7, .5), (6, .5), (5, 1)], 'go', 'thua'),
('Cả thành cấm đi lùi', 'hai', 'chuy', 59, 118, 'ken', 'tranh', [(5, .5), (7, .5), (8, .5), (7, .5), (5, .5), (4, .5), (5, 1)], 'tran', 'nay'), ('Bà mối vào nhà', 'hai', 'cung', 65, 120, 'erhu', 'tyba', [(7, .5), (8, .5), (9, .5), (8, .5), (7, .5), (5, .5), (6, 1)], 'nhe', 'nay'),
('Chợ sớm', 'doi_thuong', 'chuy', 62, 100, 'sao', 'tranh', [(5, 1), (7, .5), (6, .5), (5, .5), (4, .5), (2, 1)], 'nhe', 'rai'), ('Tửu quán đông khách', 'doi_thuong', 'cung', 60, 116, 'tyba', 'tranh', [(5, .5), (4, .5), (5, .5), (7, .5), (9, 1), (7, 1)], 'hai', 'don'),
('Phố nghề chiều', 'doi_thuong', 'vu', 62, 86, 'tranh', 'tranh', [(7, 1), (5, .5), (4, .5), (5, 2)], 'khong', 'rai'), ('Bến đò buổi sáng', 'doi_thuong', 'chuy', 57, 76, 'sao', 'tranh', [(7, 1.5), (8, .5), (7, 1), (5, 1)], 'khong', 'rai'),
('Học viện cờ', 'doi_thuong', 'thuong', 60, 72, 'tranh', 'tranh', [(5, 1), (7, 1), (8, .5), (7, .5), (5, 1)], 'go', 'rai'), ('Đêm khách điếm', 'doi_thuong', 'giac', 57, 66, 'tieu', 'tranh', [(7, 2), (6, 1), (5, 1)], 'khong', 'rai'),
('Trẻ con đá cầu', 'doi_thuong', 'cung', 69, 132, 'sao', 'tyba', [(5, .5), (6, .5), (5, .5), (7, .5), (6, .5), (5, .5), (4, 1)], 'nhe', 'nay'), ('Mưa trên mái ngói', 'doi_thuong', 'vu', 59, 70, 'erhu', 'tranh', [(7, 1.5), (5, .5), (6, 1), (4, 1)], 'khong', 'rai'),
('Thiết triều', 'trieu_dinh', 'cung', 55, 66, 'ken', 'tranh', [(5, 1), (7, 1), (9, 1), (7, 1)], 'le', 'thua'), ('Hoàng đế chín điện', 'trieu_dinh', 'chuy', 57, 84, 'ken', 'tyba', [(5, 1), (5, .5), (7, .5), (8, 1), (7, 1)], 'le', 'nay'),
('Sĩ bày mưu', 'trieu_dinh', 'oan', 57, 78, 'tieu', 'tyba', [(5, .5), (6, .5), (7, 1), (6, .5), (4, .5), (5, 1)], 'go', 'thua'), ('Sứ giả đọc chiếu', 'trieu_dinh', 'cung', 60, 104, 'ken', 'tranh', [(5, .5), (5, .5), (9, 1), (8, .5), (7, .5), (9, 1)], 'le', 'don'),
('Hai vua đối mặt', 'trieu_dinh', 'giac', 50, 70, 'erhu', 'tranh', [(5, 2), (8, 1), (7, 1)], 'tran_cham', 'thua'), ('Vườn thượng uyển', 'trieu_dinh', 'chuy', 64, 74, 'sao', 'tranh', [(7, 1), (8, .5), (9, .5), (7, 1), (6, 1)], 'khong', 'rai'),
('Trống trận Sở Hà', 'chien_truong', 'vu', 50, 120, 'ken', 'tyba', [(5, .5), (5, .5), (8, 1), (7, .5), (5, .5), (4, 1)], 'tran', 'don'), ('Chiến xa xuất kích', 'chien_truong', 'vu', 52, 144, 'erhu', 'tyba', [(5, .5), (7, .5), (8, .5), (7, .5), (10, 1), (8, 1)], 'tran', 'don'),
('Kỵ binh vượt gió', 'chien_truong', 'giac', 55, 150, 'erhu', 'tyba', [(5, .75), (5, .25), (7, .5), (8, .5), (7, 1), (5, 1)], 'phi', 'don'), ('Chiếu tướng', 'chien_truong', 'oan', 50, 128, 'ken', 'tyba', [(5, .5), (6, .5), (5, .5), (8, .5), (7, 2)], 'tran', 'don'),
('Thế trận giằng co', 'chien_truong', 'giac', 48, 92, 'tieu', 'tyba', [(5, 1), (6, 1), (5, 1), (3, 1)], 'tran_cham', 'don'), ('Tượng canh bờ sông', 'chien_truong', 'thuong', 45, 80, 'ken', 'tranh', [(5, 1), (4, .5), (5, .5), (7, 2)], 'tran_cham', 'thua'),
('Khải hoàn', 'chien_truong', 'cung', 60, 122, 'ken', 'tranh', [(5, .5), (7, .5), (9, 1), (10, .5), (9, .5), (7, 1)], 'tran', 'nay'), ('Trúc Diệp độc hành', 'kiem_hiep', 'vu', 57, 82, 'sao', 'tranh', [(7, 1.5), (8, .5), (10, 1), (8, 1)], 'khong', 'rai'),
('Tử Y trên mái nhà', 'kiem_hiep', 'giac', 54, 134, 'tyba', 'tyba', [(5, .25), (6, .25), (7, .5), (5, .5), (8, .5), (7, 1), (6, 1)], 'phi', 'don'), ('Rừng trúc quyết đấu', 'kiem_hiep', 'oan', 55, 108, 'sao', 'tranh', [(5, .5), (7, .5), (8, 1), (6, .5), (5, .5), (7, 1)], 'tran_cham', 'don'),
('Kiếm khách uống rượu', 'kiem_hiep', 'thuong', 55, 68, 'erhu', 'tranh', [(7, 1.5), (5, .5), (4, 1), (5, 1)], 'khong', 'rai'), ('Tiểu Tốt nhớ nhà', 'cam_xuc', 'vu', 57, 62, 'erhu', 'tranh', [(7, 2), (8, 1), (6, .5), (5, .5)], 'khong', 'rai'),
('Tượng bên sông ngóng người', 'cam_xuc', 'oan', 52, 58, 'tieu', 'tranh', [(7, 2), (5, 1), (6, 1)], 'khong', 'rai'), ('Đám cưới Pháo', 'cam_xuc', 'cung', 65, 128, 'ken', 'tyba', [(9, .5), (8, .5), (9, .5), (7, .5), (5, .5), (7, .5), (8, 1)], 'hai', 'nay'),
('Bàn tay trên trời', 'vien_tuong', 'giac', 45, 60, 'tieu', 'tranh', [(5, 2), (6, 2)], 'vu_tru', 'thua'), ('Ván cờ nghìn năm', 'vien_tuong', 'thuong', 50, 64, 'tranh', 'tranh', [(7, 1), (10, 1), (9, 1), (5, 1)], 'vu_tru', 'rai'),
('Thời gian đi lùi', 'vien_tuong', 'oan', 57, 90, 'tranh', 'tyba', [(10, .5), (8, .5), (7, .5), (6, .5), (5, 1), (3, 1)], 'vu_tru', 'rai'), ('Tận cùng thiên hạ', 'vien_tuong', 'cung', 57, 84, 'sao', 'tranh', [(5, 1), (7, 1), (9, 1), (10, .5), (9, .5)], 'le', 'rai')]
def song(i):
    nm, grp, sc, root, bpm, lead, acc, mo, dr, st = S_[i]; r = np.random.default_rng(1000+i*17); b = 60/bpm; bars = 16 if bpm > 95 else (12 if bpm > 74 else 8); N = bars*4; D = N*b; n = int(D*SR); buf = np.zeros(n+6*SR); 
    def put(t, x, g=1.): k = max(int(t*SR), 0); m = min(len(x), len(buf)-k); buf[k:k+m] += x[:m]*g
    prog = [0, 3, 4, 0] if i % 3 == 0 else ([0, 2, 3, 4] if i % 3 == 1 else [0, 4, 2, 3]); md = sum(d for _, d in mo)
    # câu nhạc: A A' B A''
    t = 0.; sec = 0
    while t < N-1e-6:
        f = t/N; form = 0 if f < .25 else (1 if f < .5 else (2 if f < .75 else 3)); k = int(t//md); tr = [0, 0, 2, 0][form]+([0, 1, -1, 0][k % 4] if form != 0 or k % 2 else 0); m = mo if form != 2 else mo[::-1]
        for j, (d, q) in enumerate(m):
            if t+q > N+1e-6: q = N-t
            if q <= 0: break
            last = j == len(m)-1; dd = d+tr if d else None
            if form == 3 and k % 2 and j == 1 and d: dd += 1
            if d and not (form == 1 and last and k % 2 and False):
                note = deg(sc, root, dd); g = .85+.15*(abs(t % 4) < .01); put(t*b+r.normal(0, .004)+.005, IN[lead](hz(note), max(q*b*.96, .10), r), g)
                if lead in ('erhu', 'sao', 'tieu') and q >= 1 and r.random() < .5: put(t*b+.005, IN[lead](hz(deg(sc, root, dd+1)), .07, r), .5)
            t += q
    for bar in range(bars):
        c = prog[(bar//(1 if bars > 8 else 1)) % 4]; ch = [deg(sc, root-12, c+q) for q in (0, 2, 3, 5)]; T0 = bar*4*b; put(T0, pluck(hz(deg(sc, root-24, c)) if root > 52 else hz(deg(sc, root-12, c)), 2.2, r, .3, .998), .75)
        if st == 'nay': [put(T0+q*b, IN[acc](hz(ch[(int(q*2)) % 4]), .4, r), .42) for q in (.5, 1.5, 2.5, 3.5)]; put(T0+2*b, pluck(hz(ch[0]-12) if ch[0] > 48 else hz(ch[0]), 1., r, .3), .5)
        elif st == 'rai': [put(T0+q*b*.5+r.normal(0, .006)+.007, IN[acc](hz(ch[[0, 1, 2, 3, 2, 1, 2, 3][q]]), 1.4, r), .30) for q in range(8)]
        elif st == 'don': [put(T0+q*b*.5, IN[acc](hz(ch[[0, 0, 2, 0, 1, 0, 2, 3][q]]), .3, r), .40 if q % 2 else .52) for q in range(8)]
        elif st == 'thua': [put(T0+q*b, IN[acc](hz(ch[k]), 1.6, r), .42) for k, q in ((1, 0), (2, 2.5))]
        if grp in ('trieu_dinh', 'vien_tuong', 'cam_xuc', 'chien_truong', 'kiem_hiep') or st == 'rai': [put(T0, pad(hz(q), 4*b*1.15, r), .55) for q in (ch[0], ch[1])]
        wb = lambda f=1100: modes(.10, [f, f*1.7], [.016, .010], [1, .5], r)*.35
        if dr == 'hai': [put(T0+q*b, wb(900 if q % 2 else 1300)) for q in (0, .5, 1, 2, 2.5, 3)]; put(T0+1.5*b, drum(r, 120, .3), .16); (bar % 4 == 3) and put(T0+3*b, ring_(r, 820, .8, (1, 1.5, 2.6), .18), .16)
        elif dr == 'nhe': [put(T0+q*b, wb(1200)) for q in (0, 1.5, 2)]; put(T0+3*b, drum(r, 140, .3), .13)
        elif dr == 'go': [put(T0+q*b, wb(1000 if q == 0 else 1500), .9) for q in (0, 2, 3.5)]
        elif dr == 'tran': [put(T0+q*b, drum(r, 62 if q in (0, 2) else 88, .6), .42 if q in (0, 2) else .24) for q in (0, .75, 1.5, 2, 2.75, 3, 3.5)]; (bar % 4 == 0) and put(T0, gong(r, 120, 2.5), .16)
        elif dr == 'tran_cham': [put(T0+q*b, drum(r, 56, .9), g) for q, g in ((0, .45), (2.5, .25), (3, .33))]; (bar % 4 == 0) and put(T0, gong(r, 90, 3.5), .16)
        elif dr == 'phi': [put(T0+q*b, drum(r, 95 if q % 1 else 70, .3), .34 if q % 1 == 0 else .18) for q in (0, .5, .75, 1, 1.5, 1.75, 2, 2.5, 2.75, 3, 3.5, 3.75)]
        elif dr == 'le': put(T0, drum(r, 58, 1.), .42); put(T0+2*b, ring_(r, 392, 2., (.5, 1, 1.2, 1.5, 2), .7), .14); (bar % 4 == 0) and put(T0, gong(r, 85, 4.), .20)
        elif dr == 'vu_tru': put(T0+b*(bar % 3), ring_(r, hz(ch[3]+24), 2.6, (1, 2.01, 3.02), .8), .10); (bar % 2 == 0) and put(T0, gong(r, 60, 4.), .20)
    w = rev(buf, 1.5, .22, np.random.default_rng(i)); x = w[:n].copy(); tail = w[n:]; q = min(len(tail), n); x[:q] += tail[:q]  # đuôi vang gập về đầu nên lặp liền
    x = hp(np.concatenate([x[-SR:], x]), 35)[SR:]; y = np.tanh(x/np.abs(x).max()*1.25); q = 96; w_ = np.linspace(0, 1, q)**2; y[-q:] = y[-q:]*(1-w_)+y[0]*w_; return y, dict(ten=nm, nhom=grp, thang=sc, bpm=bpm, dan=lead, dem=acc, dai=round(D, 3))
