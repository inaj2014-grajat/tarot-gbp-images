import glob,base64,io,re
from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright
K='/home/claude/repo/ig-kit/'
def still(k,DY):
    g=Image.open(k+'.png').resize((1072,1920),3); a=np.pad(np.array(g),((0,0),(4,4),(0,0)),'edge')
    if DY:                                                                          # the wall and door frame lines run on upwards at their own slant
        W=a.shape[1]; X=np.arange(W); top=[a[6][np.clip((X-1.62*(k)).round().astype(int),0,W-1)] for k in range(DY+6,0,-1)][:DY+6]; a=np.vstack([np.stack(top),a[6:1920-DY]])
    Image.fromarray(a).save(f'f-{k}.jpg',quality=95)
for k,d in dict(s1=110,s2=0,s3=0,s4=0).items(): still(k,d)
css=''.join(open(K+x).read() for x in('hfreel.css','hfreel_talk.css','hfreel_cormorant.css'))
css=re.sub(r'url\(assets/([^)]+?)\)',lambda m:f'url(file://{K}fonts/{m[1]})',css)
CARD='.msg.corm .mt{font-family:CormorantHead!important;letter-spacing:-2px!important;line-height:.86!important;white-space:nowrap}.msg.corm{padding:10px 20px 26px!important}.ph{top:96px!important;height:1936px!important}.eg{background:linear-gradient(to bottom,#0d0a08 0%,#0d0a08 30%,rgba(13,10,8,.9) 40%,rgba(13,10,8,.35) 46%,rgba(13,10,8,0) 51%)!important}.msg{transform:translateX(-50%)!important}'
def md(t): return ''.join(f'<span class=g>{p}</span>' if i%2 else p for i,p in enumerate(t.replace('\n','<br>').split('**')))
def say(t,b,tip,px=54): return f'<div class=bw data-tx={tip[0]} data-ty={tip[1]}><svg width=1080 height=1920></svg><div class=say style="left:{b[0]}px;top:{b[1]}px;font-size:{px}px">{md(t)}</div></div>'
def msg(fr,t,b,px,w=800,c=''): return f'<div class="msg {c}" style="left:{b[0]}px;top:{b[1]}px;width:{w}px"><div class=from>{fr}</div><div class=mt style="font-size:{px}px">{md(t)}</div></div>'
chip=f'<div class=chip><img src="file://{K}assets/logo.png">TAROT BY CHARU</div>'
pic=lambda k:f'<img class=pic src="file:///home/claude/p20/f-{k}.jpg">'+chip
fr={
'1':pic('s1')+msg('Meera','Why do I\nsmell **cake?**',(540,362),150,800,'big corm'),
'2':pic('s2')+say('It’s a candle.',(330,430),(330,660))+say('With flour\non your nose?',(745,560),(760,900)),
'3':pic('s3')+msg('Customer','40 boxes by Friday?',(540,362),56)+say('Forty boxes of what?',(735,604),(760,900),50),
'4':pic('s4')+say('But you have\na job.',(740,468),(770,900))+say('…I think I\nhave two.',(300,610),(340,900)),
'5':f'''<img class=ph src="file:///home/claude/p20/lean.png"><div class=eg></div><div class=brand><img src="file://{K}assets/logo.png">TAROT BY CHARU</div><div class=q>Should you start your own thing?</div><div class=h>Ask Charu.</div><div class=s>So that you know. Just for yourself.</div><div class=cta style="transform:translateX(-50%)">Call or WhatsApp 99108 40042</div><div class=esay style="top:838px;left:66px;font-size:42px">Send this to the friend<br>who bakes at 1 AM.</div>'''}
js='''()=>{document.querySelectorAll('.bw').forEach(w=>{const e=w.querySelector('.say'),svg=w.querySelector('svg'),r=e.getBoundingClientRect();
const cx=r.left+r.width/2,cy=r.top+r.height/2,tx=+w.dataset.tx,ty=+w.dataset.ty,dx=tx-cx,dy=ty-cy,d=Math.hypot(dx,dy)||1,ux=dx/d,uy=dy/d;
const hw=r.width/2-24,hh=r.height/2-6,s=Math.min(hw/Math.max(1e-6,Math.abs(ux)),hh/Math.max(1e-6,Math.abs(uy)));
const ex=cx+ux*s,ey=cy+uy*s,len=Math.max(0,Math.min(80,d-s-12)),nx=-uy,ny=ux,bx=ex-ux*14,by=ey-uy*14,HW=18;
svg.innerHTML=`<polygon points="${bx+nx*HW},${by+ny*HW} ${bx-nx*HW},${by-ny*HW} ${ex+ux*len},${ey+uy*len}"/>`});
return [...document.querySelectorAll('.say,.msg,.cta,.esay')].map(e=>{const r=e.getBoundingClientRect();return [e.innerText.slice(0,18).replace(/\\n/g,' '),r.left|0,r.top|0,r.right|0,r.bottom|0].join(' ')})}'''
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport=dict(width=1080,height=1920))
    for k,h in fr.items():
        open('x.html','w').write(f'<style>{css}{CARD}</style><body>{h}'); g.goto('file:///home/claude/p20/x.html'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300)
        bx=g.evaluate(js); g.screenshot(path=f'o{k}.png'); print(k,bx)
        for z in bx:
            l,t,r,bb=map(int,z.split()[-4:]); 
            if l<65 or r>1015 or t<270 or bb>1250: print('  OUTSIDE',z)
        print('  fonts',g.evaluate("[...document.fonts].filter(f=>f.status=='loaded').map(f=>f.family).join(',')"))
    b.close()
