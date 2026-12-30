"""Kiến trúc cổ trang và đồ dùng sân khấu. Mỗi mẫu dựng một lần rồi nhân bản bằng instance."""
import bpy, math
import numpy as np
from .geo import *
from . import mat as M
from .body import swirl
from . import props as PR
from .props import wood, brass, tas, flower
g = M.get; PI = math.pi; LIB = {}
def a_(code, name, cat, r=2.0):
    def d(f): LIB[code] = (name, cat, f, r); return f
    return d
TILE, TIM, RED, WALL, BRK = '#4a5560', '#5e3826', '#7a2a20', '#c9b48e', '#b09670'
X90 = eul(0, PI/2, 0)
def roof(A, c, W, D, h=1.1, over=.7, ridge=.45, lift=.42, tile=TILE, th=.10, rib=.26, wm=None, orn=True):
    """mái cong bốn phía, W×D là thân nhà"""
    c = np.asarray(c, float); a, b = W/2+over, D/2+over; r = max(a - b*(1-ridge*.35), a*.18); m = g('leather', tile) if False else g('stone', tile, scale=2.2); wm = wm or wood(TIM, 'X')
    def P(u, v, o=0.):
        """u,v ∈[-1,1]; s là mức xa nóc"""
        x, y = u*a, v*b; s = max((abs(x)-r)/(a-r) if a > r else 0, abs(v), 0); z = h*max(1-s, 0)**1.55 - .12*max(s-1, 0) + lift*(abs(u)**6)*(abs(v)**6) + .10*lift*s**4; return c + V(x*(1+.03*abs(u)**6*abs(v)**6), y*(1+.03*abs(u)**6*abs(v)**6), z+o)
    us = np.concatenate([np.linspace(-1, -r/a, 9), np.linspace(-r/a, r/a, 9)[1:-1], np.linspace(r/a, 1, 9)]); vs = np.linspace(-1, 1, 21); A.sheet([[P(u, v) for u in us] for v in vs][::1], m, th=th)
    A.sheet([[P(u, v, -th*.9) for u in us] for v in vs], wm, th=.05)
    n = int(2*a/rib)
    for i in range(n+1):
        x = -1+2*i/n; s0 = max((abs(x*a)-r)/(a-r), 0)
        for sg in (-1, 1): A.tube([P(x, sg*v, th*.55) for v in np.linspace(min(s0+.02, .97), 1.015, 7)], .055, m, seg=7, n=9); e = P(x, sg*1.015, th*.30); A.cyl(e+V(0, sg*-.02, 0), e+V(0, sg*.035, 0), .068, m, seg=10)
    n = int(2*b/rib)
    for i in range(n+1):
        v = -1+2*i/n
        for sg in (-1, 1):
            x0 = r/a+(1-r/a)*abs(v)
            if x0 < .97: A.tube([P(sg*u, v, th*.55) for u in np.linspace(min(x0+.02, .97), 1.015, 7)], .055, m, seg=7, n=9)
            e = P(sg*1.015, v, th*.30); A.cyl(e+V(sg*-.02, 0, 0), e+V(sg*.035, 0, 0), .068, m, seg=10)
    A.box(c+V(0, 0, h+.10), (2*r+.30, .16, .22), m, b=.04)
    for sx in (-1, 1):
        if orn: A.tube([c+V(sx*r, 0, h+.12), c+V(sx*(r+.18), 0, h+.24), c+V(sx*(r+.16), 0, h+.46), c+V(sx*(r+.02), 0, h+.50)], lambda t: .11-.06*t, m, seg=8)
        for sy in (-1, 1): q = [P(sx*(r/a+(1-r/a)*s), sy*s, th*.75) for s in np.linspace(.03, 1.0, 9)]; A.tube(q+[q[-1]+norm(q[-1]-q[-2])*.16+V(0, 0, .12)], lambda t: .085+.02*t, m, seg=8, n=18)
    k = int(2*a/.42)
    for i in range(k+1):
        x = -a*.94+2*a*.94*i/k; [A.box(c+V(x, sg*(b-.30), h*(1-(b-.30)/b)**1.55+lift*.03-th-.07), (.07, .55, .08), wood(TIM, 'Y'), R=eul(sg*-.10, 0, 0), b=.01) for sg in (-1, 1)]
def lattice(A, c, w, h, R=np.eye(3), m=None, n=4, paper='#e8d6ae', glow=0):
    m = m or wood(TIM); c = np.asarray(c, float); T = lambda x, y, z: c+R@V(x, y, z); A.box(T(0, .015, 0), (w, .02, h), g('glow', '#ffcf7a', e=glow) if glow else g('cloth', paper), R=R, b=.004); [A.box(T(x, 0, 0), (.06, .07, h+.06), m, R=R, b=.01) for x in (-w/2, w/2)]; [A.box(T(0, 0, z), (w+.06, .07, .06), m, R=R, b=.01) for z in (-h/2, h/2)]
    for i in range(1, n): A.box(T(-w/2+w*i/n, -.01, 0), (.025, .035, h), m, R=R, b=.004)
    k = max(2, int(h/(w/n))); [A.box(T(0, -.01, -h/2+h*i/k), (w, .035, .025), m, R=R, b=.004) for i in range(1, k)]
def wallpanel(A, c, w, h, R=np.eye(3), kind='cua_so', wl=WALL, tm=TIM, glow=0):
    c = np.asarray(c, float); T = lambda x, y, z: c+R@V(x, y, z); m = wood(tm); A.box(T(0, .03, h/2), (w, .10, h), g('plaster', wl), R=R, b=.01)
    if kind == 'cua_so': lattice(A, T(0, -.04, h*.60), w*.62, h*.42, R, m, glow=glow); A.box(T(0, -.03, h*.16), (w*.9, .06, h*.26), wood(tm, 'X'), R=R, b=.01)
    elif kind == 'cua': [lattice(A, T(s*w*.215, -.05, h*.60), w*.38, h*.46, R, m, 3, glow=glow) for s in (-1, 1)]; [A.box(T(s*w*.215, -.045, h*.20), (w*.41, .06, h*.34), wood(tm), R=R, b=.015) for s in (-1, 1)]; [A.torus(T(s*.07, -.10, h*.40), .045, .010, brass(), R=R@eul(PI/2, 0, 0), seg=14) for s in (-1, 1)]
    elif kind == 'mo': pass
def lantern(A, p, r=.16, c='#c22a1e', e=1.6, ln=.25):
    p = np.asarray(p, float); m = g('glow', c, e=e); A.tube([p, p-V(0, 0, ln)], .008, g('plain', '#2a1a12'), seg=5, n=3); q = p-V(0, 0, ln+r*1.05); A.lathe([(r*.35, -r*.95), (r*.80, -r*.62), (r, 0), (r*.80, r*.62), (r*.35, r*.95)], m, c=q, seg=20); [A.torus(q+V(0, 0, z*r), r*math.sqrt(max(1-(z*.92)**2, .1))*1.0, .008, brass(), seg=20, s2=5) for z in (-.9, -.45, 0, .45, .9)]; [A.lathe([(r*.2, z*r), (r*.42, z*r), (r*.42, z*r+.03), (r*.2, z*r+.03)], brass(), c=q, seg=14) for z in (-1.08, .92)]; tas(A, q-V(0, 0, r*1.12), g('cloth', '#d0902c'), .13, .018)
def sign(A, c, w=1.2, h=.42, R=np.eye(3), col='#3a1c12', n=2):
    c = np.asarray(c, float); T = lambda x, y, z: c+R@V(x, y, z); A.box(c, (w, .08, h), wood(col, 'X'), R=R, b=.02); [A.box(T(0, -.01, z), (w+.08, .10, .05), brass(), R=R, b=.012) for z in (-h/2, h/2)]; [A.box(T(x, -.01, 0), (.05, .10, h), brass(), R=R, b=.012) for x in (-w/2, w/2)]; [swirl(A, T((i-(n-1)/2)*w/(n+.3), -.055, 0), h*.30, brass('#d2a04a'), R=R, r=.014) for i in range(n)]
def rail(A, a, b, h=.62, m=None, post=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float); m = m or wood(TIM); L = np.linalg.norm(b-a); d = (b-a)/L; R = np.stack([d, np.cross((0, 0, 1), d), (0, 0, 1)], 1); n = max(1, int(round(L/post))); mx = wood(TIM, 'X')
    for i in range(n+1): p = a+(b-a)*i/n; A.box(p+V(0, 0, h/2), (.09, .09, h), m, b=.015); A.ball(p+V(0, 0, h+.05), (.06, .06, .07), m, seg=10)
    [A.box((a+b)/2+V(0, 0, z), (L, .055, .055), mx, R=R, b=.012) for z in (h*.92, h*.55, h*.12)]
    for i in range(n): p = a+(b-a)*(i+.5)/n; w = L/n; [A.box(p+V(0, 0, h*.34), (w*.98, .03, .03), mx, R=R@eul(0, s*math.atan(h*.40/w), 0), b=.006) for s in (-1, 1)]
