"""60 biểu cảm, khẩu hình theo âm tiếng Việt và chớp mắt."""
import re, unicodedata, math
import numpy as np
T, P = 'T', 'P'
def b(n, v, w=None): return {f'{n}_T': v, f'{n}_P': v if w is None else w}
def e(*d): o = {}; [o.update(x) for x in d]; return o
EX = {
'BC01': ('Bình thản', e({'m_cuoi': .15})), 'BC02': ('Mỉm cười', e({'m_cuoi': .8}, b('b_len', .2))), 'BC03': ('Cười lớn', e({'m_cuoi_to': 1}, b('l_vui', 1), b('b_len', .5))), 'BC04': ('Cười ranh mãnh', e({'m_nhech': 1}, b('l_35', .9), {'b_len_T': .8, 'b_gian_P': .7, 'g_trai': .6})), 'BC05': ('Cười nhe răng', e({'m_cuoi_rang': 1}, b('l_nheo', .6), b('b_len', .2))),
'BC06': ('Tức giận', e({'m_gian': 1}, b('b_gian', 1), b('l_gian', .9))), 'BC07': ('Quát tháo', e({'m_het': 1}, b('b_gian', 1), b('l_gian', .7))), 'BC08': ('Bực mình mím môi', e({'v_bmp': 1, 'm_meu': .5}, b('b_gian', .8), b('l_35', .7))), 'BC09': ('Buồn', e({'m_meu': .9}, b('b_buon', 1), b('l_buon', .9), {'g_xuong': .5})), 'BC10': ('Khóc', e({'m_khoc': 1}, b('b_buon', 1), b('l_nheo', 1))),
'BC11': ('Khóc nhắm mắt', e({'m_khoc': 1.1}, b('b_buon', 1.1), b('l_100', 1))), 'BC12': ('Ngạc nhiên', e({'m_o': 1}, b('b_len', 1), b('l_mo', 1))), 'BC13': ('Sửng sốt há hốc', e({'v_a': 1.1}, b('b_len', 1.3), b('l_mo', 1))), 'BC14': ('Sợ hãi', e({'m_so': 1}, b('b_buon', 1), b('b_len', .5), b('l_mo', 1))), 'BC15': ('Lo lắng', e({'m_meu': .5, 'v_uw': .3}, b('b_buon', .8), {'g_phai': .4})),
'BC16': ('Nghi ngờ', e({'m_nhech': .3, 'v_bmp': .5}, {'l_70_T': .7, 'l_35_P': .5, 'b_len_P': 1, 'b_xuong_T': 1})), 'BC17': ('Khinh khỉnh', e({'m_nhech': .5}, b('l_70', .8), b('b_len', .5), {'g_xuong': .5})), 'BC18': ('Buồn ngủ', e({}, b('l_70', 1), b('b_xuong', .3))), 'BC19': ('Ngủ say', e({'v_u': .4}, b('l_100', 1))), 'BC20': ('Ngáp', e({'v_o': 1.25}, b('l_100', 1), b('b_len', .8))),
'BC21': ('Đau điếng', e({'m_gian': .9}, b('l_nheo', 1), b('b_gian', .6), b('b_buon', .4))), 'BC22': ('Đắc ý', e({'m_cuoi': 1.1}, b('l_100', 1), b('b_len', .8))), 'BC23': ('Háo hức', e({'m_cuoi_to': .8}, b('l_mo', 1), b('b_len', .8))), 'BC24': ('Thèm ăn', e({'m_cuoi_to': .5}, b('l_mo', 1), b('b_len', .6), {'g_xuong': .7})), 'BC25': ('Nhai trái', e({'m_nhai_t': .8}, b('l_35', .4))),
'BC26': ('Nhai phải', e({'m_nhai_p': .8}, b('l_35', .4))), 'BC27': ('Phồng hai má', e({'m_phong': 1}, b('b_gian', .3))), 'BC28': ('Chu môi huýt sáo', e({'m_chu': 1}, b('b_len', .5), {'g_len': .5})), 'BC29': ('Nháy mắt trái', e({'m_cuoi': .9, 'l_100_T': 1, 'b_xuong_T': .5, 'b_len_P': .6})), 'BC30': ('Nháy mắt phải', e({'m_cuoi': .9, 'l_100_P': 1, 'b_xuong_P': .5, 'b_len_T': .6})),
'BC31': ('Liếc trái', e({'g_trai': 1}, b('l_35', .7))), 'BC32': ('Liếc phải', e({'g_phai': 1}, b('l_35', .7))), 'BC33': ('Ngước lên', e({'g_len': 1}, b('b_len', .7))), 'BC34': ('Nhìn xuống', e({'g_xuong': 1}, b('l_35', .7))), 'BC35': ('Đảo mắt chán nản', e({'g_len': 1, 'g_trai': .4, 'm_meu': .3}, b('l_35', .6))),
'BC36': ('Xấu hổ', e({'m_nhech': .3, 'v_uw': .4, 'g_xuong': .8, 'g_phai': .5}, b('b_buon', .7), b('l_35', .5))), 'BC37': ('Van nài', e({'m_meu': .4}, b('b_buon', 1.1), b('l_mo', 1), {'g_len': .4})), 'BC38': ('Quyết tâm', e({'v_bmp': .8, 'm_cuoi': .2}, b('b_gian', .9), b('l_35', .5))), 'BC39': ('Nghiến răng', e({'m_gian': .8}, b('b_gian', 1), b('l_nheo', .6))), 'BC40': ('Hăm dọa', e({'m_gian': .4, 'm_nhech': .3}, b('b_gian', 1.1), b('l_70', .7))),
'BC41': ('Bối rối', e({'m_nhech': .3, 'v_ow': .3, 'b_len_T': 1, 'b_buon_P': .8}, {'g_len': .3})), 'BC42': ('Choáng váng', e({'v_ow': .7}, {'l_70_T': .9, 'l_35_P': .3, 'g_phai': .3, 'b_len_P': .7})), 'BC43': ('Hoảng loạn la hét', e({'m_het': 1.1}, b('b_buon', 1), b('l_mo', 1))), 'BC44': ('Thở phào', e({'v_oo': .6}, b('l_100', 1), b('b_buon', .5))), 'BC45': ('Cảm động', e({'m_cuoi': .6, 'm_meu': .3}, b('b_buon', 1), b('l_buon', .5))),
'BC46': ('Ghê tởm', e({'m_gian': .4, 'm_meu': .7}, b('l_nheo', .8), b('b_gian', .5))), 'BC47': ('Kiêu ngạo', e({'m_cuoi': .4}, b('l_70', .6), b('b_len', .9))), 'BC48': ('Tính toán', e({'m_nhech': .6, 'g_len': .6, 'g_phai': .6}, {'l_35_T': .6, 'b_len_T': .7})), 'BC49': ('Nịnh nọt', e({'m_cuoi_rang': .9}, b('l_vui', 1), b('b_buon', .5))), 'BC50': ('Lạnh lùng', e({'v_bmp': .3}, b('l_35', 1), b('b_xuong', .6))),
'BC51': ('Cười ra nước mắt', e({'m_cuoi_to': 1.1}, b('l_vui', 1), b('b_buon', .8))), 'BC52': ('Gượng cười', e({'m_cuoi_rang': .7}, b('b_buon', .9), b('l_mo', .5))), 'BC53': ('Mơ mộng', e({'m_cuoi': .7, 'g_len': .7, 'g_trai': .5}, b('l_35', .5), b('b_len', .5))), 'BC54': ('Hối lỗi', e({'m_meu': .6, 'g_xuong': 1}, b('b_buon', 1), b('l_35', .5))), 'BC55': ('Thách thức', e({'m_nhech': .9, 'b_gian_T': .9, 'b_len_P': .9, 'l_35_T': .7})),
'BC56': ('Tập trung nheo mắt', e({'m_nhech': .2, 'l_100_T': 1, 'l_nheo_P': .7, 'b_xuong_T': .6})), 'BC57': ('Tham lam', e({'m_cuoi_rang': 1}, b('b_gian', .6), b('l_mo', .8))), 'BC58': ('Uất ức', e({'m_phong': .5, 'm_meu': .7}, b('b_gian', .5), b('b_buon', .5), b('l_nheo', .4))), 'BC59': ('Tỉnh ngộ', e({'m_o': .6, 'g_len': .4}, b('b_len', 1.2), b('l_mo', 1))), 'BC60': ('Thỏa mãn', e({'m_cuoi': 1}, b('l_vui', 1), b('b_len', .3)))}
VOW = [('oo', 'v_oo'), ('ươ', 'v_uw'), ('uô', 'v_oo'), ('iê', 'v_i'), ('yê', 'v_i'), ('oa', 'v_a'), ('oe', 'v_e'), ('uy', 'v_i'), ('a', 'v_a'), ('ă', 'v_a'), ('â', 'v_aw'), ('e', 'v_e'), ('ê', 'v_ee'), ('i', 'v_i'), ('y', 'v_i'), ('o', 'v_o'), ('ô', 'v_oo'), ('ơ', 'v_ow'), ('u', 'v_u'), ('ư', 'v_uw')]
ONS = [('ngh', 'v_kg'), ('ng', 'v_kg'), ('nh', 'v_nh'), ('ch', 'v_ch'), ('tr', 'v_ch'), ('ph', 'v_fv'), ('th', 'v_tdn'), ('kh', 'v_h'), ('gi', 'v_sx'), ('gh', 'v_kg'), ('qu', 'v_u'), ('b', 'v_bmp'), ('m', 'v_bmp'), ('p', 'v_bmp'), ('v', 'v_fv'), ('l', 'v_l'), ('t', 'v_tdn'), ('đ', 'v_tdn'), ('d', 'v_sx'), ('n', 'v_tdn'), ('s', 'v_sx'), ('x', 'v_sx'), ('r', 'v_sx'), ('c', 'v_kg'), ('k', 'v_kg'), ('g', 'v_kg'), ('h', 'v_h')]
def plain(w):
    """bỏ thanh, giữ mũ và móc"""
    o = ''
    for ch in unicodedata.normalize('NFD', w.lower()):
        if ch in '\u0300\u0301\u0303\u0309\u0323': continue
        o += ch
    return unicodedata.normalize('NFC', o)
