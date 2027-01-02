#!/usr/bin/env python3
"""Build a HyperFrames project (animated text) from a directreel shots.json, then render it.

Rajat approved this text style on 21 Dec 2026 ("Yes. And yes for all others scheduled") after the 25 Dec test:
headings land word by word (first line on frame 1), bubbles pop from the tail then show their words in reading rhythm,
the end card builds itself (question word by word, "Ask Charu." letter by letter, button rises and pulses once),
then the share cutout. Pictures, cutouts, edge darkening and sound are prepared here in Python, as in directreel.py.

Usage: python3 -I hfreel.py shots.json SOUND.mp4|wav PROJECTDIR OUT.mp4
  SOUND: the directreel render (its audio track is reused, so timing and loudness match).
  shots.json "fonts": "cormorant" (default: Cormorant Garamond Bold headings, Lato Bold small text) or "inter" (older reels).
Needs Node 22+, `npm i hyperframes@0.10.58 gsap@3.15.0` in PROJECTDIR's parent (or globally) and FFmpeg.
"""
import json, pathlib, shutil, subprocess, sys, html as H
import numpy as np, cv2
from PIL import Image, ImageFont

spec = json.load(open(sys.argv[1])); base = pathlib.Path(sys.argv[1]).resolve().parent
sound = pathlib.Path(sys.argv[2]).resolve(); proj = pathlib.Path(sys.argv[3]).resolve(); outmp4 = pathlib.Path(sys.argv[4]).resolve()
kit = pathlib.Path(__file__).resolve().parent
W, HH = 1080, 1920
P = lambda p: p if pathlib.Path(p).is_absolute() else base / p
A = proj / "assets"; A.mkdir(parents=True, exist_ok=True)
FSET = spec.get("fonts", "cormorant")
if FSET not in ("cormorant", "inter"): sys.exit(f'unknown "fonts": {FSET}; use "cormorant" or "inter"')
NEWF = ["fonts/CormorantGaramond-Bold.ttf", "fonts/Lato-Bold.ttf", "fonts/tiro-devanagari-hindi-devanagari-400-normal.woff2"] if FSET == "cormorant" else []
for f in ["fonts/Inter-SemiBold.otf", "fonts/cinzel-latin-600-normal.woff2", "assets/logo.png", "fonts/inter-latin-900-normal.woff2"] + NEWF:
    shutil.copy(kit / f, A)
gs = next((p for p in [proj.parent / "node_modules/gsap/dist/gsap.min.js", proj / "node_modules/gsap/dist/gsap.min.js"] if p.exists()), None)
if not gs: sys.exit("gsap not found: npm i gsap@3.15.0 next to the project")
shutil.copy(gs, A)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(sound), "-vn", "-c:a", "pcm_s16le", str(A / "audio.wav")], check=True)

yy, xx = np.mgrid[0:HH, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * .62)) ** 2 + ((yy - HH * .55) / (HH * .62)) ** 2)
VIG = np.clip(1 - 0.20 * np.clip(r - 0.55, 0, 1) / 0.45, 0.8, 1); # Darkening eases off towards the Flow mark, so no lighter box shows around it on pale pictures; the mark itself is untouched.
_dx = np.maximum(np.maximum(820 - xx, xx - 1040), 0); _dy = np.maximum(np.maximum(1640 - yy, yy - 1850), 0)
_k = np.clip(np.sqrt(_dx ** 2 + _dy ** 2) / 320, 0, 1); _k = _k * _k * (3 - 2 * _k); VIG = 1 - (1 - VIG) * _k
VIG = VIG[:, :, None]


def fit(p):
    im = Image.open(p).convert("RGB"); sc = min(W / im.width, HH / im.height)
    nw, nh = round(im.width * sc), round(im.height * sc); ox, oy = (W - nw) // 2, (HH - nh) // 2
    bg = np.full((HH, W, 3), (13, 10, 8), np.uint8); bg[oy:oy + nh, ox:ox + nw] = np.array(im.resize((nw, nh), Image.LANCZOS))
    return bg


def mask(full, empty):
    d = cv2.GaussianBlur(np.abs(full.astype(int) - empty.astype(int)).max(2).astype(np.uint8), (5, 5), 0)
    m = (d > 28).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + int(np.argmax(st[1:, 4])); m = (lab == k).astype(np.uint8)
    ff = m.copy(); mm = np.zeros((HH + 2, W + 2), np.uint8); cv2.floodFill(ff, mm, (0, 0), 1); m = m | (1 - ff)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32), (5, 5), 0), st[k, :4]


