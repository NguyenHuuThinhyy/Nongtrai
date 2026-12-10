import asyncio, json, pathlib, subprocess
import edge_tts, imageio_ffmpeg

ROOT = pathlib.Path(__file__).parent
async def main():
    media=ROOT/'media'; media.mkdir(exist_ok=True)
    lines=[s.strip() for s in (ROOT/'narration.txt').read_text(encoding='utf-8').splitlines() if s.strip()]
    results=[]
    for i,line in enumerate(lines):
        out=media/f'voice-{i:02}.mp3'
        for attempt in range(6):
            try:
                if not out.exists() or out.stat().st_size < 1000:
                    await edge_tts.Communicate(line,'vi-VN-NamMinhNeural',rate='+0%',pitch='+0Hz').save(str(out))
                if out.stat().st_size < 1000: raise RuntimeError('empty audio')
                break
            except Exception as e:
                print(f'voice {i} attempt {attempt+1}: {type(e).__name__}',flush=True)
                if attempt==5: raise
                await asyncio.sleep(2)
        proc=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-i',str(out),'-f','null','-'],capture_output=True,text=True)
        import re
        match=re.search(r'Duration: (\d+):(\d+):([\d.]+)',proc.stderr)
        duration=int(match[1])*3600+int(match[2])*60+float(match[3])
        results.append(dict(text=line,src=f'media/{out.name}',duration=duration))
        print(f'voice {i}: {duration:.2f}s',flush=True)
    (ROOT/'voice-timing.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Total voice duration',sum(x['duration'] for x in results))
asyncio.run(main())
