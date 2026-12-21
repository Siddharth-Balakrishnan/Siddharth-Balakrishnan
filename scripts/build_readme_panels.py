"""Build self-contained, GitHub-friendly SVG panels for the static README copy."""
from pathlib import Path
import html, re, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'/'readme';OUT.mkdir(parents=True,exist_ok=True)
BG='#080F0B';SURFACE='#111B15';BORDER='#315D40';GREEN='#70EF9B';AMBER='#ECC45D';TEXT='#E9E5D9';MUTED='#84998A'
CSS=f'<style><![CDATA[text{{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;fill:{TEXT}}}.prompt{{fill:{GREEN};font-weight:700}}.amber{{fill:{AMBER}}}.muted{{fill:{MUTED}}}]]></style>'
def t(x,y,value,size=18,cls='',extra=''):
 return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" {extra}>{html.escape(value)}</text>'
def panel(name,w,h,body,mobile=False,bordered=True):
 border=f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="9" fill="none" stroke="{GREEN}" stroke-width="2"/>' if bordered else ''
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img">{CSS}<rect width="{w}" height="{h}" fill="{BG}"/>{border}{body}</svg>\n'
 target=OUT/'mobile' if mobile else OUT
 target.mkdir(parents=True,exist_ok=True)
 ET.fromstring(svg);(target/name).write_text(svg)

who=t(25,38,'$ whoami',25,'prompt')+t(25,78,'Siddharth Balakrishnan',25,extra='font-weight="700"')
for y,line in zip((108,132,156,180),[
 'Computer Science and Engineering undergraduate',
 'student who enjoys building backend systems,',
 'managing infrastructure, exploring AI and',
 'creating interactive 3D experiences.']):who+=t(25,y,line,18)
who+=f'<rect x="25" y="198" width="4" height="23" fill="{AMBER}"/>'+t(40,216,'I build things, break things, and figure out why.',17,'amber','font-style="italic"')
panel('whoami.svg',600,238,who,bordered=False)
mobile_who=t(20,38,'$ whoami',25,'prompt')+t(20,78,'Siddharth Balakrishnan',23,extra='font-weight="700"')
for y,line in zip((111,135,159,183,207,231),[
 'Computer Science and Engineering', 'undergraduate student who enjoys',
 'building backend systems, managing', 'infrastructure, exploring AI and',
 'creating interactive 3D', 'experiences.']):mobile_who+=t(20,y,line,17)
mobile_who+=f'<rect x="20" y="248" width="4" height="47" fill="{AMBER}"/>'
mobile_who+=t(35,267,'I build things, break things,',17,'amber','font-style="italic"')+t(35,291,'and figure out why.',17,'amber','font-style="italic"')
panel('whoami.svg',400,310,mobile_who,True,False)

panel('projects-heading.svg',600,60,t(25,39,'$ ls ~/projects',25,'prompt'),bordered=False)
panel('projects-heading.svg',400,60,t(20,39,'$ ls ~/projects',25,'prompt'),True,False)
projects=[
 ('sightline','3D stadium visibility and sponsorship analytics',False),
 ('deshran','AI-powered sports talent assessment',True),
 ('signlearn','Real-time sign language recognition',True),
 ('vectr','Game-based entrepreneurship learning',False),
 ('cai-server','Research server and infrastructure experiments',False),
 ('vr-level-one','VR onboarding environment to assess motion',False),
 ('extroverse','Immersive zoo of dinosaurs and endangered species',False),
]
for slug,desc,linked in projects:
 b=f'<path d="M25 23h9l4 4h13v17H25z" fill="none" stroke="{AMBER}" stroke-width="2"/>'
 b+=t(65,31,slug+'/',22,'prompt')
 if linked:b+=t(548,31,'↗',22,'amber')
 b+=t(65,55,desc,17)
 if slug=='vr-level-one':b+=t(65,77,'sickness and discomfort',17)
 panel(f'project-{slug}.svg',600,94 if slug=='vr-level-one' else 70,b,bordered=False)
 import textwrap
 lines=textwrap.wrap(desc,width=30,break_long_words=False)
 if slug=='vr-level-one':lines=['VR onboarding environment','to assess motion sickness','and discomfort']
 mb=f'<path d="M20 23h9l4 4h13v17H20z" fill="none" stroke="{AMBER}" stroke-width="2"/>'
 mb+=t(57,31,slug+'/',21,'prompt')
 if linked:mb+=t(356,31,'↗',22,'amber')
 for i,line in enumerate(lines):mb+=t(57,57+23*i,line,17)
 panel(f'project-{slug}.svg',400,72+23*(len(lines)-1),mb,True,False)

