"""Schritt 3b (freiwillig): Auffällige Aufnahmen aus pruefe.py in mehreren Fassungen neu sprechen, die verständlichste behalten.
Aufruf: besser.py ergebnis.jsonl audio/1 WHISPER-ORDNER"""
import json,os,sys,numpy as np
from multiprocessing import Pool
import sprich as P,pruefe as Q
def job(a):
    k,t,v,art,alt,ziel,wh=a;best=(alt,None,'');f='%s/%s.tmp'%(ziel,k)
    for seed,tempo in ((1,.88),(2,.94),(3,1.08),(1,.8)):
        try:w=P.text(t,v,art,seed,tempo)
        except Exception:continue
        os.makedirs(f,exist_ok=True);P.mp3(w,f+'/%s.mp3'%k);r=Q.job([k,t,v,art,f,wh])
        if r[5]<best[0]-.04:best=(r[5],open(f+'/%s.mp3'%k,'rb').read(),r[4])
        os.remove(f+'/%s.mp3'%k);os.rmdir(f)
        if best[0]<.05:break
    if best[1]:open('%s/%s.mp3'%(ziel,k),'wb').write(best[1])
    return [k,t,v,art,best[2],best[0],alt]
if __name__=='__main__':
    ein,ziel,wh=sys.argv[1:4];R=[json.loads(l) for l in open(ein)];R=[r for r in R if r[5]>.12 and not any(c.isdigit() for c in r[4])]
    with Pool(int(os.environ.get('N','4'))) as p:
        n=0;b=0;g=[]
        for r in p.imap_unordered(job,[(r[0],r[1],r[2],r[3],r[5],ziel,wh) for r in R],chunksize=2):n+=1;b+=r[5]<r[6];g.append(r)
    print(n,'geprüft,',b,'verbessert, Fehler im Mittel %.1f -> %.1f %%'%(100*np.mean([min(1,r[6]) for r in g]),100*np.mean([min(1,r[5]) for r in g])))
    json.dump(g,open(ein+'.besser.json','w'),ensure_ascii=False)
