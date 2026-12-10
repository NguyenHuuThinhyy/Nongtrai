from pathlib import Path
import json,subprocess,re,wave,numpy as np
R=Path('.');ff=str(Path('../crop-harvest-45s/tools/ffmpeg.exe').resolve());entries=json.loads((R/'audio-timing.json').read_text(encoding='utf-8'));parts=[];removed=[]
for i,e in enumerate(entries):
 p=R/f'media/female-phrase-{i}.wav'
 log=subprocess.run([ff,'-hide_banner','-i',str(p),'-af','silencedetect=noise=-38dB:d=0.22','-f','null','-'],capture_output=True,text=True).stderr
 with wave.open(str(p)) as w: sr=w.getframerate();data=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16)
 starts=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)];ends=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
 if len(ends)<len(starts):ends.append(len(data)/sr)
 ranges=[(a+.06,b) for a,b in zip(starts,ends) if b>a+.06]
 chunks=[];last=0
 for a,b in ranges:chunks.append(data[last:int(a*sr)]);last=int(b*sr)
 chunks.append(data[last:]);tight=np.concatenate(chunks);temp=R/f'media/female-tight-{i}.wav';out=R/f'media/female-final-{i}.wav'
 with wave.open(str(temp),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(tight.tobytes())
 speed=len(tight)/sr/e['duration']
 subprocess.run([ff,'-y','-loglevel','error','-i',str(temp),'-af',f'atempo={speed:.8f},apad','-t',str(e['duration']),'-ar','48000','-ac','1',str(out)],check=True)
 with wave.open(str(out)) as w:parts.append(w.readframes(w.getnframes()))
 removed.append(dict(phrase=i,removed=ranges,tempo=speed))
with wave.open(str(R/'media/village-story-female-en.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes(b''.join(parts))
m=json.loads((R/'continuous-voice.json').read_text());m['silenceTightening']=removed;(R/'continuous-voice.json').write_text(json.dumps(m,indent=2),encoding='utf-8');print('Continuous voice tightened without changing scene cue times')
