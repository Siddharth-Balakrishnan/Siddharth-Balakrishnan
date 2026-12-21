"""Create review-only GIFs that demonstrate the decorative LED animation."""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'preview'/'animations';OUT.mkdir(parents=True,exist_ok=True)
for name,points in [
 ('header-leds',[(119,136),(137,136),(119,158),(137,158),(119,179),(137,179)]),
 ('server-room-leds',[(519,194),(539,194),(519,230),(539,230),(680,321),(699,321)]),
]:
 src=ROOT/'assets'/'art'/('header-tux.png' if name.startswith('header') else 'server-room.png')
 base=Image.open(src).convert('RGBA')
 frames=[]
 for frame in range(4):
  im=base.copy();d=ImageDraw.Draw(im)
  for i,(x,y) in enumerate(points):
   color=('#70EF9B' if (frame+i)%3 else '#ECC45D')
   d.rectangle((x,y,x+3,y+3),fill=color)
  frames.append(im.convert('P',palette=Image.Palette.ADAPTIVE,colors=96))
 frames[0].save(OUT/(name+'.gif'),save_all=True,append_images=frames[1:],duration=450,loop=0,optimize=True,disposal=2)
 print(name,(OUT/(name+'.gif')).stat().st_size)
