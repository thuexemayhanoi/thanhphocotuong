"""Đạo cụ cầm tay và binh khí. Gốc toạ độ là điểm nắm, trục Z đi dọc nắm tay."""
import math
import numpy as np
from .geo import *
from . import mat as M
from .body import swirl
LIB = {}
def prop(code, name, cat):
    def d(f): LIB[code] = (name, cat, f); return f
    return d
m_ = M.get
def wood(c='#5c3622', ax='Z'): return m_('wood', c, axis=ax)
def brass(c='#b98a3c'): return m_('metal', c)
def steel(c='#8f959c'): return m_('metal', c)
def tas(A, p, m, ln=.12, r=.018, bead=None):
    p = np.asarray(p, float); A.cyl(p, p + V(0, 0, .075), r*.22, m, seg=6)  # dây treo tua
    if bead: A.ball(p, r, bead, seg=10)
    A.ball(p - V(0, 0, r*1.5), r*.9, m, seg=10)
    for i in range(10): a = i / 10 * 2 * math.pi; o = V(math.cos(a), math.sin(a), 0); A.tube([p + o*r*.5 - V(0, 0, r*1.7), p + o*r*1.0 - V(0, 0, r*2+ln*.4), p + o*r*1.05 - V(0, 0, r*2+ln)], r*.36, m, seg=5, n=6)
    A.ball(p - V(0, 0, r*2+ln*.5), (r*.8, r*.8, ln*.46), m, seg=8)

@prop('VK001', 'Giáo tua đỏ', 'vukhi')
def spear(A, tc='#c62a22', L0=-.72, L1=.72, hd=.30):
    A.cyl(V(0, 0, L0), V(0, 0, L1), .021, wood('#5a3222'), seg=16); b = brass()
    for z, h, r in ((L0+.05, .10, .032), (L1-.18, .045, .029), (L1-.02, .075, .034), (L1+.03, .03, .039), (L0+.0, .025, .037)): A.cyl(V(0, 0, z-h/2), V(0, 0, z+h/2), r, b, seg=20)
    A.torus(V(0, 0, L1-.095), .024, .010, m_('cloth', tc), seg=16); s = steel('#9a9ea3'); z0 = L1 + .04
    w = [(0, .016), (.05, .024), (.09, .062), (.16, .046), (hd, .002)]; A.loft([[V(a*x, c*y, z0+h) for x, y in ((1, 0), (.28, .42), (0, .55), (-.28, .42), (-1, 0), (-.28, -.42), (0, -.55), (.28, -.42))] for h, a in w for c in (a,)], s); tas(A, (.045, -.012, L1-.13), m_('cloth', tc), .17, .026, m_('cloth', tc))
@prop('DC001', 'Bánh bao cắn dở', 'daocu')
def bun_(A, bite=True, r=.082):
    f = m_('food', '#f4ead8'); n = 40; a = np.linspace(0, 2*math.pi, n, endpoint=False); rg = []; bc = V(-.052, -.030, .058)
    for t in np.linspace(.02, 1, 22):
        ph = t * math.pi; rr = math.sin(ph) ** .85 * r; z = -math.cos(ph) * r * .74 + (.012 * max(0, (t-.86)/.14)); pl = 1 + .075 * smooth(.5, .95, t) * np.abs(np.sin(a * 6 + t * 3)); q = np.stack([np.cos(a)*rr*pl, np.sin(a)*rr*pl, np.full(n, z)], 1)
        if bite: d = np.linalg.norm(q - bc, axis=1); k = d < .050; q[k] = q[k] + norm(q[k] * .0 - bc) * (np.sqrt(np.maximum(.050**2 - 0*d[k]**2, 0)) - d[k] * .55)[:, None] * .82
        rg.append(q)
    A.loft(rg, f)
    if bite:
        rng = np.random.default_rng(1)
        for i in range(16): A.ball(bc * .50 + rng.normal(0, .013, 3), rng.uniform(.007, .013), m_('food', ['#7a4526', '#8f5a30', '#5d8a34', '#c2762f'][i % 4]), seg=7)
@prop('VK002', 'Đại bác đồng đeo vai', 'vukhi')
def cannon(A, c='#6b231c', em='#b98a3c'):
    """nòng dọc +Z, miệng ở trên"""
    b = brass(); r = m_('leather', c); d = m_('metal', '#4a3626'); A.lathe([(.02, -.26), (.10, -.25), (.135, -.20), (.135, -.12)], d); A.lathe([(.120, -.14), (.128, -.02), (.135, .10), (.140, .20)], r, cap=(0, 0))
    for z, R, h in ((-.12, .148, .045), (.0, .140, .020), (.185, .155, .030)): A.lathe([(R-.03, z-h/2), (R, z-h/2+.004), (R+.004, z), (R, z+h/2-.004), (R-.03, z+h/2)], b if z != 0 else d, cap=(0, 0))
    A.lathe([(.135, .20), (.165, .205), (.172, .22), (.172, .265), (.160, .28), (.105, .285), (.095, .275), (.092, .10), (.0, .09)], b, cap=(0, 0)); A.lathe([(.090, .24), (.088, .06), (.001, .05)], m_('plain', '#0a0706'), cap=(0, 1))
    for i in range(12): a = i/12*2*math.pi; A.ball(V(math.cos(a)*.150, math.sin(a)*.150, -.12), .010, b, seg=7)
    for sg in (-1, 1): swirl(A, V(0, sg*.150, .09), .055, b, R=eul(0, 0, 0 if sg < 0 else math.pi), r=.0075)
    for z in (-.15, .17): A.torus(V(-.165, 0, z), .042, .012, b, R=eul(math.pi/2, 0, 0), seg=20)