save = lambda a, n: Image.fromarray(a).save(A / n, quality=95)
esc = lambda s: H.escape(s).replace("\n", "<br>")


def md(s):
    parts = esc(s).split("**")
    return "".join(f'<span class="g">{p}</span>' if i % 2 else p for i, p in enumerate(parts))


def headpx(s):
    """Heading size. Cormorant is small for its size, so head_px grows by 28%, less if a line would pass the 920 px text width."""
    px = s.get("head_px", 60)
    if FSET != "cormorant": return px
    f = ImageFont.truetype(str(kit / "fonts/CormorantGaramond-Bold.ttf"), 200)
    wide = max(f.getlength(x.replace("**", "")) for l in s["head"] for x in l.split("\n")) / 200
    return max(px, min(round(px * 1.28), int(910 / wide)))


body, js, T = [], [], 0.0
cuts = []
for i, s in enumerate(spec["shots"]):
    full = fit(P(s["img"])); en = s.get("enter"); sid = f"s{i + 1}"
    layers = []; lv = s.get("life")  # picture with breathing (lifelayer.py), replaces the still
    if lv: shutil.copy(P(lv), A / f"{sid}-life.mp4")
    # HyperFrames needs a timed <video> to be a direct child of the stage, with an id, so it goes before the shot's div.
    if lv: body.append(f'<video id="{sid}life" class="pic" src="assets/{sid}-life.mp4" muted playsinline data-start="{round(T, 3)}" data-duration="{s["dur"]}" data-track-index="0"></video>')
    pic = lambda still: "" if lv else f'<img class="pic" src="assets/{still}">'
    if en:
        empty = fit(P(en["empty"])); m, (bx, by, bw, bh) = mask(full, empty)
        save((empty * VIG).astype(np.uint8), f"{sid}-bg.jpg")
        Image.fromarray(np.dstack([(full * VIG).astype(np.uint8), (m * 255).astype(np.uint8)])).save(A / f"{sid}-who.png")
        layers.append(pic(f"{sid}-bg.jpg") + f'<img class="pic" id="{sid}who" src="assets/{sid}-who.png">')
        a0 = round(T + en["at"], 3)
        if en["from"] == "rise":
            # Box front stays in front of the rising pet: the empty picture below the pet's lowest row, per column.
            rows = np.where(m > 0.5); colmax = np.full(W, -1); np.maximum.at(colmax, rows[1], rows[0])
            occ = np.zeros((HH, W), np.uint8); rise = int(bh * 0.95)
            for x in range(bx, bx + bw):
                if colmax[x] >= 0: occ[colmax[x] + 1:min(HH, colmax[x] + rise + 40), x] = 255
            occ = cv2.GaussianBlur(occ, (3, 3), 0)
            Image.fromarray(np.dstack([(empty * VIG).astype(np.uint8), occ])).save(A / f"{sid}-front.png")
            layers.append(f'<img class="pic" src="assets/{sid}-front.png">')
            js.append(f"tl.fromTo('#{sid}who',{{y:{rise}}},{{y:0,duration:{en['dur']},ease:'back.out(0.9)'}},{a0});")
        else:
            dist = (W - bx + 30) if en["from"] == "right" else -(bx + bw + 30)
            js.append(f"tl.fromTo('#{sid}who',{{x:{dist}}},{{x:0,duration:{en['dur']},ease:'power3.out'}},{a0});")
            js.append(f"tl.to('#{sid}who',{{y:-4,duration:0.22,ease:'sine.out',yoyo:true,repeat:1}},{round(a0 + en['dur'], 3)});")
    else:
        save((full * VIG).astype(np.uint8), f"{sid}.jpg"); layers.append(pic(f"{sid}.jpg"))
    h = ""
    if s.get("head"):
        l1, *rest = s["head"]
        h = (f'<div class="head" style="font-size:{headpx(s)}px"><span class="ws" id="{sid}h1">{md(l1)}</span>'
             + "".join(f'<br><span class="ws" id="{sid}h{k + 2}">{md(x)}</span>' for k, x in enumerate(rest)) + "</div>")
        if i == 0:  # text on frame 1: first line already there, later lines land word by word
            for k in range(len(rest)): js.append(f"words('#{sid}h{k + 2}',{T + 0.15 + 0.4 * k},0.12);")
        else:
            js.append(f"words('#{sid}h1',{T},0.1);")
            for k in range(len(rest)): js.append(f"words('#{sid}h{k + 2}',{T + 0.6 + 0.4 * k},0.12);")
    bubs = ""
    for j, b in enumerate(s.get("say", [])):
        bid = f"{sid}b{j}"
        then = f'<div class="then"><span id="{bid}d">•&#8202;•&#8202;•</span><span id="{bid}t">{esc(b["then"]["text"])}</span></div>' if b.get("then") else ""
        if b.get("msg"):  # a text message on her phone, not speech: dark card, sender label, no tail
            bubs += (f'<div class="bw" id="{bid}" data-tx="{b["tip"][0]}" data-ty="{b["tip"][1]}"><div class="msg{" big" if b.get("big") else ""}{" serif" if b.get("serif") else ""}" style="left:{b["box"][0]}px;top:{b["box"][1]}px;width:{b.get("w", 800)}px">'
                     f'<div class="from">{esc(b["msg"])}</div><div class="mt" style="font-size:{b.get("px", 56)}px">{md(b["text"]) if b.get("big") else esc(b["text"])}{then}</div></div></div>')
            if b.get("then"):  # a second message lands on the same card after typing dots (13 Jan 2027, "The heart parathas")
                th = b["then"]; js.append(f"gsap.set('#{bid}t',{{opacity:0}});tl.fromTo('#{bid}d',{{opacity:0}},{{opacity:.75,duration:0.12,yoyo:true,repeat:{max(1, int((th['at'] - th['dots']) / .24) | 1)},ease:'sine.inOut'}},{round(T + th['dots'], 3)});")
                js.append(f"tl.set('#{bid}d',{{opacity:0}},{round(T + th['at'], 3)});tl.fromTo('#{bid}t',{{opacity:0,y:22}},{{opacity:1,y:0,duration:0.2,ease:'power3.out'}},{round(T + th['at'], 3)});")
            if b.get("big") and b["at"] <= 0:  # headline card: readable on frame 1, lands with a small punch
                js.append(f"tl.fromTo('#{bid} .msg',{{xPercent:-50,yPercent:0,x:0,y:0,scale:1.07}},{{xPercent:-50,yPercent:0,x:0,y:0,scale:1,duration:0.2,ease:'power4.in'}},{T});"); continue
            if b["at"] <= 0:  # message already on screen on frame 1 (question hook, 29 Dec 2026); box y stays its top edge
                js.append(f"gsap.set('#{bid} .msg',{{xPercent:-50,yPercent:0,x:0,y:0}});"); continue
            js.append(f"tl.fromTo('#{bid} .msg',{{opacity:0,y:36,scale:0.94}},{{opacity:1,y:0,scale:1,duration:0.22,ease:'power3.out'}},{round(T + b['at'], 3)});")
            continue
        bubs += (f'<div class="bw" id="{bid}" data-tx="{b["tip"][0]}" data-ty="{b["tip"][1]}"><svg width="1080" height="1920" fill="#FBF5E8"></svg>'
                 f'<div class="say ws" style="left:{b["box"][0]}px;top:{b["box"][1]}px;font-size:{b.get("px", 50)}px">{esc(b["text"])}</div></div>')
        if b["at"] <= 0: continue  # already there on frame 1
        js.append(f"pop('#{bid}',{round(T + b['at'], 3)},{json.dumps([round(T + x, 3) for x in b['words']]) if b.get('words') else 'null'});")
    body.append(f'<div id="{sid}" class="clip" data-start="{round(T, 3)}" data-duration="{s["dur"]}" data-track-index="0">'
                + "".join(layers) + (('<div class="band hd"></div>' if s.get("head") else "") if spec.get("hard_cuts") else '<div class="band"></div>')+'<div class="chip"><img src="assets/logo.png">TAROT BY CHARU</div>' + h + bubs + "</div>")
    if spec.get("soft_cuts"): js.append(f"tl.to('#{sid} .bw, #{sid} .msg',{{opacity:0,duration:0.18,ease:'power1.in'}},{round(T + s['dur'] - 0.18, 3)});")  # words leave before the picture dissolves
    T += s["dur"]; cuts.append(round(T, 3))

