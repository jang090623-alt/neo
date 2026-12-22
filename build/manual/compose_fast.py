"""학술제용 급한 설명서 (휴대폰 세로 90x160): 목표 1 손으로 돌리는 변속기 → 목표 2 모터. 전자 부품은 모터 전원만.
그림은 img/stepNN.png 그대로, 글은 steps.json 에서 바뀐 것만 FIX 로 덮어씀. python compose_fast.py → manual_fast.html"""
import os, json, html
import compose_phone as P                       # CSS·아이콘
HERE = P.HERE; E = html.escape
S = {s['n']: s for s in P.S}
B4 = '그림에 있는 바퀴·덮개는 이번에 안 다는 부품'
B9 = '그림에 있는 링·포크·브래킷은 이번에 안 다는 부품'
FIX = {
 42: dict(tip='굳은 뒤 면 판을 눌러 보기: 양쪽 다 부드럽게 들어갔다 나와야 함'),
 '40a': dict(src=40, text='책상에서: 레버봉 Ø12×160 끝에 핑거를 에폭시로 붙이고 똑바로 세워 굳히기. 아직 기어박스에 넣지 않기'),
 29: dict(note='먼저 케이지에 붙인 센서·테이프·점퍼선을 모두 떼기'),
 30: dict(note='칼라가 끝판을 꽉 누르면 뻑뻑함. 종이 한두 장 틈(약 0.2mm)을 두고 조이기'),
 33: dict(note='끝판 A 바깥면을 MDF 왼쪽 끝에서 200mm 안쪽에 두기 (클러치·모터 자리). ' + B4),
 37: dict(text='케이지 아래에서 구멍마다 쇠구슬 → 작은 스프링 → M3×8 (머리가 바닥에 닿을 때까지). 레일 끝에 러그를 끼우고 M3×25 2개로 고정 (세 러그 홈이 일직선)',
          note='구슬이 튀어나가지 않게 손으로 막고 하기', drop=['자석']),
 40: dict(text='굳은 레버봉(핑거가 아래)을 위에서 피벗 구멍으로 내리기', note='에폭시가 다 굳은 뒤에', drop=['에폭시', '57']),
 43: dict(tip='42단계가 덜 굳었으면 43은 건너뛰고 44로. 레버가 가운데로 안 돌아올 뿐 변속은 됨'),
 47: dict(tip='급하면 에폭시 대신 테이프로 끼워 두고 전시 뒤에 붙이기'),
 48: dict(note='베어링·핀·에폭시 자리에는 그리스를 바르지 않기'),
 57: dict(text='육각 슬리브 안쪽에 에폭시를 얇게 바르고, 입력축 모터 쪽 끝에서 밀어 넣어 슬리브 끝이 축 끝에서 63.5mm(±1)에 오게. 굳히기',
          note='슬리브 바깥에 에폭시가 묻으면 클러치가 안 맞음. ' + B9),
 58: dict(note=B9), 59: dict(note='허브는 손으로 앞뒤로 쉽게 움직여야 함. ' + B9),
 61: dict(text='앞판을 덮고 M4×60 3개로 앞판 → 기둥 → 뒷판 너트까지 끝까지 조이기', note='한 개씩 끝까지 말고 3개를 번갈아 조금씩'),
 65: dict(note='브래킷 볼트가 30mm보다 길게 나와 있으면 클러치에 닿음 → 먼저 재기. 배터리는 빼 두고 하기'),
}
GLUE1, T1 = [42, '40a'], [29, 30, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48]
GLUE2, T2A, T2B = [54, 57], [53, 55, 56, 63, 64], [58, 59, 60, 61, 62, 65]
ORDER = GLUE1 + T1 + GLUE2 + T2A + T2B
NO = {k: i for i, k in enumerate(ORDER, 1)}
def N(a, b=None): return f'{NO[a]}번' if b is None else f'{NO[a]}~{NO[b]}번'
C1, C2 = '#16a34a', '#2563eb'

