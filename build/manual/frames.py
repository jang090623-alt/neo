"""노트북 설명서 그림(단계마다 여러 장): 실제 부품 모델 + 나사·스프링·자른 모습 → web/fparts/*.stl, web/frames.json
python frames.py 다음 node render_frames.js [단계...] → img/f_<번호>_<장>.jpg, frames_px.json (이름표 위치)"""
import os, sys, json, math, numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'src'))
import tx, asm
from tx import cyl, boxm, ext, hexagon, tube, C, H, M
OUT = os.path.join(HERE, 'web', 'fparts'); os.makedirs(OUT, exist_ok=True)
P = asm.assemble('N', carrier_side=1); done = {}
def put(name, m):
    if name in done: return name
    me = m.to_mesh(); t = trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts)); t.merge_vertices(digits_vertex=4)
    t.export(os.path.join(OUT, name + '.stl')); done[name] = 1; return name
AX = {'x': lambda m: m.rotate([0, 90, 0]), 'y': lambda m: m.rotate([-90, 0, 0]), 'z': lambda m: m}
def spring(name, ax, base, L, D=18.0, d=1.5, N=6.5):
    """나선 스프링: base 점에서 ax 양의 방향으로 L"""
    R, r = (D - d) / 2 - .1, d / 2; K, q = int(N * 40), 12; V, F = [], []
    for i in range(K + 1):
        t = i / K; a = 2 * math.pi * N * t; c = np.array([R * math.cos(a), R * math.sin(a), r + (L - 2 * r) * min(max((t * N - .8) / (N - 1.6), 0), 1)]); e = np.array([math.cos(a), math.sin(a), 0])
        for j in range(q): b = 2 * math.pi * j / q; V.append(c + r * (math.cos(b) * e + math.sin(b) * np.array([0, 0, 1])))
    for i in range(K):
        for j in range(q): a, b, c, e = i*q+j, i*q+(j+1)%q, (i+1)*q+j, (i+1)*q+(j+1)%q; F += [[a, c, b], [b, c, e]]
    for j in range(1, q - 1): F += [[0, j, j + 1], [K*q, K*q+j+1, K*q+j]]
    V = np.array(V); V = {'z': V, 'x': V[:, [2, 0, 1]], 'y': V[:, [1, 2, 0]]}[ax] + np.array(base)
    trimesh.Trimesh(V, np.array(F)).export(os.path.join(OUT, name + '.stl')); done[name] = 1; return name
HEAD = {3: (5.5, 3), 4: (7, 4), 5: (8.5, 5), 6: (10, 6)}
def bolt(name, d, L, p, ax, sgn):
    """렌치볼트: p = 머리 밑면 중심, 몸통이 ax*sgn 방향"""
    hd, hh = HEAD[d]; m = cyl(d / 2, L, 0) + (cyl(hd / 2, hh, -hh) - ext(hexagon(d * .85), hh * .6, -hh - .01))
    m = m if sgn > 0 else m.rotate([180, 0, 0]); return put(name, AX[ax](m).translate(list(p)))
def nut(name, d, p, ax):
    af, h = {3: (5.5, 2.4), 4: (7, 3.2), 5: (8, 4), 6: (10, 5)}[d]; return put(name, AX[ax](ext(hexagon(af), h, -h / 2) - cyl(d / 2, h + 2, -h / 2 - 1)).translate(list(p)))
