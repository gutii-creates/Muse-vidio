"""Perpustakaan pose karakter salju (Pillow + NumPy). Kanvas 720x1280 RGBA transparan, tanah y=1080.

  pose(nama, expr=None, facing=None, t=0.0)  -> Image RGBA
  kegiatan(nama, t=0.0, expr=None)           -> Image RGBA (pose + benda + perabot)
  POSE, KEGIATAN, EXPR, FACING               -> daftar nama yang tersedia

  expr   : senang sedih terkejut mengantuk kedinginan senyum_tipis netral
  facing : depan tiga_perempat kanan kiri (kiri = cermin dari kanan)
  t      : detik (kedip, menggigil, ayunan langkah, uap napas)

Contoh: latar.alpha_composite(pose('duduk_minum', expr='senang', t=1.2))
python pose.py  -> membuat contact_pose.png dan contact_kegiatan.png
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
import numpy as np, math
W,H,S=720,1280,2
O=(50,34,44,255)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
JACKET=((248,190,72),(200,122,34)); HAT=((74,156,104),(36,96,72)); SKIRT=((66,80,130),(34,38,78))
SKIN=((255,224,202),(236,182,166)); HAIR=((56,46,74),(24,20,36)); WHITE=((250,250,255),(196,202,228))
SHOE=((82,68,96),(34,28,46)); WOOD=((180,128,86),(120,80,58)); BLUE=((96,124,200),(50,66,132))
RED=((230,94,108),(170,50,80)); SNOW=((255,255,255),(204,214,240)); METAL=((150,158,184),(84,90,118))
EXPR=['senang','sedih','terkejut','mengantuk','kedinginan','senyum_tipis','netral']
FACING=['depan','tiga_perempat','kanan','kiri']

# ---------- alat gambar ----------
def new(): return Image.new('RGBA',(W*S,H*S),(0,0,0,0))
def P(pts): return [(x*S,y*S) for x,y in pts]
def fill(L,pts,c,line=3):
    pts=P(pts); xs,ys=zip(*pts)
    x0,y0,x1,y1=int(min(xs)),int(min(ys)),int(max(xs))+1,int(max(ys))+1
    w,h=max(1,x1-x0),max(1,y1-y0)
    u=np.linspace(0,1,w)[None,:]*.5+np.linspace(0,1,h)[:,None]*.5
    g=np.array(c[0])*(1-u[...,None])+np.array(c[1])*u[...,None]
    g=Image.fromarray(g.astype(np.uint8),'RGB').convert('RGBA')
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).polygon([(x-x0,y-y0) for x,y in pts],fill=255)
    part=new(); part.paste(g,(x0,y0),m); L.alpha_composite(part)
    if line: ImageDraw.Draw(L).line(pts+pts[:2],fill=O,width=line*S,joint='curve')
def oval(x,y,rx,ry,n=40): return [(x+rx*math.cos(a),y+ry*math.sin(a)) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
def E_(L,x,y,rx,ry,c,line=3): fill(L,oval(x,y,rx,ry),c,line)
def R(L,x,y,w,h,c,line=3,r=10):
    pts=[]
    for cx,cy,a0 in ((x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)):
        pts+=[(cx+r*math.cos(math.radians(a0+i*15)),cy+r*math.sin(math.radians(a0+i*15))) for i in range(7)]
    fill(L,pts,c,line)
def stroke(L,pts,w,color,cap=True):
    d=ImageDraw.Draw(L); d.line(P(pts),fill=color,width=int(w*S),joint='curve')
    if cap:
        for x,y in pts: d.ellipse([(x-w/2)*S,(y-w/2)*S,(x+w/2)*S,(y+w/2)*S],fill=color)
def limb(L,pts,w,color):
    stroke(L,pts,w+6,O); stroke(L,pts,w,color)
def mix(a,b,u): return (a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u)

# ---------- bagian tubuh ----------
def leg(L,hip,knee,ankle,side):
    limb(L,[hip,knee,ankle],30,SKIN[0])
    sock=mix(knee,ankle,.45)
    limb(L,[sock,ankle],30,WHITE[0])
    ax,ay=ankle
    if side: fill(L,[(ax-20,ay-6),(ax+16,ay-8),(ax+42,ay+8),(ax+44,ay+24),(ax-22,ay+24)],SHOE)
    else: E_(L,ax,ay+12,28,17,SHOE)
def arm(L,sh,el,hand):
    limb(L,[sh,el,hand],38,JACKET[0])
    cuff=mix(el,hand,.82); stroke(L,[cuff,hand],38,JACKET[1],False)
def mitten(L,hand):
    x,y=hand; E_(L,x,y,23,21,BLUE); E_(L,x+13,y-13,9,11,BLUE,2)
def head(expr,face,t):
    """Kepala digambar dengan pusat (360,470); hasil: (rambut belakang, depan)."""
    back,L=new(),new(); x,y=360,470; f={'depan':0,'tiga_perempat':20,'kanan':36}[face]
    fill(back,[(x-106-f*.3,y-30),(x-60,y-98),(x+60-f*.3,y-98),(x+104-f,y-30),(x+112-f,y+108),(x+56,y+120),(x-60,y+120),(x-116,y+104)],HAIR)
    E_(L,x,y,92,96,SKIN)
    if face=='kanan': fill(L,[(x+86,y-4),(x+106,y+18),(x+86,y+28)],SKIN,2)
    fill(L,[(x-97,y+40),(x-96,y-52),(x-50,y-94),(x+46,y-94),(x+95,y-50),(x+96-f*1.6,y-24),(x+f,y-28),(x-70,y-24),(x-76,y+44)],HAIR)
    d=ImageDraw.Draw(L); blink=(t%2.8)<.12
    blush=new(); bd=ImageDraw.Draw(blush); a=170 if expr=='kedinginan' else 120
    eyes=[(x+f-36,y+10),(x+f+36,y+10)]
    for i,(ex,ey) in enumerate(eyes):
        s=-1 if i==0 else 1
        bd.ellipse(P([(ex+s*12-22,ey+24),(ex+s*12+22,ey+48)]),fill=(236,88,110,a))
    L.alpha_composite(blush.filter(ImageFilter.GaussianBlur(5*S))); d=ImageDraw.Draw(L)
    for i,(ex,ey) in enumerate(eyes):
        s=-1 if i==0 else 1
        brow={'sedih':-9,'kedinginan':-9,'terkejut':0,'senang':0,'netral':0,'senyum_tipis':0,'mengantuk':3}[expr]
        by=ey-30-(8 if expr=='terkejut' else 0)
        d.line(P([(ex-s*16,by+brow),(ex+s*16,by)]),fill=O,width=5*S)
        if expr=='mengantuk' or blink: d.arc(P([(ex-16,ey-10),(ex+16,ey+8)]),0,180,fill=O,width=5*S)
        elif expr=='senang': d.arc(P([(ex-16,ey-6),(ex+16,ey+16)]),180,360,fill=O,width=6*S)
        else:
            r=17 if expr=='terkejut' else 13
            d.ellipse(P([(ex-r,ey-r),(ex+r,ey+r)]),fill=(255,255,255,255),outline=O,width=3*S)
            d.ellipse(P([(ex-8,ey-10),(ex+8,ey+10)]),fill=(84,48,48,255))
            d.ellipse(P([(ex-5,ey-7),(ex+1,ey-1)]),fill=(255,255,255,255))
    mx,my=x+f*1.2,y+60
    if expr=='senang': d.chord(P([(mx-20,my-18),(mx+20,my+14)]),0,180,fill=(150,54,70,255),outline=O,width=3*S)
    elif expr=='terkejut': d.ellipse(P([(mx-11,my-10),(mx+11,my+17)]),fill=(150,54,70,255),outline=O,width=3*S)
    elif expr=='mengantuk': d.ellipse(P([(mx-9,my-5),(mx+9,my+9)]),fill=(150,54,70,255),outline=O,width=3*S)
    elif expr=='sedih': d.arc(P([(mx-18,my),(mx+18,my+22)]),200,340,fill=O,width=4*S)
    elif expr=='kedinginan': d.line(P([(mx-18,my+4),(mx-9,my-1),(mx,my+4),(mx+9,my-1),(mx+18,my+4)]),fill=O,width=4*S)
    elif expr=='senyum_tipis': d.arc(P([(mx-18,my-14),(mx+18,my+8)]),30,150,fill=O,width=4*S)
    else: d.line(P([(mx-12,my+2),(mx+12,my+2)]),fill=O,width=4*S)
    fill(L,[(x-102,y-40),(x-90,y-104),(x-44,y-140),(x+44,y-140),(x+90,y-104),(x+102,y-40),(x,y-58)],HAT)
    d=ImageDraw.Draw(L); d.arc(P([(x-100,y-70),(x+100,y-34)]),200,340,fill=(30,82,62,255),width=4*S)
    E_(L,x,y-146,28,26,((248,242,226),(206,194,176)))
    return back,L

# ---------- benda ----------
def cup(L,x,y,t):
    stroke(L,oval(x+24,y,13,14,16),6,O,False); R(L,x-22,y-26,44,50,RED)
    for i in (-9,9): stroke(L,[(x+i+math.sin(t*4+k+i)*5,y-34-k*11) for k in range(4)],5,(255,255,255,190))
def book(L,x,y):
    fill(L,[(x-62,y-38),(x,y-26),(x,y+40),(x-62,y+26)],RED); fill(L,[(x,y-26),(x+62,y-38),(x+62,y+26),(x,y+40)],RED)
    fill(L,[(x-53,y-31),(x-3,y-20),(x-3,y+31),(x-53,y+20)],WHITE,2); fill(L,[(x+3,y-20),(x+53,y-31),(x+53,y+20),(x+3,y+31)],WHITE,2)
def bag(L,x,y):
    stroke(L,oval(x,y-52,24,22,20),9,O,False); R(L,x-48,y-52,96,116,RED,3,28); R(L,x-30,y,60,44,((240,128,130),(190,70,90)))
def snowball(L,x,y,r=28): E_(L,x,y,r,r,SNOW)
def umbrella(L,hand):
    x,y=hand; top=(x-30,y-430)
    stroke(L,[(x,y+30),(x,y),top],9,O); stroke(L,[(x,y+30),(x+20,y+34),(x+24,y+18)],9,O)
    pts=[(top[0]+180*math.cos(a),top[1]+40+120*math.sin(a)) for a in np.linspace(math.pi,2*math.pi,30)]
    pts+=[(top[0]+180-i*30,top[1]+40+(18 if i%2 else 0)) for i in range(1,12)]
    fill(L,pts,BLUE)
    for q in (-90,0,90): stroke(L,[(top[0],top[1]-80),(top[0]+q,top[1]+42)],3,O,False)
def brush(L,x,y):
    limb(L,[(x-45,y+4),(x+15,y)],8,(96,200,190)); R(L,x-58,y-12,22,18,WHITE,2,4)
def pencil(L,x,y): limb(L,[(x-12,y-36),(x+10,y+16)],9,(250,206,70)); stroke(L,[(x+10,y+16),(x+14,y+26)],5,O)

# ---------- perabot ----------
def chair(L,x=330,seat=884):
    for q in (-62,62): limb(L,[(x+q,seat+14),(x+q,1094)],12,WOOD[1])
    limb(L,[(x-72,seat),(x-84,690)],14,WOOD[0]); R(L,x-78,seat,160,24,WOOD)
def table(L,x=405,y=800,w=250):
    for q in (x+w-22,x+w-70): limb(L,[(q,y+18),(q,1094)],12,WOOD[1])
    R(L,x,y,w,24,WOOD)
def bench(L):
    for q in (175,470): limb(L,[(q,900),(q,1094)],14,METAL[1])
    for q in (720,775): R(L,150,q,350,34,WOOD)
    for q in (175,470): limb(L,[(q,760),(q,890)],10,METAL[1])
    R(L,150,884,350,26,WOOD)
def door(L,x=470,open_=False):
    R(L,x,500,210,590,((120,84,70),(84,58,52)),4)
    if open_:
        R(L,x+18,520,174,570,((255,226,150),(240,162,92)),3)
        fill(L,[(x+192,520),(x+236,548),(x+236,1070),(x+192,1090)],WOOD)
    else:
        R(L,x+18,520,174,570,WOOD); R(L,x+40,550,130,200,WOOD); E_(L,x+40,820,10,10,((255,220,110),(200,140,50)))
def gate(L):
    for x in (30,590):
        R(L,x,400,100,694,((176,86,80),(124,58,66)))
        for i in range(1,14):
            yy=400+i*48; stroke(L,[(x,yy),(x+100,yy)],3,(104,48,56),False)
            stroke(L,[(x+(30 if i%2 else 68),yy-48),(x+(30 if i%2 else 68),yy)],3,(104,48,56),False)
        R(L,x-10,380,120,30,SNOW)
    R(L,130,240,460,70,((250,244,230),(220,210,190)))
    ImageDraw.Draw(L).text((360*S,275*S),"SEKOLAH",font=ImageFont.truetype(FONT,38*S),fill=O,anchor='mm')
def bus(L,x=430):
    R(L,x,500,420,540,((255,206,76),(222,142,40)),4,36)
    R(L,x+25,560,120,480,((74,70,104),(40,38,66)))
    for q in (170,290): R(L,x+q,570,100,150,((180,220,246),(120,160,210)))
    R(L,x+25,1010,120,24,METAL); E_(L,x+240,1042,56,56,SHOE); E_(L,x+240,1042,24,24,METAL)
def snowman(L,x=545):
    for y,r in ((1020,76),(905,56),(818,40)): snowball(L,x,y,r)
    for q in (-13,13): E_(L,x+q,808,5,5,SHOE,1)
    fill(L,[(x,820),(x+38,830),(x,836)],((250,150,60),(220,100,40)),2)
    limb(L,[(x-50,895),(x-106,850)],7,WOOD[1]); limb(L,[(x+50,895),(x+104,858)],7,WOOD[1])

# ---------- pose: koordinat sendi ----------
def front(**k):
    p=dict(face='depan',expr='kedinginan',hip=(360,825),neck=(360,590),tilt=0,
        legs=[((332,825),(328,945),(328,1062)),((388,825),(392,945),(392,1062))],
        arms=[((298,625),(262,715),(270,800)),((422,625),(458,715),(450,800))],side=False)
    p.update(k); return p
def sit(**k):
    p=dict(face='kanan',expr='senang',hip=(315,862),neck=(330,640),tilt=0,side=True,seat='chair',
        legs=[((300,862),(425,864),(424,1062)),((330,866),(462,870),(470,1062))],
        arms=[((322,672),(318,774),(420,780)),((340,676),(360,782),(462,780))])
    p.update(k); return p
def step(t,run=False):
    a=math.sin(t*(11 if run else 7)); lean=42 if run else 8; hip=(350,830-abs(a)*(18 if run else 8)); legs=[]
    for q in (-a,a):
        th=math.radians(q*(46 if run else 28)); bend=math.radians((55 if run else 12)+max(0,q)*(20 if run else 8) if q<0 or run else 8)
        knee=(hip[0]+118*math.sin(th),hip[1]+118*math.cos(th))
        an=(knee[0]+118*math.sin(th-bend),min(1062,knee[1]+118*math.cos(th-bend))); legs.append((hip,knee,an))
    neck=(hip[0]+lean,hip[1]-232); sh=(neck[0],neck[1]+36); arms=[]
    for q in (a,-a):
        th=math.radians(q*(55 if run else 30)); el=(sh[0]+95*math.sin(th),sh[1]+95*math.cos(th))
        b=th+math.radians(75 if run else 22); arms.append((sh,el,(el[0]+85*math.sin(b),el[1]+85*math.cos(b))))
    if run:
        hip=(350,874-abs(a)*16); neck=(392,647-abs(a)*16); sh=(neck[0],neck[1]+36)
        fwd=((hip[0]+108,hip[1]+62),(hip[0]+112,hip[1]+185)); bwd=((hip[0]-55,hip[1]+108),(hip[0]-165,hip[1]+128))
        legs=[(hip,*(mix(bwd[i],fwd[i],(1-a)/2) for i in (0,1))),(hip,*(mix(bwd[i],fwd[i],(1+a)/2) for i in (0,1)))]
        arms=[(sh,(sh[0]+q*70-10,sh[1]+75),(sh[0]+q*70+62,sh[1]+52-q*30)) for q in (a,-a)]
    return front(face='kanan',hip=hip,neck=neck,legs=legs,arms=arms,side=True,expr='netral')

def build(name,t):
    w=math.sin(t*8)
    L0,R0=((298,625),(262,715),(270,800)),((422,625),(458,715),(450,800))
    if name=='menunggu': return front(arms=[((298,625),(268,722),(392,718)),((422,625),(452,722),(330,742))])
    if name=='melambai': return front(expr='senang',arms=[L0,((422,625),(500,612),(516+w*22,512))])
    if name=='terkejut': return front(expr='terkejut',arms=[((298,625),(236,668),(280,545)),((422,625),(484,668),(440,545))])
    if name=='mengantuk': return front(expr='mengantuk',tilt=-12,arms=[L0,((422,625),(474,690),(378,540))])
    if name in('berjalan_kiri','berjalan_kanan'): return step(t)
    if name=='berlari': return step(t,True)
    if name=='duduk_minum': return sit(table=True,prop='cup',arms=[((322,672),(330,772),(428,772)),((340,676),(374,778),(462,772))])
    if name=='duduk_membaca': return sit(prop='book',expr='senyum_tipis',tilt=-8,arms=[((322,672),(312,776),(400,748)),((340,676),(392,798),(504,748))])
    if name=='duduk_halte': return sit(seat='bench',face='tiga_perempat',expr='kedinginan',arms=[((310,672),(300,774),(390,838)),((352,676),(374,778),(418,842))])
    if name=='tulis': return sit(table=True,prop='write',expr='netral',tilt=-10,neck=(345,646),arms=[((337,678),(345,764),(432,792)),((355,682),(402,776),(496,782))])
    if name=='angkat_tangan': return sit(table=True,expr='senang',arms=[((322,672),(342,772),(430,788)),((340,676),(408,590),(416,468))])
    if name=='bungkuk_bola_salju': return front(face='kanan',side=True,expr='senang',hip=(290,880),neck=(440,745),tilt=-12,
        legs=[((282,880),(370,955),(310,1062)),((300,882),(410,950),(380,1062))],arms=[((428,775),(455,890),(505,1010)),((448,778),(510,880),(555,1010))],prop='ball_ground')
    if name in('ambil_tas','ikat_sepatu'):
        h=(470,1020) if name=='ambil_tas' else (388,1040)
        return front(face='kanan',side=True,expr='netral',hip=(280,925),neck=(385,745),tilt=-10,
            legs=[((270,925),(320,1052),(215,1062)),((295,920),(415,925),(400,1062))],
            arms=[((372,775),(385,900),(h[0]-30,h[1])),((392,778),(455,895),h)],prop='bag_ground' if name=='ambil_tas' else 'lace')
    if name=='payung': return front(expr='senyum_tipis',prop='umbrella',arms=[L0,((422,625),(472,710),(430,690))])
    if name=='buku': return front(expr='senyum_tipis',prop='book',arms=[((298,625),(258,718),(300,722)),((422,625),(462,718),(420,722))])
    if name=='cangkir': return front(expr='senang',prop='cup',arms=[((298,625),(270,720),(334,708)),((422,625),(450,720),(386,708))])
    if name=='ransel': return front(expr='netral',prop='backpack',arms=[((298,625),(264,712),(318,665)),((422,625),(456,712),(402,665))])
    if name=='bola_salju': return front(expr='senang',prop='ball',arms=[((298,625),(266,716),(330,706)),((422,625),(454,716),(390,706))])
    if name=='tidur': return dict(lying=True,face='depan',expr='mengantuk')
    return front()
POSE=['menunggu','melambai','terkejut','mengantuk','berjalan_kiri','berjalan_kanan','berlari','duduk_minum','duduk_membaca','duduk_halte',
 'bungkuk_bola_salju','ambil_tas','ikat_sepatu','payung','buku','cangkir','ransel','bola_salju']

def place_head(img,part,neck,tilt):
    r=part.rotate(tilt,center=(360*S,566*S),resample=Image.BICUBIC)
    l=new(); l.paste(r,(int((neck[0]-360)*S),int((neck[1]-24-542)*S))); img.alpha_composite(l)

def render(p,t,behind=None,extra=None):
    img=new()
    if p.get('lying'):
        R(img,70,760,40,330,WOOD); R(img,100,930,560,90,WHITE); limb(img,[(120,1020),(120,1090)],16,WOOD[1]); limb(img,[(630,1020),(630,1090)],16,WOOD[1])
        E_(img,210,900,110,48,SNOW)
        back,fr=head('mengantuk','depan',t)
        for part in (back,fr): place_head(img,part,(285,900),-72)
        fill(img,[(280,890),(400,850),(560,880+math.sin(t*2)*5),(668,900),(668,1000),(280,1000)],BLUE)
        for i in range(3): ImageDraw.Draw(img).text(((300+i*50)*S,(740-i*55-(t*20)%30)*S),"z",font=ImageFont.truetype(FONT,(36+i*12)*S),fill=O,anchor='mm')
    else:
        sh=new(); ImageDraw.Draw(sh).ellipse(P([(p['hip'][0]-150,1070),(p['hip'][0]+190,1108)]),fill=(40,40,90,100))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8*S)))
        if behind: behind(img)
        if p.get('seat')=='chair': chair(img)
        if p.get('seat')=='bench': bench(img)
        hx,hy=p['hip']; nx,ny=p['neck']; side=p['side']; shiver=math.sin(t*40)*1.3 if p['expr']=='kedinginan' else 0
        nx+=shiver; back,fr=head(p['expr'],p['face'],t); place_head(img,back,(nx,ny),p['tilt'])
        if side: arm(img,*p['arms'][0]); mitten(img,p['arms'][0][2])
        if p.get('prop')=='backpack' or p.get('pack'): R(img,nx-(130 if side else 122),ny+30,(100 if side else 244),170,RED,3,44)
        for l in p['legs']: leg(img,*l,side)
        ux,uy=hx-nx,hy-ny; n=math.hypot(ux,uy); ux,uy=ux/n,uy/n; px,py=uy,-ux
        def at(d,w): return (nx+ux*d+px*w, ny+uy*d+py*w)
        shw,hw=(52,56) if side else (74,82)
        waist=(hx,hy)
        if p.get('seat'):
            kx,ky=p['legs'][1][1]
            fill(img,[(hx-60,hy-48),(hx+44,hy-48),(kx-22,ky-30),(kx-12,ky+26),(hx-55,hy+30)],SKIRT)
            for q in (8,30): stroke(img,[(hx-30,hy-34+q),(kx-30,ky-26+q)],4,(28,30,62),False)
        else:
            kx=sum(l[1][0] for l in p['legs'])/2; ky=sum(l[1][1] for l in p['legs'])/2
            end=mix(waist,(kx,ky),.55); vx,vy=end[0]-hx,end[1]-hy; m=math.hypot(vx,vy) or 1; qx,qy=vy/m,-vx/m
            a,b=(68,112) if not side else (54,92)
            sk=[(hx-qx*a-ux*30,hy-qy*a-uy*30),(hx+qx*a-ux*30,hy+qy*a-uy*30),(end[0]+qx*b,end[1]+qy*b),(end[0]-qx*b,end[1]-qy*b)]
            fill(img,sk,SKIRT)
            for i in range(1,6): stroke(img,[mix(sk[0],sk[1],i/6),mix(sk[3],sk[2],i/6)],4,(28,30,62),False)
        fill(img,[at(8,-shw*.7),at(8,shw*.7),at(44,shw),at(n*.6,shw*.92),at(n-12,hw),at(n+4,0),at(n-12,-hw),at(n*.6,-shw*.92),at(44,-shw)],JACKET)
        stroke(img,[at(30,18 if side else 0),at(n-4,18 if side else 0)],4,(252,240,214),False)
        if p.get('prop')=='backpack' or p.get('pack'):
            for q in ((0,) if side else (-46,46)): stroke(img,[at(24,q),at(130,q*1.15)],18,(170,50,80))
        place_head(img,fr,(nx,ny),p['tilt'])
        R(img,nx-58,ny-8,116,40,HAT,3,20); R(img,nx+(18 if side else 26),ny+18,32,78,HAT,3,12)
        if p.get('table'): table(img)
        h0,h1=p['arms'][0][2],p['arms'][1][2]; mx,my=(h0[0]+h1[0])/2,(h0[1]+h1[1])/2; pr=p.get('prop')
        if pr=='umbrella': umbrella(img,h1)
        if side: arm(img,*p['arms'][1])
        else:
            for a_ in p['arms']: arm(img,*a_)
        if pr=='cup': cup(img,mx+6,my-6,t)
        if pr=='book': book(img,mx,my-14)
        if pr=='write': R(img,450,788,96,14,WHITE,2,4); pencil(img,h1[0],h1[1]-6)
        if pr=='brush': brush(img,h1[0]-6,h1[1])
        if pr=='bag_ground': bag(img,h1[0]+10,h1[1]+10)
        if pr=='ball': snowball(img,mx,my-22,36)
        if pr=='ball_ground': snowball(img,h1[0]-18,1052,38)
        if pr=='bread': R(img,mx-42,my-34,84,56,((242,196,120),(200,140,76)),3,18)
        if pr=='lace': stroke(img,[(h0[0]+4,1062),(h1[0],1040),(h1[0]+28,1066),(h1[0]-10,1052)],5,(255,255,255))
        if not side: mitten(img,h0)
        mitten(img,h1)
        if extra: extra(img)
        # uap napas
        c=(t%1.7)
        if c<1:
            b=new(); bx=nx+(100 if side else 45)+c*60; by=ny-10-c*25; r=12+c*28
            ImageDraw.Draw(b).ellipse(P([(bx-r,by-r*.7),(bx+r,by+r*.7)]),fill=(255,255,255,int(170*(1-c))))
            img.alpha_composite(b.filter(ImageFilter.GaussianBlur(6*S)))
    return img.resize((W,H),Image.LANCZOS)

def pose(name,expr=None,facing=None,t=0.0):
    if name not in POSE+['tulis','angkat_tangan','tidur','berdiri']: raise ValueError('pose tidak dikenal: '+name)
    p=build(name,t)
    if expr: p['expr']=expr
    if name=='berjalan_kiri' and facing is None: facing='kiri'
    if facing and not p.get('lying'): p['face']='kanan' if facing=='kiri' else facing
    im=render(p,t)
    return ImageOps.mirror(im) if facing=='kiri' else im

# ---------- kegiatan: (pose, ekspresi, pengaturan) ----------
def _wash(img):
    R(img,240,810,250,60,WHITE,3,24); limb(img,[(365,870),(365,1085)],40,(214,220,240))
    for i in range(7): E_(img,310+i*17,742+(i*29)%70,6,9,((190,230,255),(110,180,235)),1)
KEGIATAN={
 'bangun_tidur':('terkejut','mengantuk',{}), 'menguap':('mengantuk',None,{}),
 'sikat_gigi':('berdiri','netral',dict(prop='brush',arms=[((298,625),(262,715),(270,800)),((422,625),(486,664),(400,556))])),
 'cuci_muka':('berdiri','mengantuk',dict(arms=[((298,625),(250,705),(320,535)),((422,625),(470,705),(400,535))],_extra=_wash)),
 'sarapan':('duduk_minum','senang',dict(prop='bread')), 'memakai_jaket':('berdiri','netral',dict(arms=[((298,625),(264,712),(348,660)),((422,625),(456,712),(372,748))])),
 'memakai_ransel':('ransel',None,{}), 'membuka_pintu':('berdiri','netral',dict(_behind=door,arms=[((298,625),(262,715),(270,800)),((422,625),(470,712),(510,820))])),
 'keluar_rumah':('berjalan_kanan','senyum_tipis',dict(_behind=lambda i:door(i,70,True),pack=True)),
 'berjalan':('berjalan_kanan',None,{}), 'berlari':('berlari','terkejut',{}),
 'menunggu_bus':('menunggu',None,dict(pack=True)),
 'naik_bus':('berjalan_kanan','netral',dict(_behind=bus,pack=True)),
 'duduk_bus':('duduk_halte','mengantuk',dict(seat='chair',_behind=lambda i:(R(i,90,420,540,520,((255,206,76),(222,142,40))),R(i,130,460,460,230,((180,220,246),(120,160,210)))))),
 'turun_bus':('berjalan_kiri','netral',dict(_behind=bus,pack=True)),
 'masuk_gerbang':('berjalan_kanan','senyum_tipis',dict(_behind=gate,pack=True)),
 'duduk_kelas':('tulis','netral',dict(prop=None)), 'menulis':('tulis',None,{}), 'membaca':('duduk_membaca',None,{}),
 'angkat_tangan':('angkat_tangan',None,{}), 'makan_siang':('duduk_minum','senang',dict(prop='bread')),
 'bermain_salju':('bungkuk_bola_salju',None,{}),
 'manusia_salju':('berdiri','senang',dict(_behind=snowman,arms=[((298,625),(262,715),(270,800)),((422,625),(470,708),(512,800))])),
 'pulang_berjalan':('berjalan_kiri','senyum_tipis',dict(pack=True)),
 'masuk_rumah':('berjalan_kanan','senang',dict(_behind=lambda i:door(i,440,True),pack=True)),
 'minum_hangat':('duduk_minum',None,{}), 'mengerjakan_pr':('tulis','sedih',{}),
 'menatap_jendela':('berdiri','netral',dict(face='kanan',side=True,arms=[((350,625),(345,718),(372,795)),((368,628),(390,720),(415,790))],
      _behind=lambda i:(R(i,470,430,210,300,WOOD),R(i,488,448,174,264,((60,70,130),(120,100,160))),stroke(i,[(575,448),(575,712)],9,O),stroke(i,[(488,580),(662,580)],9,O)))),
 'melambai_perpisahan':('melambai','sedih',{}), 'tidur':('tidur',None,{}),
}
def kegiatan(name,t=0.0,expr=None):
    base,ex,over=KEGIATAN[name]; p=build(base,t); over=dict(over)
    b=over.pop('_behind',None); x=over.pop('_extra',None); p.update(over)
    if expr or ex: p['expr']=expr or ex
    im=render(p,t,b,x)
    return ImageOps.mirror(im) if base=='berjalan_kiri' else im

def sheet(names,fn,out,cols=6):
    tw,th=240,427; rows=(len(names)+cols-1)//cols
    s=Image.new('RGB',(cols*tw,rows*th),(214,222,240)); d=ImageDraw.Draw(s); f=ImageFont.truetype(FONT,15)
    for i,n in enumerate(names):
        im=fn(n).resize((tw,th),Image.LANCZOS); x,y=i%cols*tw,i//cols*th
        s.paste(im,(x,y),im); d.text((x+tw//2,y+th-22),n,font=f,fill=O[:3],anchor='mm'); d.rectangle([x,y,x+tw-1,y+th-1],outline=(160,170,200))
    s.save(out)
if __name__=='__main__':
    sheet(POSE,lambda n:pose(n,t=.3),'contact_pose.png')
    sheet(list(KEGIATAN),lambda n:kegiatan(n,t=.3),'contact_kegiatan.png')
