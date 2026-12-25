"""Schritt 2: Texte sprechen lassen. Aufruf siehe LIESMICH.md"""
import json,os,re,sys,subprocess,numpy as np
from multiprocessing import Pool
import lautschrift as L
SR=24000;FRAGE=re.compile(r"^(e |mas |então |desculpe |já agora )?((a|de|em|com|por|para|há|desde|até|sobre) )?(o )?(quem|que|qual|quais|quando|onde|aonde|como|quanto|quanta|quantos|quantas|porque|porquê)\b",re.I)
S={}
# Telefonnummern Ziffer für Ziffer
TEL=re.compile(r'\b\d{3} \d{3} \d{3}\b');ZIF='zero um dois três quatro cinco seis sete oito nove'.split()
def sess():
    if 's' not in S:S['s']=L.load(1)
    return S['s']
def janein(t):
    if not t.endswith('?'):return False
    return not FRAGE.search(re.split(r'[,.!:;]\s+',t[:-1])[-1].strip())
def satz(t,v,speed,seed):
    t=t.strip();t=t if t[-1] in '.?!' else t+'.'
    T,X=L.toks(t);s=sess();kw=dict(speed=speed,seed=seed)
    if janein(t) and any(X):
        o=L.run(s,T,X,v,full=True,**kw);dur=o[1].reshape(-1);f0=o[6].reshape(-1);vo=o[3].reshape(-1);st=max(i for i,x in enumerate(X) if x);a=int(dur[:st].sum());e=int(dur[:len(T)-2].sum());n=int(dur.sum())
        g=f0[:n];ok=(g>40)&(vo[:n]>.5) if vo.max()<=1.01 else g>40;med=float(np.median(g[ok])) if ok.any() else (190. if v=='f' else 105.)
        if e-a>=3:
            # ab dem letzten betonten Vokal: kurz tief ansetzen, dann rund sechs Halbtöne steigen
            z=np.linspace(0,1,e-a);ziel=np.interp(z,[0,.25,.6,1],[-1.5,-2.,1.,6.])/12*np.log(2);off=np.zeros((1,3000),np.float32);cur=np.log(np.maximum(g[a:e],40)/med);cur=np.where(g[a:e]>40,cur,0)
            off[0,a:e]=ziel-cur;off[0,e:min(n,3000)]=off[0,e-1];bo=np.zeros((1,3000),np.float32)
            if v=='m':bo[0,a:e]=8.
            return L.run(s,T,X,v,off=off,boost=bo,**kw)
    return L.run(s,T,X,v,**kw)
def zu(w,vor=.05,nach=.12):
    k=int(SR*.01);e=np.sqrt(np.convolve(w*w,np.ones(k)/k,'same'));i=np.where(e>max(.004,e.max()*.018))[0]
    if not len(i):return w
    w=w[max(0,i[0]-int(SR*vor)):i[-1]+int(SR*nach)].copy();f=int(SR*.012);w[:f]*=np.linspace(0,1,f);w[-f*3:]*=np.linspace(1,0,f*3);return w
def pegel(w):
    e=np.abs(w);r=np.sqrt(np.mean(w[e>e.max()*.05]**2)) if e.max()>0 else 1;w=w*(.13/r);m=np.abs(w).max();return np.tanh(w/.95)*.95 if m>.95 else w
def text(t,v,art,seed=1,tempo=1.):
    """Gedankenstriche nach einem Satzende sind Sprecherwechsel: dann spricht die andere Stimme."""
    t=TEL.sub(lambda m:', '.join(' '.join(ZIF[int(c)] for c in g) for g in m.group(0).split()),t)
    sp=.82 if art in('karte','wort','verb') or len(t)<14 else .87 if len(t)<26 else .94;sp*=tempo;o=[];rollen=re.split(r'(?:(?<=[.?!])|^)\s*–\s+',t);rollen=[r for r in rollen if r.strip()]
    for i,r in enumerate(rollen):
        w=v if i%2==0 else 'm' if v=='f' else 'f'
        for j,x in enumerate(re.findall(r'[^.?!]+[.?!]*',r)):
            if not re.search(r'\w',x):continue
            if o:o.append(np.zeros(int(SR*(.45 if j==0 else .3)),np.float32))
            o.append(pegel(zu(satz(x,w,sp,seed))))
    return np.concatenate(o)
def mp3(w,f):
    p=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-codec:a','libmp3lame','-b:a','40k','-map_metadata','-1',f],input=w.astype(np.float32).tobytes(),capture_output=True)
    if p.returncode:raise RuntimeError(p.stderr.decode())
def job(a):
    k,t,v,art,ziel,seed=a
    try:w=text(t,v,art,seed);mp3(w,'%s/%s.mp3'%(ziel,k));return k,round(len(w)/SR,2),''
    except Exception as e:return k,0,repr(e)+' '+t
if __name__=='__main__':
    ein,ziel=sys.argv[1:3];nur=sys.argv[3] if len(sys.argv)>3 else '';os.makedirs(ziel,exist_ok=True);T=[x for x in json.load(open(ein)) if not nur or x[3]==nur]
    T=[x for x in T if not os.path.exists('%s/%s.mp3'%(ziel,x[0]))]
    with Pool(4) as p:R=p.map(job,[(*x,ziel,1) for x in T],chunksize=8)
    f=[r for r in R if r[2]];print(len(R),'Aufnahmen,',round(sum(r[1] for r in R)/60,1),'Minuten,',len(f),'Fehler');[print(r) for r in f[:20]]
