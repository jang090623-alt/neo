"""휴대폰용 남은 조립 설명서 (세로 90x160mm): 순서 + 27단계부터 + 배선·시운전. 게임 내용 없음.
글 쪽은 compose.py (--rest) 의 것을 세로로 흘려 넣고, 배선 그림 2쪽만 가로 쪽(160x113)."""
import os, sys, json, html
sys.argv.append('--rest')
import compose as C
from step27_cards import cards
HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, 'steps.json')))
E = html.escape
def icon(k): return 'img/icon_' + k.replace(':', '_').replace('/', '_') + '.png'

STEPS = [s for s in S if s['sec'] != '완성']
TODO = [s for s in STEPS if s['n'] not in C.DONE_STEPS]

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
.pic { position: relative; background: #fff; border-radius: 2mm; height: 54mm; display: flex; align-items: center; justify-content: center; overflow: hidden }
.pic > img { max-width: 100%; max-height: 100% }
.inset { position: absolute; right: 1.5mm; bottom: 1.5mm; width: 26mm; height: 26mm; border-radius: 50%; border: 0.6mm solid #2f6fb7; overflow: hidden; background: #fff }
.inset img { width: 100%; height: 100% }
.txt { margin-top: 2.5mm; background: #fff; border-left: 1.5mm solid #f39a2b; border-radius: 1.5mm; padding: 2mm 2.5mm; font-size: 11.5pt; font-weight: 700; line-height: 1.4 }
.note { font-size: 9pt; font-weight: 500; color: #9a3412; margin-top: 1.2mm }
.tip { font-size: 9pt; font-weight: 500; color: #1d4ed8; margin-top: 1.2mm }
.note:before { content: '주의 · '; font-weight: 800 } .tip:before { content: '확인 · '; font-weight: 800 }
.call { margin-top: 2.5mm; display: flex; flex-wrap: wrap; gap: 1.5mm }
.it { width: 19.3mm; background: #fff; border: 0.4mm solid #c9d6ea; border-radius: 1.5mm; text-align: center; font-size: 6.3pt; line-height: 1.15; padding: 0.8mm }
.it img { width: 12mm; height: 12mm; object-fit: contain; display: block; margin: 0 auto }
.it b { display: block; font-size: 9pt; color: #2f6fb7 }
@page land { size: 160mm 113mm; margin: 0 }
.land { page: land; width: 160mm; height: 113mm; overflow: hidden; background: #fff; page-break-after: always; position: relative }
.land > div { width: 297mm; height: 209mm; zoom: 0.5387; overflow: hidden }
@page flow { size: 90mm 160mm; margin: 4mm }
.flow { page: flow; page-break-after: always; font-size: 9.5pt; line-height: 1.45 }
.flow table { border-collapse: collapse; width: 100%; margin-bottom: 3mm } .flow td, .flow th { border-bottom: 0.3mm solid #ddd8cc; padding: 1.1mm 1.2mm; text-align: left; vertical-align: top; font-size: 8pt !important; white-space: normal !important } .flow th { background: #ede9df } .flow tr, .flow li { break-inside: avoid }
.flow p, .flow li { font-size: 8.5pt !important; margin: 0 0 1.2mm }
.flow table { table-layout: fixed; overflow-wrap: anywhere } .pins .small { display: none } .flow th:first-child { width: 15mm }
.plan th:nth-child(3) { width: 17mm } .plan th:nth-child(5) { width: 15mm } .tests th:nth-child(1) { width: 5mm } .tests th:nth-child(2) { width: 17mm }
.plan td:nth-child(4), .plan th:nth-child(4) { display: none }
h1 { font-size: 20pt; margin: 6mm 0 3mm } h2 { font-size: 13pt; margin: 0 0 2mm; border-bottom: 0.5mm solid #f39a2b; padding-bottom: 1mm }
ol { padding-left: 5mm; margin: 0 } li { font-size: 9.5pt; margin-bottom: 1.8mm; line-height: 1.4 } li b { color: #b42318 }
.small { font-size: 8pt; color: #555; line-height: 1.5 }
"""

def step(s, total):
    if s['n'] == 27: return card_pages(s, total)
    if s.get('figs'): return fig_pages(s, total)
    rep = f'<span class="rep">{E(s["rep"])}</span>' if s['rep'] else ''
    inset = f'<div class="inset"><img src="img/inset{s["n"]:02d}.png"></div>' if s['inset'] else ''
    note = f'<div class="note">{E(s["note"])}</div>' if s['note'] else ''
    tip = f'<div class="tip">{E(s["tip"].removeprefix("확인:").strip())}</div>' if s.get('tip') else ''
    items = ''.join(f'<div class="it"><img src="{icon(ic)}"><b>{"×" + str(q) if q else ""}</b>{E(lab)}</div>' for lab, q, ic in s['call'])
    pct = round(100 * s['n'] / total)
    return f"""<div class="pg"><div class="hd"><b>{s['n']}</b>{rep}<span class="sec">{E(s['sec'])}</span></div>
<div class="bar"><i style="width:{pct}%"></i></div><div class="pic"><img src="img/step{s['n']:02d}.png">{inset}</div>
<div class="txt">{E(s['text'])}{note}{tip}</div><div class="call">{items}</div></div>"""

def card_pages(s, total):
    cs = cards()
    return ''.join(f'<div class="pg"><div class="hd"><b>{s["n"]}</b><span class="sec" style="font-size:10pt;font-weight:700">{i} / {len(cs)}</span></div><div class="bar"><i style="width:{round(100 * i / len(cs))}%"></i></div><div style="font-size:15pt;font-weight:800;margin:0 0 2mm">{i}. {t}</div>{g}<div class="txt" style="font-weight:500">{x}</div></div>' for i, (t, g, x) in enumerate(cs, 1))

def fig_pages(s, total):
    hd = f'<div class="hd"><b>{s["n"]}</b><span class="sec">{E(s["sec"])}</span></div><div class="bar"><i style="width:{round(100 * s["n"] / total)}%"></i></div>'
    pic = lambda f: f'<img src="img/{f}.svg" style="display:block;width:82mm;border-radius:2mm">'
    return f"""<div class="pg">{hd}{pic(s['figs'][0])}<div class="txt">{E(s['text'])}<div class="note">{E(s['note'])}</div></div></div>
<div class="pg">{hd}{pic(s['figs'][1])}<div class="txt" style="font-weight:500"><ol>{''.join(f'<li style="font-size:11pt">{E(h)}</li>' for h in s['how'])}</ol></div></div>"""

def rules():
    return """<div class="pg"><h2>시작 전에 꼭</h2><ol>
<li><b>핀·너트는 인두로 데워서</b> 넣기. 망치 금지.</li>
<li><b>베어링은 바이스로</b> 바깥 링을 고르게 눌러 넣기.</li>
<li><b>에폭시는 정해진 곳만</b>: 입력 기어 · 허브 · 아이들러 축 · 고무 호스 · 핑거 · 손잡이 · 클러치 육각 슬리브 · 강철 와셔 · 중립 피스톤 턱 링. <b>출력 기어 · 베어링 · 슬리브 · 클러치 허브</b>에는 묻히지 않기.</li>
<li><b>그리스는 톱니·허브·레일·게이트 홈만</b> 얇게.</li>
<li><b>클러치 조절나사는 M5×10</b>을 끝까지.</li>
<li>15번 판 <b>러그 3개 홈 안 서포트</b>는 조립 전에 끝까지 긁어내기.</li>
<li>1~26번 단계는 끝나서 뺐음. 단계 번호는 큰 설명서와 같음.</li>
<li><b>비상정지</b>는 손 닿는 곳에. 모터가 돌 때 기어·클러치에 손 넣지 않기.</li></ol>
<p class="small" style="margin-top:3mm">공구: 인두 · 바이스 · 육각렌치 2.5/3/4 · 캘리퍼스 · 칼·줄·사포 · 에폭시 · 순간접착제 · 멀티미터 · 11cm 받침(책)</p></div>"""

def inner(page):
    """compose.py 가로 쪽에서 틀(pg·pad)만 벗기기"""
    return page.replace('<div class="pg"><div class="pad"', '<div><div', 1)

def flow(page, cls=''): return f'<div class="flow {cls}">{inner(page)}</div>'
def land(page): return f'<div class="land"><div style="padding:6mm 10mm">{inner(page)}</div></div>'

pages = [flow(C.plan_page(TODO), 'plan'), rules()] + [step(s, len(STEPS)) for s in TODO] + [land(C.wiring_page()), land(C.throttle_page())] + [flow(C.arduino_page().replace('왼쪽 표', '위 표'), 'pins'), flow(C.fw_page(), 'tests'), flow(C.trouble_page())]
pages.append(flow(C.end_page().split('<div style="flex:1')[0] + '</div></div>'))
open(os.path.join(HERE, 'manual_phone.html'), 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages)}</body></html>')
print(len(pages), 'pages')