def house(A, W=5., D=4., H=2.7, floors=1, base=.25, tile=TILE, tm=TIM, wl=WALL, bays=3, front='cua', openf=False, glow=0, rf=1.15, lan=True, signw=0, awn=None, col=None, balc=False):
    """nhà khung gỗ mái ngói, mặt tiền quay −Y"""
    A.box((0, 0, base/2), (W+.7, D+.7, base), g('brick', BRK, w=.7, hh=.25), b=.03); z = base; col = col or tm
    for f in range(floors):
        k = 1-.16*f; w, d, h = W*k, D*k, H*(1-.12*f); cw = wood(col); [A.cyl(V(-w/2+w*i/bays, sy*d/2, z), V(-w/2+w*i/bays, sy*d/2, z+h), .105, cw, seg=14) for i in range(bays+1) for sy in (-1, 1)]; [A.cyl(V(-w/2+w*i/bays, sy*d/2, z), V(-w/2+w*i/bays, sy*d/2, z+.10), .16, g('stone', '#8b8478'), seg=14) for i in range(bays+1) for sy in (-1, 1)]
        for sy in (-1, 1): [A.box((0, sy*d/2, z+h-q), (w+.3, .13, .16), wood(col, 'X'), b=.02) for q in (.10, .48)]
        [A.box((sx*w/2, 0, z+h-.10), (.13, d+.3, .16), wood(col, 'Y'), b=.02) for sx in (-1, 1)]
        for i in range(bays):
            x = -w/2+w*(i+.5)/bays; mid = i == bays//2
            if not (openf and f == 0): wallpanel(A, (x, -d/2, z), w/bays-.2, h-.52, kind=(front if mid and f == 0 else 'cua_so'), wl=wl, tm=tm, glow=glow)
            wallpanel(A, (x, d/2, z), w/bays-.2, h-.52, eul(0, 0, PI), wl=wl, tm=tm, glow=glow)
        [A.box((sx*w/2, 0, z+h/2-.2), (.12, d-.2, h-.4), g('plaster', wl), b=.01) for sx in (-1, 1)]; [lattice(A, (sx*(w/2+.06), 0, z+h*.55), d*.40, h*.34, eul(0, 0, sx*PI/2), wood(tm), glow=glow) for sx in (-1, 1)]
        for i in range(bays*3+1): x = -w/2+w*i/(bays*3); [(A.box((x, sy*(d/2+.10), z+h+.04), (.20, .30, .09), wood(col), b=.02), A.box((x, sy*(d/2+.18), z+h+.13), (.13, .46, .08), wood(col), b=.02)) for sy in (-1, 1)]
        if f < floors-1:
            roof(A, (0, 0, z+h+.12), w, d, .42, .62, .5, .30, tile, orn=False); z2 = z+h+.52
            if balc: q = W*(1-.16*(f+1))/2+.30; e = D*(1-.16*(f+1))/2+.30; A.box((0, 0, z2-.04), (2*q+.1, 2*e+.1, .08), wood(tm, 'X'), b=.01); rail(A, (-q, -e, z2), (q, -e, z2)); rail(A, (-q, e, z2), (q, e, z2)); rail(A, (-q, -e, z2), (-q, e, z2)); rail(A, (q, -e, z2), (q, e, z2))
            z = z2
        else: roof(A, (0, 0, z+h+.16), w, d, rf, .72, .45, .42, tile)
    if lan: [lantern(A, (s*W*.32, -D/2-.42, base+H-.18), e=1.2+glow*1.2) for s in (-1, 1)]
    if signw: sign(A, (0, -D/2-.13, base+H-.30), signw, .44)
    if awn: awning(A, (0, -D/2-.05, base+H-.62), W*.86, 1.15, awn)
def awning(A, c, w, d, col, c2=None, poles=0):
    c = np.asarray(c, float); n = 9
    for i in range(n): x0 = -w/2+w*i/n; m = g('cloth', col if i % 2 or not c2 else c2); A.sheet([[c+V(x0+w/n*(u+.5)*.995, -d*t, -.42*t+.05*math.sin(t*PI)*-1-(.06*(1-(2*u)**2)*0)) for u in (-.5, 0, .5)] for t in np.linspace(0, 1, 7)], m, th=.018); A.sheet([[c+V(x0+w/n*(u+.5)*.995, -d-.012, -.42-.20*t*(1-.55*abs(2*u)**2)) for u in (-.5, -.25, 0, .25, .5)] for t in (0, .5, 1)], m, th=.016)
    if poles: [A.cyl(c+V(s*w*.48, -d*.97, -.44), c+V(s*w*.48, -d*.97, -poles), .035, wood(TIM)) for s in (-1, 1)]
