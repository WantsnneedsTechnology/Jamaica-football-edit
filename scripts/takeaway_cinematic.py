import numpy as np, cv2, math, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
import takeaway_goal_scene as G
from takeaway_goal_scene import sm, K, fig
W,H,FPS,DUR=1280,720,30,10.0
GREEN=((45,165,40),(245,245,245),(45,165,40),(70,110,160),(20,20,20))
BLUEK=((205,85,25),(245,245,245),(205,85,25),(70,110,160),(20,20,20))
KEEP=G.KEEP
class Cam2:
    def __init__(s,C,T,F):
        s.C=np.array(C,float); T=np.array(T,float); s.F=F
        s.fw=(T-s.C); s.fw/=np.linalg.norm(s.fw)
        r=np.cross([0,0,1.0],s.fw); s.r=r/np.linalg.norm(r); s.u=np.cross(s.fw,s.r)
    def cs(s,p): rel=np.array(p,float)-s.C; return np.array([rel@s.r,rel@s.u,rel@s.fw])
    def proj(s,c): f=s.F/c[2]; return (W/2+c[0]*f, H*0.5-c[1]*f, f)
    def P(s,X,Y,Z):
        c=s.cs((X,Y,Z)); c[2]=max(c[2],0.4); return s.proj(c)
def clip_seg(a,b,n=0.4):
    if a[2]<n and b[2]<n: return None
    if a[2]<n: t=(n-a[2])/(b[2]-a[2]); a=a+(b-a)*t
    elif b[2]<n: t=(n-a[2])/(b[2]-a[2]); b=a+(b-a)*t
    return a,b
def line(img,cm,pts,col,wm=0.12,maxw=12):
    cs=[cm.cs(p) for p in pts]
    for a,b in zip(cs,cs[1:]):
        r=clip_seg(a,b)
        if not r: continue
        pa,pb=cm.proj(r[0]),cm.proj(r[1]); w=min(maxw,max(1,int(wm*(pa[2]+pb[2])/2)))
        if abs(pa[0])>1e5 or abs(pa[1])>1e5 or abs(pb[0])>1e5 or abs(pb[1])>1e5: continue
        cv2.line(img,(int(pa[0]),int(pa[1])),(int(pb[0]),int(pb[1])),col,w,cv2.LINE_AA)
def clip_poly(cs,n=0.4):
    out=[]
    for i in range(len(cs)):
        a,b=cs[i],cs[(i+1)%len(cs)]; ina,inb=a[2]>=n,b[2]>=n
        if ina: out.append(a)
        if ina!=inb: t=(n-a[2])/(b[2]-a[2]); out.append(a+(b-a)*t)
    return out
def mix(a,b,m): return tuple(int(a[i]*(1-m)+b[i]*m) for i in range(3))
def pitch(img,cm,m):
    img[:]=mix((235,200,150),(70,30,10),m)
    ca=mix((48,150,38),(175,75,20),m); cb=mix((40,128,30),(150,60,12),m)
    for i,y0 in enumerate(range(-30,70,6)):
        cs=clip_poly([cm.cs(p) for p in [(-60,y0,0),(60,y0,0),(60,y0+6,0),(-60,y0+6,0)]])
        if len(cs)<3: continue
        pts=np.array([cm.proj(c)[:2] for c in cs],np.int64)
        if np.abs(pts).max()>1e6: continue
        cv2.fillConvexPoly(img,pts.astype(np.int32),ca if i%2==0 else cb)
    wh=(245,245,245)
    L=lambda p,w=0.12: line(img,cm,p,wh,w,9)
    L([(-34,0,0),(34,0,0)]); L([(-34,0,0),(-34,30,0)]); L([(34,0,0),(34,30,0)])
    L([(-9.16,0,0),(-9.16,5.5,0),(9.16,5.5,0),(9.16,0,0)])
    L([(-20.16,0,0),(-20.16,16.5,0),(20.16,16.5,0),(20.16,0,0)])
    L([(9.15*math.cos(a),11+9.15*math.sin(a),0) for a in np.linspace(math.radians(37),math.radians(143),24)])
    L([(-34,30,0),(34,30,0)])
