"""Shot videos and stills from the four Flow clips: trims, clean-up of Flow's stray sparkles, soft dissolves. Flow's own mark is never touched."""
import cv2, numpy as np, subprocess
from PIL import Image
W, H, F = 1080, 1920, 24
def rd(f):
    c = cv2.VideoCapture(f); o = []
    while True:
        k, g = c.read()
        if not k: return o
        o.append(g)
know, plan, boss, torn = [rd(f + '.mp4') for f in ('know', 'plan', 'boss', 'torn')]
def wipe(fr, box, ref, a, b, th):   # replace bright specks in a box with the same spot from a clean frame
    x0, y0, x1, y1 = box; R = ref[y0:y1, x0:x1].astype(float)
    for i in range(a, min(b, len(fr))):
        g = fr[i][y0:y1, x0:x1].astype(float); m = (((g.min(2) - R.min(2)) > th) & (g.min(2) > 118)).astype('uint8')
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), 'uint8')); m = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), 'uint8')).astype('float32'), (0, 0), 1.5)[..., None]
        f = fr[i].copy(); f[y0:y1, x0:x1] = (g * (1 - m) + R * m).round().astype('uint8'); fr[i] = f
T0 = [g.copy() for g in torn]
wipe(torn, (222, 884, 308, 972), T0[95], 70, 95, 14)                 # sparkle on Tara's neck
wipe(torn, (545, 672, 705, 790), np.median(np.stack(T0[78:88]), 0).astype('uint8'), 88, 120, 14)   # specks on the colleague's cheek
wipe(torn, (280, 630, 355, 700), np.median(np.stack(T0[90:96]), 0).astype('uint8'), 96, 120, 12)     # fleck on Tara's forehead
wipe(torn, (530, 1074, 584, 1131), np.median(np.stack(T0[62:92]), 0).astype('uint8'), 26, 120, 7)    # stray sparkle above Flow's own mark (the mark itself starts at y 1135)
up = lambda g: cv2.resize(g, (W, H), interpolation=cv2.INTER_LANCZOS4)
def seg(fr, a, b, sp=1, last=None):
    n = round((b - a) / sp * F); return [up(fr[min(int(round((a + i * sp / F) * F)), (last if last is not None else len(fr) - 1))]) for i in range(n)]
sm = lambda z: z * z * (3 - 2 * z)
calm = know[:37] + [know[j] for j in (35, 34, 33, 32, 33, 34, 35, 36) * 3]   # both mouths closed here. After his line she keeps her small smile; the slow blink and head lift that read as a sigh are left out
S = {'know': [up(g) for g in calm],
     'plan': [up(plan[j]) for j in range(41, 34, -1)] + seg(plan, 34 / 24, 4.2) + seg(plan, 4.2, 4.84, 1.4) + seg(plan, 4.84, 6.0),
     'boss': seg(boss, .4, 3.5, 1, 73),                                # stops before he repeats his line
     'torn': seg(torn, .75, 1.95) + seg(torn, 1.95, 3.1, 1.4) + seg(torn, 3.1, 5.0)}
LEN = dict(know=1.8, plan=4.6, boss=2.85, torn=3.6); DIS = dict(plan=6, boss=6, torn=6); prev = None
for k, fr in S.items():
    n = round(LEN[k] * F); m = DIS.get(k, 0); print(k, len(fr), n)
    p = subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p t-{k}.mp4'.split(), stdin=subprocess.PIPE)
    for i in range(n + 1):
        f = fr[min(i, len(fr) - 1)]
        if prev and i < m: a = sm((i + 1) / (m + 1)); f = cv2.addWeighted(f, a, prev[min(i, len(prev) - 1)], 1 - a, 0)
        if i == m: cv2.imwrite(f'still-{k}.jpg', f)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); prev = [fr[min(n + i, len(fr) - 1)] for i in range(12)]
cv2.imwrite('end-from.png', prev[2])
def nomark(im):                                                        # white mark on Tara's cheek that looked like a tear
    h, w = im.shape[:2]; x0, x1, y0, y1 = [int(round(v)) for v in (272 / 393 * w, 292 / 393 * w, 408 / 703 * h, 424 / 703 * h)]
    r = im[y0:y1, x0:x1].astype(int); bg = np.median(r.reshape(-1, 3), 0); m = np.zeros((h, w), 'uint8'); m[y0:y1, x0:x1] = ((r.min(2) - bg.min()) > 22) * 255
    m = cv2.dilate(m, np.ones((5, 5), 'uint8')); print('cheek mark px', int((m > 0).sum())); return cv2.inpaint(im, m, 4, cv2.INPAINT_TELEA)
for a, b in (('base', 'end-photo'), ('lean', 'end-photo-lean')):
    im = nomark(cv2.imread(a + '.png')); h, w = im.shape[:2]; pad = max(0, round((h * 9 / 16 - w) / 2)); print(a, w, h, pad)
    cv2.imwrite(b + '.png', np.pad(im, ((0, 0), (pad, pad), (0, 0)), 'edge'))
