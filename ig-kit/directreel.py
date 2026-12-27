#!/usr/bin/env python3
"""Directed still reel (reel-director skill, section 5) for Tarot by Charu bubble reels.

Same look and rules as stillreel.py (pictures shown whole, no zoom, pan or crop; Flow mark untouched), plus:
- bubbles pop from their tail with a small overshoot (about 0.3 s), each with a soft synthesized pop;
- cutout entries: a person or pet is cut out by comparing the picture with an "empty" Flow edit of the same scene,
  then slides or rises in on an ease-out, and settles before its bubble pops (music dips just before; no whoosh);
- a slight edge darkening, never over the Flow mark (checked: mark pixels identical to the source frame);
- end card: "Ask Charu." first, then the share cutout (someone already in the reel) leans in, then the share bubble.

Usage: python3 -I directreel.py shots.json OUTDIR
shots.json (paths relative to its folder):
{"music_seed": "25", "bed": "office|room|party",
 "shots": [{"img": "full.jpg", "dur": 4.4, "head": ["Line", "**gold**"], "head_px": 64,
            "say": [{"text": "Hi.", "at": 1.2, "box": [x, y], "tip": [x, y]}],
            "enter": {"empty": "empty.jpg", "from": "right|left|rise", "at": 0.3, "dur": 0.6}}],
 "end": {"base": "end-base.png", "lean": "end-lean.png", "pop": "end-pop.png", "dur": 6.6,
         "lean_at": 2.0, "lean_from": "left|swap", "pop_at": 2.8, "tip": [x, y]}}
end-*.png come from endcard_corner.py: base = last picture without the share person, lean = with them, pop = with them and the bubble.
Writes reel.mp4, cover.jpg, contact.jpg, safezone.jpg, frames.jpg (entry frames at full size), report.json. Exit 1 on problems.
"""
import base64, html, json, pathlib, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from scipy.io import wavfile

spec = json.load(open(sys.argv[1])); base = pathlib.Path(sys.argv[1]).resolve().parent
out = pathlib.Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True)
kit = pathlib.Path(__file__).resolve().parent
W, H, FPS, FADE, SR = 1080, 1920, 24, 0.25, 44100
SAFE = dict(x0=65, x1=1015, y0=270, y1=1250, rail_y=1150, rail_x=850)
MARK = (820, 1640, 1040, 1850)  # frame box kept untouched (Flow mark sits inside it on these 768x1376 pictures)
TAIL_LEN, TAIL_W = 80, 36
LOGO = "data:image/png;base64," + base64.b64encode((kit / "assets/logo.png").read_bytes()).decode()
P = lambda p: p if pathlib.Path(p).is_absolute() else base / p
problems = []


def md(s):
    parts = html.escape(s).split("**")
    return "".join(f'<span class="g">{p}</span>' if i % 2 else p for i, p in enumerate(parts)).replace("\n", "<br>")


