"""Thư viện chuyển động. Mỗi chuyển động là hàm t (giây) → dict điều khiển cho Rig.solve, chuẩn hoá theo chi nên dùng chung mọi dáng người.
Quy ước: mặt nhìn −Y; h* là vị trí cổ tay so với vai (đơn vị chiều dài tay); f* là cổ chân so với mặt đất (đơn vị chiều dài chân)."""
import math
import numpy as np
PI = math.pi; S, C = math.sin, math.cos
LIB = {}
def mv(code, name, cat, dur, loop=True, speed=0.):
    def d(f): LIB[code] = dict(ten=name, loai=cat, dai=dur, lap=loop, v=speed, fn=f); return f
    return d
def ez(a, b, x): t = min(max((x-a)/(b-a), 0), 1); return t*t*(3-2*t)
def lerp(a, b, k): return tuple(np.asarray(a, float)*(1-k)+np.asarray(b, float)*k) if np.ndim(a) else a*(1-k)+b*k
KEYS = {'hL': (.45, -.10, -.84), 'hR': (-.45, -.10, -.84), 'gL': .25, 'gR': .25, 'pL': (.35, 1, -.25), 'pR': (-.35, 1, -.25)}
def mix(A, B, k):
    if k <= 0: return dict(A)
    if k >= 1: return dict(B)
    o = {}
    for q in set(A) | set(B):
        a, b = A.get(q, KEYS.get(q)), B.get(q, KEYS.get(q))
        if a is None or b is None:
            v = a if b is None else b
            o[q] = v if isinstance(v, str) or q.startswith(('aim', 'fd', 'w')) else lerp(np.zeros_like(np.asarray(v, float)) if np.ndim(v) else 0., v, (1-k) if b is None else k); continue
        if isinstance(a, str): o[q] = a if k < .5 else b; continue
        if np.ndim(a) != np.ndim(b): a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float))
        o[q] = lerp(a, b, k)
    return o
def seq(L, t, dur=None, loop=False):
    """L = [(giây, dáng, độ gắt)], chuyển mượt giữa các dáng"""
    if loop and dur: t = t % dur; L = L+[(dur, L[0][1])]
    if t <= L[0][0]: return dict(L[0][1])
    for i in range(len(L)-1):
        a, b = L[i], L[i+1]
        if t <= b[0]:
            x = (t-a[0])/(b[0]-a[0]); p = b[2] if len(b) > 2 else 1; x = x**p; return mix(a[1], b[1], x*x*(3-2*x))
    return dict(L[-1][1])
def breath(c, t, k=1.):
    """thở và dồn trọng tâm cộng thêm, tránh đứng im như tượng"""
    c = dict(c); b = S(t*2.0)*.012*k; add = lambda q, v: c.__setitem__(q, tuple(np.asarray(c.get(q, (0, 0, 0)), float)+np.asarray(v))); add('chest', (-b, 0, S(t*.7)*.018*k)); add('hip', (S(t*.61)*.010*k, 0, -abs(b)*.25)); add('head', (b*.7, S(t*.53+1)*.02*k, S(t*.43)*.045*k)); return c
def gait(t, T=.9, st=.52, lift=.13, duty=.60, bob=.030, sway=.035, arm=.38, lean=.04, hipz=0., tw=.14, width=0., kick=.5, heel=.42, el=.12, side=0., back=1., phase=0., asym=0.):
    """bước đi: bàn chân trụ lùi đúng bằng tốc độ thân nên không trượt. st là sải chân (đơn vị chiều dài chân)"""
    c = {}; ph = (t/T+phase) % 1; hipz = hipz-max(0, .83-math.sqrt(max(.83**2-(st*.5+.04)**2, .01)))-.015
    for n, o, sg in (('L', 0., 1), ('R', .5, -1)):
        p = (ph+o) % 1; s = st*(1-asym*(sg < 0))
        if p < duty: q = p/duty; y = (-.5+q)*st; z = 0; pit = -heel*.55*(1-ez(0, .16, q))+heel*1.25*ez(.62, 1, q)
        else: q = (p-duty)/(1-duty); e = q*q*(3-2*q); y = (.5-e)*st; z = lift*S(q*PI)*(1-asym*.6*(sg < 0)); pit = heel*1.25*(1-ez(0, .45, q))-heel*.55*ez(.55, 1, q)+kick*.0
        c[f'f{n}'] = (sg*width+side*y, back*y*(1-abs(side)), z); c[f'fr{n}'] = (pit*back if abs(side) < .5 else pit*.25, 0, 0); a = S(2*PI*(p-duty*.5-.0))
        c[f'h{n}'] = (sg*(.40+.03*a), -.06-arm*a*-1*1.0, -.80+.10*abs(a)*arm+el); c[f'g{n}'] = .55
    c['hip'] = (sway*S(2*PI*ph-.6), 0, hipz-bob*C(4*PI*ph+.5)-.012); c['hip_r'] = (lean*.4, sway*1.1*S(2*PI*ph-.6), tw*.6*C(2*PI*ph)); c['spine'] = (lean*.6, -sway*.6*S(2*PI*ph-.6), -tw*.5*C(2*PI*ph)); c['chest'] = (0, -sway*.4*S(2*PI*ph-.6), -tw*.9*C(2*PI*ph)); c['head'] = (-lean*.6+.03*C(4*PI*ph), sway*.4*S(2*PI*ph), tw*.6*C(2*PI*ph)); return c
def vel(T, st, duty, leg=.558): return st*leg/(duty*T)
def walk(code, name, ch=None, **k):
    T, st, du = k.get('T', .9), k.get('st', .52), k.get('duty', .60); sd = k.get('side', 0.)
    def f(t): c = gait(t, **k); return ch(c, t) if ch else c
    LIB[code] = dict(ten=name, loai='di', dai=T, lap=True, v=vel(T, st, du)*(k.get('back', 1.)), ngang=sd, fn=f)
