# Thumbnail A background: relit laptop shot (456, head darkened to an anonymous silhouette) + split brain model (497, CC0).
# usage: python3 thumb_compose.py <assets/img dir> <out.jpg> <x> <y> <gap> <brain height>   (used: 330 60 170 980)
import sys, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
d=sys.argv[1]
im=Image.open(d+'/456.jpg').convert('RGB'); W,H=im.size; k=W/640
scr=[(x*k,y*k) for x,y in [(12,112),(205,48),(250,185),(62,252)]]
m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon(scr,fill=255)
glow=Image.new('L',im.size,0); g=ImageDraw.Draw(glow); cx,cy=150*k,160*k
for r in range(60,0,-1): g.ellipse((cx-r*32,cy-r*24,cx+r*32,cy+r*24),fill=int(255*(1-r/60)**2.0))
glow=glow.filter(ImageFilter.GaussianBlur(80))
cool=Image.merge('RGB',[im.getchannel(0).point(lambda v:v*0.72),im.getchannel(1).point(lambda v:v*0.88),im.getchannel(2)])
lit=ImageEnhance.Brightness(ImageChops.multiply(cool,Image.merge('RGB',[glow]*3))).enhance(1.7)
out=ImageChops.lighter(ImageEnhance.Brightness(cool).enhance(0.16),lit)
screen=ImageEnhance.Brightness(cool).enhance(1.2).filter(ImageFilter.GaussianBlur(16))
out=Image.composite(screen,out,m.filter(ImageFilter.GaussianBlur(4)))
hm=Image.new('L',im.size,0); ImageDraw.Draw(hm).ellipse((300*k,-40*k,590*k,215*k),fill=255); hm=hm.filter(ImageFilter.GaussianBlur(50))
bg=Image.composite(ImageEnhance.Brightness(ImageEnhance.Contrast(out).enhance(0.7)).enhance(0.5),out,hm)
bg=bg.crop((0,0,3072,1728)).convert('RGBA')
# brain split
br=Image.open(d+'/brain_cut.png').convert('RGBA'); bw,bh=br.size
random.seed(4); fx=int(bw*0.45)
pts=[(fx,0)]; y=0
while y<bh:
    y+=random.randint(40,90); pts.append((fx+random.randint(-38,38),min(y,bh)))
left=Image.new('L',br.size,0); ImageDraw.Draw(left).polygon([(0,0)]+pts+[(0,bh)],fill=255)
a=br.getchannel('A')
L=br.copy(); L.putalpha(ImageChops.multiply(a,left))
R=br.copy(); R.putalpha(ImageChops.multiply(a,ImageChops.invert(left)))
scale=int(sys.argv[6])/bh; BH=int(sys.argv[6]); L=L.resize((int(bw*scale),BH)); R=R.resize((int(bw*scale),BH))
L=L.rotate(9,expand=True,resample=Image.BICUBIC); R=R.rotate(-9,expand=True,resample=Image.BICUBIC)
ox,oy=int(sys.argv[3]),int(sys.argv[4]); gap=int(sys.argv[5])
# red glow in the crack
gl=Image.new('L',bg.size,0); gd=ImageDraw.Draw(gl)
cxp=ox+int(fx*scale)+gap//2+60
gd.ellipse((cxp-int(BH*0.16),oy+int(BH*0.05),cxp+int(BH*0.16),oy+int(BH*1.0)),fill=215); gl=gl.filter(ImageFilter.GaussianBlur(int(BH*0.12)))
bg=Image.composite(Image.new('RGBA',bg.size,(230,30,20,255)),bg,gl)
for part,x in ((L,ox-gap//2),(R,ox+gap//2)):
    sh=Image.new('RGBA',part.size,(0,0,0,0)); sh.putalpha(part.getchannel('A').point(lambda v:int(v*0.7)))
    sh=sh.filter(ImageFilter.GaussianBlur(30)); bg.alpha_composite(sh,(x+30,oy+50))
    p2=ImageEnhance.Contrast(part.convert('RGB')).enhance(1.3); p2=ImageEnhance.Color(p2).enhance(1.2); p2.putalpha(part.getchannel('A'))
    bg.alpha_composite(p2,(x,oy))
bg.convert('RGB').save(sys.argv[2],quality=93)
