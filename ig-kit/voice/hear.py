"""Whisper large-v3-turbo word check. python3 hear.py file.wav [...]: what a listener would write down, phrase by phrase.
Setup: pip install sherpa-onnx; get sherpa-onnx-whisper-turbo.tar.bz2 from github.com/k2-fsa/sherpa-onnx (release tag asr-models) and unpack it in /home/claude/asr."""
import sys,numpy as np,sherpa_onnx
from scipy.io import wavfile
from scipy.signal import resample_poly
d='/home/claude/asr/sherpa-onnx-whisper-turbo/turbo-'
R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='en',num_threads=4)
def hear(y,sr):
    z=np.pad(resample_poly(y,16000//100,sr//100),8000).astype('float32'); s=R.create_stream(); s.accept_waveform(16000,z); R.decode_stream(s); return s.result.text.strip()
if __name__=='__main__':
    sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/tts'); from fit import segs
    for f in sys.argv[1:]:
        sr,y=wavfile.read(f); y=y/32768; print(f.split('/')[-1],'| whole:',hear(y,sr),flush=True)
        for a,b in segs(y): print('    %.2f-%.2f'%(a,b),hear(y[int(max(0,a-.05)*sr):int((b+.1)*sr)],sr),flush=True)