G_ = lambda c, **k: m_('gloss', c, **k)
def ring(A, c, r, r2, m, R=None): A.torus(c, r, r2, m, R=R, seg=20, s2=7)
@prop('DC002', 'Quạt lông trắng', 'daocu')
def featherfan(A, c='#efe9dc', h='#7a5a2c'):
    A.cyl(V(0, 0, -.10), V(0, 0, .06), .013, wood(h)); A.lathe([(.01, .045), (.045, .06), (.05, .085), (.01, .10)], brass(), R=np.diag([1, .4, 1])); tas(A, (0, 0, -.11), m_('cloth', '#b3261e'), .10, .014)
    for i in range(11):
        a = (i - 5) / 5 * 1.05; d = V(math.sin(a), 0, math.cos(a)); L = .27 - abs(i - 5) * .008; X = V(math.cos(a), 0, -math.sin(a)); y = .004 * (i - 5); G = []
        for t in np.linspace(0, 1, 9): w = .012 + .034 * math.sin(min(t * 1.25, 1) * 2.6) ** .8 if t < .98 else .012; G.append([V(0, y, .07) + d * L * t + X * u * w + V(0, -.006 * (1 - abs(u)), 0) for u in (-1, -.5, 0, .5, 1)])
        A.sheet(G, m_('cloth', c), th=.006); A.tube([V(0, y - .006, .07), V(0, y - .006, .07) + d * L * .9], .003, m_('plain', '#c9bfa8'), seg=5)
@prop('DC003', 'Quạt xếp đen', 'daocu')
def foldfan(A, c='#1c1a1e', rib='#8f8f94', paint=None, sp=1.15, L=.26):
    n = 15; G = []
    for q, r in enumerate((.09, L)): G.append([V(math.sin((i/(n*2)-.5)*2*sp) * r, .007 * (-1) ** i, math.cos((i/(n*2)-.5)*2*sp) * r) for i in range(n*2+1)])
    A.sheet(G, m_('cloth', c), th=.004)
    for i in range(n + 1): a = (i / n - .5) * 2 * sp; d = V(math.sin(a), 0, math.cos(a)); A.tube([V(0, .002*(i-7), -.01), d * (L + .004)], .0045 if 0 < i < n else .008, m_('metal', rib) if rib.startswith('#8') else wood(rib), seg=5, n=4)
    ring(A, V(0, 0, 0), .010, .006, brass(), R=eul(math.pi/2, 0, 0)); tas(A, (0, 0, -.03), m_('cloth', paint or '#2d5f8a'), .10, .013)
    if paint:
        for i, (a, r) in enumerate(((-.7, .19), (-.35, .16), (-.05, .20), (.25, .17), (.55, .20))): 
            for k in range(5): b = k * 1.257; A.ball(V(math.sin(a)*r + .014*math.cos(b), -.013, math.cos(a)*r + .014*math.sin(b)), (.010, .004, .010), m_('plain', paint), seg=7)
@prop('VK003', 'Khiên bánh xe đồng', 'vukhi')
def wheel(A, rim='#8a6a34', wd='#4a3428', hub='#b98a3c', r=.31):
    """mặt khiên hướng −Y"""
    R = eul(math.pi/2, 0, 0); b = m_('metal', rim); w = m_('leather', wd) if wd != rim else b; A.lathe([(r-.055, -.022), (r-.01, -.026), (r, -.012), (r, .012), (r-.01, .026), (r-.055, .022), (r-.060, 0), (r-.055, -.022)], b, R=R, cap=(0, 0), seg=48)
    for i in range(16): a = i/16*2*math.pi; A.ball(V(math.cos(a)*(r-.028), -.026, math.sin(a)*(r-.028)), .0095, m_('metal', hub), seg=7)
    for i in range(8): a = (i+.5)/8*2*math.pi; d = V(math.cos(a), 0, math.sin(a)); A.box(d*r*.5, (.05, .030, r*.76), w, R=frame(d, (0, 1, 0)), b=.008, taper=(1.25, 1))
    A.lathe([(.01, -.075), (.040, -.068), (.055, -.045), (.075, -.030), (.080, .0), (.075, .025), (.01, .03)], m_('metal', hub), R=R @ np.diag([1, 1, 1])); A.lathe([(.01, .075), (.040, .068), (.055, .045), (.085, .030), (.09, 0), (.085, -.025), (.01, -.03)], m_('metal', hub), R=R)
@prop('VK004', 'Dây cương cuộn', 'vukhi')
def reins(A, c='#4a2a1a'):
    for i in range(4): P = [V(.02*i-.03 + .02*math.sin(t*3+i), (.085+.012*i)*math.sin(t), -.17-.02*i + (.20+.02*i)*math.cos(t)) for t in np.linspace(0, 2*math.pi, 14)]; A.tube(P, .0085, m_('leather', c), seg=7, n=34)
@prop('VK005', 'Roi ngựa', 'vukhi')
def whip(A, c='#5a2f1c'):
    A.tube([V(0, 0, -.16), V(0, 0, .0), V(.004, 0, .20), V(.012, 0, .30)], lambda t: .015 - .004*t, m_('leather', c), n=16); A.tube([V(.012, 0, .30), V(.03, 0, .37), V(.085, 0, .39), V(.11, 0, .34), V(.09, 0, .30)], lambda t: .008 - .003*t, m_('leather', c), n=18)
    for z in (-.15, -.06, .06, .16): A.cyl(V(0, 0, z), V(0, 0, z+.014), .019, brass()); 
    tas(A, (0, 0, -.18), m_('cloth', '#b3261e'), .08, .012)
