#!/usr/bin/env python3
"""Render a Tarot by Charu Google Business Profile image in the house style.

House style (from the existing Google update images):
  - warm natural photo base (linen / wooden desk, candle, crystals, tarot cards)
  - 3:2 landscape, output 1248x832 JPEG
  - top: question hook in cream serif (Cormorant Garamond Bold) with a soft shadow
  - bottom: cream rounded label in dark Lato Bold
    or, with --band, a translucent taupe strip across the bottom

Usage:
  python3 render_gbp.py --base photo.jpg --hook "Right effort, wrong timing?" \
      --label "Timing changes everything" --out post.jpg [--band]
  --fonts garamond keeps the look used before 31 Dec 2026 (EB Garamond + Lora Italic), for revising older posts.
"""
import argparse, base64, html, io, pathlib, sys, urllib.request

FONT_DIR = pathlib.Path.home() / ".cache" / "tbc-fonts"
FONTS = {
    "EBGaramond.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/ebgaramond/EBGaramond%5Bwght%5D.ttf",
    "Lora-Italic.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/lora/Lora-Italic%5Bwght%5D.ttf",
    "CormorantGaramond.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf",
    "Lato-Bold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/lato/Lato-Bold.ttf",
}
W, H = 1248, 832


def ensure_fonts():
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    for name, url in FONTS.items():
        p = FONT_DIR / name
        if not p.exists() or p.stat().st_size < 10_000:
            urllib.request.urlretrieve(url, p)
        if p.stat().st_size < 10_000:
            sys.exit(f"font download failed: {name}")


def base_data_uri(path):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    # centre-crop to 3:2, then resize
    w, h = im.size
    if w / h > 1.5:
        nw = int(h * 1.5); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / 1.5); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    im = im.resize((W, H), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=92)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def fit(text, sizes):
    for limit, size in sizes:
        if len(text) <= limit:
            return size
    return sizes[-1][1]


def build_html(base_uri, hook, label, band, fonts="cormorant"):
    e = html.escape
    hook_px = fit(hook, [(26, 60), (36, 52), (48, 44), (999, 38)])
    label_px = fit(label, [(20, 40), (32, 34), (48, 30), (999, 26)])
    new = ""
    if fonts == "cormorant":  # Rajat, 31 Dec 2026. Cormorant is small for its size, so the hook grows by 18%.
        new = f"""@font-face{{font-family:CormorantHead;src:url('file://{FONT_DIR}/CormorantGaramond.ttf');font-weight:300 700}}
@font-face{{font-family:LatoText;src:url('file://{FONT_DIR}/Lato-Bold.ttf');font-weight:700}}
.hook{{font-family:CormorantHead;font-weight:700;font-variant-numeric:lining-nums;font-size:{round(hook_px * 1.18)}px}}
.pill,.band{{font-family:LatoText;font-style:normal;font-weight:700}}
.pill{{font-size:{round(label_px * .9)}px}}
.band{{font-size:32px}}
"""
    bottom = (
        f'<div class="band">{e(label)}</div>' if band else f'<div class="pill">{e(label)}</div>'
    ) if label else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Garamond;src:url('file://{FONT_DIR}/EBGaramond.ttf');font-weight:400 800}}
@font-face{{font-family:Lora;font-style:italic;src:url('file://{FONT_DIR}/Lora-Italic.ttf')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:#d8cbb8 url('{base_uri}') center/cover no-repeat;position:relative}}
.veil{{position:absolute;left:0;right:0;top:0;height:220px;background:linear-gradient(rgba(40,30,22,.38),rgba(40,30,22,0))}}
.hook{{position:absolute;top:44px;left:90px;right:90px;text-align:center;font-family:Garamond;font-weight:500;
 font-size:{hook_px}px;line-height:1.12;color:#F6EFE4;text-wrap:balance;
 text-shadow:0 2px 3px rgba(30,20,12,.55),0 0 22px rgba(30,20,12,.35)}}
.pill{{position:absolute;bottom:40px;left:50%;transform:translateX(-50%);max-width:640px;padding:18px 44px;
 background:rgba(246,239,230,.93);border-radius:16px;font-family:Lora;font-style:italic;font-size:{label_px}px;
 line-height:1.2;color:#3B302A;text-align:center;text-wrap:balance;box-shadow:0 4px 18px rgba(40,30,22,.18)}}
.band{{position:absolute;bottom:52px;left:0;right:0;padding:16px 40px;background:rgba(110,96,88,.72);
 font-family:Garamond;font-weight:500;font-size:36px;color:#F6EFE4;text-align:center}}
{new}</style></head><body>
{'<div class="veil"></div><div class="hook">' + e(hook) + '</div>' if hook else ''}
{bottom}
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="text-free base photo")
    ap.add_argument("--hook", default="", help="question at the top")
    ap.add_argument("--label", default="", help="short line in the bottom label")
    ap.add_argument("--band", action="store_true", help="use the taupe strip instead of the pill")
    ap.add_argument("--fonts", choices=["cormorant", "garamond"], default="cormorant", help="garamond = the look before 31 Dec 2026")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ensure_fonts()
    out = pathlib.Path(a.out).resolve()
    src = out.with_suffix(".html")
    src.write_text(build_html(base_data_uri(a.base), a.hook, a.label, a.band, a.fonts), encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(f"file://{src}")
        pg.wait_for_timeout(2000)
        pg.screenshot(path=str(out), full_page=False, type="jpeg", quality=90)
        b.close()
    print(out)


if __name__ == "__main__":
    main()
