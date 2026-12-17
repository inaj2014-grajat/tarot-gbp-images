#!/usr/bin/env python3
"""Talking-reel assembler (parking-reel style) for Tarot by Charu.
Usage: python3 ig-kit/talkreel.py shots.json OUTDIR
Make the end card first: python3 ig-kit/endcard.py ig-kit photo.jpg end.png "Who is right for you?"
shots.json: {"end": "<end card png 1080x1920>", "end_dur": 4.5,
  "music_seed": "9", "music_db": -24,      (-24 in both approved reels)
  "shots": [{"clip": "a.mp4", "in": 0.4, "dur": 2.5, "head": ["Line one", "**gold line**"],
             "name": "TARA", "say": "The engineer?", "sub_at": 0.3}, ...]}
  "scale": 0.82 on a shot shrinks the clip over a blurred copy, to keep the subtitle off a face.
Clip and end card paths are read from the folder of shots.json. "kit" is optional: this folder is the default.
Overlays: logo chip + headline at top (y 300-470), name + subtitle pill at y ~1080-1230.
Everything stays inside the Reels safe area (y 270-1250, x 65-1015, left of x 850 below y 1150).
"""
import base64, json, sys, pathlib, subprocess, html
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

spec = json.load(open(sys.argv[1])); base = pathlib.Path(sys.argv[1]).resolve().parent
out = pathlib.Path(sys.argv[2]).resolve(); out.mkdir(parents=True, exist_ok=True)
kit = pathlib.Path(spec.get("kit") or pathlib.Path(__file__).parent).resolve()
# set_content() pages cannot load file:// images, so the logo is embedded.
LOGO = "data:image/png;base64," + base64.b64encode((kit / "assets/logo.png").read_bytes()).decode()
W, H, FPS = 1080, 1920, 24
SAFE = dict(x0=65, x1=1015, y0=270, y1=1250, rail_y=1150, rail_x=850)

def md(s):
    s = html.escape(s); parts = s.split("**")
    return "".join(f'<span class="g">{p}</span>' if i % 2 else p for i, p in enumerate(parts))

CSS = f"""
@font-face{{font-family:Inter;src:url({(kit/'fonts/Inter-SemiBold.otf').as_uri()})}}
@font-face{{font-family:Cinzel;font-weight:600;src:url({(kit/'fonts/cinzel-latin-600-normal.woff2').as_uri()})}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}
.band{{position:absolute;left:0;right:0;top:0;height:760px;background:linear-gradient(to bottom,rgba(13,10,8,.78) 0%,rgba(13,10,8,.55) 45%,rgba(13,10,8,0) 100%)}}
.chip{{position:absolute;top:296px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:12px;
  background:rgba(13,10,8,.72);border:1px solid rgba(212,175,90,.6);border-radius:40px;padding:8px 22px 8px 10px;
  font-family:Cinzel;font-weight:600;font-size:22px;letter-spacing:.28em;color:#D4AF5A;white-space:nowrap}}
.chip img{{width:40px;height:40px;border-radius:50%}}
.head{{position:absolute;top:372px;left:80px;right:80px;text-align:center;font-family:Inter;font-size:62px;line-height:1.18;color:#F6F0E6;
  text-shadow:0 2px 14px rgba(0,0,0,.7)}}
.g{{color:#E9C46A}}
.sub{{position:absolute;left:50%;transform:translateX(-50%);top:548px;width:max-content;max-width:950px;text-align:center;
  background:rgba(13,10,8,.80);border-radius:22px;padding:12px 34px 18px}}
.nm{{font-family:Inter;font-size:22px;letter-spacing:.2em;color:#D4AF5A}}
.tx{{font-family:Inter;font-size:46px;line-height:1.2;color:#FFFFFF;text-wrap:balance}}
"""

def overlay(page, shot, path, with_sub):
    h = '<div class="band"></div>'
    h += f'<div class="chip"><img src="{LOGO}">TAROT BY CHARU</div>'
    if shot.get("head"):
        h += '<div class="head">' + "<br>".join(md(l) for l in shot["head"]) + "</div>"
    if with_sub and shot.get("say"):
        h += f'<div class="sub"><div class="nm">{html.escape(shot["name"])}</div><div class="tx">{md(shot["say"])}</div></div>'
    page.set_content(f"<html><head><style>{CSS}</style></head><body>{h}</body></html>")
    page.wait_for_timeout(400)
    page.screenshot(path=str(path), omit_background=True)