def icon(name,x,y):
 raw=(ROOT/'assets'/'logos'/f'{name}.svg').read_text()
 root=ET.fromstring(raw)
 inner=''.join(ET.tostring(child,encoding='unicode') for child in root)
 return f'<svg x="{x}" y="{y-16}" width="18" height="18" viewBox="0 0 128 128">{inner}</svg>'
def tools_line(y,entries):
 b='';x=25
 for label,logo,width in entries:
  if logo:b+=icon(logo,x,y);xx=x+23
  else:xx=x
  b+=t(xx,y,label,17)
  x+=width
 return b
b=t(25,38,'$ cat /etc/toolchain',25,'prompt')
b+=f'<path d="M24 52h552" stroke="{BORDER}"/>'
b+=t(25,76,'BACKEND & AI',18,'amber')
b+=tools_line(103,[('Java','java',96),('Spring Boot','spring',156),('Python','python',110),('FastAPI','fastapi',119)])
b+=tools_line(130,[('PostgreSQL','postgresql',158),('Oracle','oracle',102),('Ollama','ollama',111),('ONNX Runtime',None,150)])
b+=f'<path d="M24 147h552" stroke="{BORDER}"/>'
b+=t(25,170,'INFRASTRUCTURE',18,'amber')
b+=tools_line(197,[('Linux','linux',100),('Docker','docker',107),('Nginx','nginx',107),('GitHub Actions','githubactions',180)])
b+=tools_line(224,[('GitLab','gitlab',105),('Prometheus','prometheus',157),('Grafana','grafana',125)])
b+=f'<path d="M24 240h552" stroke="{BORDER}"/>'
b+=t(25,264,'GRAPHICS & APP DEVELOPMENT',18,'amber')
b+=tools_line(293,[('Unity','unity',110),('Blender','blender',120),('Three.js','threejs',130),('Flutter','flutter',120)])
panel('toolchain.svg',600,315,b,bordered=False)
mb=t(20,38,'$ cat /etc/toolchain',24,'prompt')
groups=[('BACKEND & AI',[
 [('Java','java',96),('Spring Boot','spring',156)],
 [('Python','python',110),('FastAPI','fastapi',119)],
 [('PostgreSQL','postgresql',158),('Oracle','oracle',102)],
 [('Ollama','ollama',111),('ONNX Runtime',None,150)]
]),('INFRASTRUCTURE',[
 [('Linux','linux',100),('Docker','docker',107),('Nginx','nginx',107)],
 [('GitHub Actions','githubactions',180),('GitLab','gitlab',105)],
 [('Prometheus','prometheus',157),('Grafana','grafana',125)]
]),('GRAPHICS & APP DEVELOPMENT',[
 [('Unity','unity',110),('Blender','blender',120)],
 [('Three.js','threejs',130),('Flutter','flutter',120)]
])]
y=57
for title,rows in groups:
 mb+=f'<path d="M20 {y}h360" stroke="{BORDER}"/>'
 mb+=t(20,y+24,title,17,'amber')
 for j,row in enumerate(rows):
  # Reuse the icon and text primitives with a narrow leading edge.
  x=20;ly=y+51+j*27
  for label,logo,width in row:
   if logo:mb+=icon(logo,x,ly);tx=x+23
   else:tx=x
   mb+=t(tx,ly,label,16)
   x+=width
 y+=57+len(rows)*27
panel('toolchain.svg',400,y+7,mb,True,False)

for name,label,symbol,width in [('linkedin','LinkedIn','in',108),('email','Email','@',86),('github','GitHub','<>',96)]:
 b=f'<rect x="1" y="1" width="{width-2}" height="40" rx="5" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>'
 b+=f'<rect x="7" y="10" width="21" height="21" rx="3" fill="{SURFACE}" stroke="{GREEN}"/>'
 if name=='github':
  b+=f'<path d="M11 18l2-5 4 2 3-2 3 5v4l-2 3-2 1v3h-4v-3l-2-1-2-3z" fill="{GREEN}"/>'
 else:b+=t(10,26,symbol,12,'prompt','font-weight="700"')
 b+=t(33,27,label,14,extra='font-weight="700"')
 panel(f'contact-{name}.svg',width,42,b,bordered=False)
print(f'Generated {len(list(OUT.glob("*.svg")))} README panels')
