"""휴대폰용 조립 설명서 (세로 90x160mm): 조립 단계만 크게 + 끝에 배선·시운전 쪽(가로 쪽을 돌려 넣음).
출력·구매 쪽은 뺌. 먼저 compose.py → make_pdf.js 로 manual.pdf 를 만든 뒤 실행 (배선 쪽 그림을 거기서 뜸)."""
import os, json, html, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, 'steps.json')))
E = html.escape
def icon(k): return 'img/icon_' + k.replace(':', '_').replace('/', '_') + '.png'

# manual.pdf 쪽 번호: 앞 5쪽(표지·규칙·출력·구매·맞춤) + 단계 71쪽 + 배선·가속·핀·시운전·문제·완성 6쪽
STEPS = [s for s in S if s['sec'] != '완성']
DONE = {1, 2, 7, 25}          # 2026-12-19 사용자: 베어링 압입 전부 + 핀 박기 끝 (호스 접착은 하다 멈춤) → 뺌
TODO = [s for s in STEPS if s['n'] not in DONE]
FIT_PAGE = 5
TAIL = [('배선 · 모터 전원과 안전 회로', 6 + len(STEPS)), ('배선 · 가속 신호 (엔진 흉내)', 7 + len(STEPS)), ('배선 · 아두이노 핀', 8 + len(STEPS)),
        ('펌웨어 · 시운전', 9 + len(STEPS)), ('문제 해결', 10 + len(STEPS))]

CSS = """
@page { size: 90mm 160mm; margin: 0 }
* { box-sizing: border-box }
body { margin: 0; font-family: 'Noto Sans CJK KR', sans-serif; color: #1f2328 }
.pg { width: 90mm; height: 160mm; position: relative; overflow: hidden; background: #f7f5f0; page-break-after: always; padding: 4mm }
.hd { display: flex; align-items: baseline; gap: 2mm }
.hd b { font-size: 22pt; font-weight: 800; letter-spacing: -0.5px }
.hd .rep { background: #d8342b; color: #fff; font-weight: 800; font-size: 11pt; padding: 0.3mm 2mm; border-radius: 1.5mm }
.hd .sec { margin-left: auto; font-size: 8pt; color: #6b7280 }
.bar { height: 1mm; background: #e5e1d8; border-radius: 1mm; margin: 1mm 0 2mm }
.bar i { display: block; height: 100%; background: #f39a2b; border-radius: 1mm }
.pic { position: relative; background: #fff; border-radius: 2mm; height: 60mm; display: flex; align-items: center; justify-content: center; overflow: hidden }
.pic > img { max-width: 100%; max-height: 100% }
.inset { position: absolute; right: 1.5mm; bottom: 1.5mm; width: 26mm; height: 26mm; border-radius: 50%; border: 0.6mm solid #2f6fb7; overflow: hidden; background: #fff }
.inset img { width: 100%; height: 100% }
.txt { margin-top: 2.5mm; background: #fff; border-left: 1.5mm solid #f39a2b; border-radius: 1.5mm; padding: 2mm 2.5mm; font-size: 11.5pt; font-weight: 700; line-height: 1.4 }
.note { font-size: 9pt; font-weight: 500; color: #9a3412; margin-top: 1.2mm }
.tip { font-size: 9pt; font-weight: 500; color: #1d4ed8; margin-top: 1.2mm }
.note:before { content: '주의 · '; font-weight: 800 } .tip:before { content: '확인 · '; font-weight: 800 }
.call { margin-top: 2.5mm; display: flex; flex-wrap: wrap; gap: 1.5mm }
.it { width: 19.6mm; background: #fff; border: 0.4mm solid #c9d6ea; border-radius: 1.5mm; text-align: center; font-size: 6.3pt; line-height: 1.15; padding: 0.8mm }
.it img { width: 12mm; height: 12mm; object-fit: contain; display: block; margin: 0 auto }
.it b { display: block; font-size: 9pt; color: #2f6fb7 }
.rot { position: absolute; left: 0; top: 0; width: 160mm; height: 90mm; transform-origin: 0 0; transform: translate(90mm, 0) rotate(90deg) }
.rot img { width: 160mm; height: 90mm; object-fit: contain; background: #fff }
.rot span { position: absolute; left: 3mm; top: 1mm; font-size: 7pt; color: #6b7280 }
h1 { font-size: 20pt; margin: 6mm 0 3mm } h2 { font-size: 13pt; margin: 0 0 2mm; border-bottom: 0.5mm solid #f39a2b; padding-bottom: 1mm }
ol { padding-left: 5mm; margin: 0 } li { font-size: 9.5pt; margin-bottom: 1.8mm; line-height: 1.4 } li b { color: #b42318 }
.small { font-size: 8pt; color: #555; line-height: 1.5 }
"""