CSS = f"""
@font-face{{font-family:Inter;src:url({(kit/'fonts/Inter-SemiBold.otf').as_uri()})}}
@font-face{{font-family:Cinzel;font-weight:600;src:url({(kit/'fonts/cinzel-latin-600-normal.woff2').as_uri()})}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}
.band{{position:absolute;left:0;right:0;top:0;height:720px;background:linear-gradient(to bottom,rgba(13,10,8,.76) 0%,rgba(13,10,8,.52) 50%,rgba(13,10,8,0) 100%)}}
.chip{{position:absolute;top:296px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:12px;
  background:rgba(13,10,8,.72);border:1px solid rgba(212,175,90,.6);border-radius:40px;padding:8px 22px 8px 10px;
  font-family:Cinzel;font-weight:600;font-size:22px;letter-spacing:.28em;color:#D4AF5A;white-space:nowrap}}
.chip img{{width:40px;height:40px;border-radius:50%}}
.head{{position:absolute;top:372px;left:80px;right:80px;text-align:center;font-family:Inter;font-size:60px;line-height:1.18;color:#F6F0E6;text-shadow:0 2px 14px rgba(0,0,0,.7)}}
.g{{color:#E9C46A}}
.say{{position:absolute;transform:translate(-50%,-50%);background:#FBF5E8;color:#14110d;font-family:Inter;line-height:1.22;
  padding:20px 34px;border-radius:36px;max-width:640px;width:max-content;text-align:center;box-shadow:0 8px 26px rgba(0,0,0,.30)}}
"""
TAILJS = """<script>(function(){const L=%d,HW=%d,svg=document.getElementById('tails');let h='';
document.querySelectorAll('.say').forEach(e=>{const r=e.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2,
tx=+e.dataset.tx,ty=+e.dataset.ty,dx=tx-cx,dy=ty-cy,d=Math.hypot(dx,dy)||1,ux=dx/d,uy=dy/d,
hw=r.width/2-24,hh=r.height/2-6,s=Math.min(Math.abs(ux)>1e-6?hw/Math.abs(ux):1e9,Math.abs(uy)>1e-6?hh/Math.abs(uy):1e9),
ex=cx+ux*s,ey=cy+uy*s,len=Math.max(0,Math.min(L,d-s-12)),nx=-uy,ny=ux,bx=ex-ux*14,by=ey-uy*14;if(len<8)return;
h+=`<polygon points="${bx+nx*HW},${by+ny*HW} ${bx-nx*HW},${by-ny*HW} ${ex+ux*len},${ey+uy*len}"/>`;});
svg.innerHTML=h;})();</script>""" % (TAIL_LEN, TAIL_W // 2)


def render(page, body):
    page.set_content(f"<html><head><style>{CSS}</style></head><body>{body}{TAILJS}</body></html>")
    page.wait_for_timeout(400)
    page.screenshot(path=str(out / "_l.png"), omit_background=True)
    return np.array(Image.open(out / "_l.png").convert("RGBA"))


def chrome_layer(page, shot):
    h = '<div class="band"></div>' + f'<div class="chip"><img src="{LOGO}">TAROT BY CHARU</div>'
    if shot.get("head"):
        px = f' style="font-size:{shot["head_px"]}px"' if shot.get("head_px") else ""
        h += f'<div class="head"{px}>' + "<br>".join(md(l) for l in shot["head"]) + "</div>"
    return render(page, h + '<svg id="tails"></svg>')


def bubble_layer(page, b):
    (bx, by), (tx, ty) = b["box"], b["tip"]
    h = (f'<svg id="tails" width="{W}" height="{H}" style="position:absolute;top:0;left:0;filter:drop-shadow(0 6px 10px rgba(0,0,0,.25))" fill="#FBF5E8"></svg>'
         f'<div class="say" data-tx="{tx}" data-ty="{ty}" style="left:{bx}px;top:{by}px;font-size:{b.get("px", 50)}px">{md(b["text"])}</div>')
    return render(page, h)


def fit(img):
    """Picture shown whole: fit to the frame, centred on the dark ground. Returns frame, scale, offset."""
    im = Image.open(img).convert("RGB"); sc = min(W / im.width, H / im.height)
    nw, nh = round(im.width * sc), round(im.height * sc); ox, oy = (W - nw) // 2, (H - nh) // 2
    bg = np.full((H, W, 3), (13, 10, 8), np.uint8)
    bg[oy:oy + nh, ox:ox + nw] = np.array(im.resize((nw, nh), Image.LANCZOS))
    return bg


def cut_mask(full, empty):
    d = cv2.GaussianBlur(np.abs(full.astype(int) - empty.astype(int)).max(2).astype(np.uint8), (5, 5), 0)
    m = (d > 28).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + int(np.argmax(st[1:, 4])); m = (lab == k).astype(np.uint8)
    ff = m.copy(); mm = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, mm, (0, 0), 1); m = m | (1 - ff)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32), (5, 5), 0), st[k, :4]


ease_out = lambda u: 1 - (1 - min(max(u, 0), 1)) ** 3
def ease_back(u, s=1.2):
    u = min(max(u, 0), 1) - 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def pop_scale(t):
    """0 -> 1.08 in 0.18 s -> 1.0 by 0.30 s."""
    if t <= 0: return 0.0
    if t < 0.18: return 0.55 + 0.53 * ease_out(t / 0.18)
    if t < 0.30: return 1.08 - 0.08 * ease_out((t - 0.18) / 0.12)
    return 1.0


