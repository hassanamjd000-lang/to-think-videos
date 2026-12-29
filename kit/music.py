"""python3 music.py [seed] -> mix.wav. Original synthesised music, no samples. Optional sfx.json: [{"t":3.2,"k":"pop|whoosh|tick|ding"}]"""
import json,sys,os,numpy as np,soundfile as sf
SR=44100;D=json.load(open('timing.json'))['dur'];N=int(D*SR);seed=int(sys.argv[1]) if len(sys.argv)>1 else 1
rng=np.random.default_rng(seed);m=np.zeros(N)
def add(t,s):
    i=int(t*SR)
    if 0<=i<N:n=min(len(s),N-i);m[i:i+n]+=s[:n]
f=lambda n:440*2**((n-69)/12)
def pl(n,d=.8):t=np.arange(int(d*SR))/SR;return (np.sin(2*np.pi*f(n)*t)+.3*np.sin(4*np.pi*f(n)*t))*np.exp(-5*t)*np.minimum(1,t*300)
def bs(n):t=np.arange(int(.5*SR))/SR;return np.sin(2*np.pi*f(n)*t)*np.exp(-4*t)*np.minimum(1,t*100)
tr=int(rng.integers(-3,4));bpm=int(rng.integers(92,116))
prog=[[(50,[62,65,69,72]),(46,[62,65,70,74]),(53,[60,65,69,72]),(48,[60,64,67,72])],[(45,[60,64,69,72]),(53,[60,65,69,72]),(48,[60,64,67,72]),(55,[59,62,67,71])],[(50,[62,65,69,74]),(55,[62,67,70,74]),(48,[60,64,67,72]),(53,[60,65,69,72])]][rng.integers(3)]
pat=[[0,2,1,3,2,1,3,2],[0,1,2,3,2,1,2,1],[3,1,2,0,1,2,3,2]][rng.integers(3)]
b=60/bpm;t=0;i=0
while t<D:
    r,c=prog[(i//8)%4];add(t,.2*pl(c[pat[i%8]]+tr+(12 if i%16>11 else 0)))
    if i%4==0:add(t,.32*bs(r+tr))
    if i%2:add(t,.03*rng.normal(size=1800)*np.exp(-np.arange(1800)/300))
    t+=b/2;i+=1
def tone(a,d,k):t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*(a*t+a*2*t*t))*np.exp(-k*t)
for q in (json.load(open('sfx.json')) if os.path.exists('sfx.json') else []):
    k=q['k'];n=int(.4*SR)
    add(q['t'],{'pop':.4*tone(260,.2,25),'tick':.35*tone(900,.08,30),'ding':.45*pl(81,1),'whoosh':.5*np.convolve(rng.normal(size=n),np.ones(12)/12,'same')*np.hanning(n)}[k])
if os.path.exists('voice.wav'):  # duck the music under the narration
    v,r=sf.read('voice.wav');v=np.interp(np.arange(N)/SR,np.arange(len(v))/r,v,right=0) if r!=SR else np.pad(v,(0,max(0,N-len(v))))[:N]
    e=np.convolve(abs(v),np.ones(11025)/11025,'same');m*=.5*(1-.6*np.clip(e/.03,0,1))
else:v=0
F=int(1.2*SR);m[-F:]*=np.linspace(1,0,F);m=m+v if np.ndim(v) else m
sf.write('mix.wav',m/abs(m).max()*.9,SR)
