import re, json, datetime

rows = []
for line in open('raw.tsv', encoding='utf-8'):
    line = line.rstrip('\n')
    if not line:
        continue
    folder, rel, mb, date, dur = line.split('|')
    name = rel.split('\\')[-1]
    secs = None
    if dur:
        h, m, s = map(int, dur.split(':'))
        secs = h * 3600 + m * 60 + s
    rows.append(dict(folder=folder, rel=rel, name=name, mb=float(mb.replace(',', '.')), date=date, secs=secs))

U = 'C:\\Users\\다인에듀\\'
LOC = {
    'Downloads': U + 'Downloads',
    'FC안양 직관 영상': 'E:\\FC안양 직관 영상',
    'dainedu_gender_video': U + 'Documents\\dainedu_gender_video',
    'Unidad1_voice': U + 'Videos\\Unidad1_voice',
    'AI야근토크쇼': U + 'Videos\\AI야근토크쇼',
    'DR_baseball': U + 'Videos\\DR_baseball',
    'G126': 'C:\\CLAUDE CODE\\spanish-videos\\스페인어문법_1-126강',
    'ENG': 'C:\\CLAUDE CODE\\grammar-videos\\videos',
    'SALES': 'C:\\CLAUDE CODE\\sales-videos\\videos',
    'INTRO': 'C:\\CLAUDE CODE',
    '여행최종': 'D:\\최종영상\\여행스페인어',
    '문법최종': 'D:\\최종영상\\문법',
}
def loc(folder):
    if folder.startswith('O:'):  # 사무실 PC OneDrive 동기화 폴더
        return U + 'OneDrive\\ClaudeSync\\from-office\\' + folder[2:]
    if folder.startswith('HR최종:'):
        return 'D:\\최종영상\\HR\\' + folder[5:]
    if folder.startswith('HR:'):
        return 'C:\\CLAUDE CODE\\hr-videos\\' + folder[3:] + '\\videos'
    return LOC.get(folder, U + 'Downloads\\' + folder)

# 다운로드에서 D드라이브로 옮긴 파일 (폴더|파일명)
MOVED = set(open('moved.txt', encoding='utf-8').read().splitlines())
def fpath(f):
    if f['folder'] + '|' + f['rel'] in MOVED:
        return 'D:\\C드라이브에서_옮긴_파일\\Downloads\\' + ('' if f['folder'] == 'Downloads' else f['folder'] + '\\') + f['rel']
    return loc(f['folder']) + '\\' + f['rel']

def gh(repo):
    return f'https://yalli2.github.io/{repo}/'

# --- series definitions -------------------------------------------------
# match(row) -> episode key (str) or None ; label(key, row) -> title
def num_key(pattern):
    def f(r):
        m = re.search(pattern, r['name'])
        return m.group(1) if m else None
    return f

def clean_title(name, strip):
    t = name.rsplit('.', 1)[0]
    for s in strip:
        t = re.sub(s, '', t)
    return t.replace('_', ' ').strip()

TITLES = json.load(open('titles.json', encoding='utf-8'))

def vol_key(prefix):
    # '산업스페인어2_7강' -> '2-07'
    def f(r):
        m = re.match(prefix + r'(\d+)_(\d+)강', r['name'])
        return f"{int(m.group(1))}-{int(m.group(2)):02d}" if m else None
    return f

# D:\최종영상\HR 폴더 이름
FINAL_HR = {'talk-bridge': 'TALK BRIDGE', 'talk-easy': 'TALK EASY', 'mic-leader': 'MIC LEADER', 'spark': 'SPARK'}

def hr(id, folder, brand, name, planned, site, desc):
    return dict(id=id, name=f'{brand} — {name}', cat='HR 프로그램', planned=planned, site=gh(site), voice='', desc=desc,
                match=lambda r: r['folder'] in ('HR:' + folder, 'HR최종:' + FINAL_HR.get(folder, '')) and re.search(r'_(\d+)[장강]_', r['name']).group(1),
                strip=[r'^[A-Z ]+_'])

