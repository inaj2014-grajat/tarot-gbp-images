# Meera is cut out of Flow's lean-in picture and set lower, so the button above her stays clear. The room and the Flow mark are the untouched base picture.
import cv2,numpy as np
b,l=cv2.imread('base.png'),cv2.imread('lean0.png'); H,W=b.shape[:2]; print(b.shape)
d=cv2.GaussianBlur(np.abs(b.astype(int)-l).max(2).astype('uint8'),(3,3),0); m=(d>14).astype('uint8'); m[:,int(W*.5):]=0
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),'uint8')); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(13,13)))
n,L,st,_=cv2.connectedComponentsWithStats(m); m=(L==1+int(np.argmax(st[1:,4]))).astype('uint8')
k,I,s2,_=cv2.connectedComponentsWithStats(1-m)
for q in range(1,k):
    if s2[q,4]<1500: m[I==q]=1
m=cv2.erode(m,cv2.getStructuringElement(2,(5,5)))                               # she was drawn on a cream wall; no pale fringe on the brown counter
ec=m.copy(); m0=m; l=l.copy(); k2=cv2.erode(m,np.ones((3,3),'uint8')); ring=(m>0)&(k2==0); nb=cv2.erode(l,np.ones((5,5),'uint8')); l[ring]=(l[ring]*.35+nb[ring]*.65).astype('uint8')
a=cv2.GaussianBlur(m*255,(3,3),0); S=215
M=np.float32([[1,0,0],[0,1,S]]); l2=cv2.warpAffine(l,M,(W,H),borderMode=1); a2=cv2.warpAffine(a,M,(W,H))
cv2.imwrite('end-mask.png',a2); a2=a2[...,None]/255; o=(l2*a2+b*(1-a2)).round().astype('uint8'); cv2.imwrite('lean.png',o)
x,y=int(W*.79),int(H*.87); print('mark changed px:',int((np.abs(o[y-60:y+90,x:x+110].astype(int)-b[y-60:y+90,x:x+110])>0).sum()))
cv2.imwrite('cut.png',(l*(m[...,None])+np.array([255,0,255])*(1-m[...,None])).astype('uint8'))