def step(k):
    f = FIX.get(k, {}); s = dict(S[f.get('src', k)])
    for q in ('text', 'note', 'tip'):
        if q in f: s[q] = f[q]
    call = [c for c in s['call'] if not any(c[0].startswith(d) for d in f.get('drop', []))]
    goal, col = ('목표 1', C1) if k in GLUE1 + T1 else ('목표 2', C2)
    inset = f'<div class="inset"><img src="img/inset{s["n"]:02d}.png"></div>' if s['inset'] else ''
    note = f'<div class="note">{E(s["note"])}</div>' if s['note'] else ''
    tip = f'<div class="tip">{E(s["tip"].removeprefix("확인:").strip())}</div>' if s.get('tip') else ''
    items = ''.join(f'<div class="it"><img src="{P.icon(ic)}"><b>{"×" + str(q) if q else ""}</b>{E(lab)}</div>' for lab, q, ic in call)
    glue = '<span class="rep">에폭시</span>' if k in GLUE1 + GLUE2 else ''
    txt = E(s['text']).replace('42단계', N(42)); tip = tip.replace('42단계', N(42)).replace('43은', N(43) + '은').replace('44로', N(44) + '으로')
    return f"""<div class="pg"><div class="hd"><b style="color:{col}">{NO[k]}</b>{glue}<span class="sec">{goal} · 옛 {s['n']}단계</span></div>
<div class="bar"><i style="width:{round(100 * NO[k] / len(ORDER))}%;background:{col}"></i></div><div class="pic"><img src="img/step{s['n']:02d}.png">{inset}</div>
<div class="txt" style="border-color:{col}">{txt}{note}{tip}</div><div class="call">{items}</div></div>"""

def page(title, body, col='#f39a2b'): return f'<div class="pg"><h2 style="border-color:{col}">{title}</h2>{body}</div>'
def ol(xs, start=1): return f'<ol start="{start}">' + ''.join(f'<li>{x}</li>' for x in xs) + '</ol>'
def box(t, body, col): return f'<div style="background:#fff;border-left:1.5mm solid {col};border-radius:1.5mm;padding:2mm 2.5mm;margin-bottom:2.5mm;font-size:10pt;line-height:1.45"><b style="color:{col};font-size:12pt">{t}</b><br>{body}</div>'

goal = page('학술제까지 이렇게', box('목표 1 · 꼭 완성', f'손으로 축을 돌리고 <b>레버로 1~5단·후진 변속</b><br>{N(42, 48)}. 이것만 돼도 전시할 수 있어', C1)
  + box('목표 2 · 되면 추가', f'<b>모터로 돌리기</b> (가속 페달 + 비상정지)<br>{N(54, 65)}. 19번·22번 판이 있어야 해', C2)
  + box('이번에 빼는 것', '센서 · 아두이노 · 표시 바퀴(23번 판)<br>클러치 페달(20번·21번 판) · 게임<br><span style="font-size:8.5pt;color:#555">변속은 가속 페달을 떼고 멈춘 뒤에 해. 페달을 나중에 달려면 육각 슬리브를 다시 뽑아 붙여야 해.</span>', '#6b7280')
  + '<p class="small">왼쪽 위 큰 숫자 순서대로 하면 돼. 초록 = 목표 1, 파랑 = 목표 2.<br>이 표는 학술제가 24일 낮에 시작한다고 보고 짰어.</p>')

now = page('지금 바로 할 일 (22일 밤)', ol([
  '프린터 화면에서 <b>파일 이름과 남은 시간</b>을 봐.',
  '<b>21번(페달 받침)</b>이면 멈추고 <b>19번</b>을 걸어. 21번은 이번에 안 써. <span style="color:#555">(19번을 이미 뽑았으면 22번)</span>',
  '<b>에폭시 포장</b>에서 "완전히 굳는 시간"을 읽어. 안 적혀 있으면 하루로 봐.',
  f'<b>{N(42)}과 {N("40a")}</b> 에폭시를 오늘 밤에 붙여. 이게 늦으면 전부 늦어져.',
  f'붙이고 남는 시간에 <b>{N(29)}부터</b> 조립해.']) +
  '<h2 style="margin-top:4mm">출력</h2><table style="width:100%;border-collapse:collapse;font-size:9.5pt;background:#fff"><tr style="background:#ede9df"><th>판</th><th>시간</th><th>설정</th></tr><tr><td><b>19번</b> 클러치</td><td>약 5시간</td><td>채움 40%</td></tr><tr><td><b>22번</b> 모터 받침</td><td>약 7시간 반</td><td>채움 20%</td></tr></table><p class="small">둘 다 서포트 끔 · 속도 60 · 팬 40%</p>')

