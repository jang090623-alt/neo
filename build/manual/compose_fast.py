"""학술제 설명서 2종: 노트북(320x180 가로) manual_laptop.html, 휴대폰(90x160 세로) manual_fast.html. 그림은 frames.py + render_frames.js 결과(img/f_NN_K.jpg)."""
import os, json, html, unicodedata
import compose_phone as P                       # 휴대폰 CSS·아이콘
HERE = P.HERE; E = html.escape; S = {s['n']: s for s in P.S}
FR = json.load(open(os.path.join(HERE, 'web', 'frames.json'))); PX = json.load(open(os.path.join(HERE, 'frames_px.json')))
C1, C2, RED = '#16a34a', '#2563eb', '#dc2626'
# 번호: (옛 단계, 제목, 주의, 확인)
ST = {1: (42, '피스톤 2개 붙이기', '벽 구멍에 에폭시가 묻으면 피스톤이 굳어 붙어 레버가 옆으로 안 움직임', '굳은 뒤 밀어서 양쪽 다 움직이면 통과. 안 움직이면 다음 쪽대로'),
 2: (40, '레버봉에 핑거 붙이기', '아직 기어박스에 넣지 않기. 12번에서 넣음', ''),
 3: (29, '끝판 B 덮기', '', '두 축이 베어링 밖으로 나오면 통과'),
 4: (30, '축 끝에 칼라 달기', '칼라가 끝판을 누르면 축이 뻑뻑해짐', '손으로 축을 돌려 부드러우면 통과'),
 5: (33, '받침 달고 MDF에 고정', '어제 설명서의 200mm는 틀린 값. 350mm가 맞음', '기어박스가 흔들리지 않으면 통과'),
 6: (34, '포크 자리 확인하고 걸기', '7번(통 채우기)을 책상에서 먼저 하고 걸면 더 쉬움', ''),
 7: (35, '포크 통 채우기', '쇠 와셔(바깥 8mm)가 아니라 3D프린터로 뽑은 와셔(바깥 18.6mm). 스프링이 튈 수 있으니 얼굴을 멀리', '구멍으로 6mm 봉이 들어가면 통과'),
 8: (36, '레일 끼우고 칼라 조이기', 'M3×10이 모자라면 M3×12도 됨. 끝이 1.5mm 나오니 나사 끝이 빈 쪽을 보게', '봉을 밀면 포크와 슬리브가 같이 움직이면 통과'),
 9: (37, '러그·스프링·구슬', '구슬과 스프링은 위에서, M3×8만 아래에서. 어제 설명서와 다름', '봉을 앞뒤로 밀 때 딸깍 걸리면 통과'),
 10: (38, '잠금판 올리기', '', ''),
 11: (39, '아래 피벗 달기', '', ''),
 12: (40, '레버봉 내리기', '핑거 에폭시가 다 굳은 뒤에', '레버 위쪽을 기울이면 러그가 움직이면 통과'),
 13: (41, '볼 끼우기', '', ''),
 14: (43, '가운데로 돌아오는 스프링', '스프링이 튀어나올 수 있으니 구멍을 얼굴 쪽으로 두지 않기. 시간이 없으면 빼도 변속은 됨(피스톤이 움직일 때만)', '면을 밀었다 놓으면 제자리로 돌아오면 통과'),
 15: (44, '위 피벗 덮기', '', '레버가 앞뒤·좌우로 기울면 통과'),
 16: (45, '스페이서·스프링·잠금 칼라', '', '레버를 누르면 내려갔다 올라오면 통과'),
 17: (46, '게이트 얹기', '', ''),
 18: (47, '손잡이', '', ''),
 19: (48, '그리스와 변속 시험', '베어링, 핀, 에폭시 자리에는 그리스를 바르지 않기', '단에 넣고 손을 떼도 그대로 있으면 통과'),
 20: (54, '허브에 와셔 붙이기', '', ''),
 21: (57, '육각 슬리브 붙이기', '에폭시가 4분이면 굳기 시작. 위치를 미리 맞춰 보고, 조금만 섞기', '굳은 뒤 허브가 육각 위에서 앞뒤로 미끄러지면 통과'),
 22: (53, '뒷판 준비', '', ''), 23: (55, '압력판 준비', '', ''),
 24: (56, '앞판 준비', '인두로 핀을 데울 때 화상 조심', '핀 6개가 똑바르고 25mm씩 나오면 통과'),
 25: (63, '모터 받침 고정', '너트는 MDF에 붙이기 전에 넣기. 붙이면 못 넣음', ''),
 26: (64, '모터에 스프로킷 달기', '', ''),
 27: (58, '뒷판 끼우기', '20번, 21번 에폭시가 다 굳은 뒤에', ''), 28: (59, '허브 끼우기', '접착제를 바르지 않기', '허브를 손으로 앞뒤로 움직일 수 있으면 통과'),
 29: (60, '압력판·스프링·기둥', '', ''), 30: (61, '앞판 덮고 조이기', '한 개씩 끝까지 말고 3개를 번갈아 조금씩', '와셔와 코르크 사이에 틈이 없으면 통과'),
 31: (62, '축 끝 칼라', '', ''), 32: (65, '모터 붙이기', '배터리는 빼 두기. 브래킷 볼트가 30mm보다 길게 나왔으면 앞판에 닿으니 먼저 재기', '입력축을 손으로 돌려 닿는 소리가 없으면 통과')}
