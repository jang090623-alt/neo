"""27단계를 동작 하나에 그림 하나씩: cards() → [(제목, svg, 설명 html)]. 아두이노 불(L)로 자석 극을 찾음 (저항·멀티미터 없음)"""
F = "font-family=\"'Noto Sans CJK KR',sans-serif\""
RED, BLK, BLU, OK = '#dc2626', '#111827', '#2563eb', '#16a34a'
W, H = 820, 720
def T(x, y, s, size=28, col=BLK, a='middle', w=700): return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{size}" font-weight="{w}" fill="{col}">{s}</text>'
def svg(body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" {F} style="display:block;width:82mm;border-radius:2mm"><rect width="{W}" height="{H}" fill="#fff"/>{body}</svg>'
def ring(x, y, r=34): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#f97316" stroke-width="7"/>'

# ---- 아두이노 (USB 왼쪽, 숫자 구멍 위, 전원 구멍 아래) ----
BX, BY, BW, BH = 70, 330, 470, 300
TOP = ['13', '12', '11', '10', '9', '8', '', '7', '6', '5', '4', '3', '2', '1', '0']
BOT = ['RST', '3.3V', '5V', 'GND', 'GND', 'VIN']
tx = lambda n: BX + 48 + TOP.index(n) * 27
bx = lambda i: BX + 150 + i * 56
P4, P5, PG = (tx('4'), BY + 18), (bx(2), BY + BH - 18), (bx(3), BY + BH - 18)
def board(led=False, usb=False):
    o = f'<rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="16" fill="#0e7490" stroke="#164e63" stroke-width="3"/><rect x="{BX-24}" y="{BY+118}" width="62" height="54" rx="4" fill="#cbd5e1" stroke="#475569" stroke-width="3"/>'
    if usb: o += f'<path d="M0,{BY+145} H{BX-50}" stroke="#374151" stroke-width="16"/><rect x="{BX-56}" y="{BY+124}" width="44" height="42" rx="5" fill="#374151"/>'
    o += f'<rect x="{tx("13")-15}" y="{BY+5}" width="{27*14+30}" height="26" fill="#1f2937"/>'
    for n in TOP:
        if n: o += f'<rect x="{tx(n)-5}" y="{BY+13}" width="10" height="10" fill="#e5e7eb"/>' + T(tx(n), BY + 54, n, 19, '#fff')
    o += f'<rect x="{bx(0)-22}" y="{BY+BH-31}" width="{56*5+44}" height="26" fill="#1f2937"/>'
    for i, n in enumerate(BOT): o += f'<rect x="{bx(i)-5}" y="{BY+BH-23}" width="10" height="10" fill="#e5e7eb"/>' + T(bx(i), BY + BH - 42, n, 19, '#fff')
    o += T(BX + 270, BY + 162, '아두이노 레오나르도', 27, '#fff')
    if led: o += f'<circle cx="{BX+70}" cy="{BY+88}" r="34" fill="#fde047" opacity=".55"/>'
    return o + f'<rect x="{BX+59}" y="{BY+80}" width="22" height="15" rx="2" fill="{"#facc15" if led else "#94a3b8"}" stroke="#fff" stroke-width="2"/>' + T(BX + 104, BY + 96, 'L', 24, '#fff')

LEG = (640, 690, 740)
def sensor(y=60):
    return ''.join(f'<path d="M{x},{y+90} V{y+190}" stroke="#9ca3af" stroke-width="11"/>' for x in LEG) + f'<rect x="605" y="{y}" width="170" height="92" rx="7" fill="#111827"/>' + T(690, y + 42, 'A3144', 28, '#fff') + T(690, y + 74, '글자 면', 23, '#facc15')
def wire(k):
    i, col, d = {'r': (0, RED, f'V675 H{P5[0]} V{P5[1]+12}'), 'k': (1, BLK, f'V700 H{PG[0]} V{PG[1]+12}'), 'b': (2, BLU, f'V292 H{P4[0]} V{P4[1]-12}')}[k]
    x = LEG[i]; e = {'r': P5, 'k': PG, 'b': P4}[k]; p = f'M{x},262 {d}'
    dy = -26 if k == 'b' else 2
    return f'<path d="{p}" fill="none" stroke="#fff" stroke-width="18"/><path d="{p}" fill="none" stroke="{col}" stroke-width="9"/><rect x="{x-13}" y="205" width="26" height="60" rx="3" fill="#1f2937" stroke="{col}" stroke-width="4"/><rect x="{e[0]-9}" y="{e[1]+dy}" width="18" height="26" rx="2" fill="#1f2937" stroke="{col}" stroke-width="3"/>'
def rig(ws, **k): return board(**k) + sensor() + ''.join(wire(w) for w in ws)

def mag(x, y, w=110, h=36, top=False, bot=False):
    o = f'<rect x="{x-w/2}" y="{y}" width="{w}" height="{h}" fill="#a3a9b3" stroke="#374151" stroke-width="3"/>'
    if top: o += f'<path d="M{x-w/2},{y} h{w}" stroke="{RED}" stroke-width="10"/>'
    if bot: o += f'<path d="M{x-w/2},{y+h} h{w}" stroke="{RED}" stroke-width="10"/>'
    return o
def coin(x, y, dot=False, r=46):
    return f'<ellipse cx="{x}" cy="{y+20}" rx="{r}" ry="{r*.45}" fill="#6b7280" stroke="#374151" stroke-width="3"/><ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.45}" fill="#c5cad2" stroke="#374151" stroke-width="3"/>' + (f'<ellipse cx="{x}" cy="{y}" rx="13" ry="7" fill="{RED}"/>' if dot else '')
def pen(x, y): return f'<g transform="translate({x},{y}) rotate(35)"><path d="M0,0 l-9,-24 h18 z" fill="{RED}"/><rect x="-14" y="-110" width="28" height="88" rx="5" fill="#1f2937"/></g>'
def arrow(x, y, l=50): return f'<path d="M{x},{y} v{l} m-13,-16 l13,17 l13,-17" stroke="#f97316" stroke-width="8" fill="none"/>'

def side(lit):
    """센서를 눕힌 옆모습 + 자석 + L 불"""
    lamp = f'<circle cx="600" cy="300" r="96" fill="#fde047" opacity=".5"/><circle cx="600" cy="300" r="56" fill="#facc15" stroke="#a16207" stroke-width="5"/>' if lit else '<circle cx="600" cy="300" r="56" fill="#e5e7eb" stroke="#6b7280" stroke-width="5"/>'
    return f'{mag(230, 180, 170, 56, bot=lit)}{arrow(230, 252, 46)}<path d="M310,372 H420" stroke="#9ca3af" stroke-width="12"/><rect x="150" y="332" width="160" height="76" rx="6" fill="#111827"/><path d="M150,332 H310" stroke="#facc15" stroke-width="12"/>{T(230, 384, "센서", 28, "#fff")}{T(230, 150, "자석", 30)}{T(230, 452, "노란 줄 = 글자 면", 26, "#a16207")}{lamp}{T(600, 312, "L", 40)}{T(600, 172, "아두이노 L 불", 28)}'

CODE = ['void setup() {', '  pinMode(4, INPUT_PULLUP);', '  pinMode(LED_BUILTIN, OUTPUT);', '}', 'void loop() {', '  digitalWrite(LED_BUILTIN,', '               !digitalRead(4));', '}']

def cards():
    c = []
    def add(t, body, txt): c.append((t, svg(body), txt))
    add('이 단계에서 하는 일', T(410, 60, '자석은 앞면과 뒷면이 달라', 34) + coin(230, 190, r=90) + coin(590, 190, r=90) + T(230, 200, '앞면', 30) + T(590, 200, '뒷면', 30)
        + T(230, 300, '센서가 알아챔', 30, OK) + T(590, 300, '센서가 모름', 30, '#6b7280') + '<path d="M40,360 H780" stroke="#d1d5db" stroke-width="3"/>' + T(410, 430, '알아채는 면에 빨간 점 찍기 × 7개', 34, RED)
        + ''.join(coin(95 + i * 105, 540, True) for i in range(7)) + T(410, 660, '이게 27단계의 완성 모습', 28, '#4b5563'),
        '홀센서는 자석의 <b>한쪽 면만</b> 알아채. 그 면이 어느 쪽인지 찾아서 표시해 두는 단계야.')
    it = [(140, 170, '아두이노 1개', '<rect x="80" y="70" width="120" height="76" rx="8" fill="#0e7490"/><rect x="68" y="96" width="26" height="24" fill="#cbd5e1"/>'),
          (410, 170, 'USB 케이블 1개', '<path d="M340,108 H470" stroke="#374151" stroke-width="12"/><rect x="325" y="92" width="34" height="32" rx="4" fill="#374151"/><rect x="455" y="88" width="44" height="40" rx="4" fill="#94a3b8"/>'),
          (680, 170, '컴퓨터', '<rect x="620" y="62" width="120" height="74" rx="6" fill="#1f2937"/><path d="M600,146 H760" stroke="#6b7280" stroke-width="12"/>'),
          (140, 390, '홀센서 A3144', ''.join(f'<path d="M{x},290 v60" stroke="#9ca3af" stroke-width="7"/>' for x in (118, 140, 162)) + '<rect x="100" y="240" width="80" height="54" rx="5" fill="#111827"/>'),
          (410, 390, '점퍼선 3개', ''.join(f'<path d="M340,{y} H480" stroke="{k}" stroke-width="8"/><rect x="325" y="{y-9}" width="34" height="18" fill="#1f2937"/><path d="M480,{y} h28" stroke="#d4a017" stroke-width="5"/>' for y, k in ((255, RED), (295, BLK), (335, BLU)))),
          (680, 390, '자석 7개', coin(650, 290) + coin(710, 310)), (140, 600, '빨간 유성펜', pen(120, 560))]
    add('준비물', ''.join(g + T(x, y + 16, n, 27) for x, y, n, g in it) + '<rect x="290" y="470" width="490" height="170" rx="14" fill="#f3f4f6"/>' + T(535, 530, '저항·멀티미터는 필요 없음', 30, OK) + T(535, 580, '점퍼선 색은 아무거나 괜찮음', 26, '#4b5563') + T(535, 616, '(한쪽은 핀, 한쪽은 구멍인 선)', 24, '#4b5563'),
        '책상에 이것만 꺼내 놔. USB 케이블은 <b>아직 꽂지 마.</b>')
    big = ''.join(f'<path d="M{x},300 V500" stroke="#9ca3af" stroke-width="22"/>' for x in (290, 410, 530)) + '<rect x="230" y="100" width="360" height="205" rx="14" fill="#111827"/>' + T(410, 200, 'A3144', 60, '#fff') + T(410, 262, '글자 면이 나를 보게', 30, '#facc15')
    add('센서 다리 이름 알기', big + T(290, 550, '왼쪽', 30) + T(410, 550, '가운데', 30) + T(530, 550, '오른쪽', 30) + T(270, 606, '5V', 44, RED) + T(410, 606, 'GND', 44) + T(556, 606, 'OUT', 44, BLU) + T(410, 675, '다리는 아래로', 27, '#4b5563'),
        '글자가 <b>나를 보게</b>, 다리는 <b>아래로</b> 들어. 왼쪽부터 <b>5V, GND, OUT</b>이야. 뒤집어 들면 순서가 반대가 되니까 조심해.')
    add('빨간 선 꽂기', rig('r') + ring(LEG[0], 235, 36) + ring(P5[0], P5[1] + 8, 24) + T(P5[0], 552, '5V', 40, '#fde047') + T(560, 235, '왼쪽 다리', 28, RED, 'end'),
        '<b>구멍 쪽</b>을 센서 <b>왼쪽 다리</b>에 밀어 넣어. <b>핀 쪽</b>은 아두이노의 <b>5V</b> 구멍에 꽂아.')
    add('검은 선 꽂기', rig('rk') + ring(LEG[1], 235, 36) + ring(PG[0], PG[1] + 8, 24) + T(PG[0], 552, 'GND', 40, '#fde047') + T(560, 235, '가운데 다리', 28, BLK, 'end'),
        '구멍 쪽을 <b>가운데 다리</b>에, 핀 쪽을 5V 바로 옆의 <b>GND</b> 구멍에 꽂아.')
    add('파란 선 꽂기', rig('rkb') + ring(LEG[2], 235, 36) + ring(P4[0], P4[1] - 8, 24) + T(P4[0], 436, '4번', 40, '#fde047') + T(560, 235, '오른쪽 다리', 28, BLU, 'end'),
        '구멍 쪽을 <b>오른쪽 다리</b>에, 핀 쪽을 반대편 줄의 <b>4번</b> 구멍에 꽂아.')
    add('확인하고 USB 꽂기', rig('rkb', usb=True) + ring(BX - 10, BY + 145, 46) + T(40, 80, '① 왼쪽 다리 = 5V', 29, RED, 'start') + T(40, 126, '② 가운데 다리 = GND', 29, BLK, 'start') + T(40, 172, '③ 오른쪽 다리 = 4번', 29, BLU, 'start') + T(40, 218, '④ 다리끼리 안 닿음', 29, '#4b5563', 'start'),
        '①~④를 하나씩 본 다음, USB로 컴퓨터에 연결해.<div class="note">5V와 GND가 바뀌면 센서가 고장 날 수 있어. 센서가 뜨거우면 바로 USB를 빼.</div>')
    add('컴퓨터에서 코드 올리기', '<rect x="30" y="30" width="760" height="660" rx="12" fill="#f8fafc" stroke="#475569" stroke-width="4"/><rect x="30" y="30" width="760" height="92" rx="12" fill="#0f766e"/><circle cx="150" cy="76" r="28" fill="#fff"/><path d="M136,76 h24 m-10,-11 l12,11 l-12,11" stroke="#0f766e" stroke-width="6" fill="none"/>' + ring(150, 76, 39)
        + '<rect x="230" y="50" width="400" height="52" rx="8" fill="#fff"/>' + T(430, 86, 'Arduino Leonardo', 28) + T(150, 156, '③ 업로드', 24, '#c2410c') + T(430, 156, '② 보드 고르기', 24, '#c2410c')
        + ''.join(f'<text x="60" y="{232+i*46}" font-size="31" font-family="monospace" xml:space="preserve" fill="#111827">{l}</text>' for i, l in enumerate(CODE)) + T(410, 640, '① 원래 있던 글을 다 지우고 이 코드 넣기', 27, '#c2410c'),
        'Arduino IDE를 열고 <b>①→②→③</b> 순서로 해. 코드는 같이 보낸 <b>magnet_test.ino</b>를 열어도 돼. "업로드 완료"가 나오면 성공이야.')
    add('자석 1개 대 보기', side(False) + T(600, 412, '안 켜짐', 38, '#6b7280') + T(410, 560, '안 켜지면 자석을 뒤집어서', 34) + T(410, 610, '다시 대기', 34),
        '자석을 센서 <b>글자 면</b>에 바짝 대고 아두이노의 <b>L</b> 불을 봐. 안 켜지면 반대 면이니까 <b>자석을 뒤집어.</b>')
    add('불이 켜지면 표시하기', side(True) + T(600, 440, '켜짐!', 42, OK) + '<path d="M40,500 H780" stroke="#d1d5db" stroke-width="3"/>' + coin(410, 620, True, 100) + pen(425, 612) + T(150, 630, '센서에 닿은 면', 28, RED),
        '불이 켜질 때 <b>센서에 닿아 있던 면</b>이 우리가 찾던 면이야. 자석을 떼서 그 면에 <b>빨간 점</b>을 찍어.')
    st = lambda x, y, n, top=True: ''.join(mag(x, y + i * 40, 150, 40, top=top and i == 0) for i in range(n))
    add('나머지 6개 쌓기', T(410, 60, '점 찍은 자석이 맨 위', 34, RED) + mag(410, 110, 150, 40, top=True) + arrow(410, 172, 60) + st(410, 260, 6, False) + T(550, 142, '← 점 찍은 면이 위로', 27, RED, 'start') .replace('← 점 찍은 면이 위로', '← 점이 위로') + T(550, 390, '← 나머지 6개', 27, BLK, 'start') + T(410, 580, '저절로 착 붙은 그대로 두기', 32) + T(410, 630, '7개의 윗면이 모두 같은 면이 됨', 32, OK),
        '점이 <b>위로</b> 오게 들고 나머지 6개를 밑에 붙여. 자석은 같은 방향으로만 붙어서, 하나씩 안 재도 <b>윗면이 전부 같은 면</b>이 돼.')
    add('하나씩 떼면서 점 찍기', T(180, 80, '맨 위를 옆으로', 28) + T(180, 116, '밀어서 떼기', 28) + coin(180, 220, True, 70) + '<path d="M390,215 H275 m18,-14 l-19,14 l19,14" stroke="#f97316" stroke-width="8" fill="none"/>' + st(490, 200, 6, False) + pen(500, 192) + T(660, 170, '새 윗면에 점', 28, RED) + ''.join(coin(95 + i * 105, 560, True) for i in range(7)) + T(410, 670, '7개 모두 점이 있으면 끝', 30, OK),
        '맨 위 자석을 옆으로 밀어 떼고, <b>새로 드러난 윗면</b>에 점을 찍어. 7개 다 될 때까지 반복해.<div class="note">뗀 자석은 멀리 둬. 다시 달라붙으면 헷갈려. 손가락 끼는 것도 조심해.</div>')
    add('마지막 확인', T(410, 60, '점 찍은 면을 센서에 대면 → 불 켜짐', 32, OK) + ''.join(coin(95 + i * 105, 150, True) for i in range(7)) + T(410, 250, '자석 7개 모두 해 보기', 30) + '<path d="M40,300 H780" stroke="#d1d5db" stroke-width="3"/>'
        + ''.join(''.join(f'<path d="M{95+i*105+d},425 v55" stroke="#9ca3af" stroke-width="6"/>' for d in (-18, 0, 18)) + f'<rect x="{95+i*105-34}" y="375" width="68" height="54" rx="5" fill="#111827"/>' for i in range(7)) + T(410, 540, '센서도 7개 모두 바꿔 끼워 보기', 30) + T(410, 600, '안 켜지는 센서는 쓰지 않기', 30, RED) + T(410, 660, '센서를 바꿀 때는 USB 먼저 빼기', 27, '#4b5563'),
        '센서는 다음 단계에서 접착제로 붙이니까, <b>붙이기 전에</b> 7개 다 되는지 보는 게 좋아.')
    add('나중에 붙일 때', '<rect x="250" y="90" width="320" height="110" fill="#fed7aa" stroke="#9a3412" stroke-width="4"/>' + T(410, 130, '러그 또는 바퀴', 28, '#9a3412') + mag(410, 145, 170, 55, bot=True) + T(600, 210, '← 점이 센서 쪽', 27, RED, 'start') + '<path d="M410,225 v70" stroke="#6b7280" stroke-width="4" stroke-dasharray="8 6"/><rect x="330" y="306" width="160" height="76" rx="6" fill="#111827"/><path d="M330,306 H490" stroke="#facc15" stroke-width="12"/>' + T(410, 358, '센서', 28, '#fff')
        + '<rect x="40" y="440" width="740" height="250" rx="14" fill="#fff7ed"/>' + T(70, 490, '불이 한 번도 안 켜지면', 30, '#9a3412', 'start') + T(70, 540, '1. 파란 선이 4번에 꽂혔는지', 27, BLK, 'start', 500) + T(70, 582, '2. 글자 면이 나를 볼 때 왼쪽이 5V인지', 27, BLK, 'start', 500) + T(70, 624, '3. 자석을 글자 면에 바짝 댔는지', 27, BLK, 'start', 500) + T(70, 666, '4. 다른 센서로 바꿔 보기', 27, BLK, 'start', 500),
        '32단계(바퀴)와 37단계(러그)에서 <b>점 찍은 면이 센서를 보게</b> 붙여. 27단계 끝! 이제 28단계로 가.')
    return c