@prop('DC004', 'Thỏi bạc lớn', 'daocu')
def ingot(A, k=1., c='#c9ccd0'):
    m = m_('metal', c); n = 40; a = np.linspace(0, 2*math.pi, n, endpoint=False); f = lambda r, z, lift=0: np.stack([np.cos(a)*r*1.45, np.sin(a)*r*.86, z + lift*np.abs(np.cos(a))**3], 1) * k
    A.loft([f(.02, -.06), f(.055, -.06), f(.066, -.045), f(.082, -.01, .02), f(.105, .03, .055), f(.112, .038, .06), f(.106, .042, .058), f(.085, .022, .04), f(.02, .018)], m); A.ball(V(0, 0, .028)*k, V(.058, .050, .046)*k, m, seg=18); swirl(A, V(0, -.078, -.005)*k, .032*k, m, r=.004, n=2)
@prop('DC005', 'Bàn tính gỗ', 'daocu')
def abacus(A, k=1.):
    w = wood('#6b4226'); W, H = .26*k, .17*k
    for z in (-H/2, H/2, H*.18): A.box((0, 0, z), (W, .026, .018), wood('#6b4226', 'X'), b=.004)
    for x in (-W/2, W/2): A.box((x, 0, 0), (.020, .030, H+.02), w, b=.005)
    for i in range(7):
        x = (i-3)/3.6*W*.45; A.cyl(V(x, 0, -H/2), V(x, 0, H/2), .0035, wood('#a37a48'), seg=7, bev=.001)
        for z in (-.40, -.27, -.14 + .10*(i % 2), .0+.05*(i % 2), .33): A.ball(V(x, 0, z*H), (.015*k, .015*k, .0095*k), G_('#3a2014', r=.3), seg=12)
@prop('DC006', 'Búa xử án', 'daocu')
def gavel(A, k=1.):
    A.cyl(V(0, 0, -.12), V(0, 0, .16), .013, wood('#6b3a22')); w = wood('#5a2c1a', 'X'); A.lathe([(.01, -.085), (.045, -.085), (.050, -.075), (.050, -.045), (.040, -.038), (.040, .038), (.050, .045), (.050, .075), (.045, .085), (.01, .085)], w, c=(0, 0, .19), R=eul(0, math.pi/2, 0))
    for x in (-.04, .04): A.torus(V(x, 0, .19), .042, .006, brass(), R=eul(0, math.pi/2, 0))
@prop('DC007', 'Chiếu chỉ cuộn', 'daocu')
def edict(A, k=1.):
    A.cyl(V(0, 0, -.20), V(0, 0, .20), .068, m_('silk', '#e6d3a0'), seg=26); 
    for s in (-1, 1): A.lathe([(.01, .195*s), (.074, .195*s), (.078, .205*s), (.074, .235*s), (.045, .240*s), (.030, .262*s), (.034, .285*s), (.01, .295*s)][::s], m_('leather', '#8a1f1a') if False else brass('#c29a4a'), cap=(1, 1)); A.torus((0, 0, .19*s), .070, .010, m_('cloth', '#a5221c'), seg=24)
    for z in (-.11, .02, .12): swirl(A, V(0, -.069, z), .042, m_('plain', '#c09a4c'), r=.0035)
    A.torus((0, 0, 0), .071, .010, m_('cloth', '#c4261e')); [A.tube([V(0, -.075, 0), V(s*.05, -.095, .03), V(s*.075, -.09, -.005), V(0, -.080, -.003)], .009, m_('cloth', '#c4261e')) for s in (-1, 1)]; tas(A, (.012, -.085, -.05), m_('cloth', '#c4261e'), .13, .017, brass())
@prop('VK006', 'Kèn đồng', 'vukhi')
def horn(A): A.tube([V(-.14, 0, .10), V(-.07, 0, .02), V(.02, 0, -.02), V(.12, 0, -.03)], lambda t: .012 + .012*t + .045*t**6, brass('#c2933c'), seg=20, n=24)
@prop('VK007', 'Kiếm tua', 'vukhi')
def sword(A, tc='#2f6b3f', sheath='#3a2620', bare=False, L=.62):
    """gốc ở chuôi, lưỡi hướng +Z"""
    b = brass(); A.cyl(V(0, 0, -.075), V(0, 0, .055), .016, m_('leather', '#3a2218')); A.lathe([(.01, -.115), (.024, -.105), (.026, -.090), (.018, -.075)], b); A.box((0, 0, .068), (.105, .034, .026), b, b=.010)
    if bare: s = m_('metal', '#b9c0c8'); A.loft([[V(x*w, y*.007, z) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))] for z, w in ((.08, .024), (.08+L*.85, .019), (.08+L, .001))], s)
    else: A.box((0, 0, .08+L/2), (.046, .024, L), m_('leather', sheath), b=.010); [A.box((0, 0, z), (.052, .030, .035), b, b=.007) for z in (.10, .08+L*.5, .06+L)]
    tas(A, (0, 0, -.13), m_('cloth', tc), .13, .015, b)
@prop('VK008', 'Cờ đen rách', 'vukhi')
def flag(A, c='#24211f', pole='#2c1f1a', em='#8c8078', H=1.0, tatter=.10, w=.42, h=.52):
    A.cyl(V(0, 0, -.62), V(0, 0, H), .017, wood(pole)); b = brass(); A.lathe([(.01, H), (.028, H+.01), (.022, H+.035), (.040, H+.065), (.004, H+.15)], b); [A.cyl(V(0, 0, z), V(0, 0, z+.03), .024, b) for z in (-.62, .12, H-.06, H-h-.02)]; rng = np.random.default_rng(2); j = rng.uniform(-1, .5, 13)*tatter
    A.sheet([[V(.015 + w*t*(1 + (j[i] if t == 1 else 0)), .035*math.sin(t*6 + z*3)*t, H-.05 - h*z - .05*t*t) for t in np.linspace(0, 1, 13)] for i, z in enumerate(np.linspace(0, 1, 13))], m_('cloth', c), th=.008); swirl(A, V(w*.5, -.035, H-.05-h*.5), .12, m_('plain', em), r=.012)