e = spec["end"]; E0 = round(T, 3)
eb, el = [np.array(Image.open(P(e[k])).convert("RGB").resize((W, HH))) for k in ("base", "lean")]
q, share_lines, bt = e["question"], e["share"], e["bubble_top"]
endimg = f'<img class="ph" src="assets/end-photo.jpg">'
shutil.copy(P(e["photo"]), A / "end-photo.jpg")
if e.get("lean_from", "left") == "left":
    m, (bx, by, bw, bh) = mask(el, eb)
    if e.get("who_mask"):  # extra cutout (white = person) for dark hair on a dark wall, where comparing the two pictures leaves holes
        m = np.maximum(m, np.array(Image.open(P(e["who_mask"])).convert("L").resize((W, HH))) / 255)
        ys, xs = np.where(m > .5); bx, by, bw, bh = int(xs.min()), int(ys.min()), int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1
    Image.fromarray(np.dstack([el, (m * 255).astype(np.uint8)])).save(A / "end-who.png")
    lean = '<img class="pic" id="endwho" src="assets/end-who.png">'
    js.append(f"tl.fromTo('#endwho',{{x:{-(bx + bw + 30)}}},{{x:0,duration:0.6,ease:'power3.out'}},{E0 + e['lean_at']});")
    endlayers = endimg + '<div class="eg"></div>' + lean
