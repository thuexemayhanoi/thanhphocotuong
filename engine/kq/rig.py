"""Xương và bộ giải tư thế. Điều khiển chuẩn hoá theo chiều dài chi nên một chuyển động dùng được cho mọi dáng người."""
import bpy, math
import numpy as np
from mathutils import Matrix
from .geo import V, norm, frame, eul, rot, smooth

def joints(H=1.0, leg=.93, sh=.19, hipw=.10, arm=1.0, tor=.93, headc=.275, sink=.035):
    """toạ độ khớp tư thế nghỉ (tay xuôi 45°), mặt nhìn −Y"""
    hz = .60 * leg; k = tor; J = {'hips': V(0, .0, hz), 'spine': V(0, 0, hz + .10 * k), 'chest': V(0, .0, hz + .24 * k), 'neck': V(0, .005, hz + .47 * k), 'head': V(0, .0, hz + .52 * k)}
    J['headc'] = J['head'] + V(0, 0, headc - sink); d = V(.707, 0, -.707)
    for s, n in ((1, 'L'), (-1, 'R')):
        m = V(s, 1, 1); a = V(sh, 0, hz + .425 * k); J['arm.' + n] = a * m; J['fore.' + n] = (a + d * .165 * arm) * m; J['hand.' + n] = (a + d * .325 * arm) * m; J['tip.' + n] = (a + d * (.325 * arm + .15)) * m
        J['leg.' + n] = V(hipw, 0, hz - .01) * m; J['shin.' + n] = V(hipw + .012, -.012, .335 * leg) * m; J['foot.' + n] = V(hipw + .018, .010, .095) * m; J['toe.' + n] = V(hipw + .024, -.115, .035) * m
    return {k2: v * H for k2, v in J.items()}

PAR = {'hips': None, 'spine': 'hips', 'chest': 'spine', 'neck': 'chest', 'head': 'neck'}
for _s in 'LR':
    PAR.update({f'arm.{_s}': 'chest', f'fore.{_s}': f'arm.{_s}', f'hand.{_s}': f'fore.{_s}', f'leg.{_s}': 'hips', f'shin.{_s}': f'leg.{_s}', f'foot.{_s}': f'shin.{_s}', f'toe.{_s}': f'foot.{_s}'})
    for _f in range(5): PAR.update({f'f{_f}a.{_s}': f'hand.{_s}', f'f{_f}b.{_s}': f'f{_f}a.{_s}'})