@prop('DC008', 'Bản đồ thẻ tre', 'daocu')
def bamboomap(A, roll=True):
    m = wood('#c79a58'); n = 11
    for i in range(n): A.box(((i-5)*.030, .012*math.sin(i*.4), 0), (.027, .010, .24), m, b=.004)
    for z in (-.08, .08): A.tube([V((i-5)*.030, .012*math.sin(i*.4)-.007, z) for i in range(n)], .004, m_('cloth', '#6b4a2a'), seg=5, n=30)
    if roll: A.cyl(V(.20, .0, -.125), V(.20, 0, .125), .034, m, seg=14); A.tube([V(-.10, -.005, .03), V(-.05, -.012, .07), V(0, -.012, .02), V(.04, -.008, .06), V(.10, -.002, -.03)], .004, m_('plain', '#4a2a18'), seg=5)
@prop('DC009', 'Đồng hồ cát', 'daocu')
def hourglass(A):
    w = wood('#4a2a1a'); b = brass(); [A.lathe([(.01, z), (.075, z), (.080, z+.010), (.075, z+.022), (.01, z+.022)], b if s else w) for z, s in ((-.135, 0), (-.115, 1), (.095, 1), (.115, 0))]
    for i in range(4): a = i*math.pi/2+.6; A.lathe([(.006, -.10), (.010, -.06), (.006, 0), (.010, .06), (.006, .10)], w, c=(math.cos(a)*.066, math.sin(a)*.066, 0), seg=10)
    A.lathe([(.045, -.095), (.052, -.06), (.040, -.025), (.009, 0), (.040, .025), (.052, .06), (.045, .095)], m_('glass', '#eef6f8'), seg=24); s = m_('food', '#d9a035'); A.lathe([(.040, -.092), (.046, -.07), (.030, -.050), (.004, -.035)], s); A.lathe([(.005, .008), (.034, .028), (.042, .045), (.01, .050)], s); A.cyl(V(0, 0, -.05), V(0, 0, .01), .0025, s, bev=.001)
@prop('DC010', 'Xửng bánh bao', 'daocu')
def steamer(A, tiers=2, n=5, r=.165):
    b = wood('#cfa05e'); d = wood('#a87840'); z = 0
    for k in range(tiers): A.lathe([(r-.02, z), (r, z), (r+.002, z+.01), (r, z+.066), (r-.014, z+.068), (r-.016, z+.03), (.01, z+.028)], b, seg=40, cap=(0, 1)); [A.torus((0, 0, z+q), r+.003, .008, d, seg=40) for q in (.012, .058)]; z += .070
    for i in range(n): a = i/max(n-1, 1)*2*math.pi if i < n-1 else 0; q = r*.56 if i < n-1 else 0; P = Part('x'); bun_(P, False, .060); A.add(P.verts() + V(math.cos(a)*q, math.sin(a)*q, z-.012 + (.045 if i == n-1 else 0)), P.f, m_('food', '#f4ead8'))
@prop('DC011', 'Muôi lớn', 'daocu')
def ladle(A, L=.36):
    s = m_('metal', '#6d6a68'); A.tube([V(0, 0, -.14), V(0, 0, L*.7), V(0, .01, L), V(0, .0, L+.06)], lambda t: .015-.004*t, s); A.cyl(V(0, 0, -.16), V(0, 0, .02), .021, wood('#4a2c1c')); R = eul(-1.15, 0, 0); A.lathe([(.002, -.055), (.045, -.048), (.080, -.020), (.094, .018), (.090, .020), (.074, -.012), (.04, -.036), (.002, -.042)], s, c=(0, -.055, L+.10), R=R, seg=30, cap=(0, 0))
@prop('DC012', 'Sổ nợ dài', 'daocu')
def ledger(A, L=.85):
    p = m_('cloth', '#e6d8ba'); A.cyl(V(-.13, 0, 0), V(.13, 0, 0), .020, p); [A.lathe([(.01, 0), (.020, .004), (.015, .02), (.022, .032), (.01, .045)], brass(), c=(s*.13, 0, 0), R=eul(0, s*math.pi/2, 0)) for s in (-1, 1)]
    f = lambda t: V(0, -.02-.03*math.sin(t*5)-.06*t, -L*t) if t < .85 else V(0, -.071-.30*(t-.85)/.15*.8, -L*.85-.02-.012*math.sin((t-.85)*30)); T = np.linspace(0, 1, 26); A.sheet([[f(t) + V(x, 0, 0) for x in (-.115, 0, .115)] for t in T], p, th=.006); r = m_('plain', '#a8352a'); k = m_('plain', '#3a2a20')
    for s in (-1, 1): A.tube([f(t) + V(s*.098, -.006, 0) for t in T], .0022, r, seg=4, n=50)
    for i in range(14):
        for c in range(4): t = .05 + i*.055; A.box(f(t) + V((c-1.5)*.045, -.005, 0), (.022*(1+.3*math.sin(i*c)), .003, .010), k, b=.001)
