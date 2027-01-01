"""Lift only Meera's line ("The Bangalore job... have you decided?") in clip4-job.mp4: 3 semitones up and 1.5x the pitch movement,
timing untouched so lips stay in sync (Praat overlap-add). Tara's line is not changed. Writes clip4-voice.wav."""
import parselmouth, numpy as np, subprocess
from parselmouth.praat import call
subprocess.run('ffmpeg -y -v error -i clip4-job.mp4 -vn -ac 1 -ar 44100 a-job.wav'.split(), check=True)
s = parselmouth.Sound('a-job.wav'); A, B = .6, 3.3
m = call(s, 'To Manipulation', .01, 110, 500); pt = call(m, 'Extract pitch tier'); n = call(pt, 'Get number of points')
P = [(call(pt, 'Get time from index', i), call(pt, 'Get value at index', i)) for i in range(1, n + 1)]
med = np.median([f for t, f in P if A < t < B]); new = call('Create PitchTier', 'x', 0, s.duration)
for t, f in P:
    if A < t < B: f = med * 2 ** ((3 + np.clip(12 * np.log2(f / med) * 1.5, -5, 10)) / 12)
    call(new, 'Add point', t, float(f))
call([new, m], 'Replace pitch tier'); y = call(m, 'Get resynthesis (overlap-add)').values[0]; x = s.values[0].copy(); L = min(len(x), len(y))
t = np.arange(L) / 44100; k = np.interp(t, [A - .05, A, B, B + .05], [0, 1, 1, 0]); x[:L] = x[:L] * (1 - k) + y[:L] * k  # only her line is replaced
parselmouth.Sound(x, 44100).save('clip4-voice.wav', 'WAV')
