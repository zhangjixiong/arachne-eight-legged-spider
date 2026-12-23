from studio import *
from PIL import ImageFont,ImageDraw
import sys,subprocess,time,imageio_ffmpeg,os
from score import score
from bisect import bisect_right
COLD='#64efe9';WARM='#ffbf64';INK='#081627';WHITE='#f2f8fe';DIM='#afc6d9';ORANGE='#ff8a52'
FONT=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
@lru_cache(None)
def ft(n,style='b'):
    return ImageFont.truetype(str(FONT/{'b':'msyhbd.ttc','r':'msyh.ttc','n':'bahnschrift.ttf','N':'ARIALNB.TTF','m':'consola.ttf'}[style]),n)
def text(d,x,y,s,n,col=WHITE,style='b',an='lm',stroke=0):
    d.text((round(x),round(y)),s,font=ft(n,style),fill=col,anchor=an,stroke_width=stroke,stroke_fill=INK)
def line(d,xy,c,w=2):d.line(xy,fill=c,width=w,joint='curve')
def dot(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def mix(x,y,u):return x+(y-x)*u
def clip(u):return min(1,max(0,u))
def smooth(u):u=clip(u);return u*u*(3-2*u)

def encode(w,h,fps,n,file,frame,audio=False):
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','rgba','-r',str(fps),'-i','pipe:0']
    if audio:
        if not (TMP/'score.wav').exists():score()
        cmd+=['-i',str(TMP/'score.wav'),'-c:a','aac','-b:a','192k']
    cmd+=['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','16','-preset','veryfast','-threads','5','-g',str(2*fps),'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(OUT/file)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE);t0=time.time()
    try:
        for i in range(n):
            im=frame(i);assert im.size==(w,h) and im.mode=='RGBA';proc.stdin.write(im.tobytes())
            if i%100==0:print(file,i,'/',n,round(time.time()-t0,1),'s')
    finally:proc.stdin.close();rc=proc.wait()
    if rc:raise RuntimeError(rc)
    print('DONE',file,round(time.time()-t0,1))


M=json.loads((OUT/'metrics.json').read_text());cuts=[0,90,195,330,435,510,660,825,1005,1155,1320]
COLD='#6DE4F3';ORANGE='#FF782F';SUN='#FF9B58';MID='#91ACB9';BASE='#0A1723'
chap=['ARACHNE','TOUCHDOWN','EXPLODED VIEW','POWER TRAIN','GEAR MESH','SIX-BAR','PHASE SHIFT','FOOT PATH','SLIP','ARACHNE']
@lru_cache(None)
def shade(w,h):
    # Gentle falloff behind the running titles and mobile UI safe area.
    u=np.linspace(0,1,h);a=np.maximum(np.clip((.302-u)/.086,0,1),np.clip((u-.675)/.13,0,1))
    return Image.fromarray(np.repeat(np.column_stack([a*5,a*10,a*17,a*232]).astype('uint8')[:,None,:],w,axis=1))

def head(d,k,ty=158):
    d.polygon([(76,ty-16),(94,ty-16),(82,ty+14),(64,ty+14)],fill=ORANGE)
    d.polygon([(101,ty-16),(113,ty-16),(101,ty+14),(89,ty+14)],fill=ORANGE)
    text(d,130,ty,'仿生机械  /  02',31,WHITE,'b');text(d,1006,ty,chap[k],33,MID,'n','rm')

def hero(d,yy,sz=108):
    text(d,65,yy,'一台电机',sz,WHITE,stroke=2)
    text(d,64,yy+sz*1.21,'带得动',sz,WHITE,stroke=2);text(d,66+3*sz,yy+sz*1.21,'八条腿？',sz,ORANGE,stroke=2)

def txt(d,main,sub='',yy=309):
    n=min(82,935//len(main));text(d,66,yy,main,n,WHITE,stroke=2)
    if sub:text(d,71,yy+104,sub,40,DIM,'r',stroke=2)

def note(d,title,small='',yy=1464,col=SUN):
    text(d,69,yy,title,53,col,stroke=2)
    if small:text(d,71,yy+83,small,36,WHITE,'r',stroke=1)

def screen(vp,X):return list(map(tuple,project(vp,X,1080,1920)))

def trail(d,pts,col,width=5):
    if len(pts)>1:line(d,pts,INK,width+5);line(d,pts,col,width)

@lru_cache(1)
def arcdata():
    return [solve(START+a)['H'] for a in np.linspace(0,m.tau,241)]
def draw(i,s):
    k=bisect_right(cuts,i)-1;f=i-cuts[k];u=f/(cuts[k+1]-cuts[k]);e=smooth(u);t=f*W/30;sh=dict()
    if k==0:
        t+=.82;sh=dict(az=108-53*u,el=45-24*e,width=568-34*e,focus=(19,0,-6),center=.493,persp=.32)
    if k==1:
        t=.8+t*.8;sh=dict(az=6+39*u,el=10.5+6*e,width=345+152*u,focus=(16,-68,-17),center=.505,persp=.32,mark=1)
    if k==2:
        v=smooth(u/.43)*(1-smooth((u-.65)/.35));t=.82+.44*u;sh=dict(az=30+24*u,el=47+12*e,width=569+233*v,focus=(6,0,6),center=.502,persp=.21,floor=0,expl=.97*v)
    if k==3:
        t=.34+t*.55;sh=dict(az=19-17*e,el=34-16*e,width=376-88*e,focus=(0,-10,0),center=.494,persp=.18,floor=0,case=.09+.72*(1-smooth(u/.26)),legs=.07*(1-e))
    if k==4:
        t=.7+t*.41;sh=dict(az=-12+26*u,el=23-20*u,width=127-26*e,focus=(-11+38*u,-22,0),center=.51,persp=.2,floor=0,case=0,legs=0)
    if k==5:
        t=t*.4;sh=dict(az=0,el=0,width=211,focus=(131,-47,-1),floor=0,case=0,drive=.19,legs=0,only='R1',persp=0,center=.497)
    if k==6:
        t=t*4/5.5;sh=dict(az=-1,el=87,width=498,focus=(19,0,0),persp=.03,floor=1,wash=1,mark=1,center=.49)
    if k==7:
        t=t/3;sh=dict(az=0,el=0,width=86,focus=(73,-224,-57),floor=0,case=0,drive=0,legs=0,only='R2',persp=0,center=.486)
    if k==8:
        t=m.pi*u;h=states(t)[0]['H'];sh=dict(az=0,el=6.5,width=56,focus=(40+states(0)[0]['H'].real-STEP*u,-224,-72),center=.48,floor=1,case=0,drive=0,legs=0,only='R2',persp=0)
    if k==9:
        t=.56+t;sh=dict(az=117-61*u,el=15+26*e,width=556+20*e,focus=(20,0,-6),center=.483,persp=.39)
    im=s.render(t,**sh);vp=s.vp;im.alpha_composite(shade(*im.size));d=ImageDraw.Draw(im);head(d,k)
    if k==0:
        hero(d,294,103);note(d,'八足机械蜘蛛','单电机驱动   /   三维运动学仿真',1460)
    if k==1:
        txt(d,'先看它怎么落脚');note(d,'四条腿撑地，四条腿前摆','地上的光圈标出近地足端。')
    if k==2:
        txt(d,'拆开机身，只有一台电机');note(d,'中间传动，两侧迈步','爆炸视图  /  位置已拉开')
    if k==3:
        txt(d,'动力怎么分到八条腿？');note(d,'7 个齿轮，4 根输出轴','每根轴的两端，各带动一条腿。')
        if u>.3:
            for j,(x,g) in enumerate(GEARS):
                if j%2:continue
                a,b=screen(vp,[(x,-41,0)])[0];p0=(a,b+21);p1=(a,1225)
                if a<24 or a>1060:continue
                line(d,[p0,p1],COLD,2);dot(d,*p0,6,COLD);text(d,a,1260,'0'+str(j//2+1),35,COLD,'n','mm',1)
    if k==4:
        txt(d,'相邻齿轮反向转动');note(d,'隔一个齿轮，转向就相同','银色齿轮连接四根输出轴。')
    if k==5:
        txt(d,'单看一条腿','曲柄转一圈，足端走一圈。')
        # The rocker diagram is taken from the same solve as the mesh.
        q=states(t)[1];pt={key:screen(vp,[(120+a.real,-56,a.imag)])[0] for key,a in dict(A=0j,B=q['B'],C=C,D=q['D'],E=q['E'],F=F,G=q['G'],H=q['H']).items()}
        for path,c in [('AB',ORANGE),('CD',COLD),('FG',COLD),('BDEB',WHITE),('GEH',SUN)]:
            p=[pt[key] for key in path];trail(d,p,c,4 if path!='AB' else 8)
        for key,a in pt.items():dot(d,*a,10,INK);dot(d,*a,6,ORANGE if key in 'ABH' else COLD)
        note(d,'六杆机构','橙色短杆持续旋转，蓝色摇杆来回摆。',1504)
    if k==6:
        txt(d,'两组曲柄，错开半圈')
        st=states(t);z=plane(st)
        for tag,x,ss,j,y,_ in LEGS:
            h=st[j]['H'];pt=screen(vp,[(x+h.real,ss*y,z)])[0];a,b=pt
            if h.imag-z-PAD<.45:
                d.ellipse((a-28,b-28,a+28,b+28),outline=WHITE,width=4);dot(d,a,b,9,COLD if j else ORANGE)
        for j,c in enumerate([ORANGE,COLD]):
            a=74+461*j;dot(d,a+13,1510,11,c);text(d,a+46,1511,'AB'[j]+' 组',48,c);line(d,[(a,1574),(a+396,1574)],'#2F434E',6)
            if j==int(((t+1e-8)%m.tau)>=m.pi):
                text(d,a+188,1510,'支撑',44,WHITE);line(d,[(a,1574),(a+max(1,396*(t%m.pi)/m.pi),1574)],c,7)
            else:text(d,a+188,1510,'前摆',44,DIM,'r')
    if k==7:
        txt(d,'足端画出一条闭合曲线','以机身为参照，跟踪右侧第二条腿。')
        def pin(a):
            h=solve(START+a)['H'];return (40+h.real,-224,h.imag)
        orb=screen(vp,[(40+v.real,-224,v.imag) for v in arcdata()]);trail(d,orb,'#526673',4);j=int(t/m.tau*240)%240
        trail(d,orb[:min(j,120)+1],ORANGE,7);trail(d,orb[120:j+1],COLD,7)
        pt=screen(vp,[pin(t)])[0];dot(d,*pt,15,INK);dot(d,*pt,10,WHITE)
        note(d,'最高离地  %.1f mm'%M['foot_lift_ground_mm'],'下方是支撑段，上方是抬腿回程。',1497)
    if k==8:
        txt(d,'踩住了，还会滑吗？','假设机身匀速向前，放慢看这半圈。')
        x0=540;z=plane(states(t));a,b=screen(vp,[(40+h.real,-224,z)])[0]
        line(d,[(x0,b-24),(x0,b+130)],WHITE,3);dot(d,a,b,10,ORANGE);text(d,540,b+159,'落脚原点',34,WHITE,'r','mm',1)
        note(d,'最大水平偏移  %.2f mm'%M['peak_abs_slip_mm'],'这是运动学估算，不是实物打滑量。',1480)
    if k==9:
        txt(d,'一台电机，八条腿交替迈步')
        note(d,'下一步：带载后还能走吗？','运动学仿真，未验证负载与摩擦。',1458)
    line(d,[(72,1681),(997,1681)],'#263C49',3);line(d,[(72,1681),(72+925*(i+1)/1320,1681)],ORANGE,4)
    text(d,72,1733,'AI 辅助创作   /   非实拍',29,MID,'r');text(d,996,1732,'CODEX   +   ARACHNE    02',27,MID,'n','rm')
    return im

def cover():
    s=Studio(1080,1440);im=s.render(1.12,az=55,el=37,width=550,focus=(13,0,-5),center=.515,persp=.33);d=ImageDraw.Draw(im);head(d,0,73);hero(d,183,108)
    text(d,68,1219,'八足机械蜘蛛',61,WHITE,stroke=2);line(d,[(70,1287),(1002,1287)],'#48616C',2)
    text(d,71,1349,'单电机   ×   六杆机构',37,SUN);text(d,1002,1349,'运动学仿真   /   AI 辅助创作',29,DIM,'r','rm');im.convert('RGB').save(OUT/'cover.png')

def stills():
    s=Studio(2400,1920);s.render(.89,az=57,el=36,width=554,focus=(14,0,-6),persp=.28).convert('RGB').save(OUT/'hero.png')
    s.render(1.12,az=38,el=50,width=864,focus=(16,0,9),expl=1,floor=0,persp=.18).convert('RGB').save(OUT/'exploded.png')
    s.render(.7,az=14,el=24,width=201,focus=(11,-14,-1),case=0,legs=0,floor=0,persp=.21).convert('RGB').save(OUT/'drive.png')
    cover();s=Studio();grid=Image.new('RGB',(270*4,480*5))
    for j,i in enumerate([0,83,98,153,199,268,338,416,469,510,612,714,751,866,953,1024,1100,1160,1211,1300]):
        im=draw(i,s);grid.paste(im.resize((270,480),Image.Resampling.LANCZOS),(j%4*270,j//4*480))
    grid.save(TMP/'sheet.jpg',quality=95)
    for file in ('cover','exploded','hero'):
        im=Image.open(OUT/(file+'.png'));im.thumbnail((810,1080));im.save(TMP/(file+'.jpg'),quality=95)

def movie():
    s=Studio();encode(1080,1920,30,1320,'ARACHNE_02_XHS.mp4',lambda i:draw(i,s),True)

def clean():
    s=Studio(1920,1080)
    def frame(i):
        if i<120:return s.render(i/30*W+.82,az=53+47*i/120,el=20,width=663,focus=(9,0,0),persp=.26)
        if i<240:return s.render((i-120)*W/60+.82,az=-11+23*(i-120)/120,el=22,width=320,focus=(0,-15,0),case=.07,legs=.033,floor=0,persp=.22)
        return s.render((i-240)*W/30+.82,az=50-29*(i-240)/120,el=31,width=755,focus=(12,0,4),persp=.21)
    encode(1920,1080,30,360,'ARACHNE_02_clean.mp4',frame)
if __name__=='__main__':
    for arg in sys.argv[1:] or ['stills']: {'stills':stills,'movie':movie,'clean':clean}[arg]()

