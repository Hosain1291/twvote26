# 2026 대만 지방선거 개표방송

2026년 11월 28일 대만 지방선거(구합일 九合一) **22개 현·시장** 개표 현황을 2000년대 TV 개표방송처럼 보여 주는 개인용 페이지입니다.

**보기:** https://hosain1291.github.io/twvote26/

## 화면
- 장면 6개가 자동으로 넘어갑니다: **종합**(정당별 당선·우세 수, 22곳 타일) · **3D 지도** · **스윙미터**(2022년 대비 양당 득표 변화) · **직할시장**(6곳) · **현·시장**(16곳) · **전체 현황**
- 직할시장·현·시장 장면은 선거구마다 8초씩 개표 카드(후보·득표율 막대·표 차이)를 돌려 보여 줍니다. 위쪽 지역 버튼으로 바로 이동
- 3D 지도: 색 = 1위 정당(옅으면 우세, 진하면 당선·확실), 높이 = 개표율. 지역을 누르면 그 지역 개표 카드로 이동. 진먼·롄장은 위치를 옮겨 확대
- 휴대폰을 세로로 들면 세로 전용 배치로 바뀝니다 (카드는 후보 2명을 위아래로 크게, 득표율은 가로 막대로)
- 아래 탭, 화면 양옆 클릭, 휴대폰은 좌우로 밀기, ← → 키로 이동 · 스페이스 멈춤 · F 전체 화면
- 사이트를 열어 두는 동안 화면이 자동으로 꺼지지 않습니다(일부 브라우저는 화면을 한 번 눌러야 켜짐)
- 후보 사진: `img/cand` 폴더에 `선거구코드_기호.jpg`로 올리면 카드에 사진이 나옵니다. 파일 이름 목록은 [img/cand/README.md](img/cand/README.md)
- 20초마다 새로고침 없이 자동 갱신. 투표 종료(대만 16:00 = 한국 17:00) 전에는 "개표 전"으로 표시
- 후보 이름은 중국어 발음(蔣萬安 → 장완안, 국립국어원 표기법), 지명은 외래어 표기법(타이베이시)
- "당선"은 출처가 당선 표시를 하거나 개표가 끝난 경우, "확실·유력·우세"는 이 사이트의 추정입니다

## 데이터
모두 대만 중앙선거위원회(中選會) 개표 결과를 옮긴 비공식 데이터입니다. 공식 결과는 중선회 발표가 기준입니다.

| 출처 | 내용 |
|---|---|
| **연합보(UDN)** [개표 페이지](https://udn.com/vote2026/mayor) `/vote2026/api/votecounting` | 1순위. 투표소 개표 수까지 있음. 브라우저 직접 접근이 막혀 있어 GitHub Actions가 1분마다 받아 `api/results.json`에 저장 |
| **TVBS** [개표 페이지](https://news.tvbs.com.tw/events/2026election/vote) `mayor.json` | 2순위. 방송사 집계, 브라우저에서 15~20초마다 직접 읽음. 투표소 수가 없어서 개표율은 2022년 투표수 대비 추정("약 xx%") |
| **중선회 공식 계표 사이트** [vote.cec.gov.tw](https://vote.cec.gov.tw/2026-local/zh-TW/indexP.html) | 3순위. 현·시장 페이지를 1분마다 읽음 (GitHub Actions 경유) |
| [outsider987/vote](https://github.com/outsider987/vote) `vote-live` | 중선회 개표 페이지를 받아 공개하는 `results.json` (브라우저에서 직접 읽음) |
| 신두커(Newtalk) 개표 JSON | Newtalk 개표 페이지가 쓰는 현·시장 결과 |
| [osisdie/taiwan-voting-map](https://github.com/osisdie/taiwan-voting-map) | 台灣選情戰情室 `/api/results` |

선거구마다 개표가 가장 많이 진행된 값을 고릅니다. 후보 이름·기호가 2026년 명단과 다르거나(2022년 재생 데이터 등) 투표 종료 전 숫자는 버립니다. `?src=주소`로 다른 JSON을 지정할 수 있습니다.

## API (레포 안에서 자동 갱신)
GitHub Actions(`.github/workflows/api.yml`)가 5분마다 시작해서, 개표 시간에는 1분 간격으로 위 출처를 모아 `api/`를 갱신합니다. 별도 서버는 필요 없습니다.

| 주소 | 내용 |
|---|---|
| https://hosain1291.github.io/twvote26/api/results.json | 선거구별 개표율·후보별 득표·당선 표시·출처 |
| https://hosain1291.github.io/twvote26/api/history.json | 시간대별 개표율·득표 (최근 400회) |
| https://hosain1291.github.io/twvote26/api/status.json | 마지막 확인 시각, 출처별 성공 여부 |

`results.json`의 선거구 코드는 중선회 5자리 코드(예: 63000 타이베이시)이고, 후보 정보는 `data/candidates.json`의 기호(`no`)로 맞춥니다.

## 파일
- `data/candidates.json` — 22개 선거구 후보(기호·한자·한글·정당), 2022년 당선자. 원본: osisdie/taiwan-voting-map(MIT) 후보 명단. `scripts/build_cands.py`로 생성
- 2022년 정당별 득표(스윙미터용)는 `scripts/add_2022.py`로 `data/candidates.json`에 넣음 (원자료: 중선회 선거자료DB, outsider987/vote 정리본)
- `data/map.json` — 22개 현·시 경계. `scripts/build_map.py`로 `geoBoundaries-TWN-ADM1_simplified.geojson`에서 생성
- `scripts/build_api.py` — 개표 데이터 수집
- `vendor/three.module.min.js` — three.js r170 (MIT)

## 출처·저작권
- 행정구역 경계: [geoBoundaries](https://www.geoboundaries.org) TWN ADM1 — Runfola, D. et al. (2020) PLoS ONE 15(4): e0231866
- 정당 로고: 각 정당
- 한글 글꼴: 국민대학교 성곡세미세리프(눈누 배포), 숫자: Archivo Black, 한자: Noto Serif TC