def over(fr, layer, alpha=1.0):
    a = layer[:, :, 3:4].astype(np.float32) / 255 * alpha
    if a.max() == 0: return fr
    return (fr * (1 - a) + layer[:, :, :3] * a).astype(np.uint8)


def scaled(layer, s, cx, cy):
    M = np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]])
    return cv2.warpAffine(layer, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H * .55) / (H * .62)) ** 2)
VIG = np.clip(1 - 0.20 * np.clip(r - 0.55, 0, 1) / 0.45, 0.8, 1)
x0, y0, x1, y1 = MARK
# Darkening eases off towards the Flow mark, so no lighter box shows around it on pale pictures; the mark itself is untouched.
_dx = np.maximum(np.maximum(820 - xx, xx - 1040), 0); _dy = np.maximum(np.maximum(1640 - yy, yy - 1850), 0)
_k = np.clip(np.sqrt(_dx ** 2 + _dy ** 2) / 320, 0, 1); _k = _k * _k * (3 - 2 * _k); VIG = 1 - (1 - VIG) * _k
VIG = VIG[:, :, None]


def check_safe(layer, name):
    m = layer[:, :, 3] > 200; ys, xs = np.where(m)
    if not len(ys): return
    rail = m[SAFE["rail_y"]:, SAFE["rail_x"] + 1:].any()
    if ys.min() < SAFE["y0"] or ys.max() > SAFE["y1"] or xs.min() < SAFE["x0"] or xs.max() > SAFE["x1"] or rail:
        problems.append(f"{name}: outside safe area x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} rail={bool(rail)}")


frames_n = 0; ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                                     "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", str(out / "video.mp4")],
                                    stdin=subprocess.PIPE)
events = dict(cuts=[], pops=[], dips=[], thumps=[]); stills, entry_frames = [], []
T = 0.0


def emit(fr):
    global frames_n
    ff.stdin.write(np.ascontiguousarray(fr).tobytes()); frames_n += 1


