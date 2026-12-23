"""27단계 그림 2장 (배선 = step27_cards 7번 그림, 7개 표시) → img/pole_wire.svg, img/pole_mark.svg.
28단계 그림 2장 (위에서 본 배치, 옆에서 자른 모양) → img/hall_top.svg, img/hall_cut.svg. 치수는 tx.py 의 cage()·lug() 와 같음 (mm)"""
import os
from step27_cards import cards
HERE = os.path.dirname(os.path.abspath(__file__))
F = "font-family=\"'Noto Sans CJK KR',sans-serif\""
RED, BLK, BLU = '#dc2626', '#111827', '#2563eb'

def top():
    k, ox, oy = 11.0, 60, 150                         # x: 레일 방향 가로 62~136, z: 끝판 B 면에서 0~60 (아래가 레버 쪽)
    X = lambda x: ox + (x - 62) * k
    Z = lambda z: oy + z * k
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 934 930" {F}>', '<rect width="934" height="930" fill="#fff"/>',
         '<text x="467" y="44" text-anchor="middle" font-size="34" font-weight="800">① 위에서 본 모습</text>',
         f'<rect x="{X(62)}" y="{Z(0)}" width="{74*k}" height="{60*k}" fill="#e5e7eb" stroke="#374151" stroke-width="3"/>',
         f'<rect x="{X(62)}" y="{Z(15)}" width="{74*k}" height="{40*k}" fill="#fde68a" opacity=".55"/>',
         f'<rect x="{X(62)}" y="{Z(0)}" width="{74*k}" height="{8*k}" fill="#9ca3af" stroke="#374151" stroke-width="3"/>',
         f'<text x="467" y="{Z(5.4)}" text-anchor="middle" font-size="30" font-weight="800">끝판 B 쪽 (기어 쪽)</text>',
         f'<text x="467" y="{Z(0)-28}" text-anchor="middle" font-size="25" fill="#4b5563">레버가 달릴 쪽에 서서 케이지 바닥을 내려다봄</text>',
         f'<text x="467" y="{Z(60)+42}" text-anchor="middle" font-size="30" font-weight="800">레버 쪽 (내가 서 있는 쪽)</text>',
         f'<text x="467" y="{Z(60)+92}" text-anchor="middle" font-size="26" font-weight="700"><tspan fill="{RED}">빨강 = 5V</tspan>   <tspan fill="{BLK}">검정 = GND</tspan>   <tspan fill="{BLU}">파랑 = OUT</tspan>   <tspan fill="#a16207">노랑 = 러그가 지나감</tspan></text>']
    for xr, far, near in ((79, '5단', '후진'), (99, '3단', '4단'), (119, '1단', '2단')):
        o.append(f'<circle cx="{X(xr)}" cy="{Z(35)}" r="{3.15*k}" fill="#fff" stroke="#6b7280" stroke-width="3"/><text x="{X(xr)}" y="{Z(35)+7}" text-anchor="middle" font-size="19" fill="#6b7280">구멍</text>')
        s = xr + 5.5
        for zc, d, name, col in ((43, 1, far, (RED, BLK, BLU)), (27, -1, near, (BLU, BLK, RED))):
            for i, c in enumerate(col):
                x = X(s + (i - 1) * 1.27); o.append(f'<path d="M{x},{Z(zc + d*1.5)} V{Z(zc + d*16.5)}" stroke="{c}" stroke-width="6"/>')
            o.append(f'<rect x="{X(s-2.05)}" y="{Z(zc-1.5)}" width="{4.1*k}" height="{3*k}" rx="3" fill="#111827"/><text x="{X(s)}" y="{Z(zc)+6}" text-anchor="middle" font-size="16" font-weight="700" fill="#fff">글자</text>')
            o.append(f'<text x="{X(s-3.4)}" y="{Z(zc + d*6.5)+10}" text-anchor="end" font-size="34" font-weight="800">{name}</text>')
    return '\n'.join(o) + '</svg>'

def cut():
    k, oy = 44.0, 420                                 # 옆: 센서 한 개를 다리 방향으로 자름. 바닥 윗면 = oy
    X = lambda v: 300 + v * k                         # 0 = 센서 가운데
    Y = lambda v: oy - v * k                          # 0 = 바닥 윗면
    leg = f'M{X(1.5)},{Y(-1.05)} L{X(2.1)},{Y(-1.05)} L{X(4.7)},{Y(.2)} L{X(13.2)},{Y(.2)}'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 934 690" {F}><rect width="934" height="690" fill="#fff"/>
