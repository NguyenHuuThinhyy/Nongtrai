import asyncio,pathlib,json,re,subprocess,wave
import edge_tts,imageio_ffmpeg
R=pathlib.Path(__file__).parent
lines=[
(4.1,4.9,'Looks peaceful, right? Wait until the sun goes down.','Yên bình đấy nhỉ? Đợi đến khi mặt trời lặn đã.'),
(9.2,5.3,"Something is waking up. And it doesn't want you here.",'Có thứ gì đó đang thức giấc. Và nó không muốn bạn ở đây.'),
(15.0,6.7,'Grab your sword. Keep moving. When it swings, get out of the way.','Cầm kiếm lên. Đừng đứng yên. Nó vung tay là phải né ngay.'),
(23.0,5.7,"Now it's angry. Stay close. Watch for your opening.",'Nó nổi giận rồi. Bám sát. Chờ cơ hội phản công.'),
(30.0,4.3,"One more hit. You've got this.",'Thêm một đòn nữa thôi. Bạn làm được mà.'),
(35.0,4.6,'Build your farm. Face what lurks beyond it.','Dựng xây nông trại. Đối mặt với hiểm nguy ngoài kia.'),
(40.05,4.6,'Crop Harvest. Ready to step into the dark?','Crop Harvest. Sẵn sàng bước vào bóng tối chưa?')]
async def main():
 out=[]
 for i,(start,slot,en,vi) in enumerate(lines):
  mp3=R/'media'/f'boss-voice-{i:02}.mp3'
  for attempt in range(6):
   try:
    if not mp3.exists() or mp3.stat().st_size<1000:await edge_tts.Communicate(en,'en-US-GuyNeural',rate='-2%',pitch='-5Hz').save(str(mp3))
    if mp3.stat().st_size<1000:raise RuntimeError('empty')
    break
   except Exception as e:
    print('retry',i,attempt,type(e).__name__,flush=True)
    if attempt==5:raise
    await asyncio.sleep(2)
  ff=imageio_ffmpeg.get_ffmpeg_exe();info=subprocess.run([ff,'-i',str(mp3),'-f','null','-'],capture_output=True,text=True).stderr;m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',info);raw=int(m[1])*3600+int(m[2])*60+float(m[3]);speed=max(1,raw/slot)
  wav=R/'media'/f'boss-narration-{i:02}.wav';subprocess.run([ff,'-y','-loglevel','error','-i',str(mp3),'-af',f'atempo={speed:.5f}','-ar','48000','-ac','1',str(wav)],check=True)
  with wave.open(str(wav)) as w:dur=w.getnframes()/w.getframerate()
  out.append(dict(start=start,duration=dur,src=f'media/{wav.name}',text=en,caption=vi));print('voice',i,round(dur,2),flush=True)
 (R/'audio-timing.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'narration.txt').write_text('\n'.join(v['text'] for v in out),encoding='utf-8')
 (R/'KICH-BAN.md').write_text('# Boss trailer — 45s\nEnglish male voice; Vietnamese subtitles.\n\n'+'\n\n'.join(f'{v["start"]:.2f}–{v["start"]+v["duration"]:.2f}s\nEN: {v["text"]}\nVI: {v["caption"]}' for v in out),encoding='utf-8')
asyncio.run(main())
