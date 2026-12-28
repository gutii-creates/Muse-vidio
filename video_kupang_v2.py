# Video Kupang v2 — fondasi teknik kode Yandra (adegan_salju_7_cayo.py):
# supersampling S=2, kurva Catmull-Rom smooth(), shape() isi gradasi + outline
# gelap (50,34,44), bayangan & rona pipi blur, latar blur lembut, zoom pelan,
# grain overlay, subtitle satu kata putih bergaris tepi, render rawvideo ffmpeg.
# Karakter & tempat naskah digambar baru dengan teknik itu; checklist strip:
# kamera sudut/perspektif, sepertiga frame, close-up/medium/wide berganti,
# latar bertekstur berlapis, bayangan kontak, arah hadap searah gerak.
import argparse, math, os, random, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import numpy as np
random.seed(3); W,H,S,F=720,1280,2,24
O=(50,34,44,255); FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ADEGAN=[
 (0.00,"Di Indonesia, ada siswa SMA yang pernah disuruh masuk sekolah jam lima pagi.",[0.00,0.26,1.52,1.72,2.12,2.72,3.06,3.48,3.82,4.04,4.58,4.95,5.60]),
 (6.36,"Bayangkan alarmmu berbunyi jam empat.",[6.60,7.80,8.52,8.92,9.28]),
 (10.21,"Di luar masih gelap. Matamu berat, perutmu kosong.",[10.46,10.56,10.86,11.18,12.22,12.70,13.74,14.16]),
 (15.31,"Kamu keluar ke pinggir jalan menunggu angkot.",[15.52,15.76,16.05,16.18,16.55,17.00,17.34]),
 (18.02,"Lima menit. Sepuluh menit. Tidak ada satu pun.",[18.48,18.66,19.68,20.38,21.22,21.52,22.08,22.40]),
 (23.06,"Ibumu terpaksa mengantar, sambil cemas melewati jalan sepi.",[23.36,23.74,24.32,25.36,25.58,26.12,26.40,26.80]),
 (27.50,"Sampai di kelas, pelajaran dimulai.",[27.60,28.32,28.50,29.28,29.74]),
 (30.70,"Tapi kepalamu masih di bantal.",[30.96,31.02,31.68,31.90,32.14]),
 (33.31,"Kamu bertanya, kenapa harus sepagi ini?",[33.38,33.54,34.70,35.22,35.48,35.78]),
 (36.92,"Jawabannya: supaya siswa disiplin dan sekolahnya jadi unggulan.",[36.98,38.18,38.56,38.94,39.52,39.80,40.48,40.90]),
 (41.79,"Orang tua protes. Ombudsman minta aturan itu dikaji ulang.",[42.08,42.34,42.62,43.78,44.74,44.80,45.04,45.28,45.52]),
 (46.40,"Awalnya jam lima, lalu digeser ke setengah enam.",[46.74,47.10,47.34,48.16,48.50,48.86,49.28,49.58]),
 (50.19,"Setelah gubernur berganti, aturan itu akhirnya dihentikan.",[50.42,50.86,51.06,52.18,52.42,52.88,53.44]),
 (54.70,"Menurutmu, bangun lebih pagi bikin lebih pintar, atau cuma lebih ngantuk?",[55.14,55.70,56.00,56.24,56.80,56.96,57.18,58.14,58.54,58.84,59.04]),
]
DURASI=59.64
# ---------- teknik dasar kode Yandra ----------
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
    w,h=max(1,int(w)),max(1,int(h))
    t=np.linspace(0,1,h if vert else w)[:,None]
    g=(np.array(a[:3])*(1-t)+np.array(b[:3])*t).astype(np.uint8)
    g=np.repeat(g[:,None,:],w,1) if vert else np.repeat(g[None,:,:],h,0)
    return Image.fromarray(g,'RGB').convert('RGBA')
def shape(L,p,c1,c2=None,line=3,sm=True,vert=True):
    c2=c2 or c1; p=k(smooth(p) if sm else p)
    xs=[q[0] for q in p]; ys=[q[1] for q in p]
    x0,y0=int(min(xs))-2,int(min(ys))-2; x1,y1=int(max(xs))+3,int(max(ys))+3
    if x1<=x0 or y1<=y0: return
    m=Image.new('L',(x1-x0,y1-y0),0)
    ImageDraw.Draw(m).polygon([(q[0]-x0,q[1]-y0) for q in p],fill=255)
    L.paste(grad(x1-x0,y1-y0,c1,c2,vert),(x0,y0),m)
    if line: ImageDraw.Draw(L).line(p+[p[0]],fill=O,width=max(1,int(line*S)),joint='curve')
def rect(L,x,y,w,h,c1,c2=None,line=2,vert=True):
    shape(L,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c1,c2,line,False,vert)
def ell(x,y,rx,ry): return [(x+rx*math.cos(a),y+ry*math.sin(a)) for a in np.linspace(0,2*math.pi,20,endpoint=False)]
def line(L,p,c,w=4):
    ImageDraw.Draw(L).line(k(p),fill=c+(255,) if len(c)==3 else c,width=max(1,int(w*S)),joint='curve')
def capsule(L,a,b,c,w):
    line(L,[a,b],O[:3],w+5); line(L,[a,b],c,w)
def txt(L,x,y,s,n,c=(255,255,255),anchor='mm',stroke=0):
    ImageDraw.Draw(L).text((x*S,y*S),s,font=ImageFont.truetype(FONT,int(n*S)),
        fill=c+(255,),anchor=anchor,stroke_width=int(stroke*S),stroke_fill=O)
def blur_paste(L,box,draw,blur=8):
    x0,y0,x1,y1=[int(v*S) for v in box]
    sd=Image.new('RGBA',(max(2,x1-x0),max(2,y1-y0)),(0,0,0,0))
    draw(ImageDraw.Draw(sd),x0,y0)
    L.alpha_composite(sd.filter(ImageFilter.GaussianBlur(blur*S)),(x0,y0))
def shadow(L,cx,cy,rx,alpha=110):
    blur_paste(L,(cx-rx-24,cy-rx*0.16-24,cx+rx+24,cy+rx*0.16+24),
      lambda d,x0,y0: d.ellipse([(cx-rx)*S-x0,(cy-rx*0.16)*S-y0,(cx+rx)*S-x0,(cy+rx*0.16)*S-y0],fill=(30,26,60,alpha)))
def sky(top,bot):
    L=grad(W*S,H*S,top,bot); return L
STARS=[(random.randint(0,719),random.randint(0,520),random.uniform(1,2.6)) for _ in range(90)]
def stars(L,a=200):
    d=ImageDraw.Draw(L)
    for x,y,r in STARS: d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=(255,255,240,a))
def moon(L,x=605,y=145,r=44):
    shape(L,ell(x,y,r,r),(246,241,214),(222,214,180),3)
    shape(L,ell(x+r*0.55,y-r*0.18,r*0.85,r*0.85),(52,58,110),(52,58,110),0)
def window(L,x,y,w,h,warm=True,curtain=(196,84,96)):
    rect(L,x-6,y-6,w+12,h+12,(238,232,220),(198,190,172),3)
    if warm: rect(L,x,y,w,h,(255,226,150),(240,160,90),2)
    else: rect(L,x,y,w,h,(86,104,150),(52,66,104),2)
    # tirai dua sisi + palang tengah
    shape(L,[(x,y),(x+w*0.30,y),(x+w*0.20,y+h*0.55),(x+w*0.28,y+h),(x,y+h)],curtain,tuple(int(v*0.7) for v in curtain),2,False)
    shape(L,[(x+w,y),(x+w*0.70,y),(x+w*0.80,y+h*0.55),(x+w*0.72,y+h),(x+w,y+h)],curtain,tuple(int(v*0.7) for v in curtain),2,False)
    line(L,[(x+w/2,y),(x+w/2,y+h)],(120,96,80),3); line(L,[(x,y+h*0.45),(x+w,y+h*0.45)],(120,96,80),3)
    capsule(L,(x-14,y-14),(x+w+14,y-14),(110,88,70),7)
    shape(L,ell(x-16,y-14,9,9),(150,116,84),(112,84,58),2); shape(L,ell(x+w+16,y-14,9,9),(150,116,84),(112,84,58),2)
    rect(L,x-10,y+h+6,w+20,10,(240,236,226),(200,194,180),2)
