# Tara's cutout for the end card: picture difference, closed with GrabCut, because dark hair sits on a dark wall
import numpy as np,cv2
a,b=[cv2.imread(f) for f in ('end-base.png','end-lean.png')]
d=cv2.GaussianBlur(np.abs(a.astype(int)-b.astype(int)).max(2).astype(np.uint8),(5,5),0)
m=(d>28).astype(np.uint8); m[:,640:]=0; m[:950]=0
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
k,l,s,_=cv2.connectedComponentsWithStats(m); m=(l==1+s[1:,4].argmax()).astype(np.uint8)
g=np.full(m.shape,cv2.GC_BGD,np.uint8); g[cv2.dilate(m,np.ones((31,31),np.uint8))>0]=cv2.GC_PR_BGD; g[m>0]=cv2.GC_PR_FGD; g[cv2.erode(m,np.ones((25,25),np.uint8))>0]=cv2.GC_FGD
cv2.grabCut(b,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
o=((g==1)|(g==3)).astype(np.uint8); c,_=cv2.findContours(o,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(c,key=cv2.contourArea); o[:]=0; cv2.drawContours(o,[c],-1,1,-1)
o=cv2.GaussianBlur(o.astype(np.float32),(5,5),0); cv2.imwrite('who-mask.png',(o*255).astype(np.uint8))
v=(b*o[:,:,None]+np.array([200,60,200])*(1-o[:,:,None])).astype(np.uint8); cv2.imwrite('whochk.jpg',np.hstack([cv2.resize(x[850:],None,fx=.5,fy=.5) for x in (v,a,b)]))
