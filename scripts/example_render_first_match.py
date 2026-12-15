import cv2,numpy as np,math,subprocess,sys,json
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1920,1080,30
F=lambda s,w=900: ImageFont.truetype(f'fonts/package/files/barlow-condensed-latin-{w}-italic.woff',s)
YEL=(255,212,0);RED=(255,59,48);GRN=(18,145,62);NAVY=(26,42,112);WHITE=(255,255,255);INK=(8,12,14)
LIME=(70,255,120);CYAN=(63,216,255)
def load(n): return cv2.imread(f'fr/{n:05d}.jpg')
def clean(im):
    if im[780,1003].max()<60 and im[771,999].astype(int).sum()-im[780,1003].astype(int).sum()>90:
        roi=im[755:810,985:1032]; m=np.zeros(roi.shape[:2],np.uint8)
        cv2.fillPoly(m,[np.array([[999,768],[1018,788],[1016,791],[1011,791],[1014,796],[1006,798],[998,795]])-[985,755]],255)
        im[755:810,985:1032]=cv2.inpaint(roi,cv2.dilate(m,np.ones((5,5),np.uint8)),3,cv2.INPAINT_TELEA)
    return im
ease=lambda p:1-(1-min(max(p,0),1))**3
class L:
    def __init__(s): s.i=Image.new('RGBA',(W,H),(0,0,0,0)); s.d=ImageDraw.Draw(s.i)
    def onto(s,bgr):
        bb=s.i.getbbox()
        if not bb: return bgr
        x0,y0,x1,y1=bb; a=np.asarray(s.i.crop(bb)).astype(np.float32); al=a[...,3:]/255
        bgr[y0:y1,x0:x1]=(bgr[y0:y1,x0:x1]*(1-al)+a[...,2::-1]*al).astype(np.uint8); return bgr
def rgba(c,a=255): return (*c,int(a))
def ring(l,cx,cy,rx,col,p,t):
    ry=rx*0.36; end=360*ease(p); d=l.d
    d.ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=rgba(col,55*min(max(p,0),1)))
    for w,c in ((min(14,max(8,rx*.13))+6,(0,0,0,130)),(min(14,max(8,rx*.13)),rgba(col)),(2,(255,255,255,220))):
        d.arc([cx-rx,cy-ry,cx+rx,cy+ry],-90,-90+end,fill=c,width=int(w))
    for k in range(12):
        a=k*30+t*60
        d.arc([cx-rx*1.28,cy-ry*1.28,cx+rx*1.28,cy+ry*1.28],a,a+16*min(max(p,0),1),fill=rgba(col,200),width=4)
def pointer(l,x,y,name,col,p,t,size=40):
    y=y+math.sin(t*6)*5-(1-ease(p))*60; d=l.d; f=F(size,800)
    d.polygon([(x-18,y-24),(x+18,y-24),(x,y)],fill=rgba(col),outline=(0,0,0,255))
    w=d.textlength(name,font=f)+28
    d.rounded_rectangle([x-w/2,y-30-size-8,x+w/2,y-28],8,fill=rgba(INK,230),outline=rgba(col),width=3)
    d.text((x,y-32-size/2),name,font=f,fill=WHITE,anchor='mm')
def ball(d,x,y,r):
    d.ellipse([x-r,y-r,x+r,y+r],fill=WHITE,outline=(20,20,20),width=3)
    def pent(cx,cy,rr,rot): d.polygon([(cx+rr*math.cos(rot+k*2*math.pi/5),cy+rr*math.sin(rot+k*2*math.pi/5)) for k in range(5)],fill=(20,20,20))
    pent(x,y,r*.38,-math.pi/2)
    for k in range(5):
        a=-math.pi/2+k*2*math.pi/5+math.pi/5; pent(x+r*.82*math.cos(a),y+r*.82*math.sin(a),r*.2,a)
        d.line([(x+r*.38*math.cos(a-math.pi/5),y+r*.38*math.sin(a-math.pi/5)),(x+r*.9*math.cos(a-math.pi/5),y+r*.9*math.sin(a-math.pi/5))],fill=(20,20,20),width=2)
