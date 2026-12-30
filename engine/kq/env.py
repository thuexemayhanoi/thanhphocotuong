"""Bối cảnh và thành phố. Thành phố là bàn cờ 9 cột × 10 hàng, mỗi giao điểm cách nhau 24 m, sông Sở Hà nằm giữa hàng 5 và 6."""
import bpy, math
import numpy as np
from .geo import *
from . import mat as M, arch as AR, stage as S, props as PR
from .arch import inst, paving, Part, wood
g = M.get; PI = math.pi; SETS = {}; O = 24.0
def tp(col, row): return ((col-5)*O, (row-5.5)*O)
def bc(code, name, col, row, cam, tgt, lens=35, mood='ngay'):
    def d(f): SETS[code] = dict(ten=name, cot=col, hang=row, xy=tp(col, row), cam=cam, tgt=tgt, lens=lens, mood=mood, fn=f); return f
    return d
# ---------- trời và thời tiết ----------
MOOD = {
 'ngay': dict(sky=('#cfe0ee', '#4f8fd6'), e=1.05, sun=(-.55, -.75, .95), se=3.6, sc='#ffe6bd', cloud=.55),
 'binh_minh': dict(sky=('#f6c9a0', '#7fa6d0'), e=.95, sun=(.9, -.55, .36), se=3.6, sc='#ffb37a', cloud=.6),
 'hoang_hon': dict(sky=('#f2a35e', '#5a5f9a'), e=1.0, sun=(-.95, -.45, .36), se=4.2, sc='#ff9a50', cloud=.65),
 'dem': dict(sky=('#2c3f6a', '#0c1430'), e=2.0, sun=(-.4, -.6, .9), se=.55, sc='#9db8ff', cloud=.2),
 'mua': dict(sky=('#8d99a5', '#5f6d7c'), e=1.35, sun=(-.3, -.5, .9), se=.7, sc='#dfe8f2', cloud=.1),
 'suong': dict(sky=('#d9dcd8', '#b9c4cc'), e=.85, sun=(-.5, -.6, .6), se=1.0, sc='#fff2df', cloud=.0),
 'tuyet': dict(sky=('#e3e9ef', '#a9bccd'), e=.85, sun=(-.5, -.7, .5), se=1.6, sc='#fff0e0', cloud=.1),
 'le_hoi': dict(sky=('#5b3a62', '#141636'), e=1.5, sun=(-.5, -.6, .8), se=.7, sc='#ffc08a', cloud=.3),
 'trong_nha': dict(sky=('#e6cfa8', '#c8a878'), e=2.3, sun=(-.6, -.8, .7), se=1.2, sc='#ffd9a0', cloud=0),
 'nguc': dict(sky=('#3a4048', '#1a1e24'), e=1.2, sun=(.2, -.6, .8), se=.4, sc='#a8c0d8', cloud=0)}
