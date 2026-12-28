# Modul bersama karakter adegan salju.
# Fungsi helper dan girl(t) disalin apa adanya dari adegan_salju_0_69bv.py
# supaya gaya dan karakternya sama persis di semua adegan.
from PIL import Image,ImageDraw,ImageFilter,ImageFont,ImageChops
import numpy as np,random,subprocess,math
random.seed(3);W,H,S,F=720,1280,2,24
O=(50,34,44,255)
def layer(): return Image.new('RGBA',(W*S,H*S),(0,0,0,0))
def k(p): return [(x*S,y*S) for x,y in p]
def smooth(p,n=10):
    r=[];L=len(p)
    for i in range(L):
        a,b,c,d=(p[(i+j-1)%L] for j in range(4))
        for t in np.linspace(0,1,n,endpoint=False):
            r.append(tuple(0.5*(2*b[m]+(c[m]-a[m])*t+(2*a[m]-5*b[m]+4*c[m]-d[m])*t*t+(3*b[m]-a[m]-3*c[m]+d[m])*t**3) for m in (0,1)))
    return r
def grad(w,h,a,b,vert=True):
    t=np.linspace(0,1,h if vert else w)[:,None]
    g=(np.array(a)*(1-t)+np.array(b)*t).astype(np.uint8)
    g=np.repeat(g[:,None,:],w,1) if vert else np.repeat(g[None,:,:],h,0)
    return Image.fromarray(g,'RGB').convert('RGBA')
def shape(L,p,c1,c2,line=3,sm=True,vert=False):
    p=k(smooth(p) if sm else p); m=Image.new('L',L.size,0); ImageDraw.Draw(m).polygon(p,fill=255)
    x0,y0,x1,y1=m.getbbox(); g=grad(x1-x0,y1-y0,c1,c2,vert); L.paste(g,(x0,y0),m.crop((x0,y0,x1,y1)))
    if line: ImageDraw.Draw(L).line(p+[p[0]],fill=O,width=line*S,joint='curve')