def card(l,x,y,name,sub,minute,col,p):
    """layered goal card; x,y = top-left"""
    d=l.d; fn=F(92); fs=F(30,700); fm=F(54)
    w=max(d.textlength(name,font=fn)+60, d.textlength(sub,font=fs)+60, 300)
    x=min(x,W-w-50); off=(1-ease(p/0.5))*120; x+=off
    sk=22
    def slab(x0,y0,x1,y1,c): d.polygon([(x0+sk,y0),(x1+sk,y0),(x1,y1),(x0,y1)],fill=c)
    a=ease(p/0.35)*255
    q=ease((p-.1)/.5)
    slab(x+18,y+18,x+18+w*q,y+168,rgba(tuple(int(c*.45) for c in col),a))
    slab(x-9,y-9,x+w+9,y+161,rgba(WHITE,a))
    slab(x-4,y-4,x+w+4,y+156,rgba(INK,a))
    slab(x+2,y+2,x+w-2,y+150,rgba(col,a))
    d.text((x+34,y+14),sub,font=fs,fill=rgba(YEL,a))
    d.text((x+30,y+46),name,font=fn,fill=rgba(WHITE,a))
    m=ease((p-.35)/.4)
    if m>0:
        yy=y+172-(1-m)*20; mw=272
        slab(x-9,yy-5,x+mw+9,yy+85,rgba(col,255*m))
        slab(x,yy,x+mw,yy+80,rgba(WHITE,255*m))
        d.text((x+34,yy+40),f"MIN {minute}",font=fm,fill=rgba(INK,255*m),anchor='lm')
        ball(d,int(x+mw-40),int(yy+40),26)
def label(l,x,y,title,sub,col,p):
    if p<=0: return
    d=l.d; f=F(58); fs=F(32,700); e=ease(p)
    w=max(d.textlength(title,font=f),d.textlength(sub,font=fs))+56
    x=x-(1-e)*60; h=118 if sub else 80
    d.rectangle([x,y,x+w,y+h],fill=rgba(INK,232*e)); d.rectangle([x,y,x+10,y+h],fill=rgba(col,255*e))
    d.text((x+30,y+6),title,font=f,fill=rgba(WHITE,255*e))
    if sub: d.text((x+30,y+72),sub,font=fs,fill=rgba(col if col not in(NAVY,GRN) else WHITE,255*e))
def bez(a,b,lift,n=60):
    c=((a[0]+b[0])/2,(a[1]+b[1])/2-lift)
    return [tuple((1-t)**2*a[i]+2*(1-t)*t*c[i]+t*t*b[i] for i in (0,1)) for t in np.linspace(0,1,n)]
def marker(l,pts,col,p,dashed=False,w=12):
    n=int(len(pts)*ease(p))
    if n<2: return
    d=l.d; P=pts[:n]
    segs=[P[i:i+4] for i in range(0,n-1,7)] if dashed else [P]
    for s in segs:
        if len(s)<2: continue
        d.line(s,fill=(0,0,0,140),width=w+7,joint='curve'); d.line(s,fill=rgba(col),width=w,joint='curve'); d.line(s,fill=(255,255,255,200),width=3)
    if p>.9:
        (x0,y0),(x1,y1)=P[-4],P[-1]; a=math.atan2(y1-y0,x1-x0)
        d.polygon([(x1+30*math.cos(a),y1+30*math.sin(a)),(x1+26*math.cos(a+2.4),y1+26*math.sin(a+2.4)),(x1+26*math.cos(a-2.4),y1+26*math.sin(a-2.4))],fill=rgba(col),outline=(0,0,0))