else:  # swap: the same person turns to the viewer, short dissolve
    shutil.copy(P(e["photo_lean"]), A / "end-photo2.jpg")
    endlayers = endimg + '<img class="ph" id="endwho" src="assets/end-photo2.jpg"><div class="eg"></div>'
    js.append(f"tl.fromTo('#endwho',{{opacity:0}},{{opacity:1,duration:0.25,ease:'none'}},{E0 + e['lean_at']});")
if e.get("from"):  # last picture of the story dissolves into the end card
    shutil.copy(P(e["from"]), A / "end-from.png"); js.append(f"tl.to('#endfrom',{{opacity:0,duration:0.4,ease:'sine.inOut'}},{E0});")
    endfrom = '<img class="pic" id="endfrom" src="assets/end-from.png">'
else: endfrom = ""
tx, ty = e["tip"]
body.append(f'''<div id="end" class="clip" data-start="{E0}" data-duration="{e["dur"]}" data-track-index="0">{endlayers}
<div class="brand" id="ebrand"><img src="assets/logo.png">TAROT BY CHARU</div>
<div class="q ws" id="eq">{esc(q)}</div><div class="h" id="eh"></div>
<div class="s" id="es">So that you know. Just for yourself.</div><div class="cta" id="ecta">Call or WhatsApp 99108 40042</div>
<div id="eshare"><svg width="1080" height="1920" style="position:absolute;left:0;top:0"><polygon fill="#FBF5E8" points="{tx - 6},{ty - 62} {tx + 38},{ty - 62} {tx},{ty}"/></svg><div class="esay ws" style="top:{bt}px">{"<br>".join(esc(x) for x in share_lines)}</div></div>{endfrom}</div>''')
js += [f"tl.fromTo('#ebrand',{{opacity:0}},{{opacity:1,duration:0.3}},{E0});", f"words('#eq',{E0 + 0.1},0.07);",
       f"tl.fromTo('#eh .c',{{opacity:0,y:40,scale:0.85}},{{opacity:1,y:0,scale:1,duration:0.38,ease:'back.out(1.6)',stagger:0.045}},{E0 + 0.6});",
       f"tl.fromTo('#es',{{opacity:0}},{{opacity:1,duration:0.35}},{E0 + 1.2});",
       f"tl.fromTo('#ecta',{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4,ease:'power3.out'}},{E0 + 1.4});",
       f"tl.to('#ecta',{{scale:1.05,duration:0.25,ease:'sine.inOut',yoyo:true,repeat:1}},{E0 + 1.85});",
       f"pop('#eshare',{E0 + e['pop_at']});"]
TOT = round(T + e["dur"], 3)
for c in ([] if spec.get('hard_cuts') else cuts):
    js += [f"tl.to('#black',{{opacity:1,duration:0.25,ease:'none'}},{c - 0.25});", f"tl.to('#black',{{opacity:0,duration:0.25,ease:'none'}},{c});"]