def up(c, **k): c = dict(c); c.update(k); return c
# ---------- 1. đi lại ----------
walk('CD001', 'Đi bộ thường')
walk('CD002', 'Đi hiên ngang ưỡn ngực', lambda c, t: up(c, chest=(-.12, c['chest'][1], c['chest'][2]*1.6)), T=1.0, st=.62, arm=.55, sway=.05, bob=.04, width=.03)
walk('CD003', 'Rón rén mũi chân', lambda c, t: up(c, hL=(.35, -.42, -.20+.06*S(t*5)), hR=(-.35, -.42, -.20-.06*S(t*5)), rL=(.9, 0, 0), rR=(.9, 0, 0), spine=(.22, 0, 0), head=(-.10, 0, .35*S(t*1.3))), T=1.4, st=.44, lift=.26, duty=.66, hipz=-.10, arm=0, heel=.7)
walk('CD004', 'Chạy', None, T=.52, st=.62, lift=.30, duty=.36, bob=.06, arm=.62, lean=.24, heel=.75, el=.34, tw=.22)
walk('CD005', 'Chạy hoảng loạn tay giơ', lambda c, t: up(c, hL=(.55+.1*S(t*17), -.1, .72), hR=(-.55+.1*S(t*15), -.1, .74), gL=.05, gR=.05), T=.42, st=.56, lift=.32, duty=.36, bob=.05, lean=.10, heel=.7)
walk('CD006', 'Đi khập khiễng', None, T=1.15, st=.38, asym=.55, sway=.09, bob=.05, arm=.2, lean=.10)
walk('CD007', 'Đi lom khom người già', lambda c, t: up(c, hR=(-.30, -.55, -.60), hL=(.25, .28, -.55)), T=1.3, st=.28, lift=.06, duty=.68, lean=.42, hipz=-.09, sway=.05)
walk('CD008', 'Nhảy chân sáo', lambda c, t: up(c, hip=(c['hip'][0], 0, .02+.10*abs(S(t*PI/.62)))), T=1.24, st=.60, lift=.28, duty=.5, arm=.7, sway=.06)
walk('CD009', 'Hành quân đều bước', None, T=.95, st=.56, lift=.24, arm=.65, bob=.03, sway=.01, tw=.05, heel=.3)
walk('CD010', 'Đi ngang như cua', lambda c, t: up(c, hL=(.75, -.25, -.15+.05*S(t*9)), hR=(-.75, -.25, -.15-.05*S(t*9))), T=.7, st=.42, lift=.14, side=1., sway=.06, arm=0, width=.03, hipz=-.05)
walk('CD011', 'Lết chân mệt mỏi', lambda c, t: up(c, head=(.45, .1*S(t*2.7), 0), hL=(.34, -.10, -.93), hR=(-.34, -.10, -.93)), T=1.5, st=.34, lift=.04, duty=.70, lean=.26, hipz=-.05, sway=.07, arm=.1)
walk('CD012', 'Say rượu loạng choạng', lambda c, t: up(c, hip=(c['hip'][0]+.10*S(t*1.9), .03*S(t*2.3), c['hip'][2]-.02), spine=(.12*S(t*1.7), .20*S(t*1.9+.6), .1), head=(.2+.15*S(t*2.1), .25*S(t*1.6), .2*S(t))), T=1.3, st=.34, width=.05, sway=.09, arm=.3)
walk('CD013', 'Bê đồ nặng trước bụng', lambda c, t: up(c, hL=(.10, -.62, -.38), hR=(-.10, -.62, -.38), gL=.5, gR=.5, spine=(-.14, 0, 0)), T=1.0, st=.40, lean=-.10, arm=0, hipz=-.04, width=.03)
walk('CD014', 'Vác giáo tuần tra', lambda c, t: up(c, hR=(-.10, -.38, .02), gR=.92, aimR=(-.15, .55, .85)), T=.95, st=.54, arm=.4)
walk('CD015', 'Vừa đi vừa ăn', lambda c, t: up(c, **eatarm(t)), T=.98, st=.52, arm=.42, sway=.05, bob=.036)
walk('CD016', 'Quan lớn đi bệ vệ', lambda c, t: up(c, hL=(.05, .42, -.55), hR=(-.05, .42, -.55), pL=(1, .4, 0), pR=(-1, .4, 0), chest=(-.10, 0, 0)), T=1.35, st=.44, sway=.09, width=.04, lift=.10, bob=.03)
walk('CD017', 'Công chúa lướt nhẹ', lambda c, t: up(c, hL=(.02, -.45, -.42), hR=(-.02, -.45, -.42)), T=.8, st=.30, lift=.05, bob=.008, sway=.025, tw=.05, arm=0)
walk('CD018', 'Chạy đuổi vung giáo', lambda c, t: up(c, hR=(-.55, -.30, .45), gR=.92, aimR=(.1, -.9, .3)), T=.50, st=.62, lift=.30, duty=.36, lean=.26, arm=.6, heel=.75, el=.3)
walk('CD019', 'Lùi từng bước sợ hãi', lambda c, t: up(c, hL=(.32, -.62, -.05), hR=(-.32, -.62, -.05), rL=(-.9, 0, 0), rR=(-.9, 0, 0), gL=.05, gR=.05), T=1.1, st=.34, back=-1., lean=-.14, arm=0, hipz=-.05)
walk('CD020', 'Trẻ con chạy lon ton', lambda c, t: up(c, hL=(.62, .25, -.35), hR=(-.62, .25, -.35)), T=.46, st=.42, lift=.22, duty=.42, bob=.04, lean=.20, arm=0, heel=.5)
def eatarm(t, T=2.6):
    """đưa bánh lên miệng, cắn, hạ xuống nhai"""
    p = (t % T)/T; k = ez(.0, .16, p)*(1-ez(.36, .55, p)); bite = math.exp(-((p-.26)/.05)**2); return dict(hL=lerp((.42, -.55, -.30), (.02, -.60, .36), k), pL=(1.0, .25, -.55), gL=(.55, .5, .48, .48, .5), aimL=lerp((-.1, -.2, 1), (-.75, .15, .75), k), head=(.02+.16*bite, 0, .10*(1-k)), _can=bite, _nhai=ez(.36, .42, p)*(1-ez(.93, 1, p)))
# ---------- 2. đứng, ngồi, cảm xúc ----------
def act(code, name, dur, L, cat='bieu_cam', loop=False, br=1., fx=None):
    def f(t): c = breath(seq(L, t, dur, loop), t, br); return fx(c, t) if fx else c
    LIB[code] = dict(ten=name, loai=cat, dai=dur, lap=loop, v=0., fn=f)
