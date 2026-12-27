#!/usr/bin/env python3
"""Small life in still shots (Rajat, 21 Dec 2026: "they had movements. Tara sighing, chest moving etc."):
slow breaths and sighs for people, a soft breath for a sleeping or sitting cat.

How: the figure is found with rembg (isnet-anime) and only the figure moves. The upper body rises and settles by a
few pixels, the head moves as one piece with the shoulders (the face is never stretched), and the movement fades
to nothing at the waist, so chairs, railings and sofa lines below stay put. The Flow mark area never moves.
A region can instead be an ellipse (for a reclining sleeper whose outline rembg misses).

Usage: python3 -I lifelayer.py life.json OUTDIR
life.json: {"fps": 24, "shots": {"s1": {"img": "pic.jpg", "dur": 3.4, "figures": [
   {"point": [x, y], "top": 1130, "waist": 1430, "amp": 2.5, "period": 3.0, "phase": 0.2, "sigh_at": 0.3},
   {"ellipse": [cx, cy, rx, ry], "amp": 3, "period": 3.6}]}}}
Coordinates are in the 1080x1920 frame (the picture fitted whole, as in directreel.py). Writes OUTDIR/<shot>.mp4
(picture only, edge darkening baked in, no sound) and OUTDIR/life-check.jpg (each shot's most-moved frame next to its still).
"""
import json, pathlib, subprocess, sys
import numpy as np, cv2
from PIL import Image

cfg = json.load(open(sys.argv[1])); base = pathlib.Path(sys.argv[1]).resolve().parent
out = pathlib.Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True)
W, H, FPS = 1080, 1920, cfg.get("fps", 24)
MARK = (820, 1640, 1040, 1850)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H * .55) / (H * .62)) ** 2)
VIG = np.clip(1 - 0.20 * np.clip(r - 0.55, 0, 1) / 0.45, 0.8, 1); # Darkening eases off towards the Flow mark, so no lighter box shows around it on pale pictures; the mark itself is untouched.
_dx = np.maximum(np.maximum(820 - xx, xx - 1040), 0); _dy = np.maximum(np.maximum(1640 - yy, yy - 1850), 0)
_k = np.clip(np.sqrt(_dx ** 2 + _dy ** 2) / 320, 0, 1); _k = _k * _k * (3 - 2 * _k); VIG = 1 - (1 - VIG) * _k
VIG = VIG[:, :, None]
session = None


def fit(p):
    im = Image.open(p).convert("RGB"); sc = min(W / im.width, H / im.height)
    nw, nh = round(im.width * sc), round(im.height * sc); ox, oy = (W - nw) // 2, (H - nh) // 2
    bg = np.full((H, W, 3), (13, 10, 8), np.uint8); bg[oy:oy + nh, ox:ox + nw] = np.array(im.resize((nw, nh), Image.LANCZOS))
    return bg


def figure_mask(frame, point):
    global session
    from rembg import remove, new_session
    session = session or new_session("isnet-anime")
    m = np.array(remove(Image.fromarray(frame), session=session, only_mask=True)) > 128
    n, lab = cv2.connectedComponents(m.astype(np.uint8))
    x, y = point; k = lab[y, x]
    if k == 0:  # nearest component to the point
        ys, xs = np.where(lab > 0); i = np.argmin((xs - x) ** 2 + (ys - y) ** 2); k = lab[ys[i], xs[i]]
    return (lab == k).astype(np.uint8)


def breath(t, period, phase, sigh_at=None, sigh_len=2.4):
    b = (1 - np.cos(2 * np.pi * (t / period + phase))) / 2
    if sigh_at is not None and sigh_at <= t < sigh_at + sigh_len:  # one deeper breath: slow in, slower out
        u = (t - sigh_at) / sigh_len
        s = np.sin(np.pi * min(u / 0.42, 1) / 2) if u < 0.42 else np.cos(np.pi / 2 * (u - 0.42) / 0.58)
        b = max(b, 2.2 * s)
    return b


checks = []
for sid, s in cfg["shots"].items():
    pic = fit(base / s["img"]); fields = []
    for f in s["figures"]:
        if "ellipse" in f:
            cx, cy, rx, ry = f["ellipse"]
            wgt = np.clip(1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1) ** 0.8
        else:
            if "poly" in f:  # hand-drawn outline, for figures rembg joins together
                m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(f["poly"])], 1)
            else:
                m = figure_mask(pic, f["point"])
            m = cv2.dilate(m, np.ones((13, 13), np.uint8)).astype(np.float32)
            m = cv2.GaussianBlur(m, (31, 31), 0)
            ramp = np.clip((f["waist"] - yy) / max(1, f["waist"] - f["top"]), 0, 1)  # 0 at the waist, 1 from the shoulders up
            ramp = ramp * ramp * (3 - 2 * ramp)
            wgt = m * ramp
        wgt[MARK[1] - 20:MARK[3], MARK[0] - 20:MARK[2]] = 0
        fields.append((f, wgt))
    n = int(round(s["dur"] * FPS)); path = out / f"{sid}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    still = (pic * VIG).astype(np.uint8); most, most_d = still, 0
    for k in range(n):
        t = k / FPS; dy = np.zeros((H, W), np.float32)
        for f, wgt in fields:
            dy += f["amp"] * breath(t, f.get("period", 3.0), f.get("phase", 0.0), f.get("sigh_at")) * wgt
        fr = cv2.remap(pic, xx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)  # sample from below: the body rises
        fr = (fr * VIG).astype(np.uint8)
        if not np.array_equal(fr[MARK[1]:MARK[3], MARK[0]:MARK[2]], still[MARK[1]:MARK[3], MARK[0]:MARK[2]]):
            sys.exit(f"{sid}: Flow mark area moved")
        if dy.max() > most_d: most, most_d = fr, dy.max()
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    diff = (np.abs(most.astype(int) - still.astype(int)).max(2) * 12).clip(0, 255).astype(np.uint8)
    checks.append(np.hstack([cv2.resize(still, (360, 640)), cv2.resize(most, (360, 640)), cv2.resize(cv2.cvtColor(diff, cv2.COLOR_GRAY2RGB), (360, 640))]))
    print(sid, "max lift %.1f px" % most_d)
Image.fromarray(np.vstack(checks)).save(out / "life-check.jpg", quality=85)
