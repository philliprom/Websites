"""Tonhöhenverlauf je Aufnahme in Halbtönen (Bezug 175 Hz), 60-ms-Schritte; Lücken = stimmlos/Stille."""
import sys, numpy as np, soundfile as sf, parselmouth
for p in sys.argv[1:]:
    y,sr=sf.read(p); y=y.mean(1) if y.ndim>1 else y
    pi=parselmouth.Sound(y,sr).to_pitch(time_step=0.01,pitch_floor=90,pitch_ceiling=450)
    f=pi.selected_array['frequency']; t=pi.xs()
    aus=[]
    for a in np.arange(0,len(y)/sr,0.06):
        q=f[(t>=a)&(t<a+0.06)]; q=q[q>0]
        aus.append(f"{12*np.log2(np.median(q)/175):+.0f}" if len(q)>=3 else "·")
    print(p.split('_')[-1][:-4].rjust(3), ' '.join(aus))
