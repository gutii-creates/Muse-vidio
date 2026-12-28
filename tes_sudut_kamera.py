# Tes sudut kamera: bangunan detail + perspektif miring.
# Karakter memakai girl/girl_side/girl_var dari karakter.py, tidak digambar ulang.
from karakter import *
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import math, random
random.seed(11)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(n): return ImageFont.truetype(FONT, int(n*S))
def poly(L,p,c1,c2,line=3):
    if all(x<0 for x,y in p) or all(x>W for x,y in p) or all(y<0 for x,y in p) or all(y>H for x,y in p): return
    shape(L,p,c1,c2,line,False)
def ln(L,p,c,w=3): ImageDraw.Draw(L).line(k(p),fill=c,width=int(w*S),joint='curve')
def lerp(a,b,t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
def quad_pt(q,u,v):  # q = [kiri-atas, kanan-atas, kanan-bawah, kiri-bawah]
    return lerp(lerp(q[0],q[1],u), lerp(q[3],q[2],u), v)
def subquad(q,u0,u1,v0,v1):
    return [quad_pt(q,u0,v0),quad_pt(q,u1,v0),quad_pt(q,u1,v1),quad_pt(q,u0,v1)]
def tekstur_bata(L,q,baris=9,kolom=6,warna=(0,0,0,46)):
    # bata digambar satu per satu dengan variasi warna, mengikuti perspektif dinding
    rng=random.Random(int(q[0][0]*7+q[0][1]*13))
    for j in range(baris):
        off=0.5/kolom if j%2 else 0
        for i in range(-1,kolom+1):
            u0=(i+off)/kolom; u1=u0+1/kolom
            if u1<=0 or u0>=1: continue
            u0c,u1c=max(0,u0),min(1,u1)
            b=subquad(q,u0c+.004,u1c-.004,j/baris+.006,(j+1)/baris-.006)
            geser=rng.randint(-16,16)
            poly(L,b,(168+geser,104+geser//2,92+geser//3),(140+geser,82+geser//2,74+geser//3),1)
            ln(L,[b[0],b[1]],(255,235,220,70),2)   # highlight tepi atas bata
def tekstur_papan(L,q,baris=10,dasar=(238,204,164)):
    # dinding papan horizontal: tiap papan beda terang, ada serat dan paku
    rng=random.Random(int(q[0][0]*11+q[0][1]*5))
    for j in range(baris):
        papan=subquad(q,0,1,j/baris,(j+1)/baris)
        geser=rng.randint(-13,13)
        poly(L,papan,tuple(min(255,c+geser) for c in dasar),
             tuple(max(0,c+geser-34) for c in dasar),1)
        for _ in range(3):
            v=rng.uniform(.25,.75)
            ln(L,[quad_pt(papan,.04,v),quad_pt(papan,.96,v)],(160,118,84,80),1.5)
        for u in (.06,.94):
            x,y=quad_pt(papan,u,.5)
            ImageDraw.Draw(L).ellipse([(x-3)*S,(y-3)*S,(x+3)*S,(y+3)*S],fill=(110,80,60,200))
def bayangan_bawah_atap(L,q,tebal=.07):
    # gradasi bayangan di bawah lis atap
    for i in range(5):
        v0=i*tebal/5; v1=(i+1)*tebal/5
        ln(L,[quad_pt(q,0,v1),quad_pt(q,1,v1)],(50,34,44,110-i*18),7)
def tekstur_genteng(L,q,baris=6,kolom=9):
    rng=random.Random(int(q[0][0]*3+q[1][1]*7))
    for j in range(baris):
        for i in range(kolom):
            u0,u1=i/kolom,(i+1)/kolom
            g=subquad(q,u0+.006,u1-.006,j/baris+.01,(j+1)/baris-.01)
            geser=rng.randint(-14,14)
            poly(L,g,(164+geser,98+geser//2,94+geser//3),(122+geser,68+geser//2,70+geser//3),1)
            ln(L,[g[3],g[2]],(80,44,50,170),2)
def jendela_persp(L,q,hangat=True,gorden=True,embun=True):
    if hangat:  # cahaya hangat tumpah ke dinding sekitar jendela
        gx,gy=quad_pt(q,.5,.5); r=max(46,abs(q[1][0]-q[0][0])*.85)
        glow=layer(); ImageDraw.Draw(glow).ellipse([(gx-r)*S,(gy-r)*S,(gx+r)*S,(gy+r)*S],fill=(255,204,110,64))
        L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18*S)))
    poly(L,subquad(q,-.045,1.045,-.04,1.04),(122,94,100),(78,58,72),3)  # bingkai luar
    poly(L,q,(96,74,84),(58,44,62),3)
    ln(L,[quad_pt(q,0,0),quad_pt(q,1,0)],(255,240,225,120),3)
    inner=subquad(q,.10,.90,.09,.91)
    if hangat: poly(L,inner,(255,224,150),(240,158,88),2)
    else: poly(L,inner,(196,214,238),(140,164,205),2)
    ln(L,[quad_pt(inner,.5,0),quad_pt(inner,.5,1)],(70,52,60,255),3)
    ln(L,[quad_pt(inner,0,.5),quad_pt(inner,1,.5)],(70,52,60,255),3)
    if gorden:
        for u0,u1 in ((0,.30),(.70,1)):
            g=subquad(inner,u0,u1,0,.62)
            poly(L,g,(196,96,110),(150,62,84),2)
            for i in range(1,4):
                ln(L,[quad_pt(g,i/4,0),quad_pt(g,i/4,1)],(120,48,66,160),2)
    if embun:
        for _ in range(8):
            u,v=random.uniform(.06,.94),random.uniform(.70,.95)
            x,y=quad_pt(inner,u,v); r=random.uniform(2,5)
            ImageDraw.Draw(L).ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=(255,255,255,45))
    # ambang jendela bersalju
    amb=[quad_pt(q,-.05,1),quad_pt(q,1.05,1),quad_pt(q,1.02,1.10),quad_pt(q,-.02,1.10)]
    poly(L,amb,(248,250,255),(198,208,235),2)
def atap_salju(L,p,tebal=16):
    poly(L,p,(250,251,255),(196,206,234),3)
    bawah=[(x,y+tebal) for x,y in p[1:3]] if len(p)>2 else []
    if bawah: ln(L,bawah,(160,172,205,255),3)
def asap(L,x,y,n=5,skala=1.0):
    b=layer(); d=ImageDraw.Draw(b)
    for i in range(n):
        r=(16+i*13)*skala; cx=x+i*17*skala; cy=y-i*30*skala
        d.ellipse([(cx-r)*S,(cy-r*.72)*S,(cx+r)*S,(cy+r*.72)*S],fill=(255,255,255,120-i*16))
    L.alpha_composite(b.filter(ImageFilter.GaussianBlur(6*S)))
def lampu_jalan(L,x,y,tinggi=330,arah=1):
    ln(L,[(x,y),(x,y-tinggi)],(52,50,72,255),7)
    ln(L,[(x,y-tinggi),(x+arah*58,y-tinggi-26)],(52,50,72,255),6)
    gx,gy=x+arah*66,y-tinggi-18
    glow=layer(); ImageDraw.Draw(glow).ellipse([(gx-72)*S,(gy-72)*S,(gx+72)*S,(gy+72)*S],fill=(255,214,120,120))
    L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16*S)))
    poly(L,ell(gx,gy,20,24),(255,238,180),(245,180,80),3)
    poly(L,[(gx-30,gy-24),(gx+30,gy-24),(gx+16,gy-46),(gx-16,gy-46)],(60,58,84),(36,34,54),3)
    atap_salju(L,[(gx-32,gy-44),(gx+32,gy-44),(gx+18,gy-56),(gx-18,gy-56)],6)
