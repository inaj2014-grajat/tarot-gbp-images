from build import *
TL=lines('kanikaT1',T); T2=lines('kanikaT2',T); TL[T[2]]=T2[T[2]]; TL[T[4]]=T2[T[4]]; ML=lines('meeraM1',M); A={**{s:TL[s] for s in T},**{s:ML[s] for s in M}}; os.makedirs('c-18',exist_ok=True)
for c,ss in(('who',[T[2]]),('eat',[M[4],T[3]]),('bride',[M[5],T[4]]),('phone',[M[6],T[5]])):
    for s in ss: print(s,A[s][3]); assert A[s]
    wavfile.write(f'c-18/a-{c}.wav',SR,(np.clip(clip(c,[(s,A[s]) for s in ss]),-1,1)*32767).astype('int16'))
