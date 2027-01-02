import numpy as np,soundfile as sf,subprocess,json
SR=44100;v,_=sf.read('raw.wav');st=[0,2.272653,6.138776,8.176327,9.822041,11.859592,15.647347,18.494694,21.577143,25.051429,27.480816,30.72]
ids=['hook','pick','dbl','add','half','sub','cnt','ans','why','why2','cta']
S=json.load(open('/root/d3/script.json'))['clips'];gap=dict(hook=.45,pick=1.3,dbl=1.5,add=1.6,half=1.8,sub=1.7,cnt=3.1,ans=1.2,why=.35,why2=1.0,cta=1.7)
P=2**(3/12);T=1.14
o=[np.zeros(int(.15*SR))];t=.15;C=[]
for i,k in enumerate(ids):
    x=v[int(st[i]*SR):int(st[i+1]*SR)];a=np.where(abs(x)>.02)[0];x=x[max(0,a[0]-1200):a[-1]+3500]
    sf.write('t.wav',x,SR);subprocess.run(f'ffmpeg -y -v error -i t.wav -af "asetrate={int(SR*P)},aresample={SR},atempo={T/P:.5f}" u.wav',shell=True,check=True);x,_=sf.read('u.wav')
    # light robot colour: two very short echoes + gentle shimmer
    y=x.copy()
    for d,g in((.007,.34),(.013,-.2)):n=int(d*SR);y[n:]+=g*x[:-n]
    y*=1+.1*np.sin(2*np.pi*55*np.arange(len(y))/SR);x=y/np.sqrt(np.mean(y**2))*.09
    L=len(x)/SR;c=next(c for c in S if c['id']==k);C.append(dict(id=k,s=round(t,3),e=round(t+L-.06,3),cap=c['cap'],hi=c.get('hi','').split()))
    o+=[x,np.zeros(int(gap[k]*SR))];t+=L+int(gap[k]*SR)/SR
w=np.tanh(np.concatenate(o)*1.2);sf.write('voice.wav',w,SR);json.dump(dict(dur=round(t,3),clips=C),open('timing.json','w'),ensure_ascii=False,indent=1);print(t)
