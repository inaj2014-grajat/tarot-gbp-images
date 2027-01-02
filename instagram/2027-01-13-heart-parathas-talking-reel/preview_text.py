import glob,base64,io,re
from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright
B='/tmp/claude-tool-results/110fd8aa-f615-57f3-95df-7268d5d4c98b/mcp-claude-in-chrome-blob-'
K='/home/claude/repo/ig-kit/'
F=dict(s1='1798879091366-khbgoo-2c807304',s2='1798879108310-68onlz-c3e4cd58',s3a='1798879108311-drolrf-cc7d852f',s3='1798879108312-jecfhn-a0974269',s4='1798879108312-1wfvpg-a2f28f27',e='1798879108314-0xp0n1-6e4aea47',lean='1798879108315-szu2vi-95725370')
for k,f in F.items():
    m=Image.open(B+f+'.png').convert('RGB'); a=np.array(m); h=Image.new('RGB',(694,1244)); h.paste(m.crop((0,0,694,867)),(0,0)); h.paste(m.crop((694,0,1388,376)),(0,868)); h.paste(m.crop((0,866,694,867)),(0,867)); h.resize((768,1376),3).save(k+'.png')
def still(k,DY):
    g=Image.open(k+'.png').resize((1072,1920),3); a=np.pad(np.array(g),((0,0),(4,4),(0,0)),'edge')
    if DY: a=np.vstack([a[:DY][::-1],a[:1920-DY]])
    Image.fromarray(a).save(f'f-{k}.jpg',quality=95)
for k,d in dict(s1=130,s2=0,s3a=130,s3=130,s4=130).items(): still(k,d)
css=''.join(open(K+x).read() for x in('hfreel.css','hfreel_talk.css','hfreel_cormorant.css'))
css=re.sub(r'url\(assets/([^)]+?)\)',lambda m:f'url(file://{K}fonts/{m[1]})',css)
CARD='.msg.corm .mt{font-family:CormorantHead!important;letter-spacing:-2px!important;line-height:.86!important;white-space:nowrap}.msg.corm{padding:10px 20px 26px!important}.ph{top:96px!important;height:1936px!important}.eg{background:linear-gradient(to bottom,#0d0a08 0%,#0d0a08 30%,rgba(13,10,8,.9) 40%,rgba(13,10,8,.35) 46%,rgba(13,10,8,0) 51%)!important}.msg{transform:translateX(-50%)!important}'
def md(t): return ''.join(f'<span class=g>{p}</span>' if i%2 else p for i,p in enumerate(t.replace('\n','<br>').split('**')))
def say(t,b,tip,px=54): return f'<div class=bw data-tx={tip[0]} data-ty={tip[1]}><svg width=1080 height=1920></svg><div class=say style="left:{b[0]}px;top:{b[1]}px;font-size:{px}px">{md(t)}</div></div>'
def msg(fr,t,b,px,w=800,c=''): return f'<div class="msg {c}" style="left:{b[0]}px;top:{b[1]}px;width:{w}px"><div class=from>{fr}</div><div class=mt style="font-size:{px}px">{md(t)}</div></div>'
chip=f'<div class=chip><img src="file://{K}assets/logo.png">TAROT BY CHARU</div>'
pic=lambda k:f'<img class=pic src="file:///home/claude/p13/f-{k}.jpg">'+chip
ob=say('Obviously.',(262,1190),(400,985))
fr={
'1a':pic('s1')+msg('Meera','Just a **friend?**',(540,362),164,950,'big corm')+ob,
'1b':pic('s1')+msg('Meera','Just a **friend?**',(540,362),118,940,'big')+ob,
'2':pic('s2')+say('Then why heart-\nshaped parathas?',(700,468),(722,930))+say('That’s how\nthey turn out.',(330,640),(408,925)),
'3a':pic('s3a')+msg('Kabir','Pack one extra?',(540,362),56),
'3b':pic('s3')+msg('Kabir','Pack one extra?\nMy girlfriend’s joining.',(540,362),56),
'4':pic('s4')+say('Does he know\nhow you feel?',(745,458),(780,1100))+say('…I only found\nout now.',(318,590),(360,1110)),
'5':f'''<img class=ph src="file:///home/claude/p13/lean.png"><div class=eg></div><div class=brand><img src="file://{K}assets/logo.png">TAROT BY CHARU</div><div class=q>Should you say something?</div><div class=h>Ask Charu.</div><div class=s>So that you know. Just for yourself.</div><div class=cta style="transform:translateX(-50%)">Call or WhatsApp 99108 40042</div><div class=esay style="top:838px;left:66px;font-size:42px">Send this to the friend<br>who packs for two.</div>'''}
js='''()=>{document.querySelectorAll('.bw').forEach(w=>{const e=w.querySelector('.say'),svg=w.querySelector('svg'),r=e.getBoundingClientRect();
const cx=r.left+r.width/2,cy=r.top+r.height/2,tx=+w.dataset.tx,ty=+w.dataset.ty,dx=tx-cx,dy=ty-cy,d=Math.hypot(dx,dy)||1,ux=dx/d,uy=dy/d;
const hw=r.width/2-24,hh=r.height/2-6,s=Math.min(hw/Math.max(1e-6,Math.abs(ux)),hh/Math.max(1e-6,Math.abs(uy)));
const ex=cx+ux*s,ey=cy+uy*s,len=Math.max(0,Math.min(80,d-s-12)),nx=-uy,ny=ux,bx=ex-ux*14,by=ey-uy*14,HW=18;
svg.innerHTML=`<polygon points="${bx+nx*HW},${by+ny*HW} ${bx-nx*HW},${by-ny*HW} ${ex+ux*len},${ey+uy*len}"/>`});
return [...document.querySelectorAll('.say,.msg,.cta,.esay')].map(e=>{const r=e.getBoundingClientRect();return [e.innerText.slice(0,18).replace(/\\n/g,' '),r.left|0,r.top|0,r.right|0,r.bottom|0].join(' ')})}'''
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport=dict(width=1080,height=1920))
    for k,h in fr.items():
        open('x.html','w').write(f'<style>{css}{CARD}</style><body>{h}'); g.goto('file:///home/claude/p13/x.html'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300)
        bx=g.evaluate(js); g.screenshot(path=f'o{k}.png'); print(k,bx)
        for z in bx:
            l,t,r,bb=map(int,z.split()[-4:]); 
            if l<65 or r>1015 or t<270 or bb>1250: print('  OUTSIDE',z)
        print('  fonts',g.evaluate("[...document.fonts].filter(f=>f.status=='loaded').map(f=>f.family).join(',')"))
    b.close()
