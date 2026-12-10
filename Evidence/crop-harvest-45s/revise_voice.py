import asyncio, json, pathlib, subprocess, re, wave, html
import edge_tts, imageio_ffmpeg

R=pathlib.Path(__file__).parent
FF=imageio_ffmpeg.get_ffmpeg_exe()
# Vietnamese phrases and their English subtitle equivalents share each scene slot.
SCENES=[
 (0.25,5.5,[('Một khu vườn nhỏ, một niềm vui mỗi ngày.','A little garden. A little joy, every day.'),('Đây là Crop Harvest!','Welcome to Crop Harvest!')]),
 (6.1,8.5,[('Gieo hạt, tưới cây, chờ mùa bội thu.','Plant, water, and watch your harvest grow.'),('Chăm những bạn thú đáng yêu, rồi thong thả câu cá bên hồ.','Care for your furry friends, then unwind by the pond.')]),
 (15.05,4.7,[('Mang nông sản vào bếp, giao đơn và mở nhà hàng nhỏ của bạn.','Cook with your harvest, fill orders, and run your own restaurant.')]),
 (20.05,6.85,[('Thích khám phá hơn một chút?','Ready for a little adventure?'),('Hãy khai khoáng, xây dựng, rèn vũ khí và thử sức với những quái vật.','Mine, build, forge weapons, and take on monsters.')]),
 (27.25,7.35,[('Còn có Farm Runner, trò tìm số,','Try Farm Runner and the number game.'),('mô hình nông trại và trợ lý tiếng Việt nữa nhé!','Explore the farm model and your Vietnamese assistant, too!')]),
 (35.05,4.7,[('Phát triển bởi Tô Văn Tài, Nguyễn Hữu Thịnh và Nguyễn Quang Trường.','Developed by Tô Văn Tài, Nguyễn Hữu Thịnh, and Nguyễn Quang Trường.')]),
 (40.05,4.65,[('Crop Harvest.','Crop Harvest.'),('Cùng mình gieo những niềm vui mới, bạn nhé!','Let’s grow a little happiness together!')]),
]

async def main():
    voices=[];captions=[]
    for i,(start,slot,pairs) in enumerate(SCENES):
        text=' '.join(p[0] for p in pairs)
        mp3=R/'media'/f'female-vi-{i:02}.mp3'
        for attempt in range(6):
            try:
                if not mp3.exists() or mp3.stat().st_size<1000:
                    await edge_tts.Communicate(text,'vi-VN-HoaiMyNeural',rate='-3%',pitch='+3Hz').save(str(mp3))
                if mp3.stat().st_size<1000:raise RuntimeError('empty audio')
                break
            except Exception as e:
                print(f'voice {i}, retry {attempt+1}: {type(e).__name__}',flush=True)
                if attempt==5:raise
                await asyncio.sleep(2)
        info=subprocess.run([FF,'-i',str(mp3),'-f','null','-'],capture_output=True,text=True).stderr
        m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',info)
        raw=int(m[1])*3600+int(m[2])*60+float(m[3])
        speed=max(1,raw/slot)
        out=R/'media'/f'female-narration-{i:02}.wav'
        subprocess.run([FF,'-y','-loglevel','error','-i',str(mp3),'-af',f'atempo={speed:.5f}','-ar','48000','-ac','1',str(out)],check=True)
        with wave.open(str(out)) as w:dur=w.getnframes()/w.getframerate()
        if dur>slot+.06:raise RuntimeError('voice exceeds scene')
        voices.append(dict(text=text,src=f'media/{out.name}',start=start,duration=dur,voice='vi-VN-HoaiMyNeural',tempo=speed))
        total=sum(len(p[0].split()) for p in pairs);offset=0
        for vi,en in pairs:
            length=len(vi.split());duration=dur*length/total
            captions.append(dict(text=en,start=start+dur*offset/total,duration=duration));offset+=length
        print(f'female {i}: raw {raw:.2f}s; placed {dur:.2f}s at {start}, tempo {speed:.3f}',flush=True)
    s=(R/'index.html').read_text(encoding='utf-8')
    audios='\n'.join(f'<audio id="voice-{i}" data-audio-group="narration" src="{v["src"]}" data-start="{v["start"]:.3f}" data-duration="{v["duration"]:.3f}" data-track-index="5" data-volume="1"></audio>' for i,v in enumerate(voices))
    s=re.sub(r'<audio\b[^>]*\bid="voice-\d+"[^>]*></audio>','',s)
    s=s.replace('<audio ',audios+'\n<audio ',1)
    s=re.sub(r'<div\b[^>]*\bid="caption-\d+"[^>]*>.*?</div>','',s,flags=re.S)
    cap='\n'.join(f'<div id="caption-{i+1}" class="caption clip" lang="en" data-start="{v["start"]:.3f}" data-duration="{v["duration"]:.3f}" data-track-index="4">{html.escape(v["text"])}</div>' for i,v in enumerate(captions))
    s=re.sub(r'(<div\b[^>]*class="letterbox top"[^>]*>)',lambda m:cap+'\n'+m[1],s,count=1)
    (R/'index.html').write_text(s,encoding='utf-8')
    (R/'audio-timing.json').write_text(json.dumps(voices,ensure_ascii=False,indent=2),encoding='utf-8')
    (R/'english-caption-timing.json').write_text(json.dumps(captions,ensure_ascii=False,indent=2),encoding='utf-8')
    (R/'narration.txt').write_text('\n'.join(v['text'] for v in voices)+'\n',encoding='utf-8')
    def stamp(t):
        ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
    (R/'captions.srt').write_text('\n'.join(f'{i+1}\n{stamp(v["start"])} --> {stamp(v["start"]+v["duration"])}\n{v["text"]}\n' for i,v in enumerate(captions)),encoding='utf-8')
    print('Female Vietnamese narration and English subtitles ready.',flush=True)

asyncio.run(main())
