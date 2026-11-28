#!/usr/bin/env python3
"""대만 2026 지방선거(九合一) 현·시장 개표 데이터를 모아 api/*.json 으로 저장합니다.

GitHub Actions가 1분마다 실행 → 커밋 → GitHub Pages가 그대로 API로 제공
  https://hosain1291.github.io/twvote26/api/results.json

데이터 출처 (모두 중앙선거위원회 개표 결과를 옮긴 것)
  vote-live : outsider987/vote 프로젝트가 중선회 개표 페이지를 받아 공개하는 results.json
  newtalk   : 신두커(新頭殼 Newtalk) 개표 페이지가 쓰는 현·시장 JSON
  udn       : 연합보(聯合新聞網) 개표 페이지 API (1순위 — 투표소 개표 수 포함)
  tvbs      : TVBS 개표 페이지 JSON (2순위 — 방송사 집계라 중선회보다 빠름, 개표율은 2022년 투표수로 추정)
  cec       : 중선회 공식 계표 사이트 vote.cec.gov.tw (1순위, 1분마다 갱신)
  osisdie   : osisdie/taiwan-voting-map(台灣選情戰情室)의 /api/results
선거구마다 개표가 가장 많이 진행된 출처를 고릅니다. 후보 이름·기호가 2026년 명단과
맞지 않거나(예: 2022년 재생 데이터), 투표 종료(대만 16:00) 전 숫자는 버립니다.
"""
import json, os, sys, time, urllib.request, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = os.path.join(ROOT, 'api')
OPEN = dt.datetime(2026, 11, 28, 8, 0, tzinfo=dt.timezone.utc)   # 대만 16:00 투표 종료
UA = 'twvote26/1.0 (+https://github.com/Hosain1291/twvote26)'

CEC_BASE = 'https://vote.cec.gov.tw/2026-local/zh-TW/TC/'   # 중선회 공식 계표 사이트(중화전신 운영) 현·시장 페이지
BROWSER_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'

SOURCES = {
    'udn': 'https://udn.com/vote2026/api/votecounting?sort=count',
    'tvbs': 'https://news.tvbs.com.tw/events/2026election/json/2026/mayor.json',
    'cec': CEC_BASE,
    'vote-live': 'https://vote-live.outsider987.workers.dev/results.json',
    'newtalk': 'https://backendapi.newtalk.tw/api/v1/elections/2026-local/mayors/results/all',
    'osisdie': 'https://taiwan-vote-2026.pages.dev/api/results',
}

CANDS = json.load(open(os.path.join(ROOT, 'data', 'candidates.json'), encoding='utf8'))
RACES = {r['code']: r for r in CANDS['races']}
BY_C3 = {r['c3']: r['code'] for r in CANDS['races']}
BY_ZH = {}
for r in CANDS['races']:
    BY_ZH[r['zh']] = r['code']; BY_ZH[r['zh'].replace('臺', '台')] = r['code']

VAR = str.maketrans({'台': '臺', '溫': '温', '啟': '啓', '峯': '峰', '‧': '', '·': '', ' ': ''})
def norm(s): return (s or '').translate(VAR)

def now(): return dt.datetime.now(dt.timezone.utc)
def iso(t): return t.astimezone(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec='seconds')

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode('utf-8-sig'))

def parse_time(v):
    if not v: return None
    try:
        if isinstance(v, (int, float)): return dt.datetime.fromtimestamp(v / 1000 if v > 1e11 else v, dt.timezone.utc)
        s = str(v).replace('Z', '+00:00')
        if '.' in s:  # 소수점 7자리(.NET) 자르기
            a, b = s.split('.', 1); frac = ''.join(ch for ch in b if ch.isdigit())[:6]
            rest = b[len(''.join(ch for ch in b if ch.isdigit())):]
            s = f'{a}.{frac}{rest}'
        t = dt.datetime.fromisoformat(s)
        return t if t.tzinfo else t.replace(tzinfo=dt.timezone(dt.timedelta(hours=8)))
    except Exception:
        return None

