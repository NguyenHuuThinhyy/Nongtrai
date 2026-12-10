import asyncio, json, pathlib, subprocess, wave, re
import edge_tts
R=pathlib.Path(__file__).parent
ff=str((R/'../crop-harvest-45s/tools/ffmpeg.exe').resolve())
clauses=[('I came here looking for a little peace and a fresh start', 'Tôi đến đây, mong tìm chút bình yên và một khởi đầu mới'), ('I planted seeds, gathered golden harvests and cared for my animals, watching this quiet village slowly become my home', 'Tôi gieo hạt, thu hoạch, chăm đàn vật nuôi, nhìn ngôi làng nhỏ dần trở thành nhà của mình'), ('There were fish to catch, warm meals to cook and orders to deliver, every small task gave me another reason to stay', 'Câu cá, nấu những bữa ăn, giao từng đơn hàng, mỗi công việc nhỏ lại cho tôi một lý do để ở lại'), ('Then the mist arrived, the fields went silent, and something ancient woke beyond the trees', 'Rồi màn sương xuất hiện, cánh đồng im bặt, một thứ cổ xưa thức giấc sau hàng cây'), ('A towering golem emerged from the shadows, I reached for my sword, took a breath and stepped into its path', 'Golem khổng lồ hiện ra từ bóng tối, tôi cầm kiếm, hít một hơi rồi bước ra đối mặt'), ('I slipped past its fists, cut through the ice and struck back, faster, closer, one more hit, I had found my home here, and I was going to protect it', 'Tôi lách qua cú đấm, xuyên luồng băng rồi phản công, nhanh hơn, áp sát, thêm một đòn! Tôi đã tìm thấy ngôi nhà của mình và sẽ bảo vệ nơi này'), ('In Crop Harvest, grow your village, uncover its secrets and fight for the world you build, come find your courage and begin your own story', 'Trong Crop Harvest, xây ngôi làng, khám phá bí mật và chiến đấu vì thế giới của bạn, hãy bắt đầu câu chuyện của riêng mình')]
marks=[.6,3.941,9.832,17.424,21.868,27.918,36.947,44.385]
text=', '.join(c[0] for c in clauses)+'.'
async def main():
 audio=bytearray(); bounds=[]
 async for event in edge_tts.Communicate(text,'en-US-AriaNeural',rate='+35%',pitch='+2Hz',boundary='WordBoundary').stream():
  if event['type']=='audio': audio.extend(event['data'])
  elif event['type']=='WordBoundary': bounds.append({'offset':event['offset']/1e7,'duration':event['duration']/1e7,'text':event['text']})
 mp3=R/'media/village-story-female-source.mp3';mp3.write_bytes(audio)
 raw=R/'media/village-story-female-source.wav'
 subprocess.run([ff,'-y','-loglevel','error','-i',str(mp3),'-ar','48000','-ac','1',str(raw)],check=True)
 with wave.open(str(raw)) as w: rawdur=w.getnframes()/w.getframerate()
 cursor=0; chunks=[];entries=[]
 for i,(en,vi) in enumerate(clauses):
  a=bounds[cursor]['offset'];cursor+=len(en.split());b=bounds[cursor]['offset'] if cursor<len(bounds) else rawdur
  # One continuous source, retimed phrase by phrase to preserve scene cues.
  # Every output phrase immediately follows the previous one in a single WAV.
  target=marks[i+1]-marks[i];speed=(b-a)/target
  out=R/f'media/female-phrase-{i}.wav'
  subprocess.run([ff,'-y','-loglevel','error','-ss',str(a),'-t',str(b-a),'-i',str(raw),'-af',f'atempo={speed:.8f},apad','-t',str(target),'-ar','48000','-ac','1',str(out)],check=True)
  with wave.open(str(out)) as w: chunks.append(w.readframes(w.getnframes()))
  entries.append(dict(start=marks[i],duration=target,src='media/village-story-female-en.wav',text=en,caption=vi))
 out=R/'media/village-story-female-en.wav'
 with wave.open(str(out),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes(b''.join(chunks))
 duration=sum(len(c) for c in chunks)/2/48000
 (R/'audio-timing.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'continuous-voice.json').write_text(json.dumps(dict(start=.6,duration=duration,src='media/village-story-female-en.wav',boundaries=bounds,rate='+35%',pitch='+2Hz',words=len(text.split()),wordsPerMinute=len(text.split())/duration*60,sceneAligned=True),indent=2),encoding='utf-8')
 (R/'narration.txt').write_text(text,encoding='utf-8')
 (R/'KICH-BAN.md').write_text('# Female continuous village story\n\nEN: '+text+'\n\nVI: '+'. '.join(c[1] for c in clauses)+'.\n\nOne English female narration track, faster phrasing, Vietnamese subtitles, scene cues preserved.',encoding='utf-8')
 print(json.dumps(dict(words=len(text.split()),duration=duration,wordsPerMinute=len(text.split())/duration*60,boundaries=len(bounds))))
asyncio.run(main())