CSS = (kit / "hfreel.css").read_text() + ((kit / "hfreel_talk.css").read_text() if spec.get("hard_cuts") else "")
if FSET == "cormorant": CSS += (kit / "hfreel_cormorant.css").read_text()
CSS += spec.get("css", "")
page = f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="assets/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOT}" data-width="1080" data-height="1920">
{"".join(body)}
<div id="black" class="clip" data-start="0" data-duration="{TOT}" data-track-index="1"></div>
<audio id="snd" src="assets/audio.wav" data-start="0" data-duration="{TOT}" data-track-index="2"></audio></div>
<script>
document.querySelectorAll('.ws').forEach(el=>{{el.innerHTML=el.innerHTML.split(/(<br>)/).map(p=>p==='<br>'?p:p.replace(/(<span class="g">|<\\/span>)/g,'\\u0000$1\\u0000').split('\\u0000').map(t=>t.startsWith('<')?t:t.split(/(\\s+)/).map(w=>w.trim()?`<span class="w">${{w}}</span>`:w).join('')).join('')).join('');}});
document.getElementById('eh').innerHTML=[...'Ask Charu.'].map(c=>c===' '?' ':`<span class="c">${{c}}</span>`).join('');
document.querySelectorAll('.bw').forEach(w=>{{const e=w.querySelector('.say');if(!e)return;const svg=w.querySelector('svg'),r=e.getBoundingClientRect();
const cx=r.left+r.width/2,cy=r.top+r.height/2,tx=+w.dataset.tx,ty=+w.dataset.ty,dx=tx-cx,dy=ty-cy,d=Math.hypot(dx,dy)||1,ux=dx/d,uy=dy/d;
const hw=r.width/2-24,hh=r.height/2-6,s=Math.min(Math.abs(ux)>1e-6?hw/Math.abs(ux):1e9,Math.abs(uy)>1e-6?hh/Math.abs(uy):1e9);
const ex=cx+ux*s,ey=cy+uy*s,len=Math.max(0,Math.min(80,d-s-12)),nx=-uy,ny=ux,bx=ex-ux*14,by=ey-uy*14,HW=18;
if(len>=8)svg.innerHTML=`<polygon points="${{bx+nx*HW}},${{by+ny*HW}} ${{bx-nx*HW}},${{by-ny*HW}} ${{ex+ux*len}},${{ey+uy*len}}"/>`;
w.style.transformOrigin=`${{tx}}px ${{ty}}px`;}});
document.getElementById('eshare').style.transformOrigin='{tx}px {ty}px'; gsap.set('#ecta',{{xPercent:-50}});
window.__timelines=window.__timelines||{{}}; const tl=gsap.timeline({{paused:true}});
const words=(sel,at,gap=0.09)=>tl.fromTo(`${{sel}} .w`,{{opacity:0,y:26}},{{opacity:1,y:0,duration:0.32,ease:'power3.out',stagger:gap}},at);
const pop=(sel,at,wt=null)=>{{tl.fromTo(sel,{{scale:0.55,opacity:0}},{{scale:1.08,opacity:1,duration:0.18,ease:'power3.out'}},at);
 tl.to(sel,{{scale:1,duration:0.12,ease:'power3.out'}},at+0.18);
 if(wt){{document.querySelectorAll(`${{sel}} .w`).forEach((w,i)=>tl.fromTo(w,{{opacity:0}},{{opacity:1,duration:0.06,ease:'none'}},wt[i]));}}
 else tl.fromTo(`${{sel}} .w`,{{opacity:0}},{{opacity:1,duration:0.12,ease:'none',stagger:0.07}},at+0.08);}};
{chr(10).join(js)}
window.__timelines['main']=tl; tl.seek(0);
</script></body></html>'''
(proj / "index.html").write_text(page)
(proj / "hyperframes.json").write_text(json.dumps({"registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
                                                  "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}}))
(proj / "meta.json").write_text(json.dumps({"id": proj.name, "name": proj.name}))
hf = ["npx", "--yes", "hyperframes@0.10.58"]
chk = subprocess.run(hf + ["check"], cwd=proj, capture_output=True, text=True)
print("\n".join(l for l in chk.stdout.splitlines() if "error(s)" in l or "Check " in l))
subprocess.run(hf + ["render", "-o", str(outmp4), "--fps", "24", "--crf", "19"], cwd=proj, check=True, capture_output=True)
print("rendered", outmp4, TOT, "s")