def rect(L,x,y,w,h,c1,c2,line=2,vert=True): shape(L,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c1,c2,line,False,vert)
def ell(x,y,rx,ry): return [(x+rx*math.cos(a),y+ry*math.sin(a)) for a in np.linspace(0,2*math.pi,20,endpoint=False)]
def girl(t):
    L=layer(); sh=math.sin(t*38)*1.6; br=math.sin(t*3)*3; x=330+sh
    sd=layer(); ImageDraw.Draw(sd).ellipse([190*S,1045*S,490*S,1095*S],fill=(50,50,100,110)); L.alpha_composite(sd.filter(ImageFilter.GaussianBlur(8*S)))
    shape(L,[(x-115,400),(x,330),(x+118,400),(x+128,560),(x+80,620),(x-80,620),(x-126,555)],(52,44,70),(24,20,36))
    for a in (-48,48):
        shape(L,[(x+a-23,850),(x+a+23,850),(x+a+15,950),(x+a+13,1040),(x+a-13,1040),(x+a-17,945)],(252,214,190),(226,172,160),3,False)
        shape(L,[(x+a-16,975),(x+a+16,975),(x+a+13,1045),(x+a-13,1045)],(250,250,255),(190,195,225),2,False)
        shape(L,[(x+a-20,1038),(x+a+17,1038),(x+a+36,1066),(x+a+25,1078),(x+a-23,1075)],(80,66,92),(36,28,48))
    shape(L,[(x-88,770),(x+88,770),(x+128,885),(x-128,885)],(64,76,126),(34,38,78),3,False)
    d=ImageDraw.Draw(L)
    for i in range(-4,5): d.line(k([(x+i*19,775),(x+i*28,882)]),fill=(26,28,60,255),width=4*S)
    d.line(k([(x-112,842),(x+112,842)]),fill=(170,60,88,255),width=6*S)
    shape(L,[(x-70,568+br),(x,552+br),(x+70,568+br),(x+100,660),(x+92,785),(x-92,785),(x-100,660)],(240,178,60),(190,112,32))
    d=ImageDraw.Draw(L)
    for y in (650,700,750): d.arc([(x-95)*S,(y-20)*S,(x+95)*S,(y+14)*S],20,160,fill=(150,86,26,255),width=3*S)
    d.line(k([(x,575),(x,783)]),fill=(235,240,245,255),width=4*S)
    for s in (-1,1):
        shape(L,[(x+s*66,590),(x+s*112,635),(x+s*112,718),(x+s*30,712),(x+s*14,674),(x+s*70,668),(x+s*56,630)],(248,190,72),(196,118,34))
        shape(L,ell(x+s*14,694-s*13,30,24),(86,110,190),(48,62,130))
    hy=br
    shape(L,[(x-92,390+hy),(x-60,338+hy),(x+60,338+hy),(x+94,400+hy),(x+84,490+hy),(x+40,545+hy),(x,558+hy),(x-42,545+hy),(x-86,488+hy)],(255,222,200),(238,184,168))
    shape(L,[(x-105,430+hy),(x-92,330+hy),(x,300+hy),(x+94,330+hy),(x+106,430+hy),(x+72,392+hy),(x+30,398+hy),(x-6,376+hy),(x-40,398+hy),(x-76,392+hy)],(60,50,78),(28,22,40))
    blush=layer(); bd=ImageDraw.Draw(blush)
    for s in (-1,1): bd.ellipse([(x+s*55-24)*S,(478+hy)*S,(x+s*55+24)*S,(504+hy)*S],fill=(238,90,110,130))
    bd.ellipse([(x-10)*S,(478+hy)*S,(x+10)*S,(492+hy)*S],fill=(238,90,110,110)); L.alpha_composite(blush.filter(ImageFilter.GaussianBlur(5*S)))
    d=ImageDraw.Draw(L); shut=(t%2.6)<0.13
    for s in (-1,1):
        ex,ey=x+s*40,452+hy
        d.line(k([(ex-s*22,ey-38),(ex+s*18,ey-28)]),fill=O,width=5*S)
        if shut: d.arc([(ex-19)*S,(ey-12)*S,(ex+19)*S,(ey+8)*S],0,180,fill=O,width=5*S)
        else:
            shape(L,ell(ex,ey,19,15),(255,255,255),(225,228,240),2); d=ImageDraw.Draw(L)
            d.ellipse([(ex-10)*S,(ey-13)*S,(ex+10)*S,(ey+13)*S],fill=(92,52,46,255)); d.ellipse([(ex-6)*S,(ey-9)*S,(ex)*S,(ey-3)*S],fill='white')
            d.line(k([(ex-20,ey-10),(ex,ey-17),(ex+21,ey-9)]),fill=O,width=5*S)
    d.line(k([(x-2,470+hy),(x+5,484+hy)]),fill=(180,110,110,255),width=3*S)
    d.line(k(smooth([(x-18,522+hy),(x,515+hy),(x+18,522+hy),(x,517+hy)])),fill=(140,58,70,255),width=3*S)
    shape(L,[(x-108,392+hy),(x-92,318+hy),(x-40,282+hy),(x+40,282+hy),(x+92,318+hy),(x+108,392+hy),(x,366+hy)],(70,150,100),(34,92,70))
    shape(L,ell(x,276+hy,30,28),(245,240,225),(205,195,180))
    shape(L,[(x-74,540+br),(x,562+br),(x+74,540+br),(x+78,582+br),(x,606+br),(x-78,582+br)],(70,150,100),(34,92,70))
    c=t%1.6
    if c<1:
        b=layer(); r=14+c*40
        ImageDraw.Draw(b).ellipse([(x+40+c*90-r)*S,(525-c*30-r*.7)*S,(x+40+c*90+r)*S,(525-c*30+r*.7)*S],fill=(255,255,255,int(150*(1-c))))
        L.alpha_composite(b.filter(ImageFilter.GaussianBlur(7*S)))
    return L