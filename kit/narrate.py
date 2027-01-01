"""python3 narrate.py [voice_id]  -> script.json to voice.wav + timing.json (replaces timing.py)
Optional "sp": list of speeds to try. Each clip needs "say": full Arabic sentence WITH tashkeel. Voice: Supertonic 3 (OpenRAIL-M, commercial use allowed;
the description MUST say the voice is computer generated). For every clip several takes are made, transcribed,
and the clearest is kept. Prints a score per clip: below 0.85 -> reword that sentence and run again."""
import sherpa_onnx as s,glob,json,re,os,sys,subprocess,difflib,numpy as np,soundfile as sf
D=os.path.expanduser('~/tts');os.makedirs(D,exist_ok=True);B='https://github.com/k2-fsa/sherpa-onnx/releases/download/'
for n,u in(('sherpa-onnx-supertonic-3-tts-int8-2026-05-11','tts-models/'),('sherpa-onnx-whisper-base','asr-models/')):
    if not os.path.isdir(f'{D}/{n}'):subprocess.run(f'curl -fsSL {B}{u}{n}.tar.bz2 | tar xj -C {D}',shell=True,check=True)
d=D+'/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/';w=D+'/sherpa-onnx-whisper-base/'
mc=s.OfflineTtsModelConfig();mc.num_threads=2
mc.supertonic=s.OfflineTtsSupertonicModelConfig(d+'duration_predictor.int8.onnx',d+'text_encoder.int8.onnx',d+'vector_estimator.int8.onnx',d+'vocoder.int8.onnx',d+'tts.json',d+'unicode_indexer.bin',d+'voice.bin')
T=s.OfflineTts(s.OfflineTtsConfig(model=mc));SR=T.sample_rate
R=s.OfflineRecognizer.from_whisper(encoder=w+'base-encoder.int8.onnx',decoder=w+'base-decoder.int8.onnx',tokens=w+'base-tokens.txt',language='ar',num_threads=2)
strip=lambda t:re.sub('[\u064b-\u0652\u0670]','',t)
def nz(t):t=re.sub('[أإآ]','ا',strip(t)).replace('ة','ه').replace('ى','ي');return re.sub('[^\u0621-\u064a]','',t)
def say(t,sid,sp):
    g=s.GenerationConfig();g.sid=sid;g.speed=sp;g.num_steps=10;g.extra={'lang':'ar'};x=np.array(T.generate(t,g).samples,dtype='float32')
    i=np.where(abs(x)>.012)[0];return x[max(0,i[0]-900):i[-1]+2500]
def hear(x):st=R.create_stream();st.accept_waveform(SR,np.pad(x,(8000,60000)));R.decode_stream(st);return st.result.text
def main(sid):
    o=[np.zeros(int(.15*SR))];t=.15;C=[];bad=0
    for c in json.load(open('script.json'))['clips']:
        q=c['say'];best=(-1,)
        for txt in(q,strip(q)):
            for sp in c.get('sp',(1.0,1.05,1.1)):
                x=say(txt,sid,sp);h=hear(x);r=difflib.SequenceMatcher(None,nz(q),nz(h)).ratio()
                if r>best[0]+.01:best=(r,x,h)
            if best[0]>.96:break
        r,x,h=best;L=len(x)/SR;bad+=r<.85
        print(f"{c['id']:10s} {r:.2f} {L:.1f}s  {h}",flush=True)
        x=x/np.sqrt(np.mean(x**2))*.09
        C.append(dict(id=c['id'],s=round(t,3),e=round(t+L-.05,3),cap=c['cap'],hi=c.get('hi','').split()));g=c.get('gap',.35)
        o+=[x,np.zeros(int(g*SR))];t+=L+int(g*SR)/SR
    v=np.concatenate(o);sf.write('voice.wav',np.tanh(v*1.2),SR);json.dump(dict(dur=round(t,3),clips=C),open('timing.json','w'),ensure_ascii=False)
    print('duration',round(t,1),'unclear clips:',bad)
if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 1)
