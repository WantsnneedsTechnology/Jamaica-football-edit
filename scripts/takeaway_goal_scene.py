import numpy as np, cv2, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=1280,720,30,10.0
def sm(x): x=min(max(x,0),1); return x*x*(3-2*x)
def K(t,keys):
    if t<=keys[0][0]: return np.array(keys[0][1],float)
    for (t0,a),(t1,b) in zip(keys,keys[1:]):
        if t<=t1: u=(t-t0)/(t1-t0); return np.array(a,float)*(1-u)+np.array(b,float)*u
    return np.array(keys[-1][1],float)
# ---- script (metres; goal line y=0 centred x=0, attacking toward -y; screen-right = +x)
WK=[(0,(-19,28.5)),(2.6,(-14.0,22.8)),(3.3,(-10.8,19.5)),(4.9,(-9.0,12.8)),(5.25,(-8.8,12.9)),(5.6,(-8.3,12.4)),(6.3,(-7.4,13.4)),(7.4,(-3.5,18)),(8,(-1,20))]
DK=[(0,(-12,27)),(2.6,(-13.0,21.6)),(3.4,(-12.4,20.0)),(8,(-12.4,20.0))]
SK=[(0,(-5,18)),(3.3,(-5.5,16.5)),(4.0,(-5,15.5)),(4.9,(-3.5,13)),(6.0,(-2.5,10.5)),(6.6,(-2.2,10.2)),(7.4,(-3,14)),(8,(-2,19))]
KK=[(0,(0.5,1.0)),(4.9,(-0.4,0.9))]
def keeper(t):
    # returns hip xy, hipz, lean angle
    if t<5.35: return np.array([K(t,KK)[0],0.9]),0.95,0.0
    u=sm((t-5.35)/0.65); x=-0.4+(-1.45)*u; hz=0.95+0.1*math.sin(u*math.pi)
    a=u*math.radians(72)
    if t>6.0:
        v=sm((t-6.0)/0.4); x=-1.85-0.7*v; hz=0.95*(1-v)+0.28*v; a=math.radians(72)+v*math.radians(14)
    return np.array([x,0.9]),hz,a
def attached(t):
    p=K(t,WK); p2=K(t+0.05,WK); d=p2-p; d=d/(np.linalg.norm(d)+1e-6)
    ph=np.linalg.norm(p-K(0,WK))*2*math.pi/2.2
    return p+d*(0.75+0.3*math.sin(2*ph)),0.11+0.05*abs(math.sin(2*ph))
def ballpos(t):
    if t<3.3: b,z=attached(t); return np.array([b[0],b[1],z])
    if t<4.0:
        a=attached(3.3)[0]; s=K(4.0,SK)+np.array([0.3,0.3]); u=(t-3.3)/0.7; p=a*(1-u)+s*u; return np.array([p[0],p[1],0.11])
    if t<5.25:
        a=K(4.0,SK)+np.array([0.3,0.3]); e=np.array([-8.5,12.4]); u=(t-4.0)/1.25; u=1-(1-u)**2; p=a*(1-u)+e*u; return np.array([p[0],p[1],0.11])
    if t<6.05:
        u=(t-5.25)/0.8; a=np.array([-8.5,12.4]); e=np.array([-3.0,0.0]); p=a*(1-u)+e*u; return np.array([p[0],p[1],0.11+1.69*u+2.4*u*(1-u)])
    if t<6.5:
        u=(t-6.05)/0.45; return np.array([-3.0-0.2*u,-1.9*u,1.8-0.5*u])
    u=min((t-6.5)/0.8,1); return np.array([-3.2,-1.9,1.3*(1-u*u)+0.11+0.0])
# ---- camera
def cam(t,replay=False):
    if replay: C=np.array([-10.0,19.0,6.0]); T=np.array([-1.0,0.0,1.0]); F=1100
    else:
        k=sm(t/6.0); k=sm(t/5.5); C=np.array([-13.,40,15])*(1-k)+np.array([-7.,31,11])*k; T=np.array([-11.,19,0])*(1-k)+np.array([-6.,7,0])*k; F=1050+250*k
    fw=T-C; fw/=np.linalg.norm(fw); right=np.array([1.0,0,0]); up=np.cross(fw,right); up/=np.linalg.norm(up)
    return C,fw,right,up,F
class Cam:
    def __init__(s,*a): s.C,s.fw,s.r,s.u,s.F=a
    def P(s,X,Y,Z):
        rel=np.array([X,Y,Z],float)-s.C; d=rel@s.fw
        if d<0.5: d=0.5
        f=s.F/d; return (W/2+(rel@s.r)*f, H*0.50-(rel@s.u)*f, f)