def pohon_gundul(L,x,y,s=1.0):
    ln(L,[(x,y),(x-6*s,y-190*s)],(74,52,52,255),13*s)
    cabang=[(-70,-270),(-118,-330),(52,-292),(104,-356),(0,-368),(-44,-318),(76,-318)]
    for dx,dy in cabang:
        ln(L,[(x-4*s,y-175*s),(x+dx*s,y+dy*s)],(74,52,52,255),6*s)
        ln(L,[(x+dx*s,y+dy*s),(x+(dx-26)*s,y+(dy-52)*s)],(74,52,52,255),3.5*s)
        ln(L,[(x+dx*s,y+dy*s),(x+(dx+30)*s,y+(dy-46)*s)],(74,52,52,255),3.5*s)
        ln(L,[(x+dx*s,y+dy*s-4),(x+(dx+8)*s,y+(dy-30)*s)],(245,248,255,220),3*s)
def salju_turun(L,n=130):
    d=ImageDraw.Draw(L,'RGBA')
    for _ in range(n):
        x,y=random.uniform(0,720),random.uniform(0,1240); r=random.uniform(2,6.5)
        d.ellipse([x*S-r*S,y*S-r*S,x*S+r*S,y*S+r*S],fill=(255,255,255,int(90+r*22)))