# --- world script (tau = game time)
def ssub(t,a,b): return sm((t-a)/(b-a))
def S_pos(t): return K(t,[(0,(-9.5,19.8)),(1.2,(-5.5,15.9)),(1.4,(-5.3,15.6)),(3.0,(-4.8,14.2)),(4.4,(-3,11))])
def A_pos(t): return K(t,[(0,(9,20)),(1.4,(5.0,14.5)),(3.0,(0.5,8)),(4.4,(-1.5,6))])
DEF=[[(0,(-2,15)),(1.4,(-2.4,13.4)),(1.7,(-3.0,13.9)),(2.3,(-3.2,13.9)),(4.4,(-3.2,13.9))],
     [(0,(5,12)),(1.4,(3.2,10.6)),(3.0,(2.4,9.8)),(4.4,(2.4,9.8))],
     [(0,(-10,12)),(1.4,(-9.0,10.2)),(4.4,(-8.0,9.6))],
     [(0,(10,14)),(1.4,(7.6,12.6)),(4.4,(6.5,11.6))]]
SHOT_A=np.array([-5.0,14.9]); TARGET=np.array([-3.3,0.0,2.2])
def ball(t):
    if t<1.2: u=t/1.2; p=np.array([-7,18.0])*(1-u)+SHOT_A*u; return np.array([p[0],p[1],0.11])
    if t<1.62: return np.array([SHOT_A[0],SHOT_A[1],0.11])
    if t<2.37:
        u=(t-1.62)/0.75; p=SHOT_A*(1-u)+TARGET[:2]*u; return np.array([p[0],p[1],0.11+(TARGET[2]-0.11)*u+1.2*4*u*(1-u)*0.5])
    if t<2.8: u=(t-2.37)/0.43; return np.array([-3.3-0.2*u,-1.9*u,2.2-0.7*u])
    u=min((t-2.8)/0.8,1); return np.array([-3.5,-1.9,1.5*(1-u*u)+0.11])
def keeper(t):
    s=t-1.7
    if s<0: return np.array([0.4,0.9]),0.95,0.0
    u=sm(s/0.7); x=0.4-2.6*u; hz=0.95+0.15*math.sin(u*math.pi); a=u*math.radians(72)
    if s>0.7: v=sm((s-0.7)/0.45); hz=0.95*(1-v)+0.28*v; a=math.radians(72)+v*math.radians(14)
    return np.array([x,0.9]),hz,a
def tau_of(t):
    if t<1.4: return t
    if t<5.6: return 1.4
    if t<7.6: return 1.4+(t-5.6)*0.9
    return 3.2+(t-7.6)*0.5
def mval(t): return sm((t-1.4)/1.0)*(1-sm((t-7.6)/1.0))
CK=[(0,(-8,34,9),(-3,6,1.5),1050),(1.4,(-7,33,9.2),(-3,6,1.5),1080),(2.4,(0,40,42),(0,10,0),1250),(3.0,(-24,14,5),(-4.5,9,1.2),1000),
    (3.7,(-24,6,5),(-4,8,1.2),1000),(4.1,(-4,27,21),(-4,8,0),1100),(4.7,(-4,25,20),(-4,7,0),1100),(5.1,(3.4,18.6,1.9),(-5,15.4,1.1),1500),
    (5.7,(3.2,18.4,1.9),(-5,15.4,1.1),1500),(6.1,(-13,22,5.5),(-3.5,6,1.6),1100),(7.2,(-12,21,5.5),(-3.5,5,1.6),1100),(7.6,(0,40,42),(0,10,0),1250),(8.6,(-8,34,9),(-3,6,1.5),1050),(10,(-7,33,9),(-3,6,1.5),1050)]
def camk(t):
    for (t0,c0,l0,f0),(t1,c1,l1,f1) in zip(CK,CK[1:]):
        if t<=t1:
            u=sm((t-t0)/(t1-t0)); return Cam2(np.array(c0)*(1-u)+np.array(c1)*u,np.array(l0)*(1-u)+np.array(l1)*u,f0*(1-u)+f1*u)
    return Cam2(CK[-1][1],CK[-1][2],CK[-1][3])
def runph(f,t):
    n=int(t*30)+1; ps=[f(i/30) for i in range(n)]; return sum(np.linalg.norm(b-a) for a,b in zip(ps,ps[1:]))*2*math.pi/2.2