DROP = {9: ['자석'], 12: ['에폭시', '57'], 2: []}
CALL = {12: [['핑거 붙인 레버봉', 1, 'rod:12:160']]}
GLUE = (1, 2, 18, 20, 21); T1 = range(1, 20); T2A = range(20, 27); T2B = range(27, 33); LAST = 32
def em(s): return sum(1 if unicodedata.east_asian_width(c) in 'WF' else .62 for c in s)
def fig(k, i, fs):
    """그림 + 이름표(가까운 옆 가장자리에 자동 배치). fs = 글자 크기(px, 그림 좌표)"""
    f = FR[str(k)][i]; id_ = f'f_{k:02d}_{i+1}'; q = PX[id_]; W, H = q['W'], q['H']; o = ''; col = dict(k='#111827', g=C1, r=RED, n='#111827'); bh = fs * 1.5
    for (a, b), d in zip(q['dims'], f['dims']):
        (x1, y1), (x2, y2) = a, b; L = max(1, ((x2-x1)**2 + (y2-y1)**2) ** .5); nx, ny = -(y2-y1) / L * 15, (x2-x1) / L * 15; w = em(d[2]) * fs * 1.1 + 18; mx, my = (x1+x2) / 2, (y1+y2) / 2
        vert = abs(y2-y1) > abs(x2-x1); tx_, ty = (mx + 14, my - bh/2) if vert else (mx - w/2, my - bh - 12)
        if L < 70 and not vert: ty = my - bh - 26
        o += f'<path d="M{x1},{y1} L{x2},{y2} M{x1-nx},{y1-ny} L{x1+nx},{y1+ny} M{x2-nx},{y2-ny} L{x2+nx},{y2+ny}" stroke="{RED}" stroke-width="6"/><rect x="{tx_}" y="{ty}" width="{w}" height="{bh}" rx="7" fill="{RED}"/><text x="{tx_+w/2}" y="{ty+bh*.72}" text-anchor="middle" font-size="{fs*1.1}" font-weight="800" fill="#fff">{E(d[2])}</text>'
    side = {'l': [], 'r': []}
    for p, l in zip(q['labels'], f['labels']): side['l' if p[0] < W / 2 else 'r'].append((p, l))
    if len(q['labels']) > 1 and not (side['l'] and side['r']) and len(q['labels']) > 4:
        s = 'l' if side['l'] else 'r'; it = sorted(side[s], key=lambda t: t[0][1]); side = {'l': it[::2], 'r': it[1::2]}
    for s, it in side.items():
        it.sort(key=lambda t: t[0][1]); ys = []
        for p, l in it: ys.append(max(p[1] - bh / 2 - fs * (2.4 if (W - p[0] if s == 'r' else p[0]) < em(l['t']) * fs + 70 else .9), 8, (ys[-1] + bh + 10) if ys else 8))
        over = (ys[-1] + bh + 8 - H) if ys else 0
        if over > 0:
            ys[-1] -= over
            for j in range(len(ys) - 2, -1, -1): ys[j] = min(ys[j], ys[j+1] - bh - 10)
        for (p, l), y in zip(it, ys):
            w = em(l['t']) * fs + 22
            if l['c'] == 'n': o += f'<text x="{p[0]}" y="{p[1]}" text-anchor="middle" font-size="{fs*1.2}" font-weight="800" fill="#374151">{E(l["t"])}</text>'; continue
            x = 8 if s == 'l' else W - w - 8; c = col[l['c']]; gap = 24
            x = max(8, min(x, p[0] - w - 60)) if s == 'l' and p[0] - w - 60 > 8 + W * .16 else x                   # 멀면 물체 쪽으로 당김
            ex = min(max(p[0], x), x + w) if x - 4 < p[0] < x + w + 4 else (x + w if p[0] > x + w else x)
            ey = y + bh / 2 if not (x - 4 < p[0] < x + w + 4) else (y + bh if p[1] > y + bh else y)
            o += f'<path d="M{ex},{ey} L{p[0]},{p[1]}" stroke="#fff" stroke-width="7"/><path d="M{ex},{ey} L{p[0]},{p[1]}" stroke="{c}" stroke-width="3.5"/><circle cx="{p[0]}" cy="{p[1]}" r="7" fill="{c}" stroke="#fff" stroke-width="2"/><rect x="{x}" y="{y}" width="{w}" height="{bh}" rx="7" fill="#fff" stroke="{c}" stroke-width="3"/><text x="{x+11}" y="{y+bh*.71}" font-size="{fs}" font-weight="700" fill="{c}">{E(l["t"])}</text>'
    return f'<svg class="fig" viewBox="0 0 {W} {H}" font-family="\'Noto Sans CJK KR\',sans-serif"><image href="img/{id_}.jpg" width="{W}" height="{H}"/>{o}</svg>'
