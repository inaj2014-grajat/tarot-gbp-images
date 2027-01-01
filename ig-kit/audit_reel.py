#!/usr/bin/env python3
"""Reel audit (Rajat, 29 Dec 2026: "make sure you audit the reels going forward").
Usage: python3 -I audit_reel.py shots.json [reel.mp4 SHEET.jpg]      Exit 1 = do not show or schedule the reel.
Run it on shots.json BEFORE spending Flow credits, and again with the finished reel.
Every line in shots.json needs: who (speaker), to (listener), shown_by (what in the PICTURE proves it), feeling (what the face shows).
The tool checks these are written, plus reading time, length, safe area, bubble overlaps and silent shots. It cannot judge the
pictures: open SHEET.jpg and check each shown_by and feeling is really visible, with the script covered."""
import json,sys,re,subprocess,pathlib
from PIL import ImageFont
FONT=str(pathlib.Path(__file__).resolve().parent/"fonts/Inter-SemiBold.otf")
s=json.load(open(sys.argv[1])); F=[]; W=[]; T=0; rows=[]
for i,h in enumerate(s["shots"],1):
    words=0; boxes=[]
    for b in h.get("say",[]):
        t=b["text"].replace("\n"," ").replace("**",""); words+=len(re.findall(r"\w[\w’':]*",t+" "+b.get("msg","")))
        for k in ("who","to","shown_by","feeling"):
            if not str(b.get(k,"")).strip(): F.append(f'shot {i} “{t}”: "{k}" not answered')
        lines=b["text"].count("\n")+1; px=b.get("px",50); w=b.get("w",800) if b.get("msg") else max(ImageFont.truetype(FONT,px).getlength(l) for l in b["text"].split("\n"))+78
        hh=(lines*px*.98+96) if b.get("big") else lines*px*1.22+(110 if b.get("msg") else 50); x,y=b["box"]; top=y if b.get("msg") else y-hh/2
        r=(x-w/2,top,x+w/2,top+hh); 
        if r[1]<270 or r[3]>1250 or r[0]<65 or r[2]>1015: F.append(f"shot {i} “{t}”: outside the safe area")
        for q,u in boxes:
            if r[0]<q[2] and q[0]<r[2] and r[1]<q[3] and q[1]<r[3]: F.append(f"shot {i}: “{t}” overlaps “{u}”")
        boxes.append((r,t))
    need=words/3
    if need>h["dur"]*1.35: F.append(f'shot {i}: {words} words need about {need:.1f} s, shot is {h["dur"]} s')
    elif need>h["dur"]: W.append(f'shot {i}: {words} words need about {need:.1f} s, shot is {h["dur"]} s')
    rows.append((T,h)); T+=h["dur"]
E0=T; T+=s["end"]["dur"]
if T>17.05: W.append(f"length {T:.2f} s is over 17 s")
if len(sys.argv)>3:
    v,out=sys.argv[2:4]; fr=[]
    for i,(t0,h) in enumerate(rows,1):
        r=subprocess.run(["ffmpeg","-ss",str(t0),"-t",str(h["dur"]),"-i",v,"-af","highpass=f=400,volumedetect","-f","null","-"],capture_output=True,text=True).stderr
        m=float(re.search(r"mean_volume: (-?[\d.]+)",r)[1])
        if m<-38: F.append(f"shot {i}: silent on a phone speaker ({m} dB above 400 Hz)")
        fr+=[t0+.04,t0+h["dur"]-.12]
    fr.append(T-.3); tmp=pathlib.Path(out).with_suffix(""); fs=[]
    for k,t in enumerate(fr):
        f=f"{tmp}-{k}.png"; subprocess.run(["ffmpeg","-y","-v","error","-ss",f"{t:.2f}","-i",v,"-frames:v","1","-vf","scale=360:-1",f],check=True); fs.append(f)
    subprocess.run(["ffmpeg","-y","-v","error"]+sum((["-i",f] for f in fs),[])+["-filter_complex",f"hstack=inputs={len(fs)}",out],check=True)
    for f in fs: pathlib.Path(f).unlink()
for h in s["shots"]:
    for b in h.get("say",[]): print(f'- {b.get("who","?")} → {b.get("to","?")}: “{b["text"]}” | seen: {b.get("shown_by","?")} | face: {b.get("feeling","?")}'.replace("\n"," "))
print("WARN",W); print("FAIL" if F else "PASS",*F,sep="\n  "); sys.exit(bool(F))