SERIES = [
  dict(id='basic_grammar', name='기초 스페인어 문법 — 필기노트 강의', cat='스페인어 강의', planned=31,
       site=gh('dainedu_spanish_basic_grammar'), voice='ElevenLabs Chris',
       desc='본인 교재 「기초 스페인어 문법」 서론+30장. 12/26~27에 31편 전체를 수정본으로 다시 만들었고, 12/27~30에 31편 모두 2차 수정본(수정2)으로 다시 만듦. Cloudflare Stream 동영상 강의실(dainedu_spanish_basic_grammar_class)로도 연결.',
       match=lambda r: (r['folder'] in ('기초스페인어문법_강의영상', 'O:기초문법_수정2')) and (re.search(r'_(서론|\d+장)_', r['name']).group(1)),
       strip=[r'^기초스페인어문법_', r'_필기노트', r'_수정2?$']),
  dict(id='dele_a1', name='DELE A1 — 필기노트 강의', cat='스페인어 강의', planned=12, site=gh('dele_a1'), voice='ElevenLabs Chris',
       desc='DELE A1 대비 12강. 1강은 v3·v4 등 여러 번 다듬음.',
       match=lambda r: (r['name'].startswith('DELE_A1_')) and re.search(r'_(\d+)강_', r['name']).group(1),
       strip=[r'^DELE_A1_', r'_필기노트', r'_v\d+$']),
  dict(id='dele_a2', name='DELE A2 — 필기노트 강의', cat='스페인어 강의', planned=14, site=gh('dele_a2'), voice='ElevenLabs Chris',
       desc='DELE A2 대비 14강.',
       match=lambda r: (r['folder'] == 'DELE_A2') and re.search(r'_(\d+)강_', r['name']).group(1),
       strip=[r'^DELE_A2_', r'_필기노트']),
  dict(id='dele_b1', name='DELE B1 — 필기노트 강의', cat='스페인어 강의', planned=16, site=gh('dainedu_dele_b1'), voice='ElevenLabs Chris',
       desc='DELE B1 대비 16강.',
       match=lambda r: (r['name'].startswith('DELE_B1_')) and re.search(r'_(\d+)강_', r['name']).group(1),
       strip=[r'^DELE_B1_', r'_필기노트']),
  dict(id='dele_b2', name='DELE B2 대비반 — 필기노트 강의', cat='스페인어 강의', planned=20, site=gh('dainedu_dele_b2'), voice='ElevenLabs Chris',
       desc='DELE B2 대비 20강.',
       match=lambda r: (r['folder'] == 'DELE_B2_대비반') and re.search(r'_(\d+)강_', r['name']).group(1),
       strip=[r'^DELE_B2_', r'_필기노트']),
  dict(id='dele_c1', name='DELE C1 — 필기노트 강의', cat='스페인어 강의', planned=20, site=gh('dainedu_dele_c1'), voice='ElevenLabs Chris + 스페인어 원어민',
       desc='교재 「다인에듀 DELE C1 완성」 20강. 3D 그래픽 필기노트 스타일, 길이 제한 없이 자세하게(약 15~17분). 2·9~17강은 발음 수정본까지 반영.',
       check='20강 중 8강 완성 영상을 C·D·E드라이브에서 찾지 못했습니다.',
       nolen=True,
       match=lambda r: (r['folder'].startswith('DELE_C1_') and r['name'].startswith('DELE_C1_')) and re.search(r'_(\d+)강_', r['name']).group(1),
       strip=[r'^DELE_C1_', r'_필기노트', r'_발음수정', r'_v\d+$']),
  dict(id='dele_c2', name='DELE C2 — 필기노트 강의', cat='스페인어 강의', planned=20, site=gh('dainedu_dele_c2'), voice='ElevenLabs Chris + 스페인어 원어민',
       desc='교재 「다인에듀 DELE C2 완성」 20강. C1과 같은 방식(약 14~18분). 12/13 새벽 1~20강 모두 제작. Cloudflare Stream 동영상 강의실(dele_c2_class)로도 연결.',
       nolen=True,
       match=lambda r: (r['folder'] == 'DELE_C2_작업') and re.search(r'_(\d+)강_', r['name']).group(1),
       strip=[r'^DELE_C2_', r'_필기노트']),
  dict(id='travel', name='여행 스페인어 — 필기노트 강의', cat='스페인어 강의', planned=33, site=gh('travel_spanish'), voice='ElevenLabs Chris',
       desc='Pasaporte ¡Vámonos! 여행회화 33과. 동영상 강의실(travel_spanish_class)로도 연결. 12/25~28에 33과 전체를 수정본(5분 18초~7분 30초)으로 다시 만들었고, 제미나이 검수에서 나온 부분을 고쳐 12/29 오전에 다시 출력까지 마침. 최종본 33편은 D드라이브 최종영상 폴더에 있음.',
       match=lambda r: (r['folder'] in ('여행스페인어_강의영상', '여행최종')) and re.search(r'_(\d+)과_', r['name']).group(1),
       strip=[r'^여행스페인어_', r'_필기노트', r'_수정$']),
  dict(id='confusing', name='헷갈리는 스페인어', cat='스페인어 강의', planned=20, site=gh('confusing_spanish'), voice='ElevenLabs',
       desc='학습자가 가장 헷갈리는 토픽 20강.',
       match=lambda r: (r['folder'] == '헷갈리는 스페인어') and re.search(r'^(\d+)강_', r['name']).group(1),
       strip=[r'_헷갈리는스페인어']),
  dict(id='portuguese', name='브라질 포르투갈어 문법 — 필기노트 강의', cat='다른 언어 강의', planned=31, site=gh('Por_Gra'), voice='ElevenLabs Chris',
       desc='서론+29과+부록. ClassIn 12월 포르투갈어 기초 문법 코스에 사용.',
       match=lambda r: (r['folder'] == '포르투갈어문법_강의영상') and re.search(r'_(서론|부록|\d+과)_', r['name']).group(1),
       strip=[r'^포르투갈어문법_', r'_필기노트']),
  dict(id='coreano', name='Coreano Básico — 한국어 기초 (스페인어권 대상)', cat='다른 언어 강의', planned=16, site=gh('coreano_basico'), voice='루시아(멕시코 여성) + Chris',
       desc='스페인·중남미 대상 한국어 기초 16강, 대화형 판서 스타일. ClassIn "Clase de español" 12월 코스. 영상은 PC와 GitHub 저장소에 있고, Cloudflare Stream 동영상 강의실(coreano_basico_class)로도 연결.',
       match=lambda r: r['folder'] == 'coreano_basico_강의영상' and str(int(re.search(r'_(\d+)강', r['name']).group(1))),
       titles={str(n): f'Lección {n}' for n in range(1, 17)}, strip=[]),
  dict(id='catalan', name='카탈루냐어 문법 — 필기노트 강의', cat='다른 언어 강의', planned=21, site=gh('catalan_grammar'), voice='ElevenLabs Chris',
       desc='catalan_grammar 사이트 21장 기준.',
       check='작업 기록에는 "제작 완료"로 되어 있지만, C·D·E드라이브에서 1과만 찾았습니다. 나머지 파일이 다른 곳에 있는지 확인이 필요합니다.',
       match=lambda r: (r['folder'] == '카탈루냐어문법_강의영상') and re.search(r'_(\d+)과_', r['name']).group(1),
       strip=[r'^카탈루냐어문법_', r'_필기노트']),
  dict(id='jlpt', name='JLPT N5 일본어 문법 — 필기노트 강의', cat='다른 언어 강의', planned=80, site=gh('Jap_Gra_N5'), voice='ElevenLabs Chris',
       desc='Jap_Gra_N5 사이트 80과 기준. 1과는 2분 48초판과 2분판 두 가지.',
       check='작업 기록에는 "제작 완료"로 되어 있지만, C·D·E드라이브에서 1과 샘플만 찾았습니다.',
       match=lambda r: (r['folder'] == 'JLPT_N5_강의영상') and re.search(r'_(\d+)과_', r['name']).group(1),
       strip=[r'^JLPT_N5_', r'_필기노트', r'_2분']),
  dict(id='hsk1', name='HSK 1 중국어 — 필기노트 강의', cat='다른 언어 강의', planned=None, site=gh('hsk_1_cb'), voice='ElevenLabs Chris',
       desc='1과 샘플만 제작된 상태.',
       match=lambda r: (r['folder'] == 'HSK1_강의영상') and re.search(r'_(\d+)과_', r['name']).group(1),
       strip=[r'^HSK1_', r'_필기노트']),
  dict(id='grammar126', name='스페인어 문법 1~126강', cat='스페인어 강의', planned=126, site=None, voice='ElevenLabs',
       desc='명사의 성부터 vos 동사 변화까지 126강(약 17시간). 12/23~25 제작. 12/30에 126강 제미나이 검수를 마치고, 오류가 확인된 33강을 고쳐 다시 출력함(D드라이브 최종영상\\문법). 동영상 강의실 사이트 영상도 12/30에 교체.',
       match=lambda r: r['folder'] in ('G126', '문법최종') and re.match(r'(\d+)강_', r['name']).group(1),
       strip=[r'^\d+강_']),
  dict(id='construction', name='건설 스페인어 (Español en Obra) 1~3권', cat='스페인어 강의', planned=len(TITLES['construction']), site=gh('construction_spanish_1'), voice='ElevenLabs Chris + 스페인어 원어민',
       desc='1권 10강 · 2권 12강 · 3권 12강, 모두 34강 계획. 1권은 완성. 2권은 12강, 3권은 2·3강과 8~12강이 남음(모두 8강). 12/29에는 3강(2-1·2-2·3-1)을 새로 만들고 4강(1-7·1-8·2-4·2-9)을 다시 출력함. 12/30 오전에는 검수에서 나온 부분을 고쳐 7강(1-6·1-8·1-9·1-10·2-7·3-6·3-7)을 다시 출력함. 번호는 권-강.',
       match=lambda r: '1-01' if r['folder'].startswith('건설스페인어_') else r['folder'] == 'O:건설스페인어_수정본' and vol_key('건설스페인어')(r),
       titles=TITLES['construction'], strip=[]),
  dict(id='industry', name='산업 스페인어 공통편 (안전·품질·생산·설비·계약)', cat='스페인어 강의', planned=len(TITLES['manufacturing']), site=None, voice='ElevenLabs Chris + 스페인어 원어민',
       desc='1단원 안전 · 2단원 품질 · 3단원 생산 · 4단원 설비 · 5단원 계약·노무 · 6단원 부록(3강), 모두 63강 계획. 12/29 오전에 63강 모두 완성. 제미나이 검수에서 나온 부분을 고친 수정본으로 12/29 오후~12/30 아침에 63강 전체를 교체했고, 동영상 강의실 사이트 영상도 12/30에 교체. 같은 파일이 D드라이브 최종영상\\제조업에도 있음. 번호는 단원-강.',
       match=lambda r: r['folder'] == 'O:산업스페인어' and vol_key('산업스페인어')(r),
       titles=TITLES['manufacturing'], strip=[]),
  dict(id='semicon', name='산업 스페인어 반도체편', cat='스페인어 강의', planned=len(TITLES['semiconductor']), site=None, voice='ElevenLabs Chris + 스페인어 원어민',
       desc=f"오리엔테이션 + 11개 단원, 대본 기준 모두 {len(TITLES['semiconductor'])}강 계획. 번호는 단원-강.",
       match=lambda r: r['folder'] == 'O:산업스페인어_반도체편' and ('0-orient' if '오리엔테이션' in r['name'] else vol_key('산업스페인어_반도체')(r)),
       titles={**TITLES['semiconductor'], '0-orient': '교재 안내와 학습 방법 (오리엔테이션)'}, strip=[]),
  dict(id='english', name='영어 문법 Unit 1~10', cat='다른 언어 강의', planned=None, site=None, voice='9과만 음성',
       desc='영어 문법 1~10과 모션그래픽 영상. 12/20 제작.',
       check='10편 중 9과만 음성이 들어간 버전이 있고, 나머지 9편은 화면만 있는 무음 영상입니다. 음성을 넣을지 정해야 합니다.',
       match=lambda r: r['folder'] == 'ENG' and re.match(r'unit(\d+)', r['name']).group(1),
       titles=TITLES['english'], strip=[]),
  dict(id='reels', name='스페인어 릴스 — 한글판 1차 50편', cat='SNS·숏폼', planned=50, site=None, voice='',
       desc='전 세계 스페인어 검색어 Top 50 이슈 × 5편 계획 중 1차 Top 10 이슈 × 5편. 나머지 40개 이슈(200편)는 보류.',
       match=lambda r: (r['folder'] == '스페인어_릴스_50편_한글판') and re.search(r'^(t\d+r\d)_', r['name']).group(1),
       strip=[]),
  dict(id='dainers', name="DAINER'S CLUB — 데일리 뉴스 영상·릴스", cat='SNS·숏폼', planned=None, site=gh('dainers_club'), voice='',
       desc='영어(DAILY)·스페인어(DIARIO) 뉴스 브리핑. 하루에 언어별 유튜브 영상 1편 + 릴스 1편. GitHub 저장소에 매일 올라감.',
       check='12월 18일 분이 GitHub 저장소에 없습니다. 그날 자동 제작이 빠졌는지 확인이 필요합니다.',
       match=lambda r: None, strip=[]),
  dict(id='culture', name='스페인·중남미 교양 영상 (유튜브)', cat='교양·문화 영상', planned=None, site=None, voice='ElevenLabs Chris',
       desc='스페인·중남미 관련 역사·지명·스포츠를 다룬 유튜브 교양 영상. 보통 9~10분, 라리가 20팀은 약 29분. 버전별로 여러 번 다듬음.',
       match=lambda r: (
           'surnames' if r['name'].startswith('Surnames_of_the_World') else
           'us_places' if r['name'].startswith('US_place_names') else
           'dr_baseball' if r['folder'] == 'DR_baseball' else
           'columbus' if r['name'].startswith('콜럼버스_') else
           'spanish_history' if r['name'].startswith('스페인어_세계의언어') else
           'laliga' if r['folder'] == 'laliga_video' or r['name'].startswith('라리가20팀') else None),
       titles={'surnames': 'Surnames of the World — 세계의 성씨', 'us_places': '미국 지명 속 스페인어 — 스페인어 서부 vs 뉴○○ 동부',
               'dr_baseball': '도미니카공화국이 야구를 잘하는 이유 (3D·위성 지도)',
               'columbus': '콜럼버스, 네 번의 항해', 'spanish_history': '스페인어, 세계의 언어가 되기까지',
               'laliga': '라리가 20팀, 이름에 담긴 이야기'},
       strip=[]),
  dict(id='shorts', name='교양 영상 쇼츠 (콜럼버스·스페인어·라리가)', cat='SNS·숏폼', planned=15, site=None, voice='ElevenLabs Chris',
       desc='교양 영상 3편에서 5편씩, 모두 15편 계획. 영상마다 1편씩 먼저 만들었고 나머지 12편은 확인 후 제작.',
       match=lambda r: r['folder'] == 'Downloads' and r['name'].startswith('쇼츠_') and r['name'][3:-4],
       titles={'라리가_레알마드리드의레알': '라리가 — 레알 마드리드의 레알', '스페인어_스페인어에숨은아랍어': '스페인어 — 스페인어에 숨은 아랍어', '콜럼버스_월식을미리알았던콜럼버스': '콜럼버스 — 월식을 미리 알았던 콜럼버스'},
       strip=[r'^쇼츠_']),
  dict(id='soomgo', name='숨고 소개 영상 — 스페인어 과외', cat='SNS·숏폼', planned=None, site=None, voice='무음',
       desc='숨고 포트폴리오용 세로 45초 모션그래픽. 현재 초안 1편.',
       match=lambda r: 'soomgo' if r['name'].startswith('숨고_') else None, titles={'soomgo': '숨고 소개 영상 (초안)'}, strip=[]),
  dict(id='seven_keys', name='세븐 키 (7 Emotions) — HR 감정조절 프로그램', cat='HR 프로그램', planned=9, site=gh('7emotions'), voice='',
       desc='Understanding Your 7 Emotions 기반 9강. 12/28에 9강 전체를 새 버전으로 다시 만듦(8분 19초~11분 1초). 7강은 12/29, 1·3·8강은 12/30에 고쳐서 다시 출력. 11월 버전은 이전 버전으로 보관.',
       match=lambda r: (r['folder'] in ('7emoions', 'HR:seven-keys', 'HR최종:SEVEN KEYS')) and re.search(r'(?:^|_)(\d+)강_', r['name']).group(1),
       strip=[r'_세븐키', r'^SEVEN KEYS_']),
  hr('people_craft', 'people-craft', 'PEOPLE CRAFT', '카네기 인간관계 30원칙', 7, 'win_friends', '0장~6장, 7편. 12/27 제작.'),
  hr('cool_head', 'cool-head', 'COOL HEAD', '까다로운 사람 대처', 8, 'tough_people', '0장~7장, 8편. 12/27 제작.'),
  hr('talk_bridge', 'talk-bridge', 'TALK BRIDGE', '누구와도 통하는 대화', 10, 'talk_anyone', '0장~9장, 10편. 12/27 제작, 6·7장은 12/30에 고쳐서 다시 출력.'),
  hr('talk_easy', 'talk-easy', 'TALK EASY 21', '떨림을 다루고 말이 편해지는 21일', 9, 'social_comm', '0장~8장, 9편. 12/27 제작, 0장은 12/30에 고쳐서 다시 출력.'),
  hr('mic_leader', 'mic-leader', 'MIC LEADER', '퍼블릭 스피킹', 10, 'public_speaking', '1장~10장, 10편. 12/27 제작, 2·3·5·10장은 12/30에 고쳐서 다시 출력.'),
  hr('spark', 'spark', 'SPARK', '흥미로운 사람이 되는 10단계', 12, 'be_interesting', '0장~11장, 12편. 12/27 제작, 0장은 12/30에 고쳐서 다시 출력.'),
  dict(id='sales', name='세일즈 마스터 — Vender como loco', cat='HR 프로그램', planned=10, site=gh('vender-como-loco-hr'), voice='',
       desc='프롤로그 + FASE 1~8 + 피날레, 10편. 12/21 제작, 프롤로그와 FASE 4는 12/29에 다시 출력.',
       match=lambda r: r['folder'] == 'SALES' and re.match(r'fase(\d+)', r['name']).group(1),
       titles=TITLES['sales'], strip=[]),
  dict(id='early', name='초기 시범 강의 영상', cat='시범·테스트', planned=None, site=None, voice='Soo · Chris · 후안샘',
       desc='목소리·스타일을 정하던 단계의 영상(명사의 성, Unidad 1, 6강 관사 칠판강의, 건설 계약 대화)과 다인에듀 인트로 애니메이션.',
       match=lambda r: (
           'gender' if r['folder'] == 'dainedu_gender_video' and 'Soo' in r['name'] else
           'gender_juan' if r['folder'] == 'dainedu_gender_video' else
           'unidad1' if r['folder'] == 'Unidad1_voice' else
           'art6' if r['name'].startswith('6강_관사') else
           'contrato' if r['name'].startswith('contrato') else
           'intro' if r['folder'] == 'INTRO' else None),
       titles={'gender': '스페인어 명사의 성 — Soo 음성', 'gender_juan': '스페인어 명사의 성 — 후안샘 음성',
               'unidad1': 'Unidad 1 el hijo, la hija (GdU)', 'art6': '기초 스페인어 문법 6강 관사 — 칠판·판서 강의 (Chris)',
               'contrato': '건설 스페인어 계약 대화 (ElevenLabs 대화)', 'intro': '다인에듀 인트로 애니메이션 (약 10초)'},
       strip=[]),
  dict(id='talkshow', name='AI 야근 토크쇼', cat='개인·기타', planned=None, site=None, voice='',
       desc='AI 야근 토론 영상 완성본.',
       match=lambda r: 'talk' if r['folder'] == 'AI야근토크쇼' else None, titles={'talk': 'AI 야근 토론 (완성본)'}, strip=[]),
  dict(id='fc_anyang', name='FC안양 직관 VLOG', cat='개인·기타', planned=None, site=None, voice='',
       desc='GoPro·DJI 영상으로 만든 무한도전 스타일 직관 브이로그.',
       match=lambda r: ('goals' if '골모음' in r['name'] else 'jeonju' if '전주' in r['name'] else 'incheon') if r['folder'] == 'FC안양 직관 영상' else None,
       titles={'jeonju': '2026-03-18 전북현대 전주 원정 VLOG (프리미어 프로)', 'incheon': '2026-08-26 인천유나이티드전 무도 스타일 VLOG', 'goals': '2026 시즌 골 모음 결산'},
       strip=[]),
]

