from pocketsphinx import Decoder
from scipy.io import wavfile
from scipy.signal import resample_poly
import sys
T={'who':'who invited my ex','eat':'maybe he came for you then why is he eating','bride':"did the bride call him she can't stand him",'phone':'you did you invited your whole phone i never deleted him'}
def al(y,s):
    d=Decoder(samprate=16000,lm=None,bestpath=False); d.set_align_text(s); d.start_utt(); d.process_raw(y.tobytes(),full_utt=True); d.end_utt(); g=d.seg(); return [(w.word,w.start_frame/100) for w in g if w.word[0]!='<'] if g else []
for o in('.','out-clone','out-saved'):
    for c,s in T.items():
        y=wavfile.read(f'{o}/'+(f'{c}.wav' if o=='.' else f'a-{c}.wav'))[1]; y=resample_poly(y.astype(float),160,441).astype('int16'); a=al(y,s); print(o,c,'OK' if [w.split('(')[0] for w,_ in a]==s.split() else 'DIFF',[t for _,t in a])
