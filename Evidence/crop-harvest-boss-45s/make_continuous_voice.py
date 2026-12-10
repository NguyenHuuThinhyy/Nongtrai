import asyncio,json,pathlib,re,subprocess,wave
import edge_tts,imageio_ffmpeg
R=pathlib.Path(__file__).parent
clauses=[
('Welcome to Crop Harvest, where a quiet day on the farm can turn into a fight for your life','Chào mừng đến với Crop Harvest, nơi một ngày yên bình trên nông trại có thể biến thành cuộc chiến sinh tồn'),
('as the mist rolls in, an ancient golem rises and every step brings you closer to danger','Khi sương mù kéo đến, golem cổ đại thức giấc, và mỗi bước chân đưa bạn gần hơn với hiểm nguy'),
('draw your sword, weave around its attacks and answer with a flurry of steel','Rút kiếm, lách qua từng đòn tấn công và phản công bằng những nhát chém dồn dập'),
('when the ground shakes, dodge the blast and rush back in','Khi mặt đất rung chuyển, né luồng xung kích rồi lao vào phản công'),
('keep your nerve, find your opening and make that final strike count','Giữ vững tinh thần, nắm lấy thời cơ và tung đòn kết liễu'),
('build your home, explore the unknown and face the darkness beyond your fields','Xây dựng mái ấm, khám phá miền đất lạ và đối mặt với bóng tối ngoài cánh đồng'),
('your adventure starts here in Crop Harvest, are you ready','Hành trình của bạn bắt đầu tại Crop Harvest, bạn đã sẵn sàng chưa')]
text=', '.join(x[0] for x in clauses)+'?'
async def main():
 path=R/'media/boss-continuous-en.mp3'; bounds=[]; audio=bytearray()
 async for event in edge_tts.Communicate(text,'en-US-GuyNeural',rate='+2%',pitch='-5Hz',boundary='WordBoundary').stream():
  if event['type']=='audio':audio.extend(event['data'])
  elif event['type']=='WordBoundary':bounds.append({'offset':event['offset']/1e7,'duration':event['duration']/1e7,'text':event['text']})
 path.write_bytes(audio)
 ff=imageio_ffmpeg.get_ffmpeg_exe();out=R/'media/boss-continuous-en.wav'
 raw=subprocess.run([ff,'-i',str(path),'-f','null','-'],capture_output=True,text=True).stderr
 m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',raw);duration=int(m[1])*3600+int(m[2])*60+float(m[3]);speed=duration/43.8
 subprocess.run([ff,'-y','-loglevel','error','-i',str(path),'-af',f'atempo={speed:.6f}','-ar','48000','-ac','1',str(out)],check=True)
 with wave.open(str(out)) as w:duration=w.getnframes()/w.getframerate()
 timings=[];cursor=0
 for i,(en,vi) in enumerate(clauses):
  count=len(en.split());start=.6+(bounds[cursor]['offset']/speed if cursor<len(bounds) else duration*cursor/len(text.split()));cursor+=count
  end=.6+(bounds[cursor]['offset']/speed if cursor<len(bounds) else duration)
  timings.append(dict(start=start,duration=end-start,src='media/boss-continuous-en.wav',text=en,caption=vi))
 (R/'audio-timing.json').write_text(json.dumps(timings,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'continuous-voice.json').write_text(json.dumps(dict(start=.6,duration=duration,src='media/boss-continuous-en.wav',boundaries=bounds),indent=2),encoding='utf-8')
 (R/'narration.txt').write_text(text,encoding='utf-8');(R/'KICH-BAN.md').write_text('# Continuous boss narration\n\nEN: '+text+'\n\nVI: '+', '.join(x[1] for x in clauses)+'.\n\nSingle male English recording; no inserted pauses between clips.',encoding='utf-8')
 print('Continuous voice',duration,'words',len(text.split()),'boundaries',len(bounds),flush=True)
asyncio.run(main())