<text x="467" y="44" text-anchor="middle" font-size="34" font-weight="800">② 옆에서 자른 모습 (센서 1개)</text>
<path d="M{X(-6)},{Y(0)} H{X(-1.7)} V{Y(-1.8)} H{X(-.6)} V{Y(-5)} H{X(-6)} Z M{X(.6)},{Y(-5)} V{Y(-1.8)} H{X(1.7)} V{Y(-1.35)} L{X(4.7)},{Y(0)} H{X(14)} V{Y(-5)} Z" fill="#d1d5db" stroke="#374151" stroke-width="3"/>
<path d="M{X(1.7)},{Y(-1.35)} V{Y(0)} H{X(4.7)} Z" fill="#fecaca" stroke="{RED}" stroke-width="3" stroke-dasharray="8 5"/>
<path d="{leg}" fill="none" stroke="#6b7280" stroke-width="15" stroke-linejoin="round"/>
<path d="M{X(4.9)},{Y(.52)} H{X(13.2)}" stroke="#a16207" stroke-width="6"/>
<rect x="{X(-1.5)}" y="{Y(-.3)}" width="{3*k}" height="{1.5*k}" rx="4" fill="#111827"/><path d="M{X(-1.5)},{Y(-.3)} H{X(1.5)}" stroke="#facc15" stroke-width="7"/>
<text x="{X(0)}" y="{Y(-1.25)}" text-anchor="middle" font-size="24" font-weight="700" fill="#fff">센서</text>
<rect x="{X(-6)}" y="{Y(4.6)}" width="{9.5*k}" height="{2.6*k}" fill="#fed7aa" stroke="#9a3412" stroke-width="3"/><rect x="{X(-3)}" y="{Y(4.6)+2}" width="{6*k}" height="{2.6*k-2}" fill="#6b7280"/><text x="{X(0)}" y="{Y(3.2)}" text-anchor="middle" font-size="26" font-weight="700" fill="#fff">러그 자석</text>
<text x="{X(-5.8)}" y="{Y(4.6)-14}" font-size="25" font-weight="700" fill="#9a3412">러그 (나중에 위로 지나감)</text>
<path d="M{X(-4.6)},{Y(.05)} V{Y(1.95)}" stroke="#111" stroke-width="3"/><text x="{X(-4.4)}" y="{Y(.75)}" font-size="25" font-weight="700">2mm</text>
<text x="{X(5)}" y="{Y(3.4)}" font-size="26" font-weight="700" fill="#a16207">글자 면(노란 줄)이 위로</text><path d="M{X(4.9)},{Y(3.1)} L{X(1.2)},{Y(-.2)}" stroke="#a16207" stroke-width="4"/>
<text x="{X(5)}" y="{Y(1.0)}" font-size="26" font-weight="700">다리는 눕히고 위에 테이프</text>
<text x="{X(5)}" y="{Y(-1.0)}" font-size="26" font-weight="700" fill="{RED}">빨간 세모: 칼로 깎을 곳</text>
<text x="{X(5)}" y="{Y(-1.75)}" font-size="25" fill="{RED}">길이 3 · 폭 4 · 깊이 1mm쯤</text>
<path d="M{X(4.8)},{Y(-.85)} L{X(2.9)},{Y(-.45)}" stroke="{RED}" stroke-width="4"/>
<text x="{X(1.0)}" y="{Y(-4.2)}" font-size="25" fill="#374151">← 아래로 뚫린 좁은 틈은 안 씀</text></svg>'''

def pole_mark():
    def sensor(x, t, col, v, up):
        face = f'<path d="M{x-45},222 H{x+45}" stroke="{RED}" stroke-width="12"/>' if up else ''
        return f'''<rect x="{x-45}" y="222" width="90" height="42" fill="#9ca3af" stroke="#374151" stroke-width="3"/>{face}
<path d="M{x},274 v32 m-10,-12 l10,14 l10,-14" stroke="#111" stroke-width="5" fill="none"/>
<path d="M{x-45},318 H{x+45}" stroke="#facc15" stroke-width="9"/><rect x="{x-45}" y="322" width="90" height="46" fill="#111827"/><text x="{x}" y="354" text-anchor="middle" font-size="23" font-weight="700" fill="#fff">센서</text>
<text x="{x}" y="418" text-anchor="middle" font-size="38" font-weight="800" fill="{col}">{v}</text><text x="{x}" y="456" text-anchor="middle" font-size="25" font-weight="700" fill="{col}">{t}</text>'''
    stack = ''.join(f'<rect x="110" y="{560+i*26}" width="110" height="26" fill="#9ca3af" stroke="#374151" stroke-width="3"/>' for i in range(7))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 934 790" {F}><rect width="934" height="790" fill="#fff"/>
<text x="467" y="44" text-anchor="middle" font-size="34" font-weight="800">② 재고 표시하기</text>
<text x="467" y="100" text-anchor="middle" font-size="26" font-weight="700">자석 1개만 글자 면(노란 줄)에 대고 양쪽 면을 재 보기</text>
{sensor(240, "반대 면. 뒤집기", "#6b7280", "불 안 켜짐", False)}{sensor(690, "센서에 댄 이 면에 표시!", RED, "불 켜짐", False)}<path d="M645,264 H735" stroke="{RED}" stroke-width="10"/>
<path d="M40,500 H894" stroke="#d1d5db" stroke-width="3"/>
{stack}<path d="M110,560 H220" stroke="{RED}" stroke-width="12"/><text x="250" y="572" font-size="25" font-weight="700" fill="{RED}">← 표시한 면이 맨 위</text>
<text x="250" y="626" font-size="26">나머지 6개를 그 밑에 붙이면</text><text x="250" y="662" font-size="26" font-weight="800">7개의 윗면이 모두 같은 극이 됨</text>
<text x="250" y="716" font-size="26">위에서 하나씩 떼면서 <tspan font-weight="800">윗면마다 표시</tspan></text></svg>'''

os.makedirs(os.path.join(HERE, 'img'), exist_ok=True)
for n, f in (('pole_wire', lambda: cards()[6][1]), ('pole_mark', pole_mark), ('hall_top', top), ('hall_cut', cut)):
    open(os.path.join(HERE, 'img', n + '.svg'), 'w').write(f())