ST = dict(hL=(.42, -.10, -.86), hR=(-.42, -.10, -.86), fL=(.02, 0, 0), fR=(-.02, 0, 0))
P = lambda **k: {**ST, **k}
HIPS = dict(hL=(.30, -.02, -.52), hR=(-.30, -.02, -.52), pL=(1, .5, 0), pR=(-1, .5, 0), rL=(0, 0, 0), gL=.7, gR=.7)
act('CD021', 'Đứng nghỉ thở', 4, [(0, P())], loop=True)
act('CD022', 'Chống nạnh', 2, [(0, P()), (.5, P(**HIPS, chest=(-.08, 0, 0))), (2, P(**HIPS, chest=(-.08, 0, .06)))])
act('CD023', 'Khoanh tay', 2, [(0, P()), (.5, P(hL=(-.22, -.42, -.30), hR=(.22, -.46, -.36), pL=(1, .1, -.4), pR=(-1, .1, -.4), gL=.6, gR=.6)), (2, P(hL=(-.22, -.42, -.30), hR=(.22, -.46, -.36), pL=(1, .1, -.4), pR=(-1, .1, -.4), gL=.6, gR=.6, head=(-.05, 0, .1)))])
act('CD024', 'Gãi đầu bối rối', 2.4, [(0, P()), (.5, P(hL=(.10, .02, .62), pL=(1, .3, .2), gL=.5, head=(.10, .18, -.15)))], fx=lambda c, t: up(c, hL=(c['hL'][0]+.04*S(t*16)*(t > .45), *c['hL'][1:])))
act('CD025', 'Cười ôm bụng', 2.6, [(0, P()), (.4, P(hL=(-.10, -.40, -.42), hR=(.10, -.44, -.50), spine=(.30, 0, 0), head=(.10, 0, 0), hip=(0, .03, -.05))), (1.2, P(hL=(-.10, -.40, -.42), hR=(.10, -.44, -.50), spine=(-.18, 0, 0), head=(-.35, 0, 0), hip=(0, 0, -.03))), (2.6, P(hL=(-.10, -.40, -.42), hR=(.10, -.44, -.50), spine=(.26, 0, 0), hip=(0, .03, -.05)))], fx=lambda c, t: up(c, chest=(c['chest'][0]+.05*S(t*26), 0, 0)))
act('CD026', 'Khóc nức nở', 3, [(0, P()), (.5, P(hL=(-.05, -.42, .36), hR=(.05, -.42, .36), pL=(1, .1, -.5), pR=(-1, .1, -.5), gL=.7, gR=.7, head=(.35, 0, 0), spine=(.22, 0, 0), hip=(0, .02, -.04)))], fx=lambda c, t: up(c, chest=(c['chest'][0]+.05*max(0, S(t*9)), 0, 0)))
act('CD027', 'Giận dậm chân', 1.6, [(0, P(hL=(.42, -.2, -.62), hR=(-.42, -.2, -.62), gL=1, gR=1)), (.4, P(hL=(.48, -.3, -.45), hR=(-.48, -.3, -.45), gL=1, gR=1, fL=(.02, -.05, .30), spine=(-.08, 0, 0))), (.55, P(hL=(.48, -.1, -.72), hR=(-.48, -.1, -.72), gL=1, gR=1, spine=(.16, 0, 0), hip=(0, 0, -.06), head=(.12, 0, 0)), 2.), (1.6, P(hL=(.42, -.2, -.62), hR=(-.42, -.2, -.62), gL=1, gR=1))], loop=True)
act('CD028', 'Giật mình', 1.4, [(0, P()), (.12, P(hip=(0, .05, .03), hL=(.70, -.30, .30), hR=(-.70, -.30, .30), gL=.0, gR=.0, spine=(-.24, 0, 0), head=(-.18, 0, 0), fL=(.05, 0, .06), fR=(-.05, 0, .06)), .6), (.32, P(hip=(0, .06, -.08), hL=(.55, -.45, .10), hR=(-.55, -.45, .10), gL=.05, gR=.05, spine=(-.10, 0, 0))), (1.4, P(hL=(.45, -.40, -.25), hR=(-.45, -.40, -.25), hip=(0, .04, -.04)))])
act('CD029', 'Sợ run cầm cập', 2, [(0, P(hL=(-.02, -.42, -.02), hR=(.02, -.42, -.02), pL=(1, .1, -.6), pR=(-1, .1, -.6), gL=.9, gR=.9, spine=(.18, 0, 0), hip=(0, .02, -.10), head=(.10, 0, 0), fL=(-.03, 0, 0), fR=(.03, 0, 0)))], loop=True, fx=lambda c, t: up(c, hip=(c['hip'][0]+.008*S(t*44), c['hip'][1], c['hip'][2]), head=(c['head'][0], .03*S(t*47), .03*S(t*39))))
act('CD030', 'Chỉ tay ra lệnh', 1.8, [(0, P()), (.35, P(hR=(-.30, -.1, .10), gR=(.9, .3, .9, .9, .9))), (.55, P(hR=(-.25, -.95, .16), gR=(.8, .0, 1, 1, 1), chest=(0, 0, .28), head=(0, 0, -.2), fL=(.02, -.10, 0)), 1.6), (1.8, P(hR=(-.25, -.95, .16), gR=(.8, .0, 1, 1, 1), chest=(0, 0, .28), head=(0, 0, -.2), fL=(.02, -.10, 0)))])
act('CD031', 'Vẫy gọi', 2, [(0, P()), (.4, P(hL=(.50, -.15, .70), pL=(1, .3, 0), gL=.05))], fx=lambda c, t: up(c, hL=(c['hL'][0]+.20*S(t*11)*(t > .35), *c['hL'][1:])))
act('CD032', 'Cúi chào chắp tay', 2.2, [(0, P()), (.5, P(hL=(-.30, -.62, .02), hR=(.30, -.62, .02), gL=.8, gR=.9)), (1.0, P(hL=(-.30, -.60, .02), hR=(.30, -.60, .02), gL=.8, gR=.9, spine=(.42, 0, 0), chest=(.15, 0, 0), head=(.15, 0, 0), hip=(0, .06, -.03))), (1.5, P(hL=(-.30, -.60, .02), hR=(.30, -.60, .02), gL=.8, gR=.9, spine=(.42, 0, 0), hip=(0, .06, -.03))), (2.2, P())])
act('CD033', 'Quỳ xuống van xin', 2.4, [(0, P()), (.7, P(hip=(0, .10, -.42), fL=(.0, .18, .02), fR=(0, .18, .02), frL=(1.2, 0, 0), frR=(1.2, 0, 0), hL=(-.20, -.62, -.02), hR=(.20, -.62, -.02), gL=.1, gR=.1, head=(-.30, 0, 0)))], fx=lambda c, t: up(c, chest=(c['chest'][0]+.06*S(t*7), 0, 0)))
act('CD034', 'Ngồi ghế', 1.6, [(0, P()), (.7, P(hip=(0, .22, -.36), fL=(.03, -.16, 0), fR=(-.03, -.16, 0), spine=(.08, 0, 0), hL=(.18, -.52, -.62), hR=(-.18, -.52, -.62)))])
act('CD035', 'Ngồi xổm', 1.4, [(0, P()), (.6, P(hip=(0, .10, -.50), spine=(.22, 0, 0), hL=(.10, -.62, -.35), hR=(-.10, -.62, -.35), fL=(.05, .02, 0), fR=(-.05, .02, 0)))])
act('CD036', 'Nằm ngủ ngáy', 4, [(0, P(hip=(0, 0, -.72), hip_r=(-1.50, 0, 0), fL=(.06, -.62, .02), fR=(-.03, -.62, .02), frL=(-1.2, 0, .3), frR=(-1.2, 0, -.3), hL=(.05, -.32, -.42), hR=(-.62, .02, .35), head=(.1, 0, .15)))], loop=True, fx=lambda c, t: up(c, chest=(c['chest'][0]-.05*S(t*1.57*1), 0, 0)))
act('CD037', 'Nhảy cẫng ăn mừng', 1.0, [(0, P(hip=(0, 0, -.14), hL=(.5, .15, -.6), hR=(-.5, .15, -.6), spine=(.15, 0, 0))), (.38, P(hip=(0, 0, .26), fL=(.05, .05, .26), fR=(-.05, .05, .26), frL=(.6, 0, 0), frR=(.6, 0, 0), hL=(.45, -.05, .90), hR=(-.45, -.05, .90), gL=.9, gR=.9, spine=(-.10, 0, 0), head=(-.15, 0, 0)), .7), (.72, P(hip=(0, 0, -.10), hL=(.5, -.1, .4), hR=(-.5, -.1, .4)), 1.5)], loop=True)
act('CD038', 'Ngã ngửa', 2.9, [(0, P()), (.48, P(hip=(0, .08, .02), fL=(.03, -.20, .16), fR=(-.03, -.08, .02), hL=(.8, -.1, .4), hR=(-.8, -.1, .4), spine=(-.3, 0, 0), gL=0, gR=0)), (1.30, P(hip=(0, .34, -.70), hip_r=(-.85, 0, 0), fL=(.05, -.42, .42), fR=(-.05, -.40, .34), frL=(-1, 0, 0), frR=(-1, 0, 0), hL=(.85, .1, .2), hR=(-.85, .1, .2), gL=0, gR=0), 1.2), (2.0, P(hip=(0, .36, -.72), hip_r=(-1.35, 0, 0), fL=(.08, -.30, .10), fR=(-.08, -.28, .06), frL=(-1.2, 0, 0), frR=(-1.2, 0, 0), hL=(.8, .1, .3), hR=(-.8, .1, .3), gL=.1, gR=.1)), (2.9, P(hip=(0, .36, -.72), hip_r=(-1.40, 0, 0), fL=(.08, -.28, .03), fR=(-.08, -.26, .03), frL=(-1.2, 0, 0), frR=(-1.2, 0, 0), hL=(.8, .1, .3), hR=(-.8, .1, .3), gL=.1, gR=.1))])
act('CD039', 'Bò bốn chân', 1.2, [(0, P(hip=(0, .10, -.46), hip_r=(.55, 0, 0), spine=(.45, 0, 0), chest=(.25, 0, 0), head=(-.75, 0, 0), fL=(.02, .52, .05), fR=(-.02, .34, .05), frL=(1.3, 0, 0), frR=(1.3, 0, 0), spL='w', spR='w', hL=(.05, -.42, -.82), hR=(-.05, -.12, -.86), gL=.1, gR=.1)), (.6, P(hip=(0, .10, -.46), hip_r=(.55, 0, 0), spine=(.45, 0, 0), chest=(.25, 0, 0), head=(-.75, 0, 0), fL=(.02, .34, .05), fR=(-.02, .52, .05), frL=(1.3, 0, 0), frR=(1.3, 0, 0), spL='w', spR='w', hL=(.05, -.12, -.86), hR=(-.05, -.42, -.82), gL=.1, gR=.1))], loop=True)
act('CD040', 'Ngó nghiêng tìm người', 3, [(0, P(hR=(-.20, -.42, .56), pR=(-1, .2, .2), gR=(.3, .0, .0, .0, .1), rR=(0, 0, .3), head=(0, 0, .55), chest=(0, 0, .30))), (1.5, P(hR=(-.20, -.42, .56), pR=(-1, .2, .2), gR=(.3, .0, .0, .0, .1), head=(0, 0, -.55), chest=(0, 0, -.30)))], loop=True)
act('CD041', 'Nhún vai chịu thua', 1.8, [(0, P()), (.35, P(hL=(.72, -.25, -.30), hR=(-.72, -.25, -.30), tL=1.2, tR=1.2, gL=.05, gR=.05, shrugL=1, shrugR=1, head=(0, .22, 0))), (1.2, P(hL=(.72, -.25, -.30), hR=(-.72, -.25, -.30), tL=1.2, tR=1.2, gL=.05, gR=.05, shrugL=1, shrugR=1, head=(0, .22, 0))), (1.8, P())])
act('CD042', 'Suy nghĩ vuốt cằm', 3, [(0, P()), (.5, P(hR=(.22, -.45, .16), pR=(-1, 0, -.7), gR=(.3, .45, .7, .8, .8), hL=(-.12, -.42, -.38), head=(.06, -.12, .12)))], fx=lambda c, t: up(c, hR=(c['hR'][0], c['hR'][1], c['hR'][2]-.03*max(0, S(t*5))*(t > .5))))
act('CD043', 'Bịt tai', 1.6, [(0, P()), (.3, P(hL=(.14, -.10, .46), hR=(-.14, -.10, .46), pL=(1, .1, -.1), pR=(-1, .1, -.1), gL=.3, gR=.3, head=(.22, 0, 0), hip=(0, 0, -.06), spine=(.18, 0, 0)))])
act('CD044', 'Vỗ tay', 1.0, [(0, P(hL=(-.20, -.62, -.12), hR=(.20, -.62, -.12), gL=.05, gR=.05)), (.25, P(hL=(.12, -.62, -.10), hR=(-.12, -.62, -.10), gL=.05, gR=.05))], loop=True)
act('CD045', 'Thở dốc chống gối', 2, [(0, P(hip=(0, .10, -.14), spine=(.55, 0, 0), chest=(.18, 0, 0), head=(-.30, 0, 0), spL='w', spR='w', hL=(.10, -.18, -.62), hR=(-.10, -.18, -.62), pL=(1, .5, 0), pR=(-1, .5, 0)))], loop=True, fx=lambda c, t: up(c, chest=(c['chest'][0]+.07*S(t*9), 0, 0)))
act('CD046', 'Tranh luận khua tay', 2.4, [(0, P(hL=(.45, -.55, -.10), hR=(-.35, -.35, -.40), gL=.1, chest=(0, 0, -.12))), (.5, P(hL=(.35, -.35, -.35), hR=(-.42, -.62, .10), gR=(.8, 0, 1, 1, 1), chest=(.05, 0, .15), head=(.06, 0, -.1))), (1.1, P(hL=(.62, -.35, .05), hR=(-.62, -.35, .05), gL=.05, gR=.05, tL=1, tR=1, chest=(-.06, 0, 0), head=(-.08, .1, 0))), (1.7, P(hL=(.10, -.60, -.20), hR=(-.45, -.62, .12), gR=(.8, 0, 1, 1, 1), chest=(.08, 0, .10)))], loop=True)
act('CD047', 'Uống cạn bát', 2.2, [(0, P(hR=(-.30, -.55, -.35), gR=.7)), (.6, P(hR=(.12, -.50, .26), pR=(-1, .1, -.4), gR=.7, head=(-.12, 0, 0))), (1.5, P(hR=(.12, -.46, .38), pR=(-1, .1, -.2), gR=.7, head=(-.42, 0, 0), spine=(-.12, 0, 0))), (2.2, P(hR=(-.35, -.60, -.25), gR=.7, head=(.05, 0, 0)))])
act('CD048', 'Lau mồ hôi', 1.6, [(0, P()), (.4, P(hR=(-.02, -.42, .55), pR=(-1, .1, 0), gR=.4, head=(-.10, .1, .1))), (.9, P(hR=(-.30, -.40, .52), pR=(-1, .1, 0), gR=.4, head=(-.10, .1, -.1))), (1.6, P())])
act('CD049', 'Thì thầm che miệng', 2.2, [(0, P()), (.4, P(hL=(-.02, -.46, .30), pL=(1, .1, -.4), gL=.08, rL=(0, 0, -.6), head=(.05, .20, .35), spine=(.10, .14, 0)))])
act('CD050', 'Hét gọi bắc loa tay', 2.0, [(0, P()), (.4, P(hL=(-.12, -.50, .30), hR=(.12, -.50, .30), pL=(1, .1, -.2), pR=(-1, .1, -.2), gL=.35, gR=.35, spine=(-.14, 0, 0), head=(-.16, 0, 0)))], fx=lambda c, t: up(c, chest=(c['chest'][0]+.03*S(t*20)*(t > .4), 0, 0)))
act('CD051', 'Nhặt đồ dưới đất', 1.8, [(0, P()), (.6, P(hip=(0, .08, -.40), spine=(.52, 0, 0), chest=(.15, 0, 0), spR='w', hR=(-.05, -.48, -.80), gR=.1, hL=(.30, .05, -.70), head=(.05, 0, 0))), (.85, P(hip=(0, .08, -.40), spine=(.52, 0, 0), chest=(.15, 0, 0), spR='w', hR=(-.05, -.48, -.80), gR=.9, hL=(.30, .05, -.70))), (1.8, P(hR=(-.25, -.55, -.20), gR=.9))])
act('CD052', 'Ngoái đầu, chân đứng yên', 2.4, [(0, P()), (.5, P(chest=(0, 0, .55), spine=(0, 0, .35), head=(.12, 0, .95), hL=(.55, .1, -.7), hR=(-.35, -.35, -.72))), (1.8, P(chest=(0, 0, .58), spine=(0, 0, .35), head=(.16, 0, .98), hL=(.55, .1, -.7), hR=(-.35, -.35, -.72)))])
act('CD053', 'Với tay không tới', 2.0, [(0, P(spine=(.25, 0, 0), hR=(-.05, -.88, -.05), gR=.0, hip=(0, .04, -.04)))], loop=True, fx=lambda c, t: up(c, hR=(-.05, -.90-.06*S(t*9), -.05+.05*S(t*7)), gR=.15+.15*S(t*12)))
act('CD054', 'Ôm đầu tuyệt vọng', 2.4, [(0, P()), (.4, P(hL=(.10, .0, .66), hR=(-.10, .0, .66), pL=(1, -.2, .1), pR=(-1, -.2, .1), gL=.4, gR=.4, head=(.25, 0, 0), spine=(.12, 0, 0)))], fx=lambda c, t: up(c, head=(c['head'][0], .08*S(t*5), 0)))
act('CD055', 'Phủi bụi áo', 1.6, [(0, P(hR=(.22, -.42, -.10), pR=(-1, 0, -.5), gR=.1, hL=(.42, -.10, -.80), head=(.25, 0, .2))), (.2, P(hR=(.30, -.42, -.32), pR=(-1, 0, -.5), gR=.1, hL=(.42, -.10, -.80), head=(.25, 0, .2)))], loop=False, fx=lambda c, t: up(c, hR=(.24, -.42, -.18+.10*S(t*14))))
act('CD056', 'Phán chuyện gõ búa', 1.2, [(0, P(hR=(-.30, -.42, .35), gR=.95, aimR=(-.1, .1, 1))), (.35, P(hR=(-.25, -.35, .50), gR=.95, aimR=(-.1, .4, 1), spine=(-.06, 0, 0))), (.5, P(hR=(-.25, -.72, -.25), gR=.95, aimR=(-.1, -1, .15), spine=(.12, 0, 0), head=(.08, 0, 0)), 2)], loop=True)
act('CD057', 'Ngất xỉu từ từ', 2.2, [(0, P(hR=(-.05, -.42, .55), pR=(-1, .1, 0), gR=.2, head=(-.2, .2, 0))), (.8, P(hR=(-.05, -.42, .55), pR=(-1, .1, 0), gR=.2, head=(-.35, .3, 0), spine=(-.2, .1, 0), hip=(.04, .05, -.04))), (1.5, P(hip=(.12, .22, -.55), hip_r=(-.7, .5, 0), fL=(.0, -.25, .04), fR=(-.05, -.20, .04), hL=(.7, 0, .1), hR=(-.6, 0, .3), gL=.1, gR=.1, head=(-.2, .3, 0)), 1.5), (2.2, P(hip=(.14, .30, -.73), hip_r=(-1.35, .3, 0), fL=(.02, -.25, .03), fR=(-.05, -.20, .03), frL=(-1, 0, 0), frR=(-1, 0, 0), hL=(.8, .1, .2), hR=(-.7, 0, .4), gL=.1, gR=.1, head=(0, .2, .2)))])
act('CD058', 'Lục túi tiền', 2.2, [(0, P(hR=(-.02, -.22, -.72), pR=(-1, .4, 0), gR=.5, head=(.38, 0, .25), spine=(.12, 0, .1)))], loop=True, fx=lambda c, t: up(c, hR=(-.02+.03*S(t*13), -.22, -.72+.04*S(t*9))))
act('CD059', 'Vua phất tay áo', 1.6, [(0, P(hR=(.10, -.50, -.25), gR=.1)), (.4, P(hR=(.25, -.45, -.10), gR=.1, chest=(0, 0, .2))), (.7, P(hR=(-.85, -.25, .10), gR=.05, chest=(0, 0, -.25), head=(-.10, 0, -.3)), 1.4), (1.6, P(hR=(-.75, -.20, -.20), gR=.1, chest=(0, 0, -.15), head=(-.08, 0, -.2)))])
act('CD060', 'Hai tay dang rộng khoe', 1.8, [(0, P()), (.4, P(hL=(.80, -.35, -.05), hR=(-.80, -.35, -.05), tL=1.2, tR=1.2, gL=.05, gR=.05, spine=(-.12, 0, 0), head=(-.10, 0, 0)))])
# ---------- 3. võ thuật ----------
G = dict(fL=(.03, -.22, 0), fR=(-.03, .22, 0), frR=(0, 0, -.6), hip=(0, 0, -.12), hip_r=(0, 0, .25))
B = lambda **k: {**ST, **G, **k}
SW = lambda aim, h, **k: B(hR=h, gR=.95, aimR=aim, **k)
def vo(code, name, dur, L, loop=False, fx=None): act(code, name, dur, L, 'vo_thuat', loop, .6, fx)
vo('VT001', 'Thủ thế tay không', 2, [(0, B(hL=(.10, -.72, .06), hR=(-.15, -.40, -.12), gL=.15, gR=.9))], True)
vo('VT002', 'Đấm thẳng', .9, [(0, B(hR=(-.30, -.10, -.18), gR=1, hL=(.12, -.62, .02), chest=(0, 0, -.35))), (.22, B(hR=(-.05, -.98, .04), gR=1, hL=(.25, -.20, -.18), chest=(.06, 0, .55), hip=(0, -.06, -.14)), 1.8), (.9, B(hR=(-.30, -.10, -.18), gR=1, hL=(.12, -.62, .02), chest=(0, 0, -.35)))], True)
vo('VT003', 'Đá thẳng', 1.0, [(0, B(hL=(.2, -.6, 0), hR=(-.2, -.4, -.1), gL=.9, gR=.9)), (.25, B(hL=(.3, -.4, 0), hR=(-.4, -.1, -.1), fR=(0, -.10, .45), hip=(0, 0, -.02))), (.42, B(hL=(.4, .1, -.1), hR=(-.5, .2, -.1), fR=(0, -.72, .72), frR=(-1.1, 0, 0), hip=(0, 0, .0), spine=(-.32, 0, 0)), 1.8), (1.0, B(hL=(.2, -.6, 0), hR=(-.2, -.4, -.1), gL=.9, gR=.9))], True)
vo('VT004', 'Đá xoay', 1.2, [(0, B(hip_r=(0, 0, -.5))), (.35, B(hip_r=(0, 0, 1.5), fR=(-.5, .2, .55), hL=(.6, -.2, .1), hR=(-.6, .2, .1), hip=(0, 0, -.04))), (.6, B(hip_r=(0, 0, 3.6), fR=(-.62, -.30, .62), frR=(-.9, 0, 0), hL=(.7, 0, .1), hR=(-.6, .2, .0), hip=(0, 0, 0), spine=(-.15, .2, 0)), 1.3), (1.2, B(hip_r=(0, 0, 5.8)))])
vo('VT005', 'Chém kiếm bổ xuống', 1.1, [(0, SW((0, -.4, 1), (-.20, -.45, .10))), (.4, SW((0, .75, .7), (-.12, -.05, .75), spine=(-.18, 0, 0))), (.58, SW((0, -1, -.35), (-.05, -.85, -.22), spine=(.32, 0, 0), hip=(0, -.06, -.20)), 2.2), (1.1, SW((0, -.4, 1), (-.20, -.45, .10)))], True)
vo('VT006', 'Chém kiếm ngang', 1.0, [(0, SW((-.8, .2, .5), (-.62, -.20, .02), chest=(0, 0, -.6))), (.24, SW((.9, -.4, .1), (.42, -.62, .0), chest=(0, 0, .6)), 1.9), (1.0, SW((-.8, .2, .5), (-.62, -.20, .02), chest=(0, 0, -.6)))], True)
vo('VT007', 'Đâm giáo', 1.0, [(0, SW((.05, -1, .05), (-.25, .18, -.28), hL=(.05, -.45, -.30), gL=.9, chest=(0, 0, -.5))), (.22, SW((.05, -1, .05), (-.10, -.85, -.15), hL=(.15, -.35, -.35), gL=.9, chest=(.1, 0, .5), hip=(0, -.10, -.20)), 2.), (1.0, SW((.05, -1, .05), (-.25, .18, -.28), hL=(.05, -.45, -.30), gL=.9, chest=(0, 0, -.5)))], True)
vo('VT008', 'Múa giáo quay tròn', 1.2, [(0, SW((0, 0, 1), (-.30, -.70, .10)))], True, lambda c, t: up(c, aimR=(S(t*2*PI/.6), -.15, C(t*2*PI/.6)), fdR=(0, -1, 0), hR=(-.30+.05*C(t*10), -.70, .10+.05*S(t*10))))
vo('VT009', 'Đỡ đòn giơ ngang', 1.2, [(0, SW((1, 0, .1), (-.35, -.42, -.05))), (.16, SW((1, 0, .1), (-.38, -.46, .55), hL=(.38, -.46, .55), gL=.3, hip=(0, .03, -.24), spine=(-.08, 0, 0)), .7), (.4, SW((1, 0, .1), (-.38, -.42, .45), hL=(.38, -.42, .45), gL=.3, hip=(0, .05, -.28))), (1.2, SW((1, 0, .1), (-.35, -.42, -.05)))], True)
vo('VT010', 'Né ngả người', 1.2, [(0, B()), (.25, B(spine=(-.55, 0, 0), chest=(-.35, 0, 0), head=(.3, 0, 0), hip=(0, -.06, -.22), hL=(.7, .3, .0), hR=(-.7, .3, .0), gL=.1, gR=.1), .7), (.6, B(spine=(-.50, 0, 0), chest=(-.35, 0, 0), head=(.3, 0, 0), hip=(0, -.06, -.22), hL=(.7, .3, .0), hR=(-.7, .3, .0), gL=.1, gR=.1)), (1.2, B())], True)
vo('VT011', 'Né thụp xuống', 1.0, [(0, B()), (.18, B(hip=(0, .03, -.46), spine=(.35, 0, 0), hL=(.2, -.4, .3), hR=(-.2, -.4, .3), head=(.1, 0, 0)), .7), (.5, B(hip=(0, .03, -.46), spine=(.35, 0, 0), hL=(.2, -.4, .3), hR=(-.2, -.4, .3))), (1.0, B())], True)
vo('VT012', 'Rút kiếm', 1.2, [(0, P(hR=(.30, -.25, -.62), pR=(-1, .2, 0), gR=.2)), (.3, P(hR=(.32, -.25, -.66), pR=(-1, .2, 0), gR=.95, head=(.1, 0, .2))), (.55, B(hR=(-.72, -.45, .35), gR=.95, aimR=(-.5, -.2, .9), chest=(0, 0, -.3)), 1.6), (1.2, B(hR=(-.45, -.55, .05), gR=.95, aimR=(.1, -.6, .8)))])
vo('VT013', 'Tung chưởng', 1.3, [(0, B(hL=(.10, -.25, -.30), hR=(-.10, -.25, -.30), gL=.1, gR=.1, hip=(0, .06, -.20))), (.5, B(hL=(.05, .02, -.30), hR=(-.05, .02, -.30), gL=.1, gR=.1, hip=(0, .10, -.24), spine=(-.1, 0, 0))), (.66, B(hL=(.02, -.92, .05), hR=(-.02, -.92, .05), rL=(-1.2, 0, 0), rR=(-1.2, 0, 0), gL=0, gR=0, hip=(0, -.08, -.20), spine=(.16, 0, 0)), 2.), (1.3, B(hL=(.02, -.88, .05), hR=(-.02, -.88, .05), rL=(-1.2, 0, 0), rR=(-1.2, 0, 0), gL=0, gR=0, hip=(0, -.07, -.20)))])
vo('VT014', 'Hạc trắng một chân', 2.4, [(0, P(fR=(.02, -.10, .52), hL=(.75, 0, .45), hR=(-.75, 0, .45), rL=(0, .7, 0), rR=(0, -.7, 0), gL=.6, gR=.6, hip=(.05, 0, 0)))], True)
vo('VT015', 'Bị đánh văng', 1.1, [(0, B()), (.10, B(spine=(-.35, 0, 0), head=(-.4, 0, 0), hL=(.4, -.6, .2), hR=(-.4, -.6, .2)), .6), (.45, P(hip=(0, .45, .10), hip_r=(-.7, 0, 0), fL=(.05, .10, .40), fR=(-.05, .05, .46), hL=(.5, -.7, .3), hR=(-.5, -.7, .3), gL=0, gR=0)), (.8, P(hip=(0, .80, -.70), hip_r=(-1.3, 0, 0), fL=(.08, .22, .10), fR=(-.08, .24, .14), hL=(.8, 0, .3), hR=(-.8, 0, .3), gL=.1, gR=.1), 1.6), (1.1, P(hip=(0, .82, -.72), hip_r=(-1.4, 0, 0), fL=(.08, .22, .03), fR=(-.08, .24, .03), hL=(.8, 0, .3), hR=(-.8, 0, .3), gL=.1, gR=.1))])
vo('VT016', 'Tấn mã bộ', 2, [(0, P(fL=(.20, 0, 0), fR=(-.20, 0, 0), frL=(0, 0, .5), frR=(0, 0, -.5), hip=(0, .02, -.34), hL=(.18, -.12, -.40), hR=(-.18, -.12, -.40), gL=1, gR=1, tL=1.4, tR=1.4))], True)
vo('VT017', 'Phi thân đâm kiếm', 1.2, [(0, SW((0, -.7, .7), (-.3, .1, -.2), hip=(0, .05, -.28))), (.35, SW((0, -1, .1), (-.05, -.95, .12), hip=(0, -.30, .30), hip_r=(.55, 0, 0), fL=(0, .20, .62), fR=(0, .35, .75), hL=(.6, .4, .1), head=(-.4, 0, 0)), 1.3), (.75, SW((0, -1, .0), (-.05, -.90, .0), hip=(0, -.62, -.26), fL=(.02, -.82, 0), fR=(-.02, -.30, 0), spine=(.15, 0, 0))), (1.2, SW((0, -1, .0), (-.05, -.85, .0), hip=(0, -.62, -.24), fL=(.02, -.82, 0), fR=(-.02, -.30, 0)))])
vo('VT018', 'Giơ khiên chắn', 1.2, [(0, B(hL=(.20, -.40, -.40), gL=.95, aimL=(0, 0, 1))), (.25, B(hL=(.05, -.62, .05), gL=.95, aimL=(0, 0, 1), hip=(0, .04, -.26), spine=(.10, 0, 0))), (1.2, B(hL=(.05, -.62, .05), gL=.95, aimL=(0, 0, 1), hip=(0, .04, -.26), spine=(.10, 0, 0)))])
vo('VT019', 'Bắn pháo vai giật lùi', 1.4, [(0, B(hR=(-.02, -.05, .40), pR=(-1, .1, 0), hL=(.02, -.30, .35))), (.5, B(hR=(-.02, -.05, .40), pR=(-1, .1, 0), hL=(.02, -.30, .35), hip=(0, -.03, -.20))), (.56, B(hR=(-.02, -.05, .40), hL=(.02, -.30, .35), hip=(0, .16, -.10), spine=(-.45, 0, 0), head=(-.2, 0, 0)), .5), (1.4, B(hR=(-.02, -.05, .40), pR=(-1, .1, 0), hL=(.02, -.30, .35)))])
vo('VT020', 'Hồi khí hai tay', 3, [(0, P(fL=(.10, 0, 0), fR=(-.10, 0, 0), hip=(0, 0, -.12), hL=(.55, -.35, -.35), hR=(-.55, -.35, -.35), gL=.05, gR=.05, tL=1.2, tR=1.2)), (1.4, P(fL=(.10, 0, 0), fR=(-.10, 0, 0), hip=(0, 0, -.02), hL=(.35, -.30, .55), hR=(-.35, -.30, .55), gL=.05, gR=.05)), (2.2, P(fL=(.10, 0, 0), fR=(-.10, 0, 0), hip=(0, 0, -.08), hL=(.05, -.42, -.05), hR=(-.05, -.42, -.05), gL=.05, gR=.05))], True)
# ---------- 4. cưỡi và ngựa ----------
act('CD061', 'Ngồi trên lưng ngựa cầm cương', 2, [(0, P(hip=(0, 0, 0), fL=(.26, -.14, .14), fR=(-.26, -.14, .14), frL=(-.1, 0, .3), frR=(-.1, 0, -.3), kL=(1.2, 0, 0), kR=(-1.2, 0, 0), hL=(.02, -.58, -.45), hR=(-.02, -.58, -.45), gL=.9, gR=.9))], loop=True)
act('CD062', 'Giật cương hãm ngựa', 1.4, [(0, P(fL=(.26, -.14, .14), fR=(-.26, -.14, .14), kL=(1.2, 0, 0), kR=(-1.2, 0, 0), hL=(.02, -.58, -.45), hR=(-.02, -.58, -.45), gL=.9, gR=.9)), (.25, P(fL=(.26, -.26, .16), fR=(-.26, -.26, .16), kL=(1.2, 0, 0), kR=(-1.2, 0, 0), hL=(.10, -.25, -.12), hR=(-.10, -.25, -.12), gL=.95, gR=.95, spine=(-.30, 0, 0), head=(.25, 0, 0)), .6), (1.4, P(fL=(.26, -.20, .14), fR=(-.26, -.20, .14), kL=(1.2, 0, 0), kR=(-1.2, 0, 0), hL=(.06, -.42, -.32), hR=(-.06, -.42, -.32), gL=.95, gR=.95, spine=(-.08, 0, 0), head=(.30, 0, 0)))])
QL = {}
def qgait(t, T=.9, st=.34, lift=.10, duty=.62, off=(0, .5, .75, .25), bob=.018):
    """bước bốn chân, đơn vị mét, không trượt"""
    c = {}; ph = (t/T) % 1
    for i, o in enumerate(off):
        p = (ph+o) % 1
        if p < duty: q = p/duty; y = (-.5+q)*st; z = 0; r = .0
        else: q = (p-duty)/(1-duty); y = (.5-ez(0, 1, q))*st; z = lift*S(q*PI); r = .9*S(q*PI)
        c[f'f{i}'] = (0, y, z); c[f'fr{i}'] = (r, 0, 0)
    c['hip'] = (0, 0, bob*C(4*PI*ph)-.012); c['hip_r'] = (.02*S(4*PI*ph), 0, .02*S(2*PI*ph)); c['neck'] = (.05*C(4*PI*ph+.6), 0, 0); c['head'] = (-.06*C(4*PI*ph+.4), 0, 0); return c
