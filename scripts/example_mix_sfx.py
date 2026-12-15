import json,numpy as np,wave
E=json.load(open('work/ev.json')); SR=44100; N=int(E['dur']*SR)+SR; mix=np.zeros(N)
rng=np.random.default_rng(1)
def add(t,s,g=1):
    i=int(t*SR); s=s[:N-i]; mix[i:i+len(s)]+=s*g
def tt(d): return np.arange(int(d*SR))/SR
def band(n,lo,hi):
    X=np.fft.rfft(rng.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); X*=((f>lo)&(f<hi)); y=np.fft.irfft(X,n); return y/np.abs(y).max()
def thump(): t=tt(.5); return np.sin(2*np.pi*(50+90*np.exp(-t*18))*t)*np.exp(-t*8)
def click(): t=tt(.12); return band(len(t),2000,7000)*np.exp(-t*45)
def whoosh(): t=tt(.55); return band(len(t),400,3500)*np.sin(np.pi*t/.55)**3
def squeak(): t=tt(.6); return band(len(t),2200,4500)*(0.5+.5*np.sin(2*np.pi*23*t))*np.sin(np.pi*t/.6)
def roar():
    t=tt(3.5); env=np.minimum(t/.25,1)*np.exp(-np.maximum(t-1,0)*1.4); return (band(len(t),250,1800)+.4*band(len(t),1800,4000))*env*(1+.15*np.sin(2*np.pi*5*t))
def horn():
    t=tt(1.1); s=sum(np.sign(np.sin(2*np.pi*f*t))*.2+np.sin(2*np.pi*f*t) for f in (233,311,392)); return s/4*np.minimum(t/.03,1)*np.exp(-np.maximum(t-.6,0)*6)
def pop(f=880): t=tt(.18); return np.sin(2*np.pi*f*t)*np.exp(-t*25)
# crowd bed
bed=band(SR*20,150,1200); bed=np.tile(bed,N//len(bed)+1)[:N]; lfo=1+.3*np.sin(2*np.pi*np.arange(N)/SR/7.3)
mix+=bed*lfo*.045
# 104 bpm light groove
b=60/104
for k in range(int(E['dur']/b)):
    add(k*b,thump(),.13 if k%2==0 else .07); add(k*b+b/2,click(),.04)
    f=[55,55,65.4,49][(k//8)%4]; t=tt(b*.8); add(k*b,np.sin(2*np.pi*f*t)*np.exp(-t*3),.07)
for kind,t,n in E['ev']:
    if kind=='freeze':
        add(t,thump(),.7); add(t,click(),.45); add(t+.45,squeak(),.14); add(t+.25,pop(),.2)
        if n in (1149,1947,2346,3687,5840): add(t+.1,horn(),.22); add(t,roar(),.18); add(t+.5,pop(1320),.2)
        if n==3631:
            tx=tt(1.0); f=520-300*tx; add(t+.15,np.sin(2*np.pi*np.cumsum(f)/SR)*(1+.5*np.sin(2*np.pi*9*tx))*np.exp(-tx*1.5),.2)
    if kind=='goal': add(t,roar(),.5)
    if kind=='wipe': add(max(t-.2,0),whoosh(),.35)
    if kind=='end': add(t,whoosh(),.4); add(t+.3,horn(),.25); add(t,roar(),.25)
mix=mix[:int(E['dur']*SR)]; mix=np.tanh(mix*1.1)
fade=int(SR*1.2); mix[-fade:]*=np.linspace(1,0,fade)
w=wave.open('work/a.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*30000).astype(np.int16).tobytes())
