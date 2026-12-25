"""Schritt 4: Verzeichnis der Aufnahmen schreiben (audio/liste.js). Aufruf siehe LIESMICH.md"""
import json,os,re,sys
ein,audio,v=sys.argv[1:4];T=json.load(open(ein));da={f[:-4]:os.path.getsize('%s/%s/%s'%(audio,v,f)) for f in os.listdir(audio+'/'+v) if f.endswith('.mp3')}
aus=set(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'gesperrt.txt')).read().split()) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'gesperrt.txt')) else set()
h=[x[0] for x in T if x[0] in da and x[0] not in aus]
for f in set(da)-set(h):os.remove('%s/%s/%s.mp3'%(audio,v,f))
A=dict(v=v,mb=round(sum(da[k] for k in h)/1e6),p=dict(f='Olá! Eu sou a Rita. Vamos aprender português juntos?',m='Olá! Eu sou o Pedro. Vamos aprender português juntos?'),info='Eine Frauen- und eine Männerstimme aus Portugal, künstlich erzeugt mit dem freien Sprachmodell tiny-voca PT-PT (Apache 2.0).',h=' '.join(h))
open(audio+'/liste.js','w').write('/* Erzeugt mit tools/stimmen/packe.py, nicht von Hand ändern */\nvar AUD='+json.dumps(A,ensure_ascii=False)+';\n');print(len(h),'Aufnahmen,',A['mb'],'MB')
