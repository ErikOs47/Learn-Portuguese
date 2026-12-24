"""Text -> Laute (europäisches Portugiesisch, Lissabon) und Sprachmodell tiny-voca PT-PT 2.1.
Grundlage ist tugaphone; ZU, AUF und FEST korrigieren Wörter, die es falsch ausspricht."""
import json,os,re,numpy as np,onnxruntime as ort,unicodedata
from tugaphone import TugaPhonemizer
R=os.environ.get('STIMMEN_MODELL','modell')+'/'
C=json.load(open(R+'tiny-voca-pt-pt-2.1.json'));ID={s:i for i,s in enumerate(C['symbols'])}
G=TugaPhonemizer();N=unicodedata.normalize
SY=sorted([N('NFC',s) for s in C['symbols'] if len(s)>0 and not s.startswith('<')],key=lambda s:-len(s));IDN={N('NFC',s):i for s,i in ID.items()}
V=set(N('NFC',x) for x in ['i','e','ɛ','a','ɐ','ɔ','o','u','ɨ','ĩ','ẽ','ɐ̃','õ','ũ','ɐ̃ʊ̃'])
def norm(p):
    p=N('NFD',p).replace('ɫ','l').replace('g','ɡ').replace('ʀ','ʁ').replace('ɐ̃w̃','ɐ̃ʊ̃').replace('j̃','j').replace('w̃','w').replace('ˌ','')
    return N('NFC',p)
# Betonter Vokal geschlossen statt offen (Prüfung gegen Infopédia-/Priberam-Lautung aus dem Sprachwissen, zweite Quelle eSpeak)
ZU=set("""bebo devo escrevo percebo recebo prometo conheço apareço cresço esqueço esqueças ofereço pareço desço perco
chego chegam chegue chegues cheguem comeste bebeste vendeste aprendeste escreveste recebeste conheceste conheceram ofereceram comeram beberam esqueceram venderam aprenderam escreveram receberam
leem veem teve esteve terça preto pretos pedro colete exagero corro sofro chova esposa gorro mosca""".split())
AUF=set("olham olhas olha".split())
# Ganze Wörter von Hand
FEST={"wi":"wˈaj","fi":"fˈaj","couvert":"kuvˈɛɾ","mail":"mˈejl","padeiro":"padˈejɾu","padaria":"padɐɾˈiɐ","esquecer":"ɨʃkɛsˈeɾ","aquecimento":"ɐkɛsimˈẽtu","receção":"ʁɨsɛsˈɐ̃ʊ̃","direção":"diɾɛsˈɐ̃ʊ̃","fatura":"fatˈuɾɐ","refletor":"ʁɨflɛtˈoɾ","protetor":"pɾutɛtˈoɾ","proteção":"pɾutɛsˈɐ̃ʊ̃","injeção":"ĩʒɛsˈɐ̃ʊ̃","inspeção":"ĩʃpɛsˈɐ̃ʊ̃","infeção":"ĩfɛsˈɐ̃ʊ̃","reação":"ʁiasˈɐ̃ʊ̃","exceção":"ɨʃsɛsˈɐ̃ʊ̃","setor":"sɛtˈoɾ","aquecer":"ɐkɛsˈeɾ","ator":"atˈoɾ","atriz":"atɾˈiʃ","atual":"atuˈal","diretor":"diɾɛtˈoɾ","reflexo":"ʁɨflˈɛksu","schmidt":"ʃmˈit","weber":"vˈebɛɾ"}
FEST={k:N('NFC',v) for k,v in FEST.items()}
EI='ej'
def betont(q,m):
    i=q.rfind('ˈ')
    for j in range(i+1,len(q)):
        if q[j] in m:return q[:j]+m[q[j]]+q[j+1:]
        if q[j] in 'iɨeɛaɐɔouĩẽõũ':break
    return q
def phon(chunk):
    ws=[w for w in re.split(r"[\s\-]+",chunk.strip().lower()) if w];p=norm(G.phonemize_sentence(chunk,'pt-PT')).split()
    if len(ws)==len(p):
        for i,w in enumerate(ws):
            if w in FEST:p[i]=FEST[w]
            elif w in ZU:p[i]=betont(p[i],{'ɛ':'e','ɔ':'o'})
            elif w in AUF:p[i]=betont(p[i],{'o':'ɔ'})
    q=' '.join(p).replace('nuvɨsˈ','nɔvɨsˈ').replace('nuvɨˈs','nɔvɨˈs').replace('sɨtɨˈs','sɛtɨˈs')
    q=re.sub(r'(^| )(ˈ?)(?:ejʃ|iʃ)(?=[^aeiouɐɛɔɨ\s])',lambda m:m.group(1)+m.group(2)+ES,q)
    return q.replace('ej',EI)
ES='ɨʃ'
def toks(text,mode='vowel',bos=True,sp=True):
    T=[];S=[]
    if bos:T.append(ID['<bos>']);S.append(0)
    parts=re.findall(r'[^,.?!;:…—–()"“”«»]+|[,.?!;:…—–()"“”«»]',text)
    for x in parts:
        x=x.strip()
        if not x:continue
        if x in ',.?!;:…':T.append(ID[x]);S.append(0);continue
        if x in '—–':T.append(ID['—']);S.append(0);continue
        if x in '()"“”«»':continue
        if sp and T and T[-1]!=ID['<bos>']:T.append(ID['<sp>']);S.append(0)
        for wi,w in enumerate(phon(x).split()):
            if wi and sp:T.append(ID['<sp>']);S.append(0)
            st=0;i=0
            while i<len(w):
                if w[i]=='ˈ':st=1;i+=1;continue
                for s in SY:
                    if w.startswith(s,i):
                        v=s in V;T.append(IDN[s]);S.append(1 if st and (v or mode=='onset') else 0)
                        if v:st=0
                        i+=len(s);break
                else:
                    if w[i] not in '·.-':raise ValueError('Laut %r in %r'%(w[i],w))
                    i+=1
    if bos:T.append(ID['<eos>']);S.append(0)
    return T,S
def load(th=1):
    so=ort.SessionOptions();so.intra_op_num_threads=th;so.inter_op_num_threads=1;return ort.InferenceSession(R+'tiny-voca-pt-pt-2.1.onnx',so,providers=['CPUExecutionProvider'])
def run(s,T,S,voice,speed=1.,ps=0.,pr=1.,seed=1,off=None,boost=None,full=False):
    rng=np.random.default_rng(seed);f=np.zeros((1,3000),np.float32)
    o=s.run(None,dict(tokens=np.array([T],np.int64),stress=np.array([S],np.int64),voice=np.array([0 if voice=='f' else 1],np.int64),speed=np.array([speed],np.float32),pitch_shift=np.array([ps],np.float32),pitch_range=np.array([pr],np.float32),noise=rng.standard_normal((1,3000*256)).astype(np.float32),pitch_offset=f if off is None else off,voice_boost=f if boost is None else boost))
    return o if full else o[0].reshape(-1)