# early DELE A1 drafts in Downloads root belong to dele_a1 (versions)
def is_final(r, series_id):
    n = r['name']
    if series_id == 'basic_grammar':
        return '필기노트' not in n
    return True

def sort_key(k):
    if k is None: return (9, 0, '')
    m = re.match(r'(\d+)', k)
    if k.startswith('서론'): return (0, 0, k)
    if k.startswith('부록'): return (2, 0, k)
    if m: return (1, int(m.group(1)), k)
    m = re.match(r't(\d+)r(\d)', k)
    if m: return (1, int(m.group(1)) * 10 + int(m.group(2)), k)
    return (1, 0, k)

def fmt(secs):
    if secs is None: return ''
    return f'{secs//60}:{secs%60:02d}'

used = set()
out_series = []
for s in SERIES:
    eps = {}
    for i, r in enumerate(rows):
        if i in used: continue
        try:
            k = s['match'](r)
        except Exception:
            k = None
        if not k: continue
        used.add(i)
        eps.setdefault(k, []).append(r)
    episodes = []
    for k in sorted(eps, key=sort_key):
        files = sorted(eps[k], key=lambda r: r['date'])
        # pick representative: latest file with duration, prefer noise-removed for basic grammar
        rep = files[-1]
        if s['id'] == 'basic_grammar':
            nr = [f for f in files if '필기노트' not in f['name']]
            rep = nr[-1] if nr else files[-1]
        if s['id'] == 'dele_a1':
            fin = [f for f in files if f['folder'] == 'DELE_A1']
            rep = fin[-1] if fin else files[-1]
        if s['id'] == 'jlpt':
            rep = files[0]
        if s['id'] == 'fc_anyang':
            fin = [f for f in files if '1080p' in f['name'] or '_v2' in f['name']]
            rep = fin[-1] if fin else files[-1]
        title = s.get('titles', {}).get(k) or clean_title(rep['name'], s['strip'])
        flags = []
        if s['id'] == 'basic_grammar' and not any('필기노트' not in f['name'] for f in files):
            flags.append('잡음제거본 없음')
        if rep['secs'] is None:
            flags.append('길이 정보 없음')
        episodes.append(dict(
            key=k, rep=rep['name'], title=title, dur=fmt(rep['secs']), secs=rep['secs'], date=rep['date'][:10],
            files=[dict(name=f['name'], path=fpath(f), mb=f['mb'], dur=fmt(f['secs']), date=f['date']) for f in files],
            flags=flags))
    out_series.append(dict(s=s, episodes=episodes))