def brick(L,quad,c1,c2,rows=8,cols=6):
    shape(L,quad,c1,c2,3,False)
    (ax,ay),(bx,by),(cx,cy),(dx,dy)=quad
    def P(u,v): return (ax+(bx-ax)*u+(dx-ax)*v+(cx-bx-dx+ax)*u*v,
                        ay+(by-ay)*u+(dy-ay)*v+(cy-by-dy+ay)*u*v)
    lc=tuple(int(v*0.78) for v in c1)
    for r in range(1,rows):
        v=r/rows; line(L,[P(0,v),P(1,v)],lc,2)
        off=0.5/cols if r%2 else 0
        for cix in range(cols+1):
            u=(cix+off)/cols
            if u<1: line(L,[P(u,(r-1)/rows),P(u,v)],lc,2)
def building(L,x,y,w,h,c1,c2,roof=(150,66,60),side=70,win=3,warm=True,sign=None):
    # sisi samping (perspektif dua sisi) + muka depan + atap berketebalan
    shape(L,[(x+w,y),(x+w+side,y-46),(x+w+side,y+h-46),(x+w,y+h)],
          tuple(int(v*0.72) for v in c1),tuple(int(v*0.72) for v in c2),3,False)
    brick(L,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c1,c2,rows=max(5,h//70),cols=max(4,w//80))
    shape(L,[(x-22,y+6),(x+w/2,y-96),(x+w+22,y+6),(x+w+side+16,y-40),(x+w/2+side*0.4,y-128),(x+side*0.2,y-40)],
          roof,tuple(int(v*0.65) for v in roof),3,False)
    line(L,[(x-22,y+14),(x+w+22,y+14)],tuple(int(v*0.5) for v in roof),6)  # bayangan lis
    for i in range(win):
        for j in range(max(1,h//190)):
            wx=x+34+i*((w-110)//max(1,win-1)) if win>1 else x+w/2-36
            window(L,wx,y+52+j*180,72,104,warm)
    if sign:
        rect(L,x+w/2-150,y-58,300,52,(250,246,232),(222,214,192),3)
        txt(L,x+w/2,y-32,sign,34,(70,52,60))
def tree(L,x,y,s=1.0,dark=(34,64,54)):
    capsule(L,(x,y),(x+6*s,y-120*s),(92,64,48),16*s)
    for dx,dy,r in [(-52,-150,58),(40,-168,64),(0,-205,66),(-8,-128,52)]:
        shape(L,ell(x+dx*s,y+dy*s,r*s,r*0.82*s),dark,tuple(int(v*0.65) for v in dark),3)
def lamp(L,x,y,h=330,on=True):
    capsule(L,(x,y),(x,y-h),(70,74,96),10)
    capsule(L,(x,y-h),(x+44,y-h-6),(70,74,96),8)
    if on:
        blur_paste(L,(x-80,y-h-130,x+170,y-h+120),
          lambda d,x0,y0: d.ellipse([(x+44-95)*S-x0,(y-h-100)*S-y0,(x+44+95)*S-x0,(y-h+90)*S-y0],fill=(255,214,120,80)),18)
    shape(L,ell(x+48,y-h-2,20,14),(255,230,160),(240,180,80),3)
def ground(L,y,c1,c2):
    rect(L,-10,y,740,H-y+10,c1,c2,0)
def road(L,y,off=0):
    rect(L,-10,y,740,H-y+10,(74,76,96),(44,46,64),0)
    rect(L,-10,y,740,16,(150,152,168),(110,112,130),0)
    for i in range(-1,7):
        x=((i*150-off)%900)-90
        shape(L,[(x,H-46),(x+72,H-46),(x+84,H-24),(x-10,H-24)],(245,220,140),(220,190,100),0,False)
def clockface(L,x,y,r,hour,minute,label=None):
    shape(L,ell(x,y,r,r),(252,248,236),(226,218,198),4)
    for i in range(12):
        a=i*math.pi/6
        line(L,[(x+math.sin(a)*r*0.82,y-math.cos(a)*r*0.82),(x+math.sin(a)*r*0.92,y-math.cos(a)*r*0.92)],(90,76,84),3)
    ha=((hour%12)+minute/60)*math.pi/6; ma=minute*math.pi/30
    line(L,[(x,y),(x+math.sin(ha)*r*0.52,y-math.cos(ha)*r*0.52)],(50,34,44),7)
    line(L,[(x,y),(x+math.sin(ma)*r*0.78,y-math.cos(ma)*r*0.78)],(50,34,44),5)
    shape(L,ell(x,y,7,7),(190,60,70),(150,40,54),2)
    if label: txt(L,x,y+r+30,label,34,(255,255,255),stroke=5)

# ---------- karakter: proporsi & teknik fungsi girl() kode Yandra ----------
# gaya: skin, hair, top1/top2, bottom1/bottom2, kind siswa/ibu/bapak/guru/gubernur
STYLES={
 'siswa':  dict(skin=((255,222,200),(238,184,168)),hair=((60,50,78),(28,22,40)),
   top=((252,250,246),(222,220,214)),bot=((112,116,128),(74,78,92)),kind='siswa'),
 'siswa2': dict(skin=((244,196,160),(222,162,128)),hair=((44,34,40),(20,16,22)),
   top=((252,250,246),(222,220,214)),bot=((112,116,128),(74,78,92)),kind='siswa'),
 'siswa3': dict(skin=((232,176,138),(206,144,108)),hair=((70,48,36),(36,24,18)),
   top=((252,250,246),(222,220,214)),bot=((96,100,112),(62,66,80)),kind='siswa'),
 'ibu':    dict(skin=((248,208,180),(230,172,146)),hair=((52,140,140),(30,96,98)),
   top=((84,168,158),(52,122,116)),bot=((196,120,84),(150,84,58)),kind='ibu'),
 'bapak':  dict(skin=((240,192,154),(218,156,120)),hair=((52,44,46),(26,22,24)),
   top=((96,140,190),(62,98,146)),bot=((84,76,70),(54,48,44)),kind='bapak'),
 'guru':   dict(skin=((248,206,176),(228,168,140)),hair=((66,50,44),(34,26,22)),
   top=((168,104,66),(122,70,42)),bot=((70,60,58),(44,38,36)),kind='guru'),
 'gubernur':dict(skin=((244,200,166),(224,164,130)),hair=((40,36,40),(18,16,20)),
   top=((58,62,84),(34,38,56)),bot=((48,50,66),(30,32,44)),kind='gubernur'),
}
def face(L,x,y,s,expr,t,skin):
    hy=y; shut=(t%2.6)<0.13
    def _bl(d,x0,y0):
        for sg in (-1,1): d.ellipse([(x+sg*55*s-24*s)*S-x0,(hy+88*s)*S-y0,(x+sg*55*s+24*s)*S-x0,(hy+114*s)*S-y0],fill=(238,90,110,120))
    blur_paste(L,(x-95*s,hy+72*s,x+95*s,hy+130*s),_bl,5)
    d=ImageDraw.Draw(L)
    for sg in (-1,1):
        ex,ey=x+sg*40*s,hy+62*s
        brow_y=ey-(30 if expr in('surprise','ask') else 38)*s
        line(L,[(ex-sg*22*s,brow_y+ (8*s if expr=='sleepy' else 0)),(ex+sg*18*s,brow_y+10*s)],O[:3],5*s)
        if shut or expr=='sleepy':
            d.arc([(ex-19*s)*S,(ey-12*s)*S,(ex+19*s)*S,(ey+10*s)*S],0,180,fill=O,width=max(2,int(5*s*S)))
            if expr=='sleepy': line(L,[(ex-16*s,ey+16*s),(ex+16*s,ey+16*s)],(150,110,120),3*s)
        else:
            shape(L,ell(ex,ey,19*s,15*s),(255,255,255),(225,228,240),2*s)
            d=ImageDraw.Draw(L)
            d.ellipse([(ex-10*s)*S,(ey-13*s)*S,(ex+10*s)*S,(ey+13*s)*S],fill=(92,52,46,255))
            d.ellipse([(ex-6*s)*S,(ey-9*s)*S,ex*S,(ey-3*s)*S],fill='white')
            line(L,[(ex-20*s,ey-10*s),(ex,ey-17*s),(ex+21*s,ey-9*s)],O[:3],5*s)
    line(L,[(x-2*s,hy+80*s),(x+5*s,hy+94*s)],(180,110,110),3*s)
    my=hy+128*s
    if expr=='yawn': shape(L,ell(x,my,17*s,22*s),(150,70,80),(110,44,56),3*s)
    elif expr=='surprise': shape(L,ell(x,my,13*s,16*s),(150,70,80),(110,44,56),3*s)
    elif expr=='happy': ImageDraw.Draw(L).arc([(x-22*s)*S,(my-16*s)*S,(x+22*s)*S,(my+14*s)*S],15,165,fill=(140,58,70,255),width=max(2,int(4*s*S)))
    elif expr=='sad': ImageDraw.Draw(L).arc([(x-20*s)*S,(my-2*s)*S,(x+20*s)*S,(my+26*s)*S],200,340,fill=(140,58,70,255),width=max(2,int(4*s*S)))
    else: line(L,smooth([(x-18*s,my+4*s),(x,my-3*s),(x+18*s,my+4*s),(x,my-1*s)]),(140,58,70),3*s)
def person(L,cx,feet,h,t,style='siswa',expr='neutral',pose='stand',bob=True):
    st=STYLES[style]; s=h/800.0
    br=math.sin(t*3)*3*s if bob else 0
    x=cx; top=feet-h
    def X(dx): return x+dx*s
    def Y(dy): return top+dy*s   # dy: 0 puncak kepala .. 800 telapak
    shadow(L,cx,feet+8*s,150*s)
    kind=st['kind']
    # rambut belakang / hijab belakang
    if kind=='ibu':
        shape(L,[(X(-118),Y(150)),(X(-96),Y(30)),(X(0),Y(0)),(X(96),Y(30)),(X(118),Y(150)),(X(96),Y(330)),(X(-96),Y(330))],st['hair'][0],st['hair'][1])
    elif kind in('siswa',):
        shape(L,[(X(-115),Y(120)),(X(0),Y(30)),(X(118),Y(120)),(X(128),Y(300)),(X(80),Y(350)),(X(-80),Y(350)),(X(-126),Y(295))],st['hair'][0],st['hair'][1])
    # kaki
    if kind in('siswa','ibu'):
        for a in (-48,48):
            shape(L,[(X(a-23),Y(580)),(X(a+23),Y(580)),(X(a+15),Y(680)),(X(a+13),Y(770)),(X(a-13),Y(770)),(X(a-17),Y(675))],st['skin'][0],st['skin'][1],3,False)
            shape(L,[(X(a-16),Y(705)),(X(a+16),Y(705)),(X(a+13),Y(775)),(X(a-13),Y(775))],(250,250,255),(190,195,225),2,False)
            shape(L,[(X(a-20),Y(768)),(X(a+17),Y(768)),(X(a+36),Y(796)),(X(a+25),Y(800)),(X(a-23),Y(798))],(80,66,92),(36,28,48))
        # rok / rok panjang ibu
        hem=640 if kind=='ibu' else 615
        shape(L,[(X(-88),Y(500)),(X(88),Y(500)),(X(128),Y(hem)),(X(-128),Y(hem))],st['bot'][0],st['bot'][1],3,False)
        d=ImageDraw.Draw(L)
        for i in range(-4,5): line(L,[(X(i*19),Y(505)),(X(i*28),Y(hem-4))],tuple(int(v*0.6) for v in st['bot'][0]),4*s)
    else:
        for a in (-46,46):
            shape(L,[(X(a-30),Y(500)),(X(a+30),Y(500)),(X(a+24),Y(770)),(X(a-24),Y(770))],st['bot'][0],st['bot'][1],3,False)
            shape(L,[(X(a-24),Y(768)),(X(a+22),Y(768)),(X(a+40),Y(796)),(X(a+26),Y(800)),(X(a-28),Y(798))],(66,54,50),(34,28,26))
    # badan
    shape(L,[(X(-70),Y(300)+br),(X(0),Y(282)+br),(X(70),Y(300)+br),(X(100),Y(395)),(X(92),Y(520)),(X(-92),Y(520)),(X(-100),Y(395))],st['top'][0],st['top'][1])
    if kind=='siswa':
        # kerah, dasi abu, tali ransel, saku
        shape(L,[(X(-34),Y(292)+br),(X(0),Y(330)+br),(X(34),Y(292)+br),(X(20),Y(282)+br),(X(-20),Y(282)+br)],(238,236,230),(205,203,196),2,False)
        shape(L,[(X(-11),Y(322)+br),(X(11),Y(322)+br),(X(7),Y(420)),(X(0),Y(442)),(X(-7),Y(420))],(96,100,116),(62,66,82),2,False)
        for sg in (-1,1): line(L,[(X(sg*62),Y(305)+br),(X(sg*78),Y(500))],(70,120,170),13*s)
        rect(L,X(38),Y(430),44*s,40*s,(240,238,232),(210,208,200),2)
    elif kind=='gubernur':
        shape(L,[(X(-30),Y(292)+br),(X(0),Y(360)+br),(X(30),Y(292)+br),(X(44),Y(300)+br),(X(10),Y(430)),(X(-10),Y(430)),(X(-44),Y(300)+br)],(240,238,232),(210,208,200),2,False)
        shape(L,[(X(-9),Y(330)+br),(X(9),Y(330)+br),(X(6),Y(425)),(X(0),Y(445)),(X(-6),Y(425))],(170,50,60),(126,34,44),2,False)
    elif kind=='guru':
        for i in range(4): line(L,[(X(-88),Y(340+i*44)),(X(88),Y(320+i*44))],(120,66,40),5*s)
    elif kind=='ibu':
        line(L,[(X(-70),Y(470)),(X(70),Y(470))],(240,220,170),6*s)
    # lengan sesuai pose
    skin=st['skin'][0]; topc=st['top'][0]
    def arm(sg,elbow,hand):
        capsule(L,(X(sg*78),Y(330)+br),elbow,topc,44*s)
        capsule(L,elbow,hand,skin,32*s)
        shape(L,ell(hand[0],hand[1],24*s,20*s),skin,st['skin'][1],3*s)
    if pose=='wave':
        wv=math.sin(t*7)*16*s
        arm(1,(X(140),Y(300)+br),(X(150)+wv,Y(180)+br)); arm(-1,(X(-118),Y(440)),(X(-96),Y(545)))
    elif pose=='sign':
        arm(1,(X(132),Y(360)),(X(126),Y(238))); arm(-1,(X(-132),Y(360)),(X(-126),Y(238)))
    elif pose=='cheeks':
        arm(1,(X(128),Y(430)),(X(74),Y(215))); arm(-1,(X(-128),Y(430)),(X(-74),Y(215)))
    elif pose=='yawn':
        arm(1,(X(126),Y(440)),(X(26),Y(232))); arm(-1,(X(-118),Y(440)),(X(-96),Y(545)))
    elif pose=='point':
        arm(1,(X(140),Y(350)),(X(196),Y(320))); arm(-1,(X(-118),Y(440)),(X(-96),Y(545)))
    elif pose=='hold':
        arm(1,(X(120),Y(450)),(X(52),Y(500))); arm(-1,(X(-120),Y(450)),(X(-52),Y(500)))
    else:
        sw=math.sin(t*2.2)*5*s
        arm(1,(X(118),Y(440)+sw),(X(96),Y(545)+sw)); arm(-1,(X(-118),Y(440)-sw),(X(-96),Y(545)-sw))
    # kepala
    hy=Y(40)+br
    shape(L,[(X(-92),hy+90*s),(X(-60),hy+38*s),(X(60),hy+38*s),(X(94),hy+100*s),(X(84),hy+190*s),(X(40),hy+245*s),(X(0),hy+258*s),(X(-42),hy+245*s),(X(-86),hy+188*s)],st['skin'][0],st['skin'][1])
    if kind=='ibu':
        shape(L,[(X(-104),hy+120*s),(X(-92),hy+18*s),(X(0),hy-16*s),(X(92),hy+18*s),(X(104),hy+120*s),(X(84),hy+96*s),(X(60),hy+44*s),(X(-60),hy+44*s),(X(-84),hy+96*s)],st['hair'][0],st['hair'][1])
    elif kind=='gubernur':
        shape(L,[(X(-84),hy+66*s),(X(-76),hy-6*s),(X(76),hy-6*s),(X(84),hy+66*s)],(36,34,40),(18,17,22),3,False)
    elif kind in('bapak','guru'):
        shape(L,[(X(-96),hy+92*s),(X(-84),hy+22*s),(X(0),hy-2*s),(X(84),hy+22*s),(X(96),hy+92*s),(X(64),hy+58*s),(X(-64),hy+58*s)],st['hair'][0],st['hair'][1])
    else:
        shape(L,[(X(-105),hy+130*s),(X(-92),hy+30*s),(X(0),hy+0*s),(X(94),hy+30*s),(X(106),hy+130*s),(X(72),hy+92*s),(X(30),hy+98*s),(X(-6),hy+76*s),(X(-40),hy+98*s),(X(-76),hy+92*s)],st['hair'][0],st['hair'][1])
    face(L,x,hy+62*s,s,expr,t,st['skin'])
    if kind=='guru':
        d=ImageDraw.Draw(L)
        for sg in (-1,1): d.ellipse([(X(sg*40)-30*s)*S,(hy+98*s)*S,(X(sg*40)+30*s)*S,(hy+148*s)*S],outline=O,width=max(2,int(4*s*S)))
        line(L,[(X(-10),hy+120*s),(X(10),hy+120*s)],O[:3],4*s)
def person_side(L,cx,feet,h,t,dir=1,style='siswa',walk=0.0,expr='sleepy',sit=False,hold=False,foot_raise=0):
    """Profil menghadap dir (+1 kanan, -1 kiri); walk=kecepatan fase langkah."""
    st=STYLES[style]; s=h/800.0; kind=st['kind']
    ph=t*walk; bob=abs(math.sin(ph))*10*s if walk else math.sin(t*3)*3*s
    hip=(cx,feet-300*s-bob); sho=(cx+dir*14*s,feet-500*s-bob)
    head=(cx+dir*30*s,feet-625*s-bob)
    shadow(L,cx,feet+8*s,140*s)
    skin=st['skin'][0]
    def leg(sg):
        if sit:
            knee=(cx+dir*120*s,feet-285*s); foot=(cx+dir*112*s,feet-6*s-foot_raise)
            capsule(L,hip,knee,st['bot'][0],52*s); capsule(L,knee,foot,skin,36*s)
        else:
            sw=math.sin(ph)* (95*s if walk else 8*s)*sg
            lift=max(0,math.sin(ph+ (0 if sg>0 else math.pi)))*34*s if walk else 0
            foot=(cx+sw,feet-lift); knee=((hip[0]+foot[0])/2+dir*26*s,(hip[1]+foot[1])/2)
            capsule(L,hip,knee,st['bot'][0] if kind not in('siswa','ibu') else skin,48*s)
            capsule(L,knee,foot,skin,36*s)
            shape(L,ell(foot[0]+dir*16*s,foot[1]-8*s,34*s,15*s),(80,66,92),(36,28,48),3*s)
            return
        shape(L,ell(foot[0]+dir*16*s,foot[1]-8*s,34*s,15*s),(80,66,92),(36,28,48),3*s)
    leg(-1)
    # ransel di punggung (berlawanan arah hadap)
    if kind=='siswa':
        shape(L,[(sho[0]-dir*38*s,sho[1]+6*s),(sho[0]-dir*104*s,sho[1]+30*s),(sho[0]-dir*100*s,hip[1]-6*s),(sho[0]-dir*34*s,hip[1]+4*s)],(70,120,170),(44,82,126),3,False)
    # badan miring searah jalan
    shape(L,[(sho[0]-dir*52*s,sho[1]-16*s),(sho[0]+dir*46*s,sho[1]-8*s),(hip[0]+dir*58*s,hip[1]+26*s),(hip[0]-dir*62*s,hip[1]+26*s)],st['top'][0],st['top'][1])
    if kind=='siswa': line(L,[(sho[0]+dir*34*s,sho[1]+16*s),(hip[0]+dir*44*s,hip[1]+8*s)],(96,100,116),12*s)  # dasi
    if kind in('siswa','ibu') and not sit:
        shape(L,[(hip[0]-66*s,hip[1]-16*s),(hip[0]+66*s,hip[1]-16*s),(hip[0]+92*s,hip[1]+118*s),(hip[0]-92*s,hip[1]+118*s)],st['bot'][0],st['bot'][1],3,False)
    if kind in('siswa','ibu') and sit:
        shape(L,[(hip[0]-70*s,hip[1]-30*s),(hip[0]+dir*128*s,hip[1]-6*s),(hip[0]+dir*122*s,hip[1]+66*s),(hip[0]-64*s,hip[1]+52*s)],st['bot'][0],st['bot'][1],3,False)
    leg(1)
    # lengan: ayun berlawanan kaki; hold = ke depan memegang
    for sg,front in ((-1,False),(1,True)):
        if hold:
            hand=(sho[0]+dir*(215 if front else 190)*s,sho[1]+118*s)
            elbow=(sho[0]+dir*105*s,sho[1]+140*s)
        elif sit:
            hand=(hip[0]+dir*104*s,hip[1]-30*s); elbow=(sho[0]+dir*58*s,sho[1]+120*s)
        else:
            sw=math.sin(ph)*(80*s if walk else 6*s)*(-sg)
            hand=(sho[0]+sw,sho[1]+205*s); elbow=((sho[0]+hand[0])/2-dir*14*s,sho[1]+108*s)
        capsule(L,sho,elbow,st['top'][0],42*s); capsule(L,elbow,hand,skin,30*s)
        shape(L,ell(hand[0],hand[1],22*s,18*s),skin,st['skin'][1],3*s)
    # kepala profil: rambut/hijab belakang, wajah menghadap dir
    if kind=='ibu':
        shape(L,[(head[0]-dir*88*s,head[1]+120*s),(head[0]-dir*92*s,head[1]-60*s),(head[0],head[1]-108*s),(head[0]+dir*80*s,head[1]-58*s),(head[0]+dir*84*s,head[1]+30*s),(head[0]+dir*40*s,head[1]+128*s)],st['hair'][0],st['hair'][1])
    elif kind=='siswa':
        shape(L,[(head[0]-dir*86*s,head[1]+150*s),(head[0]-dir*96*s,head[1]-40*s),(head[0]-dir*20*s,head[1]-104*s),(head[0]+dir*72*s,head[1]-70*s),(head[0]+dir*66*s,head[1]-6*s),(head[0]-dir*30*s,head[1]+10*s),(head[0]-dir*44*s,head[1]+150*s)],st['hair'][0],st['hair'][1])
    shape(L,[(head[0]-dir*62*s,head[1]-78*s),(head[0]+dir*38*s,head[1]-92*s),(head[0]+dir*82*s,head[1]-30*s),(head[0]+dir*88*s,head[1]+6*s),(head[0]+dir*66*s,head[1]+66*s),(head[0]+dir*16*s,head[1]+104*s),(head[0]-dir*48*s,head[1]+88*s),(head[0]-dir*72*s,head[1]+6*s)],st['skin'][0],st['skin'][1])
    if kind=='siswa':
        shape(L,[(head[0]-dir*74*s,head[1]-26*s),(head[0]-dir*60*s,head[1]-96*s),(head[0]+dir*30*s,head[1]-104*s),(head[0]+dir*76*s,head[1]-52*s),(head[0]+dir*30*s,head[1]-44*s),(head[0]-dir*30*s,head[1]-58*s)],st['hair'][0],st['hair'][1])
    if kind=='ibu':
        shape(L,[(head[0]-dir*80*s,head[1]-40*s),(head[0]-dir*56*s,head[1]-104*s),(head[0]+dir*44*s,head[1]-100*s),(head[0]+dir*80*s,head[1]-40*s),(head[0]+dir*44*s,head[1]-58*s),(head[0]-dir*44*s,head[1]-58*s)],st['hair'][0],st['hair'][1])
    shape(L,ell(head[0]-dir*18*s,head[1]+28*s,17*s,22*s),st['skin'][0],st['skin'][1],2*s)  # telinga
    ex,ey=head[0]+dir*40*s,head[1]+2*s
    line(L,[(ex-dir*20*s,ey-34*s),(ex+dir*16*s,ey-26*s)],O[:3],5*s)
    if expr=='sleepy' or (t%2.6)<0.13:
        ImageDraw.Draw(L).arc([(ex-17*s)*S,(ey-10*s)*S,(ex+17*s)*S,(ey+10*s)*S],0,180,fill=O,width=max(2,int(5*s*S)))
    else:
        shape(L,ell(ex,ey,16*s,13*s),(255,255,255),(225,228,240),2*s)
        ImageDraw.Draw(L).ellipse([(ex+dir*2*s-8*s)*S,(ey-11*s)*S,(ex+dir*2*s+8*s)*S,(ey+11*s)*S],fill=(92,52,46,255))
    blur_paste(L,(head[0]+dir*30*s-40*s,head[1]+18*s,head[0]+dir*30*s+40*s,head[1]+74*s),
      lambda d,x0,y0: d.ellipse([(head[0]+dir*30*s-22*s)*S-x0,(head[1]+34*s)*S-y0,(head[0]+dir*30*s+22*s)*S-x0,(head[1]+58*s)*S-y0],fill=(238,90,110,120)),5)
    if expr=='yawn': shape(L,ell(head[0]+dir*62*s,head[1]+52*s,13*s,17*s),(150,70,80),(110,44,56),3*s)
    else: line(L,[(head[0]+dir*48*s,head[1]+56*s),(head[0]+dir*70*s,head[1]+52*s)],(140,58,70),4*s)

# ---------- tempat ----------
def bg_school(dawn=0.0):
    L=sky((38,44,92),(196,120,110) if dawn<0.5 else (250,190,130)); stars(L,140)
    moon(L,110,130,36)
    building(L,330,330,330,430,(238,214,178),(206,176,138),roof=(164,74,64),side=64,win=3,sign='SMA NEGERI')
    building(L,-70,470,300,300,(222,196,164),(188,158,124),roof=(150,66,60),side=50,win=2)
    ground(L,760,(88,96,86),(54,62,54))
    # gerbang + pagar depan (lapis depan)
    for x in range(-10,730,46): rect(L,x,930,10,92,(52,56,72),(34,38,52),2)
    rect(L,-10,952,740,11,(66,70,88),(44,48,62),2); rect(L,-10,1002,740,11,(66,70,88),(44,48,62),2)
    rect(L,150,872,24,168,(150,120,96),(112,88,68),3); rect(L,548,872,24,168,(150,120,96),(112,88,68),3)
    shape(L,ell(162,858,21,21),(240,200,120),(200,156,80),3); shape(L,ell(560,858,21,21),(240,200,120),(200,156,80),3)
    tree(L,664,790,0.9); lamp(L,66,820,300)
    shape(L,[(300,760),(430,760),(520,1080),(210,1080)],(176,164,148),(142,130,116),2,False)
    for i in range(4): line(L,[(268+i*8,830+i*66),(462-i*8,830+i*66)],(140,128,112),3)
    rect(L,58,640,122,150,(120,92,70),(92,68,50),3); rect(L,70,654,98,104,(246,242,230),(222,216,200),2)
    txt(L,119,686,'PENGUMUMAN',14,(90,70,90)); txt(L,119,716,'05.00',24,(170,50,60))
    for bx in (560,620,680):
        shape(L,ell(bx,782,42,28),(52,104,70),(34,76,50),3)
        for fx,fy in [(-18,-8),(8,-16),(22,2)]: shape(L,ell(bx+fx,782+fy,7,7),(244,150,170),(214,104,132),1)
    return L
def bg_room():
    L=sky((96,84,110),(70,60,88))
    brick(L,[(0,0),(720,0),(720,900),(0,900)],(150,128,140),(116,98,112),rows=10,cols=7)
    window(L,470,120,170,230,warm=False,curtain=(110,90,150))
    moon(L,600,180,30)
    # poster, rak, jam dinding
    rect(L,70,140,150,190,(246,240,224),(220,210,190),3); txt(L,145,205,'BELAJAR',30,(90,70,90)); txt(L,145,250,'RAJIN',30,(90,70,90))
    rect(L,60,470,210,16,(120,88,64),(92,66,48),2)
    for i,c in enumerate([(190,80,80),(80,140,180),(90,170,110),(220,170,70)]):
        rect(L,76+i*46,396,36,74,c,tuple(int(v*0.7) for v in c),2)
    ground(L,900,(128,96,76),(92,68,54))
    for i in range(6): line(L,[(0,940+i*58),(720,920+i*58)],(100,74,58),3)
    # tempat tidur kiri
    rect(L,-20,820,380,90,(120,88,70),(92,66,52),3)
    shape(L,[(0,790),(340,790),(380,850),(0,860)],(110,150,200),(76,112,160),3,False)
    shape(L,[(24,752),(190,752),(210,800),(10,806)],(252,248,238),(224,216,200),3)
    shape(L,[(720,0),(720,1280),(640,1280),(640,120)],(104,92,116),(82,72,94),0,False)
    shape(L,[(150,1120),(560,1120),(640,1230),(80,1230)],(170,96,110),(136,70,86),3,False)
    shape(L,[(205,1148),(510,1148),(560,1206),(160,1206)],(196,126,138),(160,96,110),2,False)
    rect(L,560,430,118,330,(128,96,74),(100,72,54),3); line(L,[(619,430),(619,760)],(92,66,48),4)
    shape(L,ell(606,600,7,7),(220,190,130),(180,150,96),2); shape(L,ell(632,600,7,7),(220,190,130),(180,150,96),2)
    for sx in (300,356):
        shape(L,ell(sx,1096,34,13),(240,180,110),(206,140,78),2)
    return L
def bg_kitchen():
    L=sky((120,104,104),(88,74,80))
    brick(L,[(0,0),(720,0),(720,860),(0,860)],(196,178,158),(164,146,126),rows=9,cols=7)
    window(L,80,110,180,240,warm=False,curtain=(170,120,90)); moon(L,190,180,28)
    rect(L,430,150,220,16,(120,88,64),(92,66,48),2)
    for i in range(4): shape(L,ell(470+i*52,128,20,24),(240,236,226),(205,200,188),2)
    ground(L,860,(140,112,88),(104,82,64))
    # meja makan perspektif
    shape(L,[(90,880),(630,880),(690,1010),(30,1010)],(168,122,84),(128,90,60),3,False)
    rect(L,90,1010,26,180,(120,86,58),(92,64,42),2); rect(L,604,1010,26,180,(120,86,58),(92,64,42),2)
    rect(L,560,330,132,430,(196,206,214),(158,170,182),3); line(L,[(560,470),(692,470)],(130,142,156),4)
    capsule(L,(578,400),(578,448),(110,122,136),7)
    rect(L,150,560,190,150,(150,120,96),(118,92,70),3)
    for i in range(2):
        shape(L,ell(202+i*84,592,30,13),(52,50,60),(34,32,42),3)
    shape(L,[(180,560),(198,512),(244,512),(262,560)],(178,186,196),(138,148,160),3,False)
    capsule(L,(244,522),(272,500),(110,118,130),8)
    for i in range(3):
        capsule(L,(452+i*40,300),(452+i*40,352),(110,96,84),6)
        shape(L,ell(452+i*40,368,13,18),(190,196,206),(148,156,168),2)
    rect(L,120,980,18,150,(120,86,58),(92,64,42),2); rect(L,120,920,110,18,(150,112,78),(118,86,56),2)
    return L
def bg_street(dawn=0.0,sign=True):
    L=sky((36,42,90),(170,104,104) if dawn<0.5 else (252,196,138)); stars(L,150)
    moon(L,620,130,38)
    building(L,-60,400,270,360,(206,170,150),(168,132,116),side=54,win=2)
    building(L,470,360,300,400,(222,188,156),(182,148,118),side=58,win=2)
    # kabel listrik
    for dy in (0,26,52): line(L,smooth([(-10,250+dy),(240,300+dy),(480,268+dy),(730,306+dy)]),(30,30,44),3)
    rect(L,352,300,14,470,(92,74,60),(66,52,42),2); rect(L,300,330,120,12,(92,74,60),(66,52,42),2)
    ground(L,760,(84,92,82),(52,60,52))
    road(L,900)
    tree(L,120,790,0.85); lamp(L,640,850,320)
    rect(L,-10,842,740,58,(158,154,150),(124,120,118),0)
    for i in range(9): line(L,[(i*90,842),(i*90-18,900)],(122,118,116),3)
    rect(L,18,606,150,164,(150,128,110),(118,98,84),3)
    for i in range(6): line(L,[(18,634+i*23),(168,634+i*23)],(104,88,74),4)
    rect(L,32,570,122,36,(250,246,232),(222,214,192),2); txt(L,93,589,'WARUNG',22,(90,70,80))
    shape(L,ell(150,884,58,12),(120,140,190),(84,104,156),2)
    for px in (430,478):
        shape(L,[(px,846),(px+34,846),(px+28,884),(px+6,884)],(178,104,76),(140,78,54),2,False)
        shape(L,ell(px+17,832,26,20),(52,116,78),(36,88,58),2)
    if sign:
        rect(L,540,620,14,300,(110,116,140),(70,74,96),2)
        rect(L,452,540,190,84,(250,206,90),(226,166,60),3); txt(L,547,582,'ANGKOT',40,(70,52,40))
    return L
def bg_class():
    L=sky((214,200,178),(190,172,150))
    # perspektif satu titik: dinding belakang + samping menyempit
    brick(L,[(170,180),(550,180),(550,760),(170,760)],(232,220,196),(204,190,164),rows=8,cols=6)
    shape(L,[(0,60),(170,180),(170,760),(0,980)],(216,200,174),(186,168,142),3,False)
    shape(L,[(720,60),(550,180),(550,760),(720,980)],(206,190,164),(176,158,132),3,False)
    shape(L,[(0,980),(170,760),(550,760),(720,980),(720,1280),(0,1280)],(168,138,108),(128,102,78),0,False)
    for i in range(5): line(L,[(170+i*95,760),(60+i*150,1280)],(140,112,86),3)
    # papan tulis + tulisan
    rect(L,215,250,290,200,(64,110,96),(44,82,70),4)
    txt(L,360,320,'PELAJARAN',38,(240,248,240)); txt(L,360,375,'PAGI',38,(240,248,240))
    clockface(L,360,205,34,5,0)
    # jendela dinding kiri menyempit, cahaya fajar
    for i in range(3):
        x=28+i*46; y=240+i*36; w=40-i*6; h=210-i*30
        shape(L,[(x,y),(x+w,y+18),(x+w,y+h),(x,y+h+18)],(255,220,160),(240,170,110),3,False)
    # poster kanan
    shape(L,[(600,300),(680,270),(680,470),(600,520)],(246,240,224),(220,210,190),3,False)
    txt(L,640,380,'DISIPLIN',24,(90,70,90))
    capsule(L,(360,60),(360,118),(110,104,96),8)
    for a in (0.2,2.3,4.4):
        shape(L,ell(360+math.cos(a)*62,132+math.sin(a)*16,58,15),(196,200,208),(156,162,174),2)
    shape(L,ell(360,132,20,16),(140,144,156),(104,108,120),2)
    for lx in (150,570):
        rect(L,lx-62,86,124,18,(250,248,236),(222,218,204),2)
    shape(L,[(588,560),(676,522),(676,700),(588,748)],(150,120,92),(118,92,68),3,False)
    for i,c in enumerate([(190,80,80),(80,140,180),(90,170,110)]):
        shape(L,[(600,660-i*44),(664,634-i*44),(664,662-i*44),(600,690-i*44)],c,tuple(int(v*0.7) for v in c),2,False)
    return L
def desk(L,x,y,s=1.0):
    shape(L,[(x-95*s,y),(x+95*s,y),(x+112*s,y+42*s),(x-112*s,y+42*s)],(186,142,96),(146,108,70),3,False)
    rect(L,x-92*s,y+42*s,16*s,86*s,(130,96,64),(100,72,48),2)
    rect(L,x+76*s,y+42*s,16*s,86*s,(130,96,64),(100,72,48),2)
    rect(L,x-52*s,y-16*s,104*s,16*s,(250,248,240),(222,218,206),2)  # buku
def bg_office():
    L=sky((70,80,130),(238,170,140)); stars(L,60)
    building(L,150,300,420,470,(226,224,232),(192,190,204),roof=(90,96,120),side=70,win=3,sign='OMBUDSMAN')
    for x in (230,330,430):
        rect(L,x,560,44,210,(240,238,230),(206,202,192),3)  # pilar
    rect(L,322,590,76,180,(120,170,200),(84,128,164),3); line(L,[(360,590),(360,770)],(70,104,136),4)
    for i in range(3): rect(L,286-i*26,770+i*24,148+i*52,24,(196,192,188),(160,156,152),2)
    rect(L,484,470,78,54,(70,90,130),(50,68,104),2); txt(L,523,498,'LAYANAN',16,(255,255,255))
    for bx in (170,520,580):
        shape(L,ell(bx,782,46,28),(52,104,70),(34,76,50),3)
    ground(L,842,(96,104,92),(62,70,60)); road(L,980)
    tree(L,80,800,0.9); tree(L,660,800,0.9); lamp(L,120,880,300)
    return L
def bg_sunrise():
    L=sky((120,110,170),(255,196,130))
    # matahari terbit + sinar
    glow=layer(); ImageDraw.Draw(glow).ellipse([(360-260)*S,(760-260)*S,(360+260)*S,(760+260)*S],fill=(255,214,140,110))
    L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30*S)))
    shape(L,ell(360,760,120,120),(255,226,150),(252,180,90),3)
    shape(L,[(-10,810),(150,705),(330,795),(520,695),(730,810),(730,900),(-10,900)],(120,116,140),(92,88,112),0,False)
    building(L,-80,560,280,240,(170,140,150),(130,104,116),side=44,win=2,warm=False)
    building(L,520,540,290,260,(182,150,156),(140,112,122),side=44,win=2,warm=False)
    ground(L,800,(104,116,88),(68,80,58)); road(L,980)
    tree(L,110,830,0.9); tree(L,640,830,0.9)
    for cx,cy in [(150,210),(520,160),(610,300)]:
        for dx,dy,r in [(-52,8,38),(0,-12,50),(54,8,40)]:
            shape(L,ell(cx+dx,cy+dy,r,r*0.55),(252,226,214),(238,196,188),0)
    for bx,by in [(240,300),(310,260),(450,320)]:
        line(L,smooth([(bx-22,by),(bx-6,by-12),(bx,by),(bx+8,by-12),(bx+24,by)]),(70,64,90),4)
    for px in (70,660):
        capsule(L,(px,880),(px+14,660),(110,88,70),15)
        for a in (-2.6,-1.9,-1.2,-0.5,0.2):
            line(L,smooth([(px+14,660),(px+14+math.cos(a)*86,660+math.sin(a)*54-24),(px+14+math.cos(a)*140,660+math.sin(a)*84+26)]),(58,122,84),9)
    return L
BGCACHE={}
def bg(name):
    if name not in BGCACHE: BGCACHE[name]=globals()['bg_'+name]()
    return BGCACHE[name].copy()
def flag(L,x,y,t,s=1.0):
    capsule(L,(x,y),(x,y-430*s),(150,152,160),9*s)
    wv=math.sin(t*4)*10*s
    shape(L,[(x,y-430*s),(x+150*s,y-414*s+wv),(x+150*s,y-372*s+wv),(x,y-386*s)],(214,60,70),(170,42,54),3,False)
    shape(L,[(x,y-386*s),(x+150*s,y-372*s+wv),(x+150*s,y-330*s+wv),(x,y-342*s)],(252,250,246),(224,222,216),3,False)
def motor(L,cx,gy,t):
    # menghadap kanan: lampu depan kanan, roda berputar, latar bergerak kiri
    shadow(L,cx,gy+10,240,120)
    for wx in (cx-150,cx+155):
        shape(L,ell(wx,gy-52,54,54),(44,42,52),(26,25,34),4)
        shape(L,ell(wx,gy-52,30,30),(150,152,162),(108,110,122),3)
        for i in range(3):
            a=t*9+i*math.pi/3
            line(L,[(wx-math.cos(a)*26,gy-52-math.sin(a)*26),(wx+math.cos(a)*26,gy-52+math.sin(a)*26)],(90,92,104),5)
    shape(L,[(cx-178,gy-104),(cx-120,gy-146),(cx+24,gy-146),(cx+96,gy-128),(cx+158,gy-92),(cx+132,gy-58),(cx-30,gy-58),(cx-150,gy-70)],(196,70,80),(148,46,58),3,False)
    shape(L,[(cx-196,gy-92),(cx-150,gy-126),(cx-96,gy-128),(cx-108,gy-82)],(168,54,66),(126,38,50),3,False)  # spatbor belakang
    shape(L,[(cx+96,gy-126),(cx+168,gy-104),(cx+188,gy-76),(cx+116,gy-84)],(168,54,66),(126,38,50),3,False)  # spatbor depan
    rect(L,cx-52,gy-82,150,20,(52,50,60),(34,32,42),3)  # pijakan kaki
    shape(L,[(cx-132,gy-152),(cx+44,gy-160),(cx+58,gy-134),(cx-118,gy-128)],(60,54,64),(38,34,44),3,False)  # jok
    capsule(L,(cx+132,gy-120),(cx+166,gy-198),(70,72,84),13)  # stang
    capsule(L,(cx+166,gy-198),(cx+198,gy-190),(70,72,84),10)
    capsule(L,(cx+166,gy-198),(cx+150,gy-238),(70,72,84),7)  # tangkai spion
    shape(L,ell(cx+146,gy-246,20,14),(205,220,235),(150,170,195),3)
    blur_paste(L,(cx+170,gy-230,cx+460,gy-30),
      lambda d,x0,y0: d.polygon([(q[0]*S-x0,q[1]*S-y0) for q in [(cx+196,gy-196),(cx+430,gy-150),(cx+430,gy-60),(cx+196,gy-168)]],fill=(255,226,150,90)),14)
    shape(L,ell(cx+188,gy-182,24,18),(255,236,170),(240,196,100),3)
    rect(L,cx-204,gy-176,56,68,(90,140,190),(62,104,150),3)  # boks belakang
    line(L,[(cx-204,gy-142),(cx-148,gy-142)],(44,82,126),4)
def angkot(L,cx,gy,s=1.0):
    # menghadap kanan, roda sejajar tanah, jendela teratur
    shadow(L,cx,gy+8*s,205*s,110)
    shape(L,[(cx-205*s,gy-210*s),(cx+118*s,gy-210*s),(cx+188*s,gy-150*s),(cx+198*s,gy-62*s),(cx-205*s,gy-62*s)],(86,164,196),(54,122,156),3,False)
    rect(L,cx-205*s,gy-92*s,403*s,30*s,(250,206,90),(226,166,60),2)
    for i in range(3):
        rect(L,cx+(-178+i*92)*s,gy-192*s,72*s,66*s,(214,238,248),(150,196,220),3)
    shape(L,[(cx+112*s,gy-196*s),(cx+172*s,gy-148*s),(cx+112*s,gy-148*s)],(214,238,248),(150,196,220),3,False)  # kaca depan
    rect(L,cx-30*s,gy-140*s,64*s,78*s,(74,146,178),(50,110,142),3)  # pintu geser
    line(L,[(cx+2*s,gy-140*s),(cx+2*s,gy-62*s)],(40,88,116),3)
    txt(L,cx-92*s,gy-112*s,'ANGKOT',int(24*s),(255,255,255),stroke=3)
    shape(L,ell(cx+184*s,gy-104*s,17*s,13*s),(255,236,170),(240,196,100),3)  # lampu depan
    for wx in (cx-132*s,cx+128*s):
        shape(L,ell(wx,gy-40*s,42*s,42*s),(44,42,52),(26,25,34),4)
        shape(L,ell(wx,gy-40*s,21*s,21*s),(170,172,182),(124,126,138),3)
        shape(L,ell(wx,gy-40*s,7*s,7*s),(80,82,94),(52,54,66),2)

# ---------- adegan: bergerak ke / menghadap ke / menatap ----------
def scene(i,t,lt,dur):
    p=lt/dur
    if i==0:   # wide gerbang; jalan ke kanan menghadap kanan menuju gerbang
        L=bg('school'); road(L,1080,off=t*130)
        person_side(L,285,1125,430,t,dir=1,walk=7,expr='sleepy')
        person_side(L,170,1075,360,t+0.4,dir=1,style='siswa2',walk=7,expr='sleepy')
        clockface(L,255,175,48,5,0,'05.00')
    elif i==1: # close-up kamar; weker 04.00 bergetar, bangun menguap
        L=bg('room')
        person(L,255,1150,760,t,expr='yawn',pose='yawn')
        sh=math.sin(t*40)*4
        rect(L,452,782,206,24,(120,88,64),(92,66,48),3)
        rect(L,478,806,18,120,(104,76,54),(80,58,40),2); rect(L,614,806,18,120,(104,76,54),(80,58,40),2)
        clockface(L,555+sh,672,80,4,0,'04.00')
        for a in (-0.7,-0.35,0,0.35,0.7):
            line(L,[(555+math.sin(a)*105,665-math.cos(a)*105),(555+math.sin(a)*128,665-math.cos(a)*128)],(255,214,120),6)
    elif i==2: # close-up dapur; mata berat, piring kosong
        L=bg('kitchen')
        person(L,470,1120,700,t,expr='sleepy',pose='hold')
        shape(L,ell(355,952,105,30),(252,250,244),(216,212,200),3)
        shape(L,ell(355,945,72,20),(232,228,218),(204,200,190),2)
        capsule(L,(415,905),(372,850),(170,172,182),9)  # sendok kosong terangkat
        shape(L,ell(366,840,20,26),(205,208,218),(160,164,178),3)
    elif i==3: # medium jalan; keluar ke kanan menuju papan ANGKOT, menatap kanan
        L=bg('street'); road(L,900,off=t*120); angkot(L,462,1092,1.12)
        person_side(L,180,1145,520,t,dir=1,walk=7,expr='sleepy')
    elif i==4: # menunggu; diam menghadap kanan arah angkot datang, gelisah kecil
        L=bg('street')
        sway=math.sin(t*1.6)*7
        person_side(L,250+sway,1130,520,t,dir=1,walk=0,expr='sleepy')
        mins='5 menit…' if p<0.45 else '10 menit…'
        txt(L,500,430,mins,52,(255,255,255),stroke=7)
        # angkot jauh lewat berlawanan? tidak ada: jalan kosong, hanya daun tertiup ke kiri
        for j in range(5):
            x=(620-((t*90+j*170)%760)); y=1010+((j*53)%120)
            shape(L,ell(x,y,16,8),(190,160,90),(150,122,64),2)
    elif i==5: # motor ke kanan; ibu menyetir, siswa duduk menyamping memegang ibu
        L=bg('street'); road(L,900,off=t*340)
        motor(L,350,1110,t)
        person_side(L,320,1118,430,t,dir=1,style='ibu',sit=True,hold=True,expr='sad',foot_raise=58)
        person_side(L,205,1112,380,t,dir=1,style='siswa',sit=True,hold=True,expr='sleepy',foot_raise=52)
    elif i==6: # kelas medium; guru menatap siswa, siswa menatap papan
        L=bg('class')
        person(L,548,828,400,t,style='guru',expr='neutral',pose='point')
        for (x,y,h,st) in [(205,1005,350,'siswa2'),(455,1005,350,'siswa3')]:
            person_side(L,x,y,h,t,dir=1,style=st,sit=True,expr='sleepy'); desk(L,x+108,y-112,0.9)
        person_side(L,315,1165,440,t,dir=1,sit=True,expr='sleepy'); desk(L,438,1022,1.12)
    elif i==7: # close-up ngantuk di meja; gelembung bantal
        L=bg('class')
        person(L,300,1180,780,t,expr='sleepy',pose='stand')
        desk(L,360,1030,1.7)
        bx,by=540,585+math.sin(t*2)*8
        shape(L,ell(bx,by,105,78),(250,248,252),(222,218,238),3)
        shape(L,[(bx-70,by+58),(bx-96,by+118),(bx-30,by+72)],(250,248,252),(222,218,238),3,False)
        shape(L,[(bx-58,by-8),(bx+58,by-8),(bx+72,by+34),(bx-72,by+34)],(252,248,238),(224,216,200),3)
        txt(L,bx+62,by-78,'Z',44,(255,255,255),stroke=6)
        txt(L,bx+96,by-118,'z',34,(255,255,255),stroke=6)
    elif i==8: # bertanya di gerbang; close-up terkejut, tanda tanya
        L=bg('school')
        person(L,300,1160,800,t,expr='surprise',pose='cheeks')
        txt(L,575,560+math.sin(t*3)*10,'?',110,(255,224,130),stroke=10)
    elif i==9: # wide bendera; barisan siswa disiplin menghadap bendera (kanan)
        L=bg('school'); flag(L,520,900,t,1.15)
        rect(L,48,392,400,70,(250,246,232),(222,214,192),3)
        txt(L,248,428,'DISIPLIN • UNGGULAN',30,(70,52,60))
        for j,st in enumerate(['siswa','siswa2','siswa3','siswa']):
            person_side(L,125+j*112,1125,400,t+j*0.3,dir=1,style=st,walk=0,expr='sleepy')
    elif i==10: # protes di Ombudsman; orang tua memegang papan menghadap gedung
        L=bg('office')
        person(L,205,1145,560,t,style='ibu',expr='sad',pose='sign')
        capsule(L,(118,742),(118,668),(120,96,70),9); capsule(L,(292,742),(292,668),(120,96,70),9)
        rect(L,72,572,266,96,(252,250,244),(224,220,208),3); txt(L,205,620,'TERLALU PAGI!',31,(170,50,60))
        person(L,520,1145,580,t,style='bapak',expr='sad',pose='sign')
        capsule(L,(428,736),(428,662),(120,96,70),9); capsule(L,(612,736),(612,662),(120,96,70),9)
        rect(L,392,566,256,96,(252,250,244),(224,220,208),3); txt(L,520,614,'KAJI ULANG!',34,(170,50,60))
    elif i==11: # jam besar bergeser 05.00 -> 05.30
        L=bg('school')
        mins=0 if p<0.45 else (30 if p>0.6 else int((p-0.45)/0.15*30))
        clockface(L,405,500,158,5,mins,'05.00' if mins<15 else '05.30')
        person(L,215,1160,560,t,expr='surprise' if 0.4<p<0.7 else 'happy',pose='point')
        person_side(L,520,1140,430,t,dir=-1,style='siswa2',walk=0,expr='happy')
    elif i==12: # gubernur mengumumkan; matahari mulai naik, spanduk dihentikan
        L=bg('sunrise')
        rect(L,120,300,480,82,(252,250,244),(224,220,208),3)
        txt(L,360,342,'ATURAN DIHENTIKAN',40,(60,120,80))
        person(L,300,1150,640,t,style='gubernur',expr='happy',pose='wave')
        person_side(L,540,1130,440,t,dir=-1,expr='happy',walk=0)
    else:      # penutup menyapa penonton; dua pilihan
        L=bg('sunrise')
        person(L,250,1150,700,t,expr='happy',pose='wave')
        person_side(L,520,1130,460,t,dir=-1,style='siswa2',expr='sleepy',walk=0)
        rect(L,52,300,262,78,(250,246,232),(222,214,192),3); txt(L,183,340,'LEBIH PINTAR?',27,(70,52,60))
        rect(L,406,300,262,78,(250,246,232),(222,214,192),3); txt(L,537,340,'LEBIH NGANTUK?',27,(70,52,60))
    return L
GRAIN=Image.fromarray(np.random.normal(128,3,(H,W)).clip(0,255).astype(np.uint8)).convert('RGB')
def frame(t):
    idx=max(i for i,a in enumerate(ADEGAN) if t>=a[0])
    start,kalimat,kata=ADEGAN[idx]
    end=ADEGAN[idx+1][0] if idx+1<len(ADEGAN) else DURASI
    im=scene(idx,t,t-start,end-start)
    im=im.convert('RGB').resize((W,H),Image.LANCZOS)
    # zoom pelan satu arah per adegan (teknik kode Yandra)
    z=1+0.025*((t-start)/(end-start)); cw,ch=int(W/z),int(H/z)
    im=im.crop(((W-cw)//2,(H-ch)//2,(W+cw)//2,(H+ch)//2)).resize((W,H),Image.LANCZOS)
    im=ImageChops.overlay(im,GRAIN)
    words=kalimat.split()
    cur=None
    for w,wt in zip(words,kata):
        if t>=wt: cur=w
    if cur:
        ImageDraw.Draw(im).text((360,1170),cur,font=ImageFont.truetype(FONT,56),
            fill='white',anchor='mm',stroke_width=7,stroke_fill=(40,28,40))
    return im
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--vo',default='vo-kupang.mp3'); ap.add_argument('--out',default='video-kupang-v2.mp4')
    ap.add_argument('--sheet',default='')  # simpan contact sheet frame tiap adegan saja
    a=ap.parse_args()
    if a.sheet:
        tiles=[]
        for i,(start,_,_) in enumerate(ADEGAN):
            end=ADEGAN[i+1][0] if i+1<len(ADEGAN) else DURASI
            tiles.append(frame((start+end)/2).resize((240,427),Image.LANCZOS))
        sheet=Image.new('RGB',(240*5,427*3),(20,20,26))
        for i,tl in enumerate(tiles): sheet.paste(tl,((i%5)*240,(i//5)*427))
        sheet.save(a.sheet); print('sheet',a.sheet); return
    N=int(DURASI*F)
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{W}x{H}','-r',str(F),'-i','-','-i',a.vo,
         '-c:v','libx264','-pix_fmt','yuv420p','-crf','22','-preset','medium','-tune','animation','-c:a','aac','-shortest',a.out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i/F).tobytes())
        if i%240==0: print('frame',i,'/',N,flush=True)
    p.stdin.close(); p.wait(); print('selesai',a.out)
if __name__=='__main__': main()
