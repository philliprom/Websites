import sys, json, numpy as np, soundfile as sf
# Geräuschpegel (Mix minus Stimme) je halbe Sekunde, dazu Stimme
f=sys.argv[1]; B=f if f.startswith('/') else f'/home/user/Websites/sohigh-kurz/folgen/{f}/build/'
m,sr=sf.read(B+'mix_ohne_musik.wav'); v,sr2=sf.read(B+'voice.wav')
m=m.mean(1) if m.ndim>1 else m; v=v.mean(1) if v.ndim>1 else v
assert sr==sr2; n=min(len(m),len(v)); m,v=m[:n],v[:n]
g=float(np.dot(m,v)/np.dot(v,v)); r=m-g*v
db=lambda x:20*np.log10(np.sqrt(np.mean(x*x))+1e-9)
w=int(sr*0.1); pk=[(i/10, db(r[i*w:(i+1)*w]), db(g*v[i*w:(i+1)*w])) for i in range(n//w)]
print('Faktor %.2f  Geräusch gesamt %.1f dB  Stimme %.1f dB'%(g,db(r),db(g*v)))
print('lauteste Zehntel:', '  '.join('%.1fs %.0f/%.0f'%p for p in sorted(pk,key=lambda p:-p[1])[:22]))