def line3(img,cm,pts,col,wm=0.12,aa=True):
    q=[cm.P(*p) for p in pts]
    for a,b in zip(q,q[1:]):
        cv2.line(img,(int(a[0]),int(a[1])),(int(b[0]),int(b[1])),col,min(14,max(1,int(wm*(a[2]+b[2])/2))),cv2.LINE_AA)
def pitch(img,cm,t):
    img[:]=(235,200,150)  # sky BGR
    hor=int(cm.P(0,-90,0)[1])
    cv2.rectangle(img,(0,0),(W,max(hor,0)),(225,190,140),-1)
    img[max(hor,0):]=(40,120,30)
    for i,y0 in enumerate(range(-60,60,6)):
        if y0+6>56: continue
        col=(48,150,38) if i%2==0 else (40,128,30)
        poly=np.array([cm.P(x,y,0)[:2] for x,y in [(-70,y0),(70,y0),(70,y0+6),(-70,y0+6)]],np.int32)
        cv2.fillConvexPoly(img,poly,col)
    wh=(245,245,245)
    line3(img,cm,[(-34,0,0),(34,0,0)],wh)
    for x in (-34,34): line3(img,cm,[(x,0,0),(x,30,0)],wh)
    line3(img,cm,[(-9.16,0,0),(-9.16,5.5,0),(9.16,5.5,0),(9.16,0,0)],wh)
    line3(img,cm,[(-20.16,0,0),(-20.16,16.5,0),(20.16,16.5,0),(20.16,0,0)],wh)
    arc=[(9.15*math.cos(a),11+9.15*math.sin(a),0) for a in np.linspace(math.radians(37),math.radians(143),24)]
    line3(img,cm,arc,wh)
def goal(img,cm,t,front):
    wh=(250,250,250); xL,xR,h=-3.66,3.66,2.44; d=2.0
    bump=0; 
    if t>6.05: bump=0.5*math.exp(-(t-6.05)*2.5)*math.sin((t-6.05)*14)
    def back(x,z): 
        dd=math.exp(-((x+3.2)**2+(z-1.3)**2)/1.5); return (x,-d-bump*dd,z)
    col=(215,215,215)
    if not front:
        for x in np.linspace(xL,xR,16): line3(img,cm,[back(x,0)]+[back(x,z) for z in np.linspace(0,2.2,6)],col,0.015)
        for z in np.linspace(0,2.2,8): line3(img,cm,[back(x,z) for x in np.linspace(xL,xR,16)],col,0.015)
        for x in (xL,xR):
            for z in np.linspace(0,2.4,6): line3(img,cm,[(x,0,z),back(x,min(z,2.2))],col,0.015)
        for x in np.linspace(xL,xR,12): line3(img,cm,[(x,0,h),back(x,2.2)],col,0.015)
    else:
        line3(img,cm,[(xL,0,0),(xL,0,h),(xR,0,h),(xR,0,0)],wh,0.14)