when = page('언제까지 무엇을', '<style>.w td{border-bottom:.3mm solid #ddd8cc;padding:1.6mm 1.2mm;vertical-align:top;font-size:9.5pt;line-height:1.4}</style><table class="w" style="width:100%;border-collapse:collapse;background:#fff">'
  + ''.join(f'<tr><td style="width:19mm"><b>{a}</b></td><td>{b}</td></tr>' for a, b in [
   ('22일 밤', f'19번 출력 걸기<br>{N(42)}, {N("40a")} 에폭시 → {N(29, 39)} 조립'),
   ('23일 아침', f'19번 꺼내자마자 <b>{N(54, 57)} 에폭시</b><br>22번 출력 걸기'),
   ('23일 낮', f'{N(40, 48)} → <b>목표 1 완성</b>'),
   ('23일 저녁', f'{N(53, 64)}, 배선, 모터만 따로 시험'),
   ('24일 아침', f'{N(58, 65)} → 모터로 시운전')]) + '</table>'
  + box('목표 2를 포기하는 기준', f'· 23일 아침에 19번 판이 없을 때<br>· 24일 아침에 {N(54, 57)}이 덜 굳었을 때<br>그러면 <b>목표 1로 전시해.</b> 덜 굳은 채 모터를 돌리면 부서져.', '#dc2626').replace('margin-bottom', 'margin-top:4mm;margin-bottom'))

done1 = page('목표 1 완성 확인', ol([
  '중립에서 입력축을 손으로 돌려. 출력축은 안 돌아야 해.',
  '1단부터 5단까지 넣고 돌려. 출력축이 돌면 돼.',
  '후진은 레버를 <b>누르면서</b> 넣어. 출력축이 반대로 돌면 돼.',
  '안 들어가면 입력축을 조금 돌리면서 밀어.']) +
  '<h2 style="margin-top:4mm">보여 줄 숫자</h2><table class="w" style="width:100%;border-collapse:collapse;background:#fff"><tr style="background:#ede9df"><td><b>단</b></td><td><b>입력 10바퀴 돌리면</b></td></tr>'
  + ''.join(f'<tr><td><b>{g}</b></td><td>출력 {n:.1f}바퀴{x}</td></tr>' for g, n, x in [(k + '단' if k != 'R' else '후진', 10 * a / b, ' (반대 방향)' if k == 'R' else '') for k, a, b in (('1', 17, 49), ('2', 22, 44), ('3', 27, 39), ('4', 31, 35), ('5', 36, 30), ('R', 17, 41))])
  + '</table><p class="small">출력축 끝에 테이프로 작은 깃발을 붙이면 도는 게 잘 보여.</p>', C1)

