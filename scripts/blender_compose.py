import sys; sys.path.insert(0,'/home/claude/skillbuild/jamaica-football-edit/scripts')
import cv2,numpy as np,subprocess
import takeaway_cinematic as T, takeaway_goal_scene as G
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','21','-preset','veryfast','takeaway_human.mp4'],stdin=subprocess.PIPE)
for i in range(300):
    t=i/30; tau=T.tau_of(t); m=T.mval(t); cm=T.camk(t); S=T.S_pos(tau); labels=[]
    if 2.5<t<5.0:
        u=G.sm((t-2.5)/0.6)
        if u>0.7: mid=(np.array([S[0],S[1]])+np.array([-3.0,0.2]))/2; pm=cm.P(mid[0],mid[1],0.4); labels.append((pm[0],pm[1],'~16 m',44,(0,215,255)))
    if 3.7<t<7.6:
        c=cm.P(*T.TARGET); labels.append((c[0],c[1]-max(34,0.6*c[2]),'TOP LEFT',30,(80,90,255)))
    im=cv2.imread(f'frames/f_{i:04d}.png'); im=T.overlay(im,labels,t,tau,m); p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
