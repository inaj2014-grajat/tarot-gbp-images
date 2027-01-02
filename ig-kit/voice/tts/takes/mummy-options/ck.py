import sys; sys.path.insert(0,'..')
from fit import rd,segs,SR
from pocketsphinx import Decoder
from scipy.signal import resample_poly
import numpy as np, parselmouth
open('m.gram','w').write('''#JSGF V1.0;
grammar g; public <s> = ( nothing (better | data | beta | bet a) | it's not (for you | fair | four) | [me (go a | goa | girl | core)] i (waited | wanted) (thirty | dirty | thirteen | forty) years | me (go a | goa) | (what | where) are you (waiting | wanting) for );''')
for k in 'ABC':
  for t in '12':
    y=rd(k+t+'.wav'); S=segs(y); f=parselmouth.Sound(y,SR).to_pitch().selected_array['frequency']; f=f[f>0]
    print(k+t,f'{len(y)/SR:.1f}s pitch median {np.median(f):.0f} Hz, spread {12*np.log2(np.percentile(f,90)/np.percentile(f,10)):.1f} st', [(round(a,2),round(b,2)) for a,b in S])
    for a,b in S:
        z=np.pad(resample_poly(y[int(max(0,a-.05)*SR):int((b+.05)*SR)],160,441),4000); d=Decoder(samprate=16000,jsgf='m.gram'); d.start_utt(); d.process_raw((np.clip(z,-1,1)*32767).astype('int16').tobytes(),full_utt=True); d.end_utt(); h=d.hyp(); print('   ',round(b-a,2),h.hypstr if h else None)