def step(s, total):
    rep = f'<span class="rep">{E(s["rep"])}</span>' if s['rep'] else ''
    inset = f'<div class="inset"><img src="img/inset{s["n"]:02d}.png"></div>' if s['inset'] else ''
    note = f'<div class="note">{E(s["note"])}</div>' if s['note'] else ''
    tip = f'<div class="tip">{E(s["tip"].removeprefix("확인:").strip())}</div>' if s.get('tip') else ''
    items = ''.join(f'<div class="it"><img src="{icon(ic)}"><b>{"×" + str(q) if q else ""}</b>{E(lab)}</div>' for lab, q, ic in s['call'])
    pct = round(100 * s['n'] / total)
    return f"""<div class="pg"><div class="hd"><b>{s['n']}</b>{rep}<span class="sec">{E(s['sec'])}</span></div>
<div class="bar"><i style="width:{pct}%"></i></div><div class="pic"><img src="img/step{s['n']:02d}.png">{inset}</div>
<div class="txt">{E(s['text'])}{note}{tip}</div><div class="call">{items}</div></div>"""

def cover():
    return """<div class="pg"><h1>RPM 5단 수동변속기<br>조립 설명서</h1>
<p style="font-size:10pt;line-height:1.6">휴대폰용 · 조립 단계만. 한 쪽에 한 단계.<br>출력·구매 내용은 전체 설명서(00_manual_full.pdf)에 있습니다.</p>
<img src="img/hero.png" style="width:100%;margin:2mm 0 4mm">
<div class="small"><b style="color:#f39a2b">주황</b> = 이번에 붙이는 출력 부품 · <b style="color:#4f86c6">파랑</b> = 이번에 붙이는 쇠 부품 · <b style="color:#9ca3af">회색</b> = 이미 붙인 것<br>
빨간 화살표 = 끼우는 방향 · <b style="color:#d8342b">×6</b> = 같은 일을 6번<br>동그라미 = 확대 그림 · 아래 칸 = 그 단계에 필요한 부품</div></div>"""

def rules():
    return """<div class="pg"><h2>시작 전에 꼭</h2><ol>
<li><b>핀·너트는 인두로 데워서</b> 넣기. 망치 금지.</li>
<li><b>베어링은 바이스로</b> 바깥 링을 고르게 눌러 넣기.</li>
<li><b>에폭시는 정해진 곳만</b>: 입력 기어 · 허브 · 아이들러 축 · 고무 호스 · 핑거 · 손잡이 · 클러치 육각 슬리브 · 강철 와셔 · 중립 피스톤 턱 링. <b>출력 기어 · 베어링 · 슬리브 · 클러치 허브</b>에는 묻히지 않기.</li>
<li><b>그리스는 톱니·허브·레일·게이트 홈만</b> 얇게.</li>
<li><b>클러치 조절나사는 M5×10</b>을 끝까지.</li>
<li>15번 판 <b>러그 3개 홈 안 서포트</b>는 조립 전에 끝까지 긁어내기.</li>
<li>베어링 압입·핀 박기(1·2·7·25번)는 끝나서 뺐음. 번호는 전체 설명서와 같음.</li>
<li><b>비상정지</b>는 손 닿는 곳에. 모터가 돌 때 기어·클러치에 손 넣지 않기.</li></ol>
<p class="small" style="margin-top:3mm">공구: 인두 · 바이스 · 육각렌치 2.5/3/4 · 캘리퍼스 · 칼·줄·사포 · 에폭시 · 순간접착제 · 멀티미터 · 11cm 받침(책)</p></div>"""

def rotated(title, png):
    return f'<div class="pg" style="padding:0"><div class="rot"><img src="{png}"><span>{E(title)} (휴대폰을 옆으로)</span></div></div>'

def render_tail():
    out = []
    pdf = os.path.join(HERE, 'manual.pdf')
    for title, pg in [('출력 후 손질 · 맞춤 확인', FIT_PAGE)] + TAIL:  # 맞춤 쪽은 뜨기만 하고 안 넣음 (베어링 끝)
        base = os.path.join(HERE, 'img', f'phone_p{pg:02d}')
        subprocess.run(['pdftoppm', '-r', '150', '-png', '-singlefile', '-f', str(pg), '-l', str(pg), pdf, base], check=True)
        out.append((title, f'img/phone_p{pg:02d}.png'))
    return out

tail = render_tail()
pages = [rules()] + [step(s, len(STEPS)) for s in TODO] + [rotated(t, p) for t, p in tail[1:]]
open(os.path.join(HERE, 'manual_phone.html'), 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages)}</body></html>')
print(len(pages), 'pages')
