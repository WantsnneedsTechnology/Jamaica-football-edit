import cv2,sys,numpy as np
c=cv2.VideoCapture(sys.argv[1]); c.set(0,0); prev=None; d=[];ts=[]
while True:
    ok,im=c.read()
    if not ok: break
    ts.append(c.get(cv2.CAP_PROP_POS_MSEC))
    g=cv2.cvtColor(cv2.resize(im,(480,270)),cv2.COLOR_BGR2GRAY)[20:200].astype(np.int16)
    if prev is not None: d.append(np.abs(g-prev).mean())
    prev=g
d=np.array(d); gaps=np.diff(ts)
# live play only: frames with some motion around them
mov=np.convolve(d,np.ones(15)/15,'same')>2
print('frames',len(ts),'dup share in moving parts %.1f%%'%(100*((d<0.35)&mov).sum()/mov.sum()),'gap median/p99/max ms',np.median(gaps),np.percentile(gaps,99),gaps.max())
