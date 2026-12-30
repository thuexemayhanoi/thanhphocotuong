"""Ảnh kiểm nhân vật: chính diện, 3/4, nghiêng, sau lưng và một dáng diễn. python scripts/qa_nhanvat.py --ds NV01,NV02 --ra out --manh 0/1"""
import sys, os, math, time, argparse, json, traceback
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import numpy as np
from kq import stage as S
from kq import cast
from kq.beast import make as Char, ALL
from kq.acts import REST, SHOW
p = argparse.ArgumentParser(); p.add_argument('--ds', default=''); p.add_argument('--ra', default='out'); p.add_argument('--manh', default='0/1'); p.add_argument('--w', type=int, default=400); p.add_argument('--h', type=int, default=510); p.add_argument('--spp', type=int, default=16); p.add_argument('--glb', type=int, default=0); p.add_argument('--goc', default='truoc,nghieng34,ben,sau,dien'); a = p.parse_args()
i, n = map(int, a.manh.split('/')); L = [x for x in a.ds.split(',') if x] or sorted(ALL); L = L[i::n]; os.makedirs(a.ra, exist_ok=True); log = []
for code in L:
    try:
        t = time.time(); s = S.new(); S.studio(); S.cam(75); c = Char(code); nv = sum(len(o.data.vertices) for o in c.objs); hi = c.kw.get('cao', 1.0)
        SH = SHOW.get(code, ({}, {})); base = dict(REST) if c.human else {}
        V = [('truoc', 0, base, {}), ('nghieng34', -.75, base, {}), ('ben', -math.pi/2, base, {}), ('sau', math.pi, base, {}), ('dien', .0, SH[0] or base, SH[1])]
        for nm, y, po, f in V:
            if nm not in a.goc: continue
            po = dict(po); po['yaw'] = y + po.get('yaw', 0); c.rig.reset()
            for _ in range(20): c.pose(po, sim=True)
            c.face(f); d = 5.25 * hi * (1.45 if code in ('NV48', 'NV49', 'NV50') else 1); S.look((0, -d, 1.10 * hi), (0, 0, .84 * hi)); S.shot(os.path.abspath(f'{a.ra}/{code}_{nm}.png'), a.w, a.h, a.spp)
        if a.glb:
            import bpy
            from mathutils import Matrix
            for pb in c.arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
            c.arm.rotation_euler = (0, 0, 0); c.face({}); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in c.objs + [c.arm]]
            bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'{a.ra}/{code}.glb'), use_selection=True, export_morph=True, export_skins=True, export_animations=False, export_attributes=False, export_morph_normal=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6)
        log.append(dict(ma=code, dinh=nv, xuong=len(c.rig.order), morph=len(c.keys), giay=round(time.time() - t, 1)))
    except Exception as e: log.append(dict(ma=code, loi=traceback.format_exc()[-900:]))
    print(log[-1], flush=True); json.dump(log, open(f'{a.ra}/log_{i}.json', 'w'), ensure_ascii=False)