@prop('DC013', 'Đồng tiền lỗ vuông', 'daocu')
def coin(A, r=.040):
    b = m_('metal', '#c99a3a'); n = 32; a = np.linspace(0, 2*math.pi, n, endpoint=False); sq = np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))); f = lambda q, y: np.stack([np.cos(a)*q, np.full(n, y), np.sin(a)*q], 1); h = r*.30/sq
    A.loft([f(h, -.004), f(r*.82, -.004), f(r*.86, -.007), f(r*.97, -.007), f(r, -.004), f(r, .004), f(r*.97, .007), f(r*.86, .007), f(r*.82, .004), f(h, .004), f(h, -.004)], b, cap=(0, 0)); [A.box((r*.58*math.cos(q), -.006, r*.58*math.sin(q)), (.008, .004, .012), b, b=.001) for q in (0, 1.571, 3.1416, 4.712)]
@prop('DC014', 'Vò rượu', 'daocu')
def winejar(A, k=1.):
    A.lathe([(.01, 0), (.075, 0), (.085, .01), (.125, .07), (.135, .12), (.115, .175), (.070, .200), (.060, .215)], G_('#4a2014', r=.22), R=np.eye(3)*k, seg=34); A.lathe([(.115, .180), (.090, .205), (.066, .215), (.074, .235), (.072, .258), (.01, .268)], m_('cloth', '#b0281f'), R=np.eye(3)*k, seg=30, cap=(0, 1)); A.torus(V(0, 0, .218)*k, .070*k, .008*k, m_('cloth', '#b98d55')); [A.tube([V(0, -.072, .218)*k, V(s*.035, -.10, .235)*k, V(s*.05, -.095, .20)*k, V(0, -.075, .212)*k], .006*k, m_('cloth', '#b98d55')) for s in (-1, 1)]
@prop('DC015', 'Thẻ phép phát sáng', 'daocu')
def card(A, c='#e8a820', e=3.0, b='#6d3f94'):
    A.box((0, 0, 0), (.095, .010, .145), m_('metal', '#c99a3a'), b=.004); A.box((0, -.002, 0), (.082, .010, .130), m_('glow', c, e=e*.35) if e else m_('cloth', b), b=.003); m = m_('glow', '#fff0a8', e=e) if e else brass(); A.tube([V(0, -.008, -.045), V(.022, -.008, -.02), V(-.018, -.008, .005), V(.008, -.008, .03), V(0, -.008, .052)], lambda t: .008*(1-.7*t), m, seg=6); A.torus((0, -.008, -.018), .026, .004, m, R=eul(math.pi/2, 0, 0), seg=18)
@prop('DC016', 'Mái chèo', 'daocu')
def oar(A): w = wood('#8a5a32'); A.cyl(V(0, 0, -.30), V(0, 0, .52), .020, w); A.ball((0, 0, .53), .028, w); A.loft([[V(x*a, y*.014, z) for x, y in ((1, 0), (.7, 1), (0, 1.3), (-.7, 1), (-1, 0), (-.7, -1), (0, -1.3), (.7, -1))] for z, a in ((-.28, .02), (-.36, .060), (-.44, .088), (-.66, .092), (-.70, .078), (-.71, .03))], w)
@prop('DC017', 'Cưa tay', 'daocu')
def saw(A):
    A.box((0, 0, .0), (.045, .030, .13), wood('#7a4a2a'), b=.012); A.box((0, 0, .075), (.10, .034, .03), wood('#7a4a2a', 'X'), b=.010); s = m_('metal', '#a7a9aa'); n = 20; P = [V(-.045, 0, .09), V(-.030, 0, .50)] ; e = [V(.055 - .022*(i/n), 0, .09 + .41*i/n) for i in range(n+1)]
    for i in range(n): a = V(-.045+.015*i/n, 0, .09+.41*i/n); b = V(-.045+.015*(i+1)/n, 0, .09+.41*(i+1)/n); c, d = e[i], e[i+1]; t = (c+d)/2 + V(.014, 0, 0); y = V(0, .004, 0); q = [a, b, d, t, c]; v = np.array([p-y for p in q]+[p+y for p in q]); A.add(v, [(0, 4, 3, 2, 1), (5, 6, 7, 8, 9), (4, 9, 8, 3), (3, 8, 7, 2), (0, 1, 6, 5)], s)
@prop('DC018', 'Súc gỗ', 'daocu')
def beam(A, L=.86, s=.135): A.box((0, 0, 0), (s, s, L), wood('#8a5430'), b=.010); [A.torus((0, 0, z*(L/2+.001)), r, .003, wood('#5a3018'), seg=20) for z in (-1, 1) for r in (.015, .030, .045)]
@prop('DC019', 'Kính lúp', 'daocu')
def magnifier(A, r=.058): A.cyl(V(0, 0, -.09), V(0, 0, .045), .012, wood('#2e1c14')); A.torus((0, 0, .045+r), r, .009, m_('metal', '#4a4a4c'), R=eul(math.pi/2, 0, 0), seg=30); A.ball((0, 0, .045+r), (r*.95, .008, r*.95), m_('glass', '#e8f4fa'), seg=20)
def specs(A, w=.050, m=None, gap=.022, glass=True, y=0):
    m = m or brass(); [A.torus((s*(w+gap/2), y, 0), w, .0065, m, R=eul(math.pi/2, 0, 0), seg=26, s2=6) for s in (-1, 1)]; A.tube([V(-gap*.6, y, .01), V(0, y-.006, .018), V(gap*.6, y, .01)], .005, m)
    if glass: [A.ball((s*(w+gap/2), y, 0), (w*.96, .004, w*.96), m_('glass', '#eaf5fa'), seg=16) for s in (-1, 1)]
