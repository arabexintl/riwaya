"""Brings the letters of our Bukhari text to the print where two other digital copies agree against it.

Our file (OpenITI Shamela0001681) follows the order and numbers of the Sultaniyya but often has readings that the print
puts in its margin. Two more OpenITI copies were typed independently from other prints of the same text:
  JK000110   Mustafa al-Bugha, Dar Ibn Kathir, 1407/1987
  Shia001715 Dar al-Fikr, 1401/1981
A word is dropped, replaced or added only when BOTH read alike against ours. Spelling of hamza, honorifics, headings of
kitabs, words of the Quran in {}, and anything that crosses from one hadith or heading to the next are left alone and
listed in the log. Checked against the text of the Sultaniyya, changes that drop or replace a word held good almost
always, but additions only about half the time, so an addition is made only where it was seen in the print (ADD).
"""
import re,subprocess,tempfile,difflib
DIAC=re.compile('[\u064b-\u0652\u0670\u0640]')
def plain(s):
    s=re.sub('[أإآٱ]','ا',DIAC.sub('',s)).replace('ى','ي').replace('ة','ه').replace('ابن','بن')
    return re.sub('[ءؤئ]','',s).replace('السماوات','السموات').replace('اسحق','اسحاق').replace('ههنا','هاهنا')
HON=re.compile('صلي الله عليه وسلم|صلي الله عليه|عليه السلام|عليهما السلام|عليهم السلام|رضي الله عن(هما|هم|ها|ه)|تعالي|عز وجل|سبحانه|جل ذكره')
def bald(ws): return ''.join(HON.sub(' ',' '.join(ws)).split())
WORD=re.compile('[\u0621-\u0652\u0670]+')
REF=re.compile(r'\[[^\]\[]*: ?\d[^\]]*\]')
def load(f):
    s=open(f,encoding='utf8').read();s=s[s.index('#META#Header#End#'):].replace('\n~~',' ')
    s=re.sub(r'PageV\d+P\d+|ms\d+|@Q[BE]@|\\ ?\d+ ?\\',' ',s)
    return [w for w in re.findall('[\u0621-\u0652\u0670]+',s) if plain(w)]
def ops(a,b):
    t=tempfile.mkdtemp()
    for n,x in(('a',a),('b',b)): open(f'{t}/{n}','w').write('\n'.join(x)+'\n')
    o=subprocess.run(['diff',f'{t}/a',f'{t}/b'],capture_output=True,text=True).stdout;r=[]
    for m in re.finditer(r'^(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$',o,re.M):
        a1,a2,b1,b2=int(m[1]),int(m[2] or m[1]),int(m[4]),int(m[5] or m[4])
        r.append((a1 if m[3]=='a' else a1-1,a2,b1 if m[3]=='d' else b1-1,b2))
    return r
def edits(o,t):
    """what turns the words o into t: {place: ('del',) or ('sub', words)}, {gap: words}"""
    d={};g={}
    for tag,a,b,c,e in difflib.SequenceMatcher(None,o,t,autojunk=False).get_opcodes():
        if tag=='equal': continue
        if tag=='replace' and b-a==e-c:
            for i in range(b-a): d[a+i]=(t[c+i],c+i)
        elif tag=='replace': 
            for i in range(a,b): d[i]=None
            g[a]=(tuple(t[c:e]),c)
        elif tag=='delete':
            for i in range(a,b): d[i]=None
        else: g[a]=(tuple(t[c:e]),c)
    return d,g
# (hadith number, or (kitab, place of the bab) for a heading): additions seen in the Sultaniyya
ADD={(3,3),1334,2646,2887,4305,4961,5386,5415,6464,7375,7427,(24,10)}
# places where the print was seen to support our copy, or where the two copies follow another order of babs
KEEP={(10,122),(16,5),(77,60),(97,19),1277,3071}|{(61,b) for b in range(6,14)}
# read off the scans of the Sultaniyya (archive.org, sa71mir_gmail_P03), where all three copies follow its margin
PRINT=[(2095,'كادت تنشق','كادت أن تنشق'),(2099,'حدثنا علي بن عبد الله، حدثنا','حدثنا علي، حدثنا'),(2157,'، يقول: «بايعت','، «بايعت'),
  (2162,'عبيد الله العمري','عبيد الله'),(7013,'قال أبو عبد الله','قال محمد'),(7017,' وما كان من النبوة فإنه لا يكذب',''),
  ((34,33),'شراء الإمام الحوائج','شراء الحوائج'),((71,0),'يعق عنه','يعق')]
