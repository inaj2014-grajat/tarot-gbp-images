import cv2, numpy as np
W,H=440,800
for n in "back death tower star world".split():
    im=cv2.imread(f"src/{n}.png")
    m=((im[:,:,2].astype(int)<110)&(im[:,:,1]<60)).astype('uint8')*255
    if n in('tower','star'): m[:, :430 if n=='tower' else 390]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25)))
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)
    p=cv2.boxPoints(cv2.minAreaRect(c)); s=p.sum(1); d=p[:,1]-p[:,0]
    q=np.float32([p[s.argmin()],p[d.argmin()],p[s.argmax()],p[d.argmax()]])
    o=cv2.warpPerspective(im,cv2.getPerspectiveTransform(q,np.float32([[0,0],[W,0],[W,H],[0,H]])),(W,H),flags=cv2.INTER_LANCZOS4)
    a=np.zeros((H*4,W*4),'uint8'); r=46*4; i=5*4
    cv2.rectangle(a,(i+r,i),(W*4-i-r,H*4-i),255,-1); cv2.rectangle(a,(i,i+r),(W*4-i,H*4-i-r),255,-1)
    for x in(i+r,W*4-i-r):
        for y in(i+r,H*4-i-r): cv2.circle(a,(x,y),r,255,-1)
    a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f"{n}.png",np.dstack([o,a])); print(n,q.round().tolist())