@prop('DC020', 'Giá kính đeo lưng', 'daocu')
def specrack(A):
    w = wood('#5a3420'); [A.cyl(V(s*.115, 0, -.25), V(s*.115, 0, .36), .012, w) for s in (-1, 1)]
    for i, z in enumerate((-.20, -.09, .02, .13, .24, .35)): A.cyl(V(-.135, 0, z), V(.135, 0, z), .010, wood('#5a3420', 'X')); P = Part('k'); specs(P, .046, brass('#8a6a34') if i % 2 else m_('metal', '#4a3626')); o = V(0, .020, z+.055); k0 = len(A.v); specs(A, .046, brass('#8a6a34') if i % 2 else m_('metal', '#4a3626')); [A.v.__setitem__(q, A.v[q] + o) for q in range(k0, len(A.v))]
@prop('DC021', 'Đồng tâm kết', 'daocu')
def knot(A, c='#c4241c', k=1.):
    m = m_('cloth', c); o = V(0, 0, -.13*k); A.tube([V(0, 0, .0), V(.004, 0, -.045*k)], .005, m); t = np.linspace(0, 2*math.pi, 90); r = .058*k*(1+.42*np.cos(4*t)); P = np.stack([r*np.cos(t)*1.15, .008*np.cos(6*t), r*np.sin(t)*1.15], 1)+o; A.tube(P, .0085*k, m, n=140, seg=8)
    for i in range(-2, 3): [A.tube([o + R_ @ V(i*.016*k, 0, -.045*k), o + R_ @ V(i*.016*k, -.008, 0), o + R_ @ V(i*.016*k, 0, .045*k)], .0065*k, m, seg=6) for R_ in (eul(0, .785, 0), eul(0, -.785, 0))]
    tas(A, o - V(0, 0, .10*k), m, .15*k, .018*k, brass('#c9983a'))
@prop('DC022', 'Nhà mẫu', 'daocu')
def minihouse(A):
    A.box((0, 0, 0), (.36, .24, .030), m_('stone', '#6d6a66', scale=6), b=.006); w = m_('plaster', '#e6dcc6'); r = m_('leather', '#38404a'); t = wood('#6b3c24')
    for z, s in ((.015, 1), (.120, .68)):
        A.box((0, .02, z+.042), (.20*s, .12*s, .075), w, b=.003); [A.cyl(V(x*s, .02+y*s, z), V(x*s, .02+y*s, z+.08), .006, t) for x in (-.105, -.035, .035, .105) for y in (-.068, .068)]; A.box((0, .02-.062*s, z+.035), (.035, .006, .055), t, b=.002)
        G = [[V(x*.155*s, .02 + y*.115*s, z+.082 + .036*(1-abs(y))**1.5 + .018*abs(x)**4*abs(y)) for x in np.linspace(-1, 1, 11)] for y in np.linspace(-1, 1, 13)]; A.sheet(G, r, th=.007); A.cyl(V(-.12*s, .02, z+.122), V(.12*s, .02, z+.122), .006, r); [A.tube([V(x*.155*s, .02+y*.115*s, z+.088+.036*(1-abs(y))**1.5) for y in np.linspace(-1, 1, 9)], .0035, r, seg=5) for x in np.linspace(-.85, .85, 9)]
    for x, y in ((-.15, -.05), (.15, -.02), (.14, .07)): A.cyl(V(x, y, .01), V(x, y, .06), .006, t); [A.ball(V(x+a, y+b, .075+c), .026, m_('leaf', '#5f8a34'), seg=8) for a, b, c in ((0, 0, .02), (.02, .01, 0), (-.02, .0, .005))]
@prop('DC023', 'Cầu hoa cưới', 'daocu')
def flowerball(A, r=.085):
    cs = ['#e07a94', '#f3d9cf', '#d24a66', '#f6ece0']
    A.ball((0, 0, 0), r*.86, m_('cloth', '#c8506a'))
    for i in range(44): z = 1-2*(i+.5)/44; a = i*2.39996; d = V(math.sqrt(1-z*z)*math.cos(a), math.sqrt(1-z*z)*math.sin(a), z); flower(A, d*r*.88, d, .022, m_('cloth', cs[i % 4]))
    [tas(A, (x, 0, -r-.03), m_('cloth', c), .13, .014, brass()) for x, c in ((-.035, '#e8d9b8'), (.035, '#e8d9b8'), (0, '#3a5fa8'))]; A.tube([V(0, 0, r), V(0, 0, r+.09)], .004, m_('cloth', '#e8d9b8'))
def flower(A, p, d, r, m, core=None, w=None, n=5):
    F = frame(d, (0, .1, 1)); p = np.asarray(p, float)
    for ly, (k, h) in enumerate(((1., .15), (.62, .45))):
        for i in range(n): a = (i + ly*.5)/n*2*math.pi; A.ball(p + F @ V(math.cos(a)*r*.62*k, math.sin(a)*r*.62*k, r*h), (r*.52*k, r*.44*k, r*.20), m, w, seg=8, R=F @ eul(0, 0, a) @ eul(0, -.5, 0))
    A.ball(p + F[:, 2]*r*.55, r*.24, core or brass('#d9a84a'), w, seg=8)
@prop('VK009', 'Dây thừng cuộn', 'vukhi')
def rope(A):
    for i in range(5): P = [V(.018*(i-2), (.11+.008*math.sin(i*2))*math.sin(t)+.01*i, -.10 + (.15+.006*i)*math.cos(t)) for t in np.linspace(0, 2*math.pi, 14)]; A.tube(P, .013, m_('cloth', '#a87f4e'), seg=8, n=40)