class Rig:
    def __init__(s, J, fingers=None, chains=None, name='xuong'):
        """fingers[side] = [(gốc, khớp giữa, ngón)]; chains = {tên: (xương cha, [điểm])}"""
        s.J = J; s.par = dict(PAR); s.h = {}; s.t = {}; nx = {'hips': 'spine', 'spine': 'chest', 'chest': 'neck', 'neck': 'head'}
        for b in PAR:
            if b[0] == 'f' and b[1].isdigit(): continue
            s.h[b] = J[b]
        for b, c in nx.items(): s.t[b] = J[c]
        s.t['head'] = J['headc'] + V(0, 0, .2)
        for n in 'LR':
            s.t[f'arm.{n}'] = J[f'fore.{n}']; s.t[f'fore.{n}'] = J[f'hand.{n}']; s.t[f'hand.{n}'] = J[f'tip.{n}']; s.t[f'leg.{n}'] = J[f'shin.{n}']; s.t[f'shin.{n}'] = J[f'foot.{n}']; s.t[f'foot.{n}'] = J[f'toe.{n}']; s.t[f'toe.{n}'] = J[f'toe.{n}'] + V(0, -.08, 0)
            for i, (a, b, c) in enumerate(fingers[n] if fingers else []): s.h[f'f{i}a.{n}'], s.t[f'f{i}a.{n}'] = a, b; s.h[f'f{i}b.{n}'], s.t[f'f{i}b.{n}'] = b, c
        for b in list(s.par):
            if b not in s.h: del s.par[b]
        s.chains = {}
        for nm, (par, pts) in (chains or {}).items():
            L = []
            for i in range(len(pts) - 1):
                b = f'{nm}{i}'; s.par[b] = par if i == 0 else L[-1]; s.h[b], s.t[b] = np.asarray(pts[i], float), np.asarray(pts[i+1], float); L.append(b)
            s.chains[nm] = L
        s.order = []
        def visit(b):
            if b in s.order: return
            if s.par[b]: visit(s.par[b])
            s.order.append(b)
        for b in s.par: visit(b)
        s.name = name; s.state = {}
    def build(s, coll):
        a = bpy.data.armatures.new(s.name); o = bpy.data.objects.new(s.name, a); coll.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
        for b in s.order:
            e = a.edit_bones.new(b); e.head = s.h[b]; e.tail = s.t[b]
            if s.par[b]: e.parent = a.edit_bones[s.par[b]]
        bpy.ops.object.mode_set(mode='OBJECT'); s.o = o
        s.rest = {b: np.array(a.bones[b].matrix_local) for b in s.order}; s.rl = {b: (np.linalg.inv(s.rest[s.par[b]]) @ s.rest[b]) if s.par[b] else s.rest[b] for b in s.order}; s.rli = {b: np.linalg.inv(m) for b, m in s.rl.items()}
        for b in s.order: o.pose.bones[b].rotation_mode = 'QUATERNION'
        return o
    # ---- giải tư thế ----
    @staticmethod
    def two(S, T, l1, l2, pole):
        d = T - S; L = np.linalg.norm(d); L2 = min(max(L, abs(l1 - l2) + 1e-3), (l1 + l2) * .9995); z = d / max(L, 1e-6); a = (l1*l1 + L2*L2 - l2*l2) / (2 * L2); h = math.sqrt(max(l1*l1 - a*a, 0)); p = norm(pole - z * (pole @ z)); return S + z*a + p*h, S + z*L2, p
    @staticmethod
    def fr(d, p):
        z = norm(d); y = norm(p - z * (p @ z)); return np.stack([np.cross(y, z), y, z], 1)
    def solve(s, c, dt=1/30, sim=True):
        """c: dict điều khiển → {xương: (R thế giới tương đối, vị trí gốc)} trong hệ của nhân vật"""
        g = lambda k, d=(0, 0, 0): np.asarray(c.get(k, d), float); W = {}; J = s.J; leg = J['hips'][2]
        W['hips'] = (eul(*g('hip_r')), J['hips'] + g('hip') * leg)
        def child(b, R=None):
            pr, pp = W[s.par[b]]; W[b] = (pr if R is None else pr @ R, pp + pr @ (s.h[b] - s.h[s.par[b]]))
        child('spine', eul(*g('spine'))); child('chest', eul(*g('chest'))); child('neck', eul(*(g('head') * .35))); child('head', eul(*(g('head') * .65)))
        for n, sg in (('L', 1), ('R', -1)):
            cr, cp = W['chest']; S = cp + cr @ (s.h[f'arm.{n}'] - s.h['chest'] + V(0, 0, 1) * c.get(f'shrug{n}', 0) * .05); l1 = np.linalg.norm(J[f'fore.{n}'] - J[f'arm.{n}']); l2 = np.linalg.norm(J[f'hand.{n}'] - J[f'fore.{n}'])
            rel = g(f'h{n}', (sg * .45, -.10, -.80)); sp = cr if c.get(f'sp{n}', 'c') == 'c' else np.eye(3); T = S + sp @ rel * (l1 + l2)
            if f'w{n}' in c: T = np.asarray(c[f'w{n}'], float)
            pole = sp @ g(f'p{n}', (sg * .35, 1, -.25)); E, Wp, p = s.two(S, T, l1, l2, pole)
            d0 = norm(J[f'fore.{n}'] - J[f'arm.{n}']); p0 = V(0, 1, 0); R0 = s.fr(d0, p0); R1 = s.fr(E - S, p) @ R0.T; R2 = s.fr(Wp - E, p) @ R0.T
            tw = c.get(f't{n}', 0) * sg; f = norm(Wp - E); R2 = rot(f, tw) @ R2; W[f'arm.{n}'] = (R1, S); W[f'fore.{n}'] = (R2, E)
            aim = c.get(f'aim{n}')
            if aim is not None:
                ax = norm(sp @ np.asarray(aim, float)); fd = np.asarray(c.get(f'fd{n}', f), float); y = norm(fd - ax * (fd @ ax)); A = np.stack([ax, y, np.cross(ax, y)], 1); a0 = V(0, -1, 0); y0 = d0; B = np.stack([a0, y0, np.cross(a0, y0)], 1); Rh = A @ B.T
            else: Rh = R2 @ eul(*g(f'r{n}'))
            W[f'hand.{n}'] = (Rh, Wp); q = c.get(f'g{n}', .25); q = np.broadcast_to(np.asarray(q, float), (5,))
            for i in range(5):
                if f'f{i}a.{n}' not in s.h: continue
                ax = V(0, -sg, 0) if i else norm(V(-.35 * sg, -.2 * sg, .75 * sg)); a = q[i] * (1.45 if i else .75); child(f'f{i}a.{n}', rot(ax * -1, -a)); child(f'f{i}b.{n}', rot(ax * -1, -a * (1.05 if i else .6)))
            hr, hp = W['hips']; S = hp + hr @ (s.h[f'leg.{n}'] - s.h['hips']); l1 = np.linalg.norm(J[f'shin.{n}'] - J[f'leg.{n}']); l2 = np.linalg.norm(J[f'foot.{n}'] - J[f'shin.{n}'])
            ft = g(f'f{n}') * leg; fr_ = g(f'fr{n}'); RF = eul(*fr_); an = J[f'foot.{n}']; T = an * V(1, 1, 0) + ft + V(0, 0, 0) + s._ankle(an, fr_)
            pole = norm(eul(0, 0, fr_[2] * .6 + g('hip_r')[2] * .4) @ (V(sg * .16, -1, .1) + g(f'k{n}'))); K, A, p = s.two(S, T, l1, l2, pole)
            d0 = norm(J[f'shin.{n}'] - J[f'leg.{n}']); d1 = norm(J[f'foot.{n}'] - J[f'shin.{n}']); p0 = V(0, -1, 0); W[f'leg.{n}'] = (s.fr(K - S, p) @ s.fr(d0, p0).T, S); W[f'shin.{n}'] = (s.fr(A - K, p) @ s.fr(d1, p0).T, K); W[f'foot.{n}'] = (RF, A)
            child(f'toe.{n}', eul(-c.get(f'toe{n}', max(0, fr_[0]) if ft[2] < .06 * leg else 0), 0, 0))
        wind = np.asarray(c.get('wind', (0, 0, 0)), float); base = np.asarray(c.get('root', (0, 0, 0)), float); yaw = c.get('yaw', 0.); RY = eul(0, 0, yaw)
        for nm, L in s.chains.items():
            pr, pp = W[s.par[L[0]]]; p = pp + pr @ (s.h[L[0]] - s.h[s.par[L[0]]]); Rp = pr; st = s.state.setdefault(nm, None); new = []
            for i, b in enumerate(L):
                v0 = s.t[b] - s.h[b]; ln = np.linalg.norm(v0); goal = pr @ v0 * (.55 if i else .8) + V(0, 0, -1) * ln * (.45 if i else .2); goal = norm(goal) * ln
                if sim and st is not None:
                    tip = RY.T @ (st[i][0] - base); vel = RY.T @ st[i][1]; acc = (p + goal - tip) * 95 - vel * 11 + wind * 9; vel = vel + acc * dt; tip = tip + vel * dt; d = norm(tip - p) * ln
                else: d = goal; vel = V(0, 0, 0)
                a = norm(v0); q = norm(pr.T @ d); ax = np.cross(a, q); an = math.atan2(np.linalg.norm(ax), a @ q); R = pr @ (rot(ax, an) if an > 1e-4 else np.eye(3)); W[b] = (R, p); tipn = p + d; new.append((base + RY @ tipn, RY @ vel)); p = tipn
            s.state[nm] = new
        return W
    def _ankle(s, an, r):
        """giữ mũi hoặc gót chạm đất khi bàn chân nghiêng"""
        piv = V(0, -.15, -an[2]) if r[0] > 0 else V(0, .085, -an[2]); return V(0, 0, an[2]) + (piv - eul(r[0], 0, 0) @ piv) * V(0, 1, 1) if r[0] else V(0, 0, an[2])
    def apply(s, W, root=(0, 0, 0), yaw=0.):
        P = s.o.pose.bones; X = {}
        for b in s.order:
            R, p = W[b]; m = np.eye(4); m[:3, :3] = R @ s.rest[b][:3, :3]; m[:3, 3] = p; X[b] = m; loc = (np.linalg.inv(X[s.par[b]]) @ m) if s.par[b] else m
            P[b].matrix_basis = Matrix((s.rli[b] @ loc).tolist())
        s.o.location = root; s.o.rotation_euler = (0, 0, yaw)
    def reset(s): s.state = {}