# ---------- nhà ----------
a_('KT001', 'Nhà dân một gian', 'kientruc', 3.6)(lambda A: house(A, 4.2, 3.6, 2.5, bays=3))
a_('KT002', 'Nhà dân hai tầng', 'kientruc', 4)(lambda A: house(A, 5.0, 4.2, 2.6, 2, bays=3, balc=True))
a_('KT003', 'Tửu quán hai tầng', 'kientruc', 4.6)(lambda A: house(A, 6.4, 4.8, 2.9, 2, bays=3, openf=True, tm='#6e3422', col=RED, signw=1.7, balc=True, awn='#9c2a22'))
a_('KT004', 'Khách điếm ba tầng', 'kientruc', 5)(lambda A: house(A, 7.0, 5.2, 2.8, 3, bays=3, tm='#5a3020', signw=1.9, balc=True))
a_('KT005', 'Tiệm bánh bao', 'kientruc', 3.6)(lambda A: (house(A, 4.4, 3.4, 2.6, bays=2, openf=True, signw=1.2, awn='#a8332a'), [PR.fix(A, i0, lambda v: v+V(x, -1.9, 1.18)) for x in (-1.0, .1, 1.1) for i0 in [len(A.v)] if PR.steamer(A, 3, 6) is None], table(A, (0, -1.95, .25), 3.2, .7, .90)))
a_('KT006', 'Xưởng nhuộm', 'kientruc', 4.5)(lambda A: (house(A, 4.8, 3.4, 2.5, bays=3, tm='#4a3426'), [A.cyl(V(x, -3.2, 0), V(x, -3.2, 2.5), .05, wood(TIM)) for x in (-2.2, 0, 2.2)], A.cyl(V(-2.3, -3.2, 2.4), V(2.3, -3.2, 2.4), .04, wood(TIM, 'X')), [A.sheet([[V(-1.9+.72*i+u*.55, -3.2+.05*math.sin(t*5+i), 2.42-1.7*t) for u in (0, .33, .66, 1)] for t in np.linspace(0, 1, 8)], g('cloth', c), th=.015) for i, c in enumerate(('#7a3a8a', '#b05a86', '#3f5a9a', '#8a5ab0', '#c08a3a'))]))
a_('KT007', 'Xưởng mộc', 'kientruc', 4)(lambda A: (house(A, 5.0, 3.6, 2.6, bays=2, openf=True, lan=False, wl='#a88a62'), [A.box((-1.6+.0*i, -2.6, .10+.17*i), (2.2, .2, .15), wood('#9a6236', 'X'), b=.02) for i in range(4)], table(A, (1.2, -2.5, 0), 1.8, .7, .8)))
a_('KT008', 'Tiệm kính', 'kientruc', 3.6)(lambda A: (house(A, 4.0, 3.4, 2.6, bays=2, signw=1.2, tm='#4a4a3a', awn='#38506a'),))
a_('KT009', 'Phủ quan', 'kientruc', 6)(lambda A: (house(A, 9.0, 5.0, 3.2, bays=5, base=.7, col=RED, signw=2.4, rf=1.5), steps(A, (0, -2.85, 0), 2.6, .7, 4), [stonelion(A, (s*2.4, -3.8, 0)) for s in (-1, 1)]))
a_('KT010', 'Công đường xử án', 'kientruc', 6)(lambda A: (house(A, 8.4, 5.4, 3.4, bays=5, base=.6, col='#33353f', tm='#3a3230', signw=2.2, openf=True, rf=1.5), steps(A, (0, -3.05, 0), 3.4, .6, 3), drum(A, (3.1, -3.7, 0))))
a_('KT011', 'Học viện cờ tướng', 'kientruc', 6)(lambda A: (house(A, 8.0, 5.0, 3.0, 2, bays=5, base=.55, tile='#3f5a56', col='#4a2e22', signw=2.2, balc=True), steps(A, (0, -2.85, 0), 2.4, .55, 3)))
a_('KT012', 'Chính điện Đỏ', 'kientruc', 9)(lambda A: palace(A, '#8a2a20', '#a8742c', '#b8862e'))
a_('KT013', 'Chính điện Đen', 'kientruc', 9)(lambda A: palace(A, '#2a2c34', '#33424e', '#8a8f96'))
a_('KT014', 'Kho lương', 'kientruc', 4)(lambda A: (house(A, 6.0, 4.0, 2.8, bays=3, lan=False, wl='#9a7a50', tm='#4a3222'), [sack(A, (2.0+.35*(i % 3), -2.5-.2*(i//3), .0+.26*(i//3))) for i in range(6)]))
a_('KT015', 'Chuồng ngựa', 'kientruc', 4)(lambda A: (roof(A, (0, 0, 2.5), 7, 3, .8, .6, .5, .25), [A.cyl(V(x, y, 0), V(x, y, 2.55), .10, wood(TIM)) for x in (-3.4, -1.13, 1.13, 3.4) for y in (-1.4, 1.4)], [rail(A, (x-1.05, -1.4, 0), (x+1.05, -1.4, 0), 1.05) for x in (-2.27, 2.27)], A.box((0, 1.4, 1.1), (6.8, .10, 2.2), wood('#6b4a30', 'X'), b=.02), [hay(A, (x, .6, 0)) for x in (-2.3, 0, 2.3)]))
a_('KT016', 'Lều doanh trại', 'kientruc', 3)(lambda A: tent(A, '#a8352a'))
a_('KT017', 'Nhà tù', 'kientruc', 4)(lambda A: (A.box((0, 0, 1.6), (6, 4, 3.2), g('brick', '#77726a'), b=.05), roof(A, (0, 0, 3.25), 6, 4, .8, .5, .5, .2), [(A.box((x, -2.02, 1.3), (1.2, .10, 2.0), g('plain', '#120e0c'), b=.02), [A.cyl(V(x-.5+.2*i, -2.08, .3), V(x-.5+.2*i, -2.08, 2.3), .028, g('metal', '#4a4a4c')) for i in range(6)], [A.box((x, -2.10, z), (1.3, .07, .07), g('metal', '#4a4a4c'), b=.01) for z in (.4, 1.3, 2.25)]) for x in (-1.9, 0, 1.9)]))
a_('KT018', 'Đình nghỉ lục giác', 'kientruc', 3)(lambda A: pavil(A))
a_('KT019', 'Nhà gỗ ven rừng', 'kientruc', 3.6)(lambda A: (house(A, 3.8, 3.2, 2.3, bays=2, lan=False, wl='#8a6a44', tile='#6a5a40', tm='#4a3020'), [A.cyl(V(-2.6, .3+.22*i, .11+.0*i), V(-1.9-.0, .3+.22*i, .11), .10, wood('#8a5a34', 'X')) for i in range(5)]))
a_('KT020', 'Quầy lĩnh lương', 'kientruc', 3)(lambda A: (roof(A, (0, 0, 2.6), 3.2, 2.0, .7, .5, .45, .28), [A.cyl(V(x, y, 0), V(x, y, 2.65), .09, wood(RED)) for x in (-1.5, 1.5) for y in (-.9, .9)], A.box((0, .9, 1.3), (3.0, .08, 2.6), wood('#6b3a26', 'X'), b=.02), A.box((0, -.75, .52), (2.9, .5, 1.04), wood('#7a4428', 'X'), b=.03), A.box((0, -.75, 1.07), (3.1, .66, .07), wood('#5a3020', 'X'), b=.02), sign(A, (0, -.98, 2.30), 1.6, .42), [A.cyl(V(x, -.42, 1.1), V(x, -.42, 2.1), .018, wood(TIM)) for x in np.linspace(-1.35, 1.35, 13)]))
def palace(A, col, tile, gd):
    b = g('stone', '#b5ab98', scale=.8); [A.box((0, 0, .35+.7*i), (16-2.2*i, 11-2.0*i, .7), b, b=.05) for i in range(3)]; [rail(A, (-8+1.1*i+s0*0, -5.5+1.0*i, .7+.7*i), (-1.9, -5.5+1.0*i, .7+.7*i), .6, b) or rail(A, (1.9, -5.5+1.0*i, .7+.7*i), (8-1.1*i, -5.5+1.0*i, .7+.7*i), .6, b) for i in range(3) for s0 in (0,)]; steps(A, (0, -5.5, 0), 3.4, 2.1, 12, 3.2); i0 = len(A.v); house(A, 10.5, 6.2, 3.6, 2, base=.2, bays=7, tile=tile, col=col, tm=col, wl='#c9a878', signw=2.6, rf=1.9); PR.fix(A, i0, lambda v: v+V(0, .4, 2.1)); [A.lathe([(.30, 0), (.42, .05), (.30, .12), (.46, .42), (.52, .62), (.48, .66), (.40, .62), (.01, .55)], g('metal', gd), c=(s*3.0, -4.4, .7)) for s in (-1, 1)]
def pavil(A, r=1.9):
    A.lathe([(.01, 0), (r+.35, 0), (r+.35, .25), (r+.25, .30), (.01, .30)], g('stone', '#a79c88'), seg=6); [A.cyl(V(r*math.cos(a), r*math.sin(a), .3), V(r*math.cos(a), r*math.sin(a), 2.7), .09, wood(RED)) for a in np.arange(6)*PI/3]; m = g('stone', TILE, scale=2.2); th = np.linspace(0, 2*PI, 48, endpoint=False); k = 1/np.cos((th % (PI/3))-PI/6)*math.cos(PI/6); f = lambda s, o=0: np.stack([np.cos(th)*k*(r+.75)*s, np.sin(th)*k*(r+.75)*s, 2.72+1.35*max(1-s, 0)**1.6+.30*s**5*((k-k.min())/(k.max()-k.min()))**3+o], 1); A.loft([f(s) for s in (.02, .2, .4, .6, .8, 1)]+[f(s, -.10) for s in (1, .6, .2)], m); [A.tube([f(s, .05)[i] for s in np.linspace(.05, 1.02, 8)], .05 if i % 8 else .085, m, seg=7) for i in range(0, 48, 2)]; A.lathe([(.10, 0), (.16, .1), (.10, .22), (.18, .34), (.02, .62)], m, c=(0, 0, 4.02)); [rail(A, (r*math.cos(a), r*math.sin(a), .3), (r*math.cos(a+PI/3), r*math.sin(a+PI/3), .3), .5) for a in np.arange(5)*PI/3]
def tent(A, col):
    m = g('cloth', col); n = 24; th = np.linspace(0, 2*PI, n, endpoint=False); f = lambda r, z: np.stack([np.cos(th)*r*(1+.02*np.cos(th*12)), np.sin(th)*r*(1+.02*np.cos(th*12)), np.full(n, z)], 1); A.loft([f(1.9, 0), f(1.95, .9), f(2.0, 1.5), f(2.12, 1.52), f(1.3, 2.15), f(.55, 2.75), f(.08, 3.2)], m, cap=(0, 1)); A.loft([f(1.97, 1.44), f(2.16, 1.46), f(2.16, 1.56), f(1.95, 1.64)], g('cloth', '#c89a3a'), cap=(0, 0)); A.cyl(V(0, 0, 3.0), V(0, 0, 3.7), .04, wood(TIM)); A.ball((0, 0, 3.75), .09, brass()); A.box((0, -1.90, .75), (.9, .2, 1.5), g('plain', '#1a100c'), b=.05); [A.sheet([[V(s*(.45+u*.30*(1-t*.3)), -2.03-.06*u, 1.5-1.45*t) for u in (0, .5, 1)] for t in (0, .5, 1)], g('cloth', '#c89a3a'), th=.03) for s in (-1, 1)]; [A.tube([V(2.05*math.cos(a), 2.05*math.sin(a), 1.5), V(2.9*math.cos(a), 2.9*math.sin(a), 0)], .012, g('cloth', '#a88a5a'), seg=5) for a in np.arange(8)*PI/4+PI/8]
# ---------- thành quách ----------
@a_('KT021', 'Đoạn tường thành', 'kientruc', 5)
def citywall(A, L=8, H=5.2, T=2.0, col=BRK):
    m = g('brick', col, w=.9, hh=.38); A.box((0, 0, H/2), (L, T, H), m, b=.02, taper=(1, .84)); A.box((0, 0, H+.05), (L, T*.98, .18), g('stone', '#a08a68'), b=.03); n = int(L/1.0); [A.box((-L/2+L*(i+.5)/n, -T*.43, H+.50), (L/n*.60, .34, .78), g('stone', col, scale=1.6), b=.05) for i in range(n)]; A.box((0, T*.43, H+.35), (L, .24, .5), m, b=.03)
@a_('KT022', 'Cổng thành có lầu', 'kientruc', 9)
def gate(A, col='#6b2a20', H=5.6, bc=BRK, fl='#a3261d'):
    m = g('brick', bc, w=.9, hh=.38); W, T, r, h0 = 11, 4.2, 1.75, 2.3; [A.box((s*(W/2+r)/2, 0, H/2), (W/2-r, T, H), m, b=.03) for s in (-1, 1)]; n = 15; a = np.linspace(0, PI, n)
    for y in (-T/2, T/2):
        pass
    G = []; top = lambda q: V(q, 0, H)
    for i in range(n-1):
        p = [V(math.cos(b)*r, 0, h0+math.sin(b)*r) for b in a[i:i+2]]; q = [V(x[0], 0, H) for x in p]; v = np.array([w+V(0, y, 0) for y in (-T/2, T/2) for w in (p[0], p[1], q[1], q[0])]); A.add(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2)], m)
        c = (a[i]+a[i+1])/2; [A.box((math.cos(c)*(r+.22), y, h0+math.sin(c)*(r+.22)), (.44, .16, .40), g('stone', '#a08c6c'), R=eul(0, -c, 0), b=.03) for y in (-T/2-.05, T/2+.05)]
    [A.box((s*(r+.22), y, h0/2), (.44, .16, h0), g('stone', '#a08c6c'), b=.03) for s in (-1, 1) for y in (-T/2-.05, T/2+.05)]; A.box((0, 0, H+.08), (W+.3, T+.3, .18), g('stone', '#a08a68'), b=.03); [A.box((-W/2+W*(i+.5)/11, y, H+.52), (.62, .34, .78), g('stone', bc, scale=1.6), b=.05) for i in range(11) for y in (-T/2,)]
    for s in (-1, 1): R = eul(0, 0, s*1.15); A.box(V(s*r*.98, -.4, 1.75)+R@V(-s*.80, 0, 0), (1.62, .14, 3.4), wood('#5a2418'), R=R, b=.02); [A.ball(V(s*r*.98, -.4, .6+.55*j)+R@V(-s*(.3+.35*i), -.09, 0), .05, brass(), seg=8) for i in range(4) for j in range(5)]
    i0 = len(A.v); house(A, 7.0, 2.9, 2.6, 1, base=.15, bays=5, col=col, tm=col, signw=2.2, rf=1.3); PR.fix(A, i0, lambda v: v+V(0, .2, H+.1)); [banner(A, (s*4.7, -1.4, H+.1), fl) for s in (-1, 1)]
@a_('KT023', 'Tháp canh', 'kientruc', 4)
def tower(A, col='#6b3a26', H=5.0):
    A.box((0, 0, H/2), (3.6, 3.6, H), g('brick', BRK, w=.8, hh=.36), b=.04, taper=(.86, .86)); i0 = len(A.v); house(A, 3.0, 3.0, 2.2, 1, base=.2, bays=3, openf=True, col=col, tm=col, lan=False, rf=1.3); PR.fix(A, i0, lambda v: v+V(0, 0, H)); [rail(A, a+V(0, 0, H+.15), b+V(0, 0, H+.15), .7) for a, b in ((V(-1.75, -1.75, 0), V(1.75, -1.75, 0)), (V(1.75, -1.75, 0), V(1.75, 1.75, 0)), (V(-1.75, 1.75, 0), V(1.75, 1.75, 0)), (V(-1.75, -1.75, 0), V(-1.75, 1.75, 0)))]
@a_('KT024', 'Cầu đá vòm', 'kientruc', 6)
def bridge(A, L=11., W=3.0, h=1.7):
    m = g('brick', '#a39782', w=.8, hh=.32); s = g('stone', '#b3a892'); z = lambda x: h*math.cos(x/L*PI)**1.0 if abs(x) < L/2 else 0; xs = np.linspace(-L/2, L/2, 25); A.sheet([[V(x, y, z(x)+.12) for x in xs] for y in (-W/2, 0, W/2)], s, th=.24)
    for sy in (-1, 1):
        lo = [max(-1.2, 1.25*math.sqrt(max(1-(x/2.6)**2, 0))-1.1) if abs(x) < 2.6 else -1.2 for x in xs]; A.sheet([[V(x, sy*W/2, z(x)), V(x, sy*W/2, l)] for x, l in zip(xs, lo)][::sy], m, th=.22); [A.box((x, sy*W/2, z(x)+.52), (.22, .22, .80), s, b=.03) for x in xs[::3]]; [A.lathe([(.08, 0), (.13, .06), (.10, .16), (.02, .24)], s, c=(x, sy*W/2, z(x)+.92), seg=10) for x in xs[::3]]; A.tube([V(x, sy*W/2, z(x)+.72) for x in xs], .07, s, n=40, seg=8)
        for i in range(0, 24, 3): x0, x1 = xs[i], xs[i+3]; A.box(((x0+x1)/2, sy*W/2, (z(x0)+z(x1))/2+.40), (abs(x1-x0)*.9, .09, .42), s, R=eul(0, -math.atan((z(x1)-z(x0))/(x1-x0)), 0), b=.02)
    [A.box((x, y, z(x)+.245), (.40, W/4*.96, .05), g('stone', '#a89a82'), R=eul(0, -math.atan((z(x+.1)-z(x-.1))/.2), 0), b=.012) for x in np.arange(-L/2+.25, L/2, .43) for y in np.linspace(-W*.375, W*.375, 4)]
@a_('KT025', 'Bến đò gỗ', 'kientruc', 4)
def dock(A, L=6., W=2.4): [A.box((-W/2+0*i, 0, 0), (0.001,)*3, wood(TIM), b=0) for i in ()]; [A.box((0, -L/2+L*(i+.5)/22, .30+.006*math.sin(i*5)), (W*(1+.02*math.sin(i*3)), L/22*.93, .07), wood(['#7a5236', '#6b4630', '#8a6040'][i % 3], 'X'), b=.012) for i in range(22)]; [A.cyl(V(s*W*.46, y, -1.2), V(s*W*.46, y, .30+(.55 if j % 2 == 0 else 0)), .09, wood('#4a3022')) for s in (-1, 1) for j, y in enumerate(np.linspace(-L/2+.2, L/2-.2, 5))]; [A.torus((s*W*.46, -L/2+.2, .62), .10, .022, g('cloth', '#b08a56'), seg=14) for s in (-1, 1)]
@a_('KT026', 'Cổng chào phố', 'kientruc', 4)
def arch(A, col=RED): [A.cyl(V(x, 0, 0), V(x, 0, 4.0 if abs(x) < 2 else 3.2), .15, wood(col)) for x in (-2.9, -1.6, 1.6, 2.9)]; [A.box((x, 0, .25), (.55, .8, .5), g('stone', '#a79c88'), b=.05) for x in (-2.9, -1.6, 1.6, 2.9)]; A.box((0, 0, 3.75), (3.8, .2, .3), wood(col, 'X'), b=.03); A.box((0, 0, 3.1), (6.4, .18, .26), wood(col, 'X'), b=.03); sign(A, (0, -.06, 3.42), 1.7, .44); roof(A, (0, 0, 4.0), 3.4, .5, .55, .45, .6, .26); [roof(A, (s*2.3, 0, 3.25), 1.3, .4, .38, .35, .5, .2, orn=False) for s in (-1, 1)]; [lantern(A, (x, -.1, 3.0)) for x in (-1.1, 1.1)]
@a_('KT027', 'Đài cờ khổng lồ', 'kientruc', 7)
def bigboard(A, s=1.3):
    A.box((0, 0, .18), (s*9.4, s*10.6, .36), g('stone', '#8f8472', scale=.8), b=.05); m = g('stone', '#cbb78e', scale=1.2); A.box((0, 0, .38), (s*9.0, s*10.2, .06), m, b=.01); l = g('plain', '#4a2a1c'); P = lambda i, j: V((i-4)*s, (j-4.5)*s, .415); L = lambda a, b: A.box((a+b)/2, (max(abs(b-a)[0], .045), max(abs(b-a)[1], .045), .014), l, b=.002); [L(P(0, j), P(8, j)) for j in range(10)]; [[L(P(i, a), P(i, b)) for a, b in (((0, 9),) if i in (0, 8) else ((0, 4), (5, 9)))] for i in range(9)]; [A.cyl(P(a, j), P(b, j+2), .02, l, seg=6) for j in (0, 7) for a, b in ((3, 5), (5, 3))]; [A.cyl(P(i, j), P(i, j)+V(0, 0, .012), .09, g('metal', '#b98a3a'), seg=16, bev=.003) for i in range(9) for j in range(10)]
@a_('KT028', 'Cung lát chín giao điểm', 'kientruc', 5)
def ninepal(A, s=2.0):
    A.box((0, 0, .12), (s*2+2.4, s*2+2.4, .24), g('stone', '#b5a98f', scale=.8), b=.04); gd = g('metal', '#b98a3a'); l = lambda a, b: A.cyl(V(*a, .245), V(*b, .245), .035, gd, seg=8); [l((-s, y), (s, y)) for y in (-s, 0, s)]; [l((x, -s), (x, s)) for x in (-s, 0, s)]; l((-s, -s), (s, s)); l((-s, s), (s, -s)); [A.lathe([(.01, 0), (.34, 0), (.34, .02), (.30, .035), (.01, .035)], g('stone', '#8a3024'), c=(x, y, .24)) for x in (-s, 0, s) for y in (-s, 0, s)]
# ---------- đồ dùng ----------
@a_('DC034', 'Bàn gỗ', 'daocu', 1.2)
def table(A, c=(0, 0, 0), w=1.4, d=.75, h=.72, m='#7a4a2c'): c = np.asarray(c, float); [A.box(c+V(-w/2+w*(i+.5)/5 if False else 0, -d/2+d*(i+.5)/4, h), (w, d/4*.97, .06), wood(m, 'X'), b=.012) for i in range(4)]; [A.box(c+V(sx*(w/2-.10), sy*(d/2-.09), h/2-.02), (.09, .09, h-.03), wood(m), b=.015) for sx in (-1, 1) for sy in (-1, 1)]; [A.box(c+V(0, sy*(d/2-.09), h-.12), (w-.2, .04, .10), wood(m, 'X'), b=.01) for sy in (-1, 1)]; [A.box(c+V(sx*(w/2-.10), 0, .16), (.05, d-.2, .05), wood(m, 'Y'), b=.01) for sx in (-1, 1)]
a_('DC035', 'Ghế đẩu', 'daocu', .6)(lambda A: table(A, (0, 0, 0), .42, .36, .42))
a_('DC036', 'Ghế băng dài', 'daocu', 1.0)(lambda A: table(A, (0, 0, 0), 1.3, .32, .42, '#6b4028'))
@a_('DC037', 'Thùng gỗ đai sắt', 'daocu', .7)
def barrel(A, c=(0, 0, 0), k=1.): w = wood('#7a4e30'); c = np.asarray(c, float); A.lathe([(.01, 0), (.24, 0), (.27, .02), (.32, .35), (.27, .68), (.24, .70), (.22, .66), (.01, .66)], w, c=c, R=np.eye(3)*k, seg=22); [A.torus(c+V(0, 0, z)*k, r*k, .016*k, g('metal', '#4a4644'), seg=26, s2=6) for z, r in ((.10, .292), (.24, .317), (.46, .317), (.60, .292))]
@a_('DC038', 'Hòm gỗ', 'daocu', .7)
def crate(A, c=(0, 0, 0), s=.6): c = np.asarray(c, float); A.box(c+V(0, 0, s/2), (s*.94, s*.94, s*.94), wood('#8a5c38', 'X'), b=.01); [A.box(c+V(x*s*.45, y*s*.45, s/2), (s*.13, s*.13, s), wood('#6b4228'), b=.012) for x in (-1, 1) for y in (-1, 1)]; [A.box(c+V(0, y*s*.47, z), (s*.8, s*.07, s*.13), wood('#6b4228', 'X'), b=.01) for y in (-1, 1) for z in (s*.07, s*.93)]; [A.box(c+V(x*s*.47, 0, z), (s*.07, s*.8, s*.13), wood('#6b4228', 'Y'), b=.01) for x in (-1, 1) for z in (s*.07, s*.93)]
@a_('DC039', 'Bao gạo', 'daocu', .6)
def sack(A, c=(0, 0, 0), k=1.): c = np.asarray(c, float); A.ball(c+V(0, 0, .17*k), V(.27, .20, .18)*k, g('cloth', '#c2a878'), e=2.8, seg=20); A.tube([c+V(.22, 0, .20)*k, c+V(.30, 0, .23)*k, c+V(.36, 0, .27)*k], lambda t: k*(.05+.04*t*t), g('cloth', '#c2a878'), seg=10); A.torus(c+V(.28, 0, .22)*k, .055*k, .012*k, g('cloth', '#7a5a34'), R=X90, seg=12)
@a_('DC040', 'Giỏ hoa quả', 'daocu', .7)
def basket(A, c=(0, 0, 0), col='#d0702a', r=.26):
    c = np.asarray(c, float); A.lathe([(.01, 0), (r*.75, 0), (r*.9, .10), (r, .20), (r*1.04, .22), (r*.96, .22), (r*.85, .12), (.01, .11)], g('leather', '#b98a52'), c=c, seg=26); [A.torus(c+V(0, 0, z), r*(.80+z*.95), .011, g('cloth', '#8a6236'), seg=26, s2=5) for z in (.03, .08, .13, .18, .22)]; rng = np.random.default_rng(int(r*100)+len(col)); [A.ball(c+V(math.cos(i*2.4)*r*.72*math.sqrt((i+.5)/16), math.sin(i*2.4)*r*.72*math.sqrt((i+.5)/16), .22+.075*(1-i/16)*1.3), r*.23, g('gloss', col, r=.35), seg=12) for i in range(16)]
@a_('DC041', 'Trống trận', 'daocu', 1.0)
def drum(A, c=(0, 0, 0), k=1.): c = np.asarray(c, float); R = eul(PI/2, 0, 0); T = c+V(0, 0, .95*k); A.lathe([(.30, -.34), (.38, -.20), (.41, 0), (.38, .20), (.30, .34)], g('gloss', '#9c241c', r=.35), c=T, R=R*k, seg=30); [A.lathe([(.01, z), (.29, z), (.315, z*.96)][::(1 if z < 0 else 1)], g('food', '#e8d8b4'), c=T, R=R*k, seg=30) for z in (-.345, .345)]; [A.ball(T+R@V(math.cos(a)*.315, math.sin(a)*.315, z)*k, .018*k, brass(), seg=6) for a in np.arange(16)*PI/8 for z in (-.31, .31)]; [A.box(c+V(x*.36, y*.22, .33)*k, V(.07, .07, .85)*k, wood('#5a2a1c'), R=eul(-y*.25, x*.12, 0), b=.012) for x in (-1, 1) for y in (-1, 1)]; [A.box(c+V(0, y*.22, .55)*k, V(.8, .06, .06)*k, wood('#5a2a1c', 'X'), b=.01) for y in (-1, 1)]
@a_('DC042', 'Cờ phướn', 'daocu', 1.6)
def banner(A, c=(0, 0, 0), col='#a3261d', H=3.4, em='#d9a648', w=.62): c = np.asarray(c, float); A.box(c+V(0, 0, .14), (.46, .46, .28), g('stone', '#a79c88'), b=.05); A.cyl(c+V(0, 0, .2), c+V(0, 0, H), .040, wood('#6b3a26')); A.ball(c+V(0, 0, H+.05), .07, brass()); A.cyl(c+V(-.08, 0, H-.18), c+V(w+.18, 0, H-.18), .022, wood('#6b3a26', 'X')); m = g('cloth', col); A.sheet([[c+V(.06+u*w, .03*math.sin(t*6+u*2)*t, H-.2-1.75*t) for u in np.linspace(0, 1, 6)] for t in np.linspace(0, 1, 12)], m, th=.014); A.sheet([[c+V(.06+u*w, .03*math.sin(t*6+u*2)*t-.002, H-.2-1.75*t) for u in np.linspace(0, 1, 6)] for t in (.93, 1.0)], g('cloth', '#d09a38'), th=.022); swirl(A, c+V(.06+w/2, -.03, H-1.0), .17, g('cloth', em), r=.016)
a_('DC043', 'Đèn lồng đỏ', 'daocu', .5)(lambda A: lantern(A, (0, 0, .7), .20))
@a_('DC044', 'Trụ đèn đá', 'daocu', .9)
def stonelamp(A, c=(0, 0, 0)): s = g('stone', '#9a9182'); c = np.asarray(c, float); A.lathe([(.01, 0), (.30, 0), (.30, .08), (.14, .16), (.11, .60), (.22, .70), (.24, .76), (.01, .76)], s, c=c, seg=8); [A.box(c+V(math.cos(a)*.15, math.sin(a)*.15, .90), (.05, .05, .28), s, b=.01) for a in np.arange(4)*PI/2+PI/4]; A.ball(c+V(0, 0, .88), .075, g('glow', '#ffb23a', e=6)); A.lathe([(.01, 1.04), (.32, 1.02), (.34, 1.08), (.12, 1.24), (.07, 1.32), (.01, 1.40)], s, c=c, seg=8)
@a_('DC045', 'Sư tử đá', 'daocu', 1.2)
def stonelion(A, c=(0, 0, 0), k=1.): s = g('stone', '#a59b8a', scale=2); c = np.asarray(c, float); T = lambda *q: c+V(*q)*k; A.box(T(0, 0, .22), V(.62, .86, .44)*k, s, b=.05*k); A.ball(T(0, .10, .78), V(.24, .30, .32)*k, s); A.ball(T(0, -.12, 1.12), V(.25, .23, .24)*k, s, e=2.6); [A.ball(T(math.cos(a)*.24, -.02, 1.12+math.sin(a)*.24), .085*k, s, seg=8) for a in np.linspace(-.6, PI+.6, 11)]; [A.tube([T(x*.14, -.10, .80), T(x*.15, -.20, .62), T(x*.15, -.24, .48)], .075*k, s) for x in (-1, 1)]; [A.ball(T(x*.15, -.29, .49), V(.085, .11, .06)*k, s, seg=10) for x in (-1, 1)]; A.ball(T(0, -.33, 1.05), V(.13, .09, .09)*k, s); [A.ball(T(x*.09, -.33, 1.19), .035*k, g('stone', '#5a5248'), seg=8) for x in (-1, 1)]
@a_('DC046', 'Đống rơm', 'daocu', .9)
def hay(A, c=(0, 0, 0)): c = np.asarray(c, float); m = g('fur', '#c9a044'); [A.box(c+V(x, 0, z), (.62, .46, .30), m, b=.05) for x, z in ((-.33, .15), (.33, .15), (0, .45))]; rng = np.random.default_rng(4); [A.tube([q, q+V(*rng.normal(0, .12, 2), .10), q+V(*rng.normal(0, .2, 2), .02)], .008, m, seg=4, n=4) for q in [c+V(math.cos(a)*.42*r, math.sin(a)*.34*r, .62*(1-r)) for a, r in zip(rng.uniform(0, 6.3, 70), rng.uniform(.2, 1, 70))]]
@a_('DC047', 'Giếng đá', 'daocu', 1.3)
def well(A): A.lathe([(.62, 0), (.66, .05), (.64, .62), (.70, .66), (.70, .76), (.52, .76), (.50, .1), (.01, .1)], g('brick', '#9a9080', w=.4, hh=.2), seg=28); A.lathe([(.01, .30), (.50, .30)], g('water', '#1f3a44'), cap=(1, 0)); [A.cyl(V(s*.78, 0, 0), V(s*.78, 0, 1.75), .055, wood(TIM)) for s in (-1, 1)]; A.cyl(V(-.88, 0, 1.45), V(.88, 0, 1.45), .06, wood(TIM, 'X')); roof(A, (0, 0, 1.75), 1.5, .8, .4, .22, .5, .12, orn=False, rib=.2); A.tube([V(.1, 0, 1.42), V(.1, 0, 1.0)], .012, g('cloth', '#b08a56')); A.lathe([(.01, 0), (.13, 0), (.16, .24), (.14, .24), (.12, .03), (.01, .03)], wood('#7a4e30'), c=(.1, 0, .78))
@a_('DC048', 'Xe cút kít chở hàng', 'daocu', 1.3)
def cart(A): A.box((0, 0, .62), (1.0, 1.5, .07), wood('#7a4a2c', 'Y'), b=.012); [A.box((s*.48, 0, .80), (.05, 1.5, .30), wood('#6b4028', 'Y'), b=.012) for s in (-1, 1)]; A.box((0, .73, .80), (1.0, .05, .30), wood('#6b4028', 'X'), b=.012); [A.cyl(V(s*.40, -2.0, .72), V(s*.40, .6, .56), .035, wood('#6b4028', 'Y')) for s in (-1, 1)]; [wheel2(A, V(s*.60, .15, .45), .45) for s in (-1, 1)]; [sack(A, (x, y, .66)) for x, y in ((-.2, .3), (.2, -.2))]; barrel(A, (.2, .42, .66), .7)
def wheel2(A, c, r): R = X90; w = wood('#5a3420'); A.torus(c, r*.92, r*.10, w, R=R, seg=30); A.torus(c, r*1.0, r*.035, g('metal', '#6a6058'), R=R, seg=30); [A.box(c+R@V(math.cos(a)*r*.46, math.sin(a)*r*.46, 0), (.05, .05, r*.86), w, R=np.stack([V(1, 0, 0), np.cross(R@V(math.cos(a), math.sin(a), 0), V(1, 0, 0)), R@V(math.cos(a), math.sin(a), 0)], 1), b=.01) for a in np.arange(8)*PI/4]; A.cyl(c-V(.10, 0, 0), c+V(.10, 0, 0), r*.18, brass())
@a_('VK010', 'Chiến xa bánh đồng', 'vukhi', 2)
def chariot(A, col='#8a2a20', em='#b98a3c'): b = g('metal', em); w = g('leather', col); A.box((0, 0, .72), (1.35, 1.2, .12), wood('#5a3020', 'Y'), b=.03); th = np.linspace(-1.9, 1.9, 21); A.sheet([[V(math.sin(a)*.68, -math.cos(a)*.62, z) for a in th] for z in np.linspace(.76, 1.42, 6)], w, th=.05); [A.tube([V(math.sin(a)*.70, -math.cos(a)*.64, z) for a in th], .035, b, n=40) for z in (.80, 1.42)]; swirl(A, V(0, -.68, 1.10), .24, b, r=.022); [wheel2(A, V(s*.86, .08, .60), .60) for s in (-1, 1)]; [A.ball(V(s*1.02, .08, .60), (.12, .09, .09), b) for s in (-1, 1)]; A.tube([V(0, -.5, .70), V(0, -1.5, .74), V(0, -2.5, 1.0)], .05, wood('#5a3020', 'Y'), n=16); A.cyl(V(-.7, -2.45, 1.0), V(.7, -2.45, 1.0), .04, wood('#5a3020', 'X')); banner(A, (.45, .45, .75), col, 2.2, w=.45)
@a_('DC049', 'Thuyền đò', 'daocu', 2.4)
def boat(A, L=4.6):
    m = wood('#7a5034', 'Y'); n = 21; t = np.linspace(-1, 1, n); f = lambda y, k, o: [V(math.sin(a)*.72*k*(1-abs(y)**3.0*.72), y*L/2, .52-.50*k*math.cos(a)**1+.42*abs(y)**2.6+o) for a in np.linspace(-1.45, 1.45, 11)]; A.sheet([f(y, 1, 0) for y in t][::-1], m, th=.06); [A.tube([V(s*.72*.993*(1-abs(y)**3*.72), y*L/2, .47+.42*abs(y)**2.6) for y in t], .045, wood('#5a3622', 'Y'), n=40) for s in (-1, 1)]; [A.box((0, y, .36), (1.15, .30, .05), wood('#8a5c38', 'X'), b=.01) for y in (-1.2, 0, 1.2)]; [A.box((0, y, .10), (.8, .20, .03), wood('#6b4630', 'X'), b=.008) for y in np.arange(-1.6, 1.7, .22)]; G = [[V(math.sin(a)*.66, y, .48+math.cos(a)*.72) for a in np.linspace(-1.55, 1.55, 13)] for y in np.linspace(.35, 1.75, 6)]; A.sheet(G[::-1], g('leather', '#b08c54'), th=.035); [A.tube(q, .022, wood('#5a3622'), n=22) for q in G[::1]]
@a_('DC050', 'Ngai vàng', 'daocu', 1.3)
def throne(A, col='#8a1f1a', em='#b98a3c'): b = g('metal', em); r = g('gloss', col, r=.3); A.box((0, 0, .15), (1.5, 1.1, .30), r, b=.03); A.box((0, .02, .58), (1.1, .75, .14), r, b=.04); A.box((0, 0, .68), (.95, .66, .10), g('silk', '#b98a3a'), b=.04); [A.box((x*.48, y*.32, .42), (.10, .10, .30), r, b=.02) for x in (-1, 1) for y in (-1, 1)]; A.box((0, .36, 1.22), (1.1, .10, 1.1), r, b=.04); swirl(A, V(0, .29, 1.25), .30, b, r=.022); [A.tube([V(s*.55, .36, .7), V(s*.60, .36, 1.5), V(s*.42, .36, 1.95), V(s*.12, .36, 1.88), V(0, .36, 2.05)], .05, b, n=26) for s in (-1, 1)]; [A.tube([V(s*.54, .32, .95), V(s*.58, -.05, .98), V(s*.56, -.38, .92), V(s*.56, -.42, 1.06), V(s*.56, -.34, 1.08)], .045, b, n=20) for s in (-1, 1)]; steps(A, (0, -.55, 0), 1.3, .3, 2, .5)
@a_('DC051', 'Bình phong', 'daocu', 1.6)
def screen(A): [(lambda R, c: (A.box(c, (.78, .05, 1.8), g('silk', '#c9a86a'), R=R, b=.01), [A.box(c+R@V(x, 0, 0), (.05, .07, 1.9), wood(RED), R=R, b=.01) for x in (-.40, .40)], [A.box(c+R@V(0, 0, z), (.80, .07, .06), wood(RED, 'X'), R=R, b=.01) for z in (-.9, -.45, .9)], swirl(A, c+R@V(0, -.035, .25), .24, brass(), R=R, r=.012)))(eul(0, 0, .35*(-1)**i), V((i-1.5)*.76, 0, 1.0)) for i in range(4)]
@a_('DC052', 'Kệ thẻ tre', 'daocu', 1.3)
def shelf(A): [A.box((s*.75, 0, .95), (.06, .40, 1.9), wood(TIM), b=.012) for s in (-1, 1)]; [A.box((0, 0, z), (1.5, .40, .05), wood(TIM, 'X'), b=.01) for z in (.05, .5, .95, 1.4, 1.88)]; [A.cyl(V(-.62+.135*i, -.17, z+.075+.09*(j)), V(-.62+.135*i, .17, z+.075+.09*(j)), .055, g('cloth', ['#d8c8a0', '#c4a868', '#b98a4a'][(i+j) % 3]), seg=12) for z in (.08, .53, .98, 1.43) for i in range(10) for j in range(2) if (i*7+j*3+int(z*10)) % 5]
@a_('DC053', 'Giá binh khí', 'daocu', 1.3)
def rack(A): [A.box((s*.8, 0, .6), (.08, .08, 1.2), wood(TIM), b=.012) for s in (-1, 1)]; [A.box((s*.8, 0, .04), (.10, .6, .08), wood(TIM, 'Y'), b=.012) for s in (-1, 1)]; [A.box((0, 0, z), (1.7, .07, .07), wood(TIM, 'X'), b=.012) for z in (.35, 1.05)]; [(lambda i0: (PR.spear(A, ['#c62a22', '#2c5f86'][i % 2]), PR.fix(A, i0, lambda v: (v@eul(-.10, 0, 0).T)+V((i-1.5)*.4, -.10, .78))))(len(A.v)) for i in range(4)]
@a_('DC054', 'Bếp lò nồi lớn', 'daocu', 1.0)
def stove(A): A.box((0, 0, .38), (1.3, .85, .76), g('brick', '#9a6a4a', w=.3, hh=.12), b=.04); A.box((0, -.43, .28), (.36, .04, .34), g('plain', '#140c08'), b=.01); A.ball((0, -.40, .20), (.13, .05, .07), g('glow', '#ff7a1a', e=8)); A.lathe([(.01, .62), (.30, .66), (.40, .86), (.44, .87), (.38, .84), (.27, .72), (.01, .70)], g('metal', '#3a3836'), seg=28, cap=(0, 0)); A.lathe([(.01, .81), (.37, .81)], g('gloss', '#c98a3a', r=.15), cap=(1, 0))
@a_('DC055', 'Lư hương', 'daocu', .8)
def censer(A): b = g('metal', '#8a6a34'); A.lathe([(.01, .22), (.16, .22), (.27, .34), (.29, .50), (.22, .58), (.27, .64), (.27, .68), (.21, .68), (.18, .58), (.01, .56)], b, seg=26); [A.tube([V(math.cos(a)*.17, math.sin(a)*.17, .28), V(math.cos(a)*.25, math.sin(a)*.25, .14), V(math.cos(a)*.22, math.sin(a)*.22, 0)], .035, b) for a in (0, 2.09, 4.19)]; [A.tube([V(s*.26, 0, .60), V(s*.38, 0, .66), V(s*.36, 0, .84), V(s*.28, 0, .86)], .022, b) for s in (-1, 1)]; [A.cyl(V(x, 0, .56), V(x*1.3, .01, .98), .006, g('plain', '#a8352a')) for x in (-.05, 0, .05)]
@a_('DC056', 'Chiêng đồng', 'daocu', 1.1)
def gong(A): [A.cyl(V(s*.62, 0, 0), V(s*.62, 0, 1.6), .05, wood(RED)) for s in (-1, 1)]; [A.box((s*.62, 0, .04), (.10, .6, .08), wood(RED, 'Y'), b=.01) for s in (-1, 1)]; A.box((0, 0, 1.6), (1.55, .09, .10), wood(RED, 'X'), b=.02); A.lathe([(.01, -.05), (.12, -.05), (.15, -.015), (.36, .0), (.40, .02), (.40, .09), (.37, .09), (.36, .03), (.01, .02)], brass('#c2933c'), c=(0, 0, 1.0), R=eul(PI/2, 0, 0), seg=36); [A.tube([V(s*.2, 0, 1.56), V(s*.16, 0, 1.36)], .012, g('cloth', '#a8241e')) for s in (-1, 1)]
@a_('DC057', 'Lửa trại', 'daocu', .8)
def campfire(A): [A.ball((math.cos(a)*.42, math.sin(a)*.42, .06), (.11, .09, .08), g('stone', '#7a7268', scale=3), seg=9) for a in np.arange(10)*PI/5]; [A.cyl(V(math.cos(a)*.32, math.sin(a)*.32, .05), V(-math.cos(a)*.08, -math.sin(a)*.08, .36), .045, wood('#3a2418')) for a in np.arange(5)*1.257]; [A.lathe([(.01, 0), (r, .10*h), (r*.8, .4*h), (r*.35, .75*h), (.005, h)], g('glow', c, e=e), c=(x, y, .10), seg=12) for x, y, r, h, c, e in ((0, 0, .15, .62, '#ff8a1f', 9), (.10, .04, .09, .40, '#ffb52e', 11), (-.09, -.05, .10, .46, '#ff6a14', 8), (0, -.03, .07, .34, '#ffe07a', 14))]
@a_('DC058', 'Chum vại sành', 'daocu', .8)
def jars(A, c=(0, 0, 0)): c = np.asarray(c, float); [A.lathe([(.01, 0), (.14, 0), (.24, .14), (.27, .30), (.20, .46), (.13, .52), (.15, .56), (.11, .56), (.01, .50)], g('gloss', cc, r=.3), c=c+V(x, y, 0), R=np.eye(3)*k, seg=24) for x, y, k, cc in ((0, 0, 1, '#5a2c1a'), (.48, .10, .8, '#7a4a2a'), (.20, -.40, .65, '#3f3a2a'))]
@a_('DC059', 'Sạp chợ mái vải', 'daocu', 2)
def stall(A, col='#a8332a', c2='#c9a878', goods=0): table(A, (0, 0, 0), 2.2, .9, .85); awning(A, (0, .75, 2.65), 2.6, 1.7, col, c2, 2.65); [A.cyl(V(s*1.25, .72, 0), V(s*1.25, .72, 2.62), .04, wood(TIM)) for s in (-1, 1)]; [basket(A, ((i-1.5)*.52, 0, .88), ['#d0702a', '#a8281c', '#7a9a34', '#d8a83a'][(i+goods) % 4], .22) for i in range(4)]; A.sheet([[V(u*1.08, -.46-.01*math.sin(u*9), .86-.42*t) for u in np.linspace(-1, 1, 13)] for t in (0, .5, 1)], g('cloth', c2), th=.015)
def steps(A, c, w, h, n, run=None): run = run or n*.30; [A.box(np.asarray(c)+V(0, -run*(i+.5)/n, h*(1-(i+.5)/n)/1-h/n/2+h/n*.5-.0), (w, run/n*1.02+.02, h/n), g('stone', '#aca18d'), b=.015) for i in range(n)]; [A.box(np.asarray(c)+V(0, -run*(i+.5)/n, h*(1-(i+1)/n)/2), (w*.98, run/n, max(h*(1-(i+1)/n), .01)), g('stone', '#9a8f7c'), b=.004) for i in range(n-1)]
# ---------- cây, đá ----------
@a_('DC060', 'Cây phong vàng đỏ', 'daocu', 2.6)
def tree(A, col='#c4541f', seed=1, h=3.4, n=1500, spread=1.5):
    rng = np.random.default_rng(seed); w = wood('#5a4030'); tips = []; A.tube([V(0, 0, -.1), V(.08, .03, h*.25), V(-.05, 0, h*.5), V(.05, .05, h*.75)], lambda t: .20*(1-.55*t)+.10*max(0, .12-t)*8, w, n=16)
    for i in range(9): a = i*2.4; z = h*(.38+.045*i); p = V(.02, .02, z); d = V(math.cos(a), math.sin(a), .65); L = spread*rng.uniform(.6, 1)*(1-.03*i); q = [p, p+d*L*.4, p+d*L*.8+V(0, 0, .15)]; A.tube(q, lambda t: .07*(1-.7*t), w, seg=7); tips += [q[1], q[2], p+d*L*1.05+V(0, 0, .2)]
    tips.append(V(0, 0, h*1.05)); lf = g('leaf', col); T = np.array(tips); v = []; f = []
    for i in range(n): c = T[rng.integers(len(T))]+rng.normal(0, .27, 3)*V(1, 1, .75); R = eul(*rng.uniform(-.9, .9, 2), rng.uniform(0, 6.3)); s = rng.uniform(.09, .16); k = len(v); v += [c+R@V(*q)*s for q in ((0, -1, 0), (.55, -.2, .12), (0, 1, 0), (-.55, -.2, .12))]; f += [(k, k+1, k+2), (k, k+2, k+3)]
    A.add(v, f, lf); [A.ball(c, rng.uniform(.18, .28), lf, seg=8) for c in T[::2]]
a_('DC061', 'Cây liễu xanh', 'daocu', 2.6)(lambda A: willow(A))
def willow(A):
    tree(A, '#6f9438', 5, 3.2, 700, 1.3); rng = np.random.default_rng(7); lf = g('leaf', '#7fa03c')
    for i in range(70): a = rng.uniform(0, 6.3); r = rng.uniform(.6, 1.7); p = V(math.cos(a)*r, math.sin(a)*r, rng.uniform(2.6, 3.5)); L = rng.uniform(1.0, 1.9); A.tube([p, p+V(math.cos(a)*.12, math.sin(a)*.12, -L*.4), p+V(math.cos(a)*.16, math.sin(a)*.16, -L)], .010, lf, seg=4, n=6); v = []; f = []; [(v.extend([q, q+V(d[0], d[1], -.10), q+V(0, 0, -.16)]), f.append((len(v)-3, len(v)-2, len(v)-1))) for t in np.linspace(.1, 1, 14) for s in (-1, 1) for q, d in [(p+V(math.cos(a)*.16*t, math.sin(a)*.16*t, -L*t), V(math.cos(a+s*1.5)*.05, math.sin(a+s*1.5)*.05, 0))]]; A.add(v, f, lf)
a_('DC062', 'Cây mai hồng', 'daocu', 2.4)(lambda A: tree(A, '#dc7f92', 9, 2.7, 1500, 1.4))
@a_('DC063', 'Bụi tre', 'daocu', 2.2)
def bamboo(A, n=11):
    rng = np.random.default_rng(3); m = g('gloss', '#6f8f3a', r=.4); lf = g('leaf', '#6a9438')
    for i in range(n): x, y = rng.normal(0, .42, 2); h = rng.uniform(3.4, 5.2); b = rng.normal(0, .30, 2); f = lambda t: V(x+b[0]*t*t, y+b[1]*t*t, h*t); A.tube([f(t) for t in np.linspace(0, 1, 8)], lambda t: .05*(1-.6*t), m, seg=8, n=16); [A.torus(f(t), .052*(1-.6*t), .009, m, seg=10, s2=5) for t in np.arange(.08, .95, .09)]; [(lambda c, a: A.add([c, c+V(math.cos(a)*.16, math.sin(a)*.16, .02)+V(-math.sin(a), math.cos(a), 0)*.03, c+V(math.cos(a)*.36, math.sin(a)*.36, -.10), c+V(math.cos(a)*.16, math.sin(a)*.16, .02)-V(-math.sin(a), math.cos(a), 0)*.03], [(0, 1, 2, 3)], lf))(f(t)+rng.normal(0, .12, 3), rng.uniform(0, 6.3)) for t in rng.uniform(.45, 1, 46)]
@a_('DC064', 'Tảng đá', 'daocu', 1)
def rock(A, seed=2, k=1.):
    rng = np.random.default_rng(seed)
    for i in range(3): P = Part('r'); P.ball((0, 0, 0), V(.55, .45, .42)*k*rng.uniform(.5, 1.15), g('stone', '#8b8578'), seg=22, e=3.2); v = P.verts(); v = np.round(v*(1+.16*np.sin(v*6/k+i*3+seed).sum(1, keepdims=True)*.5)/(.11*k))*(.11*k)*.45+v*.55; A.add(v+V(*rng.normal(0, .45*k, 2), .14*k), P.f, g('stone', '#8b8578', scale=1.5))
@a_('DC065', 'Bụi cỏ hoa', 'daocu', .6)
def grass(A, n=60, fl='#e8c23a'):
    rng = np.random.default_rng(5); lf = g('leaf', '#6f9a34'); v = []; f = []
    for i in range(n): a = rng.uniform(0, 6.3); r = abs(rng.normal(0, .16)); p = V(math.cos(a)*r, math.sin(a)*r, 0); h = rng.uniform(.14, .34); d = V(math.cos(a), math.sin(a), 0)*rng.uniform(.03, .14); s = V(-math.sin(a), math.cos(a), 0)*.012; k = len(v); v += [p-s, p+s, p+d*.4+s*.7+V(0, 0, h*.6), p+d*.4-s*.7+V(0, 0, h*.6), p+d+V(0, 0, h)]; f += [(k, k+1, k+2, k+3), (k+3, k+2, k+4)]
    A.add(v, f, lf); [flower(A, V(*rng.normal(0, .13, 2), rng.uniform(.18, .32)), V(0, -.3, 1), .028, g('plain', fl)) for _ in range(5)]
@a_('DC066', 'Núi đá xa', 'daocu', 30)
def mountain(A, seed=1, w=40, h=17):
    rng = np.random.default_rng(seed); n = 46; x = np.linspace(-1, 1, n); G = []; ph = rng.uniform(0, 6, 9)
    for q in np.linspace(0, 1, 14): prof = sum(np.maximum(1-np.abs((x-c)/s), 0)**1.4*a for c, s, a in zip(rng.uniform(-.8, .8, 9), rng.uniform(.18, .42, 9), rng.uniform(.45, 1, 9))); prof = np.minimum(prof, 1.25); z = prof*h*(1-q)**1.3; jt = sum(np.sin(x*k*7+ph[k]+q*k*2.2)/k for k in range(1, 7))*.9; G.append(np.stack([x*w, -q*13+jt*q*2, z+jt*(1-q)*.7*prof], 1))
    A.sheet(np.array(G)[::-1], g('stone', '#7f93a4', scale=.12), th=.1)
# ================= nhân bản =================
_mesh = {}
def reset(): _mesh.clear()
def inst(key, loc, rz=0., k=1., fn=None, coll=None, sub=0):
    """đặt một bản của mẫu (chung lưới)"""
    if key not in _mesh:
        A = Part(key); (fn or LIB[key][2])(A); o = A.make(sub); _mesh[key] = o.data; bpy.data.objects.remove(o)
    o = bpy.data.objects.new(key, _mesh[key]); (coll or bpy.context.scene.collection).objects.link(o); o.location = tuple(map(float, loc)); o.rotation_euler = (0, 0, rz); o.scale = (k,)*3 if np.isscalar(k) else k; return o
def paving(x0, x1, y0, y1, s=.62, col='#a8906e', seed=1, gap=.93, skip=None, key=None, th=.10):
    """nền đá lát từng phiến thật"""
    A = Part('lat'); rng = np.random.default_rng(seed); m = g('stone', col, scale=1.4); y = y0
    while y < y1:
        h = s*rng.uniform(.75, 1.1); x = x0-rng.uniform(0, s)
        while x < x1:
            w = s*rng.uniform(.8, 1.75)
            if not (skip and skip(x+w/2, y+h/2)): A.box((x+w/2, y+h/2, -th/2+rng.normal(0, .006)), (w*gap+.02, h*gap, th), m, R=eul(*rng.normal(0, .006, 2), rng.normal(0, .008)), b=.022)
            x += w
        y += h
    o = A.make(); B = Part('vua'); B.box(((x0+x1)/2, (y0+y1)/2, -.10), (x1-x0+2, y1-y0+2, .12), g('grass', '#6b5a3a'), b=.01); B.make(); return o