@prop('DC024', 'Diều chim én', 'daocu')
def kite(A):
    r = m_('cloth', '#d8342c'); w = m_('cloth', '#f1e6d2'); k = m_('plain', '#2a1c1a'); A.cyl(V(0, 0, -.09), V(0, 0, .06), .012, wood('#7a4a2a')); A.lathe([(.01, .02), (.034, .02), (.022, .035), (.022, .06), (.034, .075), (.01, .075)], wood('#a8693a')); c = V(.10, -.02, .50); A.tube([V(0, 0, .05), V(.05, -.01, .3), c], .0022, k, seg=4); R = eul(.35, .35, .2)
    A.ball(c, (.038, .030, .085), w, R=R, seg=14); A.ball(c + R @ V(0, 0, .095), .036, k, seg=12); A.lathe([(.012, 0), (.001, .03)], m_('plain', '#e0872a'), c=c + R @ V(0, -.03, .095), R=R @ eul(math.pi/2, 0, 0), seg=8)
    for s in (-1, 1): G = [[c + R @ V(s*(.02+.24*t), .01+.02*t, .045+.05*t-(1-u)*(.13*(1-t)**.6+.012)) for u in np.linspace(0, 1, 5)] for t in np.linspace(0, 1, 10)]; A.sheet(G, w, th=.006); A.tube([g[0] for g in G]+[g[-1] for g in G[::-1]], .006, r, seg=6, n=40); [flower(A, c + R @ V(s*(.09+.06*i), -.0, .035+.01*i), R @ V(0, -1, 0), .018, r) for i in range(2)]; A.sheet([[c + R @ V(s*(.012+.05*t)+u*.014, .0, -.07-.20*t) for u in (-1, 0, 1)] for t in np.linspace(0, 1, 6)], r, th=.005)
@prop('DC025', 'Ngựa gỗ bánh xe', 'daocu')
def woodhorse(A):
    w = wood('#a86a38', 'X'); d = wood('#6b3f22'); A.box((0, 0, 0), (.16, .055, .070), w, b=.022); A.box((.075, 0, .075), (.050, .045, .12), wood('#a86a38'), b=.016, R=eul(0, .35, 0)); A.box((.125, 0, .135), (.10, .044, .048), w, b=.015, R=eul(0, .3, 0)); [A.box((x, y, -.055), (.030, .020, .07), d, b=.006) for x in (-.055, .055) for y in (-.018, .018)]; [A.cyl(V(x, -.045, -.10), V(x, .045, -.10), .030, d) for x in (-.06, .06)]
    for i in range(8): p = V(.055+.008*i-.03*(i < 0), 0, .04+.017*i); A.tube([p, p + V(-.035, 0, .012), p + V(-.045, 0, -.012)], .008, m_('cloth', '#4a2c1c'), seg=6)
    [A.tube([V(-.08, 0, .02), V(-.12, .006*(i-2), .02), V(-.135, .010*(i-2), -.05)], .007, m_('cloth', '#4a2c1c'), seg=6) for i in range(5)]; [A.ball((.13, s*.023, .145), .006, m_('plain', '#1a0f0c'), seg=6) for s in (-1, 1)]; [A.box((.10, s*.014, .172), (.012, .008, .026), w, b=.003) for s in (-1, 1)]
@prop('DC026', 'Phách gỗ', 'daocu')
def clapper(A): [A.box((x, .006*i, .07), (.030, .013, .22), wood(c), b=.004, R=eul(0, x*2.5, 0)) for i, (x, c) in enumerate(((-.036, '#5a3018'), (0, '#d0a868'), (.036, '#5a3018')))]; tas(A, (0, 0, -.06), m_('cloth', '#c4241c'), .11, .014)
@prop('DC027', 'Ô giấy hoa mai', 'daocu')
def parasol(A, c='#e8cf9e', r=.36, H=.52):
    w = wood('#8a5a32'); A.cyl(V(0, 0, -.18), V(0, 0, H), .012, w); n = 48; a = np.linspace(0, 2*math.pi, n, endpoint=False); rg = [np.stack([np.cos(a)*r*t, np.sin(a)*r*t, H-.15*t**1.5+.006*np.cos(a*16)*t], 1) for t in (.03, .3, .6, .85, 1.0)]; A.loft(rg + [g - V(0, 0, .006) for g in rg[::-1]], m_('silk', c), cap=(1, 1)); A.torus((0, 0, H-.15), r, .006, w, seg=48); A.lathe([(.03, H-.012), (.018, H+.02), (.022, H+.035), (.004, H+.06)], w)
    for i in range(16): b = i/16*2*math.pi; d = V(math.cos(b), math.sin(b), 0); A.tube([V(0, 0, H-.012), d*r*.5+V(0, 0, H-.066), d*r+V(0, 0, H-.158)], .0045, w, seg=5); A.tube([V(0, 0, H-.20), d*r*.45+V(0, 0, H-.068)], .0035, w, seg=4)
    A.cyl(V(0, 0, H-.215), V(0, 0, H-.185), .024, w); br = m_('plain', '#4a2c1c'); up = lambda x, y: V(x, y, H-.15*(math.hypot(x, y)/r)**1.5+.010); A.tube([up(-.26, -.16), up(-.12, -.18), up(.04, -.14), up(.18, -.18)], .006, br, seg=5); [flower(A, up(x, y), V(0, 0, 1), .024, m_('plain', '#d63a36')) for x, y in ((-.22, -.16), (-.12, -.21), (-.02, -.15), (.08, -.20), (.17, -.16), (.10, -.12))]