def jejak(L,pts,skala=1.0):
    d=ImageDraw.Draw(L)
    for i,(x,y) in enumerate(pts):
        s=skala*(0.55+i*0.13); dx=13*s if i%2 else -13*s
        d.ellipse([(x+dx-11*s)*S,(y-5*s)*S,(x+dx+11*s)*S,(y+6*s)*S],fill=(178,190,222,255))
def taruh(L,kar,skala,cx,tanah_y):
    w,h=int(W*S*skala),int(H*S*skala)
    kecil=kar.resize((w,h),Image.LANCZOS)
    # kaki karakter asli ada di y=1078 dari 1280; x tengah sekitar 330
    L.alpha_composite(kecil,(int((cx-330*skala)*S),int((tanah_y-1078*skala)*S)))
def taruh_potong(L,kar,skala,cx,tanah_y,potong_y=925):
    # tempel karakter hanya sampai potong_y (rok), kaki asli tidak ikut
    kar=kar.crop((0,0,W*S,int(potong_y*S)))
    w,h=int(W*S*skala),int(potong_y*S*skala)
    L.alpha_composite(kar.resize((w,h),Image.LANCZOS),
                      (int((cx-330*skala)*S),int((tanah_y-1078*skala)*S)))
def label(im,teks):
    d=ImageDraw.Draw(im); f=ImageFont.truetype(FONT,40)
    d.text((360,1218),teks,font=f,fill='white',anchor='mm',stroke_width=6,stroke_fill=(40,28,40))
    return im
def selesai(bg,kar,skala,cx,tanah,teks,salju=True):
    taruh(bg,kar,skala,cx,tanah)
    if salju: salju_turun(bg)
    im=bg.convert('RGB').resize((W,H),Image.LANCZOS)
    return label(im,teks)

# ---------- 1. Sudut jalan kota, perspektif dua sisi ----------
def bg_jalan_kota():
    L=grad(W*S,H*S,(74,66,124),(246,172,152))
    vp=(438,548)
    # bangunan kiri menyempit ke titik hilang
    kiri=[([( -20,180),(150,250),(150,900),(-20,980)],(172,96,96),(120,66,78),'TOKO ROTI'),
          ([(150,250),(268,318),(268,812),(150,900)],(196,138,96),(142,94,72),'BUKU'),
          ([(268,318),(348,372),(348,720),(268,812)],(150,116,150),(104,80,116),'KOPI')]
    kanan=[([(740,150),(566,238),(566,892),(740,972)],(128,128,168),(88,88,126),'APOTEK'),
           ([(566,238),(472,312),(472,796),(566,892)],(190,120,104),(138,82,78),'FLORIST'),
           ([(472,312),(430,356),(430,706),(472,796)],(160,150,120),(112,104,84),'')]
    for sisi in (kiri,kanan):
        for q,c1,c2,nama in sisi:
            poly(L,q,c1,c2,3); tekstur_bata(L,q,12,6); bayangan_bawah_atap(L,q,.05)
            # atap + salju + cerobong
            atap=[(q[0][0]-8,q[0][1]+6),((q[0][0]+q[1][0])/2,(q[0][1]+q[1][1])/2-58),(q[1][0]+8,q[1][1]+6),
                  (q[1][0],q[1][1]+26),(q[0][0],q[0][1]+26)]
            poly(L,atap,(104,72,88),(70,48,66),3)
            atap_salju(L,[(atap[0][0],atap[0][1]-4),(atap[1][0],atap[1][1]-6),(atap[2][0],atap[2][1]-4),
                          (atap[2][0]-14,atap[2][1]+16),(atap[0][0]+14,atap[0][1]+16)],10)
            cx=(q[0][0]+q[1][0])/2+24; cy=(q[0][1]+q[1][1])/2-52
            rect(L,cx-13,cy-46,26,52,(150,92,84),(106,62,60),3)
            rect(L,cx-17,cy-56,34,14,(248,250,255),(200,210,236),2)
            asap(L,cx,cy-72,4,.62)
            # jendela berderet mengikuti perspektif dinding
            for v0 in (.14,.40):
                for u0 in (.12,.42,.70):
                    if u0+.24<=1: jendela_persp(L,subquad(q,u0,u0+.22,v0,v0+.20))
            # etalase toko lantai dasar + awning bersalju
            et=subquad(q,.08,.92,.70,.96); poly(L,et,(255,226,156),(238,164,92),3)
            for i in range(1,4): ln(L,[quad_pt(et,i/4,0),quad_pt(et,i/4,1)],(92,64,58,255),3)
            aw=[quad_pt(q,.02,.665),quad_pt(q,.98,.665),quad_pt(q,1.02,.715),quad_pt(q,-.02,.715)]
            poly(L,aw,(94,142,104),(60,104,76),3)
            atap_salju(L,[aw[0],aw[1],(aw[1][0],aw[1][1]+12),(aw[0][0],aw[0][1]+12)],7)
            if nama:
                papan=subquad(q,.16,.94,.585,.655)
                poly(L,papan,(66,52,74),(44,34,56),3)
                px,py=quad_pt(papan,.5,.52)
                ImageDraw.Draw(L).text((px*S,py*S),nama,fill=(255,232,170,255),anchor='mm',
                                       font=font(max(17,(q[1][0]-q[0][0])*.11)))
    # jalan + trotoar menyempit ke titik hilang
    poly(L,[(-20,1280),(150,900),(348,720),(430,706),(566,892),(740,972),(740,1280)],
         (226,232,248),(158,170,204),0)
    poly(L,[(150,1280),(300,880),(398,712),(452,706),(540,900),(610,1280)],
         (122,118,142),(84,82,108),3)
    for t in (.12,.30,.48,.66,.84):
        a=lerp((392,1280),(428,724),t); b=lerp((392,1280),(428,724),t+.07)
        ln(L,[a,b],(246,232,170,230),7-4*t)
    for sisi_x in ((150,300),(610,540)):
        for t in (.15,.4,.65,.88):
            p=lerp((sisi_x[0],1280),(sisi_x[1],880),t)
            ln(L,[p,(p[0]+(26 if sisi_x[0]<360 else -26),p[1])],(190,200,228,255),4)
    jejak(L,[(238,1236),(262,1178),(288,1128),(310,1086),(330,1052)],1.15)
    # tiang + kabel listrik melengkung
    for x,y,hh in ((128,962,430),(612,940,400),(300,830,270)):
        ln(L,[(x,y),(x,y-hh)],(58,52,66,255),8)
        ln(L,[(x-52,y-hh+18),(x+52,y-hh+18)],(58,52,66,255),6)
    for (x1,y1),(x2,y2) in (((76,550),(560,558)),((180,550),(664,558)),((128,532),(612,540))):
        pts=[(x1+(x2-x1)*i/24, y1+(y2-y1)*i/24+math.sin(i/24*math.pi)*44) for i in range(25)]
        ln(L,pts,(40,36,54,220),3)
    lampu_jalan(L,104,1010,360,1); lampu_jalan(L,648,986,340,-1)
    return L

