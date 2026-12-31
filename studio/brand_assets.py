"""Generate original Offbeat brand assets using bundled, OFL-licensed fonts."""
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
INK, GREEN, LIME = '#0b0c0d', '#173929', '#D9F767'

def font(name, size):
    face = TTFont(ASSETS / 'studio/fonts' / name)
    face.flavor = None
    stream = BytesIO(); face.save(stream); stream.seek(0)
    return ImageFont.truetype(stream, size)

def mark(size=256):
    s=4; n=size*s; im=Image.new('RGB',(n,n),GREEN); d=ImageDraw.Draw(im)
    def box(x1,y1,x2,y2): return tuple(round(v*n/256) for v in (x1,y1,x2,y2))
    d.arc(box(52,48,204,200), 36, 331, fill=LIME, width=round(29*n/256))
    d.ellipse(box(177,163,211,197), fill=LIME)
    return im.resize((size,size),Image.Resampling.LANCZOS)

def main():
    icon=mark(); icon.save(ASSETS/'brand-mark.png',optimize=True)
    card=Image.new('RGB',(1200,630),INK); d=ImageDraw.Draw(card)
    card.paste(mark(104),(68,66)); d.text((193,96),'INDEPENDENT SOFTWARE STUDIO',font=font('DMSans.woff',22),fill=LIME)
    d.text((64,239),'Offbeat Studios',font=font('SpaceGrotesk.woff',97),fill='#f2f4ef')
    d.text((68,369),'Make things a little differently.',font=font('DMSans.woff',36),fill='#b8beb6')
    d.line((68,500,1132,500),fill='#3c413b',width=2)
    d.text((68,537),'Apps · Development previews',font=font('DMSans.woff',26),fill='#b8beb6')
    d.text((1132,537),'Independent software',anchor='ra',font=font('DMSans.woff',26),fill=LIME)
    card.save(ASSETS/'social-preview.png',optimize=True)
    for name in ['brand-mark.png','social-preview.png']:
        (ROOT/'goodbyte-studio-site/assets'/name).write_bytes((ASSETS/name).read_bytes())
if __name__=='__main__': main()