def meta(k):
    old, title, warn, ok = ST[k]; goal, c = ('목표 1', C1) if k in T1 else ('목표 2', C2)
    call = CALL.get(k) or [q for q in S[old]['call'] if not any(q[0].startswith(d) for d in DROP.get(k, []))]
    it = ''.join(f'<div class="it"><img src="{P.icon(ic)}"><b>{"×" + str(q) if q else ""}</b>{E(lab)}</div>' for lab, q, ic in call)
    nt = (f'<div class="note">{E(warn)}</div>' if warn else '') + (f'<div class="tip">{E(ok)}</div>' if ok else '')
    return title, goal, c, it, nt
def split(n): return [range(0, 2), range(2, 4)] if n == 4 else [range(0, 3), range(3, 5)] if n == 5 else [range(n)]

# ---------------- 공통 내용 ----------------
ul = lambda xs: '<ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>'; ol = lambda xs: '<ol>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ol>'
box = lambda t, b, c: f'<div class="box" style="border-color:{c}"><b style="color:{c}">{t}</b>{b}</div>'
table = lambda rows, head=None: '<table>' + (('<tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>') if head else '') + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</table>'
def wiring():
    t = lambda x, y, s, z=30, c='#111827', a='middle': f'<text x="{x}" y="{y}" font-size="{z}" font-weight="700" fill="{c}" text-anchor="{a}">{s}</text>'
    bx = lambda x, y, w, h, s, sub='', f='#fff': f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{f}" stroke="#374151" stroke-width="3"/>' + t(x + w/2, y + h/2 + (-3 if sub else 11), s) + (t(x + w/2, y + h/2 + 29, sub, 23, '#4b5563') if sub else '')
    dot = lambda x, y, c: f'<circle cx="{x}" cy="{y}" r="13" fill="{c}" stroke="#fff" stroke-width="3"/>'
    r, k, b = f'fill="none" stroke="{RED}" stroke-width="12"', 'fill="none" stroke="#111827" stroke-width="12"', f'fill="none" stroke="{C2}" stroke-width="6"'
    return f'''<svg class="wire" viewBox="0 0 900 940" font-family="'Noto Sans CJK KR',sans-serif"><path d="M200,140 V510 H280 M620,510 H760 V690" {r}/><path d="M70,140 V745 H480" {k}/><path d="M360,590 V645 H70" fill="none" stroke="#111827" stroke-width="6"/>
<path d="M200,320 H380 M600,320 H680 V385 H540 V430" {b}/><path d="M580,800 V850 M760,800 V850" stroke="#6b7280" stroke-width="8"/>
{bx(30, 25, 300, 100, '12V 배터리', '', '#fef3c7')}{dot(70, 135, '#111827')}{dot(200, 135, RED)}{t(70, 112, '(−)', 26)}{t(200, 112, '(+)', 26, RED)}{bx(130, 195, 140, 70, '퓨즈 15A', '', '#ffedd5')}{dot(200, 320, C2)}
{bx(380, 280, 220, 80, '비상정지', 'NC 단자 2개', '#fee2e2')}{bx(280, 430, 340, 160, '릴레이 40A', '', '#dbeafe')}{dot(280, 510, RED)}{dot(620, 510, RED)}{dot(360, 590, '#111827')}{dot(540, 430, C2)}{t(300, 520, '30', 28, RED, 'start')}{t(602, 520, '87', 28, RED, 'end')}{t(360, 572, '86', 28)}{t(540, 466, '85', 28, C2)}
{bx(480, 690, 380, 110, '', '', '#dcfce7')}{t(670, 772, '키트 컨트롤러')}{dot(480, 745, '#111827')}{dot(760, 690, RED)}{t(500, 755, '(−)', 26, '#111827', 'start')}{t(790, 732, '(+)', 26, RED)}{bx(440, 850, 230, 75, '가속 페달', '키트 커넥터 그대로')}{bx(690, 850, 180, 75, '모터', '커넥터 그대로')}
{t(775, 610, '굵은 빨강', 24, RED, 'start')}{t(85, 440, '굵은 검정', 24, '#111827', 'start')}{t(290, 308, '가는 선', 22, C2)}{t(215, 632, '가는 검정', 22)}</svg>'''
def gatefig():
    t = lambda x, y, s, c=C1, z=64: f'<circle cx="{x}" cy="{y}" r="46" fill="{c}"/><text x="{x}" y="{y+z*.35}" font-size="{z}" font-weight="800" fill="#fff" text-anchor="middle">{s}</text>'
    n = lambda x, y, s: f'<text x="{x}" y="{y}" font-size="34" font-weight="700" fill="#111827" text-anchor="middle">{s}</text>'
    return f'''<svg class="gate" viewBox="0 0 700 620" font-family="'Noto Sans CJK KR',sans-serif"><path d="M150,140 V460 M350,140 V460 M550,140 V460 M150,300 H550" stroke="#9ca3af" stroke-width="44" stroke-linecap="round" fill="none"/>{t(150,140,'1')}{t(150,460,'2')}{t(350,140,'3')}{t(350,460,'4')}{t(550,140,'5')}{t(550,460,'R',RED)}{n(350,60,'↑ 앞 (모터 쪽)')}{n(350,565,'↓ 뒤 (운전자 쪽)')}{n(350,312,'중립')}</svg>'''
