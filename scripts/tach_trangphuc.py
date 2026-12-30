"""Tách bộ trang phục khỏi 46 nhân vật người thành lưới riêng (giữ da xương) để kiểm và mặc lại. python scripts/tach_trangphuc.py --ra out [--glb 1]
Bỏ đầu, mắt, tóc, râu, tay, đồ cầm; trong lưới thân bỏ mọi mặt có vật liệu da."""
import sys, os, argparse, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import bpy, bmesh
from kq import stage as S, cast
from kq.beast import make
from kq.acts import REST
p = argparse.ArgumentParser(); p.add_argument('--ra', default='out'); p.add_argument('--glb', type=int, default=0); p.add_argument('--ds', default=''); a = p.parse_args(); os.makedirs(a.ra, exist_ok=True)
BO = ('dau', 'rang_luoi', 'mat', 'mi_', 'may_', 'tai', 'toc', 'rau', 'ria', 'tay', 'cam_', 'banh', 'seo', 'buoc'); log = []
for i in range(1, 47):
    k = f'NV{i:02d}'
    if a.ds and k not in a.ds.split(','): continue
    S.new(); S.studio(); S.cam(75); c = make(k); hi = c.kw.get('cao', 1.0); giu = []
    for o in list(c.objs):
        n = o.name.split('_', 1)[1]
        if n.startswith(BO): bpy.data.objects.remove(o); c.objs.remove(o); continue
        da = [j for j, m in enumerate(o.data.materials) if m.name.startswith('skin')]
        if da and not o.data.shape_keys:
            b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in da], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(o.data); b.free()
        giu.append(n)
    c.fobj = [o for o in c.fobj if o in c.objs] if hasattr(c, 'fobj') else []
    c.rig.reset(); [c.pose({**REST, 'yaw': -.5}) for _ in range(12)]; S.look((0, -4.4*hi, 1.0*hi), (0, 0, .72*hi)); S.shot(os.path.abspath(f'{a.ra}/TR{i:03d}.png'), 200, 240, 8)
    q = dict(ma=f'TR{i:03d}', tu=k, dinh=sum(len(o.data.vertices) for o in c.objs), manh=giu, vat_lieu=len({m.name for o in c.objs for m in o.data.materials if not m.name.startswith('skin')})); log.append(q)
    if a.glb: bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in c.objs+[c.arm]]; bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'{a.ra}/TR{i:03d}.glb'), use_selection=True, export_skins=True, export_animations=False, export_attributes=False)
json.dump(log, open(f'{a.ra}/trangphuc.json', 'w'), ensure_ascii=False, indent=1); print(len(log))
