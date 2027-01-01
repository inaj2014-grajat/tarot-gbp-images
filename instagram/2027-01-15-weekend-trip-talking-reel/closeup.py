"""Shot 1, rev 3: Tara's close-up from two Flow stills (0 credits). She breathes in on the gasp, lets it out, blinks twice,
and the phone light pulses with the two buzzes. The Flow mark is never moved, covered or relit. Writes clip1-close.mp4."""
import cv2, numpy as np, subprocess
W, H, F = 1080, 1920, 24
up = lambda p: cv2.resize(cv2.imread(p), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
A, B = up('close-open.png'), up('close-shut.png')
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); ss = lambda z: (lambda c: c * c * (3 - 2 * c))(np.clip(z, 0, 1))
eye = np.maximum(*[ss((1 - np.sqrt(((xx - cx) / 100) ** 2 + ((yy - 1287) / 72) ** 2)) / .18) for cx in (435, 672)])
MARK = (835, 1665, 970, 1815)
d = np.hypot(np.maximum(np.maximum(MARK[0] - xx, xx - MARK[2]), 0), np.maximum(np.maximum(MARK[1] - yy, yy - MARK[3]), 0)); free = ss(d / 130)
body = ss((1840 - yy) / 330) * ss((yy - 780) / 110) * ss((1 - np.abs(xx - 535) / 500) / .25) * free   # head moves as one piece; fades out in the wall
glow = np.exp(-(((xx - 540) / 330) ** 2 + ((yy - 1600) / 330) ** 2)) * free
def lift(t): return np.interp(t, [0, .12, 1.05, 1.55, 2.1, 2.6, 3.6], [0, 0, 7, 7, 1, 0, 2.5])
def lid(t):  # 0 open, 1 shut
    return max(float(np.interp(t, [b, b + .07, b + .14, b + .24], [0, 1, 1, 0])) for b in (1.28, 2.25))
p = subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p clip1-close.mp4'.split(), stdin=subprocess.PIPE)
x0, y0, x1, y1 = MARK
for i in range(round(3.7 * F)):
    t = i / F; l = lid(t); edge = 1215 + 150 * l
    m = (eye * ss((edge - yy) / 14 + .5) * (l > 0))[..., None]; f = A * (1 - m) + B * m
    a = max(float(np.interp(t, [b, b + .05, b + .2, b + .32], [0, 1, 1, 0])) for b in (.04, .42))
    f = f * (1 + .13 * a * glow[..., None] * np.float32([1.1, 1.05, .8]))
    f = cv2.remap(f, xx, yy + np.float32(lift(t)) * body, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    f = f.clip(0, 255).astype(np.uint8); assert np.abs(f[y0:y1, x0:x1].astype(int) - A[y0:y1, x0:x1].clip(0, 255).astype(np.uint8)).max() <= 1
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
