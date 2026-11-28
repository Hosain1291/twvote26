#!/usr/bin/env python3
"""2022년 현·시장 선거 정당별 득표(스윙미터용)를 data/candidates.json 의 prev 에 넣습니다.
사용법: python3 scripts/add_2022.py <outsider987/vote 레포의 data/mayor-2022.json>
원자료: 중앙선거위원회 선거자료DB(db.cec.gov.tw) — outsider987/vote(MIT)가 정리한 파일"""
import json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'mayor-2022.json', encoding='utf8'))
p = os.path.join(R, 'data', 'candidates.json')
c = json.load(open(p, encoding='utf8'))
by = {x['code']: x for x in src['counties']}
for r in c['races']:
    x = by[r['code']]
    agg = {}
    for k in x['candidates']: agg[k['party']] = agg.get(k['party'], 0) + k['votes']
    r['prev'].update({'kmt': agg.get('中國國民黨', 0), 'dpp': agg.get('民主進步黨', 0), 'tpp': agg.get('台灣民眾黨', 0), 'valid': x['valid']})
json.dump(c, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('ok')