def wood(name, p): return put(name, tx.along_y(cyl(1.7, 11, -16) + M.cylinder(5, .3, 1.7).translate([0, 0, -16]) + cyl(4, 2.4, 0)).translate(list(p)))
def cut(n, ax, v, keep):
    """n 을 ax=v 평면으로 자르고 keep('<'/'>') 쪽을 남김"""
    m = P[n] if isinstance(n, str) else n[1]; nm = n if isinstance(n, str) else n[0]
    lo, hi = [-900] * 3, [900] * 3; i = 'xyz'.index(ax); (hi if keep == '<' else lo)[i] = v
    return put(f'c_{nm}_{ax}{v:.0f}{"m" if keep == "<" else "p"}', m ^ boxm(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
for n, m in P.items():
    if not n.startswith(('fspring', 'cen_spring', 'cl_spring', 'acr', 'hall', 'ped')): put(n, m)
R = tx.RAIL_X; RY, LZ, PY = tx.RAIL_Y, tx.LUG_Z, tx.PIVOT_Y; T_ = tx.CART_WASH_T
for g in R: z0, _ = tx.cart_inner_z(g); spring(f'fspring_{g}', 'z', (R[g], RY, z0 + T_), tx.CART_PRE_L)
CY = PY + tx.CEN_H; s0 = tx.CEN_SH + 3; hl = (tx.CEN_N * tx.SPRING_L0 - tx.CEN_D0) / 2
for i in (0, 1):
    spring(f'cen_spring_r{i}', 'x', (C + s0 + i * hl, CY, LZ), hl); spring(f'cen_spring_l{i}', 'x', (C - s0 - (i + 1) * hl, CY, LZ), hl)
for k in range(3):
    b = P[f'cl_spring{k}'].bounding_box(); spring(f'cl_spring{k}', 'z', ((b[0]+b[3])/2, (b[1]+b[4])/2, b[2]), b[5] - b[2])

# ---- 맥락(이미 조립된 것) ----
ST = {s['n']: s for s in json.load(open(os.path.join(HERE, 'steps.json')))}
EXC = ('wheel', 'hall', 'mag_', 'brkbolt', 'nutA', 'cl_ring', 'cl_push', 'cl_relbrg', 'cl_carrier', 'cl_fork', 'cl_bracket', 'cl_pivot', 'fspring', 'cen_spring', 'ped', 'm_riser_')
def ctx(n, *drop):
    c = [x for x in ST[n]['ctx'] if not x.startswith(EXC + drop)]
    if n > 35: c += [f'fspring_{g}' for g in R]
    if n > 43 and 'pivot_hi' in c: c += ['cen_spring_r0', 'cen_spring_r1', 'cen_spring_l0', 'cen_spring_l1']
    return [x for x in c if x in done]
FR = {}
def F(step, cap, old=(), new=(), view=(.9, .8, 1.1), up='y', at=(0, 0, 0), half=60, labels=(), arrows=(), dims=(), ghost=()):
    """new: 이름 또는 (이름, 오프셋). labels: (글, 점, 색?). arrows: (시작, 끝). dims: (점, 점, 글)"""
    nw = [(x, [0, 0, 0]) if isinstance(x, str) else (x[0], list(x[1])) for x in new]
    for x in list(old) + [a for a, _ in nw] + list(ghost): assert x in done, x
    FR.setdefault(step, []).append(dict(cap=cap, old=list(old), new=nw, ghost=list(ghost), view=list(view), up={'x': [1, 0, 0], 'y': [0, 1, 0], 'z': [0, 0, 1]}[up], at=list(map(float, at)), half=half,
        labels=[dict(t=l[0], p=list(map(float, l[1])), c=l[2] if len(l) > 2 else 'k') for l in labels], arrows=[[list(map(float, a)), list(map(float, b))] for a, b in arrows], dims=[[list(map(float, a)), list(map(float, b)), t] for a, b, t in dims]))
def mv(ns, o): return [(n, o) for n in ns]
LEV, MOT, UPV = (.9, .8, 1.1), (-.75, .55, -1.0), (.55, -1.0, .8)
E = lambda name, m: put(name, m)          # 에폭시(초록) 이름은 ep_ 로 시작

# ================= 1 피스톤 =================
pis, sho = tx.cen_piston().translate([C, CY, LZ]), tx.cen_shoulder().translate([C, CY, LZ])
mir = lambda m: m.translate([-C, 0, 0]).mirror([1, 0, 0]).translate([C, 0, 0])
put('pis_r', pis); put('sho_r', sho); put('pis_l', mir(pis)); put('sho_l', mir(sho))
xt = C + tx.CEN_SH + 6; hi = cut('pivot_hi', 'z', LZ, '<')
E('ep_tip', tx.along_x(tube(4.35, 3.9, 3.2)).translate([xt - 3.2, CY, LZ]))
F(1, '피스톤 대를 <b>가운데 빈 곳에서 바깥쪽으로</b> 작은 구멍에 꽂기', ['pivot_hi'], [('pis_r', (-22, 30, 0))], at=(C + 12, PY + 32, LZ), half=43, labels=[('피스톤 (56b)', (C - 12, CY + 34, LZ + 8)), ('작은 구멍', (C + 24, CY + 2, LZ)), ('위 피벗 (54)', (C + 50, PY + 8, LZ + 25))], arrows=[((C + 14, CY + 30, LZ), (C + 25, CY + 4, LZ))])
F(1, '바깥 큰 구멍으로 <b>턱 링</b>을 넣기. <b>넓은 면이 안쪽</b>', [hi], ['pis_r', ('sho_r', (24, 0, 0))], view=(.25, .5, 1), at=(C + 40, PY + 20, LZ), half=30, labels=[('턱 링 (56d)', (C + tx.CEN_SH + 27, CY + 8, LZ)), ('피스톤 대', (C + 18, CY, LZ + 4)), ('반으로 자른 그림', (C + 52, PY + 4, LZ))], arrows=[((C + 50, CY, LZ + 9), (C + 36, CY, LZ + 9))])
F(1, '대 끝 <b>3mm에만</b> 에폭시. 링과 대 끝을 같은 면으로', [hi], ['pis_r', cut(('sho_r', sho), 'z', LZ, '<'), 'ep_tip'], view=(.2, .4, 1), at=(C + 26, CY - 4, LZ), half=21, labels=[('여기만 에폭시', (xt - 1, CY + 3, LZ + 3), 'g'), ('벽 구멍: 묻으면 안 됨', (C + tx.CEN_WALL_IN + 1, CY + 5, LZ), 'r')])
F(1, '반대쪽도 똑같이. 다 굳으면 밀어 보기: <b>양쪽 다 움직여야 정상</b>', ['pivot_hi'], ['pis_r', 'sho_r', 'pis_l', 'sho_l'], at=(C, PY + 16, LZ), half=52, labels=[('밀면 들어감', (C + 10, CY + 4, LZ + 8), 'g')], arrows=[((C - 6, CY, LZ + 14), (C + 9, CY, LZ + 14))])
# ================= 2 핑거 =================
rb = tx.ROD_Y0; E('ep_rod', tx.along_y(tube(6.25, 5.9, 12)).translate([C, rb, LZ]))
F(2, '레버봉 끝 <b>12mm</b>에 에폭시를 바르기', [], [('rod', (0, 30, 0)), 'lower_lever', ('ep_rod', (0, 30, 0))], at=(C, rb + 28, LZ), half=52, labels=[('레버봉 Ø12×160', (C + 6, rb + 62, LZ)), ('에폭시', (C + 6, rb + 36, LZ), 'g'), ('핑거 (57)', (C + 7, rb - 14, LZ))], arrows=[((C + 14, rb + 28, LZ), (C + 14, rb + 14, LZ))])
F(2, '구멍 바닥까지 꽂고 <b>똑바로 세워</b> 굳히기', [], ['rod', 'lower_lever'], at=(C, rb + 72, LZ), half=105, labels=[('똑바로', (C + 6, rb + 110, LZ), 'g'), ('핑거가 아래', (C + 9, rb - 16, LZ))])
# ================= 3 끝판 B =================
B = ['plate_B', 'cage', 'brg_B_0', 'brg_B_99']
F(3, '케이지에서 <b>센서·테이프·점퍼선을 모두 떼기</b>', [], B, view=(.7, .9, 1), at=(85, 160, 330), half=125, labels=[('케이지 바닥의 센서 떼기', (99, 161, 341), 'r'), ('끝판 B', (0, 60, 306)), ('베어링 2개', (99, 85, 306))])
F(3, '세운 기어 위로 끝판 B를 <b>똑바로 내리기</b>. 베어링 2개에 축 2개', ctx(29), mv(B, (0, 0, 90)), view=UPV, up='z', at=(85, 110, 250), half=215, labels=[('끝판 B + 케이지', (150, 0, 390)), ('출력축', (99, 85, 330)), ('입력축', (0, 85, 330)), ('끝판 A (바닥)', (150, 0, -8))], arrows=[((-45, 40, 385), (-45, 40, 315))])
F(3, '끝까지 내리기. <b>두 판의 아래 변이 같은 쪽</b>', ctx(29), B, view=UPV, up='z', at=(85, 90, 170), half=215, labels=[('두 판 아래 변이 나란히', (160, 0, 298), 'g'), ('두 판 아래 변이 나란히', (160, 0, -5), 'g')])
# ================= 4 스페이서·칼라 =================
for x in (0, 99): bolt(f'b4_{x}', 3, 12, (x - 3, H + 8.5, tx.STACK + 22), 'x', 1)
c4 = [n for n in ctx(30) if not n.startswith(('gin', 'gout', 'pins'))]
F(4, '두 축에 <b>스페이서 9</b> → <b>칼라</b> 순서로', c4, [(f'pspacer_B_{x}', (0, 0, 22)) for x in (0, 99)] + [(f'collar_B_{x}', (0, 0, 48)) for x in (0, 99)], view=(.45, -1, .9), up='z', at=(52, H, 325), half=62, labels=[('스페이서 9 (33)', (108, H, 328)), ('칼라 (34)', (112, H, 360)), ('입력축', (0, H, 322)), ('출력축', (99, H, 322))], arrows=[((28, H, 372), (28, H, 326))])
F(4, '칼라를 <b>종이 두 장(0.2mm)만큼 띄우고</b> M3×12 조이기', c4, [f'pspacer_B_{x}' for x in (0, 99)] + [f'collar_B_{x}' for x in (0, 99)] + [(f'b4_{x}', (-22, 0, 0)) for x in (0, 99)], view=(-.55, .3, .75), up='y', at=(92, H, 312), half=29, labels=[('M3×12', (70, H + 8.5, 313)), ('이 틈: 종이 두 장', (86, H - 3, 308), 'g'), ('출력축', (99, H, 322))])
# ================= 5 받침·MDF =================
A0 = -tx.PLATE_T; B0 = tx.STACK + tx.PLATE_T; feet = [f'foot_{s}_{x}' for s in 'AB' for x in (-12, 165)]
for s, z, sg in (('A', A0 - 6, 1), ('B', B0 + 6, -1)):
    for x in (-12, 165):
        bolt(f'b5_{s}{x}', 4, 30, (x, 14, z), 'z', sg); nut(f'n5_{s}{x}', 4, (x, 14, z + sg * 22.8), 'z')
        for dx in (-7, 7): wood(f'w5_{s}{x}{dx}', (x + dx, 6, (A0 - 26) if s == 'A' else (B0 + 26)))
mdf = put('mdf', boxm(-101, 199, -12, 0, A0 - 350, A0 + 400)); wd = [n for n in done if n.startswith('w5_')]
g5 = ctx(33)
F(5, '기어박스를 눕히고 끝판 바깥쪽에 <b>받침 4개</b>. M4×30 + 너트', g5, [('foot_A_-12', (0, 0, -30)), ('b5_A-12', (0, 0, -62)), ('n5_A-12', (0, 0, 14)), ('foot_A_165', (0, 0, -30)), ('b5_A165', (0, 0, -62)), ('n5_A165', (0, 0, 14))], view=(-.9, .55, -1), at=(25, 45, -40), half=72, labels=[('받침 (42)', (-12, 26, -60)), ('M4×30', (-12, 14, -82)), ('너트는 판 안쪽', (-12, 14, 6)), ('끝판 A (모터 쪽)', (70, 80, -15))])
F(5, 'MDF에 올리기. 끝판 A 바깥면을 <b>모터 쪽 끝에서 350mm</b>', g5 + ['mdf'], feet, view=(-1, 1.25, -.75), at=(60, 40, 15), half=250, labels=[('끝판 A', (80, 200, -15)), ('레버 쪽 (끝판 B)', (80, 200, 306)), ('MDF 750×300', (190, 0, -200)), ('모터·클러치 자리', (30, 0, -200))], dims=[((-101, 0, A0 - 350), (-101, 0, A0), '350mm')])
F(5, '받침마다 <b>목재나사 4×16 두 개</b>씩, 모두 8개', g5 + ['mdf'] + feet, [(w, (0, 24, 0)) for w in wd], view=(-.9, .7, -1), at=(10, 30, -38), half=50, labels=[('목재나사 4×16', (-19, 36, -41)), ('받침', (-12, 25, -20))], arrows=[((-34, 34, -41), (-34, 10, -41))])
# ================= 6 포크 자리 =================
fk = [f'fork_{g}' for g in ('12', '34', '5R')]; caps = [f'fcap_{g}' for g in ('12', '34', '5R')]; g6 = ctx(34)
F(6, '슬리브마다 <b>가운데 홈</b>이 있음. 포크가 들어갈 자리', g6, ['slv_12', 'slv_34', 'slv_5R'], view=(1.3, .75, .55), at=(110, 100, 160), half=138, labels=[('1-2단 슬리브', (140, 100, 241)), ('3-4단 슬리브', (140, 100, 145)), ('5단-후진 슬리브', (140, 100, 50))])
F(6, '포크를 <b>위에서 똑바로 내려</b> 홈에 걸치기', g6, mv(fk, (0, 62, 0)), view=(1.1, .6, .75), at=(105, 145, 160), half=145, labels=[('포크 (50)', (150, 160, 241)), ('홈', (99, 126, 145))], arrows=[((160, 215, 145), (160, 150, 145))])
F(6, '3개 모두 걸친 모습. <b>통의 뚫린 쪽</b>을 그림처럼', g6, fk, view=(1.0, .62, .75), at=(110, 135, 160), half=122, labels=[('1-2단: 모터 쪽', (119, 186, 218)), ('3-4단: 모터 쪽', (99, 186, 122)), ('5단-후진: 레버 쪽', (79, 186, 73))])
# ================= 7 포크 통 =================
L0 = lambda m: m.translate([-R['5R'], -RY, -tx.cart_span('5R')[0]])
f0 = L0(tx.fork('5R')); W7, cap7 = tx.cart_washer(), tx.fork_cap(); w, D = tx.CART_WALL, tx.CART_LEN - tx.CART_WALL
put('t_fork', f0); put('t_w1', W7.translate([0, 0, 40])); spring('t_s', 'z', (0, 0, 50), 25); put('t_w2', W7.translate([0, 0, 83])); put('t_cap', cap7.translate([0, 0, 94]))
for i, y in enumerate((-12.25, 12.25)): bolt(f't_b{i}', 3, 8, (0, y, 112), 'z', -1)
F(7, '통에 <b>1 → 2 → 3 → 4 → 5</b> 순서로 넣기', ['t_fork'], ['t_w1', ('t_s', (0, 0, 0)), 't_w2', 't_cap', 't_b0', 't_b1'], view=(1, .55, .62), up='z', at=(0, 0, 57), half=68, labels=[('1 플라스틱 와셔 (50b)', (0, 9, 41)), ('2 큰 스프링', (0, 9, 62)), ('3 플라스틱 와셔', (0, 9, 84)), ('4 뚜껑 (50a)', (0, 15, 95)), ('5 M3×8 두 개', (0, 12.25, 113)), ('포크의 통', (0, 15, 12))])
for k, (L, cz) in {'b': (tx.SPRING_L0, None), 'c': (tx.CART_PRE_L, D)}.items():
    zt = w + T_ + L; cz = cz or zt + T_; nm = [cut(('t_fork', f0), 'x', 0, '<'), cut((f't_{k}1', W7.translate([0, 0, w])), 'x', 0, '<'), spring(f't_{k}s', 'z', (0, 0, w + T_), L), cut((f't_{k}2', W7.translate([0, 0, zt])), 'x', 0, '<'), cut((f't_{k}c', cap7.translate([0, 0, cz])), 'x', 0, '<')]
    if k == 'b': F(7, '뚜껑이 <b>약 8mm 뜨는 게 정상</b>. 꾹 누르기 (반으로 자른 그림)', nm[:1], nm[1:], view=(1, 0, .28), up='z', at=(0, 0, 18), half=26, labels=[('뚜껑', (0, 12, cz + 1.5)), ('와셔', (0, 7, zt + 1)), ('와셔', (0, 7, w + 1))], dims=[((0, 16.5, D), (0, 16.5, cz), '약 8mm')], arrows=[((0, 0, cz + 14), (0, 0, cz + 5))])
    else: F(7, '<b>딱 붙인 채</b> M3×8 두 개 조이기', nm[:1], nm[1:] + [bolt(f't_e{i}', 3, 8, (0, y, D + 3), 'z', -1) for i, y in enumerate((-12.25, 12.25))], view=(1, 0, .28), up='z', at=(0, 0, 18), half=26, labels=[('M3×8', (0, 12.25, D + 5)), ('틈 없음', (0, 15, D), 'g')])
F(7, '포크를 다시 걸기. <b>뚜껑(주황) 방향</b> 확인', g6 + fk, caps, view=(1.0, .62, .75), at=(110, 140, 155), half=112, labels=[('뚜껑: 모터 쪽', (119, 186, 218), 'g'), ('뚜껑: 모터 쪽', (99, 186, 122), 'g'), ('뚜껑: 레버 쪽', (79, 186, 73), 'g')])
# ================= 8 레일 =================
g8 = ctx(36); rl = [f'rail_{g}' for g in R]; za, zb = tx.cart_span('34'); X3 = R['34']
F(8, '레일 봉 3개를 <b>끝판 A(모터 쪽)</b> 구멍으로 밀어 넣기', g8, mv(rl, (0, 0, -120)), view=(-1, .7, -.9), at=(90, 150, -20), half=135, labels=[('레일 Ø6×371', (79, RY, -100)), ('끝판 A', (0, 190, -15)), ('포크 통', (79, 186, 60))], arrows=[((40, RY + 20, -120), (40, RY + 20, -45))])
sd = dict(view=(1, .42, -.12), up='y', at=(X3, RY - 4, (za + zb) / 2))
fcut = lambda ns: [cut(n, 'x', X3, '<') for n in ns]
for i, (n, z) in enumerate((('a', za - 14.0), ('b', zb + 14.0))): pass
F(8, '밀면서 봉에 <b>칼라 → 포크 통 → 칼라</b> 순서로 끼우기', ['fork_34', 'fcap_34', 'rail_34'], [('rcol_a_34', (0, 0, -28)), ('rcol_b_34', (0, 0, 28))], **sd, half=52, labels=[('칼라 (50c)', (X3, RY + 10, za - 40)), ('칼라 (50c)', (X3, RY + 10, zb + 40)), ('포크 통', (X3, RY + 15, (za + zb) / 2)), ('가는 코가 통 쪽', (X3, RY - 6, za - 26), 'g'), ('모터 쪽 →', (X3, RY - 38, za - 46), 'n'), ('← 레버 쪽', (X3, RY - 38, zb + 46), 'n')])
F(8, '칼라의 코가 <b>안쪽 와셔에 닿을 때까지</b> 양쪽에서 밀기 (자른 그림)', fcut(['fork_34', 'fcap_34']) + ['rail_34', 'fspring_34'], fcut(['rcol_a_34', 'rcol_b_34', 'fwash_a_34', 'fwash_b_34']), view=(1, .12, -.05), up='y', at=(X3, RY - 3, (za + zb) / 2), half=34, labels=[('코가 와셔에 닿음', (X3, RY + 5, za + 3.2), 'g'), ('코가 와셔에 닿음', (X3, RY + 5, zb - 3.2), 'g'), ('스프링', (X3, RY - 8, (za + zb) / 2))])
b8 = P['rcol_a_34'].bounding_box(); yb8 = RY + 5.7
for g in R:
    q0, q1 = P[f'rcol_a_{g}'].bounding_box(), P[f'rcol_b_{g}'].bounding_box()
    bolt(f'b8a_{g}', 3, 10, (R[g] + 6, yb8, q0[2] + 4.25), 'x', -1); bolt(f'b8b_{g}', 3, 10, (R[g] + 6, yb8, q1[5] - 4.25), 'x', -1)
rc = [f'rcol_{a}_{g}' for a in 'ab' for g in R]
F(8, '봉 끝을 끝판 A 바깥면에 맞추고 <b>M3×10 여섯 개</b> 조이기', g8 + rl, rc + [(f'b8{a}_{g}', (22, 12, 0)) for a in 'ab' for g in ('12',)], view=(1.0, .75, .6), at=(110, 150, 160), half=112, labels=[('M3×10 (칼라마다 1개)', (147, 189, 204)), ('슬리브는 모두 가운데', (140, 100, 145), 'g')])
# ================= 9 러그·구슬 =================
g9 = ctx(37); lugs = [f'lug_{g}' for g in R]; put('ball6', M.sphere(3, 48).translate([X3, 160.6, LZ])); put('ball6u', M.sphere(3, 48).translate([X3, 162, LZ]))
spring('sp9u', 'y', (X3, 149, LZ), 10, 5, .5, 6.5); spring('sp9', 'y', (X3, 152, LZ), 5.6, 5, .5, 6.5)
bolt('b9', 3, 8, (X3, 144, LZ), 'y', 1); cg = cut('cage', 'x', X3, '<'); ycut = dict(view=(1, .25, .28), at=(X3, 165, LZ))
F(9, '케이지 바닥 구멍 3곳에 <b>레일 밑 틈으로</b> 작은 스프링 → 쇠구슬 (핀셋)', [cg, 'rail_34'], ['sp9u', 'ball6u'], **ycut, half=36, labels=[('쇠구슬 Ø6', (X3, 163, LZ)), ('작은 스프링', (X3, 153, LZ)), ('레일', (X3, RY + 2, 325)), ('반으로 자른 그림', (X3, 142, 320))], arrows=[((X3 + 2, 164.5, 372), (X3 + 2, 164.5, 349))])
F(9, '구슬을 자로 누르며 <b>러그를 레버 쪽에서</b> 레일에 끼우기', [cg, 'rail_34', 'sp9u', 'ball6u'], [('lug_34', (0, 0, 34))], view=(1, .35, .5), at=(X3, 170, 350), half=42, labels=[('러그 (51)', (X3 + 9, 195, 375)), ('레일 끝', (X3, RY, 356)), ('구슬 누르기', (X3, 164, LZ), 'g')], arrows=[((X3 + 12, 180, 392), (X3 + 12, 180, 360))])
for g in R:
    for i, dz in enumerate((-9, 9)): bolt(f'b9_{g}{i}', 3, 25, (R[g], tx.SLOT_Y1 - 3.5, LZ + dz), 'y', -1)
b9 = [f'b9_{g}{i}' for g in R for i in (0, 1)]
F(9, '세 홈을 <b>일직선</b>으로 맞추고 위에서 <b>M3×25 두 개씩</b>', [n for n in g9 if not n.startswith(('g', 'pins', 's', 'hub'))], lugs + mv(b9, (0, 26, 0)), view=(.75, 1, 1), at=(99, 190, 341), half=52, labels=[('M3×25 (6개)', (119, 226, 350)), ('홈 3개가 일직선', (119, 190, 341), 'g')])
F(9, '아래에서 <b>M3×8</b>을 머리가 닿을 때까지. 구슬이 러그를 밀어 줌', [cg, 'rail_34'], [cut('lug_34', 'x', X3, '<'), 'sp9', 'ball6', ('b9', (0, -11, 0))], view=(1, .25, .28), at=(X3, 156, LZ), half=39, labels=[('M3×8 (아래에서)', (X3, 131, LZ)), ('러그', (X3, 178, 330)), ('구슬', (X3, 160, LZ))], arrows=[((X3 + 1, 122, LZ + 9), (X3 + 1, 141, LZ + 9))])
# ================= 10~13 =================
tight = lambda n: [x for x in ctx(n) if not x.startswith(('gin', 'gout', 'pins', 'hub', 'slv', 'sp_', 'brg', 'shaft', 'g_', 'idler', 'plate_A', 'foot_A', 'collar_A', 'pspacer_A', 'fork', 'fcap', 'fwash', 'fspring', 'rcol'))]
topv = dict(view=(.75, .95, 1.1))
F(10, '잠금판을 <b>넓은 다리가 위</b>로 가게 들기', tight(38), [('carrier', (0, 42, 0))], **topv, at=(99, 205, 341), half=62, labels=[('잠금판 (56)', (130, 253, 350)), ('러그 홈', (119, 190, 341))], arrows=[((52, 245, 350), (52, 205, 350))])
F(10, '아래 판이 <b>세 러그의 홈 안에</b> 들어가게 놓기. 좌우로 밀면 움직여야 함', tight(38), ['carrier'], **topv, at=(99, 195, 341), half=52, labels=[('좌우로 살살 움직임', (140, 208, 350), 'g')])
for i, (x, sg) in enumerate(((16, 1), (182, -1))):
    for j, dz in enumerate((-15, 15)):
        for nm, y in (('lo', PY - 9), ('hi', PY + 9)):
            bolt(f'bp_{nm}{i}{j}', 4, 30, (x, y, LZ + dz), 'x', sg); nut(f'np_{nm}{i}{j}', 4, (28 + 12 if sg > 0 else 170 - 12, y, LZ + dz), 'x')
bl = lambda nm: [f'bp_{nm}{i}{j}' for i in (0, 1) for j in (0, 1)]; nl = lambda nm: [f'np_{nm}{i}{j}' for i in (0, 1) for j in (0, 1)]
F(11, '아래 피벗을 뒤집어 홈 4곳에 <b>M4 너트</b> 넣기', ['pivot_lo'], mv(nl('lo'), (0, -20, 0)), view=(.6, -1, .9), at=(99, 222, 341), half=60, labels=[('M4 너트 4개', (158, 207, 356)), ('넓은 구멍 = 아래쪽', (99, 218, 341), 'g')])
F(11, '<b>넓은 구멍이 아래</b>로 가게 두 벽 사이에 넣기', tight(39), [('pivot_lo', (0, 55, 0))], **topv, at=(99, 235, 341), half=85, labels=[('아래 피벗 (53)', (150, 291, 366)), ('케이지 벽', (176, 280, 366))], arrows=[((99, 268, 380), (99, 240, 380))])
F(11, '양쪽 벽 바깥에서 <b>M4×30 네 개</b>', tight(39), ['pivot_lo'] + [(b, (-26 if b[5] == '0' else 26, 0, 0)) for b in bl('lo')], **topv, at=(99, 225, 341), half=106, labels=[('M4×30', (208, PY - 9, 356)), ('M4×30', (-10, PY - 9, 356))])
F(12, '굳은 레버봉을 <b>핑거가 아래</b>로 가게 위에서 내리기', tight(40), mv(['rod', 'lower_lever'], (0, 75, 0)), **topv, at=(99, 290, 341), half=135, labels=[('레버봉', (105, 400, 341)), ('핑거', (108, 266, 341)), ('아래 피벗 구멍', (99, 236, 352))], arrows=[((125, 300, 341), (125, 245, 341))])
F(12, '핑거가 <b>잠금판 창을 지나 가운데 러그 홈</b>에 들어가면 됨 (자른 그림)', [cut(n, 'z', LZ, '<') for n in ('pivot_lo', 'cage', 'carrier')] + [cut(l, 'z', LZ, '<') for l in lugs], ['rod', 'lower_lever'], view=(.15, .2, 1), at=(99, 205, 341), half=46, labels=[('핑거', (106, 191, 346)), ('가운데 러그 홈', (92, 184, 341), 'g'), ('잠금판', (62, 208, 341)), ('아래 피벗', (50, 226, 341))])
put('ball_u', tx.ball_half(True)); put('ball_d', tx.ball_half(False))
F(13, '볼 반쪽 2개를 레버봉 위에서 끼우기. <b>평평한 면끼리 마주 보게</b>', tight(41), [('ball_d', (0, 40, 0)), ('ball_u', (0, 66, 0))], **topv, at=(99, 262, 341), half=68, labels=[('둥근 면이 위', (110, 312, 341)), ('둥근 면이 아래', (112, 266, 341)), ('레버봉', (104, 328, 341))], arrows=[((128, 285, 341), (128, 248, 341))])
F(13, '두 개를 붙여 <b>피벗의 오목한 자리</b>에 앉히기', tight(41), ['ball_d', 'ball_u'], **topv, at=(99, 245, 341), half=56, labels=[('공 모양이 됨', (112, 244, 345), 'g')])
# ================= 14 중립 스프링 =================
pl = ['pis_r', 'sho_r', 'pis_l', 'sho_l']; csp = ['cen_spring_r0', 'cen_spring_r1', 'cen_spring_l0', 'cen_spring_l1']
hs = dict(view=(.55, .6, 1)); cs = [hi, 'pis_r', cut(('sho_r', sho), 'z', LZ, '<')]
F(14, '바깥 큰 구멍마다 <b>큰 스프링 2개</b>를 줄줄이 넣기', ['pivot_hi'] + pl, [('cen_spring_r0', (45, 0, 0)), ('cen_spring_r1', (58, 0, 0))], **hs, at=(C + 70, CY - 6, LZ), half=42, labels=[('큰 스프링 2개', (C + 95, CY + 9, LZ)), ('바깥 큰 구멍', (C + 71, CY - 4, LZ))], arrows=[((C + 112, CY + 14, LZ + 9), (C + 82, CY + 14, LZ + 9))])
put('scr', cyl(2, 70, 0).rotate([-90, 0, 0]).translate([C + 63, CY - 2, LZ]) + cyl(9, 30, 0).rotate([-90, 0, 0]).translate([C + 63, CY + 60, LZ]))
F(14, '위 틈에 <b>일자 드라이버</b>를 넣어 스프링 끝을 안쪽으로 밀어 두기', cs + ['scr'], ['cen_spring_r0', ('cen_spring_r1', (0, 0, 0))], view=(.3, .55, 1), at=(C + 42, CY + 6, LZ), half=34, labels=[('일자 드라이버', (C + 63, CY + 32, LZ)), ('스프링 2개', (C + 45, CY + 7, LZ + 3)), ('반으로 자른 그림', (C + 58, PY + 3, LZ))], arrows=[((C + 80, CY + 24, LZ), (C + 66, CY + 24, LZ))])
F(14, '민 채로 위 구멍 2개에 <b>필라멘트 토막 24mm</b>를 끝까지', ['pivot_hi'] + pl + csp, [('cen_pin_r', (0, 26, 0))], **hs, at=(C + 50, CY + 4, LZ), half=36, labels=[('필라멘트 24mm 두 개', (C + 68, CY + 32, LZ + 6)), ('위 구멍', (C + 68, CY + 11, LZ + 6))], arrows=[((C + 78, CY + 34, LZ + 6), (C + 78, CY + 14, LZ + 6))])
F(14, '반대쪽도 똑같이. 손을 떼면 <b>두 면 사이가 약 16mm</b>에서 멈춤', ['pivot_hi'], pl + csp + ['cen_pin_l', 'cen_pin_r'], view=(.35, 1, .8), at=(C, PY + 20, LZ), half=52, labels=[('순간접착제 한 방울', (C + 68, CY + 11, LZ + 6))], dims=[((C - 8, CY + 5, LZ), (C + 8, CY + 5, LZ), '16mm')])
# ================= 15~18 =================
hiall = ['pivot_hi'] + pl + csp + ['cen_pin_l', 'cen_pin_r']
F(15, '위 피벗 윗면 홈 4곳에 <b>M4 너트</b> 넣기', hiall, mv(nl('hi'), (0, 24, 0)), view=(.6, 1, .9), at=(99, PY + 18, 341), half=62, labels=[('M4 너트 4개', (158, PY + 34, 356))])
F(15, '레버봉에 꿰어 내려 <b>볼을 덮기</b>', tight(44), mv(hiall, (0, 55, 0)), **topv, at=(99, 275, 341), half=88, labels=[('위 피벗 (54)', (150, 306, 366)), ('볼', (112, 246, 345))], arrows=[((60, 300, 395), (60, 262, 395))])
F(15, '양쪽 벽 바깥에서 <b>M4×30 네 개</b>', tight(44), hiall + [(b, (-26 if b[5] == '0' else 26, 0, 0)) for b in bl('hi')], **topv, at=(99, 245, 341), half=106, labels=[('M4×30', (208, PY + 9, 356)), ('M4×30', (-10, PY + 9, 356))])
s1 = tx.spring_spacer()[1]; lk = PY + tx.LOCK_RHO - 8.5; spring('sp16', 'y', (C, s1, LZ), lk - s1); spring('sp16f', 'y', (C, s1, LZ), 25)
bb = P['lock_collar'].bounding_box(); bolt('b16', 3, 12, (C - 3, (bb[1] + bb[4]) / 2, LZ + 8.5), 'x', 1)
g16 = [n for n in tight(45) if n not in ('cen_piston_l', 'cen_piston_r')] + pl
F(16, '레버봉에 <b>스페이서 → 큰 스프링 → 잠금 칼라</b> 순서로', g16, [('spring_spacer', (0, 14, 0)), ('sp16f', (0, 22, 0)), ('lock_collar', (0, 34, 0))], **topv, at=(99, 298, 341), half=70, labels=[('잠금 칼라 (59)', (112, 346, 341)), ('큰 스프링', (108, 320, 341)), ('스페이서 (58), 깎인 쪽이 아래', (107, 290, 341))], arrows=[((130, 345, 341), (130, 290, 341))])
cc = [cut(n, 'z', LZ, '<') for n in ('pivot_hi', 'pivot_lo', 'cage')] + [cut(('ball_u', tx.ball_half(True)), 'z', LZ, '<'), cut(('ball_d', tx.ball_half(False)), 'z', LZ, '<'), 'rod']
F(16, '스페이서로 <b>두 피스톤 사이를 벌리며</b> 볼에 닿게 (자른 그림)', cc + pl, [cut('spring_spacer', 'z', LZ, '<'), 'sp16', cut('lock_collar', 'z', LZ, '<')], view=(.1, .15, 1), at=(99, 278, 341), half=44, labels=[('피스톤', (91, CY, 345)), ('스페이서가 볼에 닿음', (106, 253, 341), 'g'), ('잠금 칼라', (112, 311, 341))])
F(16, '스프링 길이를 <b>22mm</b>로 누르고 칼라의 M3×12 조이기', g16, ['spring_spacer', 'sp16', 'lock_collar', ('b16', (-24, 0, 0))], view=(.3, .35, 1.1), at=(99, 296, 341), half=36, labels=[('M3×12', (78, 311, 350))], dims=[((C + 12, s1, LZ + 5), (C + 12, lk, LZ + 5), '22mm')])
for i, x in enumerate((22, 176)):
    for j, z in enumerate((318, 354)): bolt(f'b17_{i}{j}', 4, 30, (x, tx.GATE_Y + 4, z), 'y', -1); nut(f'n17_{i}{j}', 4, (x, tx.GATE_Y - 4 - 15.3, z), 'y')
b17 = [f'b17_{i}{j}' for i in (0, 1) for j in (0, 1)]; n17 = [f'n17_{i}{j}' for i in (0, 1) for j in (0, 1)]; g17 = [n for n in tight(46) if n not in ('cen_piston_l', 'cen_piston_r')] + pl + ['sp16']
F(17, '벽 바깥 홈 4곳에 <b>M4 너트</b> 밀어 넣기', g17, [(n, (-20 if n[4] == '0' else 20, 0, 0)) for n in n17], **topv, at=(99, 290, 341), half=106, labels=[('M4 너트', (196, 300, 354)), ('M4 너트', (2, 300, 354))])
F(17, '게이트를 레버봉에 꿰어 내리기. <b>오목한 면이 아래</b>', g17, [('gate', (0, 58, 0))], **topv, at=(99, 315, 341), half=100, labels=[('게이트 (60)', (170, 380, 366)), ('H 모양 길', (99, 382, 350))], arrows=[((99, 372, 395), (99, 335, 395))])
F(17, '위에서 <b>M4×30 네 개</b>. <b>후진(R) 칸이 레버 쪽 오른쪽</b>', g17, ['gate'] + mv(b17, (0, 30, 0)), view=(.35, 1.3, 1), at=(99, 325, 341), half=92, labels=[('M4×30', (176, 356, 354)), ('여기가 후진 칸', (C + (C - 79) * 84 / 45, 324, LZ + 15), 'g')])
g18 = [n for n in tight(47) if n not in ('cen_piston_l', 'cen_piston_r')] + pl + ['sp16']; E('ep_kn', tx.along_y(tube(6.3, 5.9, 14)).translate([C, tx.ROD_Y0 + tx.ROD_LEN - 14.2, LZ]))
F(18, '레버봉 끝 <b>14mm</b>에 에폭시 (급하면 테이프)', g18, [('knob', (0, 38, 0)), 'ep_kn'], **topv, at=(99, 370, 341), half=62, labels=[('손잡이 (61)', (115, 405, 341)), ('에폭시', (105, 362, 341), 'g')], arrows=[((128, 408, 341), (128, 375, 341))])
F(18, '끝까지 끼우고 굳히기. <b>레버 부분 완성</b>', g18, ['knob'], **topv, at=(99, 270, 341), half=125)
# ================= 19 =================
allg = [n for n in ctx(48) if n not in ('cen_piston_l', 'cen_piston_r')] + pl + ['sp16']
F(19, '톱니, 레일, 슬리브 홈에 <b>PTFE 그리스를 얇게</b>', allg, [n for n in allg if n.startswith('gout_')], view=(1.2, .7, .6), at=(110, 130, 150), half=125, labels=[('톱니', (150, 95, 215)), ('레일', (119, 174, 200)), ('슬리브 홈', (140, 100, 145))])
F(19, '입력축을 손으로 돌리며 레버로 <b>1단부터 5단, 후진</b>', allg, ['shaft_in'], view=(-1, .6, -.9), at=(60, 150, 60), half=185, labels=[('이 축(입력축)을 돌리기', (0, 85, -110), 'g'), ('출력축', (99, 85, -25)), ('레버', (99, 370, 341))])
# ================= 20 허브+와셔 =================
hub, wsh = P['cl_hub'], P['cl_washer']; E('ep_h', tube(12, 8.6, .8, -57.2).translate([0, H, 0]))
F(20, '허브 <b>굵은 쪽 어깨</b>에 에폭시를 얇게', [], ['cl_hub', ('cl_washer', (0, 0, -26)), E('ep_hub', tube(10.6, 8.7, .5, -57.4).translate([0, H, 0]))], view=MOT, at=(0, H, -70), half=36, labels=[('강철 와셔 M16', (-20, H, -86)), ('허브의 가는 목', (0, H + 8, -59)), ('에폭시', (-9.5, H, -57.4), 'g')], arrows=[((10, H + 38, -92), (10, H + 38, -62))])
F(20, '와셔를 끼워 <b>어깨에 딱 붙이고</b> 굳히기', [], ['cl_hub', 'cl_washer'], view=MOT, at=(0, H, -57), half=32, labels=[('가운데 구멍에는 묻으면 안 됨', (0, H, -60), 'r')])
F(20, '옆에서 본 모습. 와셔가 <b>기울지 않게</b>', [], ['cl_hub', 'cl_washer'], view=(1, .08, 0), at=(0, H, -55), half=30, labels=[('굵은 쪽', (0, H + 9, -52)), ('와셔', (0, H + 24, -58.5))])
# ================= 21 육각 슬리브 =================
sh = ['plate_A', 'shaft_in', 'shaft_out', 'collar_A_0', 'collar_A_99', 'pspacer_A_0', 'pspacer_A_99', 'foot_A_-12', 'foot_A_165', 'shaft_idler', 'brg_A_0', 'brg_A_99', 'gin_R', 'gout_R', 'g_idler']; ZE = tx.Z_SHAFT_IN_END; zs = ZE + 63.5
put('mark', tube(6.15, 5.9, .8, zs - .4).translate([0, H, 0])); E('ep_sl', tube(6.2, 5.9, 4, zs).translate([0, H, 0]))
side = dict(view=(-1, .25, -.18), at=(0, H, -66))
F(21, '입력축 끝에서 <b>63.5mm</b>를 재서 유성펜으로 표시', sh, ['mark'], **side, half=45, labels=[('표시', (0, H + 6, zs)), ('입력축 끝', (0, H, ZE)), ('끝판 A', (-10, H + 30, -15))], dims=[((0, H + 14, ZE), (0, H + 14, zs), '63.5mm')])
F(21, '에폭시 없이 먼저 끼워 보고, <b>표시 안쪽(끝판 쪽) 4mm</b>에만 에폭시', sh, [('cl_sleeve', (0, 0, -42)), 'ep_sl', 'mark'], **side, half=45, labels=[('육각 슬리브 (74b)', (0, H + 7, zs - 40)), ('에폭시', (0, H + 6, zs + 2), 'g')], arrows=[((0, H + 16, zs - 38), (0, H + 16, zs - 8))])
F(21, '슬리브 끝을 표시에 맞추고 굳히기. <b>4분 안에</b>', sh, ['cl_sleeve'], view=MOT, at=(0, H, -66), half=48, labels=[('바깥 육각면에는 묻으면 안 됨', (0, H + 7, -52), 'r')])
# ================= 22~24 =================
rp = lambda r, a: (r * math.cos(math.radians(a)), H + r * math.sin(math.radians(a)))
for i, a in enumerate(tx.STANDOFF_A): x, y = rp(tx.CL_STANDOFF_R, a); nut(f'n22_{i}', 4, (x, y, tx.Z_BACK[1] - 1.7), 'z')
n22 = [f'n22_{i}' for i in range(3)]; BK = (.7, .55, 1.0)
F(22, '육각 홈이 있는 면에 <b>M4 너트 3개</b>', ['cl_back'], mv(n22, (0, 0, 20)), view=BK, at=(0, H, -45), half=58, labels=[('M4 너트 3개', (*rp(44, 105), -30)), ('뒷판 (71)', (-35, H - 30, -48))])
F(22, '<b>반대쪽 면</b>에 코르크 링을 순간접착제로', ['cl_back'], [('cl_cork_b', (0, 0, -26))], view=MOT, at=(0, H, -62), half=58, labels=[('코르크 링', (-22, H, -83)), ('구멍과 가운데 맞추기', (0, H + 14, -55), 'g')], arrows=[((-38, H + 20, -85), (-38, H + 20, -58))])
F(23, '<b>스프링 자리가 없는 매끈한 면</b>에 순간접착제', ['cl_press'], [('cl_cork_p', (0, 0, 26))], view=BK, at=(0, H, -56), half=58, labels=[('코르크 링', (22, H, -35)), ('압력판 (72)', (-50, H - 3, -62))], arrows=[((38, H + 20, -34), (38, H + 20, -60))])
F(23, '가운데 구멍에 맞춰 붙이기', ['cl_press'], ['cl_cork_p'], view=BK, at=(0, H, -62), half=56, labels=[('코르크 링', (18, H + 12, -60))])
pn = [f'cpl_pin{i}' for i in range(6)]; aj = [f'cl_adj{i}' for i in range(3)]; cu = [f'cl_cup{i}' for i in range(3)]; zn = tx.Z_FRONT[0] + 1.5 + 2.15
for i, a in enumerate(tx.SPRING_A):
    x, y = rp(tx.CL_SPRING_R, a); put(f'n24_{i}', (ext(hexagon(8), 4, -2) - cyl(2.5, 6, -3)).rotate([0, 0, a]).translate([x, y, zn])); bolt(f'b24_{i}', 5, 10, (x, y, tx.Z_FRONT[0]), 'z', 1)
n24 = [(f'n24_{i}', (30 * math.cos(math.radians(a)), 30 * math.sin(math.radians(a)), 0)) for i, a in enumerate(tx.SPRING_A)]
F(24, '가운데에 <b>베어링 6001</b>, 옆 둘레 홈에 <b>M5 너트 3개</b>', ['cl_front'], [('cl_pilot', (0, 0, -26))] + n24, view=MOT, at=(0, H, -108), half=66, labels=[('베어링 6001', (-14, H, -132)), ('M5 너트', (*rp(62, 165), zn)), ('앞판 (70)', (20, H - 40, -108))])
F(24, '작은 구멍 6개에 <b>핀 Ø5×40</b>. 인두로 데워 <b>25mm 남게</b>', ['cl_front', 'cl_pilot'] + [f'n24_{i}' for i in range(3)], pn, view=MOT, at=(0, H, -112), half=60, labels=[('핀 6개', (*rp(18.4, 135), -133))], dims=[((*rp(22, 15), -108), (*rp(22, 15), -133), '25mm')])
F(24, '<b>M5×10 세 개</b>를 머리가 닿을 때까지 끝까지', ['cl_front', 'cl_pilot'] + pn + [f'n24_{i}' for i in range(3)], [(f'b24_{i}', (0, 0, -24)) for i in range(3)], view=MOT, at=(0, H, -115), half=60, labels=[('M5×10', (*rp(30, 165), -135)), ('더 긴 나사는 쓰지 않기', (*rp(30, 45), -135), 'r')])
F(24, '뒤집어서 큰 홈 3개에 <b>스프링 컵</b>. 막힌 쪽이 나사 쪽', ['cl_front'], mv(cu, (0, 0, 26)), view=BK, at=(0, H, -88), half=60, labels=[('스프링 컵 (79)', (*rp(30, 45), -58))], arrows=[((*rp(52, 45), -60), (*rp(52, 45), -88))])
# ================= 25 받침 =================
zr0, zr1 = tx.Z_RISER; zf = tx.Z_GEARHEAD_FRONT; nz = []
for i, s in enumerate((-1, 1)):
    for j, dz in enumerate(tx.MOTOR_FOOT_Z): nz.append(nut(f'n25_{i}{j}', 6, (s * 64, 5, zf - dz), 'y')); bolt(f'b25_{i}{j}', 6, 25, (s * 64, tx.RISER_H + 9, zf - dz), 'y', -1)
w25 = [wood(f'w25_{i}', (x, 5, z)) for i, (x, z) in enumerate(((-79, zr0 + 6), (79, zr0 + 6), (-79, zr1 - 6), (79, zr1 - 6)))]
F(25, '받침을 뒤집어 밑면 긴 홈 4곳에 <b>M6 너트</b>', ['m_riser'], mv(nz, (0, -26, 0)), view=(-.7, -1, -.8), at=(0, 5, -191), half=78, labels=[('M6 너트 4개', (-64, -21, zf - 17)), ('모터 받침 (45) 밑면', (0, 0, -200))])
F(25, '그대로 엎어 MDF에. 입력축 <b>바로 아래</b>, 끝판 A에서 <b>124mm</b>', sh + ['mdf', 'cl_sleeve'], ['m_riser'], view=(-1, 1.05, -.8), at=(10, 40, -125), half=125, labels=[('모터 받침', (-60, 19, -225)), ('입력축', (0, H, -110)), ('끝판 A', (120, 180, -15))], dims=[((-85, 1, zr1), (-85, 1, A0), '124mm')])
F(25, '<b>목재나사 4×16 네 개</b>로 고정', ['mdf', 'm_riser'], [(n, (0, 34, 0)) for n in w25], view=(-1, 1.05, -.8), at=(0, 15, -191), half=85, labels=[('목재나사 4×16', (-79, 42, zr0 + 6))])
# ================= 26 스프로킷 =================
F(26, '감속기 축에 <b>스프로킷</b> 끼우기', ['m_body', 'm_bracket', 'm_shaft'], [('m_sprocket', (0, 0, 30))], view=BK, at=(0, H, -170), half=88, labels=[('스프로킷 (키트)', (10, H + 14, -100)), ('감속기 축', (0, H + 6, -120)), ('브래킷 앞판', (50, H + 50, -142))])
F(26, '스프로킷 바깥면을 앞판에서 <b>15mm</b>에 맞추고 멈춤나사', ['m_body', 'm_bracket', 'm_shaft'], ['m_sprocket'], view=(1, .1, .05), at=(0, H, -136), half=48, labels=[('축 끝', (0, H, -119)), ('브래킷 앞판', (56, H + 40, -146))], dims=[((56, H + 28, -142), (56, H + 28, -127), '15mm')])
# ================= 27~31 클러치 =================
bs = sh + ['cl_sleeve']; bk = ['cl_back', 'cl_cork_b'] + n22; hb = ['cl_hub', 'cl_washer']; pr = ['cl_press', 'cl_cork_p']; spn = [f'cl_spring{i}' for i in range(3)]; so = [f'cl_standoff{i}' for i in range(3)]
fr = ['cl_front', 'cl_pilot'] + pn + aj + cu; bt = [f'cl_bolt{i}' for i in range(3)]; cv = dict(view=(-1, .5, -.75)); up_ = H + 56
F(27, '뒷판을 입력축에 끼우기. <b>코르크가 모터 쪽</b>', bs, mv(bk, (0, 0, -50)), **cv, at=(0, H, -72), half=68, labels=[('코르크 = 모터 쪽', (-20, H + 5, -107), 'g'), ('육각 슬리브', (0, H + 7, -52)), ('끝판 A', (-20, H + 60, -15))], arrows=[((-20, up_, -104), (-20, up_, -62))])
F(27, '슬리브를 지나 <b>끝판 쪽으로</b> 밀어 두기', bs, bk, **cv, at=(0, H, -66), half=62, labels=[('슬리브가 가운데 구멍 안에', (0, H + 7, -54), 'g')])
F(28, '허브(와셔 붙인 것)를 <b>굵은 쪽부터</b> 끼우기', bs + bk, mv(hb, (0, 0, -40)), **cv, at=(0, H, -76), half=60, labels=[('굵은 쪽이 끝판 쪽', (-8, H + 9, -92), 'g'), ('와셔', (-25, H, -98)), ('접착제 없음', (0, H - 6, -103), 'r')], arrows=[((-10, H + 38, -100), (-10, H + 38, -64))])
F(28, '육각을 맞춰 와셔가 <b>코르크에 닿을 때까지</b>', bs + bk, hb, **cv, at=(0, H, -66), half=56, labels=[('손으로 앞뒤로 움직여야 정상', (0, H + 25, -60), 'g')])
F(29, '압력판을 끼우기. <b>코르크가 와셔 쪽</b>, 스프링 자리가 모터 쪽', bs + bk + hb, mv(pr, (0, 0, -40)), **cv, at=(0, H, -78), half=64, labels=[('압력판 (72)', (-45, H, -106)), ('스프링 자리 3곳', (*rp(30, 165), -110)), ('둘레 홈 = 기둥 자리', (*rp(46, 105), -110))], arrows=[((-20, up_, -108), (-20, up_, -72))])
F(29, '<b>큰 스프링 3개</b>를 동그란 자리에, <b>기둥 3개</b>를 둘레 홈에', bs + bk + hb + pr, mv(spn, (0, 0, -26)) + mv(so, (0, 0, -26)), **cv, at=(0, H, -88), half=62, labels=[('큰 스프링', (*rp(34, 165), -105)), ('기둥 (73)', (*rp(47, 105), -112))])
F(30, '앞판을 덮기. 컵이 <b>스프링에</b>, 구멍이 <b>기둥에</b> 맞게', bs + bk + hb + pr + spn + so, mv(fr, (0, 0, -44)), **cv, at=(0, H, -104), half=72, labels=[('앞판 (핀이 모터 쪽)', (-50, H, -145)), ('스프링 3개', (*rp(34, 165), -84)), ('기둥 3개', (*rp(47, 105), -84))], arrows=[((-20, up_, -146), (-20, up_, -100))])
F(30, '<b>M4×60 세 개</b>를 앞판 → 기둥 → 뒷판 너트까지. 번갈아 조금씩', bs + bk + hb + pr + spn + so + fr, mv(bt, (0, 0, -58)), **cv, at=(0, H, -105), half=78, labels=[('M4×60', (*rp(44, 105), -160)), ('M4×60', (*rp(44, 225), -160))])
cl = bk + hb + pr + spn + so + fr + bt; bolt('b31', 3, 12, (-3, H + 8.5, ZE + 4), 'x', 1)
F(30, '옆에서 확인: 와셔가 <b>두 코르크 사이에 꽉</b> 끼어 있기', bs, cl, view=(-1, .03, 0), at=(0, H, -76), half=52, labels=[('와셔', (-25, H, -58.5), 'g'), ('뒷판', (-50, H + 20, -52)), ('압력판', (-50, H + 20, -66)), ('앞판', (-50, H + 20, -100))])
F(31, '축 끝에 <b>얇은 와셔(79b) → 끝 칼라(35)</b>', bs + cl, [('cl_endsp', (0, 0, -34)), ('cl_endcollar', (0, 0, -42))], view=(-.8, .55, -1), at=(0, H, -122), half=52, labels=[('얇은 와셔', (-7, H, -142)), ('끝 칼라', (-12, H, -157)), ('축 끝', (0, H, ZE))], arrows=[((-26, H + 24, -156), (-26, H + 24, -122))])
F(31, '칼라 바깥면을 <b>축 끝과 같은 면</b>에 맞추고 M3×12', bs + cl, ['cl_endsp', 'cl_endcollar', ('b31', (-22, 0, 0))], view=(-.8, .55, -1), at=(0, H, -112), half=40, labels=[('같은 면', (0, H - 6, ZE), 'g'), ('M3×12', (-24, H + 8.5, ZE + 4))])
# ================= 32 모터 =================
mt = ['m_body', 'm_bracket', 'm_shaft', 'm_sprocket']; b25 = [n for n in done if n.startswith('b25_')]; al = bs + cl + ['cl_endsp', 'cl_endcollar', 'mdf', 'm_riser']
F(32, '모터를 받침 <b>뒤쪽</b>에 올리고 M6×25 네 개를 <b>헐겁게</b>', al, mv(mt, (0, 0, -30)) + [(b, (0, 30, -30)) for b in b25], view=(-1, .8, -.6), at=(0, 70, -160), half=170, labels=[('M6×25 네 개', (-64, 60, zf - 87)), ('모터', (-45, 140, -300)), ('클러치', (-40, H + 35, -100))])
F(32, '앞으로 밀어 <b>스프로킷 이 사이에 핀 6개</b>가 들어가게', al, mv(mt, (0, 0, -14)), view=(-1, .45, -.25), at=(0, H, -132), half=52, labels=[('핀 6개', (-16, H + 12, -128)), ('스프로킷', (-14, H, -144))], arrows=[((-30, H + 48, -160), (-30, H + 48, -130))])
F(32, '끝까지 밀고 조이기. 볼트 끝과 앞판 사이 <b>4mm 틈</b>', al, mt + b25, view=(-1, .12, 0), at=(0, H, -125), half=56, labels=[('다 조이기', (-73, 30, zf - 40)), ('앞판', (-50, H, -100))], dims=[((-37, H + 37, -112), (-37, H + 37, -108), '4mm')])
# ================= 33: 링 없이 조립된 슬리브 고치기 (설명서에는 안 들어감) =================
import ring_pad
zc = tx.SLEEVE_Z['34']; G2 = tx.GROOVE_W / 2; BR = lambda k: (tx.BOLT_R * math.cos(math.radians(30 + 120 * k)), tx.BOLT_R * math.sin(math.radians(30 + 120 * k)))
for nm, g in (('cl', 0), ('op', G2)):
    put(f'fx_a_{nm}', tx.sleeve_half().translate([C, H, zc + g])); put(f'fx_b_{nm}', tx.sleeve_half().rotate([180, 0, 0]).rotate([0, 0, 60]).translate([C, H, zc - g]))
for k in range(3):
    x, y = BR(k); put(f'fx_p{k}', ring_pad.pad().rotate([0, 0, 30 + 120 * k]).translate([C, H, zc - G2]))
    for nm, zh in (('cl', zc + tx.SLV_HALF - 4), ('ls', zc + G2 + tx.SLV_HALF - 4)): bolt(f'b33{nm}{k}', 3, 20, (C + x, H + y, zh), 'z', -1)
key = (ext(hexagon(2.5), 18, 0) + ext(hexagon(2.5), 56, 0).rotate([-90, 0, 0]).translate([0, 0, 17])); x, y = BR(0); put('b33key', key.translate([C + x, H + y, zc + tx.SLV_HALF - 2.5]))
g33 = [n for n in P if n.startswith('gout_3')] + ['hub_34', 'shaft_out']; g33 = [n for n in g33 if n in done]; fv = dict(view=(1, .55, .95), at=(C, H, zc + 2), half=62)
b33 = lambda nm: [f'b33{nm}{k}' for k in range(3)]
gb = [n for n in P if n.startswith('gout_') and P[n].bounding_box()[5] < zc and P[n].bounding_box()[5] > zc - 30]
base33 = gb + ['hub_34', 'shaft_out']
F(33, '지금은 두 판이 딱 붙어 있음. <b>M3 나사 3개</b>를 번갈아 조금씩, 모두 <b>13바퀴</b> 풀기', base33 + ['fx_a_cl', 'fx_b_cl'], b33('cl') + ['b33key'], **fv, labels=[('2.5mm 육각렌치', (C + x, H + y + 40, zc + 24)), ('틈이 없음', (C + 44, H, zc), 'r'), ('앞쪽 기어는 안 그렸음', (C, H - 60, zc + 20), 'n')])
F(33, '두 판을 양쪽으로 벌리기. <b>6.6mm</b> 틈이 생김', base33, ['fx_a_op', 'fx_b_op'] + b33('ls'), view=(1, .35, .5), at=(C, H, zc + 2), half=56, labels=[('나사는 빼지 않기', (C + x, H + y, zc + 16), 'r')], dims=[((C + 38, H - 24, zc - G2), (C + 38, H - 24, zc + G2), '6.6mm')])
F(33, '새로 뽑은 <b>조각 3개</b>를 바깥에서 밀어 넣기. <b>홈이 축 쪽</b>, 홈에 나사가 들어감', base33 + ['fx_b_op'] + b33('ls'), [(f'fx_p{k}', (24 * math.cos(math.radians(30 + 120 * k)), 24 * math.sin(math.radians(30 + 120 * k)), 0)) for k in range(3)], view=(.45, .4, 1), at=(C, H, zc), half=72, labels=[('홈이 축 쪽', (C + x * 1.75, H + y * 1.75, zc + 3), 'g'), ('앞판은 안 그렸음', (C + 40, H - 58, zc), 'n')], arrows=[((C + 74, H + 60, zc + 3), (C + 56, H + 44, zc + 3))])
F(33, '나사 3개를 번갈아 다시 조이기. 가운데에 <b>포크가 들어갈 홈</b>이 생김', base33, ['fx_a_op', 'fx_b_op'] + [f'fx_p{k}' for k in range(3)] + b33('ls'), view=(1, .35, .5), at=(C, H, zc + 2), half=56, labels=[('포크 자리', (C + 37, H + 4, zc), 'g')], dims=[((C + 40, H - 30, zc - 12.5), (C + 40, H - 30, zc + 12.5), '25mm')])
# ================= 34: 나사를 못 풀 때, 톱으로 가른 뒤 에폭시 =================
half_a = tx.sleeve_half() - boxm(-90, 90, -90, 90, -1, .5); half_b = (tx.sleeve_half() - boxm(-90, 90, -90, 90, -1, .5)).rotate([180, 0, 0])
G4 = G2 - .5
for nm, g in (('cl', 0), ('op', G4)):
    put(f'fy_a_{nm}', half_a.translate([C, H, zc + g])); put(f'fy_b_{nm}', half_b.rotate([0, 0, 60 if nm == 'op' else 0]).translate([C, H, zc - g]))
stub = sum((tx.along_x(cyl(.01, .01, 0)) for _ in range(0)), cyl(1.5, 9, -9).translate([*BR(0), 0]) + cyl(1.5, 9, -9).translate([*BR(1), 0]) + cyl(1.5, 9, -9).translate([*BR(2), 0]))
put('b34stub', stub.translate([C, H, zc - G4 - .5])); put('b34stub2', stub.rotate([0, 0, 60]).translate([C, H, zc - .3]))
blade = boxm(C - 125, C + 125, H + 33, H + 45, zc - .5, zc + .5) + boxm(C - 125, C - 119, H + 33, H + 105, zc - 4, zc + 4) + boxm(C + 119, C + 125, H + 33, H + 105, zc - 4, zc + 4) + boxm(C - 125, C + 125, H + 99, H + 107, zc - 4, zc + 4)
put('b34saw', blade.translate([0, 9, 0]))
for k in range(3):
    c_ = tx.cyl(33, 7.4, -.4) - tx.cyl(26, 9, -1); put(f'ep_34_{k}', ((c_ ^ ring_pad.pad().rotate([0, 0, 0]).scale([1, 1, 1.13]).translate([0, 0, -.4]))).rotate([0, 0, 30 + 120 * k]).translate([C, H, zc - G2]))
F(34, '레일 봉을 빼고, 두 판이 붙은 <b>가운데 선</b>을 쇠톱으로 자르기. 나사까지 잘림', base33, ['fy_a_cl', 'fy_b_cl', 'b34saw'], view=(.55, .5, 1), at=(C, H + 28, zc), half=100, labels=[('쇠톱', (C - 60, H + 48, zc)), ('두 판이 붙은 선', (C + 38, H + 22, zc), 'g'), ('앞쪽 기어는 안 그렸음', (C + 50, H - 60, zc), 'n')])
F(34, '깊이 <b>22mm</b>에서 멈추기. 축을 돌려 가며 <b>나사 3곳</b>에서 반복', base33 + ['fy_b_cl'], ['b34stub2', ('b34saw', (0, -20, 0))], view=(0, .02, 1), up='y', at=(C, H + 4, zc), half=52, labels=[('나사', (C + x, H - y, zc), 'g'), ('나사', (C - x, H - y, zc), 'g'), ('허브는 자르면 안 됨', (C - 10, H + 12, zc + 20), 'r')], dims=[((C - 48, H + 44, zc), (C - 48, H + 22, zc), '22mm')])
F(34, '두 판을 벌리고 <b>조각 3개</b>를 밀어 넣기. 조각 <b>양쪽 면 가운데</b>에 에폭시', base33 + ['fy_b_op', 'b34stub'], [x_ for k in range(3) for x_ in ((f'fx_p{k}', (24 * math.cos(math.radians(30 + 120 * k)), 24 * math.sin(math.radians(30 + 120 * k)), 0)), (f'ep_34_{k}', (24 * math.cos(math.radians(30 + 120 * k)), 24 * math.sin(math.radians(30 + 120 * k)), 0)))], view=(.45, .4, 1), at=(C, H, zc), half=72, labels=[('에폭시', (C + 46, H + 27, zc + 4), 'g'), ('허브에 묻으면 안 됨', (C - 12, H + 8, zc + 20), 'r')], arrows=[((C + 74, H + 60, zc + 3), (C + 56, H + 44, zc + 3))])
F(34, '두 판을 <b>5분 꾹</b> 누르고 1시간 두기. 허브 위에서 <b>앞뒤로 밀리면</b> 성공', base33, ['fy_a_op', 'fy_b_op'] + [f'fx_p{k}' for k in range(3)], view=(1, .35, .5), at=(C, H, zc + 2), half=56, labels=[('포크 자리', (C + 37, H + 4, zc), 'g')], dims=[((C + 40, H - 30, zc - 12), (C + 40, H - 30, zc + 12), '약 24mm')])
json.dump(FR, open(os.path.join(HERE, 'web', 'frames.json'), 'w')); print(len(FR), 'steps', sum(map(len, FR.values())), 'frames', len(done), 'parts')