# ---------- 2. Gerbang sekolah dari sudut miring ----------
def bg_sekolah():
    L=grad(W*S,H*S,(96,104,158),(244,184,158))
    # gedung: dinding depan miring + dinding samping lebih sempit
    depan=[(58,300),(452,214),(452,806),(58,884)]
    samping=[(452,214),(648,292),(648,842),(452,806)]
    poly(L,samping,(168,116,104),(122,80,76),3); tekstur_bata(L,samping,11,4)
    poly(L,depan,(206,140,112),(150,96,84),3); tekstur_bata(L,depan,11,7)
    # atap dua bidang + genteng + salju
    atap_d=[(38,306),(452,150),(452,214),(58,300)]
    atap_s=[(452,150),(668,300),(648,292),(452,214)]
    poly(L,atap_s,(128,76,82),(92,52,62),3); poly(L,atap_d,(156,92,96),(108,62,72),3)
    tekstur_genteng(L,atap_d,5,11); tekstur_genteng(L,atap_s,5,6)
    bayangan_bawah_atap(L,depan,.05); bayangan_bawah_atap(L,samping,.05)
    for i in range(1,7):
        ln(L,[lerp(atap_d[0],atap_d[1],i/7),lerp(atap_d[3],atap_d[2],i/7)],(96,54,64,160),3)
    atap_salju(L,[(44,300),(452,146),(452,182),(70,306)],12)
    atap_salju(L,[(452,146),(662,296),(640,300),(452,182)],12)
    rect(L,548,196,34,66,(150,92,84),(106,62,60),3); rect(L,542,184,46,16,(248,250,255),(200,210,236),2)
    asap(L,565,168,4,.7)
    # papan SEKOLAH
    papan=subquad(depan,.16,.84,.055,.16); poly(L,papan,(70,96,128),(46,66,96),3)
    px,py=quad_pt(papan,.5,.53)
    ImageDraw.Draw(L).text((px*S,py*S),'SEKOLAH',fill='white',anchor='mm',font=font(44))
    # jendela kelas dua lantai, gorden, embun
    for v0 in (.24,.52):
        for u0 in (.07,.36,.65):
            jendela_persp(L,subquad(depan,u0,u0+.26,v0,v0+.22))
        for u0 in (.14,.56):
            jendela_persp(L,subquad(samping,u0,u0+.30,v0,v0+.22))
    # pintu masuk + tangga + lampu
    pintu=subquad(depan,.38,.62,.76,1.0); poly(L,pintu,(96,62,58),(62,40,42),3)
    ln(L,[quad_pt(pintu,.5,0),quad_pt(pintu,.5,1)],(50,32,34,255),4)
    for u in (.30,.70):
        gx,gy=quad_pt(pintu,u,.48); poly(L,ell(gx,gy,7,7),(246,206,110),(200,150,60),2)
    for i in range(3):
        y=884+i*22; poly(L,[(196-i*22,y),(356+i*22,y),(372+i*22,y+22),(180-i*22,y+22)],
                          (196,202,224),(150,160,196),2)
    # tanah, jalan setapak, pagar besi diagonal, gerbang
    poly(L,[(-20,884),(452,806),(648,842),(740,884),(740,1280),(-20,1280)],
         (230,236,250),(164,176,208),0)
    poly(L,[(210,1280),(252,952),(330,952),(430,1280)],(206,212,234),(160,170,202),2)
    jejak(L,[(300,1240),(312,1188),(322,1142),(330,1102),(336,1068)],1.05)
    pohon_gundul(L,96,940,1.05)
    # tiang bendera
    ln(L,[(612,920),(612,470)],(90,92,112,255),7)
    poly(L,[(612,474),(700,500),(612,540)],(214,72,80),(168,44,58),3)
    poly(L,[(612,507),(682,524),(612,540)],(250,250,252),(206,212,232),2)
    # pagar besi perspektif diagonal di foreground
    for (x0,y0,x1,y1) in ((-20,1046,238,986),(470,982,740,1040)):
        ln(L,[(x0,y0-86),(x1,y1-86)],(52,54,76,255),6)
        ln(L,[(x0,y0-34),(x1,y1-34)],(52,54,76,255),5)
        for i in range(13):
            p=lerp((x0,y0),(x1,y1),i/12)
            ln(L,[p,(p[0],p[1]-104)],(52,54,76,255),5)
            ImageDraw.Draw(L).polygon(k([(p[0]-7,p[1]-104),(p[0]+7,p[1]-104),(p[0],p[1]-124)]),fill=(52,54,76,255))
            ln(L,[(p[0]-7,p[1]-106),(p[0]+7,p[1]-106)],(248,250,255,255),4)
    for x,y in ((238,986),(470,982)):
        rect(L,x-24,y-150,48,150,(188,132,108),(140,94,80),3)
        rect(L,x-30,y-166,60,20,(248,250,255),(198,208,234),2)
        lampu_jalan(L,x,y-150,86,1 if x<360 else -1)
    return L

