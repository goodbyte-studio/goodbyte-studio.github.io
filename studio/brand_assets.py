"""Reproducible original split-O identity and social card; typography from bundled OFL font."""
from pathlib import Path
from io import BytesIO
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'
IVORY, INK, PAPER, ACID='#f5f2e9','#0b0c0d','#f2f1ee','#d9f767'
def font(size,weight=650):
    f=TTFont(ASSETS/'studio/fonts/DMSans.woff')
    f=instantiateVariableFont(f,{'wght':weight,'opsz':14},inplace=True);f.flavor=None
    stream=BytesIO();f.save(stream);stream.seek(0)
    return ImageFont.truetype(stream,size)
def mark(size=512,fg='#151515',bg=IVORY):
    # Exact approved variant 02: 30-degree slice, 25px offset, 12px gap.
    n=1024; yy,xx=np.mgrid[0:n,0:n]/2-256
    theta=math.radians(30); ux,uy=math.cos(theta),math.sin(theta)
    line=xx*(-uy)+yy*ux; shift=np.where(line<0,-25,25)
    X=xx-shift*ux;Y=yy-shift*uy
    outer=(X/156)**2+(Y/164)**2<=1
    inner=(X/86)**2+(Y/94)**2<1
    alpha=(outer&~inner&(abs(line)>=6)).astype('uint8')*255
    result=Image.new('RGB',(n,n),bg);result.paste(fg,(0,0),Image.fromarray(alpha))
    return result.resize((size,size),Image.Resampling.LANCZOS)
def main():
    icon=mark(512);icon.resize((256,256),Image.Resampling.LANCZOS).save(ASSETS/'brand-mark.png',optimize=True)
    card=Image.new('RGB',(1200,630),INK);d=ImageDraw.Draw(card)
    card.paste(mark(470,ACID,INK),(655,81))
    d.text((76,161),'The Offbeat',font=font(91,700),fill=PAPER,anchor='lt')
    d.text((76,259),'Studio',font=font(91,700),fill=PAPER,anchor='lt')
    d.line((76,384,625,384),fill='#555952',width=1)
    d.text((76,425),'Make things a little differently.',font=font(27,420),fill=PAPER,anchor='lt')
    card.save(ASSETS/'social-preview.png',optimize=True)
    for name in ['brand-mark.png','social-preview.png']:
        (ROOT/'goodbyte-studio-site/assets'/name).write_bytes((ASSETS/name).read_bytes())
if __name__=='__main__':main()