def syl(w):
    w = plain(w); on = next((v for k, v in ONS if w.startswith(k)), None); k = next((k for k, v in ONS if w.startswith(k)), ''); r = w[len(k):]; vw = next((v for q, v in VOW if q in r[:3]), 'v_ow'); co = 'v_bmp' if r.endswith(('m', 'p')) else ('v_tdn' if r.endswith(('n', 't')) else ('v_u' if r.endswith(('o', 'u')) and len(r) > 1 else None)); return on, vw, co
def lips(text, env, sr_env, t0=0., words=None):
    """→ danh sách (giây, {khẩu hình: trọng số}); env là đường bao âm lượng để miệng khớp tiếng thật"""
    ws = re.findall(r'[^\W\d_]+', text); on = env > .10*env.max(); n = len(env); idx = np.nonzero(on)[0]
    if not len(idx) or not ws: return lambda t: {}
    cum = np.cumsum(on)/on.sum(); L = np.array([.7+.1*len(w) for w in ws]); ed = np.concatenate([[0], np.cumsum(L)/L.sum()]); tm = [float(np.searchsorted(cum, x))/sr_env for x in ed]; K = []
    if words and len(words) == len(ws): tm = [w[0] for w in words]+[words[-1][1]]
    for i, w in enumerate(ws):
        a, b_ = tm[i], tm[i+1]; o, v, c = syl(w); d = b_-a
        if o: K.append((a+.10*d, o, .8))
        K.append((a+(.42 if o else .25)*d, v, 1.)); K.append((a+.70*d, v, .8))
        if c: K.append((a+.92*d, c, .75))
    def f(t):
        t = t-t0
        if t < tm[0]-.08 or t > tm[-1]+.10: return {}
        lv = env[int(np.clip(t*sr_env, 0, n-1))]/env.max(); g = min(1, .12+1.25*lv**.6); o = {}; ks = [k[0] for k in K]; j = int(np.searchsorted(ks, t)); a, b_ = K[max(j-1, 0)], K[min(j, len(K)-1)]; x = 0 if b_[0] == a[0] else min(max((t-a[0])/(b_[0]-a[0]), 0), 1); x = x*x*(3-2*x); o[a[1]] = o.get(a[1], 0)+a[2]*(1-x)*g; o[b_[1]] = o.get(b_[1], 0)+b_[2]*x*g; return o
    return f