# ---------- 3. Interior kafe dari sudut ----------
def bg_kafe():
    L=grad(W*S,H*S,(150,104,92),(214,160,128))
    sudut=(330,210)
    kiri=[(-20,120),sudut,(330,880),(-20,980)]          # dinding kiri miring
    kanan=[sudut,(740,150),(740,960),(330,880)]         # dinding kanan miring
    poly(L,kiri,(232,196,164),(196,152,124),3)
    poly(L,kanan,(216,172,142),(176,130,106),3)
    # garis papan dinding mengikuti perspektif
    tekstur_papan(L,kiri,9,(234,198,166)); tekstur_papan(L,kanan,9,(218,174,144))
    ln(L,[sudut,(330,880)],(120,84,66,255),5)
    # lantai papan perspektif
    lantai=[(-20,980),(330,880),(740,960),(740,1280),(-20,1280)]
    poly(L,lantai,(168,118,84),(116,78,56),0)
    for i in range(9):
        x=-20+i*96; ln(L,[(x,1280),lerp((330,880),(740,960),max(0,min(1,i/8)) )],(96,62,44,150),3)
    for v in (.25,.5,.75):
        ln(L,[lerp((-20,980),(-20,1280),v),lerp((330,880),(430,1280),v)],(96,62,44,120),3)
        ln(L,[lerp((330,880),(430,1280),v),lerp((740,960),(740,1280),v)],(96,62,44,120),3)
    # jendela besar dinding kiri, salju di luar, embun
    jw=subquad(kiri,.10,.82,.10,.62)
    poly(L,jw,(92,70,66),(60,44,46),4)
    dalam=subquad(jw,.06,.94,.06,.94)
    poly(L,dalam,(168,188,226),(226,196,190),2)
    for bx,by,bw,bh in ((.08,.42,.24,.58),(.40,.30,.26,.70),(.72,.46,.22,.54)):
        b=subquad(dalam,bx,bx+bw,by,1)
        poly(L,b,(150,110,128),(108,78,100),2)
        atap_salju(L,[b[0],b[1],(b[1][0],b[1][1]+14),(b[0][0],b[0][1]+14)],8)
        for vv in (.18,.48):
            for uu in (.16,.56):
                wq=subquad(b,uu,uu+.28,vv,vv+.24)
                poly(L,wq,(255,224,150),(240,160,92),2)
    poly(L,subquad(dalam,0,1,.86,1),(240,244,252),(198,208,234),0)
    ln(L,[quad_pt(dalam,.5,0),quad_pt(dalam,.5,1)],(92,70,66,255),5)
    ln(L,[quad_pt(dalam,0,.5),quad_pt(dalam,1,.5)],(92,70,66,255),5)
    for _ in range(26):
        x,y=quad_pt(dalam,random.uniform(.04,.96),random.uniform(.6,.97)); r=random.uniform(3,10)
        ImageDraw.Draw(L).ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=(255,255,255,80))
    # papan menu dinding kanan
    menu=subquad(kanan,.16,.72,.10,.42); poly(L,menu,(62,58,66),(42,40,50),4)
    mx,my=quad_pt(menu,.5,.16)
    ImageDraw.Draw(L).text((mx*S,my*S),'MENU',fill=(255,232,170,255),anchor='mm',font=font(34))
    for i,teks in enumerate(('KOPI  15','COKELAT 18','ROTI  12','SUP   20')):
        px,py=quad_pt(menu,.5,.38+i*.17)
        ImageDraw.Draw(L).text((px*S,py*S),teks,fill=(240,236,224,255),anchor='mm',font=font(25))
    # rak cangkir + toples
    for v in (.52,.68):
        a,b=quad_pt(kanan,.14,v),quad_pt(kanan,.86,v)
        ln(L,[a,b],(110,74,54,255),9)
        for i in range(5):
            px,py=lerp(a,b,.12+i*.19)
            rect(L,px-17,py-38,34,36,[(214,120,110),(120,168,150),(240,196,110),(150,170,220),(226,150,180)][i],
                 (120,90,90),2)
            ln(L,[(px+17,py-28),(px+30,py-20),(px+17,py-10)],(90,66,60,255),3)
    # lampu gantung hangat
    for x,y in ((150,290),(372,238),(648,330)):
        ln(L,[(x,90),(x,y)],(60,48,48,255),4)
        glow=layer(); ImageDraw.Draw(glow).ellipse([(x-86)*S,(y-40)*S,(x+86)*S,(y+110)*S],fill=(255,206,110,110))
        L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18*S)))
        poly(L,[(x-52,y+38),(x+52,y+38),(x+24,y-16),(x-24,y-16)],(84,110,104),(52,76,72),3)
        poly(L,ell(x,y+44,24,18),(255,240,190),(246,188,92),2)
    # meja-kursi kayu latar kanan
    for cx,cy,s in ((586,1006,.72),(672,1086,.9)):
        poly(L,[(cx-92*s,cy),(cx+92*s,cy),(cx+70*s,cy+30*s),(cx-70*s,cy+30*s)],(150,102,70),(104,68,46),3)
        for dx in (-64,64): ln(L,[(cx+dx*s,cy+28*s),(cx+dx*s*.86,cy+128*s)],(96,62,42,255),8*s)
        rect(L,cx-16*s,cy-34*s,32*s,32*s,(226,150,140),(170,100,96),2)
    # tanaman pot sudut
    poly(L,[(52,1046),(132,1046),(118,1146),(66,1146)],(190,104,80),(140,72,56),3)
    for dx,dy in ((-52,-120),(-18,-168),(24,-150),(58,-104),(0,-196)):
        ln(L,[(92,1046),(92+dx,1046+dy)],(70,132,86,255),7)
        poly(L,ell(92+dx,1040+dy,30,17),(96,168,108),(58,120,74),2)
    return L