def fig(img,cm,pos,h,phase,kit,pose=None,amp=1.0,kick=0.0,arms=None):
    pose=pose or {}
    x,y=pos; d=np.array([math.cos(h),math.sin(h)]); sd=np.array([-d[1],d[0]])
    hipz=pose.get('hipz',0.95); a=pose.get('a',0.0); ld=np.array(pose.get('ld',d))
    hip=np.array([x,y,hipz]); st=0.62
    sh=hip+np.array([ld[0]*math.sin(a)*st,ld[1]*math.sin(a)*st,math.cos(a)*st])
    hd=sh+np.array([ld[0]*math.sin(a)*0.26,ld[1]*math.sin(a)*0.26,math.cos(a)*0.26])
    shirt,shorts,sock,skin,hair=kit
    def px(p): q=cm.P(*p); return (int(q[0]),int(q[1])),q[2]
    # shadow
    s0,f=px((x,y,0)); cv2.ellipse(img,s0,(int(0.45*f),int(0.14*f)),0,0,360,(25,80,20),-1,cv2.LINE_AA)
    def limb(p1,p2,wm,col):
        a1,f1=px(p1); a2,f2=px(p2); w=max(2,int(wm*(f1+f2)/2)); cv2.line(img,a1,a2,col,w,cv2.LINE_AA); cv2.circle(img,a1,w//2,col,-1,cv2.LINE_AA); cv2.circle(img,a2,w//2,col,-1,cv2.LINE_AA)
    legs=[]
    for s in (1,-1):
        hj=hip+np.array([sd[0]*s*0.11,sd[1]*s*0.11,0]); 
        if pose.get('legs')=='slide':
            ft=hj+np.array([ld[0]*-0.0,ld[1]*-0.0,0]); dirf=-ld
            ft=hj+np.array([dirf[0]*0.85,dirf[1]*0.85,-hipz+0.08]); kn=(hj+ft)/2+np.array([0,0,0.05])
        elif pose.get('legs')=='dive':
            dirf=-ld; ft=hj+np.array([dirf[0]*0.7+0.0,dirf[1]*0.7,-0.35*s*0.0-0.1]); ft[2]=max(0.05,hipz-0.35); kn=(hj+ft)/2+np.array([0,0,-0.1*s])
        else:
            sw=math.sin(phase+(0 if s>0 else math.pi))*amp
            kk=kick if s>0 else 0
            ang=sw*0.7 if kk==0 else kk*1.1
            ft=np.array([x+d[0]*ang*0.55+sd[0]*s*0.11,y+d[1]*ang*0.55+sd[1]*s*0.11,max(0.0,(-math.cos(phase+(0 if s>0 else math.pi)))*0.18*amp if kk==0 else 0.12*(1-abs(kk)))])
            kn=(hj+ft)/2+np.array([d[0]*0.1*(abs(ang)),d[1]*0.1*abs(ang),0.04])
        legs.append((hj,kn,ft))
    for hj,kn,ft in sorted(legs,key=lambda L:-L[2][1]*0): 
        limb(hj,kn,0.17,shorts); limb(kn,ft,0.12,sock); fa,ff=px(ft); cv2.circle(img,fa,max(3,int(0.1*ff)),(30,30,30),-1,cv2.LINE_AA)
    limb(hip,sh,0.40,shirt)
    for s in (1,-1):
        sj=sh+np.array([sd[0]*s*0.2,sd[1]*s*0.2,-0.04])
        mode=arms or 'run'
        if mode=='up': hn=sj+np.array([sd[0]*s*0.15,sd[1]*s*0.15,0.6])
        elif mode=='dive': hn=sj+np.array([ld[0]*0.55,ld[1]*0.55,0.25]); 
        else:
            sw=-math.sin(phase+(0 if s>0 else math.pi))*amp; hn=sj+np.array([d[0]*sw*0.3,d[1]*sw*0.3,-0.5])
        el=(sj+hn)/2
        limb(sj,el,0.12,shirt); limb(el,hn,0.1,skin)
    hp,fh=px(hd); r=max(3,int(0.13*fh)); cv2.circle(img,hp,r,skin,-1,cv2.LINE_AA); cv2.ellipse(img,(hp[0],hp[1]-int(r*0.25)),(r,int(r*0.85)),0,180,360,hair,-1,cv2.LINE_AA)
BLUE=((200,90,30),(240,240,240),(200,90,30),(70,110,160),(20,20,20))
RED=((40,40,210),(40,40,160),(40,40,210),(80,120,170),(20,20,20))
KEEP=((0,215,255),(30,30,30),(0,215,255),(90,130,175),(20,20,20))
def heading(keys,t,default=-math.pi/2):
    p=K(t,keys); q=K(t+0.08,keys); d=q-p
    if np.linalg.norm(d)<1e-3: d=K(t,keys)-K(t-0.08,keys)
    return math.atan2(d[1],d[0]) if np.linalg.norm(d)>1e-3 else default
def phase_of(keys,t): 
    n=int(t*30)+1; ps=[K(i/30,keys) for i in range(0,n)]
    dist=sum(np.linalg.norm(b-a) for a,b in zip(ps,ps[1:])); return dist*2*math.pi/2.2
def draw_frame(t_real):
    replay=t_real>=7.4
    t=t_real if not replay else 5.0+(t_real-7.4)*0.5
    img=np.zeros((H,W,3),np.uint8); cm=Cam(*cam(t_real,replay))
    pitch(img,cm,t); goal(img,cm,t,False)
    ents=[]
    ball=ballpos(t)
    # players
    wp=K(t,WK); hw=heading(WK,t); phw=phase_of(WK,t); kick=0.0
    if 3.15<t<3.5: kick=-1+2*sm((t-3.15)/0.3)*1.0 if t>3.15 else 0
    if 5.0<t<5.55: kick=(-1+2*sm((t-5.0)/0.3)) if t<5.3 else 1-2*sm((t-5.3)/0.25)
    if 5.0<t<5.55: hw=math.atan2(-wp[1]+0.0,(-3.0-wp[0]))
    wpose=None; warm=None; wamp=1.0
    if t>6.3: warm='up'
    if 5.0<t<5.6: wamp=0.2
    ents.append(('W',wp[1],lambda: fig(img,cm,wp,hw,phw,BLUE,wpose,wamp,kick,warm)))
    sp=K(t,SK); hs=heading(SK,t); phs=phase_of(SK,t); sarm='up' if t>6.3 else None
    ents.append(('S',sp[1],lambda: fig(img,cm,sp,hs,phs,BLUE,None,0.8 if 4.0<t<4.9 else 1.0,0.0,sarm)))
    dp=K(t,DK); 
    if t<2.6: ents.append(('D',dp[1],lambda: fig(img,cm,dp,heading(DK,t),phase_of(DK,t),RED)))
    elif t<3.4+1.6:
        u=sm((t-2.6)/0.5); down=1.0 if t<4.6 else 1-sm((t-4.6)/0.6)
        al=math.radians(80)*u*down
        ents.append(('D',dp[1],lambda: fig(img,cm,dp,math.atan2(-0.3,0.6),0,RED,{'hipz':0.95-0.65*u*down,'a':al,'ld':(-0.6*1,0.3),'legs':'slide' if down>0.3 else None},1.0,0.0,'up' if False else None)))
    else: ents.append(('D',dp[1],lambda: fig(img,cm,dp,math.atan2(1,0.3),0,RED,None,0.0)))
    kh,kz,ka=keeper(t)
    kph=math.radians(0)
    if ka>0.1: kp={'hipz':kz,'a':ka,'ld':(-1,0),'legs':'dive'}
    else: kp=None
    ents.append(('K',kh[1],lambda: fig(img,cm,kh,math.pi/2,0,KEEP,kp,0.0,0,'dive' if ka>0.1 else 'up' if False else None)))
    for n,y,fn in sorted(ents,key=lambda e:e[1]): fn()
    # ball + trail
    for k in range(8,0,-1):
        tb=ballpos(max(0,t-k*0.03)); p=cm.P(*tb); 
        if t>5.25 and t<6.6 or (3.3<t<4.0): cv2.circle(img,(int(p[0]),int(p[1])),max(2,int(0.07*p[2]*(1-k/10))),(0,215,255),-1,cv2.LINE_AA)
    g=cm.P(ball[0],ball[1],0); cv2.ellipse(img,(int(g[0]),int(g[1])),(int(0.14*g[2]),int(0.05*g[2])),0,0,360,(25,80,20),-1,cv2.LINE_AA)
    p=cm.P(*ball); r=max(3,int(0.12*p[2])); cv2.circle(img,(int(p[0]),int(p[1])),r,(250,250,250),-1,cv2.LINE_AA); cv2.circle(img,(int(p[0]),int(p[1])),r,(40,40,40),1,cv2.LINE_AA)
    # net front over ball
    goal(img,cm,t,True)
    ov=img.copy(); 
    return img,t,replay
def captions(img,t_real,t,replay):
    im=Image.fromarray(img[:,:,::-1]); dr=ImageDraw.Draw(im,'RGBA')
    fb='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    def box(txt,size,y,fill=(15,15,15,200),col=(255,255,255)):
        f=ImageFont.truetype(fb,size); w=dr.textlength(txt,font=f); x=(W-w)/2
        dr.rounded_rectangle((x-24,y-10,x+w+24,y+size+16),14,fill=fill); dr.text((x,y),txt,font=f,fill=col)
    if replay: box('REPLAY  (SLOW MOTION)',40,30,(0,0,0,190),(255,215,0))
    else:
        for a,b,txt in [(0.3,2.5,'1. DRIBBLE'),(2.6,3.4,'2. BEATS THE DEFENDER'),(3.3,4.95,'3. ONE-TWO WITH THE STRIKER'),(5.2,6.1,'4. SHOT TO THE LEFT'),(6.1,7.4,'')]:
            if a<=t_real<b and txt: box(txt,38,30)
        if 5.5<=t_real<6.5: box('KEEPER DIVES... NOT ENOUGH',34,100,(0,0,0,190),(0,215,255))
        if 6.1<=t_real<7.4: 
            s=1+0.15*math.sin((t_real-6.1)*8)*math.exp(-(t_real-6.1)*2); box('GOAL!',int(120*s),170,(0,0,0,0),(255,215,0))
    box('Random scene: an invented example, not a real match',20,682,(0,0,0,120),(220,220,220)) if t_real<0.8 or t_real>9.2 else None
    return np.array(im)[:,:,::-1]
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='test':
        fr=[float(x) for x in sys.argv[2:]]; ims=[]
        for tt in fr:
            img,t,rp=draw_frame(tt); img=captions(img,tt,t,rp); ims.append(cv2.resize(img,(640,360)))
            cv2.putText(ims[-1],f'{tt}',(8,350),0,0.6,(0,0,255),2)
        while len(ims)%2: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite('test.jpg',np.vstack([np.hstack(ims[i:i+2]) for i in range(0,len(ims),2)])); sys.exit()
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','22','-preset','veryfast','goal.mp4'],stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)):
        tt=i/FPS; img,t,rp=draw_frame(tt); img=captions(img,tt,t,rp)
        if abs(tt-7.4)<0.12: img=cv2.addWeighted(img,1-0.6*(1-abs(tt-7.4)/0.12),np.full_like(img,255),0.6*(1-abs(tt-7.4)/0.12),0)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
