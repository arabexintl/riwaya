"""Finds the places where Bukhari repeats a hadith; writes data/hadith/bukhari.parallels.json.

  python3 scripts/hadith/parallels.py

Works only from data/hadith/bukhari/ (run it again after import-bukhari.py). No printed index is copied: two hadiths are
taken as one when their matns share enough uncommon words and word pairs and the Companion is the same. It prefers
missing a place to naming a wrong one, so the list is not complete, and the pages say it was made automatically.
Output: {first number: [first numbers of the other places]}
"""
import json,re,glob,math,collections
DIAC=re.compile('[\u064b-\u0652\u0670\u0640]')
def norm(s):
    s=re.sub('[أإآٱ]','ا',DIAC.sub('',s)).replace('ى','ي').replace('ؤ','و').replace('ئ','ي').replace('ة','ه')
    return re.sub('[^\u0621-\u064a]+',' ',s).split()
STOP=set(norm('حدثنا حدثني أخبرنا أخبرني عن قال قالت يقول سمعت سمع النبي رسول الله صلى عليه وسلم رضي عنه عنها عنهما أنه أن إن كان ثم في من على إلى ما لا بن ابن أبي أبو هو هذا فقال فقالت وقال ذلك له لها به إلا أو يا قد لم حتى إذا'))
# Companions, by the word of the name that tells them apart; these four differ from their fathers by ابن
SONS={'عمر','عباس','مسعود','الزبير'}
NAMES=set(norm('هريرة عائشة عمر أنس عباس جابر علي الخدري البراء موسى سعد سهل سلمة مسعود أسماء حذيفة أسامة كعب ميمونة عطية ذر الساعدي عمران عقبة المغيرة عثمان جندب قتادة بكرة حفصة سمرة مخرمة المسور عبادة النعمان الزبير أوفى عدي رافع حكيم الأكوع جرير معاوية أسيد السائب الربيع مغفل عمار خديج عوف أرقم بحينة عجرة وهب فاطمة طلحة معاذ خباب زينب جحيفة عتبان بردة سلمان حبيبة وقاص الصديق ثابت حارثة بلال العاص الأشعري هانئ أيوب شريح ثعلبة مسعر الدرداء برزة بريدة'))-{'مسعر','برده','بريده'}
FIX={'انسا':'انس','جابرا':'جابر','عليا':'علي','سعدا':'سعد','خبابا':'خباب','لعايشه':'عايشه','لانس':'انس','وعايشه':'عايشه'}
H=[(h['n'][0],DIAC.sub('',' '.join(h['x']))) for f in sorted(glob.glob('data/hadith/bukhari/*.json')) for b in json.load(open(f,encoding='utf8'))['b'] for h in b['h']]
def split(t):
    """isnad, matn"""
    m=[re.search(r'رضي الله عن(ه|ها|هما|هم)\b',t),re.search('[«"]',t),re.search('صلى الله عليه وسلم',t)]
    starts=[x.start() for x in m if x];ends=[x.end() if x is not m[1] else x.start() for x in m if x]
    head=t[:min(starts)] if starts else t[:200]
    p=min(ends) if ends else 0
    return head,(t[p:] if len(t)-p>40 else t)
# Names of transmitters inside the matn (a second chain after ح, for example) must not count as likeness
CHAIN=re.compile('(?:(?<= )|^)(?:و?(?:حدثنا|حدثني|أخبرنا|أخبرني)|عن) [^،.:«»]*')
def companions(head):
    """names among the last words of the chain; more than one, so that "Abu Musa al-Ashari" and "Abu Musa" meet"""
    w=re.sub('عبد الله بن (عمر|عباس|مسعود|الزبير)(?= |$)',r'ابن \1',' '.join(norm(head))).split()[-9:]
    w=[FIX.get(x,x) for x in w];out=set()
    for i,x in enumerate(w):
        if x in NAMES and (x not in('قتاده','ايوب') or i and w[i-1] in('ابي','ابو','ابا')): out.add(('ابن ' if x in SONS and i and w[i-1] in('ابن','بن') else '')+x)
    return out
S=[split(t) for _,t in H];C=[companions(a) for a,_ in S];I=[set(FIX.get(x,x) for x in norm(a)) for a,_ in S];T=[norm(CHAIN.sub('',b)) for _,b in S]
def feats(w):
    return set(x for x in w if x not in STOP)|set(a+' '+b for a,b in zip(w,w[1:]) if a not in STOP or b not in STOP)
F=[feats(w) for w in T];N=len(F)
df=collections.Counter(x for f in F for x in f);idf={x:math.log(N/c) for x,c in df.items()}
W=[sum(idf[x] for x in f) or 1 for f in F]
inv=collections.defaultdict(list)
for i,f in enumerate(F):
    for x in f:
        if 1<df[x]<=150: inv[x].append(i)
def same(i,j,q,s):
    a,b=C[i],C[j]
    if a and b: return bool(a&b-{'سلمه'}) or a&b=={'سلمه'} and (len(a)==1 or len(b)==1)
    if a or b: return any(x.split()[-1] in I[j if a else i] for x in a or b) or (q>=.5 and s>=60)
    return q>=.4 and s>=60
E=collections.defaultdict(set);weak=[];score={}
for i,f in enumerate(F):
    c=collections.Counter()
    for x in f:
        if 1<df[x]<=150:
            for j in inv[x]:
                if j>i: c[j]+=idf[x]
    for j,_ in c.most_common(100):
        s=sum(idf[x] for x in f&F[j]);r=s/min(W[i],W[j]);q=s/math.sqrt(W[i]*W[j]);score[i,j]=(r,s,q)
        if not same(i,j,q,s):
            if not(C[i] and C[j]) and r>=.25 and s>=45: weak.append((i,j))
            continue
        if (r>=.4 and s>=45 and q>=.2) or (r>=.35 and s>=110) or (q>=.25 and s>=65) or (q>=.18 and s>=130) or (C[i]&C[j] and ((r>=.55 and s>=36) or (r>=.27 and s>=80) or (q>=.24 and s>=45))): E[i].add(j);E[j].add(i)
        elif r>=.2 and s>=38: weak.append((i,j))
# a weaker likeness is enough when both already match a third place
extra=[(i,j) for i,j in weak if E[i]&E[j]]
for i,j in extra: E[i].add(j);E[j].add(i)
out={str(H[i][0]):sorted(H[j][0] for j in E[i]) for i in sorted(E,key=lambda i:H[i][0])}
if __name__=='__main__':
    json.dump(out,open('data/hadith/bukhari.parallels.json','w'),separators=(',',':'))
    print(len(H),'hadiths,',len(out),'with other places,',sum(map(len,out.values()))//2,'pairs,',len(extra),'through a third')