def kursi_kafe(L):
    poly(L,[(96,856),(158,842),(164,1040),(104,1052)],(132,88,60),(94,60,42),3)
    poly(L,[(104,1040),(330,1020),(344,1062),(120,1086)],(150,102,70),(104,68,46),3)
    ln(L,[(142,1082),(134,1242)],(96,62,42,255),10)
    ln(L,[(326,1058),(334,1218)],(96,62,42,255),10)
def kaki_duduk(L):
    # paha mendatar ke kanan + betis turun, supaya terbaca duduk menyamping
    for dx,dy,c1,c2 in ((0,26,(240,198,176),(214,160,148)),(34,0,(252,214,190),(226,172,160))):
        poly(L,[(252+dx,1028+dy),(404+dx,1046+dy),(404+dx,1092+dy),(256+dx,1080+dy)],c1,c2,3)
        poly(L,[(380+dx,1086+dy),(424+dx,1090+dy),(420+dx,1186+dy),(382+dx,1182+dy)],c1,c2,3)
        poly(L,[(380+dx,1152+dy),(422+dx,1156+dy),(420+dx,1190+dy),(382+dx,1186+dy)],(250,250,255),(190,195,225),2)
        poly(L,[(378+dx,1184+dy),(424+dx,1188+dy),(462+dx,1216+dy),(448+dx,1234+dy),(380+dx,1228+dy)],(80,66,92),(36,28,48),3)