def wbox(x, y, w, h, t, sub='', fill='#fff'): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="#374151" stroke-width="3"/><text x="{x+w/2}" y="{y+h/2+(-4 if sub else 10)}" text-anchor="middle" font-size="27" font-weight="700">{t}</text>' + (f'<text x="{x+w/2}" y="{y+h/2+26}" text-anchor="middle" font-size="21" fill="#4b5563">{sub}</text>' if sub else '')
R, K, U = '#dc2626', '#111827', '#2563eb'
wsvg = f'''<svg viewBox="0 0 820 900" style="display:block;width:82mm;background:#fff;border-radius:2mm" font-family="'Noto Sans CJK KR',sans-serif">
<g fill="none" stroke-width="11"><path d="M150,150 V230" stroke="{R}"/><path d="M150,310 V480 H290" stroke="{R}"/><path d="M530,480 H690 V560" stroke="{R}"/></g>
<g fill="none" stroke-width="6" stroke="{U}"><path d="M150,390 H300 M480,390 H640 V330 H700 V250 H640"/></g>
<g fill="none" stroke-width="11" stroke="{K}"><path d="M60,150 V850 H520 V670"/></g><path d="M400,190 H340 V60 H240" fill="none" stroke="{K}" stroke-width="6"/><path d="M680,670 V740" stroke="#6b7280" stroke-width="9"/><path d="M480,610 H400" stroke="#6b7280" stroke-width="7"/>
<circle cx="150" cy="390" r="11" fill="{U}"/>
{wbox(30, 30, 210, 120, '12V 배터리', '(−)　　　(+)', '#fef3c7')}{wbox(80, 230, 140, 80, '퓨즈 15A', '', '#ffedd5')}
{wbox(300, 350, 180, 80, '비상정지', 'NC 단자 2개', '#fee2e2')}
<rect x="400" y="150" width="240" height="130" rx="10" fill="#dbeafe" stroke="#374151" stroke-width="3"/><text x="520" y="205" text-anchor="middle" font-size="27" font-weight="700">릴레이 코일</text><text x="412" y="255" font-size="24" font-weight="700">86</text><text x="600" y="255" font-size="24" font-weight="700">85</text>
<rect x="290" y="440" width="240" height="90" rx="10" fill="#dbeafe" stroke="#374151" stroke-width="3"/><text x="410" y="480" text-anchor="middle" font-size="27" font-weight="700">릴레이 접점</text><text x="302" y="516" font-size="24" font-weight="700">30</text><text x="488" y="516" font-size="24" font-weight="700">87</text>
{wbox(480, 560, 300, 110, '키트 컨트롤러', '(−)　　　　　　(+)', '#dcfce7')}{wbox(150, 570, 250, 80, '가속 페달', '키트 커넥터 그대로')}{wbox(570, 740, 220, 80, '모터', '키트 커넥터 그대로')}
<text x="165" y="355" font-size="22" fill="{R}">굵은 선</text><text x="490" y="378" font-size="22" fill="{U}">가는 선</text><text x="85" y="885" font-size="22">배터리 (−)는 두 곳: 컨트롤러 (−), 릴레이 86</text></svg>'''
wire = page('모터 배선 (아두이노 없음)', wsvg + '<div class="txt" style="font-size:9.5pt;font-weight:500;border-color:#2563eb">빨강·검정은 <b>굵은 선(1.5mm² 이상)</b>, 파랑은 가는 선이야. 릴레이는 한 개이고 그림에서만 코일과 접점을 나눠 그렸어.<div class="note">배터리는 맨 마지막에 연결. 릴레이 소켓의 선 색은 제품마다 다르니 단자 번호(30·87·85·86)를 보고 연결</div></div>', C2)

mtest = page('모터만 따로 시험', '<p style="font-size:10pt;margin:0 0 2mm">클러치에 끼우기 <b>전에</b> 책상에서 해. 모터는 꽉 잡아 고정해.</p>' + ol([
  '비상정지를 눌러 놓고 배터리를 연결해.',
  '가속 페달에서 발을 떼고 비상정지를 돌려 풀어. <b>딸깍</b> 소리가 나고 모터는 멈춰 있어야 해.',
  '페달을 살짝 밟아. 모터가 천천히 돌면 돼.',
  '도는 중에 비상정지를 눌러. <b>바로 힘이 끊겨야</b> 해.',
  '배터리를 빼.']) + box('이러면 멈추기', '· 페달을 뗐는데 돈다 → 배터리 빼고 페달 커넥터 확인<br>· 비상정지를 눌러도 돈다 → 배선이 틀림. <b>전시하지 않기</b><br>· 비상정지를 풀어도 딸깍 소리가 없다 → NC 단자인지, 85·86 선 확인', '#dc2626'), C2)

run = page('모터로 시운전', ol([
  '중립. 페달을 살짝 → 입력축만 돌고 출력축은 멈춰 있기.',
  '페달을 떼고 <b>다 멈춘 뒤</b> 1단. 페달을 살짝 → 출력축이 돌기.',
  '멈추고 2단, 3단, 4단, 5단, 후진도 똑같이.',
  '비상정지를 한 번 더 시험하기.']) + box('꼭 지킬 것', '· 변속은 <b>페달을 떼고 다 멈춘 뒤에만</b><br>· 출력축이 안 도는데 모터 소리가 나면 <b>바로 페달 떼기</b><br>· 비상정지를 풀기 전에 페달에서 발 떼기 (밟고 있으면 바로 돎)<br>· 한 명은 비상정지에 손 대고 있기', '#dc2626')
  + box('단에 안 들어가면', '멈춘 상태에서 레버를 살짝 밀면서 출력축을 손으로 조금 돌려. 이때 비상정지는 눌러 둬.', C2), C2)

