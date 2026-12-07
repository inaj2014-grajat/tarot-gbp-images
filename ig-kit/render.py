#!/usr/bin/env python3
"""Render a Tarot by Charu Instagram carousel (1080x1350 JPEGs) from a JSON spec.

Usage:
  python3 render.py spec.json OUTDIR

Spec (all text fields: plain text, "\n" = line break; Devanagari is detected and set in Tiro Devanagari):
{
  "slug": "2026-11-09-the-moon",
  "format": "carousel",                     # or "reel": hides slide counters and SWIPE, then run reel.py
  "card": "the-moon",                       # key in cards.json; image must be in cards/<key>.jpg
  "slides": [
    {"type": "hook",    "photo": "bedroom-night", "head": "...", "sub": "...", "head_px": 86, "shift": 0.0},
    {"type": "card",    "title": "The Moon", "sub": "The card of ..."},
    {"type": "detail",  "box": [x0, y0, x1, y1], "fade": 88,   # box in card pixels (cards are ~1147x1919);
                        "label": "LOOK CLOSER", "head": "...", "sub": "...", "head_px": 58},
    {"type": "message", "photo": "balcony", "layout": "bottom",      # or "top" when the subject sits low
                        "quote": "...", "trans": "...", "line": "...", "cta": "DM “CLARITY”",
                        "quote_px": 52}                              # optional, layout "bottom" only: size of the quote
  ]
}
Writes OUTDIR/01-hook.jpg ... and OUTDIR/contact.jpg (all slides side by side, for review).
"""
import html, json, pathlib, re, subprocess, sys, urllib.request
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

KIT = pathlib.Path(__file__).resolve().parent
W, H = 1080, 1350
FONT_DIR = pathlib.Path.home() / ".cache" / "tbc-fonts"
G = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {
    "Cinzel.ttf": G + "cinzel/Cinzel%5Bwght%5D.ttf",
    "Lora.ttf": G + "lora/Lora%5Bwght%5D.ttf",
    "Lora-Italic.ttf": G + "lora/Lora-Italic%5Bwght%5D.ttf",
    "Tiro.ttf": G + "tirodevanagarihindi/TiroDevanagariHindi-Regular.ttf",
    "Tiro-Italic.ttf": G + "tirodevanagarihindi/TiroDevanagariHindi-Italic.ttf",
}
DEVA = re.compile("[ऀ-ॿ]")


def ensure_fonts():
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    for name, url in FONTS.items():
        p = FONT_DIR / name
        if not p.exists() or p.stat().st_size < 10_000:
            urllib.request.urlretrieve(url, p)
        if p.stat().st_size < 10_000:
            sys.exit(f"font download failed: {name}")


def t(s, size=None):
    """Escape text; newline -> <br>; wrap Devanagari text in the Hindi font."""
    if not s:
        return ""
    out = html.escape(s).replace("\n", "<br>")
    if DEVA.search(s):
        st = f' style="font-size:{size}px"' if size else ""
        out = f'<span class="hi"{st}>{out}</span>'
    return out


# ---------- image layers ----------
def cover_top(src, shift=0.0):
    im = Image.open(src).convert("RGB")
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    if im.height < H:  # landscape photo: scale by height instead, centre crop
        im = Image.open(src).convert("RGB")
        im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS)
        x = (im.width - W) // 2
        return im.crop((x, 0, x + W, H))
    y = int((im.height - H) * shift)
    return im.crop((0, y, W, y + H))


def place_card(card_path, card_h=880, angle=-3.5, cx=W // 2, cy=560):
    bg = Image.open(KIT / "assets" / "velvet.jpg").convert("RGB").resize((W, H))
    card = Image.open(card_path).convert("RGB")
    cw, ch = card.size
    c = card.crop((10, 10, cw - 10, ch - 10))
    c = c.resize((round(c.width * card_h / c.height), card_h), Image.LANCZOS)
    hh, ww = c.height, c.width
    yy, xx = np.mgrid[0:hh, 0:ww]
    shade = 1.0 - 0.38 * (xx / ww * 0.55 + yy / hh * 0.45)
    arr = np.asarray(c).astype(np.float32)
    arr[..., 0] *= shade; arr[..., 1] *= shade * 0.98; arr[..., 2] *= shade * 0.92
    c = Image.fromarray(np.clip(arr * 0.95, 0, 255).astype(np.uint8))
    mask = Image.new("L", c.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, c.width - 1, c.height - 1), radius=int(c.width * 0.07), fill=255)
    rgba = c.convert("RGBA"); rgba.putalpha(mask)
    rgba = rgba.rotate(angle, resample=Image.BICUBIC, expand=True)
    a = rgba.getchannel("A"); P = 120

    def shadow(sc, blur):
        s = Image.new("L", (a.width + 2 * P, a.height + 2 * P), 0)
        s.paste(a.point(lambda v: int(v * sc)), (P, P))
        o = Image.new("RGBA", s.size, (0, 0, 0, 0)); o.putalpha(s.filter(ImageFilter.GaussianBlur(blur)))
        return o
    base = bg.convert("RGBA")
    x, y = cx - rgba.width // 2, cy - rgba.height // 2
    base.alpha_composite(shadow(0.85, 38), (x - P + 34, y - P + 48))
    base.alpha_composite(shadow(0.9, 7), (x - P + 5, y - P + 8))
    base.alpha_composite(rgba, (x, y))
    return base.convert("RGB")