with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H})
    for i, s in enumerate(spec["shots"]):
        full = fit(P(s["img"])); chrome = chrome_layer(pg, s); says = s.get("say", [])
        bubbles = [bubble_layer(pg, b) for b in says]
        allb = chrome.copy()
        for bl in bubbles: allb = np.maximum(allb, bl)
        check_safe(np.maximum(*bubbles) if len(bubbles) > 1 else (bubbles[0] if bubbles else chrome), f"shot {i + 1} bubbles")
        check_safe(chrome * (np.arange(H)[:, None, None] > 330), f"shot {i + 1} head")
        en = s.get("enter")
        if en:
            empty = fit(P(en["empty"])); m, (bx, by, bw, bh) = cut_mask(full, empty)
            if en["from"] == "rise":
                rows = np.where(m > 0.5); colmax = np.full(W, -1); np.maximum.at(colmax, rows[1], rows[0])
            events["dips"].append(T + en["at"])
            if en["from"] == "rise": events["thumps"].append(T + en["at"] + en["dur"] * 0.8)
        for b in says: events["pops"].append(T + b["at"])
        n = int(round(s["dur"] * FPS))
        for f in range(n):
            t = f / FPS
            if en:
                u = (t - en["at"]) / en["dur"]
                if en["from"] in ("right", "left"):
                    dist = (W - bx + 30) if en["from"] == "right" else -(bx + bw + 30)
                    dx = dist * (1 - ease_out(u)) if u < 1 else 0
                    Mt = np.float32([[1, 0, dx], [0, 1, 0]])
                    sp = cv2.warpAffine(full, Mt, (W, H)); mk = cv2.warpAffine(m, Mt, (W, H))[:, :, None]
                    fr = (empty * (1 - mk) + sp * mk).astype(np.uint8) if u < 1 else full.copy()
                    if u <= 0: fr = empty.copy()
                else:  # rise from inside a box: hidden below its rim (the mask's lowest row in each column)
                    dy = bh * 0.95 * (1 - ease_back(u, 0.9)) if u < 1 else 0
                    Mt = np.float32([[1, 0, 0], [0, 1, dy]])
                    sp = cv2.warpAffine(full, Mt, (W, H)); mk = cv2.warpAffine(m, Mt, (W, H))
                    mk = mk * (yy <= colmax[None, :].astype(np.float32)); mk = mk[:, :, None]
                    fr = (empty * (1 - mk) + sp * mk).astype(np.uint8) if u < 1 else full.copy()
                    if u <= 0: fr = empty.copy()
            else:
                fr = full.copy()
            fr = (fr * VIG).astype(np.uint8)
            fr = over(fr, chrome)
            for b, bl in zip(says, bubbles):
                sc = pop_scale(t - b["at"])
                if sc > 0:
                    fr = over(fr, bl if sc == 1 else scaled(bl, sc, *b["tip"]), min(1, (t - b["at"]) / 0.08))
            g = 1.0
            if not (i == 0 or s.get("cut_in")) and t < FADE: g = t / FADE
            if t > s["dur"] - FADE: g = min(g, (s["dur"] - t) / FADE)
            if en and abs(t - (en["at"] + en["dur"] * 0.5)) < 0.5 / FPS: entry_frames.append(fr.copy())
            if en and abs(t - (en["at"] + en["dur"] * 0.25)) < 0.5 / FPS: entry_frames.append(fr.copy())
            if f == n - int(FADE * FPS) - 2:
                stills.append(fr.copy())
                ref = (full * VIG).astype(np.uint8)
                if not np.array_equal(fr[y0:y1, x0:x1], over(ref, allb)[y0:y1, x0:x1]) or not np.array_equal(full[y0:y1, x0:x1], ref[y0:y1, x0:x1]):
                    problems.append(f"shot {i + 1}: Flow mark area changed")
            emit((fr * g).astype(np.uint8) if g < 1 else fr)
        T += n / FPS; events["cuts"].append(T)

    e = spec["end"]
    eb, el, ep = [np.array(Image.open(P(e[k])).convert("RGB").resize((W, H))) for k in ("base", "lean", "pop")]
    if e.get("lean_from", "left") == "left":
        m, (bx, by, bw, bh) = cut_mask(el, eb)
    bub = np.zeros((H, W, 4), np.uint8); d = np.abs(ep.astype(int) - el.astype(int)).max(2) > 12
    d = cv2.dilate(d.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    bub[d, :3] = ep[d]; bub[d, 3] = 255
    strong = np.zeros_like(bub); strong[..., 3] = (np.abs(ep.astype(int) - el.astype(int)).max(2) > 60) * 255  # the bubble, not its soft shadow
    check_safe(strong, "end share bubble")
    events["dips"].append(T + e["lean_at"]); events["pops"].append(T + e["pop_at"])
    n = int(round(e["dur"] * FPS))
    for f in range(n):
        t = f / FPS; u = (t - e["lean_at"]) / 0.6
        if e.get("lean_from", "left") == "left":
            if u <= 0: fr = eb.copy()
            elif u >= 1: fr = el.copy()
            else:
                dx = -(bx + bw + 30) * (1 - ease_out(u)); Mt = np.float32([[1, 0, dx], [0, 1, 0]])
                sp = cv2.warpAffine(el, Mt, (W, H)); mk = cv2.warpAffine(m, Mt, (W, H))[:, :, None]
                fr = (eb * (1 - mk) + sp * mk).astype(np.uint8)
        else:  # swap: same person turns to the viewer (short dissolve)
            a = min(max((t - e["lean_at"]) / 0.25, 0), 1); fr = (eb * (1 - a) + el * a).astype(np.uint8)
        sc = pop_scale(t - e["pop_at"])
        if sc > 0: fr = over(fr, bub if sc == 1 else scaled(bub, sc, *e["tip"]), min(1, (t - e["pop_at"]) / 0.08))
        if abs(u - 0.5) <= 0.5 / FPS / 0.6: entry_frames.append(fr.copy())
        g = min(1, t / FADE)
        emit((fr * g).astype(np.uint8) if g < 1 else fr)
    stills.append(fr.copy()); T += n / FPS
    br.close()
ff.stdin.close(); ff.wait()

# ---- sound: music bed (bells on cuts), room tone, music dips before entries, soft pops, a thump when a pet lands ----
cuts = [round(c, 2) for c in events["cuts"]]
subprocess.run([sys.executable, "-I", str(kit / "music.py"), f"{T:.2f}", ",".join(map(str, cuts)), str(out / "m.wav"), str(spec.get("music_seed", "9"))], check=True)
sr, mus = wavfile.read(out / "m.wav"); mus = mus.astype(np.float64) / 32767; N = len(mus); t = np.arange(N) / sr
g = np.ones(N)
for x in events["dips"]:
    g = np.minimum(g, np.clip(np.where(t < x, 1 - (t - (x - 0.35)) / 0.35 * 0.45, 0.55 + (t - x - 0.6) / 0.5 * 0.45), 0.55, 1))
mus *= g[:, None]
rng = np.random.default_rng(5)
tone = np.cumsum(rng.normal(0, 1, N)); tone -= np.convolve(tone, np.ones(4000) / 4000, "same"); tone /= np.abs(tone).max() + 1e-9
mus += 0.018 * tone[:, None]
L = int(0.12 * sr); tt = np.arange(L) / sr
pop = np.sin(2 * np.pi * (520 * tt - 900 * tt ** 2)) * np.exp(-tt / 0.03) * np.minimum(1, tt / 0.003) * 0.22
L2 = int(0.35 * sr); t2 = np.arange(L2) / sr
thump = (np.sin(2 * np.pi * (90 * t2 - 60 * t2 ** 2)) * np.exp(-t2 / 0.07) + 0.3 * np.convolve(rng.normal(0, 1, L2), np.ones(30) / 30, "same") * np.exp(-t2 / 0.02)) * 0.28
for xs, snd in ((events["pops"], pop), (events["thumps"], thump)):
    for x in xs:
        i = int(x * sr); e2 = min(len(snd), N - i)
        if e2 > 0: mus[i:i + e2] += snd[:e2, None]
mus *= 0.89 / max(0.89, np.abs(mus).max())
wavfile.write(out / "m.wav", sr, (mus * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out / "video.mp4"), "-i", str(out / "m.wav"), "-filter_complex",
                f"[1:a]afade=t=out:st={T - 1.2}:d=1.2,loudnorm=I=-14:TP=-1.5[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", "-shortest", str(out / "reel.mp4")], check=True)