gears = [(k, f'{10*a/b:.1f}바퀴' + (' (반대로)' if k == '후진' else '')) for k, a, b in (('1단', 17, 49), ('2단', 22, 44), ('3단', 27, 39), ('4단', 31, 35), ('5단', 36, 30), ('후진', 17, 41))]
PLAN = (box('목표 1 · 꼭 완성 (1~19번)', '손으로 축을 돌리고 레버로 1~5단, 후진 변속. 이것만 돼도 전시할 수 있어.', C1) + box('목표 2 · 되면 추가 (20~32번)', '가속 페달을 밟아 모터로 돌리기. 19번 판과 22번 판이 있어야 해.', C2) + box('이번에 빼는 것', '센서, 아두이노, 표시 바퀴, 클러치 페달, 게임. 그래서 변속은 멈춘 뒤에 해.', '#6b7280'))
WHEN = table([('<b>23일 지금</b>', '19번 판을 꺼내 <b>20번, 21번 에폭시</b>. 프린터에는 <b>22번 판</b> (약 7시간 반)'), ('<b>23일 낮</b>', '1~19번 중 안 한 것 → <b>목표 1 완성</b>'), ('<b>23일 저녁</b>', '22~26번, 배선, 모터만 따로 시험'), ('<b>24일 아침</b>', '27~32번 → 모터로 시운전')]) + box('목표 2를 포기하는 기준', '24일 아침에 22번 판이 없거나 20번, 21번이 덜 굳었으면 <b>목표 1로 전시해.</b>', RED)
CHANGE = box('어제 설명서에서 틀렸던 곳', ul(['<b>5번:</b> 끝판 A는 모터 쪽 끝에서 200mm가 아니라 <b>350mm</b>. 200mm면 모터 받침이 판 밖으로 나가.', '<b>9번:</b> 쇠구슬과 작은 스프링은 <b>위에서</b> 넣어. 아래에서는 M3×8만.']), RED) + box('에폭시 (VT-146)', ul(['섞고 4분이면 굳기 시작해. 조금씩만 섞어.', '1시간이면 만질 수 있어. 완전히 굳는 시간은 확인하지 못했으니 힘 받는 곳은 최대한 오래 둬.']), C1)
FROZEN = ol(['피스톤 2개를 손으로 밀어 봐. 움직이면 이 쪽은 넘겨.', '안 움직이면 그대로 쓰면 안 돼. 레버가 가운데 줄에 갇혀서 <b>3단, 4단만</b> 들어가.', '가운데 빈 곳에서 피스톤 대를 <b>벽에 바짝 붙여</b> 니퍼나 톱으로 잘라. 양쪽 다.', '잘린 앞쪽 조각은 버려. 남은 대는 구멍에 그대로 둬도 돼.', '14번을 건너뛰고 15번으로 가. 레버가 가운데로 저절로 안 올 뿐, 변속은 돼.'])
DONE1 = ol(['중립에서 입력축을 돌려. 출력축은 안 돌아야 해.', '1단부터 5단까지 넣고 돌려. 출력축이 돌면 돼.', '후진은 레버를 <b>누르면서</b> 넣어. 출력축이 반대로 돌면 돼.', '안 들어가면 입력축을 조금 돌리면서 밀어.', '출력축 끝에 테이프로 깃발을 붙이면 잘 보여.'])
WIRE = ul(['굵은 선은 <b>1.5mm² 이상</b>.', '릴레이 선 색은 제품마다 달라. <b>단자 번호 30, 87, 85, 86</b>을 보고 연결해.', '비상정지는 평소에 이어져 있는 <b>NC</b> 단자를 써.', '배터리는 <b>맨 마지막</b>에 연결해.'])
MTEST = ol(['클러치에 끼우기 전에 책상에서 해. 모터를 단단히 고정해.', '비상정지를 눌러 놓고 배터리를 연결해.', '페달에서 발을 떼고 비상정지를 풀어. 딸깍 소리가 나고 모터는 <b>멈춰</b> 있어야 해.', '페달을 살짝 밟아. 천천히 돌면 돼.', '도는 중에 비상정지를 눌러. <b>바로 힘이 끊겨야</b> 해.', '배터리를 빼.'])
MSTOP = box('이러면 멈추기', ul(['페달을 뗐는데 돈다 → 배터리를 빼고 페달 커넥터 확인', '비상정지를 눌러도 돈다 → 배선이 틀림. 모터 전시 금지', '딸깍 소리가 없다 → NC 단자인지, 85번과 86번 선 확인']), RED)
RUN = ol(['중립에서 페달을 살짝. 입력축만 돌아야 해.', '페달을 떼고 <b>다 멈춘 뒤</b> 1단. 페달을 살짝 밟으면 출력축이 돌아.', '멈추고 2, 3, 4, 5단, 후진도 똑같이.', '안 들어가면 비상정지를 누르고, 출력축을 손으로 조금 돌리며 밀어.'])
RULE = box('꼭 지킬 것', ul(['변속은 <b>페달을 떼고 다 멈춘 뒤에만</b>', '출력축이 안 도는데 모터 소리가 나면 <b>바로 페달 떼기</b>', '비상정지를 풀기 전에 페달에서 발 떼기', '한 명은 비상정지에 손을 대고 있기']), RED)
FIX = table([('레버가 단에 안 들어감', '축을 손으로 조금 돌리면서 밀기'), ('3단, 4단만 들어감', '피스톤이 굳어 붙음 → 1번 뒤쪽 "피스톤이 안 움직이면"'), ('달리다 단이 빠짐', '그 기어의 핀이 짧음 → 인두로 데워 6mm 나오게'), ('중립인데 출력축이 돎', '핀이 7mm보다 김 → 줄로 갈기'), ('기어가 뻑뻑함', '끝 칼라를 0.2mm 띄워 다시 조이고 그리스'), ('레일만 밀리고 포크가 안 움직임', '레일 칼라의 M3를 더 조이기'), ('모터는 도는데 입력축이 안 돎', '육각 슬리브가 떨어짐 → 손으로 돌리는 전시로 바꾸기'), ('모터가 전혀 안 돎', '비상정지, 퓨즈, 배터리 (−) 순서로 확인')], ('증상', '할 일'))
SHOW = ol(['덮개가 없어서 손가락이 낄 수 있어. <b>상자나 줄로 막아</b> 손이 안 닿게 해.', '긴 머리, 목도리, 장갑은 기계에서 멀리.', '관람객에게는 <b>레버만</b> 맡기고 페달과 비상정지는 우리가 잡아.', '모터는 짧게 돌리고, 클러치가 뜨거우면 쉬어.', '쉴 때는 비상정지를 누르고 배터리를 빼.'])
BRING = box('챙길 것', '육각렌치 2.5, 3, 4 · 드라이버 · 여분 나사 · 그리스 · 순간접착제 · 테이프 · 퓨즈 · 충전한 배터리 · 멀티미터', C2) + box('한 문장 설명', '"기어 크기를 바꿔 물려서, 1단은 느리지만 힘이 세고 5단은 빠르지만 힘이 약해요."', C1)
half = lambda k, i, fs: f'<div class="cell">{fig(k, i, fs)}</div>'