def meja_depan(L):
    # meja foreground kanan, karakter duduk di kiri meja, kaki terlihat
    poly(L,[(392,1018),(716,982),(740,1052),(420,1096)],(166,112,76),(116,74,50),3)
    for i in range(1,5):
        ln(L,[lerp((392,1018),(716,982),i/5),lerp((420,1096),(740,1052),i/5)],(110,70,46,150),3)
    for x,y in ((452,1090),(690,1050)):
        ln(L,[(x,y),(x-14,1246)],(96,62,42,255),11)
    # cangkir beruap di depan karakter + piring roti
    rect(L,438,958,58,48,(226,120,116),(176,82,84),3)
    ln(L,[(496,972),(524,984),(496,1000)],(120,70,66,255),5)
    asap(L,466,940,3,.5)
    poly(L,ell(596,1006,62,20),(244,240,232),(202,196,188),2)
    poly(L,ell(596,994,44,24),(232,178,108),(190,130,70),2)

# ---------- 4. Rumah pagi dari sudut luar ----------
def bg_rumah():
    L=grad(W*S,H*S,(110,116,172),(250,192,158))
    # dinding kiri (depan) dan kanan (samping), sudut rumah di x=430
    kiri=[(74,430),(430,338),(430,900),(74,972)]
    kanan=[(430,338),(668,430),(668,936),(430,900)]
    poly(L,kanan,(226,188,150),(188,146,114),3)
    poly(L,kiri,(244,210,170),(202,164,130),3)
    tekstur_papan(L,kiri,11,(246,212,172)); tekstur_papan(L,kanan,11,(228,190,152))
    bayangan_bawah_atap(L,kiri); bayangan_bawah_atap(L,kanan)
    ln(L,[(430,338),(430,900)],(150,112,84,255),6)
    # atap dua bidang, genteng, salju tebal di bubungan
    atap_k=[(46,442),(430,238),(430,338),(74,430)]
    atap_r=[(430,238),(696,442),(668,430),(430,338)]
    poly(L,atap_r,(142,84,84),(102,58,64),3); poly(L,atap_k,(170,102,98),(122,70,74),3)
    tekstur_genteng(L,atap_k,6,10); tekstur_genteng(L,atap_r,6,7)
    for i in range(1,8):
        ln(L,[lerp(atap_k[0],atap_k[1],i/8),lerp(atap_k[3],atap_k[2],i/8)],(110,62,68,170),3)
        ln(L,[lerp(atap_r[0],atap_r[1],i/8),lerp(atap_r[3],atap_r[2],i/8)],(96,52,58,170),3)
    for v in (.3,.55,.8):
        ln(L,[quad_pt(atap_k,0,v),quad_pt(atap_k,1,v)],(110,62,68,140),3)
        ln(L,[quad_pt(atap_r,0,v),quad_pt(atap_r,1,v)],(96,52,58,140),3)
    atap_salju(L,[(52,436),(430,232),(430,282),(92,430)],14)
    atap_salju(L,[(430,232),(690,436),(650,430),(430,282)],14)
    # cerobong + asap
    rect(L,540,262,42,92,(168,104,92),(124,72,66),3)
    rect(L,532,248,58,20,(248,250,255),(198,208,234),2)
    asap(L,562,228,5,.85)
    # jendela hangat berbingkai dua sisi
    jendela_persp(L,subquad(kiri,.10,.42,.16,.46))
    jendela_persp(L,subquad(kiri,.58,.90,.16,.46))
    jendela_persp(L,subquad(kanan,.16,.52,.18,.48))
    jendela_persp(L,subquad(kanan,.62,.92,.20,.46))
    # pot bunga di ambang jendela kiri
    for q in (subquad(kiri,.10,.42,.16,.46),subquad(kiri,.58,.90,.16,.46)):
        a,b=quad_pt(q,.12,1.12),quad_pt(q,.88,1.12)
        ln(L,[a,b],(140,84,66,255),12)
        for i in range(4):
            px,py=lerp(a,b,.15+i*.23)
            poly(L,ell(px,py-16,17,13),(214,110,130),(168,72,96),2)
            poly(L,ell(px+12,py-8,14,10),(96,168,108),(58,120,74),2)
    # pintu kayu + karangan + lampu teras
    pintu=subquad(kiri,.36,.66,.58,1.0)
    poly(L,pintu,(128,82,62),(90,56,44),4)
    for i in range(1,4):
        ln(L,[quad_pt(pintu,i/4,0),quad_pt(pintu,i/4,1)],(84,52,40,180),3)
    jw=subquad(pintu,.24,.76,.10,.38); poly(L,jw,(255,226,156),(240,164,92),3)
    ln(L,[quad_pt(jw,.5,0),quad_pt(jw,.5,1)],(90,56,44,255),3)
    gx,gy=quad_pt(pintu,.86,.56); poly(L,ell(gx,gy,8,8),(246,206,110),(200,150,60),2)
    # tangga teras
    for i in range(3):
        y=950+i*26
        poly(L,[(218-i*26,y),(392+i*26,y),(408+i*26,y+26),(202-i*26,y+26)],
             (204,210,232),(156,166,198),2)
    lampu_jalan(L,452,972,250,-1)
    # tanah, jalan setapak, pagar diagonal, pohon, semak
    poly(L,[(-20,972),(430,900),(668,936),(740,972),(740,1280),(-20,1280)],
         (232,238,252),(166,178,210),0)
    poly(L,[(236,1280),(282,1018),(368,1018),(470,1280)],(210,216,238),(164,174,206),2)
    jejak(L,[(338,1246),(340,1194),(338,1148),(336,1108),(334,1074)],1.1)
    pohon_gundul(L,96,1010,1.15)
    for cx,cy,s in ((120,986,1),(620,972,.9),(676,1010,.75)):
        for dx,dy,r in ((-44,0,42),(0,-24,52),(46,0,42)):
            poly(L,ell(cx+dx*s,cy+dy*s,r*s,r*.72*s),(96,140,110),(62,102,80),3)
        poly(L,ell(cx,cy-52*s,54*s,20*s),(250,251,255),(204,214,238),2)
    for (x0,y0,x1,y1) in ((-20,1110,196,1052),(500,1046,740,1106)):
        ln(L,[(x0,y0-64),(x1,y1-64)],(150,108,78,255),7)
        ln(L,[(x0,y0-22),(x1,y1-22)],(150,108,78,255),6)
        for i in range(9):
            p=lerp((x0,y0),(x1,y1),i/8)
            poly(L,[(p[0]-9,p[1]),(p[0]+9,p[1]),(p[0]+9,p[1]-92),(p[0],p[1]-108),(p[0]-9,p[1]-92)],
                 (176,130,94),(132,94,66),2)
            ln(L,[(p[0]-9,p[1]-94),(p[0]+9,p[1]-94)],(248,250,255,255),4)
    return L

