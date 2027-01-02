import os, sys; sys.path.insert(0,'/home/user/Websites/sohigh-kurz')
import numpy as np, soundfile as sf, asr
for p in sys.argv[1:]:
    w,sr=sf.read(p,dtype="float32"); w=w.mean(1) if w.ndim>1 else w
    ws,hyp=asr.words(w,sr)
    print(p.split('/')[-1][:-4].split('_')[-1].rjust(3), ' '.join(f"{x[0].strip() if isinstance(x[0],str) else x}({x[1]:.2f}–{x[2]:.2f} {x[3]:.2f})" for x in ws))