def blink(t, seed=0):
    rng = np.random.default_rng(seed); q = 0.
    while q < t+1:
        q += rng.uniform(1.6, 4.2)
        if abs(t-q) < .11: return 1-abs(t-q)/.11
    return 0.
def face(ex, t, lip=None, seed=0, extra=None, k=1.):
    """ghép biểu cảm + khẩu hình + chớp mắt"""
    o = {}; ls = ex if isinstance(ex, list) else [(ex, 1.)]
    for c, w in ls:
        for q, v in EX[c][1].items(): o[q] = o.get(q, 0)+v*w*k
    L = lip(t) if lip else {}; s = min(sum(L.values()), 1.)
    if s > 0:
        for q in list(o):
            if q.startswith(('m_', 'v_')): o[q] *= (1-.80*s)
        for q, v in L.items(): o[q] = o.get(q, 0)+v
    bl = blink(t, seed)
    if bl > 0:
        for q in list(o):
            if q.startswith('l_') and not q.startswith('l_100'): o[q] *= 1-bl
        for n in 'TP':
            if o.get('l_vui_'+n, 0) < .5: o['l_100_'+n] = max(o.get('l_100_'+n, 0), bl)
    for q, v in (extra or {}).items(): o[q] = o.get(q, 0)+v
    return o