def bubble(l,x,y,text,p,tail):
    if p<=0:return
    d=l.d; e=ease(p); s=int(70*(0.6+0.4*e)); f=F(s); w=d.textlength(text,font=f)+70; h=s+50
    d.polygon([(x+w*.35,y+h-6),(x+w*.55,y+h-6),tail],fill=WHITE,outline=INK)
    d.ellipse([x-30,y-14,x+w+30,y+h+14],fill=WHITE,outline=INK,width=7)
    d.text((x+w/2,y+h/2),text,font=f,fill=INK,anchor='mm')
def sweat(l,x,y,t):
    for k,(dx,dy) in enumerate([(0,0),(55,40),(-40,55)]):
        yy=y+dy+((t*70+k*17)%40)
        l.d.polygon([(x+dx,yy-34),(x+dx-17,yy+4),(x+dx+17,yy+4)],fill=(130,210,255,235)); l.d.ellipse([x+dx-17,yy-12,x+dx+17,yy+20],fill=(130,210,255,235))
# ---------- score bug
GOALS=[(770,'CAL',"4'"),(1668,'JC',"10'"),(2180,'JC',"16'"),(3500,'CAL',"59'"),(4362,'JC',"75'"),(5170,'CAL',"90+")]
def bug(l,n,mode,t):
    jc=sum(1 for g in GOALS if g[1]=='JC' and n>=g[0]); cal=sum(1 for g in GOALS if g[1]=='CAL' and n>=g[0])
    d=l.d; f=F(44)
    d.rectangle([40,34,548,96],fill=rgba(INK,235))
    d.rectangle([40,34,56,96],fill=NAVY); d.rectangle([532,34,548,96],fill=GRN)
    d.text((72,65),"JC",font=f,fill=WHITE,anchor='lm')
    flash=any(0<=n-g[0]<18 for g in GOALS)
    d.rectangle([160,34,330,96],fill=YEL if flash else WHITE)
    d.text((245,65),f"{jc} - {cal}",font=F(48),fill=INK,anchor='mm')
    d.text((520,65),"CALABAR",font=f,fill=WHITE,anchor='rm')
    if mode:
        c=RED if mode!='ANALYSIS' else YEL
        d.rectangle([40,102,250,142],fill=rgba(c)); d.text((145,122),mode,font=F(30,800),fill=WHITE if c==RED else INK,anchor='mm')
# ---------- tracking
def track(n0,box,n1):
    tr=cv2.TrackerCSRT_create(); tr.init(load(n0),box); out={n0:box}; last=box
    step=1 if n1>n0 else -1
    for n in range(n0+step,n1+step,step):
        ok,b=tr.update(load(n))
        if ok: last=b
        out[n]=last
    return out
def interp(keys,n):
    ks=sorted(keys); 
    return (float(np.interp(n,ks,[keys[k][0] for k in ks])),float(np.interp(n,ks,[keys[k][1] for k in ks])))
def kp(K,n):
    ks=sorted(K); return [float(np.interp(n,ks,[K[k][i] for k in ks])) for i in range(4)]  # headx,heady,feetx,feety