def check_safe(png, problems, name):
    a = np.array(Image.open(png))[:, :, 3]
    # ignore the soft band (alpha < 200); text and pills are near-opaque
    m = a > 200
    ys, xs = np.where(m)
    if not len(ys): return
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    rail = m[SAFE["rail_y"]:, SAFE["rail_x"] + 1:].any()
    if y0 < SAFE["y0"] or y1 > SAFE["y1"] or x0 < SAFE["x0"] or x1 > SAFE["x1"] or rail:
        problems.append(f"{name}: outside safe area x{x0}-{x1} y{y0}-{y1} rail={rail}")

def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-1500:])

problems, segs = [], []
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
    for i, s in enumerate(spec["shots"]):
        o0, o1 = out / f"ov{i}_a.png", out / f"ov{i}_b.png"
        overlay(pg, s, o0, False); overlay(pg, s, o1, True)
        check_safe(o1, problems, f"shot {i}")
        sub_at = s.get("sub_at", 0.15)
        seg = out / f"seg{i}.mp4"
        sc = s.get("scale")
        if sc:
            fw, fh = int(W*sc)//2*2, int(H*sc)//2*2
            vpre = (f"[0:v]split[bgs][fgs];[bgs]scale={W}:{H},boxblur=30:3,eq=brightness=-0.12[bgb];"
                    f"[fgs]scale={fw}:{fh}:flags=lanczos[fgv];[bgb][fgv]overlay=(W-w)/2:H-h,setsar=1,fps={FPS}[v];")
        else:
            vpre = f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS}[v];"
        fc = (vpre +
              f"[v][1:v]overlay=0:0:enable='lt(t,{sub_at})'[v1];[v1][2:v]overlay=0:0:enable='gte(t,{sub_at})',format=yuv420p[vo];"
              f"[0:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.05,afade=t=out:st={s['dur']-0.08}:d=0.08[ao]")
        sh(["ffmpeg", "-y", "-v", "error", "-ss", str(s["in"]), "-t", str(s["dur"]), "-i", str(base / s["clip"]), "-loop", "1", "-i", str(o0), "-loop", "1", "-i", str(o1),
            "-filter_complex", fc, "-map", "[vo]", "-map", "[ao]", "-t", str(s["dur"]), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", str(seg)])
        segs.append(seg)
    b.close()
    # end card segment (silent; music carries it)
    ed = spec["end_dur"]; seg = out / "seg_end.mp4"
    sh(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-t", str(ed), "-i", str(base / spec["end"]), "-f", "lavfi", "-t", str(ed), "-i", "anullsrc=r=48000:cl=stereo",
        "-filter_complex", f"[0:v]scale={W}:{H},zoompan=z='min(1+0.02*on/{int(ed*FPS)},1.02)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},fade=t=in:d=0.3,format=yuv420p[v]",
        "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", str(seg)])
    segs.append(seg)

lst = out / "list.txt"; lst.write_text("".join(f"file '{p}'\n" for p in segs))
sh(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out / "dialog.mp4")])
total = sum(s["dur"] for s in spec["shots"]) + spec["end_dur"]
cuts = []; t = 0
for s in spec["shots"]: t += s["dur"]; cuts.append(round(t, 2))
sh([sys.executable, "-I", str(kit / "music.py"), f"{total:.2f}", ",".join(map(str, cuts)), str(out / "m.wav"), spec.get("music_seed", "9")])
mdb = spec.get("music_db", -20); dl = sum(s["dur"] for s in spec["shots"])
# music low under dialogue, up on the end card
sh(["ffmpeg", "-y", "-v", "error", "-i", str(out / "dialog.mp4"), "-i", str(out / "m.wav"), "-filter_complex",
    f"[1:a]volume='if(lt(t,{dl}),{10**(mdb/20):.3f},{10**((mdb+12)/20):.3f})':eval=frame,afade=t=out:st={total-1.2}:d=1.2[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out / "reel.mp4")])
print(json.dumps({"total": round(total, 2), "cuts": cuts, "problems": problems}))
