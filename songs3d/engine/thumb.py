"""python thumb.py <episode> <seconds> "WHO'S INSIDE?"  -> build/thumbnail.jpg (1280x720). Look at it."""
import sys,io,os
E=os.path.abspath(sys.argv[1]); sys.argv=[sys.argv[0],E,'video']+sys.argv[2:]
import render
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b,g=render.page(p,'video'); g.evaluate('setup([])'); im=Image.open(io.BytesIO(render.shot(g,float(sys.argv[3])))).resize((1280,720),Image.LANCZOS); b.close()
d=ImageDraw.Draw(im); size=170
while True:
    f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',size); f.set_variation_by_axes([900])
    if d.textlength(sys.argv[4],font=f)<1160 or size<70: break
    size-=6
d.text((640,24+size*.6),sys.argv[4],font=f,anchor='mm',fill='#ffd21f',stroke_width=int(size*.11),stroke_fill='#43207a'); im.save(E+'/build/thumbnail.jpg',quality=92); print(E+'/build/thumbnail.jpg')
