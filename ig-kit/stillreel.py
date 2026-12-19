#!/usr/bin/env python3
"""Still reel (bubble-text reel) for Tarot by Charu: the 0-credit fallback when Flow video credits run out.
Same idea as ApartmentIQ's still reels (their CONTENT_RULES section 9, 13 Dec 2026): Flow cast pictures (stills cost
0 credits), shown whole, no zoom or pan (Flow's mark is never cropped), with the top caption, timed speech bubbles,
music bed and the Ask Charu end card. Rajat, 14 Dec 2026: "go with bubble text reels instead until the credits are reset".

Usage: python3 -I stillreel.py shots.json OUTDIR
shots.json: {"end": "end.png" (1080x1920), "end_dur": 4.5, "music_seed": "21",
  "shots": [{"img": "a.jpg", "dur": 3.2, "head": ["Line one", "**gold line**"],
             "say": [{"text": "Hi.", "at": 0.4, "box": [x, y], "tip": [x, y], "px": 50}]}]}
  Optional "end_pop": {"img": "end2.png", "at": 1.8} swaps the end card for a second picture at that second (a bubble popping in).
  A "\n" in a bubble text forces a line break (use it to avoid a lone word on the last line).
Optional per shot, for drama (Rajat, 17 Dec 2026, "Needs more drama"): "cut_in"/"cut_out": true = hard cut instead of a
fade; "hit": true = a drum hit on the shot's first frame, with the music ducked under it and no bell on that cut.
"head_px": size of the top text (default 60). "dark_band": true = a darker band behind the top text, for a picture that is bright there.
box/tip are pixels of the 1080x1920 frame. A bubble shows from `at` seconds after the cut to the end of the shot.
Writes reel.mp4, cover.jpg (shot 1 with all its bubbles), contact.jpg, safezone.jpg; prints JSON with problems.
Exit 1 if any text leaves the Reels safe area (y 270-1250, x 65-1015, nothing right of x 850 below y 1150) or the reel
runs past 20 s.
"""
import base64, json, sys, pathlib, subprocess, html
import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

spec = json.load(open(sys.argv[1])); base = pathlib.Path(sys.argv[1]).resolve().parent
out = pathlib.Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True)
kit = pathlib.Path(__file__).resolve().parent
W, H, FPS, FADE = 1080, 1920, 24, 0.25
SAFE = dict(x0=65, x1=1015, y0=270, y1=1250, rail_y=1150, rail_x=850)
TAIL_LEN, TAIL_W = 80, 36


# set_content() pages cannot load file:// images, so the logo is embedded.
LOGO = "data:image/png;base64," + base64.b64encode((kit / "assets/logo.png").read_bytes()).decode()


def P(p):
    p = pathlib.Path(p)
    return p if p.is_absolute() else base / p


def md(s):
    parts = html.escape(s).split("**")
    return "".join(f'<span class="g">{p}</span>' if i % 2 else p for i, p in enumerate(parts)).replace("\n", "<br>")