stew={3372:(673,170,647,850),3384:(1057,190,1010,720),3408:(740,240,710,820),3432:(765,170,725,930),3455:(420,410,420,780)}
rank={5070:(670,405,665,575),5076:(614,400,619,568),5082:(531,382,524,548),5087:(518,387,496,523)}
camp={3511:(448,265,430,547),3525:(338,299,301,637),3540:(356,376,256,658)}
taker=track(1604,(600,380,110,400),1630)
# ---------- live overlays (source frame -> drawing)
def live(l,n,t):
    s=n/30
    if 697>n>=668: pass
    if 756<=n<=802:   # Marks' shot dropping in (behind goal)
        keys={756:(1264,786),780:(1241,829),802:(1230,860)}
        pts=[interp(keys,k) for k in range(756,n+1)]
        if len(pts)>2: l.d.line(pts[-14:],fill=rgba(YEL,200),width=14)
        x,y=interp(keys,n); ring(l,x,y+14,34,YEL,(n-756)/8,t)
    if 1604<=n<=1630:
        x,y,w,h=taker[n]; pointer(l,x+w/2,y-6,"BENNETT",NAVY,(n-1604)/8,t)
    if 3372<=n<=3455:
        a,b,c,d=kp(stew,n); ring(l,c,d,130,LIME,(n-3372)/10,t); pointer(l,a,b-8,"STEWART",GRN,(n-3372)/10,t,48)
    if 3511<=n<=3540:
        a,b,c,d=kp(camp,n); ring(l,c,d,90,LIME,(n-3510)/6,t); pointer(l,a,b-6,"CAMPBELL",GRN,(n-3510)/6,t)
    if 5070<=n<=5087:
        a,b,c,d=kp(rank,n); ring(l,c,d,55,LIME,(n-5070)/6,t); pointer(l,a,b-4,"RANKIN #7",GRN,(n-5070)/6,t,34)
    if 5088<n<=5200:
        keys={5088:(466,515),5097:(776,393),5103:(975,341),5106:(1016,346),5112:(1092,345),5120:(1220,350)}
        if n<=5120:
            pts=[interp(keys,k) for k in range(max(5088,n-12),n+1)]
            if len(pts)>1: l.d.line(pts,fill=rgba(YEL,220),width=10)
            x,y=pts[-1]; l.d.ellipse([x-18,y-18,x+18,y+18],outline=YEL,width=5)
    if 4725<=n<=4776: bubble(l,1060,150,"...BRO.",(n-4725)/8,(860,330))
# ---------- freezes: source frame -> (duration, draw(l,p_seconds,t), spotlight ellipse or None)
def fz_marks(l,p,t):
    ring(l,1478,690,95,LIME,p/.5,t); pointer(l,1450,500,"MARKS",GRN,p/.4,t,48)
    marker(l,bez((1420,680),(1170,175),230),YEL,(p-.5)/.9,dashed=True)
    label(l,130,760,"FROM DISTANCE!","ESTIMATED  ABOUT 50 METRES",YEL,(p-1.2)/.4)
def fz_marksc(l,p,t): card(l,1280,360,"MARKS","CALABAR  •  GOAL",4,GRN,p)
def fz_foul(l,p,t):
    ring(l,900,880,215,RED,p/.4,t); pointer(l,980,330,"KING",NAVY,(p-.3)/.4,t,48)
    label(l,1330,170,"FOUL!","KING IS DOWN  •  PENALTY",RED,(p-.6)/.4)
def fz_bennc(l,p,t): card(l,1510,330,"BENNETT","JC  •  PENALTY",10,NAVY,p)
def fz_gibbs(l,p,t):
    ring(l,712,515,90,LIME,p/.4,t); pointer(l,700,215,"GIBBS",NAVY,p/.4,t)
    marker(l,bez((860,530),(1840,215),300),YEL,(p-.5)/.9,dashed=True)
    label(l,130,720,"FREE KICK","ESTIMATED  ABOUT 35 METRES",YEL,(p-1.1)/.4)
def fz_gibbsc(l,p,t): card(l,1110,350,"GIBBS","JC  •  FREE KICK",16,NAVY,p)
def fz_spill(l,p,t):
    ring(l,180,905,70,YEL,p/.4,t); label(l,1300,200,"SPILLED!","THE KEEPER CAN'T HOLD IT",YEL,(p-.3)/.4)
def fz_keeper(l,p,t):
    bubble(l,560,150,"WAIT... WHAT?!",p/.25,(1250,400)); sweat(l,1540,330,t)
    label(l,1250,760,"KEEPER.EXE","HAS STOPPED WORKING",YEL,(p-.9)/.4)