# ---------------- 노트북 ----------------
LCSS = """@page{size:320mm 180mm;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'Noto Sans CJK KR',sans-serif;color:#111827}
.pg{width:320mm;height:180mm;position:relative;overflow:hidden;background:#f6f5f0;page-break-after:always;padding:7mm 10mm;display:flex;flex-direction:column}
.hd{display:flex;align-items:center;gap:4mm;height:13mm;flex:none}.hd .n{font-size:32pt;font-weight:800;line-height:1}.hd h1{font-size:20pt;margin:0;flex:1}.hd .s{font-size:10pt;color:#6b7280}.rep{background:#dc2626;color:#fff;font-weight:800;font-size:11pt;padding:1mm 3mm;border-radius:2mm}
.row{display:flex;gap:4mm;margin-top:3mm;justify-content:center}.cell{background:#fff;border-radius:2mm;overflow:hidden;flex:none}.fig{display:block;width:100%}
.cap{font-size:12.5pt;line-height:1.4;padding:2mm 3mm;display:flex;gap:2.5mm;min-height:16mm}.cap i{flex:none;width:8mm;height:8mm;border-radius:50%;color:#fff;font-style:normal;font-weight:800;text-align:center;line-height:8mm}
.ft{display:flex;gap:5mm;margin-top:auto;align-items:center;min-height:23mm}.call{display:flex;gap:2mm;flex:none}.it{width:21mm;background:#fff;border:.3mm solid #c9d5e6;border-radius:1.5mm;text-align:center;font-size:7pt;line-height:1.2;padding:1mm;height:23mm;overflow:hidden}.it img{width:11mm;height:11mm;object-fit:contain;display:block;margin:0 auto}.it b{display:block;font-size:9pt;color:#2563eb;line-height:1.1}
.nt{font-size:11.5pt;line-height:1.45;flex:1}.note{color:#b91c1c}.note:before{content:'주의 · ';font-weight:800}.tip{color:#1d4ed8}.tip:before{content:'확인 · ';font-weight:800}
.box{background:#fff;border-left:2mm solid;border-radius:2mm;padding:3.5mm 5mm;margin-bottom:4mm;font-size:13pt;line-height:1.5}.box>b:first-child{font-size:17pt;display:block}ul,ol{margin:1mm 0;padding-left:7mm;font-size:13.5pt;line-height:1.6}.box ul{font-size:12.5pt}li{margin-bottom:1.2mm}
table{border-collapse:collapse;width:100%;background:#fff;font-size:12.5pt;margin-bottom:4mm}td,th{border-bottom:.3mm solid #ddd8cc;padding:2mm 3mm;text-align:left;vertical-align:top}th{background:#ede9df}.two{display:flex;gap:8mm;margin-top:5mm;flex:1}.two>div{flex:1}.two ul,.two ol{font-size:16pt}.two .box,.two .box ul,.two table{font-size:15pt}.two h2{margin-top:3mm}td:first-child{white-space:nowrap}.wire{height:144mm;background:#fff;border-radius:2mm;display:block}.gate{width:100%;height:100mm;background:#fff;border-radius:2mm}h2{font-size:15pt;margin:0 0 2mm}"""
def lpage(t, a, b, c='#111827'): return f'<div class="pg"><div class="hd"><h1 style="color:{c}">{t}</h1></div><div class="two"><div>{a}</div><div>{b}</div></div></div>'
def lstep(k):
    title, goal, c, it, nt = meta(k); n = len(FR[str(k)]); sp = split(n); o = ''
    for pi, rg in enumerate(sp):
        W3 = 97 if PX[f'f_{k:02d}_{rg[0]+1}']['W'] == 780 else 147
        cells = ''.join(f'<div class="cell" style="width:{W3}mm">{fig(k, i, 27)}<div class="cap"><i style="background:{c}">{i+1}</i><span>{FR[str(k)][i]["cap"]}</span></div></div>' for i in rg)
        o += f'<div class="pg"><div class="hd"><span class="n" style="color:{c}">{k}</span>{"<span class=rep>에폭시</span>" if k in GLUE else ""}<h1>{title}{f" ({pi+1}/{len(sp)})" if len(sp) > 1 else ""}</h1><span class="s">{goal} · {k}/{LAST}</span></div><div class="row">{cells}</div><div class="ft"><div class="call">{it if pi == 0 else ""}</div><div class="nt">{nt if pi == len(sp)-1 else ""}</div></div></div>'
    return o