QL['MA001'] = dict(ten='Ngựa đi bước', dai=1.1, v=.34/(.62*1.1), fn=lambda t: qgait(t, 1.1))
QL['MA002'] = dict(ten='Ngựa chạy nước kiệu', dai=.62, v=.46/(.45*.62), fn=lambda t: qgait(t, .62, .46, .18, .45, (0, .5, .5, 0), .035))
QL['MA003'] = dict(ten='Ngựa phi', dai=.50, v=.62/(.32*.50), fn=lambda t: up(qgait(t, .50, .62, .24, .32, (0, .12, .55, .67), .06), hip_r=(.10*S(t*4*PI), 0, 0), neck=(.14*C(t*4*PI), 0, 0)))
QL['MA004'] = dict(ten='Ngựa đứng thở', dai=4, v=0, fn=lambda t: dict(hip=(0, 0, .006*S(t*1.6)), neck=(.03*S(t*1.6), 0, .05*S(t*.5)), head=(.04*S(t*1.1), 0, .06*S(t*.7)), earL=(0, .25*max(0, S(t*3.1))**8, 0), earR=(0, -.25*max(0, S(t*2.3+1))**8, 0)))
QL['MA005'] = dict(ten='Ngựa co chân phanh gấp', dai=1.6, v=0, fn=lambda t: (lambda k: dict(hip=(0, .10*k, -.03*k), hip_r=(-.09*k, 0, 0), f0=(0, -.24*k, .34*k), fr0=(1.0*k, 0, 0), f1=(0, -.16*k, 0), f2=(0, -.12*k, 0), f3=(0, -.12*k, 0), neck=(-.10*k, 0, .10*k), head=(.42*k, 0, .16*k), jaw=(.32*k, 0, 0)))(ez(0, .28, t)))
def chick(t, k=1., hop=0.): f = t*9; return dict(hip=(0, 0, .012*abs(S(f))*k+hop), hip_r=(-.10*k, .05*S(f), .06*S(t*3)), wingL=(0, -.5*abs(S(t*16))*k, 0), wingR=(0, .5*abs(S(t*16))*k, 0), jaw=(.55*max(0, S(t*14))*k, 0, 0))
QL['GA001'] = dict(ten='Gà xù lông thách thức', dai=2, v=0, fn=lambda t: chick(t))
QL['GA002'] = dict(ten='Gà đứng nghênh', dai=3, v=0, fn=lambda t: dict(hip=(0, 0, .003*S(t*3)), hip_r=(.04*S(t*1.7), .05*S(t*1.1), .25*S(t*.8)), wingL=(0, .55, 0), wingR=(0, -.55, 0)))

from . import moves2  # noqa: lô 2 tự ghi vào LIB