if T > 20: problems.append(f"reel is {T:.1f} s, over 20 s")

Image.fromarray(stills[0]).save(out / "cover.jpg", quality=90)
def sheet(ims, name, safe=False):
    th = []
    for im in ims:
        im = Image.fromarray(im)
        if safe:
            d = ImageDraw.Draw(im, "RGBA")
            for rr in ([0, 0, W, SAFE["y0"]], [0, SAFE["y1"], W, H], [0, SAFE["y0"], SAFE["x0"], SAFE["y1"]], [SAFE["x1"], SAFE["y0"], W, SAFE["y1"]],
                       [SAFE["rail_x"], SAFE["rail_y"], SAFE["x1"], SAFE["y1"]]):
                d.rectangle(rr, fill=(255, 0, 0, 90))
        th.append(im.resize((360, 640)))
    sh = Image.new("RGB", (370 * len(th) - 10, 640), (40, 40, 40))
    for k, im in enumerate(th): sh.paste(im, (k * 370, 0))
    sh.save(out / name, quality=88)
sheet(stills, "contact.jpg"); sheet(stills, "safezone.jpg", True); sheet(entry_frames, "frames.jpg")
for p in [out / "video.mp4", out / "m.wav", out / "_l.png"]: p.unlink(missing_ok=True)
rep = {"total": round(T, 2), "frames": frames_n, "events": {k: [round(x, 2) for x in v] for k, v in events.items()}, "problems": problems}
(out / "report.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep))
sys.exit(1 if problems else 0)
