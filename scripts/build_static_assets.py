from pathlib import Path
import base64
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets'
OUT.mkdir(exist_ok=True)
BG='#080F0B'; SURFACE='#111B15'; BORDER='#315D40'; GREEN='#70EF9B'; AMBER='#ECC45D'; TEXT='#E9E5D9'; MUTED='#84998A'
STYLE=f'''<style><![CDATA[
text{{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;fill:{TEXT}}}
.prompt{{fill:{GREEN};font-weight:700}} .muted{{fill:{MUTED}}} .amber{{fill:{AMBER}}}
.cursor{{animation:blink 1.15s steps(1,end) infinite}} .led{{animation:pulse 3s ease-in-out infinite}} .led2{{animation:pulse 3.7s ease-in-out 1s infinite}} .packet{{animation:packet 4s linear infinite}}
@keyframes blink{{50%{{opacity:0}}}} @keyframes pulse{{50%{{opacity:.35}}}} @keyframes packet{{0%,80%,100%{{opacity:0}} 10%,30%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.cursor,.led,.led2,.packet{{animation:none!important}}}}
]]></style>'''
def svg(name,w,h,body):
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img">{STYLE}<rect width="{w}" height="{h}" fill="{BG}"/><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="12" fill="none" stroke="{GREEN}" stroke-width="2"/>{body}</svg>\n'
    (OUT/name).write_text(s)

def txt(x,y,s,size=20,cls='',extra=''):
    import html
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" {extra}>{html.escape(s)}</text>'

# Header: original optimized pixel-art vignette in a self-contained SVG.
header_png=base64.b64encode((OUT/'art'/'header-tux.png').read_bytes()).decode()
b=txt(34,58,'SIDDHARTH',43,extra='font-weight="800"')+txt(300,58,'// DEV CONSOLE',35,'amber','font-weight="700"')
b+=f'<circle cx="45" cy="92" r="7" fill="{GREEN}" class="led"/>'+txt(62,99,'ONLINE',22,'prompt')+txt(157,99,'(probably)',20)
b+=txt(35,132,'Host: cai-server   |   Shell: bash   |   Sleep: optional',18,'muted')+f'<rect x="638" y="116" width="10" height="19" fill="{GREEN}" class="cursor"/>'
b+=f'<image x="690" y="3" width="196" height="188" href="data:image/png;base64,{header_png}"/>'
for y in (122,142,161):
 b+=f'<rect x="796" y="{y}" width="7" height="4" fill="{GREEN}" class="led"/><rect x="812" y="{y}" width="5" height="4" fill="{AMBER}" class="led2"/>'
svg('header.svg',900,197,b)

# Decorative statuses, clearly labelled as such in README.
b=txt(30,43,'$ systemctl --user status siddharth',25,'prompt')
for i,(name,state,color) in enumerate([('backend.service','active',GREEN),('devops.service','active',GREEN),('ai-experiments','running',GREEN),('sleep.service','degraded',AMBER)]):
 y=82+i*38
 b+=f'<circle cx="49" cy="{y-6}" r="7" fill="{color}" class="{"led2" if i%2 else "led"}"/>'+txt(73,y,name,20)+txt(390,y,state,20,'amber' if i==3 else 'prompt')
b+=txt(30,230,'Decorative service states — no live monitoring.',16,'muted')
svg('system-status.svg',900,250,b)

# Isometric room artwork, embedded locally with animated overlay LEDs.
room_png=base64.b64encode((OUT/'art'/'server-room.png').read_bytes()).decode()
b=txt(32,47,'$ ssh cai-server',26,'prompt')
b+=f'<image x="30" y="66" width="840" height="472" href="data:image/png;base64,{room_png}"/>'
for x,y,color,cls in ((540,258,GREEN,'led'),(558,258,AMBER,'led2'),(574,258,GREEN,'led'),(540,290,GREEN,'led2'),(558,290,GREEN,'led'),(715,385,GREEN,'led'),(736,385,AMBER,'led2')):
 b+=f'<rect x="{x}" y="{y}" width="5" height="4" fill="{color}" class="{cls}"/>'
b+=txt(45,568,'CAI server / self-hosting, CI/CD & infrastructure experiments',18)+txt(45,595,'Uptime is a feature. Backups are a lifestyle.',20,'amber','font-style="italic"')
svg('server-room.svg',900,620,b)

b=txt(32,52,'$ sudo systemctl start sleep',27,'prompt')+txt(33,92,'|  Job queued. ETA unknown.',22)
b+=f'<rect x="704" y="32" width="142" height="60" fill="{SURFACE}" stroke="{BORDER}"/>'+txt(722,70,'zzz',30,'amber')
svg('footer.svg',900,120,b)

# Small, independent GIF alternatives. Default frames contain meaningful lit states.
from PIL import ImageFont
for name,kind in [('cursor.gif','cursor'),('rack-leds.gif','leds')]:
 frames=[]
 for i in range(8):
  im=Image.new('RGB',(128,32),BG); d=ImageDraw.Draw(im)
  if kind=='cursor':
   d.text((8,6),'$ _' if i<4 else '$  ',fill=GREEN)
  else:
   d.rectangle((4,5,123,27),outline=BORDER,width=2)
   for j in range(5):
    d.rectangle((15+j*21,12,25+j*21,20),fill=GREEN if (i+j)%4 else AMBER)
  frames.append(im)
 frames[0].save(OUT/name,save_all=True,append_images=frames[1:],duration=180,loop=0,optimize=True)