# --- coreano basico: PC 파일 + GitHub 재생 링크 (제작은 11월, PC 저장은 12/13) ---
for o in out_series:
    if o['s']['id'] == 'coreano':
        for e in o['episodes']:
            e['date'] = '2026-11'
            e['files'][0]['url'] = f"https://yalli2.github.io/coreano_basico/video/leccion{e['key']}.mp4"

# --- GitHub-hosted: dainers club -----------------------------------------
start = datetime.date(2026, 11, 9); end = datetime.date(2026, 12, 31)
MISSING = {'2026-12-18'}  # 저장소에 없는 날짜
d = end
for o in out_series:
    if o['s']['id'] == 'dainers':
        while d >= start:
            ds = d.isoformat()
            if ds in MISSING:
                d -= datetime.timedelta(days=1)
                continue
            files = []
            for lang, lname in (('en', '영어'), ('es', '스페인어')):
                for kind, kname in (('video', '유튜브 영상'), ('reels', '릴스')):
                    fn = f'{kind}_{lang}_{ds}.mp4'
                    files.append(dict(name=fn, label=f'{lname} {kname}', path=f'GitHub yalli2/dainers_club/newsletters/{ds}/{lang}',
                                      url=f'https://yalli2.github.io/dainers_club/newsletters/{ds}/{lang}/{fn}', mb=None, dur='', date=ds))
            o['episodes'].append(dict(key=ds, title=f'{ds} 데일리 브리핑 (영어·스페인어 영상 2 + 릴스 2)', dur='', secs=None, date=ds, files=files, flags=[], count=4))
            d -= datetime.timedelta(days=1)