@prop('DC028', 'Bàn cờ tướng gỗ', 'daocu')
def board(A, k=1.):
    """bàn 9 cột × 10 hàng, có sông và hai cung"""
    W, H = .27*k, .30*k; A.box((0, 0, 0), (W, H, .035*k), wood('#7a4222', 'X'), b=.006*k); A.box((0, 0, .012*k), (W*.94, H*.94, .016*k), wood('#d3a566', 'X'), b=.002*k); l = m_('plain', '#3a2014'); z = .0208*k; sx, sy = W*.84/8, H*.84/9; P = lambda i, j: V((i-4)*sx, (j-4.5)*sy, z); L = lambda a, b: A.box((a+b)/2, (max(abs(b-a)[0], .0014*k), max(abs(b-a)[1], .0014*k), .0012*k), l, b=.0003*k)
    for j in range(10): L(P(0, j), P(8, j))
    for i in range(9): [L(P(i, a), P(i, b)) for a, b in (((0, 9),) if i in (0, 8) else ((0, 4), (5, 9)))]
    for j in (0, 7): [A.cyl(P(a, j), P(b, j+2), .0009*k, l, seg=5, bev=.0001) for a, b in ((3, 5), (5, 3))]
@prop('DC029', 'Quả cầu lông gà', 'daocu')
def shuttle(A):
    A.lathe([(.01, -.02), (.026, -.018), (.030, 0), (.026, .018), (.01, .02)], m_('cloth', '#b0341f')); [A.torus((0, 0, z), .030, .006, m_('cloth', '#d8a048'), seg=16) for z in (-.008, .010)]
    for i in range(7): a = i/7*2*math.pi; d = norm(V(math.cos(a)*.42, math.sin(a)*.42, 1)); X = V(-math.sin(a), math.cos(a), 0); A.sheet([[V(0, 0, .015) + d*.16*t + X*u*.022*math.sin(min(t*1.3, 1)*2.7) for u in (-1, 0, 1)] for t in np.linspace(.05, 1, 7)], m_('cloth', '#efe6d4'), th=.005)
@prop('DC030', 'Gậy vua', 'daocu')
def scepter(A):
    s = m_('metal', '#8d8478'); A.cyl(V(0, 0, -.56), V(0, 0, .06), .019, wood('#3a3230')); [A.cyl(V(0, 0, z), V(0, 0, z+.045), .026, s) for z in (-.57, -.20, .02)]; A.ball((0, 0, .095), .040, s); swirl(A, V(0, -.040, .095), .02, s, r=.004)
@prop('DC031', 'Ngói lưu ly xám', 'daocu')
def tile_(A): m = m_('stone', '#5d6064', scale=5); [A.sheet([[V(.13*math.sin(a)*(1+.05*i), y, .12*math.cos(a)*(1+.04*i)-.05) for a in np.linspace(-1.45, 1.45, 13)] for y in (-.14+.08*i, -.02+.10*i)], m, th=.035) for i in range(3)]
@prop('DC032', 'Thùng nhuộm', 'daocu')
def dyetub(A, r=.22, H=.42):
    w = wood('#7a4e30'); n = 18
    for i in range(n): a = i/n*2*math.pi; A.box((math.cos(a)*r, math.sin(a)*r, H/2), (2*math.pi*r/n*.99, .030, H), w, R=eul(0, 0, a+math.pi/2), b=.006, taper=(1.1, 1))
    [A.torus((0, 0, z), r+.018, .010, m_('metal', '#4a4644'), seg=36) for z in (.07, .33)]; A.lathe([(.01, H-.03), (r*.98, H-.03)], m_('gloss', '#5b2a82', r=.15), cap=(1, 0))
    for i, c in enumerate(('#c878a8', '#a884d0', '#6a34a0')): b = -1.9+.55*i; d = V(math.cos(b), math.sin(b), 0); t_ = V(-d[1], d[0], 0); A.sheet([[d*(r+.005+.028*math.sin(min(t*3, 1.57))-.05*(1-min(t*4, 1))) + t_*u*.055 + V(0, 0, H+.018-.24*t+.004*math.sin(u*9)) for u in np.linspace(-1, 1, 7)] for t in np.linspace(0, 1, 9)], m_('cloth', c), th=.010)
@prop('DC033', 'Quầy thẻ phép', 'daocu')
def cardstall(A):
    w = wood('#6b4226'); wx = wood('#6b4226', 'X'); [A.cyl(V(x, y, 0), V(-x*.7, y, .52), .016, w) for x in (-.24, .24) for y in (-.12, .12)]; A.box((0, 0, .54), (.62, .30, .03), wx, b=.006); A.box((0, .14, .72), (.60, .03, .62), wx, b=.005); [A.cyl(V(x, .12, .50), V(x, .12, 1.16), .019, w) for x in (-.31, .31)]
    for r in range(2): A.box((0, -.05+.11*r, .575+.075*r), (.56, .09, .05), wx, b=.004); [(lambda i0, x: (card(A, e=0, b=('#8c2f2a', '#5a3a8a')[(i+r) % 2]), [A.v.__setitem__(q, A.v[q] @ eul(-.25, 0, 0).T + V(x, -.075+.11*r, .655+.075*r)) for q in range(i0, len(A.v))]))(len(A.v), (i-2)*.108) for i in range(5)]
    for i in range(7): A.sheet([[V(-.32+.092*i+u*.046+.046, -.02-.02*t, 1.17-.10*t-(.03 if t == 1 and abs(u) < .5 else 0)) for u in (-1, 0, 1)] for t in (0, .5, 1)], m_('cloth', ('#5a3a7a', '#b98a50')[i % 2]), th=.008)
def fix(A, i0, f):
    for i in range(i0, len(A.v)): A.v[i] = f(A.v[i])
