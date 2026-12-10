import pathlib,json,math,re,html,wave
import numpy as np
R=pathlib.Path(__file__).parent;M=R/'media';C=R/'compositions';C.mkdir(exist_ok=True)
voices=json.loads((R/'audio-timing.json').read_text(encoding='utf-8'))
events=json.loads((M/'impacts.json').read_text(encoding='utf-8'))['events']
hits=[];last=-9
for e in events:
 if e['time']-last>1.25:
  hits.append(e);last=e['time']

# Original score: minor drone, pounding drums, rising ostinato, metal impacts.
sr=48000;N=sr*45;music=np.zeros(N);fx=np.zeros(N);rng=np.random.default_rng(19)
def add(dst,at,sig,gain=1):
 a=max(0,round(at*sr));n=min(len(sig),len(dst)-a)
 if n>0:dst[a:a+n]+=sig[:n]*gain
def tone(freq,dur,decay=3):
 t=np.arange(int(dur*sr))/sr
 return (np.sin(2*np.pi*freq*t)+.25*np.sin(2*np.pi*freq*2*t))*np.exp(-t*decay)
t=np.arange(N)/sr
music+=(np.sin(2*np.pi*55*t)+.3*np.sin(2*np.pi*58.3*t))*.065
music+=np.sin(2*np.pi*110*t)*(.04+.02*np.sin(t*.5))
beat=60/144
for i in range(int(45/beat)):
 at=i*beat;energy=.18 if at<4 else .5 if at<8 else 1 if at<37 else .55
 phase=np.arange(int(.4*sr))/sr
 kick=np.sin(2*np.pi*(43*phase+58*.045*(1-np.exp(-phase/.045))))*np.exp(-phase*12)
 if i%2==0:add(music,at,kick,.25*energy)
 if i%4==2:
  z=rng.normal(size=int(.16*sr));ts=np.arange(len(z))/sr;add(music,at,z*np.exp(-ts*27),.04*energy)
 chord=[57,60,64,67][(i//8)%4]
 note=chord+[0,7,12,7][i%4];f=440*2**((note-69)/12)
 add(music,at,tone(f,.5,6),.035*energy)
 if at>16:
  z=rng.normal(size=int(.07*sr));add(music,at+beat/2,z*np.exp(-np.arange(len(z))/sr*65),.012*energy)
for e in hits:
 at=e['time'];tt=np.arange(int(.6*sr))/sr
 impact=np.sin(2*np.pi*(38*tt+70*.03*(1-np.exp(-tt/.03))))*np.exp(-tt*10)
 metal=(np.sin(2*np.pi*537*tt)+np.sin(2*np.pi*809*tt))*np.exp(-tt*25)
 noise=rng.normal(size=len(tt))*np.exp(-tt*35)
 add(fx,at,impact*.35+metal*.09+noise*.06)
for at in [0.2,4,8,15,23,30,36,40]:
 tt=np.arange(int(.7*sr))/sr;z=rng.normal(size=len(tt));add(fx,max(0,at-.3),z*np.sin(np.pi*np.minimum(1,tt/.7))**3*.035)
music*=np.minimum(1,t/1.2)*np.minimum(1,(45-t)/1.6)
def save(name,data):
 data=np.tanh(data)*.85
 with wave.open(str(M/name),'wb') as w:w.setparams((1,2,sr,len(data),'NONE','not compressed'));w.writeframes((data*32767).astype('<i2').tobytes())
save('battle-score.wav',music);save('combat-impacts.wav',fx)

# Reuse the registry camera-shake implementation, omitting its demonstration.
raw=(C/'components/camera-shake.html').read_text(encoding='utf-8')
start=raw.index('(function () {');end=raw.index('/* ---- self-preview',start)
(M/'camera-shake.js').write_text(raw[start:end]+'})();',encoding='utf-8')

def sub(id,d,body,css,js):
 text=f'<!doctype html><html lang="en"><body><template><style>#{id}{{position:absolute;inset:0;width:100%;height:100%;}}{css}</style><div id="{id}" data-composition-id="{id}" data-width="1920" data-height="1080" data-duration="{d}">{body}</div><script>const tl=gsap.timeline({{paused:true}});{js}window.__timelines["{id}"]=tl;</script></template></body></html>'
 (C/f'{id}.html').write_text(text,encoding='utf-8')

titlecss='''@font-face{font-family:CaptionVietnamese;src:url('media/caption-bold.ttf');font-weight:700;font-style:normal;}.war-plate{position:absolute;left:160px;right:160px;top:245px;padding:42px 55px;background:rgba(19,20,24,.94);border-top:4px solid #bc4435;border-bottom:2px solid #df8e51;text-align:center;clip-path:polygon(2% 0,100% 0,98% 100%,0 100%);}.war-kicker{font:700 27px Montserrat;letter-spacing:7px;color:#df8e51;margin-bottom:18px;}.war-title{position:relative;height:180px;font:700 142px Oswald;font-family:'Oswald';font-weight:700;letter-spacing:5px;line-height:1.15;color:#f3ead8;}.war-title span{position:absolute;inset:0;}.red-ghost{color:#bc4435;}.cyan-ghost{color:#f3ead8;opacity:.35;}.war-title strong{position:absolute;inset:0;font-weight:700;}.war-detail{font:700 28px Montserrat;color:#f3ead8;margin-top:15px;}.credits{font:700 29px CaptionVietnamese;color:#f3ead8;margin-top:28px;}.crack{position:absolute;left:0;right:0;top:48%;height:2px;background:#131418;opacity:.7;}'''
for id,d,kicker,detail in [('opening',4,'THE GOLEM AWAKENS','BEYOND THE FARM. INTO THE FIGHT.'),('closing',5,'FACE WHAT LURKS BEYOND','READY TO STEP INTO THE DARK?')]:
 body=f'<div id="{id}-plate" class="war-plate"><div class="war-kicker">{kicker}</div><div class="war-title"><span class="red-ghost" data-layout-ignore>CROP HARVEST</span><span class="cyan-ghost" data-layout-ignore>CROP HARVEST</span><strong>CROP HARVEST</strong><i class="crack" data-layout-ignore></i></div><div class="war-detail">{detail}</div>'
 if id=='closing':body+='<div class="credits">Tô Văn Tài · Nguyễn Hữu Thịnh · Nguyễn Quang Trường</div>'
 body+='</div>'
 js=f'''tl.fromTo('#{id}-plate',{{scale:1.18,opacity:0,y:30}},{{scale:1,opacity:1,y:0,duration:.4,ease:'power4.out'}},.12);tl.to('#{id}-plate',{{opacity:0,duration:.25}},{d-.27});tl.fromTo('#{id} .red-ghost',{{x:0}},{{x:-8,duration:.06,repeat:5,yoyo:true,ease:'steps(1)'}},.28);tl.fromTo('#{id} .cyan-ghost',{{x:0}},{{x:8,duration:.06,repeat:5,yoyo:true,ease:'steps(1)'}},.28);'''
 sub(id,d,body,titlecss,js)

shots=[(0,4),(4,8)]+[(a,min(38,a+2.25)) for a in np.arange(8,38,2.25)]+[(38,40),(40,45)]
video='\n'.join(f'<video id="boss-shot-{i}" class="footage clip" data-layout-allow-overflow src="media/boss-live-v3.mp4" muted playsinline data-start="{a:.3f}" data-duration="{b-a:.3f}" data-media-start="{a:.3f}" data-track-index="0"></video>' for i,(a,b) in enumerate(shots))
continuous=json.loads((R/'continuous-voice.json').read_text(encoding='utf-8'))
audio=f'<audio id="voice-continuous" data-audio-group="narration" src="{continuous["src"]}" data-start="{continuous["start"]:.3f}" data-duration="{continuous["duration"]:.3f}" data-track-index="5" data-volume="1"></audio>'
audio+='\n<audio id="music-bed" src="media/battle-score.wav" data-start="0" data-duration="45" data-track-index="6" data-volume=".65"></audio><audio id="impact-sound" src="media/combat-impacts.wav" data-start="0" data-duration="45" data-track-index="7" data-volume=".65"></audio>'
captions='\n'.join(f'<div id="caption-{i}" class="caption clip" lang="vi" data-start="{v["start"]:.3f}" data-duration="{v["duration"]:.3f}" data-track-index="4">{html.escape(v["caption"])}</div>' for i,v in enumerate(voices))
def stamp(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
(R/'captions.srt').write_text('\n'.join(f'{i+1}\n{stamp(v["start"])} --> {stamp(v["start"]+v["duration"])}\n{v["caption"]}\n' for i,v in enumerate(voices)),encoding='utf-8')
ember=''.join(f'<i id="ember-{i}" class="ember" data-layout-ignore style="left:{rng.uniform(2,98):.2f}%;top:{rng.uniform(5,95):.2f}%;width:{rng.uniform(2,5):.2f}px;height:{rng.uniform(3,8):.2f}px"></i>' for i in range(38))
grain=(C/'components/grain-overlay.html').read_text(encoding='utf-8');noise=re.search(r'background: (url\(.*?\));',grain).group(1)
js="""const tl=gsap.timeline({paused:true});cameraShake(tl,'#shake-rig',{profile:'handheld-normal-mild',intensity:.24,frequency:.8,rotation:false,duration:45,fps:24});tl.fromTo('#grain',{x:-18,y:5},{x:20,y:-12,duration:.13,repeat:345,yoyo:true,ease:'steps(1)'},0);tl.fromTo('.ember',{y:70,opacity:.1},{y:-90,opacity:.7,duration:3.3,repeat:12,yoyo:true,stagger:.055,ease:'sine.inOut'},0);"""
for e in hits:
 t=e['time'];intensity=1.075 if e['kind']=='slam' else 1.035
 js+=f"tl.fromTo('#punch-rig',{{scale:1}},{{scale:{intensity},duration:.055,immediateRender:false,ease:'power3.out'}},{t:.3f});tl.to('#punch-rig',{{scale:1,duration:.18,ease:'power2.out'}},{t+.055:.3f});tl.fromTo('#impact-flash',{{opacity:0}},{{opacity:.10,duration:.04,immediateRender:false}},{t:.3f});tl.to('#impact-flash',{{opacity:0,duration:.12}},{t+.04:.3f});"
js+="window.__timelines['main']=tl;"
index=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Crop Harvest — Boss Battle</title><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><script src="media/camera-shake.js"></script><style>
@font-face{{font-family:CaptionVietnamese;src:url('media/caption-bold.ttf');font-weight:700;font-style:normal;}}body{{font-family:'Montserrat';margin:0;background:#131418;}}#root{{position:relative;width:100%;height:100%;overflow:hidden;color:#f3ead8;}}
#camera-frame,#shake-rig,#punch-rig{{position:absolute;inset:0;width:100%;height:100%;}}#camera-frame{{overflow:hidden;}}.footage{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;}}
[data-composition-src]{{position:absolute;inset:0;z-index:5;}}
.vignette{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 25%,rgba(19,20,24,.6) 100%);z-index:2;pointer-events:none;}}
#impact-flash{{position:absolute;inset:0;background:#df8e51;opacity:0;z-index:3;}}#grain{{position:absolute;inset:-25px;background:{noise};opacity:.09;z-index:8;pointer-events:none;}}
.ember{{position:absolute;display:block;background:#df8e51;z-index:4;box-shadow:0 0 7px #bc4435;}}
.letterbox{{position:absolute;left:0;right:0;height:68px;background:#131418;z-index:10;}}.top{{top:0;}}.bottom{{bottom:0;}}
.caption{{position:absolute;left:130px;right:130px;bottom:83px;padding:16px 30px;text-align:center;font:700 42px/1.35 CaptionVietnamese;font-family:CaptionVietnamese;font-weight:700;color:#f3ead8;background:rgba(19,20,24,.94);border-radius:4px;z-index:9;}}
.chapter{{position:absolute;left:100px;top:95px;font:700 25px Montserrat;letter-spacing:3px;color:#f3ead8;background:#131418;padding:12px 20px;z-index:4;}}
</style></head><body><div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="45">
<div id="camera-frame"><div id="shake-rig"><div id="punch-rig">{video}</div></div></div>
<div class="vignette" data-layout-ignore></div><div id="impact-flash" data-layout-ignore></div>{ember}<div id="grain" data-layout-ignore></div>
<div id="opening" data-composition-id="opening" data-composition-src="compositions/opening.html" data-width="1920" data-height="1080" data-start="0" data-duration="4" data-track-index="2"></div>
<div id="closing" data-composition-id="closing" data-composition-src="compositions/closing.html" data-width="1920" data-height="1080" data-start="40" data-duration="5" data-track-index="2"></div>
<div id="tag-dodge" class="chapter clip" data-start="15" data-duration="6.7" data-track-index="3">DODGE. STRIKE. SURVIVE.</div>
<div id="tag-rage" class="chapter clip" data-start="23" data-duration="5.7" data-track-index="3">THE GOLEM FIGHTS BACK</div>
{captions}{audio}<div class="letterbox top" data-layout-ignore></div><div class="letterbox bottom" data-layout-ignore></div>
</div><script>{js}</script></body></html>'''
(R/'index.html').write_text(index,encoding='utf-8')
(R/'package.json').write_text(json.dumps({'name':'crop-harvest-boss-45s','private':True,'type':'module','scripts':{'dev':'npx --yes hyperframes@0.8.141 preview','check':'npx --yes hyperframes@0.8.141 check','render':'npx --yes hyperframes@0.8.141 render'}},indent=2),encoding='utf-8')
(R/'EFFECTS.md').write_text(f'# Combat effects\n{len(events)} recorded runtime events; {len(hits)} selected impact accents. All are mapped to raw source time, preserved in cut timeline. Camera-shake uses registry implementation; punch uses separate inner wrapper; RGB glitch uses ghost copy offsets from registry recipe. Grain-overlay noise reused, animation converted to paused GSAP seek-safe timeline. Score is original locally synthesized at 144 BPM, layered drone/percussion/ostinato; SFX synthesized on selected real sword hit/slam times. No copyrighted Spotify audio.\n',encoding='utf-8')
print(f'Boss composition ready: 45s, {len(shots)} cuts, {len(hits)} impact accents.')

