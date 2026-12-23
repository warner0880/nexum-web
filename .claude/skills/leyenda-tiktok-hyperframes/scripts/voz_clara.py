"""voz_clara.py <proyecto> [otro proyecto…]  (ep. 26): cuántos dB sobresale la voz sobre la cama DURANTE cada palabra (voz×0.92, cama×0.78) y las 12 palabras más tapadas. Compáralo con un episodio de terror ya aprobado: mediana ≥ 14 dB y p5 ≥ 1 es lo normal en la serie"""
import json,sys,numpy as np,soundfile as sf
def go(p):
    v,sr=sf.read(p+"/assets/audio/voice.wav"); b,_=sf.read(p+"/assets/audio/bed.wav"); v=v if v.ndim==1 else v.mean(1); b=b if b.ndim==1 else b.mean(1)
    n=min(len(v),len(b)); v=v[:n]*.92; b=b[:n]*.78; W=json.load(open(p+"/tools/words.json")); S=json.load(open(p+"/tools/timing.json"))["starts"]; r=[]
    for l,ws in enumerate(W):
        for w,a,c in ws:
            i,j=int((S[l]+a)*sr),int((S[l]+c)*sr); r.append((20*np.log10(np.sqrt(np.mean(v[i:j]**2))/(np.sqrt(np.mean(b[i:j]**2))+1e-9)),l,w))
    x=sorted(r); print(p.rstrip("/").split("/")[-1],"mediana %.1f dB · p5 %.1f · mín %.1f"%(np.median([q[0] for q in r]),np.percentile([q[0] for q in r],5),x[0][0])); print("   ",[(round(float(a),1),l,w) for a,l,w in x[:12]])
for p in sys.argv[1:]: go(p)