def detail_box(card_path, box, max_h=1000):
    """Keep the crop's own aspect (no squashing), stay off the name banner, cap height.
    Returns (box, out_h)."""
    cw, ch = Image.open(card_path).size
    x0, y0, x1, y1 = box
    banner = int(ch * 0.87)                       # RWS title banner starts ~87% down
    if y1 > banner:
        print(f"warning: detail box bottom {y1} reaches the name banner; clamped to {banner}")
        y1 = banner
    out_h = round(W * (y1 - y0) / (x1 - x0))
    if out_h > max_h:                             # too tall: trim from the top
        y0 = y1 - round((x1 - x0) * max_h / W); out_h = max_h
    return (x0, y0, x1, y1), out_h


def detail(card_path, box, out_h):
    return Image.open(card_path).convert("RGB").crop(tuple(box)).resize((W, out_h), Image.LANCZOS)


# ---------- HTML ----------
DISPLAY_FONTS = {"cinzel": None, "inter": KIT / "fonts" / "Inter-SemiBold.otf"}   # spec "display_font"; default cinzel


def head_css(display="cinzel"):
    F = FONT_DIR
    if display not in DISPLAY_FONTS:
        sys.exit(f"unknown display_font {display}; use one of {sorted(DISPLAY_FONTS)}")
    D = DISPLAY_FONTS[display] or (F / "Cinzel.ttf")
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Cinzel;src:url('file://{D}');font-weight:400 900}}
@font-face{{font-family:Lora;src:url('file://{F}/Lora.ttf');font-style:normal;font-weight:400 700}}
@font-face{{font-family:Lora;src:url('file://{F}/Lora-Italic.ttf');font-style:italic;font-weight:400 700}}
@font-face{{font-family:TiroHi;src:url('file://{F}/Tiro.ttf');font-style:normal}}
@font-face{{font-family:TiroHi;src:url('file://{F}/Tiro-Italic.ttf');font-style:italic}}
@font-face{{font-family:SayHi;src:url('file://{F}/Tiro.ttf');font-weight:400 900;unicode-range:U+0900-097F,U+200C-200D}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;background:#0b0d0b;position:relative;color:#F3EAD8;font-family:Lora,TiroHi,serif}}
.bg{{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover}}
.ov{{position:absolute;inset:0}}
.brand{{position:absolute;top:58px;left:64px;font-family:Cinzel;font-weight:500;font-size:19px;letter-spacing:.34em;color:#D4AF5A}}
.num{{position:absolute;top:58px;right:64px;font-family:Cinzel;font-size:19px;letter-spacing:.2em;color:rgba(243,234,216,.75)}}
.label{{font-family:Cinzel;font-weight:500;font-size:22px;letter-spacing:.36em;color:#D4AF5A}}
.h{{font-family:Cinzel,TiroHi;font-weight:600;color:#F3EAD8;text-wrap:balance;text-shadow:0 2px 24px rgba(0,0,0,.6)}}
.hi{{font-family:TiroHi,serif;font-weight:400;letter-spacing:0;line-height:1.35}}
.it{{font-style:italic;color:#E6D7BA;text-wrap:balance;text-shadow:0 2px 18px rgba(0,0,0,.65)}}
.rule{{width:84px;height:1px;background:#D4AF5A}}
.pill{{font-family:Cinzel;font-weight:600;font-size:30px;letter-spacing:.16em;color:#0b0d0b;background:#D4AF5A;padding:20px 48px;border-radius:999px}}
.grain{{position:absolute;inset:0;opacity:.07;mix-blend-mode:overlay;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}}
.say{{position:absolute;transform:translate(-50%,-50%);background:#FBF5E8;color:#14110d;font-family:SayHi,Cinzel,TiroHi;font-weight:600;line-height:1.22;padding:22px 36px;border-radius:36px;max-width:600px;width:max-content;text-align:center;box-shadow:0 8px 26px rgba(0,0,0,.30)}}
.say .hi{{font-family:SayHi,Cinzel,TiroHi;font-weight:600;line-height:1.3}}
.band{{position:absolute;top:0;left:0;right:0;height:190px;background:linear-gradient(180deg,rgba(11,13,11,.95) 0%,rgba(11,13,11,.75) 45%,rgba(11,13,11,0) 100%)}}
</style></head><body>"""


TOPDARK = '<div class="ov" style="background:linear-gradient(180deg,rgba(4,6,5,.88) 0%,rgba(4,6,5,.62) 26%,rgba(4,6,5,0) 50%,rgba(4,6,5,0) 78%,rgba(4,6,5,.55) 100%)"></div>'
LOGO = KIT / "assets" / "logo.png"   # Rajat's lotus mark (29 Nov 2026). Without the file the brand line is text only.
BRAND = (f'<div class="brand" style="top:38px;display:flex;align-items:center;gap:16px"><img src="file://{LOGO}" style="height:60px;width:auto"><span>TAROT BY CHARU</span></div>'
         if LOGO.exists() else '<div class="brand">TAROT BY CHARU</div>')


def scrim_js(block, s):
    """Dark band that follows the text block, so English is never on a bright part of the photo."""
    if s.get("scrim", True) is False:
        return ""
    return ("<script>const b=document.getElementById('" + block + "').getBoundingClientRect().bottom;"
            "document.getElementById('scrim').style.background="
            "`linear-gradient(180deg,rgba(4,6,5,.86) 0,rgba(4,6,5,.82) ${b+24}px,rgba(4,6,5,0) ${b+170}px)`;</script>")


TAIL_LEN, TAIL_W = 80, 36   # speech-bubble tail, px (7 Dec 2026)


def num(i, n):
    return f'<div class="num">{i} / {n}</div>'


def bubbles_html(s):
    """Speech bubbles for a picture slide: "say": [{"text": "...", "box": [x, y], "tip": [x, y], "px": 56}].
    box = centre of the bubble, tip = the speaker's mouth, both in slide pixels (1080x1350).
    Short comic tail (Rajat, 7 Dec 2026: long pointers "look absurd"): it starts at the bubble's edge, is at most
    TAIL_LEN px long and TAIL_W px wide at the base, and points at the tip without having to reach it.
    Place the bubble near the speaker so the short tail lands close to them."""
    divs = []
    for k, b in enumerate(s.get("say", [])):
        (bx, by), (tx, ty) = b["box"], b["tip"]
        divs.append(f'<div class="say" id="say{k}" data-tx="{tx}" data-ty="{ty}" '
                    f'style="left:{bx}px;top:{by}px;font-size:{b.get("px", 56)}px">{t(b["text"])}</div>')
    if not divs:
        return ""
    js = """<script>(function(){const L=%d,HW=%d,svg=document.getElementById('tails');let h='';
document.querySelectorAll('.say').forEach(e=>{const r=e.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2,
tx=+e.dataset.tx,ty=+e.dataset.ty,dx=tx-cx,dy=ty-cy,d=Math.hypot(dx,dy)||1,ux=dx/d,uy=dy/d,
hw=r.width/2-24,hh=r.height/2-6,s=Math.min(Math.abs(ux)>1e-6?hw/Math.abs(ux):1e9,Math.abs(uy)>1e-6?hh/Math.abs(uy):1e9),
ex=cx+ux*s,ey=cy+uy*s,len=Math.max(0,Math.min(L,d-s-12)),nx=-uy,ny=ux,
bx=ex-ux*14,by=ey-uy*14;if(len<8)return;
h+=`<polygon points="${bx+nx*HW},${by+ny*HW} ${bx-nx*HW},${by-ny*HW} ${ex+ux*len},${ey+uy*len}"/>`;});
svg.innerHTML=h;})();</script>""" % (TAIL_LEN, TAIL_W // 2)
    return ('<svg id="tails" width="1080" height="1350" style="position:absolute;top:0;left:0;filter:drop-shadow(0 6px 10px rgba(0,0,0,.25))" fill="#FBF5E8"></svg>'
            + "".join(divs) + js)


def hook_html(img, s, i, n):
    if not s.get("head"):  # picture slide that speaks only through bubbles: no text block, a light band for the brand line
        return f"""<img class="bg" src="{img}"><div class="band"></div>{BRAND}{bubbles_html(s)}
<div style="position:absolute;bottom:52px;left:0;right:0;text-align:center" class="swipe"><span class="label" style="background:rgba(4,6,5,.72);padding:14px 30px;border-radius:999px">SWIPE &nbsp;&rarr;</span></div>
<div class="grain"></div>"""
    return f"""<img class="bg" src="{img}">{TOPDARK}<div id="scrim" class="ov"></div>{BRAND}
<div id="hooktext" style="position:absolute;top:130px;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:24px;padding:0 72px;text-align:center">
  <div class="h" style="font-size:{s.get('head_px', 86)}px;line-height:1.08">{t(s['head'])}</div>
  <div class="rule"></div>
  <div class="it" style="font-size:42px;line-height:1.3;font-style:normal;font-weight:500;color:#FBF5E8">{t(s.get('sub', ''))}</div>
</div>
<div style="position:absolute;bottom:52px;left:0;right:0;text-align:center" class="swipe"><span class="label" style="background:rgba(4,6,5,.72);padding:14px 30px;border-radius:999px">SWIPE &nbsp;&rarr;</span></div>
{scrim_js("hooktext", s)}{bubbles_html(s)}
<div class="grain"></div>"""


def card_html(img, s, i, n):
    return f"""<img class="bg" src="{img}">
<div class="ov" style="background:linear-gradient(180deg,rgba(0,0,0,0) 72%,rgba(3,6,5,.75) 100%)"></div>
{BRAND}{num(i, n)}
<div style="position:absolute;top:1080px;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:14px;padding:0 90px;text-align:center">
  <div class="h" style="font-size:68px;color:#D4AF5A;letter-spacing:.02em">{t(s['title'])}</div>
  <div class="it" style="font-size:34px;line-height:1.35">{t(s.get('sub', ''))}</div>
</div><div class="grain"></div>"""


def detail_html(img, s, i, n):
    fade = s.get("fade", 85)
    m = f"linear-gradient(180deg,#000 0%,#000 {fade}%,transparent 100%)"
    return f"""<img src="{img}" style="position:absolute;top:0;left:0;width:1080px;height:{s.get('img_h', 900)}px;-webkit-mask-image:{m};mask-image:{m}">
<div class="band"></div>{BRAND}{num(i, n)}
<div style="position:absolute;top:{s.get('top', 960)}px;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:20px;padding:0 96px;text-align:center">
  <div class="label">{t(s.get('label', 'LOOK CLOSER'))}</div>
  <div class="h" style="font-size:{s.get('head_px', 58)}px;line-height:1.14">{t(s['head'])}</div>
  <div class="it" style="font-size:33px;line-height:1.4">{t(s.get('sub', ''))}</div>
</div><div class="grain"></div>"""


def msg_label_html(s):
    """Label above the message quote. Default: small tracked caps (card posts).
    "msg_label_style": "question" (Rajat, 7 Dec 2026: the small caps label "is not coming out properly"):
    the label is a plain sentence-case question in the headline font, msg_label_px (default 46), gold."""
    if s.get("msg_label_style") == "question":
        return (f'<div class="h" style="font-size:{s.get("msg_label_px", 46)}px;line-height:1.2;'
                f'letter-spacing:0;color:#D4AF5A">{t(s.get("msg_label", ""))}</div>')
    return f'<div class="label">{s.get("msg_label", "THE CARD\'S MESSAGE")}</div>'


def message_html(img, s, i, n):
    q, tr, line, cta = t(s["quote"]), t(s.get("trans", "")), t(s.get("line", ""), 40), t(s.get("cta", ""))
    if s.get("layout") == "top":
        return f"""<img class="bg" src="{img}">{TOPDARK}{BRAND}{num(i, n)}
<div style="position:absolute;top:130px;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:18px;padding:0 90px;text-align:center">
  <div class="label">{s.get('msg_label', "THE CARD'S MESSAGE")}</div>
  <div class="it" style="font-size:50px;line-height:1.26;color:#F3EAD8">&ldquo;{q}&rdquo;</div>
  <div style="font-size:31px;line-height:1.4;color:#F5EEDF;text-shadow:0 2px 14px rgba(0,0,0,.8)">{tr}</div>
  <div class="rule" style="margin-top:8px"></div>
  <div class="h" style="font-size:34px;line-height:1.25">{line}</div>
  {f'<div class="pill" style="font-size:26px;padding:16px 40px">{cta}</div>' if cta else ''}
</div><div class="grain"></div>"""
    return f"""<img class="bg" src="{img}">{TOPDARK}
<div class="ov" style="background:linear-gradient(180deg,rgba(0,0,0,0) 62%,rgba(4,8,6,.82) 80%,rgba(4,8,6,.94) 100%)"></div>
<div id="scrim" class="ov"></div>{BRAND}{num(i, n)}
<div id="msgtop" style="position:absolute;top:140px;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:20px;padding:0 90px;text-align:center">
  {msg_label_html(s)}
  <div class="{'h' if s.get('quote_style') == 'head' else 'it'}" style="font-size:{s.get('quote_px', 52)}px;line-height:1.28;color:#F3EAD8">{'&ldquo;' + q + '&rdquo;' if s.get('quote_marks', True) else q}</div>
  <div style="font-size:31px;line-height:1.4;color:#F5EEDF;text-shadow:0 2px 14px rgba(0,0,0,.8)">{tr}</div>
</div>
<div style="position:absolute;bottom:72px;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:24px;text-align:center;padding:0 80px">
  <div class="h" style="font-size:38px;line-height:1.25">{line}</div>
  {f'<div class="pill">{cta}</div>' if cta else ''}
</div>{scrim_js("msgtop", s)}<div class="grain"></div>"""


BUILDERS = {"hook": hook_html, "card": card_html, "detail": detail_html, "message": message_html}


READ_JS = """() => {
  const out = [];
  for (const el of document.querySelectorAll('body *')) {
    if (el.closest('.pill,.brand,.num') || el.tagName === 'SCRIPT') continue;  // brand mark and slide counter are decoration
    for (const n of el.childNodes) {
      if (n.nodeType !== 3 || !n.textContent.trim()) continue;
      const r = document.createRange(); r.selectNodeContents(n);
      const b = r.getBoundingClientRect(), c = getComputedStyle(el);
      out.push({text: n.textContent.trim().slice(0, 40), x: b.left, y: b.top, w: b.width, h: b.height,
                color: c.color, size: parseFloat(c.fontSize)});
    }
  }
  document.head.insertAdjacentHTML('beforeend', '<style>*{color:transparent!important;text-shadow:none!important}.pill{visibility:hidden}</style>');
  return out;
}"""


# Instagram frame limits for a 1080x1350 carousel slide.
# The grid shows a centred 3:4 crop, which cuts 34 px from each side (measured on the live profile, 2 Nov 2026).
# 40 px at the sides and 80 px at the top and bottom come from krumzi.com's carousel size guide.
FRAME_SIDE = 40
FRAME_END = 80
FRAME_JS = """() => {
  const out = [];
  for (const el of document.querySelectorAll('body *')) {
    if (el.closest('.brand,.num,.swipe') || el.tagName === 'SCRIPT') continue;  // fixed furniture, placed by the kit
    for (const n of el.childNodes) {
      if (n.nodeType !== 3 || !n.textContent.trim()) continue;
      const r = document.createRange(); r.selectNodeContents(n);
      const b = r.getBoundingClientRect();
      out.push({text: n.textContent.trim().slice(0, 40), x0: b.left, x1: b.right, y0: b.top, y1: b.bottom});
    }
  }
  return out;
}"""


def frame_problems(items, name):
    """Input: text boxes in slide pixels, and the slide name. Output: one line for each box too close to an edge."""
    probs = []
    for it in items:
        gaps = {"left": it["x0"], "right": W - it["x1"], "top": it["y0"], "bottom": H - it["y1"]}
        limits = {"left": FRAME_SIDE, "right": FRAME_SIDE, "top": FRAME_END, "bottom": FRAME_END}
        for edge, gap in gaps.items():
            if gap < limits[edge]:
                probs.append(f"{name}: '{it['text']}' is {gap:.0f} px from the {edge} edge, needs {limits[edge]}")
    return probs


def _lum(rgb):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(rgb[0]) + 0.7152 * f(rgb[1]) + 0.0722 * f(rgb[2])


def check_readable(pg, name):
    """Contrast of each text line against the brightest 5% of the photo behind it.
    Needs 4.5:1 for small text, 3:1 for text of 40 px and up (WCAG AA)."""
    import io, re
    items = pg.evaluate(READ_JS)
    pg.wait_for_timeout(100)
    bg = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
    probs = []
    for it in items:
        box = (max(0, int(it["x"])), max(0, int(it["y"])), min(W, int(it["x"] + it["w"])), min(H, int(it["y"] + it["h"])))
        if box[2] <= box[0] or box[3] <= box[1]:
            continue
        lums = sorted(_lum(px) for px in bg.crop(box).resize((60, 20)).getdata())
        col = [float(v) for v in re.findall(r"[\d.]+", it["color"])][:3]
        if _lum(col) < 0.18:  # dark text (speech bubbles): judge it against the darkest 5% behind it
            back = lums[int(len(lums) * 0.05)]
            ratio = (back + 0.05) / (_lum(col) + 0.05)
        else:                 # light text: against the brightest 5% behind it, as before
            back = lums[int(len(lums) * 0.95)]
            ratio = (_lum(col) + 0.05) / (back + 0.05)
        need = 3.0 if it["size"] >= 40 else 4.5
        if ratio < need:
            probs.append(f"{name}: '{it['text']}' contrast {ratio:.1f}:1, needs {need}:1")
    return probs


def main():
    spec_path, outdir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    outdir.mkdir(parents=True, exist_ok=True)
    work = outdir / "_work"; work.mkdir(exist_ok=True)
    ensure_fonts()
    needs_card = any(s["type"] in ("card", "detail") for s in spec["slides"])
    card_path = KIT / "cards" / f"{spec.get('card', 'none')}.jpg"
    if needs_card and not card_path.exists():
        sys.exit(f"card image missing: {card_path} (fetch it with hf_fs attach, see cards.json)")
    slides = spec["slides"]
    n = len(slides)
    names = []
    for i, s in enumerate(slides, 1):
        typ = s["type"]
        layer = work / f"{i:02d}.jpg"
        if typ in ("hook", "message"):
            p = KIT / "photos" / f"{s['photo']}.jpg"
            if not p.exists():
                sys.exit(f"photo missing: {p}")
            cover_top(p, s.get("shift", 0.0)).save(layer, quality=94)
        elif typ == "card":
            place_card(card_path).save(layer, quality=94)
        elif typ == "detail":
            box, h = detail_box(card_path, s["box"])
            s["img_h"] = h
            s.setdefault("top", min(h + 60, 1080))
            detail(card_path, box, h).save(layer, quality=94)
        else:
            sys.exit(f"unknown slide type {typ}")
        css = head_css(spec.get("display_font", "cinzel")) + ("<style>.num,.swipe{display:none}</style>" if spec.get("format") == "reel" else "")
        (work / f"{i:02d}.html").write_text(css + BUILDERS[typ](f"file://{layer}", s, i, n) + "</body></html>", encoding="utf-8")
        names.append(f"{i:02d}-{s.get('name', typ)}")
    from playwright.sync_api import sync_playwright
    outs = []
    problems = []
    frame = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
        for i, nm in enumerate(names, 1):
            pg.goto(f"file://{work / f'{i:02d}.html'}"); pg.wait_for_timeout(900)
            png = work / f"{nm}.png"
            pg.screenshot(path=str(png))
            if spec.get("format") != "reel":
                frame += frame_problems(pg.evaluate(FRAME_JS), nm)
            problems += check_readable(pg, nm)
            out = outdir / f"{nm}.jpg"
            Image.open(png).convert("RGB").save(out, quality=92)
            outs.append(out); print(out)
        b.close()
    # contact sheet for review
    th = [Image.open(o).resize((432, 540), Image.LANCZOS) for o in outs]
    sheet = Image.new("RGB", (432 * len(th) + 12 * (len(th) - 1), 540), (40, 40, 40))
    for k, im in enumerate(th):
        sheet.paste(im, (k * 444, 0))
    sheet.save(outdir / "contact.jpg", quality=88)
    print(outdir / "contact.jpg")
    if spec.get("format") != "reel":
        subprocess.run([sys.executable, "-I", str(KIT / "phone_view.py"), str(spec_path.parent), str(outdir / "phone.jpg")] + [str(o) for o in outs], check=True)
    if frame:
        print("FRAME FAIL (text too close to the edge of the Instagram frame; fix the spec, then re-render):")
        for x in frame:
            print(" -", x)
    if problems:
        print("READABILITY FAIL (fix the text placement or the photo, then re-render):")
        for x in problems:
            print(" -", x)
        sys.exit(2)
    if frame:
        sys.exit(3)


if __name__ == "__main__":
    main()
