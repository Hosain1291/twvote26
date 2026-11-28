from pypinyin import pinyin, Style
INIT={'b':'ㅂ','p':'ㅍ','m':'ㅁ','f':'ㅍ','d':'ㄷ','t':'ㅌ','n':'ㄴ','l':'ㄹ','g':'ㄱ','k':'ㅋ','h':'ㅎ','j':'ㅈ','q':'ㅊ','x':'ㅅ','zh':'ㅈ','ch':'ㅊ','sh':'ㅅ','r':'ㄹ','z':'ㅉ','c':'ㅊ','s':'ㅆ','':'ㅇ'}
# final -> list of (vowel, coda) ; first gets initial, rest get ㅇ
FIN={'a':[('ㅏ','')],'o':[('ㅗ','')],'e':[('ㅓ','')],'ai':[('ㅏ',''),('ㅣ','')],'ei':[('ㅔ',''),('ㅣ','')],'ao':[('ㅏ',''),('ㅗ','')],'ou':[('ㅓ',''),('ㅜ','')],
'an':[('ㅏ','ㄴ')],'en':[('ㅓ','ㄴ')],'ang':[('ㅏ','ㅇ')],'eng':[('ㅓ','ㅇ')],'ong':[('ㅜ','ㅇ')],'er':[('ㅓ','ㄹ')],
'i':[('ㅣ','')],'ia':[('ㅑ','')],'ie':[('ㅖ','')],'iao':[('ㅑ',''),('ㅗ','')],'iu':[('ㅠ','')],'ian':[('ㅖ','ㄴ')],'in':[('ㅣ','ㄴ')],'iang':[('ㅑ','ㅇ')],'ing':[('ㅣ','ㅇ')],'iong':[('ㅠ','ㅇ')],
'u':[('ㅜ','')],'ua':[('ㅘ','')],'uo':[('ㅝ','')],'uai':[('ㅘ',''),('ㅣ','')],'ui':[('ㅜ',''),('ㅣ','')],'uan':[('ㅘ','ㄴ')],'un':[('ㅜ','ㄴ')],'uang':[('ㅘ','ㅇ')],
'v':[('ㅟ','')],'ve':[('ㅞ','')],'van':[('ㅟ',''),('ㅏ','ㄴ')],'vn':[('ㅟ','ㄴ')],'ue':[('ㅞ','')]}
CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'; JUNG='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'; JONG=['','ㄱ','ㄲ','ㄳ','ㄴ','ㄵ','ㄶ','ㄷ','ㄹ','ㄺ','ㄻ','ㄼ','ㄽ','ㄾ','ㄿ','ㅀ','ㅁ','ㅂ','ㅄ','ㅅ','ㅆ','ㅇ','ㅈ','ㅊ','ㅋ','ㅌ','ㅍ','ㅎ']
def syl(c,v,f): return chr(0xAC00+(CHO.index(c)*21+JUNG.index(v))*28+JONG.index(f))
def py2h(p):
    p=p.lower().replace('ü','v')
    # zero-initial y/w
    if p.startswith('y'):
        p={'yu':'v','yue':'ve','yuan':'van','yun':'vn','yi':'i','yin':'in','ying':'ing'}.get(p, 'i'+p[1:] if not p.startswith('yi') else p[1:])
        if p=='iou': p='iu'
        if p=='io': p='iao'
        init=''
    elif p.startswith('w'):
        p={'wu':'u','wei':'uei','wen':'uen','weng':'ueng'}.get(p,'u'+p[1:]); init=''
        special={'uei':[('ㅞ',''),('ㅣ','')],'uen':[('ㅝ','ㄴ')],'ueng':[('ㅝ','ㅇ')],'uo':[('ㅝ','')]}
        if p in special:
            return ''.join(syl('ㅇ',v,f) for v,f in special[p])
    else:
        init=p[:2] if p[:2] in ('zh','ch','sh') else (p[:1] if p[:1] in INIT and p[:1] else '')
        p=p[len(init):]
    if init in ('j','q','x') and p.startswith('u'): p='v'+p[1:]
    if init in ('zh','ch','sh','r','z','c','s') and p=='i':
        return syl(INIT[init],'ㅡ','')
    if init=='' and p=='ian': segs=[('ㅖ','ㄴ')]
    segs=FIN[p]
    out=[]
    for k,(v,f) in enumerate(segs):
        c=INIT[init] if k==0 else 'ㅇ'
        if k==0 and init in ('j','q','zh','ch','z','c') :
            v={'ㅑ':'ㅏ','ㅖ':'ㅔ','ㅛ':'ㅗ','ㅠ':'ㅜ'}.get(v,v)
        if k==0 and init in ('x','sh','s','r') and v=='ㅖ' and p in('ie','ian'): v='ㅔ' if init in('sh','s','r') else 'ㅖ'
        out.append(syl(c,v,f))
    s=''.join(out)
    # standalone ian/ie with zero initial: 옌/예
    if init=='' : s=s.replace('이엔','옌')
    # x + ie/ian => 셰/셴 ; ㅅ+ㅖ -> 셰
    s=s.replace(syl('ㅅ','ㅖ',''),'셰').replace(syl('ㅅ','ㅖ','ㄴ'),'셴')
    return s
def name(h, overrides=None):
    ps=[x[0] for x in pinyin(h, style=Style.NORMAL, heteronym=False)]
    return ''.join(py2h(p) if p.isascii() and p.isalpha() else p for p in ps), ' '.join(ps)
if __name__=='__main__':
    for t in ['蔣萬安','沈伯洋','蘇巧慧','李四川','張善政','黃世杰','江啟臣','何欣純','謝龍介','陳亭妃','柯志恩','賴瑞隆','高虹安','習近平','連江','宜蘭','花蓮','嘉義','新竹','苗栗','魏','許','徐欣瑩','温世政','游淑貞','吳','周春米','鍾東錦']:
        print(t, name(t))