trouble = [('레버가 단에 안 들어감', '축을 손으로 조금 돌리면서 밀기'), ('달리다 단이 빠짐', '그 기어의 핀이 짧음 → 인두로 데워 6mm 나오게'),
  ('중립인데 출력축이 돎', '핀이 7mm보다 김 → 줄로 갈기'), ('기어가 뻑뻑함', '끝 칼라를 0.2mm 띄워 다시 조이고 톱니에 그리스'), ('레일이 밀려서 포크가 안 움직임', '레일 칼라의 M3를 더 조이기'),
  ('레버가 가운데로 안 돌아옴', f'변속은 되니 그대로 전시. 나중에 {N(43)} 확인'), ('모터는 도는데 입력축이 안 돎', '육각 슬리브 에폭시가 떨어짐 → 모터는 포기하고 손으로 돌리기'), ('모터가 전혀 안 돎', '비상정지 풀림, 퓨즈, 배터리 (−) 순서로 확인')]
fix = page('안 될 때', '<table class="w" style="width:100%;border-collapse:collapse;background:#fff"><tr style="background:#ede9df"><td style="width:32mm"><b>증상</b></td><td><b>할 일</b></td></tr>' + ''.join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a, b in trouble) + '</table>')
show = page('전시 날', ol(['관람객 손이 닿지 않게 <b>상자나 줄로 막기</b>. 덮개가 없어서 기어와 클러치에 손가락이 낄 수 있어.', '긴 머리, 목도리, 장갑은 기계에서 멀리.', '관람객에게는 <b>레버만</b> 맡기고, 페달과 비상정지는 우리가 잡기.', '모터는 짧게 돌리고, 클러치가 뜨거우면 쉬기.', '쉴 때는 비상정지를 누르고 배터리 빼기.'])
  + '<h2 style="margin-top:4mm">챙길 것</h2><p style="font-size:10pt;line-height:1.6;margin:0">육각렌치 2.5·3·4 · 드라이버 · 여분 M3·M4 나사 · 그리스 · 순간접착제 · 테이프 · 퓨즈 · 충전한 배터리 · 멀티미터</p>'
  + box('한 문장 설명', '"기어 크기를 바꿔 물려서, 1단은 느리지만 힘이 세고 5단은 빠르지만 힘이 약해요."', C1).replace('margin-bottom', 'margin-top:4mm;margin-bottom'))

