import json,numpy as np,soundfile as sf
SR=48000;T=json.load(open('timing.json'));K={c['id']:c for c in T['clips']};D=T['dur'];N=int(D*SR);rng=np.random.default_rng(6)
mus=np.zeros((N,2));dr=np.zeros((N,2));fx=np.zeros((N,2))
def add(b,t,s,g=1,pan=0):
    i=int(t*SR)
    if i<0 or i>=N:return
    n=min(len(s),N-i);b[i:i+n,0]+=s[:n]*g*np.sqrt((1-pan)/2)*1.41;b[i:i+n,1]+=s[:n]*g*np.sqrt((1+pan)/2)*1.41
tt=lambda d:np.arange(int(d*SR))/SR;F=lambda n:440*2**((n-69)/12)
def lp(x,fc):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X/(1+(f/fc)**4)**.5,len(x))
def hp(x,fc):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X*(f/fc)**2/(1+(f/fc)**4)**.5,len(x))
def saw(f,t):return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,9))
def pluck(n,d=.45):t=tt(d);return lp(saw(F(n),t)+saw(F(n)*1.006,t),2600)*np.exp(-9*t)*np.minimum(1,t*400)*.28
def pad(ns,d):t=tt(d);x=sum(saw(F(n)*q,t) for n in ns for q in(.996,1.004));return lp(x,900)*np.minimum(1,t*3)*np.minimum(1,(d-t)*4)*.05
def bass(n,d):t=tt(d);return np.tanh(1.6*(np.sin(2*np.pi*F(n)*t)+.35*np.sin(4*np.pi*F(n)*t)))*np.minimum(1,t*200)*np.exp(-2.2*t)*.5
def kick():t=tt(.32);return np.sin(2*np.pi*(48*t+ (150-48)/32*(1-np.exp(-32*t))))*np.exp(-9*t)
noise=lambda d:rng.normal(size=int(d*SR))
def hat(d=.06):t=tt(d);return hp(noise(d),7000)*np.exp(-60*t)*.25
def clap():t=tt(.2);return hp(lp(noise(.2),6000),900)*(np.exp(-22*t)+.6*np.exp(-60*abs(t-.012)))*.4
bpm=116;b=60/bpm;prog=[(45,[57,60,64,67]),(41,[57,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,67])]
c0=K['cnt']['e'];rv=K['ans']['s']+1.45;quiet=lambda t:c0-.1<=t<rv
side=np.ones(N)
step=0;t=0
while t<D-.2:
    bar=int(t/(4*b));r,ch=prog[bar%4];s16=step%16
    if not quiet(t):
        if s16%2==0 or s16 in(3,11):add(mus,t,pluck(ch[(step*3)%4]+12*(1+(step//4)%2)),.5,.55*np.sin(step*1.3))
        if s16 in(0,3,6,8,11,14):add(mus,t,bass(r-12+(12 if s16==14 else 0),.3),.5)
        if s16%4==0:
            add(dr,t,kick(),.55);i=int(t*SR);n=min(int(.26*SR),N-i);side[i:i+n]=np.minimum(side[i:i+n],.45+.55*np.linspace(0,1,n))
        if s16 in(4,12):add(dr,t,clap(),.5)
        if s16%2:add(dr,t,hat(),.45,.3)
    if s16==0 and not quiet(t):add(mus,t,pad(ch,4*b+.3),.9)
    step+=1;t=step*b/4
mus*=side[:,None]
d=int(.375*60/bpm*2*SR);w=mus.copy()
for g in(.28,.12):w[d:]+=g*mus[:-d][:,::-1];d*=2
mus=w
def sweep(a,z,d,sh=1):t=tt(d);f=a*(z/a)**((t/d)**sh);return np.sin(2*np.pi*np.cumsum(f)/SR)
def whoosh(d=.5):n=noise(d);t=tt(d);e=np.sin(np.pi*t/d)**2;return (lp(n,1800)*.7+hp(lp(n,7000),1500)*.5*(t/d))*e*.5
def popp():t=tt(.14);return sweep(320,900,.14)*np.exp(-22*t)*.5
def tick(h=1):t=tt(.07);return np.sin(2*np.pi*1700*h*t)*np.exp(-70*t)*.4
def bell(n,d=1.3):t=tt(d);f=F(n);return sum(a*np.sin(2*np.pi*f*q*t)*np.exp(-k*t) for a,q,k in((.5,1,3),(.25,2.76,6),(.14,5.4,10)))
def chirp(s):
    x=[]
    for f in s:t=tt(.055);x.append(np.sign(np.sin(2*np.pi*f*t))*.12*np.hanning(len(t))+np.sin(2*np.pi*f*t)*.25*np.hanning(len(t)))
    return np.concatenate(x)
def impact():t=tt(1.6);return np.sin(2*np.pi*(38*t+3.2*(1-np.exp(-14*t))))*np.exp(-3*t)*.9+lp(noise(1.6),3000)*np.exp(-7*t)*.35
S=lambda i,o=0:K[i]['s']+o
for i in('pick','dbl','add','half','sub','cnt','ans','why','cta'):add(fx,S(i,-.42),whoosh(),.75)
add(fx,D-.55,whoosh(),.6);add(fx,.02,chirp([900,1200,1600]),.5)
for i in range(10):add(fx,S('pick',-.05+i*.11),popp(),.3,-.5+(i%5)*.25)
add(fx,S('pick',2.3),chirp([1300,900]),.4);add(fx,S('dbl',.6),whoosh(.3),.4,.5);add(fx,S('dbl',1.0),popp(),.6);add(fx,S('add',.38),impact()[:int(.4*SR)]*np.linspace(1,0,int(.4*SR)),.45);add(fx,S('add',.42),bell(84,.6),.25)
add(fx,S('half',.5),whoosh(.25),.9);add(fx,S('half',.74),bell(91,.5),.3);add(fx,S('sub',1.1),sweep(300,1500,.8)*np.hanning(int(.8*SR)),.12,.4);add(fx,S('sub',2.0),popp(),.5,.4)
for a,z in(('dbl','add'),('add','half'),('half','sub'),('sub','cnt')):
    t=K[a]['e']+.25;j=0
    while t<K[z]['s']-.45:add(fx,t,tick(.8 if j%2 else 1),.28);t+=.3;j+=1
for i in range(3):add(fx,c0+.02+i,bell(76+2*i,.8),.5);[add(fx,c0+.02+i+h*.25,tick(),.35) for h in range(1,4)]
n=int((rv-c0)*SR);x=hp(lp(noise(n/SR+.01)[:n],5000),600)*np.linspace(0,1,n)**3*.16;add(fx,c0,x,1)
add(fx,rv,impact(),.9)
for i,q in enumerate((72,76,79,84,88)):add(fx,rv+.05+i*.06,bell(q),.35,-.6+.3*i)
add(fx,S('why',1.25),popp(),.5);add(fx,S('why',2.05),whoosh(.5),.5,-.5);add(fx,S('why2',.45),bell(84),.35);add(fx,S('why2',.53),bell(88),.3);add(fx,S('cta',.05),popp(),.5,.4);add(fx,S('cta',.3),whoosh(.25),.4,.4);add(fx,S('cta',.47),popp(),.6,-.4);add(fx,S('cta',1.7),bell(86,.9),.35)
v,r=sf.read('voice.wav');v=np.interp(np.arange(N)/SR,np.arange(len(v))/r,v,right=0);v=hp(v,110)
e=np.convolve(abs(v),np.ones(9600)/9600,'same');duck=1-.62*np.clip(e/.035,0,1)
rev=np.zeros((N,2))
for k_,(dl,g) in enumerate(((.031,.10),(.047,.08),(.071,.05),(.103,.03))):n=int(dl*SR);rev[n:,k_%2]+=g*v[:-n]
V=v[:,None]*1.0+rev
bed=(mus*.62+dr*.5)*duck[:,None];F_=int(.35*SR);bed[-F_:]*=np.linspace(1,.0,F_)[:,None]
m=V*1.75+bed*.42+fx*.34*(1-.35*np.clip(e/.035,0,1))[:,None];m=np.tanh(m*1.15);sf.write('mix.wav',m/abs(m).max()*.95,SR)
print(D,[round(float(np.sqrt(np.mean(q**2))),4) for q in(V*1.75,bed*.42,fx*.34)])
