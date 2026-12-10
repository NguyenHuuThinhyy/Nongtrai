import pathlib,json,subprocess,html,math,wave
import numpy as np
import imageio_ffmpeg
R=pathlib.Path(__file__).parent; M=R/'media'; C=R/'compositions'; C.mkdir(exist_ok=True)
FF=imageio_ffmpeg.get_ffmpeg_exe()
voices=json.loads((R/'voice-timing.json').read_text(encoding='utf-8'))
starts=[];cursor=.3
for i,v in enumerate(voices):
    out=M/f'narration-{i:02}.wav'
    subprocess.run([FF,'-y','-loglevel','error','-i',str(R/v['src']),'-af','atempo=1.14','-ar','48000','-ac','1',str(out)],check=True)
    with wave.open(str(out)) as w:d=w.getnframes()/w.getframerate()
    v.update(start=cursor,duration=d,src=f'media/{out.name}');starts.append(cursor);cursor+=d+(.1 if i==0 else .18)
(R/'audio-timing.json').write_text(json.dumps(voices,ensure_ascii=False,indent=2),encoding='utf-8')
# Original procedural score: warm plucked chords, bass, and a restrained pulse.
rate=44100;length=45;out=np.zeros(rate*length,np.float64);rng=np.random.default_rng(8)
chords=[[48,55,60,64],[45,52,57,60],[41,48,53,57],[43,50,55,59]]
beat=60/96
for b in range(int(length/beat)):
    at=b*beat; chord=chords[(b//8)%4]; energy=.6 if at<20 else 1
    for j,note in enumerate(chord):
        onset=at+j*.045;duration=1.3;t=np.arange(int(duration*rate))/rate;f=440*2**((note+12-69)/12)
        sig=(np.sin(2*np.pi*f*t)+.28*np.sin(4*np.pi*f*t)+.1*np.sin(6*np.pi*f*t))*np.exp(-3.1*t)*.055*energy
        a=int(onset*rate);count=min(len(sig),len(out)-a)
        if count>0:out[a:a+count]+=sig[:count]
    if b%2==0:
        t=np.arange(int(.45*rate))/rate;f=440*2**((chord[0]-69)/12);sig=np.sin(2*np.pi*f*t)*np.exp(-7*t)*.08*energy
        a=int(at*rate);count=min(len(sig),len(out)-a);out[a:a+count]+=sig[:count]
    if at>19:
        t=np.arange(int(.16*rate))/rate;sig=np.sin(2*np.pi*(48*t+35*.025*(1-np.exp(-t/.025))))*np.exp(-25*t)*.07
        a=int(at*rate);count=min(len(sig),len(out)-a);out[a:a+count]+=sig[:count]
t=np.arange(len(out))/rate;out*=np.minimum(1,t/.7)*np.minimum(1,(45-t)/2);out=np.clip(out,-.9,.9)
with wave.open(str(M/'original-score.wav'),'wb') as w:w.setparams((1,2,rate,len(out),'NONE','not compressed'));w.writeframes((out*32767).astype('<i2').tobytes())

shots=[(0,6,0,4),(6,10.3,4,5),(10.3,13,9,4),(13,15,13,3),(15,20,16,5),(20,27.2,21,6),(27.2,30,27,3),(30,32.2,30,3),(32.2,35,33,4),(35,40,37,3),(40,45,40,5)]
video='\n'.join(f'<video id="footage-{i}" class="footage clip" src="media/gameplay-live.mp4" muted playsinline data-start="{a}" data-duration="{b-a:.3f}" data-media-start="{src}" data-playback-rate="{dur/(b-a):.6f}" data-track-index="0"></video>' for i,(a,b,src,dur) in enumerate(shots))
audios='\n'.join(f'<audio id="voice-{i}" src="{v["src"]}" data-start="{v["start"]:.3f}" data-duration="{v["duration"]:.3f}" data-track-index="5" data-volume="1"></audio>' for i,v in enumerate(voices))
audios+='\n<audio id="music-bed" src="media/original-score.wav" data-start="0" data-duration="45" data-track-index="6" data-volume="0.4"></audio>'

chapters=[('opening',0,6,'ONE SEED. A WHOLE ADVENTURE.','CROP HARVEST',''),('farm',6,9,'PLANT • CARE • HARVEST','Your farm','Livestock · Fishing · Expansion · Tractors'),('restaurant',15,5,'FROM FARM TO TABLE','Cook. Serve. Grow.','Processing · Crafting · Orders · Restaurant'),('adventure',20,7.2,'EVERY DAY, A NEW CHALLENGE','Explore a bigger world','Mining · Building · Forging · Combat'),('closing',35,10,'DEVELOPED BY','CROP HARVEST','Tô Văn Tài   •   Nguyễn Hữu Thịnh   •   Nguyễn Quang Trường')]
hosts=[];story=[]
for i,(id,a,d,kicker,title,detail) in enumerate(chapters):
    body=f'<div class="kicker">{kicker}</div><div class="heading">{title}</div>'
    if detail:body+=f'<div class="detail">{detail}</div>'
    if id=='closing':body+='<div class="cta">Plant today. Thrive tomorrow.</div>'
    pos='hero' if id in ['opening','closing'] else 'feature'
    comp=f'''<!doctype html><html lang="vi"><body><template><style>
#{id}-root{{position:absolute;inset:0;width:100%;height:100%;color:#fff4d6;}}
#{id}-root .text-block{{position:absolute;left:100px;right:100px;top:138px;}}
#{id}-root .hero{{top:200px;text-align:center;padding:45px;background:rgba(14,32,24,.82);border-top:2px solid #f5cc67;border-bottom:2px solid #f5cc67;}}
#{id}-root .feature{{width:1220px;right:auto;padding:18px 30px;background:rgba(14,32,24,.9);}}
#{id}-root .kicker{{font-family:'Montserrat',sans-serif;font-size:26px;letter-spacing:3px;font-weight:700;color:#f5cc67;margin-bottom:16px;}}
#{id}-root .heading{{font-family:'Georgia',serif;font-size:{120 if pos=='hero' else 54}px;font-weight:700;line-height:1.1;}}
#{id}-root .detail{{font-family:'Montserrat',sans-serif;font-size:{34 if id=='closing' else 30}px;line-height:1.45;margin-top:22px;font-weight:700;}}
#{id}-root .cta{{font-family:'Montserrat',sans-serif;font-size:35px;margin-top:28px;color:#f5cc67;font-weight:700;}}
</style><div id="{id}-root" data-composition-id="{id}" data-width="1920" data-height="1080" data-duration="{d}"><div id="{id}-text" class="text-block {pos}">{body}</div></div>
<script>const tl=gsap.timeline({{paused:true}});tl.fromTo('#{id}-text',{{y:26,opacity:0}},{{y:0,opacity:1,duration:.55,ease:'power3.out'}},.15);tl.to('#{id}-text',{{opacity:0,duration:.3}}, {d-.35});window.__timelines['{id}']=tl;</script></template></body></html>'''
    (C/f'{id}.html').write_text(comp,encoding='utf-8')
    hosts.append(f'<div id="host-{id}" data-composition-id="{id}" data-composition-src="compositions/{id}.html" data-start="{a}" data-duration="{d}" data-width="1920" data-height="1080" data-track-index="2"></div>')
    story.append(f'## Frame {i+1}\nstatus: animated\nsrc: compositions/{id}.html\nstart: {a}\nduration: {d}\nmotion: multi-phase-camera (live runtime camera), explicit transform/opacity entrance\nbeat: {kicker}; {detail}\n')

caption=[];subs=[];num=1
def stamp(t):
    ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
for v in voices:
    # Timings estimated within each known synthesized segment; source transcript preserved.
    import re
    phrases=[s.strip() for s in re.split(r'(?<=[.!?])\s+',v['text']) if s.strip()]
    weights=[len(p.split()) for p in phrases];total=sum(weights);offset=0
    for p,w in zip(phrases,weights):
        start=v['start']+v['duration']*offset/total;dur=v['duration']*w/total;offset+=w
        caption.append(f'<div id="caption-{num}" class="caption clip" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="4">{html.escape(p)}</div>')
        subs.append(f'{num}\n{stamp(start)} --> {stamp(start+dur)}\n{p}\n');num+=1
(R/'captions.srt').write_text('\n'.join(subs),encoding='utf-8')
(R/'STORYBOARD.md').write_text('# Crop Harvest 45 seconds\n\n'+ '\n'.join(story),encoding='utf-8')
(R/'design.md').write_text('# Design\nEarth green #0e2018, cream #fff4d6, harvest gold #f5cc67. Live game is focal; narrow letterbox anchors. Georgia bold titles and Montserrat labels/captions, local fonts. No fabricated gameplay images. Subtitles clear below composition overlays. Credits visible five seconds.\n',encoding='utf-8')
index=f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Crop Harvest — 45 giây</title><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>
@font-face{{font-family:'Georgia';src:url('media/georgiab.ttf');font-weight:700;}}
body{{margin:0;background:#0e2018;}}#root{{width:100%;height:100%;position:relative;overflow:hidden;}}
.footage{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;}}
[data-composition-src]{{position:absolute;inset:0;z-index:3;}}
.letterbox{{position:absolute;left:0;right:0;height:68px;background:#0e2018;z-index:7;}}.top{{top:0;}}.bottom{{bottom:0;}}
.caption{{position:absolute;left:100px;right:100px;bottom:82px;z-index:6;font-family:'Montserrat',sans-serif;font-size:42px;font-weight:700;color:#fff4d6;text-align:center;line-height:1.35;background:rgba(14,32,24,.95);padding:14px 30px;border-radius:10px;}}
.caption div{{font-family:'Montserrat',sans-serif;font-size:42px;font-weight:700;color:#fff4d6;text-align:center;line-height:1.35;background:rgba(14,32,24,.95);padding:14px 30px;max-width:1570px;border-radius:10px;}}
.tag{{position:absolute;left:100px;top:80px;font:700 26px 'Montserrat',sans-serif;color:#fff4d6;background:#0e2018;padding:10px 18px;z-index:4;}}
</style></head><body><div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="45">
{video}{''.join(hosts)}{audios}{''.join(caption)}
<div class="letterbox top"></div><div class="letterbox bottom"></div>
<div id="tag-runner" class="tag clip" data-start="27.2" data-duration="2.8" data-track-index="3">FARM RUNNER</div>
<div id="tag-numbers" class="tag clip" data-start="30" data-duration="2.2" data-track-index="3">NUMBER GAME</div>
<div id="tag-model" class="tag clip" data-start="32.2" data-duration="2.8" data-track-index="3">FARM MODEL ON PC</div>
</div><script>const tl=gsap.timeline({{paused:true}});window.__timelines['main']=tl;</script></body></html>'''
(R/'index.html').write_text(index,encoding='utf-8')
print('Composition ready, voice ends at',round(cursor,2),'seconds')