# --- leftovers check ------------------------------------------------------
left = [rows[i]['name'] for i in range(len(rows)) if i not in used]
print('unassigned:', left)

# --- assemble -------------------------------------------------------------
result = []
for o in out_series:
    s = o['s']; eps = o['episodes']
    made = sum(e.get('count', 1) for e in eps)
    nfiles = sum(len(e['files']) for e in eps)
    secs = sum(e['secs'] or 0 for e in eps)
    mb = round(sum((f['mb'] or 0) for e in eps for f in e['files']), 1)
    planned = s['planned']
    units = len(eps)
    if s['id'] == 'dainers':
        status = '매일 진행 중'
    elif planned and units >= planned:
        status = '완료'
    elif units == 1 and (planned is None or planned > 1) and s['cat'] not in ('개인·기타', '시범·테스트'):
        status = '샘플만'
    elif planned and units < planned:
        status = '진행 중'
    else:
        status = '완료'
    lect = [] if s.get('nolen') else [e['secs'] for e in eps if e['secs'] and e['secs'] >= 120]
    in_range = sum(1 for x in lect if 420 <= x <= 600)
    dates = sorted(e['date'] for e in eps if e['date'])
    result.append(dict(
        id=s['id'], name=s['name'], cat=s['cat'], planned=planned, units=units, made=made, files=nfiles,
        secs=secs, mb=mb, status=status, site=s.get('site'), voice=s.get('voice', ''), desc=s.get('desc', ''),
        check=s.get('check'), first=dates[0] if dates else '', last=dates[-1] if dates else '',
        lenTotal=len(lect), lenOk=in_range,
        episodes=[{k: v for k, v in e.items() if k != 'secs'} | {'secs': e['secs']} for e in eps]))

for r in result:
    print(f"{r['name'][:30]:32} {r['status']:6} units={r['units']}/{r['planned']} made={r['made']} files={r['files']} {r['secs']//60}min {r['mb']}MB")

json.dump(dict(generated='2026-12-31', series=result), open('data.json', 'w', encoding='utf-8'), ensure_ascii=False)