def fz_campc(l,p,t): card(l,1420,380,"CAMPBELL","CALABAR  •  GOAL",59,GRN,p)
def fz_og(l,p,t):
    ring(l,1322,850,90,RED,p/.4,t)
    card(l,110,300,"BLACKFORD","CALABAR  •  OWN GOAL",75,GRN,p-.4)
def fz_rank(l,p,t):
    ring(l,478,550,70,LIME,p/.4,t); pointer(l,470,375,"RANKIN",GRN,p/.4,t)
    marker(l,bez((478,515),(975,345),60),YEL,(p-.4)/.6,dashed=True)
    label(l,1300,760,"RANKIN SHOOTS","FROM ABOUT 22 METRES (EST.)",YEL,(p-.8)/.4)
def fz_defl(l,p,t):
    marker(l,bez((466,515),(965,345),60),YEL,1,w=9)
    ring(l,1000,425,70,RED,p/.3,t); l.d.rounded_rectangle([948,270,1055,430],14,fill=rgba(RED,85),outline=RED,width=5)
    pointer(l,1000,262,"MILLS",RED,p/.3,t)
    marker(l,bez((985,342),(1490,330),10),RED,(p-.7)/.6,dashed=True)
    label(l,1300,760,"DEFLECTION!","OFF MILLS, SAYS THE COMMENTARY",RED,(p-.5)/.4)
def fz_rankc(l,p,t): card(l,1380,360,"RANKIN","CALABAR  •  EQUALISER","90+",GRN,p)
FZ={699:(2.8,fz_marks,(1450,600,520,380)),1149:(2.4,fz_marksc,None),1314:(2.2,fz_foul,(920,720,430,430)),
 1947:(2.4,fz_bennc,None),2211:(2.6,fz_gibbs,(712,400,420,330)),2346:(2.4,fz_gibbsc,None),
 3510:(1.8,fz_spill,None),3631:(2.6,fz_keeper,(1230,430,720,500)),3687:(2.4,fz_campc,None),
 4362:(2.8,fz_og,(1322,780,460,330)),5088:(2.2,fz_rank,(560,450,420,300)),5103:(2.8,fz_defl,(1000,355,330,260)),5840:(2.6,fz_rankc,None)}
START,END=241,6390
WIPES=[290,1443,2003,2746,3810,4900]  # after each minute title
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def spot(img,e,a):
    cx,cy,rx,ry=e
    r=np.sqrt(((xx-cx)/rx)**2+((yy-cy)/ry)**2); m=1-a*0.55*np.clip((r-.8)/.6,0,1)
    return (img*m[...,None]).astype(np.uint8)
def wipe(img,k):  # k -6..6
    l=L(); x=W/2+k*(W*1.5/6)
    l.d.polygon([(x-480,0),(x+520,0),(x+300,H),(x-700,H)],fill=rgba(YEL))
    for dx in (-540,540): l.d.polygon([(x+dx,0),(x+dx+60,0),(x+dx-160,H),(x+dx-220,H)],fill=rgba(INK))
    if abs(k)<3: l.d.text((x-90,H/2),"FREEZE FRAME",font=F(130),fill=INK,anchor='mm')
    return l.onto(img)
CUTS_T={290,1443,2003,2746,3810,4900}
def in_title(n): return n<290 or 1426<=n<1476 or 1984<=n<2039 or 2694<=n<2746 or 3761<=n<3810 or 4842<=n<4900
def base_frame(n,t,mode=''):
    im=clean(load(n))
    l=L(); live(l,n,t); im=l.onto(im); return im
def finish(im,n,mode,t):
    if not in_title(n) and n<6300:
        l=L(); bug(l,n,mode,t); im=l.onto(im)
    for w in WIPES:
        if -6<=n-w<=6: im=wipe(im,n-w)
    return im
