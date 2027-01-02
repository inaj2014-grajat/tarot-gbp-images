# Mummy is cut out of Flow's teal picture (made from shot 4, so it is the same face) and set on the untouched base picture; the Flow mark in base.png is never covered.
import cv2,numpy as np
b=cv2.imread('base.png'); l=cv2.imread('mum.png'); H,W=b.shape[:2]; assert l.shape==b.shape,(l.shape,b.shape)
lab=cv2.cvtColor(l,cv2.COLOR_BGR2LAB).astype(int); bg=np.median(lab[20:400,W//2:].reshape(-1,3),0)
d=np.sqrt((((lab-bg)*[.5,1,1])**2).sum(2)); m=(d>14).astype('uint8'); m[:,int(W*.62):]=0
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),'uint8')); n,L,st,_=cv2.connectedComponentsWithStats(m); m=(L==1+int(np.argmax(st[1:,4]))).astype('uint8')
k,I,s2,_=cv2.connectedComponentsWithStats(1-m)
for q in range(1,k):
    if s2[q,4]<250: m[I==q]=1
e=cv2.erode(m,cv2.getStructuringElement(2,(7,7)))
# edge pixels still carry a little teal: take their colour from just inside the drawing
inner=cv2.erode(m,cv2.getStructuringElement(2,(9,9))); ring=(m>0)&(inner==0); teal=ring&((l[...,0].astype(int)-l[...,2])>-6)
l=cv2.inpaint(l,(teal|((m==0)&(cv2.dilate(m,np.ones((7,7)))>0))).astype('uint8'),4,cv2.INPAINT_TELEA)
# same light on her skin as in shot 4
s4=cv2.imread('s4.png'); F=lambda p,x,y: np.median(p[y-7:y+7,x-7:x+7].reshape(-1,3),0); k=(lambda g:1+(g-1)*.9)(F(s4,290,672)/F(l,300,632)); assert .8<k.min() and k.max()<1.15,k; print('forehead',F(s4,290,672),F(l,300,632),'gain',k.round(3)); l=np.clip(l*k,0,255).astype('uint8')
near=cv2.dilate((m==0).astype('uint8'),np.ones((41,41)))>0; c=l.astype(int); sp=near&((c[...,0]>c[...,2]+2)|(c[...,1]>c[...,2]+2)); l[sp]=np.repeat(c[...,2][sp][:,None],3,1)   # no teal left at the edge
a=cv2.GaussianBlur(e*255,(3,3),0); S=130
M=np.float32([[1,0,0],[0,1,S]]); l2=cv2.warpAffine(l,M,(W,H),borderMode=1); a2=cv2.warpAffine(a,M,(W,H)); cv2.imwrite('end-mask.png',a2)
a2=a2[...,None]/255; o=(l2*a2+b*(1-a2)).round().astype('uint8'); cv2.imwrite('lean.png',o)
x,y=int(W*.79),int(H*.87); print('mark changed px:',int((np.abs(o[y-60:y+90,x:x+110].astype(int)-b[y-60:y+90,x:x+110])>0).sum()))