def collate(kitabs,files,log=None):
    log=log if log is not None else []
    S=[] # every string, as [owner list, index, text]
    for k in kitabs:
        for bi,b in enumerate(k['b']):
            S.append((b,'t',(k['n'],bi,'t',0),b['t']))
            for i,x in enumerate(b['x']): S.append((b['x'],i,(k['n'],bi,'x',i),x))
            for h in b['h']:
                for i,x in enumerate(h['x']): S.append((h['x'],i,(k['n'],bi,'h',h['n'][0]),x))
    quran=[];toks=[] # plain word, string, start, end
    for si,(_,_,_,x) in enumerate(S):
        y=REF.sub(lambda m:'\0'*len(m[0]),x);q=[m.span() for m in re.finditer(r'\{[^{}]*\}?|\[[^\]]*$',x)];quran.append(q)
        for m in WORD.finditer(y):
            if plain(m[0]): toks.append((plain(m[0]),si,m.start(),m.end()))
    A=[t[0] for t in toks];other=[]
    for f in files: raw=load(f);p=[plain(w) for w in raw];other.append((raw,p,ops(A,p)))
    regs=[]
    for a,b in sorted((o[0],o[1]) for _,_,op in other for o in op):
        if regs and a<=regs[-1][1]: regs[-1][1]=max(regs[-1][1],b)
        else: regs.append([a,b])
    ptr=[0]*len(other);shift=[0]*len(other);change={}
    for a,b in regs:
        w=[]
        for n,(raw,p,op) in enumerate(other):
            s=a+shift[n];e0=s
            while ptr[n]<len(op) and op[ptr[n]][1]<=b and op[ptr[n]][0]>=a: shift[n]=op[ptr[n]][3]-op[ptr[n]][1];ptr[n]+=1
            w.append((s,b+shift[n]))
        o=A[a:b];alts=[other[n][1][s:e] for n,(s,e) in enumerate(w)]
        if any(bald(x)==bald(o) for x in alts): continue
        near=lambda i:toks[min(max(i,0),len(toks)-1)][1]
        where=S[near(a)][2]
        note=lambda why:log.append((why,where,' '.join(o)[:200],' '.join(alts[0])[:200],' '.join(alts[1])[:200]))
        if max(b-a,*map(len,alts))>60: note('long');continue
        E=[edits(o,x) for x in alts];d,g=E[0];d2,g2=E[1]
        dele={};ins={}
        for i in d:
            if i in d2 and (d[i] is None)==(d2[i] is None) and (d[i] is None or d[i][0]==d2[i][0]): dele[i]=d[i]
        for i in g:
            if i in g2 and g[i][0]==g2[i][0]: ins[i]=g[i]
        # words taken out must not leave a hole that only one copy fills
        if any(i in g and i in dele and i not in ins for i in dele if dele[i] is None) or any(i in g2 and i in dele and i not in ins for i in dele if dele[i] is None): note('unsure');continue
        if not dele and not ins: note('differ');continue
        new=[]
        for i in range(len(o)+1):
            if i in ins: new+=ins[i][0]
            if i<len(o) and (i not in dele or dele[i]): new.append(dele[i][0] if i in dele else o[i])
        if bald(new)==bald(o): continue
        strs={toks[a+i][1] for i in dele}|({near(a+i) for i in ins})
        if len(strs)!=1: note('crosses');continue
        si=strs.pop();ok=True
        for i in ins:
            # an added word needs a neighbour in the same string on both sides, or it may belong next door
            if a+i==0 or a+i>=len(toks) or toks[a+i-1][1]!=si or toks[a+i][1]!=si: ok=False
        if S[si][2][2]=='t' and any(toks[a+i][0]=='باب' for i in dele): ok=False
        if not ok or 'كتاب' in new and 'كتاب' not in o: note('edge');continue
        at=S[si][2];key=at[3] if at[2]=='h' else at[:2]
        if key in KEEP or at[2]=='h' and at[:2] in KEEP and at[0]==61: note('kept');continue
        if len(new)>len(o) and key not in ADD: note('added');continue
        if any(s<toks[a+i][2]<e for i in [*dele,*ins] for s,e in quran[si]): note('quran');continue
        rs,_=w[0];raw=other[0][0];raw2=other[1][0]
        def spell(c,n):
            r=[]
            for z in range(n):
                x=raw[rs+c+z]
                if x=='بن':
                    y=raw2[w[1][0]:w[1][1]]
                    if 'ابن' in y: x='ابن'
                r.append(x)
            return ' '.join(r)
        ch=change.setdefault(si,[])
        for i,v in dele.items(): t=toks[a+i];ch.append((t[2],t[3],spell(v[1],1) if v else ''))
        for i,v in ins.items(): t=toks[a+i];ch.append((t[2],t[2],spell(v[1],len(v[0]))+' '))
        log.append(('done',S[si][2],' '.join(o),' '.join(new),''))
    for si,ch in change.items():
        own,i,_,x=S[si]
        for s,e,r in sorted(ch,key=lambda c:(c[0],c[1]),reverse=True): x=x[:s]+r+x[e:]
        own[i]=clean(x)
    for key,a,b in PRINT:
        hit=[(o,i) for o,i,at,_ in S if key==(at[3] if at[2]=='h' else at[:2]) and a in o[i]]
        assert len(hit)==1,(key,len(hit))
        o,i=hit[0];o[i]=o[i].replace(a,b,1)
    return log
def clean(x):
    x=re.sub(r'[ ]+',' ',x)
    for _ in range(4):
        x=re.sub(r'«[ ؟]*»|\( *\)|\{ *\}( *\[[^\]]*\])?|" *"','',x)
        x=re.sub(r' +([،:؛.؟»])',r'\1',x);x=re.sub(r'([،:؛]) *([،؛]|:(?!:)|\.(?!\.))',lambda m:':' if ':' in m[0] else m[2],x);x=re.sub(r'« *[،:؛.] *','«',x);x=re.sub(' +',' ',x)
    x=re.sub(r'« +','«',x);x=re.sub(r'(^|\s)(عن|أبي|و?حدثنا|حدثني|أخبرنا|من)[،:] (?!أو|وأ)',r'\1\2 ',x)
    x=re.sub(r'(^|(?:^|\s)(?:أن|عن|و?قال|سمعت|حدثنا|أخبرنا)|[،:]) بن ',r'\1 ابن ',x);x=re.sub(r'\s*:$','',x.strip())
    x=re.sub(r'(\s*"?\s*،)+(["»]?)$',r'\2',x.strip())
    return x.lstrip('،:؛. ')
