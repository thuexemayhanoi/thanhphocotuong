"""Kỹ xảo bằng hình học thật: hạt instance, vòng phép, vệt sáng. Mỗi hiệu ứng: dựng một lần, cập nhật theo thời gian."""
import bpy, math
import numpy as np
from .geo import *
from . import mat as M
from .body import swirl
g = M.get; PI = math.pi; L = {}
class Fx:
    """n bản sao của một lưới; f(i, t) → (vị trí, tỉ lệ, góc euler) hoặc None để ẩn"""
    def __init__(s, n, build, f, at=(0, 0, 0), t0=0., yaw=0.):
        A = Part('fx'); build(A); o = A.make(0); me = o.data; bpy.data.objects.remove(o); s.O = []; s.f = f; s.at = np.asarray(at, float); s.t0 = t0; s.R = eul(0, 0, yaw); s.yaw = yaw; s.k = 1.
        for _ in range(n): q = bpy.data.objects.new('fx', me); bpy.context.scene.collection.objects.link(q); q.hide_render = True; s.O.append(q)
    def up(s, t):
        for i, o in enumerate(s.O):
            r = s.f(i, t-s.t0) if t >= s.t0 else None; o.hide_render = r is None
            if r: p, k, e = r; o.location = tuple(s.at+s.R@np.asarray(p, float)*s.k); o.scale = tuple(np.broadcast_to(np.asarray(k, float)*s.k, (3,))); o.rotation_euler = (e[0], e[1], e[2]+s.yaw)
class Multi:
    def __init__(s, *a): s.a = a
    def up(s, t): [x.up(t) for x in s.a]
def R(i, j=0): return np.random.default_rng(i*7919+j*31+5).uniform(-1, 1, 6)
def fx(code, name, grp, dur):
    def d(f): L[code] = (name, grp, dur, f); return f
    return d
