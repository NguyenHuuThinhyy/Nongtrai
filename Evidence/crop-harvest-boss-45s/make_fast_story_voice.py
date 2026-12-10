import asyncio, json, pathlib, subprocess, wave, re
import edge_tts
R=pathlib.Path(__file__).parent
ff=str((R/'../crop-harvest-45s/tools/ffmpeg.exe').resolve())
clauses=[
('I came to this village chasing a fresh start','Tôi đến ngôi làng này, mong tìm một khởi đầu mới'),
('First came the seeds, then the harvest, hungry animals, full baskets, and one more job before sunset','Gieo hạt, thu hoạch, chăm đàn vật nuôi, chất đầy giỏ rồi làm thêm chút nữa trước hoàng hôn'),
('I fished by the water, cooked fresh meals, filled orders and built a place of my own, one busy day at a time','Tôi câu cá, nấu những bữa ăn, hoàn thành đơn hàng, từng ngày xây dựng nơi chốn của riêng mình'),
('Then the mist rolled in, the fields fell silent, and something moved beyond the trees','Rồi sương mù kéo đến, cánh đồng im bặt, có thứ gì đó chuyển động sau hàng cây'),
('A giant golem stepped from the darkness, I gripped my sword, rushed in and braced for the first hit','Một golem khổng lồ bước ra từ bóng tối, tôi siết chặt thanh kiếm, lao lên đón đòn đầu tiên'),
('Dodge the slam, cut through the ice, strike before it turns, keep moving, keep fighting, no turning back, I would not let this monster take the home I had built','Né cú đập, xuyên qua luồng băng, ra đòn ngay! Tiếp tục chiến đấu, tôi sẽ không để quái vật cướp đi ngôi nhà mình đã xây'),
('This is Crop Harvest, build your village, face the darkness, grab your sword and make every adventure your own, your story starts right here','Đây là Crop Harvest, xây dựng ngôi làng, đối mặt bóng tối, cầm kiếm lên! Câu chuyện của bạn bắt đầu ngay tại đây')]
marks=[.6,3.941,9.832,17.424,21.868,27.918,36.947,44.385]
text=', '.join(c[0] for c in clauses)+'.'
async def main():
 audio=bytearray(); bounds=[]
 async for event in edge_tts.Communicate(text,'en-US-GuyNeural',rate='+35%',pitch='+0Hz',boundary='WordBoundary').stream():
  if event['type']=='audio': audio.extend(event['data'])
  elif event['type']=='WordBoundary': bounds.append({'offset':event['offset']/1e7,'duration':event['duration']/1e7,'text':event['text']})
 mp3=R/'media/village-story-fast-source.mp3';mp3.write_bytes(audio)
 raw=R/'media/village-story-fast-source.wav'
 subprocess.run([ff,'-y','-loglevel','error','-i',str(mp3),'-ar','48000','-ac','1',str(raw)],check=True)
 with wave.open(str(raw)) as w: rawdur=w.getnframes()/w.getframerate()
 cursor=0; chunks=[];entries=[]
 for i,(en,vi) in enumerate(clauses):
  a=bounds[cursor]['offset'];cursor+=len(en.split());b=bounds[cursor]['offset'] if cursor<len(bounds) else rawdur
  # One continuous source, retimed phrase by phrase to preserve scene cues.
  # Every output phrase immediately follows the previous one in a single WAV.
  target=marks[i+1]-marks[i];speed=(b-a)/target
  out=R/f'media/fast-phrase-{i}.wav'
  subprocess.run([ff,'-y','-loglevel','error','-ss',str(a),'-t',str(b-a),'-i',str(raw),'-af',f'atempo={speed:.8f},apad','-t',str(target),'-ar','48000','-ac','1',str(out)],check=True)
  with wave.open(str(out)) as w: chunks.append(w.readframes(w.getnframes()))
  entries.append(dict(start=marks[i],duration=target,src='media/village-story-fast-en.wav',text=en,caption=vi))
 out=R/'media/village-story-fast-en.wav'
 with wave.open(str(out),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes(b''.join(chunks))
 duration=sum(len(c) for c in chunks)/2/48000
 (R/'audio-timing.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'continuous-voice.json').write_text(json.dumps(dict(start=.6,duration=duration,src='media/village-story-fast-en.wav',boundaries=bounds,rate='+35%',pitch='+0Hz',words=len(text.split()),wordsPerMinute=len(text.split())/duration*60,sceneAligned=True),indent=2),encoding='utf-8')
 (R/'narration.txt').write_text(text,encoding='utf-8')
 (R/'KICH-BAN.md').write_text('# Faster continuous village story\n\nEN: '+text+'\n\nVI: '+'. '.join(c[1] for c in clauses)+'.\n\nOne English male narration track, faster phrasing, Vietnamese subtitles, scene cues preserved.',encoding='utf-8')
 print(json.dumps(dict(words=len(text.split()),duration=duration,wordsPerMinute=len(text.split())/duration*60,boundaries=len(bounds))))
asyncio.run(main())