def check(code, rows):
    """rows: [{no,name,votes,elected}] → 2026 명단과 맞으면 정리해서 돌려줌, 아니면 None"""
    race = RACES.get(code)
    if not race: return None
    want = {c['no']: norm(c['zh']) for c in race['cands']}
    out = {}
    for x in rows:
        try: no = int(x['no'])
        except Exception: return None
        if no not in want: return None
        if x.get('name') and norm(x['name']) != want[no]: return None
        v = x.get('votes')
        out[no] = {'no': no, 'votes': int(v) if isinstance(v, (int, float)) else 0, 'elected': bool(x.get('elected'))}
    if not out: return None
    for no in want:
        out.setdefault(no, {'no': no, 'votes': 0, 'elected': False})
    return [out[k] for k in sorted(out)]

def race(code, rows, reported, total, rate, updated, final, src):
    c = check(code, rows)
    if c is None: return None
    if total: rate = 100.0 * reported / total
    return {'counted': round(float(rate or 0), 2), 'reported': reported, 'total': total,
            'final': bool(final), 'updatedAt': updated, 'src': src, 'cands': c,
            'votes': sum(x['votes'] for x in c)}

# ---------- 출처별 해석 ----------
def from_vote_live(d):
    if d.get('election') != '2026-local': raise ValueError('election mismatch')
    out = {}
    for code, r in (d.get('mayors') or {}).items():
        st = r.get('stations') or {}
        rows = [{'no': c['no'], 'name': c['name'], 'votes': c.get('votes'), 'elected': c.get('mark') == 'elected'} for c in r.get('candidates', [])]
        t = r.get('updatedAt') or d.get('generatedAt')
        x = race(code, rows, st.get('reported', 0), st.get('total', 0), None, t, d.get('stage') == 'final', 'vote-live')
        if x:
            tu = r.get('turnout')
            if tu and tu.get('electors'): x['turnout'] = round(100 * tu['cast'] / tu['electors'], 2); x['electors'] = tu['electors']
            out[code] = x
    return out, parse_time(d.get('generatedAt'))

def from_newtalk(d):
    if d.get('status') is not True: raise ValueError('status false')
    res = d['result']; meta = res.get('meta') or {}
    if meta.get('eventCode') != '2026-local': raise ValueError('event mismatch')
    out = {}
    for c in res.get('cities') or []:
        code = c.get('areaCode') if c.get('areaCode') in RACES else BY_ZH.get(c.get('areaName'))
        if not code or c.get('isStale') or c.get('contestStatus') == 'default': continue
        opts = [o for o in c.get('options') or [] if o.get('optionType', 'candidate') == 'candidate']
        if all(o.get('votes') is None for o in opts): continue
        rows = [{'no': o.get('ballotNumber'), 'name': o.get('candidateName'), 'votes': o.get('votes') or 0,
                 'elected': o.get('isElected') is True} for o in opts]
        s = c.get('summary') or {}
        rep = s.get('reportedPrecincts') or 0
        tot = s.get('totalPrecincts') or 0
        x = race(code, rows, rep, tot, s.get('reportingRate'), c.get('sourceUpdatedAt'), c.get('contestStatus') == 'final', 'newtalk')
        if x:
            if s.get('turnoutRate') is not None: x['turnout'] = round(float(s['turnoutRate']), 2)
            if s.get('eligibleVoters'): x['electors'] = s['eligibleVoters']
            out[code] = x
    return out, parse_time(meta.get('updatedAt') or meta.get('generatedAt'))

def from_osisdie(d):
    snap = d.get('snapshot') or {}
    if d.get('election') not in (None, '2026-local'): raise ValueError('election mismatch')
    out = {}
    for c3, r in (snap.get('races') or {}).items():
        code = BY_C3.get(c3)
        if not code: continue
        rows = [{'no': c.get('no'), 'name': c.get('name'), 'votes': c.get('votes'), 'elected': c.get('elected')} for c in r.get('candidates', [])]
        x = race(code, rows, r.get('stationsCounted', 0), r.get('stationsTotal', 0), None, snap.get('updatedAt'), r.get('final'), 'osisdie')
        if x: out[code] = x
    return out, parse_time(snap.get('updatedAt'))


