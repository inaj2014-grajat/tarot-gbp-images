"""End card with room for a cast member in the bottom left corner who asks for a share (Rajat, 19 Dec 2026).
Usage: python3 -I endcard_corner.py KIT PHOTO OUT.png "question" [top] [height] ["bubble line 1|line 2" BUBBLE_TOP TAIL_X TAIL_Y]
Absolute paths. Make it twice: without the bubble ("end") and with it ("end_pop" in stillreel.py shots.json). TAIL_Y is just above the speaker's head."""
import sys, pathlib
from playwright.sync_api import sync_playwright
kit = pathlib.Path(sys.argv[1]).resolve(); photo = pathlib.Path(sys.argv[2]).resolve(); out = sys.argv[3]
BT = int(sys.argv[8]) if len(sys.argv) > 8 else 850
SAY = ""
if len(sys.argv) > 10:
    tx, ty = int(sys.argv[9]), int(sys.argv[10])
    SAY = (f"<svg class=tail width=1080 height=1920><polygon fill='#FBF5E8' points='{tx-6},{ty-62} {tx+38},{ty-62} {tx},{ty}'/></svg>"
           f"<div class=say>{sys.argv[7].replace('|', '<br>')}</div>")
html = f"""<html><head><style>
@font-face{{font-family:Inter;src:url({(kit/'fonts/Inter-SemiBold.otf').as_uri()})}}
@font-face{{font-family:Cinzel;font-weight:600;src:url({(kit/'fonts/cinzel-latin-600-normal.woff2').as_uri()})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;background:#0d0a08;position:relative}}
.ph{{position:absolute;left:50%;top:{sys.argv[5] if len(sys.argv)>5 else 150}px;height:{sys.argv[6] if len(sys.argv)>6 else 1960}px;transform:translateX(-50%)}}
.g{{position:absolute;inset:0;background:linear-gradient(to bottom,#0d0a08 0%,#0d0a08 12%,rgba(13,10,8,.88) 30%,rgba(13,10,8,.55) 44%,rgba(13,10,8,0) 56%)}}
.brand{{position:absolute;top:282px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:18px;
  font-family:Cinzel;font-weight:600;font-size:28px;letter-spacing:.3em;color:#D4AF5A}}
.brand img{{width:64px;height:64px;border-radius:50%}}
.q{{position:absolute;top:382px;left:0;right:0;text-align:center;font-family:Inter;font-size:50px;color:#E9C46A}}
.h{{position:absolute;top:446px;left:0;right:0;text-align:center;font-family:Inter;font-size:132px;color:#F6F0E6;letter-spacing:-.01em}}
.s{{position:absolute;top:618px;left:0;right:0;text-align:center;font-family:Inter;font-size:42px;line-height:1.35;color:#F3EBDD}}
.cta{{position:absolute;top:700px;left:50%;transform:translateX(-50%);white-space:nowrap;background:#D4AF5A;color:#0d0a08;
  font-family:Inter;font-size:42px;padding:22px 52px;border-radius:60px;letter-spacing:.02em}}
.say{{position:absolute;left:70px;top:{BT}px;background:#FBF5E8;color:#14110d;font-family:Inter;font-size:46px;line-height:1.22;padding:18px 32px;border-radius:36px;text-align:center;white-space:nowrap;box-shadow:0 8px 26px rgba(0,0,0,.3)}}
.tail{{position:absolute;left:0;top:0}}
</style></head><body>
<img class=ph src="{photo.as_uri()}"><div class=g></div>
<div class=brand><img src="{(kit/'assets/logo.png').as_uri()}">TAROT BY CHARU</div>
<div class=q>{sys.argv[4] if len(sys.argv)>4 else "Who is right for you?"}</div><div class=h>Ask Charu.</div>
<div class=s>So that you know. Just for yourself.</div>
<div class=cta>Call or WhatsApp 99108 40042</div>{SAY}</body></html>"""
p = pathlib.Path(out).with_suffix('.html'); p.write_text(html)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width':1080,'height':1920})
    pg.goto(p.as_uri()); pg.wait_for_timeout(1500); pg.screenshot(path=out, full_page=False); b.close()