if __name__=='__main__':
    frames=[]
    frames.append(('sudut-1-jalan-kota.png',
        selesai(bg_jalan_kota(),girl_side(0.2,x=370),0.60,300,1226,'1. Jalan kota - sudut jalan')))
    frames.append(('sudut-2-sekolah.png',
        selesai(bg_sekolah(),girl_var(1.2,'senang','lambai'),0.56,548,1236,'2. Sekolah - sudut miring')))
    bg=bg_kafe(); kursi_kafe(bg); taruh_potong(bg,girl_var(1.2,'netral','duduk'),0.60,292,1188); kaki_duduk(bg); meja_depan(bg)
    im=bg.convert('RGB').resize((W,H),Image.LANCZOS)
    frames.append(('sudut-3-kafe.png',label(im,'3. Kafe - sudut interior')))
    frames.append(('sudut-4-rumah.png',
        selesai(bg_rumah(),girl_var(1.2,'senang','lambai'),0.54,548,1242,'4. Rumah pagi - sudut luar')))
    for nama,im in frames: im.save(nama)
    sheet=Image.new('RGB',(W,H),'white')
    for i,(_,im) in enumerate(frames):
        sheet.paste(im.resize((W//2,H//2),Image.LANCZOS),((i%2)*W//2,(i//2)*H//2))
    sheet.save('sudut-semua.png')
    print('selesai', [n for n,_ in frames])
