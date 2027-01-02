import json,math,numpy as np,soundfile as sf,os
D=os.path.dirname(os.path.abspath(__file__));T=json.load(open(D+'/timing.json'));K={c['id']:c for c in T['clips']};END=T['dur']-.55
v,SR=sf.read(D+'/voice.wav');w=int(.045*SR);e=np.sqrt(np.convolve(v**2,np.ones(w)/w,'same'));E=e/np.percentile(e[e>.01],88)
def amp(t):
    i=int(t*SR);return float(np.clip(E[i],0,1.1)) if 0<=i<len(E) else 0.
cl=lambda x:max(0.,min(1.,x))
def ease(x):x=cl(x);s=1.3;return 1+(s+1)*(x-1)**3+s*(x-1)**2
def sm(x):x=cl(x);return x*x*(3-2*x)
L0=(-1.5,.5,-1.25,0,-14,0);R0=(1.5,.5,-1.25,0,14,0)
CL,CR=(-.44,1.5,.3,0,6,0),(.44,1.5,.3,0,-6,0)            # covers the eyes
PL,PR=(-1.62,.7,-.35,-20,-30,0),(1.62,.7,-.35,-20,30,0)  # presents
UL,UR=(-1.0,.35,1.55,0,-12,0),(1.0,.35,1.55,0,12,0)      # holds something overhead
WV=(1.72,.6,-.1,0,18,0)
k=lambda i,d=0:K[i]['s']+d
N=[] # (time, duration, values)
def at(t,d=.38,**q):N.append((t,d,q))
at(-9,.01,L=L0,R=WV,yaw=-6,pitch=-2,roll=-4,lean=0,lx=0,lz=.1,jump=0)
at(.9,.4,R=(1.55,1.0,-.55,-15,10,0),yaw=8,roll=3)
at(k('pick',-.15),.4,L=PL,R=PR,yaw=0,pitch=-6,roll=0,lz=.75);at(k('pick',.9),.5,yaw=12,lx=.5);at(k('pick',1.7),.35,yaw=-10,lx=-.5)
at(k('pick',2.25),.3,L=CL,R=CR,yaw=0,lx=0,lz=0,pitch=5)
at(k('dbl',-.2),.35,L=PL,R=PR,pitch=-4,lz=.6,yaw=-12,lx=-.5);at(k('dbl',.55),.35,yaw=12,lx=.6);at(K['dbl']['e']+.1,.4,yaw=0,lx=0,lz=.15,pitch=0,L=L0,R=R0,roll=-5)
at(k('add',-.15),.3,L=UL,R=UR,pitch=-9,lz=.95,lx=0,roll=0);at(k('add',.42),.18,jump=-.16,pitch=-3);at(k('add',.62),.35,jump=0,pitch=-7);at(K['add']['e']+.15,.4,lz=.2,pitch=-2,roll=5)
at(k('half',-.15),.35,L=L0,R=(.25,1.0,1.75,0,0,0),pitch=-7,lz=.9,roll=0);at(k('half',.62),.16,R=(.1,1.35,-.75,0,0,0),lz=.1,pitch=8);at(k('half',.95),.4,L=PL,R=PR,pitch=-3,lz=.5);at(K['half']['e']+.1,.4,L=L0,R=R0,roll=-5,lz=.15)
at(k('sub',-.15),.35,yaw=4,lz=.5,roll=0,L=L0,R=R0);at(k('sub',1.1),.5,yaw=20,lx=.8,lz=.8,R=(1.75,.6,.1,0,20,0),roll=5);at(K['sub']['e']+.1,.45,yaw=0,lx=0,lz=.15,R=R0,roll=-4)
at(k('cnt',-.15),.35,L=PL,R=PR,pitch=0,yaw=0,roll=0);at(K['cnt']['e']-.05,.3,L=L0,R=R0)
at(k('ans',-.15),.35,L=(-.95,1.0,-.75,0,20,0),R=(.95,1.0,-.75,0,-20,0),pitch=5,lean=0)
at(k('ans',1.45),.22,L=(-1.55,.5,1.1,0,-22,0),R=(1.55,.5,1.1,0,22,0),pitch=-8,jump=.28);at(k('ans',1.75),.4,jump=0,pitch=-3)
at(k('why',-.15),.35,L=L0,R=PR,pitch=-5,lz=.8,yaw=-8,lx=0,roll=0);at(k('why',1.5),.4,yaw=-16,lx=-.7,R=R0);at(k('why2',0),.35,yaw=0,lx=0,lz=.7,L=PL,R=PR)
at(k('cta',-.15),.35,L=L0,R=PR,yaw=12,lx=.5,lz=.6,roll=-4);at(k('cta',1.0),.4,yaw=-10,lx=-.4,roll=5);at(k('cta',1.9),.4,L=PL,R=PR,yaw=0,lx=0,lz=.1,roll=-5,pitch=2)
at(END,.3,L=L0,R=WV,yaw=-6,pitch=-2,roll=-4,lx=0,lz=.1)
N.sort(key=lambda a:a[0])
def val(n,t):
    x=None
    for s,d,q in N:
        if s>t:break
        if n in q:
            y=q[n]
            if x is None:x=y;continue
            u=(t-s)/d;f=ease(u) if n in('L','R','jump','roll','yaw') else sm(u)
            x=tuple(a+(b-a)*f for a,b in zip(x,y)) if isinstance(y,tuple) else x+(y-x)*f
    return x