puff = lambda c, a: (lambda A: A.ball((0, 0, 0), 1.25, g('puff', c, a=min(a*2.1, .95)), seg=20))
star = lambda c, e=4: (lambda A: A.add(np.array([V(math.cos(a)*(1 if i % 2 == 0 else .42), y, math.sin(a)*(1 if i % 2 == 0 else .42)) for y in (-.10, .10) for i, a in enumerate(np.arange(10)*PI/5+PI/2)]+[V(0, -.22, 0), V(0, .22, 0)]), [(i, (i+1) % 10, 20) for i in range(10)]+[((i+1) % 10+10, i+10, 21) for i in range(10)]+[(i+10, (i+1) % 10+10, (i+1) % 10, i) for i in range(10)], g('glow', c, e=e)))
def loop(t, i, n, T): return ((t/T+i/n) % 1)
@fx('KX001', 'Hơi nước bánh bao', 'khoi', 3)
def _(**k): return Fx(10, puff('#ffffff', .045), lambda i, t: (lambda u: ((.12+.05*R(i)[0]+.10*u+.05*math.sin(u*5+i), .04*R(i)[1], .42*u), .025+.06*u if u < .8 else .073*(1-u)/.2, (0, 0, 0)))(loop(t, i, 10, 2.2)), **k)
@fx('KX002', 'Bụi chân bước', 'khoi', .6)
def _(**k): return Fx(9, puff('#d8c4a0', .35), lambda i, t: None if t > .6 else ((R(i)[0]*.42*(t/.6)**.5, R(i)[1]*.30*(t/.6)**.5, .05+.18*abs(R(i)[2])*(t/.6)), (.05+.10*(t/.6))*(1-(t/.6)**3), (0, 0, 0)), **k)
@fx('KX003', 'Khói đại bác', 'khoi', 1.8)
def _(**k): return Fx(26, puff('#cfcac2', .42), lambda i, t: None if t > 1.8 else (lambda u, r: ((r[0]*.5*u**.5, -1.9*u**.45*(.5+.5*abs(r[1])), r[2]*.42*u**.5+.5*u), (.10+.36*u**.6)*(1-u**4), (0, 0, 0)))(t/1.8, R(i)), **k)
@fx('KX004', 'Chớp lửa nòng pháo', 'lua', .25)
def _(**k): return Multi(Fx(1, star('#ffb52e', 14), lambda i, t: None if t > .22 else ((0, -.25, 0), .25+2.2*t, (0, t*5, 0)), **k), Fx(12, lambda A: A.ball((0, 0, 0), (.4, 1.6, .4), g('glow', '#ff8a1f', e=9), seg=8), lambda i, t: None if t > .45 else ((R(i)[0]*1.2*t, -4*t*(.6+.4*abs(R(i)[1])), R(i)[2]*1.2*t), .05*(1-t/.45), (0, 0, 0)), **k))
@fx('KX005', 'Lửa bập bùng', 'lua', 3)
def _(**k): return Fx(16, lambda A: A.lathe([(.01, 0), (.5, .35), (.36, .8), (.01, 1.6)], g('glow', '#ff8c22', e=7), seg=10), lambda i, t: (lambda u, r: ((r[0]*.18*(1-u), r[1]*.18*(1-u), .55*u), .20*(1-u)**.7+.02, (.2*math.sin(t*9+i), .2*math.cos(t*8+i), 0)))(loop(t, i, 16, .8), R(i)), **k)
@fx('KX006', 'Tàn lửa bay', 'lua', 3)
def _(**k): return Fx(22, lambda A: A.ball((0, 0, 0), 1, g('glow', '#ffb040', e=12), seg=6), lambda i, t: (lambda u, r: ((r[0]*.6+.15*math.sin(t*3+i), r[1]*.6, 1.9*u), .014*(1-u), (0, 0, 0)))(loop(t, i, 22, 2.4), R(i)), **k)
@fx('KX007', 'Va chạm sao vàng', 'hai', .5)
def _(**k): return Multi(Fx(1, star('#ffd23a', 6), lambda i, t: None if t > .28 else ((0, 0, 0), .10+.34*(1-(1-t/.28)**3), (0, t*3, 0)), **k), Fx(8, star('#fff0b0', 6), lambda i, t: None if t > .5 else ((math.cos(i*PI/4)*1.5*t, 0, math.sin(i*PI/4)*1.5*t), .07*(1-t/.5), (0, t*8, 0)), **k))
@fx('KX008', 'Sao xoay quanh đầu', 'hai', 3)
def _(**k): return Fx(5, star('#ffd23a', 4), lambda i, t: ((math.cos(t*4+i*2*PI/5)*.36, math.sin(t*4+i*2*PI/5)*.36, .05*math.sin(t*6+i)), .065, (0, t*5, 0)), **k)
@fx('KX009', 'Mồ hôi văng', 'hai', .9)
def _(**k): return Fx(6, lambda A: A.lathe([(.01, -.6), (.5, -.3), (.42, .15), (.01, 1.)], g('gloss', '#9fd8f0', r=.08), seg=12), lambda i, t: (lambda q: None if q > .7 else ((.30*(1 if i % 2 else -1)*(1+q*1.4), 0, .15+.10*(i//2)+.9*q-2.0*q*q), .042, (0, (.7 if i % 2 else -.7), 0)))((t+i*.12) % .9), **k)
@fx('KX010', 'Dấu tức giận', 'hai', 1.5)
def _(**k): return Fx(1, lambda A: [A.tube([V(sx*.25, 0, sz*1.0), V(sx*.32, 0, sz*.42), V(sx*.42, 0, sz*.32), V(sx*1.0, 0, sz*.25)], .13, g('glow', '#e0261c', e=1.4), seg=8) for sx in (-1, 1) for sz in (-1, 1)], lambda i, t: ((0, 0, 0), .10*(min(t*6, 1)+.14*math.sin(t*14)), (0, .15, 0)), **k)
@fx('KX011', 'Dấu chấm than bật lên', 'hai', 1.2)
def _(**k): return Fx(1, lambda A: (A.lathe([(.01, .35), (.13, .38), (.24, 1.2), (.01, 1.35)], g('glow', '#ffcf2e', e=2.2), seg=14), A.ball((0, 0, .10), .16, g('glow', '#ffcf2e', e=2.2))), lambda i, t: None if t > 1.2 else ((0, 0, .10*math.sin(min(t*8, PI))), .26*min(t*8, 1)*(1+.12*math.sin(t*20)*max(0, 1-t*2)), (0, .08*math.sin(t*9), 0)), **k)
@fx('KX012', 'Dấu hỏi lơ lửng', 'hai', 2)
def _(**k): return Fx(1, lambda A: (A.tube([V(-.30, 0, .95), V(-.18, 0, 1.25), V(.14, 0, 1.30), V(.32, 0, 1.02), V(.14, 0, .74), V(0, 0, .58), V(0, 0, .38)], .11, g('glow', '#7fd0ff', e=1.8), seg=10, n=30), A.ball((0, 0, .08), .14, g('glow', '#7fd0ff', e=1.8))), lambda i, t: ((0, 0, .04*math.sin(t*4)), .26*min(t*5, 1), (0, .18*math.sin(t*3), 0)), **k)
@fx('KX013', 'Lấp lánh phép thuật', 'phep', 2)
def _(**k): return Fx(24, star('#ffe9a0', 9), lambda i, t: (lambda u, r: ((r[0]*.7, r[1]*.7, r[2]*.7+.8+.4*u), .055*math.sin(u*PI), (0, t*4+i, 0)))(loop(t, i, 24, 1.3), R(i, int(t/1.3+i/24))), **k)
def circ(c, e): 
    def b(A): m = g('glow', c, e=e); [A.torus((0, 0, 0), r, w, m, seg=64, s2=6) for r, w in ((1, .014), (.88, .008), (.45, .010))]; [A.tube([V(math.cos(a)*.45, math.sin(a)*.45, 0), V(math.cos(a)*.88, math.sin(a)*.88, 0)], .007, m, seg=5) for a in np.arange(8)*PI/4]; [swirl(A, V(math.cos(a)*.67, math.sin(a)*.67, 0), .11, m, R=eul(-PI/2, 0, 0)@eul(0, 0, 0), r=.010) for a in np.arange(8)*PI/4+PI/8]
    return b
@fx('KX014', 'Vòng trận pháp dưới chân', 'phep', 3)
def _(**k): return Multi(Fx(1, circ('#ffb52e', 5), lambda i, t: ((0, 0, .03), min(t*2, 1)*1.1, (0, 0, t*.8)), **k), Fx(1, circ('#ff7a2e', 4), lambda i, t: ((0, 0, .05+.02*math.sin(t*3)), min(t*1.6, 1)*.75, (0, 0, -t*1.3)), **k))
@fx('KX015', 'Sóng xung kích', 'phep', .6)
def _(**k): return Fx(3, lambda A: A.torus((0, 0, 0), 1, .035, g('glow', '#ffe0a0', e=5), seg=60, s2=6), lambda i, t: (lambda q: None if q < 0 or q > .5 else ((0, 0, .05), (.2+3.4*q**.6*2, .2+3.4*q**.6*2, 1-q*2), (0, 0, 0)))(t-i*.10), **k)
@fx('KX016', 'Tia chiếu tướng dọc cột', 'co', 1.6)
def _(L_=6., **k): return Multi(Fx(1, lambda A: A.box((0, -.5, 0), (.10, 1, .03), g('glow', '#ff4a2a', e=8), b=.01), lambda i, t: ((0, 0, .06), (1+.3*math.sin(t*22), L_*min(t*3.2, 1), 1), (0, 0, 0)), **k), Fx(14, star('#ffb04a', 9), lambda i, t: (lambda u: None if u*L_ > L_*min(t*3.2, 1) else ((.10*R(i)[0], -u*L_, .15+.12*R(i)[1]), .05, (0, t*6, 0)))(loop(t, i, 14, 1.0)), **k))
@fx('KX017', 'Chặn chân Mã', 'co', 1.4)
def _(**k):
    def b(A): m = g('glow', '#ff3a26', e=1.6); [A.box((0, 0, 0), (.20, 1.5, .05), m, R=eul(0, 0, a), b=.02) for a in (PI/4, -PI/4)]; A.torus((0, 0, 0), .95, .05, m, seg=48, s2=6)
    return Fx(1, b, lambda i, t: ((0, 0, .05), .36*min(t*7, 1)*(1+.08*math.sin(t*16)), (0, 0, 0)), **k)
@fx('KX018', 'Giao điểm sáng lên', 'co', 1.5)
def _(**k): return Multi(Fx(1, lambda A: A.lathe([(.01, 0), (.36, 0), (.36, .02), (.01, .02)], g('glow', '#ffd257', e=4)), lambda i, t: ((0, 0, .03), min(t*5, 1)*(1+.06*math.sin(t*9)), (0, 0, 0)), **k), Fx(1, lambda A: A.loft([[V(math.cos(a)*.34, math.sin(a)*.34, z) for a in np.linspace(0, 2*PI, 24, endpoint=False)] for z in (0, 1)], g('sheer', '#ffd98a', a=.18), cap=(0, 0)), lambda i, t: ((0, 0, .04), (1, 1, 1.6*min(t*3, 1)), (0, 0, 0)), **k))
@fx('KX019', 'Tốt qua sông phát sáng ngang', 'co', 2)
def _(**k): return Fx(2, lambda A: A.add([V(0, -.14, 0), V(.5, -.14, 0), V(.5, -.30, 0), V(.95, 0, 0), V(.5, .30, 0), V(.5, .14, 0), V(0, .14, 0)]+[V(0, -.14, .05), V(.5, -.14, .05), V(.5, -.30, .05), V(.95, 0, .05), V(.5, .30, .05), V(.5, .14, .05), V(0, .14, .05)], [(6, 5, 4, 3, 2, 1, 0), (7, 8, 9, 10, 11, 12, 13)]+[(i, (i+1) % 7, (i+1) % 7+7, i+7) for i in range(7)], g('glow', '#5fe08a', e=4)), lambda i, t: (((.45+.12*math.sin(t*7))*(1 if i == 0 else -1), 0, .04), .8*min(t*4, 1), (0, 0, 0 if i == 0 else PI)), **k)
@fx('KX020', 'Nước mắt tuôn', 'nuoc', 2)
def _(**k): return Fx(14, lambda A: A.ball((0, 0, 0), 1, g('gloss', '#a8e0f5', r=.06), seg=8), lambda i, t: (lambda u: (((.09+.16*u)*(1 if i % 2 else -1), -.03-.12*u, .16*u-.75*u*u), .020+.008*u, (0, 0, 0)))(loop(t, i//2, 7, .7)), **k)
@fx('KX021', 'Mưa rơi', 'nuoc', 4)
def _(**k): return Fx(420, lambda A: A.cyl(V(0, 0, 0), V(0, 0, 1), .5, g('sheer', '#d5e4f0', a=.55), seg=5, bev=.05), lambda i, t: (lambda u, r: ((r[0]*7, r[1]*7, 7*(1-u)), (.010, .010, .34), (.05, 0, 0)))(loop(t, R(i)[3]*50, 100, .75), R(i)), **k)
@fx('KX022', 'Tuyết rơi', 'nuoc', 6)
def _(**k): return Fx(300, lambda A: A.ball((0, 0, 0), 1, g('plain', '#ffffff'), seg=6), lambda i, t: (lambda u, r: ((r[0]*7+.25*math.sin(t+i), r[1]*7+.2*math.cos(t*.8+i), 6*(1-u)), .016+.014*abs(r[4]), (0, 0, 0)))(loop(t, R(i)[3]*50, 100, 5.5), R(i)), **k)
@fx('KX023', 'Cánh hoa bay', 'gio', 5)
def _(**k): return Fx(60, lambda A: A.ball((0, 0, 0), (1, .7, .10), g('cloth', '#f0a0b4'), seg=8), lambda i, t: (lambda u, r: ((r[0]*3.5+1.4*u, r[1]*3+.3*math.sin(t*2+i), 3.6*(1-u)), .035, (t*2+i, t*1.5+i, t)))(loop(t, R(i)[3]*30, 60, 4.5), R(i)), **k)
@fx('KX024', 'Vệt tốc độ', 'gio', .8)
def _(**k): return Fx(18, lambda A: A.box((0, .5, 0), (.02, 1, .02), g('glow', '#ffffff', e=1.2), b=.005), lambda i, t: (lambda u, r: ((r[0]*.9, -1.2+3.4*u, .9+r[2]*.85), (1, .9*math.sin(u*PI), 1), (0, 0, 0)))(loop(t, R(i)[3]*9, 18, .38), R(i)), **k)
@fx('KX025', 'Đồng tiền tung tóe', 'hai', 1.4)
def _(**k):
    from .props import coin
    return Fx(22, coin, lambda i, t: (lambda r: None if t > 1.6 else ((r[0]*1.5*t, r[1]*1.2*t, max(.02, (2.6+1.3*r[2])*t-4.9*t*t)), .9, (t*9+i, t*7, i)))(R(i)), **k)
@fx('KX026', 'Bùm khói biến hình', 'phep', .9)
def _(**k): return Multi(Fx(24, puff('#f4ecff', .55), lambda i, t: None if t > .9 else (lambda u, r: ((r[0]*.9*u**.4, r[1]*.9*u**.4, .8+r[2]*.9*u**.4), (.16+.34*u**.5)*(1-u**3), (0, 0, 0)))(t/.9, R(i)), **k), Fx(14, star('#ffd257', 8), lambda i, t: None if t > .9 else ((R(i, 2)[0]*2*t, R(i, 2)[1]*2*t, .9+R(i, 2)[2]*2*t), .08*(1-t/.9), (0, t*9, 0)), **k))
@fx('KX027', 'Xoắn thời gian đảo ngược', 'phep', 2.5)
def _(**k): return Fx(60, lambda A: A.ball((0, 0, 0), 1, g('glow', '#7fc8ff', e=6), seg=6), lambda i, t: (lambda u: ((math.cos(u*14-t*3)*(.25+1.1*u), math.sin(u*14-t*3)*(.25+1.1*u), .1+1.9*(1-u)), .012+.020*(1-u), (0, 0, 0)))((i/60-t*.3) % 1), **k)
@fx('KX028', 'Kiếm khí hình bán nguyệt', 'kiem', .5)
def _(**k): return Fx(1, lambda A: A.sheet([[V(math.sin(a)*(1-.16*q*math.cos(a)**2), -math.cos(a)*(1-.30*q*math.cos(a)), .0) for a in np.linspace(-1.3, 1.3, 25)] for q in (0, .5, 1)], g('glow', '#bfe8ff', e=5), th=.012), lambda i, t: None if t > .5 else ((0, -3.4*t, 1.0), (.7+1.2*t, .7+1.2*t, 1), (-.75, .35, 0)), **k)
@fx('KX029', 'Tia lửa kiếm chạm', 'kiem', .5)
def _(**k): return Fx(26, lambda A: A.box((0, 0, .5), (.18, .18, 1), g('glow', '#ffd98a', e=14), b=.03), lambda i, t: None if t > .45 else (lambda r: ((r[0]*2.4*t, r[1]*2.4*t, r[2]*2.4*t-3*t*t), (.05, .05, .10*(1-t/.45)), (r[1]*2, r[0]*2, 0)))(R(i)), **k)
@fx('KX030', 'Sen nước bắn lên', 'nuoc', 1)
def _(**k): return Multi(Fx(30, lambda A: A.ball((0, 0, 0), 1, g('gloss', '#bfe6f2', r=.05), seg=8), lambda i, t: None if t > .9 else (lambda r: ((r[0]*1.3*t, r[1]*1.3*t, (2.6+1.2*r[2])*t-4.9*t*t), .035*(1-t*.6), (0, 0, 0)))(R(i)), **k), Fx(3, lambda A: A.torus((0, 0, 0), 1, .03, g('gloss', '#dff2f8', r=.1), seg=48, s2=6), lambda i, t: None if t < i*.15 or t > 1.4 else ((0, 0, .02), .2+1.3*(t-i*.15), (0, 0, 0)), **k))

from . import vfx2, vfx3  # noqa: lô 2, 3 tự ghi vào L
