import sys,subprocess,numpy as np,cv2
sys.path.insert(0,'/home/claude/skillbuild/jamaica-football-edit/scripts')
from scoreboard import scoreboard
SRC='/mnt/user-data/uploads/6957ad4c-Screen_recording_2026-12-10_1.02.15_PM.mp4'
W,H=1920,1078
match={'home':{'name':'JC','color':(30,52,140)},'away':{'name':'CALABAR','color':(18,145,62)},
 'goals':[{'side':'away','name':'MARKS','minute':"4'",'assist':None},{'side':'home','name':'BENNETT','minute':"10'",'assist':None,'note':'PEN'},
 {'side':'home','name':'GIBBS','minute':"16'",'assist':None},{'side':'away','name':'CAMPBELL','minute':"59'",'assist':None},
 {'side':'home','name':'BLACKFORD','minute':"75'",'assist':'GIBBS'},{'side':'away','name':'RANKIN','minute':"90'+",'assist':None}],
 'subtitle':'MANNING CUP  -  FULL TIME'}
cap=cv2.VideoCapture(SRC)
def frame(i):
    cap.set(cv2.CAP_PROP_POS_FRAMES,i); ok,f=cap.read(); return f
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','27','-preset','veryfast','-movflags','+faststart','edit_v1.mp4'],stdin=subprocess.PIPE)
def put(f): enc.stdin.write(np.ascontiguousarray(f).tobytes())
def sb(mode,n,under):
    for i in range(n):
        im=scoreboard(match,i/30,mode,W,H,under); put(cv2.resize(np.array(im)[:,:,::-1],(W,H)) if im.shape[:2]!=(H,W) else np.array(im)[:,:,::-1])
def seg(a,b):
    cap.set(cv2.CAP_PROP_POS_FRAMES,int(round(a*30)))
    for _ in range(int(round(a*30)),int(round(b*30))):
        ok,f=cap.read()
        if not ok: break
        put(f)
def tk(name,cut,resume):
    cap2=cv2.VideoCapture(f'tk_{name}.mp4'); fr=[]
    while True:
        ok,f=cap2.read()
        if not ok: break
        fr.append(f)
    a=frame(int(round(cut*30))-1); r=frame(int(round(resume*30)))
    n=len(fr); X=9
    for i,f in enumerate(fr):
        if i<X: u=i/X; f=cv2.addWeighted(a,1-u,f,u,0)
        elif i>=n-X: u=(i-(n-X))/X; f=cv2.addWeighted(f,1-u,r,u,0)
        put(f)
first=frame(int(7.5*30))
sb('open',120,first)
seg(7.5,23.2); tk('g1',23.2,24.4); seg(24.4,73.75); tk('g3',73.75,76.2); seg(76.2,184.0); tk('g6',184.0,184.58); seg(184.58,212.4)
sb('close',150,frame(int(212.3*30)))
enc.stdin.close(); enc.wait()