def frames():
    for n in range(START,END):
        t=n/30
        if n in FZ:
            dur,fn,e=FZ[n]; src=clean(load(n))
            hsv=cv2.cvtColor(src,cv2.COLOR_BGR2HSV).astype(np.float32); hsv[...,1]*=.72; grey=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
            if e: grey=spot(grey,e,1)
            N=int(dur*30)
            yield ('freeze',n,None)
            for i in range(N):
                p=i/30
                a=ease(p/.3)
                im=cv2.addWeighted(grey,a,src,1-a,0)
                l=L(); fn(l,p,t+p); im=l.onto(im)
                z=1+0.035*(1-ease(p/.35))+0.012*p/dur
                M=cv2.getRotationMatrix2D((W/2,H/2),0,z); im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
                if i<4: im=cv2.addWeighted(im,1-.5*(1-i/4),np.full_like(im,255),.5*(1-i/4),0)
                yield ('f',n,finish(im,n,'ANALYSIS',t+p))
        mode='REPLAY' if (1712<=n<1943 and False) else ''
        yield ('f',n,finish(base_frame(n,t),n,mode,t))
def endcard():
    base=cv2.GaussianBlur(clean(load(6200)),(0,0),14)//3
    rows=[("MARKS","4'",GRN),("BENNETT (PEN)","10'",NAVY),("GIBBS (FREE KICK)","16'",NAVY),("CAMPBELL","59'",GRN),("BLACKFORD (OWN GOAL)","75'",NAVY),("RANKIN","90+",GRN)]
    for i in range(165):
        p=i/30; l=L(); d=l.d
        d.text((W/2,120),"FULL TIME",font=F(70),fill=YEL,anchor='mm')
        d.text((W/2,230),"JC  3 - 3  CALABAR",font=F(130),fill=WHITE,anchor='mm')
        for k,(nm,m,c) in enumerate(rows):
            e=ease((p-.4-k*.15)/.4)
            if e<=0: continue
            y=340+k*100; x=500-(1-e)*80
            d.rectangle([x,y,x+920,y+84],fill=rgba(c,255*e)); d.rectangle([x+740,y,x+920,y+84],fill=rgba(WHITE,255*e))
            d.text((x+30,y+42),nm,font=F(54),fill=rgba(WHITE,255*e),anchor='lm')
            d.text((x+790,y+42),m,font=F(54),fill=rgba(INK,255*e),anchor='mm'); 
            if e>.9: ball(d,int(x+876),y+42,24)
        yield l.onto(base.copy())
if __name__=='__main__':
    if sys.argv[1]=='test':
        for n in FZ:
            dur,fn,e=FZ[n]; src=clean(load(n))
            if e: src=spot(src,e,1)
            l=L(); fn(l,dur-.1,1); im=finish(l.onto(src),n,'ANALYSIS',1); cv2.imwrite(f'work/t{n}.jpg',cv2.resize(im,(960,540)))
        for n in (780,1615,3372,3420,3450,3525,5076,5086):
            cv2.imwrite(f'work/l{n}.jpg',cv2.resize(finish(base_frame(n,n/30),n,'',1),(960,540)))
        sys.exit()
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','work/v.mp4'],stdin=subprocess.PIPE)
    out=0; ev=[]
    for kind,n,im in frames():
        if kind=='freeze': ev.append(('freeze',out/30,n)); continue
        for g in GOALS:
            if n==g[0] and not any(a=='goal' and c==g[0] for a,b,c in ev): ev.append(('goal',out/30,g[0]))
        if n in WIPES and not any(a=='wipe' and c==n for a,b,c in ev): ev.append(('wipe',out/30,n))
        ff.stdin.write(im.tobytes()); out+=1
    ev.append(('end',out/30,0))
    for im in endcard(): ff.stdin.write(im.tobytes()); out+=1
    ff.stdin.close(); ff.wait(); json.dump({'ev':ev,'dur':out/30},open('work/ev.json','w')); print(out/30)