def from_udn(d):
    out = {}
    for k, b in d.items():
        if not isinstance(b, dict) or 'candidate' not in b: continue
        code = BY_ZH.get(b.get('city')) or BY_ZH.get(str(b.get('city', '')).replace('台', '臺'))
        if not code: continue
        st = b.get('station') or {}
        rows = [{'no': c.get('number'), 'name': c.get('name'), 'votes': c.get('votes') or 0, 'elected': c.get('stamp_elected') is True} for c in b['candidate']]
        rep, tot = int(st.get('active') or 0), int(st.get('total') or 0)
        fin = any(r['elected'] for r in rows) or (tot > 0 and rep >= tot)
        y = race(code, rows, rep, tot, None, iso(now()), fin, 'udn')
        if y: out[code] = y
    if not out: raise ValueError('형식 다름')
    return out, now()

def est_counted(code, cast):
    p = RACES[code]['prev']
    exp = (p.get('electorate') or 0) * (p.get('turnout') or 0) / 100
    return min(99.9, 100.0 * cast / exp) if exp else 0

def from_tvbs(d):
    x = (d.get('voteCountingList') or [{}])[0].get('data') or {}
    if str(x.get('year')) != '2026' or x.get('roleName') != '縣市長': raise ValueError('형식 다름')
    out = {}
    fin_all = x.get('status') == 'FINISHED'
    upd = parse_time(x.get('updateDateTime'))
    for b in x.get('byDistrict') or []:
        code = b.get('districtId') if b.get('districtId') in RACES else BY_ZH.get(b.get('districtName'))
        if not code: continue
        rows = [{'no': int(str(c.get('no'))), 'name': c.get('profileName'), 'votes': c.get('votes') or 0, 'elected': c.get('elected') in (True, 1, '1', 'true')} for c in b.get('candidates') or []]
        cast = sum(r['votes'] for r in rows)
        fin = fin_all or any(r['elected'] for r in rows)
        y = race(code, rows, 0, 0, 100.0 if fin else est_counted(code, cast), iso(upd) if upd else None, fin, 'tvbs')
        if y: y['est'] = not fin; out[code] = y
    return out, upd