def lap():
    st = lambda ks: ''.join(lstep(k) for k in ks)
    return (lpage('학술제 설명서 (노트북용)', PLAN, WHEN) + lpage('먼저 읽기', CHANGE, '<h2>보는 방법</h2>' + ul(['번호 순서대로 하고, 이미 한 단계는 넘겨.', '한 쪽의 그림은 <b>왼쪽부터</b> 차례대로 해.', '<b style="color:#f39a2b">주황</b>은 이번에 다는 플라스틱, <b style="color:#4f86c6">파랑</b>은 이번에 다는 쇠 부품, 회색은 이미 달려 있는 것.', '초록 글씨는 맞게 됐는지 볼 곳, 빨강 글씨는 하면 안 되는 것.', '아래 줄은 그 단계에 필요한 부품이야.']))
      + lstep(1) + lpage('1번에서 피스톤이 안 움직이면', half(1, 3, 27), FROZEN, RED) + st(range(2, 20)) + lpage('목표 1 완성 확인', DONE1 + '<h2>입력축 10바퀴를 돌리면</h2>' + '<div style="margin-top:-1mm">' + table(gears, ('단', '출력축')).replace('<table>', '<table style="font-size:12pt">') + '</div>', '<h2>변속 자리 (운전자가 본 모습)</h2>' + gatefig(), C1)
      + st(T2A) + lpage('모터 배선 (아두이노 없음)', wiring(), WIRE, C2) + lpage('모터만 따로 시험', MTEST, MSTOP, C2) + st(T2B) + lpage('모터로 시운전', RUN, RULE, C2) + lpage('안 될 때', FIX, '') .replace('<div></div>', '') + lpage('전시 날', SHOW, BRING))

