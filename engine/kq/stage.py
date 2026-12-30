"""Dựng ánh sáng, máy quay, render Cycles CPU."""
import bpy, math
import numpy as np
from mathutils import Vector
from . import mat as M

def new():
    bpy.ops.wm.read_factory_settings(use_empty=True); M.reset(); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = 24; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 14; c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_fast_gi = True; c.ao_bounces_render = 1; c.denoising_quality = 'FAST'; c.denoising_prefilter = 'FAST'; c.debug_bvh_type = 'DYNAMIC_BVH'
    s.render.use_persistent_data = True; s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = 'AgX - High Contrast'
    except TypeError: pass
    s.render.fps = 30; s.render.image_settings.file_format = 'PNG'; return s
def world(col, e=.5, top=None):
    s = bpy.context.scene; w = s.world or bpy.data.worlds.new('troi'); s.world = w; t = w.node_tree
    if t is None: w.use_nodes = True; t = w.node_tree
    b = next(n for n in t.nodes if n.type == 'BACKGROUND'); b.inputs[1].default_value = e
    if top is None: b.inputs[0].default_value = M.srgb(col); return w
    g = t.nodes.new('ShaderNodeTexCoord'); x = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB'); t.links.new(g.outputs['Generated'], x.inputs[0]); t.links.new(x.outputs[2], r.inputs[0]); r.color_ramp.elements[0].position = .0; r.color_ramp.elements[0].color = M.srgb(col); r.color_ramp.elements[1].position = .55; r.color_ramp.elements[1].color = M.srgb(top); t.links.new(r.outputs[0], b.inputs[0]); return w
def light(kind, loc, e, col='#ffffff', size=1., tgt=(0, 0, 1), spot=1.):
    l = bpy.data.lights.new(kind, kind); l.energy = e; l.color = M.srgb(col)[:3]
    if kind == 'AREA': l.size = size
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    if kind == 'SPOT': l.spot_size = spot; l.spot_blend = .6
    o = bpy.data.objects.new(kind, l); o.location = loc; bpy.context.scene.collection.objects.link(o); o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def cam(lens=60, fstop=0):
    s = bpy.context.scene
    if s.camera is None: c = bpy.data.objects.new('may', bpy.data.cameras.new('may')); s.collection.objects.link(c); s.camera = c
    s.camera.data.lens = lens; s.camera.data.dof.use_dof = fstop > 0
    if fstop: s.camera.data.dof.aperture_fstop = fstop
    return s.camera
def look(loc, tgt, roll=0., lens=None):
    c = bpy.context.scene.camera; c.location = tuple(map(float, loc)); q = (Vector(tuple(map(float, tgt))) - c.location).to_track_quat('-Z', 'Y'); c.rotation_euler = q.to_euler(); c.rotation_euler.rotate_axis('Z', roll)
    if lens: c.data.lens = lens
    c.data.dof.focus_distance = (Vector(tuple(map(float, tgt))) - c.location).length
def studio(floor='#e9dfd0'):
    """phông nền kem như bảng concept"""
    from .geo import Part, V
    world('#f3ead9', .62); A = Part('nen'); m = M.get('plain', floor, r=.8); y = [(-8, 0), (2.2, 0), (3.0, .15), (3.5, .7), (3.7, 1.6), (3.7, 9)]; A.sheet([[V(x, a, b - .006) for x in (-9, -3, 3, 9)] for a, b in y], m, th=.01); A.make(2)
    light('AREA', (-2.2, -3.2, 3.4), 210, '#ffe9cb', 1.3); light('AREA', (3.0, -2.0, 1.6), 55, '#d5e4ff', 2.4); light('AREA', (1.8, 2.6, 3.0), 190, '#ffd9a8', 1.0); light('AREA', (-2.4, 2.2, 2.2), 70, '#cfe0ff', 1.2)
def shot(fp, w=480, h=640, spp=24):
    s = bpy.context.scene; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.cycles.samples = spp; s.render.filepath = fp; bpy.ops.render.render(write_still=True)
