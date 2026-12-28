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
# background
bg=grad(W*S,H*S,(62,54,112),(244,166,158))
L=bg
for x,y,w,h in [(-30,420,250,500),(250,500,230,420),(500,380,260,540)]:
    rect(L,x,y,w,h,(150,82,88),(104,60,78))
    shape(L,[(x-20,y),(x+w/2,y-110),(x+w+20,y)],(245,246,255),(190,196,230),2,False)
    for i in range(3):
        for j in range(3):
            wx,wy=x+25+i*75,y+40+j*110
            if wx<x+w-50: rect(L,wx,wy,48,66,(255,226,150),(240,160,90)); rect(L,wx-5,wy+66,58,9,(240,244,255),(200,205,235),0)
bg=bg.filter(ImageFilter.GaussianBlur(5*S))
rect(bg,-10,880,740,410,(226,230,246),(150,160,200),0)
for _ in range(60):
    x,y=random.randint(0,720),random.randint(900,1270)
    ImageDraw.Draw(bg).ellipse([x*S,y*S,(x+random.randint(20,70))*S,(y+6)*S],fill=(196,204,232,255))
# bus stop sign
rect(bg,598,520,16,470,(110,116,140),(60,62,88),2,False); shape(bg,ell(606,510,62,62),(255,214,90),(226,150,50))
ImageDraw.Draw(bg).text((606*S,510*S),"BUS",fill=O,anchor='mm',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34*S))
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
flakes=[(random.random()*720,random.random()*1280,random.uniform(2,7),random.random()*6) for _ in range(150)]
grain=Image.fromarray(np.random.normal(128,9,(H,W)).clip(0,255).astype(np.uint8)).convert('RGB')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',56)
p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -pix_fmt yuv420p -crf 20 contoh-adegan-salju.mp4'.split(),stdin=subprocess.PIPE)
N=6*F
for i in range(N):
    t=i/F; im=bg.copy(); im.alpha_composite(girl(t))
    im=im.convert('RGB').resize((W,H),Image.LANCZOS)
    z=1+.08*i/N; cw,ch=int(W/z),int(H/z); im=im.crop(((W-cw)//2,(H-ch)//2,(W+cw)//2,(H+ch)//2)).resize((W,H),Image.LANCZOS)
    d=ImageDraw.Draw(im,'RGBA')
    for x,y,r,ph in flakes:
        xx=(x+math.sin(t*1.5+ph)*18)%720; yy=(y+t*r*22)%1280; d.ellipse([xx-r,yy-r,xx+r,yy+r],fill=(255,255,255,int(90+r*20)))
    im=ImageChops.overlay(im,grain)
    ImageDraw.Draw(im).text((360,1170),["Pagi","itu,","dingin","sekali."][min(3,i*4//N)],font=font,fill='white',anchor='mm',stroke_width=7,stroke_fill=(40,28,40))
    if i==N//2: im.save('f.png')
    p.stdin.write(im.tobytes())
p.stdin.close();p.wait()
