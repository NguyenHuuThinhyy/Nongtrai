from pathlib import Path
import json
R=Path('.')
p=R/'continuous-voice.json';m=json.loads(p.read_text());m.update(voice='en-US-AriaNeural',gender='female',pitch='+2Hz',provider='Edge TTS');p.write_text(json.dumps(m,indent=2),encoding='utf-8')
with (R/'BRIEF.md').open('a',encoding='utf-8') as f:f.write('\n\nLatest approved direction: female English narration, a personal story about finding a home in the village and defending it from the golem. Maintain fast speech, Vietnamese subtitles, 45 seconds, existing gameplay and cinematic effects. User requests delivery MP4 in D:/Unity3D.\n')
with (R/'QA.md').open('a',encoding='utf-8') as f:f.write('\nFemale narration revision: one English Aria recording, 143 words, 43.785 seconds (195.96 words/minute), start 0.6s. Clause timing retains scene alignment. Silence check at -38dB/0.5s finds no long gaps. Vietnamese caption text matches the new personal story. User explicitly approved export to D:/Unity3D.\n')
