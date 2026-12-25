"""Schritt 3 (freiwillig): Whisper small hört die Aufnahmen gegen und meldet Abweichungen. Aufruf siehe LIESMICH.md"""
import json,os,re,subprocess,sys,unicodedata,numpy as np
from multiprocessing import Pool
Z={}
def nz(t):
    t=unicodedata.normalize('NFD',t.lower());t=''.join(c for c in t if not unicodedata.combining(c));return re.sub(r'[^a-z0-9]','',t)
def cer(a,b):
    a=nz(a);b=nz(b);d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        p=d[0];d[0]=i
        for j,y in enumerate(b,1):q=d[j];d[j]=min(d[j]+1,d[j-1]+1,p+(x!=y));p=q
    return round(d[-1]/max(1,len(a)),2)
def job(a):
    import sherpa_onnx
    k,t,v,art,ziel,wh=a
    if 'r' not in Z:Z['r']=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=wh+'/small-encoder.int8.onnx',decoder=wh+'/small-decoder.int8.onnx',tokens=wh+'/small-tokens.txt',language='pt',num_threads=1)
    w=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','%s/%s.mp3'%(ziel,k),'-f','f32le','-ar','16000','-ac','1','-'],capture_output=True).stdout,np.float32)
    # Whisper hört höchstens 30 s: längere Aufnahmen in Stücken
    h=[]
    for i in range(0,len(w),16000*28):
        s=Z['r'].create_stream();s.accept_waveform(16000,np.concatenate([np.zeros(4800,np.float32),w[i:i+16000*28],np.zeros(8000,np.float32)]));Z['r'].decode_stream(s);h.append(s.result.text.strip())
    h=' '.join(h);return [k,t,v,art,h,cer(t,h),round(len(w)/16000,2)]
if __name__=='__main__':
    ein,ziel,wh,aus=sys.argv[1:5];T=[x for x in json.load(open(ein)) if x[3]!='wort']
    with Pool(int(os.environ.get('N','3'))) as p:
        with open(aus,'w') as f:
            for r in p.imap_unordered(job,[(*x,ziel,wh) for x in T],chunksize=4):f.write(json.dumps(r,ensure_ascii=False)+'\n');f.flush()
