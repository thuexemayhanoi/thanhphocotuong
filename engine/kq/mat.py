"""Vật liệu PBR thủ tục. Toạ độ lấy từ thuộc tính `rest` nên hoa văn không trôi khi nhân vật cử động."""
import bpy

_cache = {}

def srgb(h, a=1.0):
    if isinstance(h, (tuple, list)):
        return tuple(h[:3]) + (a,)
    h = h.lstrip('#')
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v) + (a,)

def reset():
    _cache.clear()

class NT:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.b = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED')
    def n(s, typ, **kw):
        x = s.t.nodes.new(typ)
        for k, v in kw.items():
            if k.startswith('i_'):
                x.inputs[k[2:].replace('_', ' ')].default_value = v
            else:
                setattr(x, k, v)
        return x
    def l(s, a, b):
        s.t.links.new(a, b)
    def rest(s):
        return s.n('ShaderNodeAttribute', attribute_name='rest').outputs['Vector']
    def noise(s, vec, scale, detail=3, rough=.55, stretch=None):
        if stretch:
            mp = s.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
            s.l(vec, mp.inputs['Vector']); vec = mp.outputs[0]
        x = s.n('ShaderNodeTexNoise', i_Scale=scale, i_Detail=detail, i_Roughness=rough)
        s.l(vec, x.inputs['Vector'])
        return x.outputs[0]
    def ramp(s, fac, stops):
        r = s.n('ShaderNodeValToRGB'); s.l(fac, r.inputs[0])
        e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops):
            el.position = p; el.color = c
        return r.outputs[0]
    def mix(s, fac, a, b, mode='MIX'):
        x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        I = [i for i in x.inputs if i.enabled]
        for sock, v in zip(I, (fac, a, b)):
            if hasattr(v, 'links') or isinstance(v, bpy.types.NodeSocket): s.l(v, sock)
            else: sock.default_value = v
        return next(o for o in x.outputs if o.enabled)
    def bump(s, h, strength=.3, dist=.004, prev=None):
        x = s.n('ShaderNodeBump', i_Strength=strength, i_Distance=dist)
        s.l(h, x.inputs['Height'])
        if prev: s.l(prev, x.inputs['Normal'])
        return x.outputs[0]
    def set(s, **kw):
        for k, v in kw.items():
            k = k.replace('_', ' ')
            if isinstance(v, bpy.types.NodeSocket): s.l(v, s.b.inputs[k])
            else: s.b.inputs[k].default_value = v

def _dim(c, f):
    return (c[0] * f, c[1] * f, c[2] * f, 1)

NHUOM = None  # 'do' | 'den': nhuộm lại cả bộ quần áo khi dựng nhân vật

def _nhuom(kind, color):
    import colorsys
    if kind not in ('cloth', 'leather', 'silk') or not str(color).startswith('#'): return color
    r, g, b = (int(color[i:i+2], 16)/255 for i in (1, 3, 5)); h, l, q = colorsys.rgb_to_hls(r, g, b)
    if l > .52: return color  # vải sáng (viền, lót) giữ nguyên
    x = colorsys.hls_to_rgb(.008, .20+l*.55, .66) if NHUOM == 'do' else colorsys.hls_to_rgb(.05, .06+l*.35, .10)
    return '#' + ''.join(f'{round(v*255):02x}' for v in x)

