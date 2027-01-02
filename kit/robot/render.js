const FD=process.env.FD||'fr',FR=i=>{const s=+(process.env.FS||1);i=Math.min(1226,i);i-=i%s;return FD+'/'+String(i).padStart(5,'0')+'.png'};
const P=require('puppeteer-core'),fs=require('fs'),{spawn}=require('child_process');
(async()=>{const[,,mode,a,b,out]=process.argv;const tm=JSON.parse(fs.readFileSync('timing.json'));
const br=await P.launch({executablePath:'/usr/bin/google-chrome',protocolTimeout:600000,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--allow-file-access-from-files']});const p=await br.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.evaluateOnNewDocument(q=>{window.QS=q},+(process.env.Q||1));await p.goto('file://'+process.cwd()+'/page.html');await p.evaluate(t=>init(t),tm);
if(mode=='s'){for(const t of a.split(',')){fs.writeFileSync(`s_${t}.jpg`,Buffer.from(await p.evaluate((t,f)=>frame(t,f),+t,FR(Math.round(t*30))),'base64'))}}
else{const f=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','19','-maxrate','18M','-bufsize','30M','-preset','fast','tmp_'+out]);f.stderr.pipe(process.stderr);
for(let i=+a;i<+b;i++){const d=Buffer.from(await p.evaluate((t,f)=>frame(t,f),i/30,FR(i)),'base64');if(!f.stdin.write(d))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();const code=await new Promise(r=>f.on('close',r));if(code)process.exit(1);fs.renameSync('tmp_'+out,out)}
await br.close()})()