CSS = f"""
@font-face{{font-family:Inter;src:url({(kit/'fonts/Inter-SemiBold.otf').as_uri()})}}
@font-face{{font-family:Cinzel;font-weight:600;src:url({(kit/'fonts/cinzel-latin-600-normal.woff2').as_uri()})}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}
.band{{position:absolute;left:0;right:0;top:0;height:720px;background:linear-gradient(to bottom,rgba(13,10,8,.76) 0%,rgba(13,10,8,.52) 50%,rgba(13,10,8,0) 100%)}}
.dark{{background:linear-gradient(to bottom,rgba(13,10,8,.76) 0%,rgba(13,10,8,.74) 72%,rgba(13,10,8,0) 100%)}}
.chip{{position:absolute;top:296px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:12px;
  background:rgba(13,10,8,.72);border:1px solid rgba(212,175,90,.6);border-radius:40px;padding:8px 22px 8px 10px;
  font-family:Cinzel;font-weight:600;font-size:22px;letter-spacing:.28em;color:#D4AF5A;white-space:nowrap}}
.chip img{{width:40px;height:40px;border-radius:50%}}
.head{{position:absolute;top:372px;left:80px;right:80px;text-align:center;font-family:Inter;font-size:60px;line-height:1.18;color:#F6F0E6;
  text-shadow:0 2px 14px rgba(0,0,0,.7)}}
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


def overlay(page, shot, nsay, path):
    h = '<div class="band%s"></div>' % (" dark" if shot.get("dark_band") else "")
    h += f'<div class="chip"><img src="{LOGO}">TAROT BY CHARU</div>'
    if shot.get("head"):
        px = f' style="font-size:{shot["head_px"]}px"' if shot.get("head_px") else ""
        h += f'<div class="head"{px}>' + "<br>".join(md(l) for l in shot["head"]) + "</div>"
    h += f'<svg id="tails" width="{W}" height="{H}" style="position:absolute;top:0;left:0;filter:drop-shadow(0 6px 10px rgba(0,0,0,.25))" fill="#FBF5E8"></svg>'
    for b in shot.get("say", [])[:nsay]:
        (bx, by), (tx, ty) = b["box"], b["tip"]
        h += (f'<div class="say" data-tx="{tx}" data-ty="{ty}" style="left:{bx}px;top:{by}px;font-size:{b.get("px", 50)}px">'
              f'{md(b["text"])}</div>')
    page.set_content(f"<html><head><style>{CSS}</style></head><body>{h}{TAILJS}</body></html>")
    page.wait_for_timeout(500)
    page.screenshot(path=str(path), omit_background=True)


def check_safe(png, problems, name):
    m = np.array(Image.open(png))[:, :, 3] > 200
    ys, xs = np.where(m)
    if not len(ys):
        return
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    rail = m[SAFE["rail_y"]:, SAFE["rail_x"] + 1:].any()
    if y0 < SAFE["y0"] or y1 > SAFE["y1"] or x0 < SAFE["x0"] or x1 > SAFE["x1"] or rail:
        problems.append(f"{name}: outside safe area x{x0}-{x1} y{y0}-{y1} rail={bool(rail)}")


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-1500:])


def base_frame(img):
    """Picture shown whole: fit to the frame height (or width), centred on a dark ground. No crop."""
    im = Image.open(img).convert("RGB")
    sc = min(W / im.width, H / im.height)
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    bg = Image.new("RGB", (W, H), (13, 10, 8)); bg.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    return bg


def fades(s):
    f = "" if s.get("cut_in") else f"fade=t=in:d={FADE},"
    return f + ("" if s.get("cut_out") else f"fade=t=out:st={s['dur'] - FADE}:d={FADE},")


def add_hits(wav, hits):
    """Mix synthesized drum hits (no samples) into the music bed, ducking the bed around them."""
    from scipy.io import wavfile
    sr, m = wavfile.read(wav); m = m.astype(np.float64) / 32767; n = len(m)
    rng = np.random.default_rng(3); L = int(sr * 1.6); tt = np.arange(L) / sr
    boom = np.sin(2 * np.pi * (48 * tt + 70 * 0.05 * (1 - np.exp(-tt / 0.05)))) * np.exp(-tt / 0.38)
    skin = np.sin(2 * np.pi * 150 * tt) * np.exp(-tt / 0.10)
    slap = np.convolve(rng.normal(0, 1, L), np.ones(12) / 12, "same") * np.exp(-tt / 0.045)
    stab = sum(np.sin(2 * np.pi * f * k * tt) / k for f in (146.83, 174.61, 220.0) for k in range(1, 7)) * np.exp(-tt / 0.30) / 6
    h = (boom + 0.5 * skin + 0.9 * slap + 0.45 * stab) * np.minimum(1, tt / 0.002); h *= 0.8 / np.abs(h).max()
    g = np.ones(n); t = np.arange(n) / sr
    for x in hits:
        g = np.minimum(g, np.clip(np.where(t < x, (x - t) / 0.15, 0.3 + (t - x - 0.7) / 1.2), 0.3, 1))
    m *= g[:, None]
    for x in hits:
        i = int(x * sr); e = min(L, n - i); m[i:i + e] += h[:e, None]
    m *= 0.89 / max(0.89, np.abs(m).max())
    wavfile.write(wav, sr, (m * 32767).astype(np.int16))


problems, segs, stills = [], [], []
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
    for i, s in enumerate(spec["shots"]):
        bf = out / f"base{i}.png"; base_frame(P(s["img"])).save(bf)
        says = s.get("say", [])
        ovs = []
        for k in range(len(says) + 1):
            o = out / f"ov{i}_{k}.png"; overlay(pg, s, k, o); ovs.append(o)
        check_safe(ovs[-1], problems, f"shot {i + 1}")
        full = Image.open(bf).convert("RGBA"); full.alpha_composite(Image.open(ovs[-1]).convert("RGBA"))
        stills.append(full.convert("RGB"))
        times = [0.0] + [float(x["at"]) for x in says] + [s["dur"]]
        inputs = ["-loop", "1", "-framerate", str(FPS), "-t", str(s["dur"]), "-i", str(bf)]
        fc, last = "", "0:v"
        for k, o in enumerate(ovs):
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(s["dur"]), "-i", str(o)]
            fc += f"[{last}][{k + 1}:v]overlay=0:0:enable='between(t,{times[k]},{times[k + 1] - 0.001})'[v{k}];"
            last = f"v{k}"
        fc += f"[{last}]{fades(s)}format=yuv420p[vo]"
        seg = out / f"seg{i}.mp4"
        sh(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc, "-map", "[vo]", "-t", str(s["dur"]), "-r", str(FPS),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", str(seg)])
        segs.append(seg)
    b.close()

ed = spec["end_dur"]; seg = out / "seg_end.mp4"
check_safe_end = []  # the end card is a full picture; its text block is checked by eye on safezone.jpg
pop = spec.get("end_pop")
last_end = P(pop["img"]) if pop else P(spec["end"])
inputs = ["-loop", "1", "-framerate", str(FPS), "-t", str(ed), "-i", str(P(spec["end"]))]
fc = f"[0:v]scale={W}:{H}[e]"
if pop:
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(ed), "-i", str(last_end)]
    fc = f"[0:v]scale={W}:{H}[a];[1:v]scale={W}:{H}[b];[a][b]overlay=0:0:enable='gte(t,{pop['at']})'[e]"
sh(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc + f";[e]fade=t=in:d={FADE},format=yuv420p[vo]", "-map", "[vo]",
    "-t", str(ed), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", str(seg)])
segs.append(seg); stills.append(Image.open(last_end).convert("RGB").resize((W, H)))

lst = out / "list.txt"; lst.write_text("".join(f"file '{p}'\n" for p in segs))
sh(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out / "video.mp4")])
total = sum(s["dur"] for s in spec["shots"]) + ed
cuts, hits, t = [], [], 0.0
for s in spec["shots"]:
    if s.get("hit"):
        hits.append(round(t, 2))
    for x in s.get("say", []):
        cuts.append(round(t + float(x["at"]), 2))
    t += s["dur"]; cuts.append(round(t, 2))
if pop:
    cuts.append(round(t + float(pop["at"]), 2))
cuts = [c for c in cuts if c not in hits]
sh([sys.executable, "-I", str(kit / "music.py"), f"{total:.2f}", ",".join(map(str, cuts)), str(out / "m.wav"), str(spec.get("music_seed", "9"))])
if hits:
    add_hits(out / "m.wav", hits)
sh(["ffmpeg", "-y", "-v", "error", "-i", str(out / "video.mp4"), "-i", str(out / "m.wav"), "-filter_complex",
    f"[1:a]afade=t=out:st={total - 1.2}:d=1.2,alimiter=limit=0.89[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out / "reel.mp4")])
if total > 20:
    problems.append(f"reel is {total:.1f} s, over 20 s")

stills[0].save(out / "cover.jpg", quality=90)
th = [im.resize((360, 640)) for im in stills]
sheet = Image.new("RGB", (360 * len(th) + 10 * (len(th) - 1), 640), (40, 40, 40))
for k, im in enumerate(th):
    sheet.paste(im, (k * 370, 0))
sheet.save(out / "contact.jpg", quality=88)
sz = []
for im in stills:
    im = im.copy(); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 0, W, SAFE["y0"]], fill=(255, 0, 0, 90)); d.rectangle([0, SAFE["y1"], W, H], fill=(255, 0, 0, 90))
    d.rectangle([0, SAFE["y0"], SAFE["x0"], SAFE["y1"]], fill=(255, 0, 0, 90)); d.rectangle([SAFE["x1"], SAFE["y0"], W, SAFE["y1"]], fill=(255, 0, 0, 90))
    d.rectangle([SAFE["rail_x"], SAFE["rail_y"], SAFE["x1"], SAFE["y1"]], fill=(255, 0, 0, 90))
    sz.append(im.resize((360, 640)))
sheet = Image.new("RGB", (360 * len(sz) + 10 * (len(sz) - 1), 640), (40, 40, 40))
for k, im in enumerate(sz):
    sheet.paste(im, (k * 370, 0))
sheet.save(out / "safezone.jpg", quality=88)
for p in out.glob("ov*_*.png"): p.unlink()
for p in list(out.glob("base*.png")) + list(out.glob("seg*.mp4")) + [out / "video.mp4", out / "m.wav", lst]:
    p.unlink(missing_ok=True)
print(json.dumps({"total": round(total, 2), "cuts": cuts, "hits": hits, "problems": problems}))
sys.exit(1 if problems else 0)
