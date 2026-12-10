from pathlib import Path
import subprocess
from PIL import Image,ImageDraw
R=Path('.');q=R/'export-qa';q.mkdir(exist_ok=True)
ff=str(Path('../crop-harvest-45s/tools/ffmpeg.exe').resolve());source='D:/Unity3D/CropHarvest_Village_Boss_45s_EN_Female_VI.mp4'
times=[2,6,14,20.5,30,42];sheet=Image.new('RGB',(1920,770),(20,20,24));draw=ImageDraw.Draw(sheet)
for i,t in enumerate(times):
 p=q/f'frame-{t}.png';subprocess.run([ff,'-y','-loglevel','error','-ss',str(t),'-i',source,'-frames:v','1','-vf','scale=640:360',str(p)],check=True)
 im=Image.open(p);x=(i%3)*640;y=(i//3)*385;draw.text((x+10,y+5),f'{t}s',fill='white');sheet.paste(im,(x,y+25))
sheet.save(q/'contact-sheet.jpg',quality=92)
print(q/'contact-sheet.jpg')
