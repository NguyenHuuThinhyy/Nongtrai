import asyncio,json,pathlib,re,subprocess,wave
import edge_tts,imageio_ffmpeg
R=pathlib.Path(__file__).parent
clauses=[('I thought this village would be my fresh start', 'Tôi đã nghĩ ngôi làng này sẽ là khởi đầu mới của mình'), ('so I planted my first seeds, gathered the harvest and looked after the animals', 'Tôi gieo những hạt giống đầu tiên, thu hoạch và chăm sóc đàn vật nuôi'), ('there were fish to catch, meals to cook and orders to fill, every day I built a little more of my own world', 'Tôi câu cá, nấu ăn và hoàn thành đơn hàng, từng ngày xây dựng thế giới nhỏ của riêng mình'), ('until the mist rolled in and something stirred beyond the fields', 'Cho đến khi sương mù kéo đến và có thứ gì đó thức giấc ngoài cánh đồng'), ('a towering golem stepped out of the dark, I drew my sword and ran straight toward it', 'Một golem khổng lồ bước ra từ bóng tối, tôi rút kiếm và lao thẳng về phía nó'), ('I dodged its blows, broke through the ice and struck back, because this was more than a farm now, it was my home', 'Tôi né đòn, xuyên qua luồng băng rồi phản công, bởi nơi này giờ không chỉ là nông trại, mà là nhà của tôi'), ('in Crop Harvest, every peaceful day has an adventure waiting beyond it, come write your story', 'Trong Crop Harvest, sau mỗi ngày yên bình là một cuộc phiêu lưu đang chờ, hãy viết nên câu chuyện của bạn')]
text=', '.join(x[0] for x in clauses)+'?'
async def main():
 path=R/'media/village-story-en.mp3'; bounds=[]; audio=bytearray()
 async for event in edge_tts.Communicate(text,'en-US-GuyNeural',rate='+12%',pitch='-5Hz',boundary='WordBoundary').stream():
  if event['type']=='audio':audio.extend(event['data'])
  elif event['type']=='WordBoundary':bounds.append({'offset':event['offset']/1e7,'duration':event['duration']/1e7,'text':event['text']})
 path.write_bytes(audio)
 ff=imageio_ffmpeg.get_ffmpeg_exe();out=R/'media/village-story-en.wav'
 raw=subprocess.run([ff,'-i',str(path),'-f','null','-'],capture_output=True,text=True).stderr
 m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',raw);duration=int(m[1])*3600+int(m[2])*60+float(m[3]);speed=duration/43.8
 subprocess.run([ff,'-y','-loglevel','error','-i',str(path),'-af',f'atempo={speed:.6f}','-ar','48000','-ac','1',str(out)],check=True)
 with wave.open(str(out)) as w:duration=w.getnframes()/w.getframerate()
 timings=[];cursor=0
 for i,(en,vi) in enumerate(clauses):
  count=len(en.split());start=.6+(bounds[cursor]['offset']/speed if cursor<len(bounds) else duration*cursor/len(text.split()));cursor+=count
  end=.6+(bounds[cursor]['offset']/speed if cursor<len(bounds) else duration)
  timings.append(dict(start=start,duration=end-start,src='media/village-story-en.wav',text=en,caption=vi))
 (R/'audio-timing.json').write_text(json.dumps(timings,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'continuous-voice.json').write_text(json.dumps(dict(start=.6,duration=duration,src='media/village-story-en.wav',boundaries=bounds),indent=2),encoding='utf-8')
 (R/'narration.txt').write_text(text,encoding='utf-8');(R/'KICH-BAN.md').write_text('# Continuous boss narration\n\nEN: '+text+'\n\nVI: '+', '.join(x[1] for x in clauses)+'.\n\nSingle male English recording; no inserted pauses between clips.',encoding='utf-8')
 print('Continuous voice',duration,'words',len(text.split()),'boundaries',len(bounds),flush=True)
asyncio.run(main())
