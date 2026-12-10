from pathlib import Path
p=Path('build_boss.py');s=p.read_text(encoding='utf-8-sig')
a=s.index('events=json.loads');b=s.index('# Original score:',a)
s=s[:a]+'''source_events=json.loads((M/'impacts.json').read_text(encoding='utf-8'))['events']
# Village gameplay leads into the directed boss capture. Boss source plays at 1.86x.
shots=[
 (0,3.2,'village',0,1),(3.2,5.3,'village',4,1),(5.3,7.5,'village',6.8,1),
 (7.5,9.8,'village',9.3,1.1),(9.8,11.7,'village',13.2,1.25),
 (11.7,13.5,'village',16.2,1.2),(13.5,15.4,'village',18.9,1.1),
 (15.4,17.4,'village',40.8,1.2),(17.4,19.6,'village',22.3,1.3),
 (19.6,21.9,'boss',4.1,1.1)]
for a,b in [(21.9,23.4),(23.4,24.9),(24.9,26.4),(26.4,27.9),(27.9,29.4),(29.4,30.9),(30.9,32.4),(32.4,33.9),(33.9,35.4),(35.4,37.1)]:
 shots.append((a,b,'boss',8+(a-21.9)*1.86,1.86))
shots.extend([(37.1,38.6,'village',37.7,1.2),(38.6,40,'village',42.3,1.1),(40,45,'village',40,1)])
events=[]
for a,b,kind,source,rate in shots:
 if kind!='boss':continue
 for e in source_events:
  if source<=e['time']<source+(b-a)*rate:events.append(dict(e,time=a+(e['time']-source)/rate))
events.sort(key=lambda e:e['time']);hits=[];last=-9
for e in events:
 if e['time']-last>.70:hits.append(e);last=e['time']
(R/'edit-decisions.json').write_text(json.dumps(shots,indent=2),encoding='utf-8')
''' +s[b:]
s=s.replace('beat=60/144','beat=60/166').replace("energy=.18 if at<4 else .5 if at<8 else 1 if at<37 else .55","energy=.20 if at<3.2 else .5 if at<17.4 else .32 if at<21.9 else 1 if at<37.1 else .45")
s=s.replace('if at>16:', 'if at>21.9:').replace('[0.2,4,8,15,23,30,36,40]','[0.2,3.2,7.5,11.7,17.4,19.6,21.9,27.9,33.9,37.1,40]')
s=s.replace("('opening',4,'THE GOLEM AWAKENS','BEYOND THE FARM. INTO THE FIGHT.')","('opening',3.2,'A FRESH START','A QUIET VILLAGE. A DARK SECRET.')").replace("'FACE WHAT LURKS BEYOND','READY TO STEP INTO THE DARK?'","'BUILD YOUR WORLD. FACE THE UNKNOWN.','WRITE YOUR STORY.'")
a=s.index('shots=[(0,4)');b=s.index('continuous=json.loads',a)
s=s[:a]+'''video='\\n'.join(f'<video id="{kind}-shot-{i}" class="footage clip" data-layout-allow-overflow src="media/{"village-live.mp4" if kind=="village" else "boss-live-v3.mp4"}" muted playsinline data-start="{a:.3f}" data-duration="{b-a:.3f}" data-media-start="{source:.3f}" data-playback-rate="{rate}" data-track-index="0"></video>' for i,(a,b,kind,source,rate) in enumerate(shots))
''' +s[b:]
s=s.replace("intensity:.24", "intensity:.18")
s=s.replace('data-start="0" data-duration="4" data-track-index="2"','data-start="0" data-duration="3.2" data-track-index="2"')
a=s.index('<div id="tag-dodge"');b=s.index('{captions}{audio}',a)
s=s[:a]+'''<div id="tag-crops" class="chapter clip" data-start="3.2" data-duration="4.3" data-track-index="3">PLANT. GROW. HARVEST.</div>
<div id="tag-animals" class="chapter clip" data-start="7.5" data-duration="2.3" data-track-index="3">CARE FOR YOUR ANIMALS</div>
<div id="tag-fish" class="chapter clip" data-start="9.8" data-duration="1.9" data-track-index="3">CAST YOUR LINE</div>
<div id="tag-restaurant" class="chapter clip" data-start="11.7" data-duration="3.7" data-track-index="3">COOK. SERVE. DELIVER.</div>
<div id="tag-mist" class="chapter clip" data-start="17.4" data-duration="4.5" data-track-index="3">SOMETHING STIRS BEYOND THE FIELDS</div>
<div id="tag-fight" class="chapter clip" data-start="23.4" data-duration="6" data-track-index="3">DODGE. STRIKE. SURVIVE.</div>
''' +s[b:]
s=s.replace('Crop Harvest — Boss Battle','Crop Harvest — The Village Beyond').replace('at 144 BPM','at 166 BPM').replace('mapped to raw source time, preserved in cut timeline','remapped from source time into the recut timeline at each authored playback rate')
p.write_text(s,encoding='utf-8')
