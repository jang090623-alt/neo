"""22 링을 빼고 조립한 슬리브 고치기: 링을 나사 하나씩 품는 3조각으로 나눠 옆에서 밀어 넣는다 (슬리브 3개 = 9조각)"""
import math, os, sys, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tx
from tx import cyl, boxm, ext
from shapely.geometry import Polygon, Point, box
R1, R2, HALF = tx.HUB_KEY_R + 0.9, 37.0, 50.0                      # 안·바깥 반지름, 반각
def pad():
    """나사 방향이 +x. 안쪽(-x)으로 열린 홈이 나사를 지나감"""
    w = Polygon([(0, 0)] + [(60 * math.cos(math.radians(a)), 60 * math.sin(math.radians(a))) for a in np.linspace(-HALF, HALF, 40)])
    p = w.intersection(Point(0, 0).buffer(R2, 128)).difference(Point(0, 0).buffer(R1, 128)).difference(box(0, -1.8, tx.BOLT_R, 1.8).union(Point(tx.BOLT_R, 0).buffer(1.8, 32)))
    return ext(p, tx.GROOVE_W)
if __name__ == '__main__':
    P = pad(); hub = tx.hub(); L = tx.SLV_HALF; g = tx.GROOVE_W
    A = tx.sleeve_half().translate([0, 0, g]); B = tx.sleeve_half().rotate([180, 0, 0])
    b0 = B.bounding_box(); a0 = A.bounding_box(); print('half z', b0[2], b0[5], a0[2], a0[5], 'vol pad cm3', P.volume() / 1000)
    hz = hub.translate([0, 0, -20])
    scr = [cyl(1.5, 30, -12).translate([tx.BOLT_R * math.cos(math.radians(30 + 120 * k)), tx.BOLT_R * math.sin(math.radians(30 + 120 * k)), 0]) for k in range(3)]
    bad = 0
    for k in range(3):
        a = 30 + 120 * k
        for s in np.linspace(0, 60, 31):
            q = P.rotate([0, 0, a]).translate([s * math.cos(math.radians(a)), s * math.sin(math.radians(a)), 0])
            others = [P.rotate([0, 0, 30 + 120 * j]) for j in range(3) if j != k]
            v = sum((q ^ o).volume() for o in [hz, A, B] + scr + others)
            if v > .5: bad += 1; print('hit', k, s, v)
    print('insert collisions', bad)
    ms = []
    for i in range(9):
        q = P.rotate([0, 0, 90]).translate([-60 + 60 * (i % 3), 27 * (i // 3) - 50, 0]); ms.append(q)
    m = ms[0]
    for q in ms[1:]: assert (m ^ q).volume() < 1e-6, 'overlap'; m = m + q
    b = m.bounding_box(); m = m.translate([-(b[0]+b[3])/2, -(b[1]+b[4])/2, 0]); me = m.to_mesh()
    t = trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts)); t.merge_vertices(digits_vertex=4)
    o = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'sleeve_fix_9.stl'); t.export(o); print('bed', t.extents, 'watertight', t.is_watertight, 'cm3', t.volume / 1000)