def mood(nm):
    m = MOOD[nm]; s = bpy.context.scene; w = bpy.data.worlds.new('troi'); s.world = w; t = w.node_tree
    if t is None: w.use_nodes = True; t = w.node_tree
    b = next(n for n in t.nodes if n.type == 'BACKGROUND'); b.inputs[1].default_value = m['e']; N, L = t.nodes.new, t.links.new; tc = N('ShaderNodeTexCoord'); x = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], x.inputs[0]); r = N('ShaderNodeValToRGB'); L(x.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position = .02; e[0].color = M.srgb(m['sky'][0]); e[1].position = .55; e[1].color = M.srgb(m['sky'][1]); out = r.outputs[0]
    if m['cloud']:
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 5.0); L(tc.outputs['Generated'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.1; n.inputs['Detail'].default_value = 6; L(mp.outputs[0], n.inputs[0]); c = N('ShaderNodeValToRGB'); L(n.outputs[0], c.inputs[0]); q = c.color_ramp.elements; q[0].position = .52; q[0].color = (0, 0, 0, 1); q[1].position = .70; q[1].color = (m['cloud'],)*3+(1,); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; I = [i for i in mx.inputs if i.enabled]; L(c.outputs[0], I[0]); L(out, I[1]); I[2].default_value = M.srgb('#fff4e6' if nm != 'dem' else '#5a6a90'); out = next(o for o in mx.outputs if o.enabled)
    L(out, b.inputs[0]); d = np.array(m['sun'])*30; S.light('SUN', d, m['se'], m['sc'], .06, (0, 0, 0)); return m
def fog(dens=.02, size=(60, 60, 12), col='#e6e2d8'):
    A = Part('suong'); A.box((0, 0, size[2]/2), size, g('plain', '#ffffff'), b=.01); o = A.make(); m = bpy.data.materials.new('suong'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); v = t.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = dens; v.inputs['Color'].default_value = M.srgb(col); q = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(v.outputs[0], q.inputs['Volume']); o.data.materials.clear(); o.data.materials.append(m); return o
def one(fn, loc=(0, 0, 0), rz=0., k=1., key=None): return inst(key or getattr(fn, '__name__', 'x')+str(id(fn)), loc, rz, k, fn)
def I(code, x, y, rz=0., k=1., z=0.): return inst(code, (x, y, z), rz, k)
def far(red=True, y=62):
    for i, (x, k) in enumerate(((-48, 1.1), (8, 1.35), (58, 1.0))): one(lambda A, i=i: AR.mountain(A, i+1), (x, y+i*6, -1), 0, k, key=f'nui{i}')
def grassland(size=70): A = Part('dat'); A.sheet([[V(x, y, -.16) for x in np.linspace(-size, size, 5)] for y in np.linspace(-size, size, 5)][::1], g('grass', '#7a8a48'), th=.02); return A.make()
def extras(pts, seed=1): 
    for i, (c, x, y, r) in enumerate(pts): I(c, x, y, r)
# ---------- 26 bối cảnh ----------
@bc('BC01', 'Chợ cổ trang trước cổng thành', 6, 2, (0, -8.2, 1.75), (0, 0, 1.35), 38)
def cho(s=0):
    grassland(); paving(-9, 9, -9, 15, .62); I('KT022', 0, 17.5); [I('KT021', q*9.4, 17.5) for q in (-1, 1)]; [I('KT021', q*17.4, 17.5) for q in (-1, 1)]; I('KT023', -14, 13, .0, .9); far(); I('KT005', -6.6, 6.0, PI/2); I('KT003', 7.6, 8.2, -PI/2); I('KT001', -8.0, 11.6, PI/2, 1); I('KT002', -8.6, -.2, PI/2); I('KT008', 7.6, 1.6, -PI/2); I('KT001', 8.4, -4.8, -PI/2)
    one(lambda A: AR.stall(A, '#a8332a', '#c9a878'), (-4.4, 1.2, 0), PI/2, key='sap_a'); one(lambda A: AR.stall(A, '#c08a3a', '#d8c8a0', 2), (4.6, 5.0, 0), -PI/2, key='sap_b'); one(lambda A: AR.stall(A, '#4a6a4a', '#d8c8a0', 1), (4.4, -.6, 0), -PI/2, key='sap_c'); extras([('DC037', -5.4, -1.6, 0), ('DC038', -6.0, -2.4, .3), ('DC039', -5.2, -2.6, .8), ('DC058', 5.6, 2.2, 0), ('DC048', 4.9, 9.8, .4), ('DC042', -3.6, 9.5, 0), ('DC042', 3.2, 12, 0), ('DC060', 5.8, 13.6, 0), ('DC060', -5.6, -6.0, 1), ('DC043', -3.2, 4, 0)])
@bc('BC02', 'Cổng kinh thành Đỏ', 5, 1, (4.0, -12, 1.5), (0, 0, 3.2), 32)
def congdo(s=0): grassland(); paving(-7, 7, -14, 6, .7); I('KT022', 0, 4); [I('KT021', q*(9.4+8*i), 4) for q in (-1, 1) for i in range(3)]; [I('KT023', q*13.5, 2.2) for q in (-1, 1)]; far(); [I('DC042', q*3.6, y) for q in (-1, 1) for y in (-1, -5)]; [I('DC045', q*2.6, .6) for q in (-1, 1)]; I('DC041', 5.2, -.6); I('DC060', -6.8, -3); I('DC060', 7.6, -7)
def black_gate(A): AR.gate(A, '#2f3a44', bc='#8f8a80', fl='#24262c')
@bc('BC03', 'Cổng kinh thành Đen', 5, 10, (-4.0, -12, 1.5), (0, 0, 3.2), 32, 'binh_minh')
def congden(s=0): grassland(); paving(-7, 7, -14, 6, .7, '#8d8a80'); one(black_gate, (0, 4, 0), key='congden'); [one(lambda A: AR.citywall(A, col='#8f8a80'), (q*(9.4+8*i), 4, 0), key='tuongden') for q in (-1, 1) for i in range(3)]; far(); [one(lambda A: AR.banner(A, col='#24262c', em='#b0aca0'), (q*3.6, y, 0), key='phuonden') for q in (-1, 1) for y in (-1, -5)]; [I('DC045', q*2.6, .6) for q in (-1, 1)]; I('DC063', -7.2, -2); I('DC063', 7.4, -4); I('DC044', 4.6, -2.6); I('DC044', -4.6, -2.6)
def river(y0=-3, w=11, L=80):
    A = Part('song'); A.sheet([[V(x, y, -.75) for x in np.linspace(-L, L, 41)] for y in np.linspace(y0-w/2, y0+w/2, 21)], g('water', '#2f6f7a'), th=.02); A.make(); B = Part('bo'); 
    for q in (-1, 1): y = y0+q*w/2; B.sheet([[V(x, y+q*d+.35*math.sin(x*.5+q), z) for x in np.linspace(-L, L, 81)] for d, z in ((-.3, -1.3), (.0, -.55), (.5, -.12), (1.2, -.06))][::q], g('stone', '#8f8468', scale=.8), th=.12)
    B.make()
def banks(y0, w, L=70):
    A = Part('dat2'); [A.sheet([[V(x, y0+q*(w/2+.9+d), -.08) for x in np.linspace(-L, L, 5)] for d in (0, 20, 60)][::q], g('grass', '#7a8a48'), th=.03) for q in (-1, 1)]; A.make()
@bc('BC04', 'Bến đò Sở Hà', 7, 5, (-5.2, -8.6, 2.0), (.6, 0, .9), 36)
def bendo(s=0): river(4, 13); banks(4, 13); paving(-6, 6, -9, -3.6, .62); I('KT025', 0, -1.4); I('DC049', 2.6, 1.2, .25, 1, -.92); I('DC049', -6.5, 6.4, -1.2, 1, -.92); I('DC061', -5.0, -3.6); I('DC061', 7.5, -4.2, 1); I('KT019', 7.8, -8.0, -.6); extras([('DC037', -2.2, -4.6, 0), ('DC038', -2.9, -4.0, .4), ('DC039', 2.4, -4.8, .3), ('DC065', -3.6, -3.4, 0), ('DC065', 4.2, -3.4, 0), ('DC042', 3.4, -5.6, 0), ('DC064', -8, -2.9, 0)]); [I('KT001', x, 16, PI) for x in (-13, -4, 9)]; [I('DC061', x, 13.4) for x in (-9, 2, 14)]; far(y=70)
@bc('BC05', 'Cầu đá Hán Giới', 5, 5, (-9.5, -6.5, 2.4), (0, 1.5, 1.0), 34, 'hoang_hon')
def cauda(s=0): river(2, 9); banks(2, 9); inst('KT024', (0, 2, .0), PI/2); paving(-2.2, 2.2, -14, -3.6, .6); paving(-2.2, 2.2, 7.6, 16, .6, seed=3); I('KT026', 0, -5.2); I('KT026', 0, 9.4); I('DC061', -4.6, -4); I('DC062', 5.2, -4.4); I('DC062', -5, 8.4); I('KT018', 9, -6.6); far(y=66); [I('KT002', x, 15, PI) for x in (-9, 9)]; I('DC044', 2.8, -4); I('DC044', -2.8, -4)
@bc('BC06', 'Sân chầu điện Đỏ', 5, 1, (0, -15, 1.8), (0, 0, 3.6), 32)
def dien_do(s=0, code='KT012', fl='#a3261d', pv='#b5a488'): grassland(); paving(-13, 13, -16, 0, .95, pv); I(code, 0, 5.6); [one(lambda A: AR.banner(A, col=fl), (q*5.4, y, 0), key='ph'+fl) for q in (-1, 1) for y in (-3, -7, -11)]; [I('DC045', q*3.0, -3.6, 0, 1.3) for q in (-1, 1)]; [I('DC044', q*7.6, y) for q in (-1, 1) for y in (-5, -10)]; [I('KT021', q*16, y, PI/2) for q in (-1, 1) for y in (-10, -2, 6)]; I('DC055', 0, -5.4, 0, 1.5); far(y=66)
bc('BC07', 'Sân chầu điện Đen', 5, 10, (0, -15, 1.8), (0, 0, 3.6), 32, 'hoang_hon')(lambda s=0: dien_do(s, 'KT013', '#24262c', '#8e8b84'))
@bc('BC08', 'Sân Cửu Cung', 5, 2, (-4.8, -7.4, 3.0), (0, 0, .7), 36)
def cuucung(s=0): grassland(); paving(-10, 10, -10, 10, .8, '#b0a084'); I('KT028', 0, 0); [I('KT009', 0, 9.5)]; [I('KT011', q*11.5, 2, -q*PI/2, .85) for q in (-1, 1)]; [I('DC044', a*4.2, b*4.2) for a in (-1, 1) for b in (-1, 1)]; I('DC060', -6, 6); I('DC060', 6.4, 6.4); far(y=66)
def room(w=9, d=7, h=3.6, wl='#b99a6a', fl='#7a4a2c', col=AR.RED, win=True, dark=False):
    A = Part('phong'); A.box((0, 0, -.12), (w+.4, d+.4, .08), wood('#3a2418', 'Y'), b=.005); [A.box((-w/2+w*(i+.5)/16, 0, -.03), (w/16*.985, d, .06), wood(fl, 'Y'), b=.006) for i in range(16)]; [AR.wallpanel(A, (-w/2+w*(i+.5)/4, d/2, 0), w/4-.2, h-.3, kind='cua_so' if win else 'mo', wl=wl, glow=.9 if win else 0) for i in range(4)]; [[AR.wallpanel(A, (q*w/2, -d/2+d*(i+.5)/3, 0), d/3-.2, h-.3, eul(0, 0, -q*PI/2), kind='cua_so' if win and i == 1 else 'mo', wl=wl, glow=.9 if win else 0) for i in range(3)] for q in (-1, 1)]; [A.cyl(V(x, d/2-.12, 0), V(x, d/2-.12, h), .13, wood(col)) for x in np.linspace(-w/2, w/2, 5)]; [A.cyl(V(q*(w/2-.1), y, 0), V(q*(w/2-.1), y, h), .13, wood(col)) for q in (-1, 1) for y in np.linspace(-d/2, d/2, 4)]; [A.box((0, y, h-.05), (w, .20, .24), wood(col, 'X'), b=.02) for y in np.linspace(-d/2, d/2, 4)]; A.box((0, d/2-.1, h-.35), (w, .16, .22), wood(col, 'X'), b=.02); A.box((0, 0, h+.16), (w+.4, d+.4, .1), wood('#5a3826', 'X'), b=.01); A.make()
@bc('BC09', 'Trong tửu quán', 6, 3, (0, -5.6, 1.7), (0, .6, 1.05), 28, 'trong_nha')
def tuuquan(s=0): room(); I('DC034', -2.3, .5); I('DC034', 2.3, .9, .1); [I('DC036', x, y) for x, y in ((-2.3, -.2), (-2.3, 1.2), (2.3, .2), (2.35, 1.6))]; one(lambda A: AR.table(A, (0, 0, 0), 3.0, .6, 1.0, '#5a3020'), (0, 2.6, 0), key='quay'); [one(lambda A: PR.winejar(A), (-1.1+.45*i, 2.6, 1.03), key='vo') for i in range(6)]; I('DC058', 3.7, 2.7); I('DC058', -3.7, 2.7, 2); I('DC037', 3.8, -1.2); [one(lambda A: AR.lantern(A, (0, 0, 0), .17, e=5), (x, y, 3.3), key='den') for x, y in ((-2.3, .4), (2.3, .8), (0, 2.2))]; S.light('AREA', (0, -1.5, 3.2), 110, '#ffca86', 3, (0, 1, .8)); S.light('AREA', (-3.4, -3.5, 2.6), 70, '#ffe2b8', 1.6, (0, .5, 1)); 
@bc('BC10', 'Phòng ngai', 5, 1, (0, -7.4, 1.7), (0, 1.6, 1.35), 32, 'trong_nha')
def phongngai(s=0): room(11, 9, 4.6, '#8a4a30', '#5a3422', win=False); one(lambda A: A.box((0, 0, 0), (2.2, 8.4, .02), g('cloth', '#8a221c'), b=.004), (0, 0, .015), key='tham'); one(lambda A: AR.steps(A, (0, 0, 0), 4.6, .45, 3), (0, 2.5, 0), key='bac'); one(lambda A: A.box((0, 0, .225), (4.6, 1.9, .45), g('stone', '#a89878'), b=.03), (0, 3.45, 0), key='be'); inst('DC050', (0, 3.5, .45)); I('DC051', -3.8, 3.4, .3, 1.2); I('DC051', 3.8, 3.4, -.3, 1.2); [I('DC055', q*2.6, 1.7) for q in (-1, 1)]; [one(lambda A: AR.lantern(A, (0, 0, 0), .24, e=4), (q*3.2, y, 4.2), key='den2') for q in (-1, 1) for y in (-1.6, 1.4)]; S.light('AREA', (0, -2.5, 4.2), 200, '#ffd09a', 3, (0, 2.5, 1)); S.light('AREA', (0, 2.4, 4.3), 90, '#ffbe70', 1.5, (0, 3.4, 1))
@bc('BC11', 'Quầy lĩnh lương', 4, 2, (-1.6, -7.2, 1.6), (0, 0, 1.3), 38)
def linhluong(s=0): grassland(); paving(-8, 8, -9, 8, .62); I('KT020', 0, 2.2, 0, 1.12); I('KT014', -7.6, 3.4, PI/2); I('KT009', 1.5, 12, 0, .9); I('KT001', 8.2, 3.4, -PI/2); extras([('DC038', 2.9, 1.9, .2), ('DC038', 3.4, 2.7, 0), ('DC053', -3.0, 3.6, 0), ('DC042', -2.4, .8, 0), ('DC042', 3.8, .4, 0), ('DC060', 5.4, 7, 0), ('DC037', -2.5, 2.4, 0)]); far()
@bc('BC12', 'Công đường xử án', 3, 2, (0, -9.6, 1.8), (0, 0, 1.6), 32)
def congduong(s=0): grassland(); paving(-9, 9, -11, 0, .75); I('KT010', 0, 4.2); inst('DC034', (0, 3.6, .62), 0, 1.25); [I('DC053', q*4.6, -.4, q*.2) for q in (-1, 1)]; I('DC056', -5.8, -2.4, .4); [I('KT021', q*10.5, y, PI/2) for q in (-1, 1) for y in (-6, 2)]; I('DC060', 7, -6); far()
@bc('BC13', 'Doanh trại', 2, 4, (-3.4, -9.4, 1.9), (.4, 0, 1.2), 34, 'binh_minh')
def doanhtrai(s=0): grassland(); [I('KT016', x, y, .2*i) for i, (x, y) in enumerate(((-5, 3.6), (.4, 6), (6, 3.4), (-9.6, 8), (10.4, 8.4)))]; I('DC057', 0, -.4); I('DC053', -3.4, .6, .5); I('DC041', 4.4, -.6, -.3); [I('DC042', x, y) for x, y in ((-2.4, 3.8), (3.4, 4.2))]; [I('DC036', q*1.6, -.6, PI/2) for q in (-1, 1)]; I('KT023', 13, 15); [I('KT021', x, 17) for x in (-12, -4, 4)]; I('VK010', 6.4, -2.2, -.7); extras([('DC065', -2.6, -3, 0), ('DC065', 2.8, -3.6, 0), ('DC064', -6.6, -1.4, 0)]); far()
@bc('BC14', 'Chuồng ngựa chiến', 1, 4, (2.6, -7.8, 1.7), (0, 0, 1.3), 34)
def chuongngua(s=0): grassland(); I('KT015', 0, 3); [I('DC046', x, y, r) for x, y, r in ((-4.6, .8, .3), (4.7, 1.6, 1), (5.2, .2, .2))]; I('DC048', -5.2, -2.2, .7); I('DC037', 3.0, .4); one(lambda A: (A.box((0, 0, .28), (1.8, .5, .5), wood('#6b4630', 'X'), b=.03), A.box((0, 0, .50), (1.6, .36, .06), g('water', '#5a8a94'), b=.01)), (-1.6, .5, 0), key='mang'); I('KT014', 10, 7, -.6); I('DC060', -8, 6); [one(lambda A: AR.rail(A, (-3, 0, 0), (3, 0, 0), 1.0), (x, -4.8, 0), key='rao') for x in (-8.5, 8.5)]; far()
@bc('BC15', 'Sân kho lương', 2, 2, (-3.6, -7.6, 1.8), (0, 0, 1.2), 34)
def kholuong(s=0): grassland(); paving(-8, 8, -8, 3, .7, '#a39478'); I('KT014', 0, 5); I('KT014', -8.6, 1.6, PI/2); [I('DC039', 2.4+.62*(i % 3)+.3*(i//3 % 2), .9+.1*(i//3), 0, 1, .32*(i//3)) for i in range(8)]; [I('DC038', -3+.7*i, 1.4) for i in range(3)]; I('DC038', -2.65, 1.4, .2, 1, .6); I('DC048', 4.8, -1.8, 1.1); [I('DC037', x, 2.2) for x in (.4, 1.1)]; I('DC060', 7.4, 5); far()
@bc('BC16', 'Phố nghề', 7, 3, (-1.0, -9.0, 1.7), (.4, 0, 1.6), 34)
def phonghe(s=0): grassland(); paving(-4.2, 4.2, -10, 16, .6); I('KT006', -6.6, -.6, PI/2); I('KT007', 6.4, .4, -PI/2); I('KT008', -6.2, 6.4, PI/2); I('KT002', 6.8, 7.4, -PI/2); I('KT001', -6.6, 12, PI/2); I('KT004', 7.6, 14, -PI/2); I('KT026', 0, 14); one(PR.dyetub, (-3.4, -2.6, 0), key='thung'); one(PR.dyetub, (-3.6, -1.7, 0), 1.2, key='thung'); one(lambda A: AR.stall(A, '#5a3a7a', '#b98a50', 3), (3.4, -4.2, 0), -PI/2, key='sap_d'); I('DC048', 2.8, 5, 2.7); I('DC062', 3.6, 10.6); far(y=70)
@bc('BC17', 'Sân học viện cờ tướng', 8, 2, (3.8, -8.6, 1.9), (0, 0, 1.5), 32)
def hocvien(s=0): grassland(); paving(-9, 9, -10, 2, .75, '#b0a487'); I('KT011', 0, 5.6); [(I('DC034', x, y, 0, .8), one(lambda A: PR.board(A, 1.6), (x, y, .60), key='banco'), I('DC035', x, y-.75), I('DC035', x, y+.75)) for x in (-3.4, 0, 3.4) for y in (-2.6,)]; I('DC052', -5.6, .8, .3); I('DC062', -7, -3); I('DC062', 7.4, .4); I('DC044', 4.8, -.4); far()
@bc('BC18', 'Quảng trường đài cờ', 5, 4, (-7.2, -12, 5.6), (0, 0, .4), 32)
def daico(s=0): grassland(); paving(-13, 13, -14, 13, .95, '#a59880'); I('KT027', 0, 0); [I('DC042', q*7.4, y) for q in (-1, 1) for y in (-5, 0, 5)]; [I('DC041', q*7.6, -7.6) for q in (-1, 1)]; I('KT003', 0, 15.6); I('KT002', -11, 14); I('KT002', 11, 14); I('KT018', -14, 4); I('KT018', 14, 4); far(y=70)
@bc('BC19', 'Đường hầm nhà ngục', 1, 2, (0, -5.2, 1.5), (0, 3, 1.3), 28, 'nguc')
def ngamnguc(s=0):
    A = Part('ham'); m = g('brick', '#6e6a64', w=.6, hh=.3); th = np.linspace(0, PI, 13); prof = [V(-2.2, 0, 0), V(-2.2, 0, 1.6)]+[V(-math.cos(a)*2.2, 0, 1.6+math.sin(a)*1.5) for a in th[1:-1]]+[V(2.2, 0, 1.6), V(2.2, 0, 0)]; A.sheet([[p+V(0, y, 0) for p in prof] for y in np.linspace(-8, 14, 23)], m, th=.2); [A.sheet([[p*V(.96, 1, .97)+V(0, y+q, 0) for p in prof] for q in (0, .35)], g('stone', '#7a756c'), th=.16) for y in range(-6, 14, 4)]; A.make(); paving(-2.2, 2.2, -8, 14, .5, '#6b675e'); B = Part('cua'); [[(B.box((q*2.12, y, 1.1), (.08, 1.6, 2.0), g('plain', '#0c0a09'), b=.01), [B.cyl(V(q*2.02, y-.7+.2*i, .1), V(q*2.02, y-.7+.2*i, 2.1), .028, g('metal', '#55524e')) for i in range(8)]) for q in (-1, 1)] for y in (0, 4, 8)]; [(B.cyl(V(q*2.0, y, 1.6), V(q*1.75, y, 1.9), .03, wood('#4a2c1c')), B.ball((q*1.73, y, 2.02), (.07, .07, .13), g('glow', '#ff9a30', e=14))) for q, y in ((-1, 2), (1, 6), (-1, 10), (1, -2))]; B.make(); [S.light('POINT', (q*1.5, y, 2.1), 60, '#ff9a4a', .1) for q, y in ((-1, 2), (1, 6), (-1, 10), (1, -2))]; I('DC037', 1.5, 1.8); I('DC046', -1.4, 6, 0, .7)
@bc('BC20', 'Rừng trúc', 9, 4, (0, -7.6, 1.6), (0, 0, 1.6), 34, 'suong')
def rungtruc(s=0): grassland(); rng = np.random.default_rng(3); [I('DC063', x, y, rng.uniform(0, 6)) for x, y in [(q*rng.uniform(2.4, 9), rng.uniform(-3, 14)) for q in (-1, 1) for _ in range(17)]+[(rng.uniform(-6, 6), rng.uniform(14, 20)) for _ in range(9)]]; paving(-.9, .9, -9, 14, .7, '#8f8a74', gap=.8); [I('DC065', rng.uniform(1.2, 3)*q, y) for q in (-1, 1) for y in (-4, -2, 1, 4)]; [I('DC064', q*2.6, y) for q, y in ((-1, .6), (1, 5))]; I('DC044', 1.6, -.4)
@bc('BC21', 'Đường núi ngoài thành', 9, 7, (-2.4, -9, 1.6), (0, 0, 1.6), 30, 'hoang_hon')
def duongnui(s=0): grassland(); paving(-1.5, 1.5, -10, 12, .8, '#9c8a68', gap=.86); far(y=26); rng = np.random.default_rng(8); [I('DC064', q*rng.uniform(2.4, 5), y, rng.uniform(0, 6), rng.uniform(.8, 2.2)) for q in (-1, 1) for y in np.arange(-5, 13, 2.6)]; [I('DC060', x, y) for x, y in ((-5.4, 1), (5.8, 3.4), (-6.8, 8), (4.2, 10))]; [I('DC065', q*2, y) for q in (-1, 1) for y in (-5, -2, 2, 6)]; I('KT018', 7, 9, 0, .9)
@bc('BC22', 'Ngõ cụt', 4, 3, (0, -6.4, 1.6), (0, 1, 1.4), 34)
def ngocut(s=0): paving(-2.4, 2.4, -9, 4.4, .55); [one(lambda A: A.box((0, 0, 1.6), (.4, 13, 3.2), g('brick', '#a08a68', w=.5, hh=.2), b=.03), (q*2.5, -2.4, 0), key='tuongngo') for q in (-1, 1)]; one(lambda A: (A.box((0, 0, 1.7), (5.4, .4, 3.4), g('brick', '#a08a68', w=.5, hh=.2), b=.03), AR.sign(A, (0, -.26, 2.35), 1.4, .42)), (0, 4.3, 0), key='tuongcuoi'); [I('KT001', q*5.2, y, -q*PI/2) for q in (-1, 1) for y in (-6, -1, 4)]; I('KT002', 0, 8.6); I('DC037', 1.7, 3.4); I('DC038', -1.7, 3.4, .2); I('DC038', -1.75, 3.45, .5, .8, .6); I('DC058', 1.6, 1.2, 1, .8); one(lambda A: AR.lantern(A, (0, 0, 0)), (-2.1, 0, 2.9), key='denn')
@bc('BC23', 'Đình bên hồ sen', 8, 4, (-6.4, -7.4, 2.0), (0, 1.0, 1.4), 36, 'binh_minh')
def hosen(s=0):
    river(4.5, 12, 60); banks(4.5, 12); inst('KT018', (0, 1.4, .1), 0, 1.15); inst('KT025', (0, -2.4, .0), 0, 1); lf = g('leaf', '#5f8f3f'); rng = np.random.default_rng(5); A = Part('sen')
    for i in range(46): x, y = rng.uniform(-11, 11), rng.uniform(-.6, 9.5); r = rng.uniform(.25, .5); (abs(x) > 2.6 or y > 4.4) and (A.lathe([(.01, .0), (r*.6, .01), (r, .04)], lf, c=(x, y, -.72), seg=16, cap=(1, 0)), i % 4 == 0 and PR.flower(A, V(x+.2, y, -.45), V(0, -.2, 1), .13, g('cloth', '#e8a0b0')))
    A.make(); I('DC061', -7, -2.6); I('DC062', 6.4, -2.8); [I('DC061', x, 12.6) for x in (-10, 0, 9)]; far(y=66); [I('DC065', x, -2.4) for x in (-4, -3, 3.4, 5)]
@bc('BC24', 'Bàn cờ dưới bầu trời kỳ thủ', 5, 5.5, (-6, -15, 3.2), (0, 0, 2.2), 28)
def kythu(s=0):
    one(lambda A: AR.bigboard(A, 1.6), (0, 0, 0), key='banlon'); A = Part('ban'); A.box((0, 0, -.45), (90, 60, .8), wood('#6b3f26', 'X'), b=.1); A.make(); rng = np.random.default_rng(2)
    def quan(A, c): A.lathe([(.01, 0), (.56, 0), (.62, .05), (.64, .16), (.62, .27), (.55, .32), (.50, .30), (.01, .30)], wood('#c79a5c'), seg=36); A.torus((0, 0, .305), .43, .022, g('plain', c), seg=36); from .body import swirl; swirl(A, V(0, 0, .31), .24, g('plain', c), R=eul(-PI/2, 0, 0), r=.022)
    for c, L in (('#a8241c', [(0, 0), (1, 0), (2, 0), (6, 0), (8, 0), (1, 2), (0, 3), (2, 3), (4, 3), (8, 3)]), ('#1f2326', [(0, 9), (2, 9), (3, 9), (5, 9), (7, 9), (7, 7), (2, 6), (4, 6), (6, 6)])): [one(lambda A, c=c: quan(A, c), ((i-4)*1.6, (j-4.5)*1.6, .42), key='quan'+c) for i, j in L]
@bc('BC25', 'Phòng ngủ khách điếm', 6, 4, (-.6, -4.8, 1.6), (0, .8, .9), 28, 'dem')
def phongngu(s=0): room(6.4, 5.4, 3.2, '#b08a60'); one(lambda A: (A.box((0, 0, .28), (2.3, 1.4, .30), wood('#6b3a24', 'X'), b=.03), A.box((0, 0, .47), (2.2, 1.3, .16), g('cloth', '#c8b48c'), b=.06), A.ball((-.8, 0, .62), (.24, .40, .10), g('cloth', '#8a4a4a'), e=2.8), A.box((.35, 0, .57), (1.4, 1.34, .14), g('cloth', '#3f5a7a'), b=.06), [A.cyl(V(x, y, 0), V(x, y, 2.2), .05, wood(AR.RED)) for x in (-1.12, 1.12) for y in (-.67, .67)], A.box((0, 0, 2.2), (2.4, 1.5, .08), wood(AR.RED, 'X'), b=.02)), (1.2, 1.7, 0), key='giuong'); I('DC034', -1.7, 1.7, 0, .8); I('DC035', -1.7, .9); one(lambda A: AR.lantern(A, (0, 0, 0), .14, e=7), (-1.7, 1.6, 2.4), key='denng'); I('DC051', -2.6, 0, 1.2, .8); S.light('POINT', (-1.7, 1.3, 1.9), 60, '#ffb060', .15); S.light('AREA', (1.5, -2, 2.8), 190, '#9fb8ff', 2.0, (.2, 1.0, .6))
@bc('BC26', 'Bếp tửu quán', 6, 3, (0, -4.8, 1.6), (0, .8, 1.1), 28, 'trong_nha')
def bep(s=0): room(7, 5.4, 3.3, '#a88860', '#6a5a4a'); inst('DC054', (-1.7, 1.6, 0), 0, 1.15); one(lambda A: AR.table(A, (0, 0, 0), 2.4, .8, .85, '#7a4a2c'), (1.5, 1.3, 0), key='banbep'); one(lambda A: PR.steamer(A, 4, 6), (.9, 1.3, .88), key='xung4'); one(lambda A: PR.steamer(A, 2, 6), (1.5, 1.35, .88), key='xung2'); one(lambda A: AR.basket(A, (0, 0, 0), '#7a9a34', .2), (2.2, 1.3, .88), key='rau'); I('DC039', 2.9, .2, .5); I('DC058', -3.0, .4); I('DC037', 3.0, 2.0, 0, .9); [one(lambda A: AR.lantern(A, (0, 0, 0), .15, e=4), (x, 1, 3.0), key='denb') for x in (-1.6, 1.6)]; S.light('AREA', (0, -1.6, 3.0), 90, '#ffcf90', 2.4, (0, 1.2, .8)); S.light('POINT', (-1.7, .9, .4), 30, '#ff7a2a', .1)
def load(code, m=None):
    AR.reset(); d = SETS[code]; mood(m or d['mood']); d['fn'](); return d
def city(seed=4):
    """toàn thành phố 9×10 giao điểm"""
    AR.reset(); mood('ngay'); rng = np.random.default_rng(seed); X = 4.5*O; A = Part('dat'); A.sheet([[V(x, y, -.05) for x in np.linspace(-260, 260, 9)] for y in np.linspace(-260, 320, 9)], g('grass', '#6f8246'), th=.02); A.make(); R = Part('duong'); m = g('stone', '#c0ac88', scale=.5)
    for r in range(1, 11): y = tp(1, r)[1]; R.box((0, y, .02), (8*O+7, 6.5, .06), m, b=.01)
    for c in range(1, 10):
        x = tp(c, 1)[0]; [R.box((x, (tp(c, a)[1]+tp(c, b)[1])/2, .025), (6.5, 4*O+6, .06), m, b=.01) for a, b in ((1, 5), (6, 10))]
    for r0 in (1, 8):
        for a, b in (((4, r0), (6, r0+2)), ((6, r0), (4, r0+2))): p, q = V(*tp(*a), .05), V(*tp(*b), .05); R.box((p+q)/2, (np.linalg.norm(q-p), 5, .06), m, R=eul(0, 0, math.atan2((q-p)[1], (q-p)[0])), b=.01)
    R.make(); W = Part('song'); W.sheet([[V(x, y, .10) for x in np.linspace(-260, 260, 30)] for y in np.linspace(-O/2+4.5, O/2-4.5, 6)], g('water', '#2f7482'), th=.03); W.make(); [inst('KT024', (tp(c, 5)[0], 0, .0), PI/2, (1.5, 2.0, 1.6)) for c in (1, 3, 5, 7, 9)]; kinds = ['KT001', 'KT002', 'KT003', 'KT004', 'KT005', 'KT006', 'KT007', 'KT008', 'KT001', 'KT002']
    for c in range(1, 9):
        for r in [1, 2, 3, 4, 6, 7, 8, 9]:
            x0, y0 = tp(c, r); red = r < 5
            if c in (4, 5) and r in (1, 2, 8, 9): continue
            for i, (dx, dy, rz) in enumerate(((7.4, 6.8, 0), (17, 6.8, 0), (7.4, 17.2, PI), (17, 17.2, PI))): inst(kinds[rng.integers(len(kinds))], (x0+dx+rng.normal(0, .4), y0+dy, 0), rz, 1.12)
            inst(['DC060', 'DC061', 'DC062'][rng.integers(3)], (x0+12, y0+12, 0), rng.uniform(0, 6), 1.3)
    x, y = tp(5, 1); inst('KT012', (x, y-3, 0), PI, 1.25); inst('KT013', (x, tp(5, 10)[1]+3, 0), 0, 1.25); [inst(k, (tp(5, r)[0]+q*O*.5, tp(5, r)[1]+O*.5, 0), 0, 1.1) for k, r, q in (('KT009', 1, -1), ('KT010', 1, 1), ('KT011', 2, -1), ('KT018', 2, 1), ('KT009', 8, -1), ('KT018', 8, 1), ('KT010', 9, -1), ('KT011', 9, 1))]
    w = 8*O+26; ys = (tp(1, 1)[1]-17, tp(1, 10)[1]+17)
    for sg, y in ((0, ys[0]), (1, ys[1])):
        if sg: one(black_gate, (0, y, 0), PI, 1.3, key='congden')
        else: inst('KT022', (0, y, 0), 0, 1.3)
        [inst('KT021', (q*(11+10*i), y, 0), 0, 1.27) for q in (-1, 1) for i in range(int(w/2/10))]
    [[inst('KT021', (q*w/2, y, 0), PI/2, 1.27) for y in np.arange(ys[0], ys[1]+5, 10.1) if abs(y) > 9] for q in (-1, 1)]; [inst('KT023', (q*w/2, y, 0), 0, 1.5) for q in (-1, 1) for y in (ys[0], ys[1], -10, 10)]; [one(lambda A, i=i: AR.mountain(A, i+1), (x, 210+20*(i % 2), -2), 0, 3.2, key=f'nui{i}') for i, x in enumerate((-190, -60, 80, 210))]