def get(kind, color='#888888', **kw):
    if NHUOM: color = _nhuom(kind, color)
    key = (kind, str(color), tuple(sorted(kw.items())))
    if key in _cache:
        return _cache[key]
    c = srgb(color)
    s = NT(f"{kind}_{str(color).lstrip('#')}")
    s.m.diffuse_color = c
    R = s.rest()
    if kind == 'skin':
        c = (c[0], c[1] * .95, c[2] * .82, 1)
        att = s.n('ShaderNodeAttribute', attribute_name='tint').outputs['Color']
        base = s.mix(1.0, c, att, 'MULTIPLY')
        n = s.noise(R, 9, 2)
        base = s.mix(.10, base, s.ramp(n, [(.35, _dim(c, .82)), (.65, _dim(c, 1.1))]))
        s.set(Base_Color=base, Roughness=.46, Subsurface_Weight=.22, Subsurface_Radius=(.9, .35, .18), Subsurface_Scale=.035,
              Specular_IOR_Level=.38, Coat_Weight=.06, Coat_Roughness=.35)
    elif kind == 'cloth':
        sc = kw.get('weave', 420)
        w1 = s.n('ShaderNodeTexWave', i_Scale=sc / 6.28, wave_type='BANDS', bands_direction='Z', i_Distortion=.6)
        w2 = s.n('ShaderNodeTexWave', i_Scale=sc / 6.28, wave_type='BANDS', bands_direction='X', i_Distortion=.6)
        s.l(R, w1.inputs['Vector']); s.l(R, w2.inputs['Vector'])
        wv = s.mix(.5, w1.outputs[0], w2.outputs[0])
        big = s.noise(R, 7, 4)
        fine = s.noise(R, 90, 2)
        base = s.ramp(big, [(.28, _dim(c, .66)), (.55, c), (.8, _dim(c, 1.22))])
        base = s.mix(.28, base, wv, 'SOFT_LIGHT')
        nb = s.bump(wv, .32, .003); nb = s.bump(fine, .25, .003, nb); nb = s.bump(big, .35, .02, nb)
        s.set(Base_Color=base, Roughness=.86, Normal=nb, Sheen_Weight=.35, Sheen_Roughness=.45, Specular_IOR_Level=.25)
    elif kind == 'silk':
        big = s.noise(R, 5, 3); fine = s.noise(R, 120, 1)
        base = s.ramp(big, [(.3, _dim(c, .72)), (.7, _dim(c, 1.2))])
        s.set(Base_Color=base, Roughness=.44, Normal=s.bump(fine, .12, .002), Sheen_Weight=.3, Specular_IOR_Level=.5)
    elif kind == 'leather':
        big = s.noise(R, 11, 5, .65); cell = s.n('ShaderNodeTexVoronoi', i_Scale=95.0); s.l(R, cell.inputs['Vector'])
        geo = s.n('ShaderNodeNewGeometry').outputs['Pointiness']
        base = s.ramp(big, [(.3, _dim(c, .55)), (.55, c), (.78, _dim(c, 1.55))])
        edge = s.ramp(geo, [(.505, (0, 0, 0, 1)), (.56, (1, 1, 1, 1))])
        base = s.mix(edge, base, _dim(c, 2.6))
        s.set(Base_Color=base, Roughness=s.ramp(big, [(.3, (.62,) * 3 + (1,)), (.8, (.42,) * 3 + (1,))]),
              Normal=s.bump(big, .3, .012, s.bump(cell.outputs[0], .22, .003)), Specular_IOR_Level=.42)
    elif kind == 'metal':
        big = s.noise(R, 14, 5, .65); sc = s.noise(R, 160, 2, .6, (1, 1, .15))
        geo = s.n('ShaderNodeNewGeometry').outputs['Pointiness']
        cav = s.ramp(geo, [(.44, (0, 0, 0, 1)), (.52, (1, 1, 1, 1))])
        base = s.ramp(big, [(.3, _dim(c, .45)), (.55, c), (.8, _dim(c, 1.25))])
        base = s.mix(cav, _dim(c, .22), base)
        s.set(Base_Color=base, Metallic=.88, Roughness=s.ramp(big, [(.3, (.55,) * 3 + (1,)), (.75, (.28,) * 3 + (1,))]),
              Normal=s.bump(big, .22, .01, s.bump(sc, .08, .002)))
    elif kind == 'hair':
        a = s.n('ShaderNodeAttribute', attribute_name='strand').outputs['Vector']
        st = s.noise(a, 1, 3, .6, (26, 1.1, 1))
        base = s.ramp(st, [(.32, _dim(c, .45)), (.55, c), (.78, _dim(c, 2.1))])
        s.set(Base_Color=base, Roughness=.42, Normal=s.bump(st, .7, .012), Specular_IOR_Level=.5, Sheen_Weight=.15)
    elif kind == 'wood':
        ax = kw.get('axis', 'Z'); st = {'Z': (26, 26, 1.6), 'X': (1.6, 26, 26), 'Y': (26, 1.6, 26)}[ax]
        g = s.noise(R, 1, 5, .62, st); big = s.noise(R, 3, 2)
        base = s.ramp(g, [(.3, _dim(c, .42)), (.52, c), (.72, _dim(c, 1.5))])
        base = s.mix(.35, base, s.ramp(big, [(.3, _dim(c, .55)), (.7, _dim(c, 1.3))]))
        s.set(Base_Color=base, Roughness=.66, Normal=s.bump(g, .5, .008), Specular_IOR_Level=.3)
    elif kind == 'stone':
        sc = kw.get('scale', 1.0)
        b = s.noise(R, 2.2 * sc, 6, .62); f = s.noise(R, 26 * sc, 4, .7)
        rnd = s.n('ShaderNodeObjectInfo').outputs['Random']
        isl = s.n('ShaderNodeNewGeometry').outputs['Random Per Island']
        base = s.ramp(b, [(.3, _dim(c, .62)), (.5, c), (.72, _dim(c, 1.28))])
        base = s.mix(.5, base, s.ramp(isl, [(0, _dim(c, .62)), (.5, c), (1, (c[0] * 1.35, c[1] * 1.25, c[2] * 1.1, 1))]))
        base = s.mix(.3, base, s.ramp(f, [(.35, _dim(c, .5)), (.65, _dim(c, 1.3))]))
        s.set(Base_Color=base, Roughness=.84, Normal=s.bump(f, .35, .012 / sc, s.bump(b, .4, .05 / sc)), Specular_IOR_Level=.3)
    elif kind == 'brick':
        sx, sz = kw.get('w', .62), kw.get('hh', .28); sp = s.n('ShaderNodeSeparateXYZ'); s.l(R, sp.inputs[0]); ad = s.n('ShaderNodeMath', operation='ADD'); s.l(sp.outputs[0], ad.inputs[0]); s.l(sp.outputs[1], ad.inputs[1]); cb = s.n('ShaderNodeCombineXYZ'); s.l(ad.outputs[0], cb.inputs[0]); s.l(sp.outputs[2], cb.inputs[1])
        br = s.n('ShaderNodeTexBrick', i_Scale=1.0, offset=.5); br.inputs['Brick Width'].default_value = sx; br.inputs['Row Height'].default_value = sz; br.inputs['Mortar Size'].default_value = .012; br.inputs['Mortar Smooth'].default_value = .25; br.inputs['Color1'].default_value = _dim(c, .74); br.inputs['Color2'].default_value = _dim(c, 1.22); br.inputs['Mortar'].default_value = _dim(c, .42); s.l(cb.outputs[0], br.inputs['Vector'])
        b = s.noise(R, .8, 6, .65); f = s.noise(R, 14, 4, .7); base = s.mix(.55, br.outputs[0], s.ramp(b, [(.3, _dim(c, .55)), (.5, c), (.72, _dim(c, 1.3))])); base = s.mix(.25, base, s.ramp(f, [(.3, _dim(c, .5)), (.7, _dim(c, 1.35))]))
        s.set(Base_Color=base, Roughness=.86, Normal=s.bump(f, .3, .02, s.bump(br.outputs[1], -.8, .03)), Specular_IOR_Level=.3)
    elif kind == 'grass':
        n = s.noise(R, .35, 5, .6); f = s.noise(R, 30, 3, .7); base = s.mix(.35, s.ramp(n, [(.3, _dim(c, .6)), (.5, c), (.7, (c[0]*1.7, c[1]*1.25, c[2], 1))]), s.ramp(f, [(.3, _dim(c, .5)), (.7, _dim(c, 1.5))]))
        s.set(Base_Color=base, Roughness=.9, Normal=s.bump(f, .8, .05))
    elif kind == 'plaster':
        b = s.noise(R, 1.6, 6, .65); f = s.noise(R, 40, 3)
        base = s.ramp(b, [(.32, _dim(c, .68)), (.52, c), (.75, _dim(c, 1.1))])
        s.set(Base_Color=base, Roughness=.9, Normal=s.bump(f, .2, .006, s.bump(b, .25, .03)))
    elif kind == 'food':
        n = s.noise(R, 30, 3)
        s.set(Base_Color=s.ramp(n, [(.3, _dim(c, .85)), (.7, c)]), Roughness=.5, Subsurface_Weight=.25, Subsurface_Radius=(1, .8, .5),
              Subsurface_Scale=.02, Normal=s.bump(n, .12, .004))
    elif kind == 'fur':
        a = s.noise(R, 1, 4, .7, (130, 130, 30)); b = s.noise(R, 5, 3)
        base = s.ramp(a, [(.3, _dim(c, .84)), (.55, c), (.8, _dim(c, 1.10))])
        s.set(Base_Color=base, Roughness=.78, Normal=s.bump(a, .4, .005, s.bump(b, .15, .02)), Sheen_Weight=.4, Subsurface_Weight=.08, Subsurface_Scale=.02)
    elif kind == 'leaf':
        n = s.noise(R, 4, 2); rnd = s.n('ShaderNodeNewGeometry').outputs['Random Per Island']
        base = s.mix(.6, s.ramp(n, [(.3, _dim(c, .6)), (.7, _dim(c, 1.3))]), s.ramp(rnd, [(0, _dim(c, .55)), (1, (c[0] * 1.9, c[1] * 1.5, c[2], 1))]))
        s.set(Base_Color=base, Roughness=.55, Subsurface_Weight=.2, Subsurface_Scale=.03)
    elif kind == 'water':
        n = s.noise(R, 3.2, 4, .55, (1, 2.4, 1))
        s.set(Base_Color=c, Roughness=.08, Normal=s.bump(n, .35, .05), Specular_IOR_Level=.7, Metallic=.15)
    elif kind == 'gloss':
        s.set(Base_Color=c, Roughness=kw.get('r', .18), Coat_Weight=.6, Coat_Roughness=.06)
    elif kind == 'glow':
        s.set(Base_Color=c, Emission_Color=c, Emission_Strength=kw.get('e', 5.0))
    elif kind == 'glass':
        s.set(Base_Color=c, Roughness=.04, Transmission_Weight=.92, IOR=1.2, Alpha=1.0)
    elif kind == 'puff':  # khói mềm: đặc ở giữa, tan dần ra mép
        s.set(Base_Color=c, Roughness=1.0, Alpha=kw.get('a', .5), Emission_Color=c, Emission_Strength=.22); t = s.m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); w = t.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; q = t.nodes.new('ShaderNodeMath'); q.operation = 'SUBTRACT'; q.inputs[0].default_value = 1.; t.links.new(w.outputs['Facing'], q.inputs[1]); r = t.nodes.new('ShaderNodeMath'); r.operation = 'POWER'; r.inputs[1].default_value = 1.5; t.links.new(q.outputs[0], r.inputs[0]); m = t.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = kw.get('a', .5); t.links.new(r.outputs[0], m.inputs[0]); t.links.new(m.outputs[0], b.inputs['Alpha'])
    elif kind == 'sheer':
        s.set(Base_Color=c, Roughness=.6, Alpha=kw.get('a', .42), Sheen_Weight=.5)
    else:
        s.set(Base_Color=c, Roughness=kw.get('r', .6))
    _cache[key] = s.m
    return s.m