# ---------------- 휴대폰 ----------------
PCSS = P.CSS + """\n.fig{display:block;width:82mm;border-radius:2mm}.cap{background:#fff;border-radius:2mm;font-size:11.5pt;font-weight:500;line-height:1.35;padding:1.5mm 2mm;margin:1mm 0 2mm;display:flex;gap:2mm}.cap i{flex:none;width:7mm;height:7mm;border-radius:50%;color:#fff;font-style:normal;font-weight:800;text-align:center;line-height:7mm;font-size:11pt}
.box{background:#fff;border-left:1.5mm solid;border-radius:1.5mm;padding:2mm 2.5mm;margin-bottom:2.5mm;font-size:10pt;line-height:1.45}.box>b:first-child{font-size:12pt;display:block}.box ul,.box ol{padding-left:4.5mm;margin:1mm 0}table{border-collapse:collapse;width:100%;background:#fff;font-size:9.5pt;margin-bottom:2.5mm;line-height:1.4}td,th{border-bottom:.3mm solid #ddd8cc;padding:1.3mm 1.5mm;text-align:left;vertical-align:top}th{background:#ede9df}td:first-child{width:30%}.wire,.gate{width:82mm;background:#fff;border-radius:2mm;display:block;margin-bottom:2.5mm}.gate{height:62mm}
.call{display:flex;flex-wrap:nowrap;gap:1.2mm;margin:0 0 2mm}.call .it{width:13mm;flex:0 0 13mm;font-size:5.6pt;height:20mm;overflow:hidden;padding:.6mm}.call .it img{width:9mm;height:9mm}.txt{font-weight:500;font-size:10.5pt}.pg ol,.pg ul{font-size:10.5pt;line-height:1.5}"""
def ppage(t, b, c='#f39a2b'): return f'<div class="pg"><h2 style="border-color:{c}">{t}</h2>{b}</div>'
def pstep(k):
    title, goal, c, it, nt = meta(k); n = len(FR[str(k)]); o = ''; wide = PX[f'f_{k:02d}_1']['W'] == 1190
    hd = lambda s: f'<div class="hd"><b style="color:{c}">{k}</b>{"<span class=rep>에폭시</span>" if k in GLUE else ""}<span class="sec" style="font-size:10.5pt;color:#111827;font-weight:700">{title}</span></div><div class="bar"><i style="width:{round(100*k/LAST)}%;background:{c}"></i></div>'
    W = [PX[f'f_{k:02d}_{i+1}']['W'] for i in range(n)]; pages = [[0]]; i = 1                                  # 첫 쪽: 부품 + 그림 1, 마지막 쪽: 주의·확인
    while i < n: m = 2 if i + 2 < n and W[i] == W[i+1] == 1190 else 1; pages.append(list(range(i, i + m))); i += m
    for j, g in enumerate(pages):
        body = ''.join(f'{fig(k, i, 27 if W[i] == 780 else 40)}<div class="cap"><i style="background:{c}">{i+1}</i><span>{FR[str(k)][i]["cap"]}</span></div>' for i in g)
        o += f'<div class="pg">{hd(j)}{f"<div class=call>{it}</div>" if j == 0 else ""}{body}{f"<div class=txt style=border-color:{c}>{nt}</div>" if nt and j == len(pages)-1 else ""}</div>'
    return o