def face(t):
    a=amp(t);m=cl(a*.95);lx,lz=val('lx',t)+.05*math.sin(t*1.3),val('lz',t);b=(t+.4)%3.1;op=1-.97*math.sin(math.pi*cl((b-2.9)/.17)) if b>2.9 else 1
    f=dict(mode='face',eye='open',open=op,lx=lx,lz=lz,mouth=m,mt='d')
    c0=K['cnt']['e']+.02;r=3-(t-c0)
    if t>=c0 and r>0:
        n=max(1,math.ceil(r));return dict(mode='sym',s=str(n),k=1+.18*(1-cl((3-r)%1*5)),ring=r/3)
    if t>=c0 and t<k('ans',-.15):return dict(mode='load',t=t)
    if k('ans',-.15)<=t<k('ans',1.45):return dict(mode='load',t=t) if t<k('ans',.0) else {**f,'eye':'open'}
    if k('ans',1.45)<=t<K['ans']['e']+.55:return dict(mode='sym',s='5',k=max(.05,1.25*ease((t-k('ans',1.45))/.35)),c=(255,214,60))
    if K['ans']['e']+.55<=t<k('why',-.15):f['eye']='happy'
    if t<1.0:f['eye']='wide'
    if k('pick',2.2)<=t<k('dbl',-.2):f['eye']='happy'
    if k('add',.45)<=t<k('add',1.1) or k('half',.62)<=t<k('half',1.1) or k('sub',1.1)<=t<k('sub',2.0):f['eye']='wide';f['mt']='o' if a<.25 else 'd';f['open']=1
    if k('why2',.3)<=t<k('cta',-.15):f['eye']='happy'
    for q,n in(('dbl','add'),('add','half'),('half','sub'),('sub','cnt')):
        if K[q]['e']+.5<t<K[n]['s']-.3:f['lz']=.85;f['lx']=.55*math.sin(t*2.2)
    return f
def state(t):
    if t>END+.3:t2=t-T['dur']
    else:t2=t
    L,R=val('L',t),val('R',t);b=.05*math.sin(t*2.6);fl=.035
    L=(L[0],L[1],L[2]+fl*math.sin(t*2.6+1.1),L[3],L[4]+3*math.sin(t*2.1),L[5]);wv=16*math.sin(t*11) if (t<.95 or t>END+.15) else 0;R=(R[0],R[1],R[2]+fl*math.sin(t*2.6+2),R[3],R[4]+wv+3*math.sin(t*2.3+1),R[5])
    a=amp(t)
    return dict(bob=b+val('jump',t)+.025*a,lean=1.6*math.sin(t*1.4),pitch=val('pitch',t)+2.5*a,roll=val('roll',t)+1.5*math.sin(t*1.7),yaw=val('yaw',t)+2*math.sin(t*1.1),ax=5*math.sin(t*5.1),ay=-val('roll',t)*.5+6*math.sin(t*4.3),L=L,R=R,face=face(t))
