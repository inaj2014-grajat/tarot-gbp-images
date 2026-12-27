import sys,base64,subprocess,json
from playwright.sync_api import sync_playwright
T=19.4; mode=sys.argv[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(args=["--allow-file-access-from-files"]); g=b.new_page(viewport={"width":1080,"height":1920})
    g.goto("file:///home/claude/v6/reel.html"); assert g.evaluate("ready")
    grab=lambda t:base64.b64decode(g.evaluate("t=>{draw(t);return c.toDataURL('image/jpeg',.96)}",t).split(",")[1])
    if mode=="stills":
        for i,t in enumerate([0,1.35,3.0,4.6,7.4,9.6,12.5,14.4,18.5]): open(f"st{i}.jpg","wb").write(grab(t))
    bad={}
    ts=[i/10 for i in range(194)]
    for t in ts:
        for s,l,tp,r,bt in g.evaluate("t=>{draw(t);return boxes}",t):
            if l<65 or r>1015 or tp<270 or bt>1250 or (bt>1150 and r>850): bad[s]=(t,round(l),round(tp),round(r),round(bt))
    print("SAFE AREA", "PASS" if not bad else bad)
    if mode=="full":
        f=subprocess.Popen("ffmpeg -v error -y -f image2pipe -framerate 30 -c:v mjpeg -i - -vf scale=out_range=tv:out_color_matrix=bt709,format=yuv420p -c:v libx264 -preset medium -crf 17 -color_primaries bt709 -color_trc bt709 -colorspace bt709 video.mp4".split(),stdin=subprocess.PIPE)
        for i in range(int(T*30)): f.stdin.write(grab(i/30))
        f.stdin.close(); print("ffmpeg",f.wait())
