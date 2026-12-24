from build import *
from PIL import Image,ImageDraw
import io,math,subprocess,tempfile,concurrent.futures
from xml.etree import ElementTree as ET
def frame(j):
 svg=maps[max(0,j-8)][0]
 if j<9:
  svg=svg.replace('Traffic simulation',scenes[j][0]).replace('The two private servers share the same ticket table and attachment bucket.',scenes[j][1])
  if j==4:svg=svg.replace('>CloudFront<','>Blocked<').replace('Caching disabled','IP outside allowlist')
  if j in (6,7):svg=svg.replace('EC2  ·  us-east-1a','Terminated' if j==6 else 'Starting EC2').replace('Private  ·  Flask / Gunicorn','Removed from service' if j==6 else 'Awaiting health checks',1)
  if j in (4,6,7):
   index=svg.index('id="40g336"' if j==4 else 'id="host0"')
   svg=svg[:index]+svg[index:].replace('stroke="#39526b"','stroke-width="3" stroke="'+(O if j==7 else R)+'"',1)
 ET.fromstring(svg)
 png=subprocess.run(['inkscape','--pipe','--export-type=png','--export-filename=-'],input=svg.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
 im=Image.open(io.BytesIO(png)).convert('RGB')
 im.resize((960,540)).save('../test%d.png'%j) if os.getenv('CHECK') else None
 if j==0:im.save('assets/AITS-preview.png')
 return im
with concurrent.futures.ThreadPoolExecutor(4) as ex:imgs=list(ex.map(frame,range(12)))
if os.getenv('CHECK'):quit()
# All four clean, presentation-ready PNG versions, without scenario captions.
for (svg,_),name in zip(maps,['AITS','Network','Data','Operations']):
 subprocess.run(['inkscape','--pipe','--export-type=png','--export-filename=assets/'+name+'.png'],input=svg.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
fps=20
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1600x900','-r',str(fps),'-i','-','-vcodec','libx264','-threads','5','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart','assets/AITS.mp4'],stdin=subprocess.PIPE)
for j,im in enumerate(imgs):
 paths=maps[max(0,j-8)][1]
 for f in range(84):
  pic=im.copy();draw=ImageDraw.Draw(pic,'RGBA')
  for idx,k in enumerate(paths if j>=9 else scenes[j][2].split()):
   c,pts=paths[k]
   if j==4:c=R
   segs=list(zip(pts,pts[1:]));u=sum(math.dist(a,b) for a,b in segs)*((f-4*(idx%3 if j>=9 else idx))%28)/28
   for a,b in segs:
    l=math.dist(a,b)
    if u<=l:
     x,y=[round(v+(w-v)*u/l) for v,w in zip(a,b)]
     for r,fill in [(10,c+'44'),(6,'white'),(5,c)]:draw.ellipse((x-r,y-r,x+r,y+r),fill)
     break
    u-=l
  proc.stdin.write(pic.tobytes())
proc.stdin.close();assert proc.wait()==0
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','assets/AITS.mp4','-filter_complex','fps=10,scale=1280:720:flags=lanczos,split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle','-loop','0','assets/AITS.gif'],check=True)