def head(f,t):
    d=f(t+0.06)-f(t-0.06) if t>0.06 else f(t+0.06)-f(t)
    return math.atan2(d[1],d[0]) if np.linalg.norm(d)>1e-3 else None
def glowfig(img,cm,pos,col,k=1.0):
    a=cm.P(pos[0],pos[1],0.0); b=cm.P(pos[0],pos[1],1.8)
    lay=np.zeros(img.shape,np.uint8); cv2.line(lay,(int(a[0]),int(a[1])),(int(b[0]),int(b[1])),col,int(1.4*a[2]))
    lay=cv2.GaussianBlur(lay,(0,0),max(6,0.5*a[2])); img[:]=np.clip(img.astype(np.int32)+(lay*0.9*k).astype(np.int32),0,255).astype(np.uint8)
def render(t):
    tau=tau_of(t); m=mval(t); cm=camk(t)
    img=np.zeros((H,W,3),np.uint8); pitch(img,cm,m)
    G.goal(img,cm,tau+3.55,False)
    labels=[]
    ents=[]
    sp=S_pos(tau); hs=head(S_pos,tau) or -1.46; ph=runph(S_pos,tau)
    kick=0.0
    if tau<1.4: kick=0.0
    elif tau<1.65: kick=-1+2*sm((tau-1.4)/0.25)
    elif tau<2.0: kick=1-2*sm((tau-1.65)/0.35)
    if 1.2<=tau<1.4: kick=-sm((tau-1.2)/0.2)
    hs=-1.46 if tau>=1.2 else hs
    amp=0.3 if tau>=1.2 else 1.0
    if m>0.4 and t<7.4: glowfig(img,cm,sp,(40,220,255),min(1,m))
    ents.append((sp[1],lambda: fig(img,cm,sp,hs,ph,GREEN,None,amp,kick,None)))
    ap=A_pos(tau); ents.append((ap[1],lambda: fig(img,cm,ap,head(A_pos,tau) or -2.2,runph(A_pos,tau),GREEN,None,1.0,0,None)))
    for k,keys in enumerate(DEF):
        f=(lambda t_,keys=keys: K(t_,keys)); p=f(tau); h=head(f,tau)
        ents.append((p[1],(lambda p=p,h=h,f=f: fig(img,cm,p,h if h is not None else 1.0,runph(f,tau),BLUEK,None,0.8,0,None))))
    kh,kz,ka=keeper(tau)
    kp={'hipz':kz,'a':ka,'ld':(-1,0),'legs':'dive'} if ka>0.1 else None
    ents.append((kh[1],lambda: fig(img,cm,kh,math.pi/2,0,KEEP,kp,0.0,0,'dive' if ka>0.1 else None)))
    for y,fn in sorted(ents,key=lambda e:e[0]): fn()
    # trace
    b=ball(tau)
    if tau>=1.62 and t<8.4:
        pts=[ball(tt) for tt in np.linspace(1.62,min(tau,3.0),24)]
        pp=[tuple(p) for p in pts]
        for w,c in ((0.26,(30,120,160)),(0.15,(0,200,255)),(0.06,(230,250,255))): line(img,cm,pp,c,w,30)
    gp=cm.P(b[0],b[1],0); cv2.ellipse(img,(int(gp[0]),int(gp[1])),(max(1,int(0.14*gp[2])),max(1,int(0.05*gp[2]))),0,0,360,(25,80,20),-1,cv2.LINE_AA)
    p=cm.P(*b); r=max(3,int(0.13*p[2])); cv2.circle(img,(int(p[0]),int(p[1])),r,(250,250,250),-1,cv2.LINE_AA); cv2.circle(img,(int(p[0]),int(p[1])),r,(40,40,40),1,cv2.LINE_AA)
    G.goal(img,cm,tau+3.55,True)
    # distance line
    if 2.5<t<5.0:
        u=sm((t-2.5)/0.6); a=np.array([sp[0],sp[1],0.45]); e=np.array([-3.0,0.2,1.9])  # AIR line: ball height to target, not on the ground; q=a*(1-u)+e*u
        for w,c in ((0.34,(10,60,80)),(0.2,(0,215,255))): line(img,cm,[tuple(a),tuple(q)],c,w,26)
        for pt in (a,q): line(img,cm,[tuple(pt-[0.4,0,0]),tuple(pt+[0.4,0,0])],(0,215,255),0.16,20)
        if u>0.7: mid=(a+e)/2; pm=cm.P(mid[0],mid[1],0.4); labels.append((pm[0],pm[1],'~16 m',44,(0,215,255)))
    # target marker on goal (glow, no circle): soft glowing patch
    if 3.7<t<7.6:
        c=cm.P(*TARGET); lay=np.zeros(img.shape,np.uint8); cv2.circle(lay,(int(c[0]),int(c[1])),max(4,int(0.35*c[2])),(60,60,255),-1)
        lay=cv2.GaussianBlur(lay,(0,0),max(4,0.22*c[2])); k=sm((t-3.7)/0.4)*(0.75+0.25*math.sin(t*8)); img[:]=np.clip(img.astype(np.int32)+(lay*k).astype(np.int32),0,255).astype(np.uint8)
        labels.append((c[0],c[1]-max(34,0.6*c[2]),'TOP LEFT',30,(80,90,255)))
    return img,labels,tau,m