# ---------- 중선회 공식 페이지 ----------
import re, html as _html
from concurrent.futures import ThreadPoolExecutor
def _clean(x): return re.sub(r'\s+', ' ', _html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()
def get_text(url):
    req = urllib.request.Request(url, headers={'User-Agent': BROWSER_UA, 'Accept': 'text/html'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode('utf-8', 'replace')
def parse_cec_page(code, page):
    text = _clean(page)
    m = re.search(r'已送投(?:開)?票所數\s*/\s*總投(?:開)?票所數\s*[:：]\s*([\d,]+)\s*/\s*([\d,]+)', text)
    if not m: raise ValueError('투표소 수 없음')
    rep, tot = int(m.group(1).replace(',', '')), int(m.group(2).replace(',', ''))
    t = re.search(r'資料(?:更新)?時間\s*[:：]\s*(\d{1,2})/(\d{1,2})\s+(\d{1,2}):(\d{2})', text)
    upd = f'2026-{int(t.group(1)):02d}-{int(t.group(2)):02d}T{int(t.group(3)):02d}:{t.group(4)}:00+08:00' if t else None
    tb = re.search(r'<table.*?</table>', page, re.S)
    if not tb: raise ValueError('표 없음')
    heads = [_clean(h) for h in re.findall(r'<th[^>]*>(.*?)</th>', tb.group(0), re.S)]
    col = lambda name: next(i for i, h in enumerate(heads) if name in h)
    ino, iname, ivote = col('號次'), col('姓名'), col('得票數')
    imark = next((i for i, h in enumerate(heads) if '註記' in h or '當選' in h), None)
    rows = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', tb.group(0), re.S):
        tds = [_clean(x) for x in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
        if len(tds) < len(heads): continue
        mark = tds[imark] if imark is not None else ''
        rows.append({'no': int(tds[ino]), 'name': tds[iname], 'votes': int(tds[ivote].replace(',', '') or 0),
                     'elected': ('◎' in mark or '●' in mark or '◎' in tds[iname])})
    return race(code, rows, rep, tot, None, upd, rep == tot and tot > 0, 'cec'), upd

def from_cec(_):
    out, last = {}, None
    def one(code):
        try: return code, parse_cec_page(code, get_text(CEC_BASE + code + '000000000000.html')), None
        except Exception as e: return code, None, e
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(one, RACES))
    errs = [c for c, x, e in res if e]
    for code, x, e in res:
        if x and x[0]:
            out[code] = x[0]
            if x[1] and (last is None or x[1] > last): last = x[1]
    if not out and errs: raise ValueError(f'{len(errs)}곳 실패: {res[0][2]}')
    return out, parse_time(last)

PARSERS = {'udn': from_udn, 'tvbs': from_tvbs, 'cec': from_cec, 'vote-live': from_vote_live, 'newtalk': from_newtalk, 'osisdie': from_osisdie}

def score(x): return (x.get('src') == 'udn', x['final'], x['votes'], x['counted'], x.get('src') == 'cec')   # 연합보 우선, 없으면 득표가 많이 쌓인 출처

def main():
    t0 = now()
    status = {'checkedAt': iso(t0), 'sources': {}}
    best = {}
    for sid, url in SOURCES.items():
        try:
            d = None if sid == 'cec' else get(url)
            races, ts = PARSERS[sid](d)
            if t0 < OPEN:
                races = {}; note = '투표 종료 전 — 시험 데이터로 보고 무시'
            elif ts and ts < OPEN:
                races = {}; note = '투표 종료 전에 만든 파일 — 무시'
            else:
                note = f'{len(races)}개 선거구'
            status['sources'][sid] = {'ok': True, 'races': len(races), 'note': note}
            for code, x in races.items():
                if code not in best or score(x) > score(best[code]): best[code] = x
        except Exception as e:
            status['sources'][sid] = {'ok': False, 'error': f'{type(e).__name__}: {e}'[:200]}
    old = {}
    try: old = json.load(open(os.path.join(API, 'results.json'), encoding='utf8')).get('races', {})
    except Exception: pass
    # 출처가 잠깐 끊겨도 예전 값 유지(개표율이 뒤로 가지 않게)
    for code, x in old.items():
        if code in RACES and (code not in best or score(x) > score(best[code])): best[code] = x
    stage = 'prior' if not best else ('final' if len(best) == len(RACES) and all(x['final'] for x in best.values()) else 'count')
    res = {'schema': 1, 'election': '2026-local', 'stage': stage, 'races': dict(sorted(best.items()))}
    changed = json.dumps(best, sort_keys=True) != json.dumps(old, sort_keys=True)
    os.makedirs(API, exist_ok=True)
    if changed or not os.path.exists(os.path.join(API, 'results.json')):
        res['generatedAt'] = iso(t0)
        json.dump(res, open(os.path.join(API, 'results.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
        hist_path = os.path.join(API, 'history.json')
        try: hist = json.load(open(hist_path, encoding='utf8'))
        except Exception: hist = []
        if best:
            hist.append({'t': iso(t0), 'r': {c: [x['counted']] + [k['votes'] for k in x['cands']] for c, x in best.items()}})
            json.dump(hist[-400:], open(hist_path, 'w', encoding='utf8'), separators=(',', ':'))
    # status.json 은 내용이 바뀔 때만 (매분 커밋 방지)
    sp = os.path.join(API, 'status.json')
    try: prev = json.load(open(sp, encoding='utf8'))
    except Exception: prev = {}
    if prev.get('sources') != status['sources'] or changed:
        json.dump(status, open(sp, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(stage, len(best), {k: (v.get('note') or v.get('error')) for k, v in status['sources'].items()})

if __name__ == '__main__':
    main()
