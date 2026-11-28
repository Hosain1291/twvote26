import json,sys,os
import hanja
SUR={'沈':'심','葉':'섭','單':'선','解':'해','樂':'악','區':'구','曾':'증','朴':'박'}
def hn(t):
    r=hanja.translate(t.replace('瑩','英').replace('蔚','爲').replace('易餘','移餘'),'substitution')
    if t[0] in SUR: r=SUR[t[0]]+r[1:]
    return r,''
# 사용법: python3 scripts/build_cands.py <taiwan-voting-map 폴더>  (osisdie/taiwan-voting-map 을 받아 둔 곳)
TVM=sys.argv[1] if len(sys.argv)>1 else 'taiwan-voting-map'
src=json.load(open(TVM+'/elections/2026-local/candidates.json'))
base=json.load(open(TVM+'/elections/2026-local/baseline.json'))
COUNTIES=[("10017","基隆市","KEE"),("63000","臺北市","TPE"),("65000","新北市","NWT"),("68000","桃園市","TAO"),("10004","新竹縣","HSQ"),("10018","新竹市","HSZ"),("10005","苗栗縣","MIA"),("66000","臺中市","TXG"),("10007","彰化縣","CHA"),("10008","南投縣","NAN"),("10009","雲林縣","YUN"),("10010","嘉義縣","CYQ"),("10020","嘉義市","CYI"),("67000","臺南市","TNN"),("64000","高雄市","KHH"),("10013","屏東縣","PIF"),("10002","宜蘭縣","ILA"),("10015","花蓮縣","HUA"),("10014","臺東縣","TTT"),("10016","澎湖縣","PEN"),("09020","金門縣","KIN"),("09007","連江縣","LIE")]
KO_AREA={"KEE":"지룽시","TPE":"타이베이시","NWT":"신베이시","TAO":"타오위안시","HSQ":"신주현","HSZ":"신주시","MIA":"먀오리현","TXG":"타이중시","CHA":"장화현","NAN":"난터우현","YUN":"윈린현","CYQ":"자이현","CYI":"자이시","TNN":"타이난시","KHH":"가오슝시","PIF":"핑둥현","ILA":"이란현","HUA":"화롄현","TTT":"타이둥현","PEN":"펑후현","KIN":"진먼현","LIE":"롄장현"}
EN={"KEE":"Keelung","TPE":"Taipei","NWT":"New Taipei","TAO":"Taoyuan","HSQ":"Hsinchu County","HSZ":"Hsinchu","MIA":"Miaoli County","TXG":"Taichung","CHA":"Changhua County","NAN":"Nantou County","YUN":"Yunlin County","CYQ":"Chiayi County","CYI":"Chiayi","TNN":"Tainan","KHH":"Kaohsiung","PIF":"Pingtung County","ILA":"Yilan County","HUA":"Hualien County","TTT":"Taitung County","PEN":"Penghu","KIN":"Kinmen","LIE":"Matsu Islands"}
PARTY={"國民黨":("kmt","국민당","중국국민당"),"民進黨":("dpp","민진당","민주진보당"),"民眾黨":("tpp","민중당","대만민중당"),"無黨籍":("ind","무소속","무소속"),
"台灣麻將最大黨":("oth","대만마작최대당","대만마작최대당"),"臺灣SoR無法黨":("oth","대만SoR무법당","대만SoR무법당"),"三勢團結促進聯盟":("oth","삼세단결촉진연맹","삼세단결촉진연맹"),
"司法正義黨":("oth","사법정의당","사법정의당"),"司法改革黨":("oth","사법개혁당","사법개혁당"),"台灣工黨":("oth","대만노동당","대만노동당"),"台聯黨":("oth","대만단결연맹","대만단결연맹")}
OVR={}  # name overrides
out={"note":"후보 명단·기호: osisdie/taiwan-voting-map(MIT) elections/2026-local/candidates.json — 중선회 공보 기준. 한글 표기는 국립국어원 중국어 표기법(표준중국어 발음)으로 자동 변환","races":[]}
by3={r['code']:r for r in src['races']}
for code5,zh,c3 in COUNTIES:
    r=by3[c3]; b=base['races'][c3]
    cands=[]
    for c in r['candidates']:
        k,ko,kofull=PARTY[c['party']]
        ko_name,py=hn(c['name'])
        if c['name'].startswith('黃宏成台灣阿成'): ko_name='황굉성대만아성세계위인재신총통'
        cands.append({"no":c['no'],"zh":c['name'],"ko":OVR.get(c['name'],ko_name),"py":py,"party":k,"partyZh":c['party'],"partyKo":ko})
    out['races'].append({"code":code5,"c3":c3,"zh":zh,"ko":KO_AREA[c3],"en":EN[c3],"type":r['type'],"muni":r['type']=="直轄市長",
      "cands":cands,"prev":{"winnerZh":b['winner'],"winnerKo":hn(b['winner'])[0],"party":PARTY.get(b['party'],("oth",))[0],"pct":b.get('pct'),"turnout":b.get('turnout'),"electorate":b.get('electorate')}})
json.dump(out,open(os.path.join(os.path.dirname(__file__),'..','data','candidates.json'),'w'),ensure_ascii=False,indent=1)
for r in out['races']:
    print(r['ko'],r['zh'],' | '.join(f"{c['no']}{c['ko']}({c['partyKo']})" for c in r['cands']), ' 2022:',r['prev']['winnerKo'],r['prev']['party'])