def overlay(img,labels,t,tau,m):
    im=Image.fromarray(img[:,:,::-1]); dr=ImageDraw.Draw(im,'RGBA'); fb='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    def box(txt,size,x,y,fill=(15,15,15,205),col=(255,255,255),center=True):
        f=ImageFont.truetype(fb,size); w=dr.textlength(txt,font=f); x0=x-w/2 if center else x
        dr.rounded_rectangle((x0-18,y-8,x0+w+18,y+size+14),12,fill=fill); dr.text((x0,y),txt,font=f,fill=col)
    for (x,y,txt,sz,col) in labels: box(txt,sz,x,y,(10,10,10,215),col[::-1])
    top=None
    for a,b,txt in [(0,1.4,'GAME: A SHOT IS ABOUT TO BE TAKEN'),(1.4,2.4,'PAUSE: TAKEAWAY OF THE SHOT'),(2.4,4.1,'LEFT VIEW: ABOUT 16 M FROM GOAL'),(4.1,5.0,'DRONE VIEW: AIMING FOR THE TOP LEFT'),(5.0,5.7,'RIGHT VIEW: SHOT POWER'),(5.7,7.4,'THE SHOT: INTO THE TOP LEFT CORNER'),(7.6,8.6,'BACK TO THE GAME')]:
        if a<=t<b: top=txt
    if top: box(top,30,W/2,24)
    if 4.9<=t<5.9:
        u=sm((t-4.9)/0.6); x0,y0=880,90; dr.rounded_rectangle((x0-14,y0-14,x0+360,y0+96),14,fill=(10,10,10,215))
        f=ImageFont.truetype(fb,26); dr.text((x0,y0-6),'~75 km/h (EST.)',font=f,fill=(255,215,0))
        dr.rounded_rectangle((x0,y0+44,x0+340,y0+70),8,fill=(60,60,60,255)); dr.rounded_rectangle((x0,y0+44,x0+340*u*75/110,y0+70),8,fill=(255,215,0,255))
    # no GOAL banner or celebration inside takeaways
    if 1.4<=t<2.0: dr.rectangle((W-110,100,W-96,140),fill=(255,255,255,230)); dr.rectangle((W-84,100,W-70,140),fill=(255,255,255,230))
    box('Replay mock-up of an invented goal. JC (blue) attack, Calabar (green) defend',18,W/2,684,(0,0,0,120),(225,225,225))
    return np.array(im)[:,:,::-1]
if __name__=='__main__':
    if sys.argv[1]=='test':
        ims=[]
        for tt in map(float,sys.argv[2:]):
            im,lb,tau,m=render(tt); im=overlay(im,lb,tt,tau,m); im=cv2.resize(im,(640,360)); cv2.putText(im,str(tt),(6,350),0,0.6,(0,0,255),2); ims.append(im)
        while len(ims)%2: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite('test2.jpg',np.vstack([np.hstack(ims[i:i+2]) for i in range(0,len(ims),2)]))
    else:
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','22','-preset','veryfast','takeaway.mp4'],stdin=subprocess.PIPE)
        for i in range(300):
            t=i/30; im,lb,tau,m=render(t); p.stdin.write(overlay(im,lb,t,tau,m).tobytes())
        p.stdin.close(); p.wait()