def pho():
    st = lambda ks: ''.join(pstep(k) for k in ks); g = f'{fig(1, 3, 40)}<div style="height:2mm"></div>'
    return (ppage('학술제 설명서', PLAN) + ppage('언제까지 무엇을', WHEN) + ppage('먼저 읽기', CHANGE, RED) + pstep(1) + ppage('피스톤이 안 움직이면', g + FROZEN, RED) + st(range(2, 20)) + ppage('목표 1 완성 확인', DONE1 + table(gears, ('단', '입력 10바퀴에 출력')), C1) + ppage('변속 자리', gatefig(), C1)
      + st(T2A) + ppage('모터 배선', wiring() + WIRE, C2) + ppage('모터만 따로 시험', MTEST + MSTOP, C2) + st(T2B) + ppage('모터로 시운전', RUN + RULE, C2) + ppage('안 될 때', FIX) + ppage('전시 날', SHOW + BRING))
for f, css, body in (('manual_laptop', LCSS, lap()), ('manual_fast', PCSS, pho())):
    open(os.path.join(HERE, f + '.html'), 'w').write(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>학술제 변속기 설명서</title><style>{css}</style></head><body>{body}</body></html>'); print(f, body.count('class="pg"'), 'pages')

for k, name, t in ((33, 'sleeve_fix', '슬리브 고치기 (기어는 안 빼도 됨. 슬리브 3개 모두)'), (34, 'sleeve_cut', '나사를 못 풀 때: 톱으로 가르고 에폭시로 붙이기 (슬리브 3개 모두)')):   # 한 장짜리
    cells = ''.join(f'<div class="cell" style="width:147mm">{fig(k, i, 34)}<div class="cap"><i style="background:{RED}">{i+1}</i><span>{f["cap"]}</span></div></div>' for i, f in enumerate(FR[str(k)]))
    open(os.path.join(HERE, name + '.html'), 'w').write(f'<!doctype html><meta charset="utf-8"><style>{LCSS}.pg{{height:258mm}}.row{{flex-wrap:wrap}}</style><div class="pg"><div class="hd"><h1 style="color:{RED}">{t}</h1></div><div class="row">{cells}</div></div>')