# ---- 7번(옛 35)은 확대 그림 3쪽 (fig7/*.png: 실제 부품 모델을 확대해 그린 것) ----
def step35():
    t = lambda x, y, s, z=30, c='#111827', a='start': f'<text x="{x}" y="{y}" font-size="{z}" font-weight="700" fill="{c}" text-anchor="{a}">{s}</text>'
    num = lambda x, y, n: f'<circle cx="{x}" cy="{y}" r="27" fill="#16a34a"/>' + t(x, y + 11, n, 32, '#fff', 'middle')
    fig = lambda w, h, body: f'<svg viewBox="0 0 {w} {h}" style="display:block;width:82mm;background:#fff;border-radius:2mm;margin-bottom:2.5mm" font-family="\'Noto Sans CJK KR\',sans-serif">{body}</svg>'
    im = lambda k, x, y, w, h: f'<image href="fig7/{k}.png" x="{x}" y="{y}" width="{w}" height="{h}"/>'
    line = lambda x1, x2, y: f'<path d="M{x1},{y} H{x2}" stroke="#16a34a" stroke-width="4"/>'
    down = lambda x, y, l: f'<path d="M{x},{y} v{l}" stroke="#dc2626" stroke-width="16"/><path d="M{x-28},{y+l-4} h56 l-28,38 z" fill="#dc2626"/>'
    def pg(i, title, f, txt):
        return f"""<div class="pg"><div class="hd"><b style="color:{C1}">{NO[35]}-{i}</b><span class="sec">{title}</span></div>
<div class="bar"><i style="width:{round(100 * NO[35] / len(ORDER))}%;background:{C1}"></i></div>{f}<div class="txt" style="border-color:{C1};font-weight:500">{txt}</div></div>"""
    rows = [(1, 677, 640, '와셔 (플라스틱)', '바깥 18.6 · 두께 2.5mm'), (2, 505, 640, '큰 스프링', '바깥 18 · 길이 25mm'), (3, 333, 640, '와셔 (플라스틱)', '1번과 같은 것'), (4, 243, 700, '뚜껑', '구멍을 통 구멍에 맞추기'), (5, 100, 670, '나사 M3×8 두 개', '뚜껑을 누른 채 조이기')]
    a = fig(1130, 1100, im('a', 0, 0, 1000, 1100) + ''.join(line(x, 738, y) + num(765, y, n) + t(802, y + 2, m, 34) + t(802, y + 38, q, 25, '#4b5563') for n, y, x, m, q in rows) + t(760, 880, '포크의 통', 31) + t(760, 916, '뚫린 큰 쪽이 위로', 22, '#4b5563'))
    b = fig(1480, 960, im('b', 0, 130, 640, 790) + im('c', 840, 130, 640, 790) + t(320, 50, '누르기 전', 44, '#111827', 'middle') + t(1160, 50, '누르고 조인 뒤', 44, '#16a34a', 'middle') + down(320, 70, 70)
      + '<path d="M610,310 h50 M610,456 h50 M635,310 V456" stroke="#dc2626" stroke-width="6"/>' + t(675, 375, '약 8mm', 42, '#dc2626') + t(675, 420, '떠 있음', 34, '#dc2626') + t(740, 935, '속이 보이게 반으로 자른 그림', 34, '#4b5563', 'middle'))
    lab = lambda x, y, x2, y2, s: f'<path d="M{x},{y} L{x2},{y2}" stroke="#16a34a" stroke-width="5"/><rect x="{x-82}" y="{y-34}" width="164" height="50" rx="10" fill="#16a34a"/>' + t(x, y + 2, s, 30, '#fff', 'middle')
    d = fig(950, 790, im('d', 0, 90, 950, 700) + lab(105, 260, 150, 430, '1-2단') + lab(300, 180, 355, 325, '3-4단') + lab(490, 130, 520, 245, '5단-후진') + t(20, 48, '↙ 레버 쪽', 36, '#dc2626') + t(930, 48, '모터 쪽 ↗', 36, '#dc2626', 'end'))
    return pg(1, '포크 통에 이 순서로 넣기', a, '<b>책상에서 하면 쉬워.</b> 이미 걸어 둔 포크는 위로 들어 빼면 돼.<br>아래에서부터 <b>1 → 2 → 3 → 4 → 5</b> 순서로 넣어. 포크 3개 모두 똑같이.<div class="note">쇠 와셔(바깥 8mm) 말고 3D프린터로 뽑은 와셔. 6mm 봉이 구멍에 들어가야 맞아</div>') \
      + pg(2, '뚜껑 누르고 나사 조이기', b, '1. 뚜껑을 올리면 스프링 때문에 <b>8mm쯤 떠 있어.</b> 정상이야.<br>2. 뚜껑이 통에 <b>딱 붙을 때까지 꾹</b> 눌러.<br>3. 누른 채로 나사 2개를 조여.<div class="note">스프링이 튈 수 있으니 얼굴을 가까이 대지 말기. 플라스틱에 바로 박는 나사라 끝에 닿으면 그만 돌리기</div>') \
      + pg(3, '포크를 다시 걸기', d, '포크 3개를 링 홈에 위에서 걸어.<br><b>뚜껑(주황) 방향</b><br>· 1-2단, 3-4단: <b>모터 쪽</b><br>· 5단-후진: <b>레버 쪽</b><div class="tip">뚜껑과 통 사이에 틈이 없고, 구멍으로 6mm 봉이 들어가면 끝</div>')

st = lambda ks: ''.join(step35() if k == 35 else step(k) for k in ks)
out = [goal, now, when, st(GLUE1 + T1), done1, st(GLUE2 + T2A), wire, mtest, st(T2B), run, fix, show]
open(os.path.join(HERE, 'manual_fast.html'), 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{P.CSS}\ntd,th{{text-align:left;padding:1.2mm}}</style></head><body>{"".join(out)}</body></html>')
print(NO)
