from pathlib import Path
import subprocess,re,json,wave,numpy as np,shutil
R=Path('Evidence/crop-harvest-boss-45s');p=R/'media/boss-continuous-en.wav';raw=R/'media/boss-continuous-raw.wav'
if not raw.exists():shutil.copy2(p,raw)
ff=str(Path('Evidence/crop-harvest-45s/tools/ffmpeg.exe').resolve())
log=subprocess.run([ff,'-hide_banner','-i',str(raw),'-af','silencedetect=noise=-38dB:d=0.28','-f','null','-'],capture_output=True,text=True).stderr
starts=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)];ends=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
with wave.open(str(raw)) as w:sr=w.getframerate();samples=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16)
removes=[(a+.10,b) for a,b in zip(starts,ends) if b>a+.10]
parts=[];last=0
for a,b in removes:parts.append(samples[last:int(a*sr)]);last=int(b*sr)
parts.append(samples[last:]);data=np.concatenate(parts);temp=R/'media/boss-continuous-tight.wav'
with wave.open(str(temp),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(data.tobytes())
speed=len(data)/sr/43.8
subprocess.run([ff,'-y','-loglevel','error','-i',str(temp),'-af',f'atempo={speed:.8f}','-ar','48000',str(p)],check=True)
def map_time(t):return (t-sum(max(0,min(t,b)-a) for a,b in removes if t>a))/speed
entries=json.loads((R/'audio-timing.json').read_text(encoding='utf-8'))
for e in entries:
 old=e['start']-.6;end=old+e['duration'];e['start']=.6+map_time(old);e['duration']=map_time(end)-map_time(old)
with wave.open(str(p)) as w:duration=w.getnframes()/w.getframerate()
entries[-1]['duration']=.6+duration-entries[-1]['start']
(R/'audio-timing.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
m=json.loads((R/'continuous-voice.json').read_text());m['duration']=duration;m['removedSilences']=removes;m['tightenTempo']=speed;(R/'continuous-voice.json').write_text(json.dumps(m,indent=2),encoding='utf-8')
print('Removed prolonged pauses',removes,'final duration',duration)
