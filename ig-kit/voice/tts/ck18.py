from pocketsphinx import Decoder
from scipy.io import wavfile
from scipy.signal import resample_poly
import numpy as np
open('g18.gram','w').write('''#JSGF V1.0;
grammar g; public <s> = (who invited my (ex | eggs | x | friend) | maybe he came (for you | too | home) | then why is he (eating | reading | leaving) | did the bride (call him | invite him | follow him | calm) | she (can't | can) stand him | you did you invited your whole (phone | home | family) | i never (deleted | dated | did it) him );''')
for c,a,b in(('who',.15,2.0),('eat',.5,2.1),('eat',2.4,4.0),('bride',.45,1.9),('bride',2.62,4.25),('phone',.35,3.0),('phone',3.05,4.6)):
    y=wavfile.read(f'c-18/a-{c}.wav')[1][int(a*44100):int(b*44100)]; y=np.pad(resample_poly(y.astype(float),160,441).astype('int16'),4000)
    d=Decoder(samprate=16000,jsgf='g18.gram'); d.start_utt(); d.process_raw(y.tobytes(),full_utt=True); d.end_utt(); h=d.hyp(); print(c,'|',h.hypstr if h else None)
