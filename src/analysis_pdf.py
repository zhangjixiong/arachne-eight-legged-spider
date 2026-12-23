"""Generate an illustrated two-page kinematics note. Content tied to the shipped configuration."""
from kin import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as color
from PIL import Image
import os
from pypdf import PdfReader
from pathlib import Path
import pypdfium2 as pi
M=json.loads((OUT/'metrics.json').read_text());J=json.loads((OUT/'interference.json').read_text());S=json.loads((OUT/'step_check.json').read_text())
for name,file in [('ya','msyh.ttc'),('bold','msyhbd.ttc'),('num','arialbd.ttf')]:fonts.registerFont(TTFont(name,str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/file),subfontIndex=0))
navy='#081829'; ink='#0e2233';teal='#006D78'; pale='#E6EEF2'; fog='#4d6676';linecol='#cbdade';blue='#197693';mint='#81E3E4';org='#bc490e';white='#FFFFFF';gold='#ffc372'
pgwidth,pgheight=595,842
out=OUT.parent/'pdf';out.mkdir(exist_ok=True);fname=out/'ARACHNE_02.pdf';c=Canvas(str(fname),pagesize=(595,842));c.setTitle('ARACHNE 02 | 八足机械蜘蛛运动学分析');c.setAuthor('ARACHNE / Codex 辅助创作')
def txt(x,y,t,n=10,col=ink,f='ya',anchor='l'):
    c.setFillColor(color(col));c.setFont(f,n);w=fonts.stringWidth(t,f,n);x-=w*{'l':0,'c':.5,'r':1}[anchor];assert x+w<=594 and x>=0,(x,w,t);c.drawString(x,842-y,t)
def line(x,y,x2,y2,col=linecol,w=.65):c.setStrokeColor(color(col));c.setLineWidth(w);c.line(x,842-y,x2,842-y2)
def rect0(x,y,w,h,col):c.setFillColor(color(col));c.rect(x,842-y-h,w,h,stroke=0,fill=1)
def disk(x,y,r,col):c.setFillColor(color(col));c.circle(x,842-y,r,stroke=0,fill=1)
def image(name,x,y,w,h,reg):
    im=Image.open(OUT/name).crop(reg).convert('RGB');im.save(TMP/(name+'.jpg'),quality=94);c.drawImage(str(TMP/(name+'.jpg')),x,842-y-h,width=w,height=h)
import shutil,subprocess
B=json.loads((OUT/'blender_check.json').read_text());ref='https://www.gdust.edu.cn/jdx/jdx/20220329/3925.html'
def footer(n):
    line(36,794,559,794);txt(36,813,'ARACHNE  02    /    运动学概念样机     ·     自主建模，Codex 辅助创作',8.7,fog);txt(559,814,f'0{n}    /    03',9,teal,'num','r');c.showPage()
def sec(n,y,s):txt(37,y,n,11,org,'num');txt(65,y,s,14,navy,'bold')
def title(n,t):
    rect0(0,0,595,6,teal);txt(37,39,'ARACHNE    /    02      +      '+n,9.4,teal,'num');txt(37,82,t,22,ink,'bold');line(37,100,558,100)
def copy(x,y,words):
    for i,t in enumerate(words):txt(x,y+18*i,t,10.3,ink)
def metrics(y,ls):
    for x,(k,t) in zip([37,215,390],ls):txt(x,y,k,9.9,fog);txt(x,y+32,t,21,teal,'num')
rect0(0,0,595,266,navy);image('hero.png',264,0,331,266,(0,0,2400,1920))
txt(32,35,'ARACHNE    /    02',11,mint,'num');txt(32,86,'八足机械蜘蛛',25,white,'bold');txt(32,117,'一台电机怎样带动八条腿？',13.8,gold,'bold')
for j,t in enumerate(['七个齿轮把动力分给四根横轴。','每根轴两端的曲柄相差半圈，','让两组足端轮流落地。']):txt(33,165+19*j,t,11,white)
txt(33,239,'三维运动学仿真   /   非实物测试',9,mint)
metrics(299,[('输入轴匀速','60 rpm'),('半圈名义步长',f'{STEP:.2f} mm'),('足端最高离地',f'{M["foot_lift_ground_mm"]:.2f} mm')]);line(37,352,558,352)
sec('01',383,'从一个输入到两组步态');image('drive.png',37,405,234,145,(0,232,2400,1720))
copy(286,418,['中央齿轮由电机驱动。七个直齿轮均为 20 齿，','模数 2 mm，压力角 20°，轴间距 40 mm。','每隔一个齿轮取一次输出，四根轴同向等速。','','从头到尾编号 1 至 4，L 为左，R 为右。','A 组：L1、R2、L3、R4。','B 组：R1、L2、R3、L4。'])
txt(37,568,'传动特写  /  隐去外壳与腿部，橙色为输入轮和过渡轮。',8.8,fog)
sec('02',608,'这次仿真能回答什么？')
copy(37,633,['按几何约束逐帧求出八条腿的位置，验证曲柄能否转完一圈、足端怎样换步，以及腿之间会不会相碰。',
'模型指定匀速前进，按最低足端调整机身高度。地面不施加反力，未计算电机扭矩、承载能力或动态平衡。'])
rect0(37,682,521,95,'#EDF4F5');txt(50,705,'选题来源   /   仅借鉴题目，不是原参赛作品',10,teal,'bold')
txt(50,727,'广东科技学院机电工程学院于 2022 年 3 月 29 日报道，第十届全国大学生机械创新设计大赛',9.4)
txt(50,743,'校级选拔赛中有“八足仿生机械蜘蛛”项目。本文的尺寸、机构、模型和动画均另行设计。',9.4)
txt(50,761,'查看校方原文   /   广东科技学院机电工程学院',8.6,teal,'bold');c.linkURL(ref,(50,75,280,92),relative=0,thickness=0);footer(1)
title('GEOMETRY','每条腿都是一个单自由度六杆机构')
sec('03',131,'从曲柄角求足端位置')
# Draw side projection in a conventional frame, with explicit pivot labels.
a=solve(0);p=dict(A=0j,B=B0,C=C,D=D0,E=E0,F=F,G=G0,H=H0)
def map1(q):return (138+2.42*q.real,261-2.42*q.imag)
rect0(37,151,212,318,'#F0F5F7')
for path,cl,w in [('ACFA','#B3C6CE',2.0),('AB',org,5.5),('CD',teal,4.3),('FG',teal,4.3),('BDEB',blue,3.1),('GEH',navy,3.8),('GH','#8B9EA6',.9)]:
    for u,v in zip(path,path[1:]):line(*map1(p[u]),*map1(p[v]),cl,w)
for name,(dx,dy) in zip('ABCDEFGH',[(10,3),(0,19),(10,4),(-12,-8),(-16,10),(0,-10),(-12,-6),(11,4)]):
    x,y=map1(p[name]);disk(x,y,4.1,white);disk(x,y,2.6,org if name in 'ABH' else ink);txt(x+dx,y+dy,name,10,navy,'num','c')
txt(273,167,'固定点 A、C、F，活动点 B、D、E、G、H',10.6,teal,'bold')
copy(273,194,['输入曲柄 AB 旋转后，分别以 B、C 为圆心，','用 BD、CD 为半径，求两圆交点 D。','三角板 BDE 随之确定 E 的位置。','','再以 E、F 为圆心，用 EG、FG 为半径求 G。','E、G、H 属于同一刚体，据此得到足端 H。','两次求交均保持参考构型所在的分支。'])
txt(273,338,'杆长和刚性点距  /  mm',10.4,teal,'bold')
for k,(key,v) in enumerate(M['links_mm'].items()):
    x=273+k%3*96;y=365+k//3*26;txt(x,y,key,9.5,fog,'num');txt(x+77,y,f'{v:.3f}',10,ink,'num','r')
txt(273,447,'左图为 X–Z 投影，示意杆线不代表真实轮廓。',9,fog)
line(37,493,558,493);sec('04',523,'机身坐标系下的足端轨迹');txt(557,522,'H 点中心   /   mm',9,fog,'ya','r')
def map2(q):return 68+(q.real-5)*8.10,709-(q.imag+80)*7.75
for z in [-80,-75,-70,-65,-60]:
    y=map2(1j*z)[1];line(68,y,536,y);txt(57,y+3,str(z),8,fog,'num','r')
for x in range(10,61,10):
    v=map2(x)[0];line(v,541,v,709);txt(v,725,str(x),8,fog,'num','c')
for i in range(360):
    a,b=(solve(START+v*m.pi/180)['H'] for v in [i,i+1]);line(*map2(a),*map2(b),org if i<180 else teal,2.3)
for i,lab,dx in [(0,'落脚',-23),(180,'离地',-10)]:
    x,y=map2(solve(START+i*m.pi/180)['H']);disk(x,y,4.2,org);txt(x+dx,y-10,lab,9,org,'bold')
txt(38,752,'橙色：支撑段，足端相对机身向后运动。    青色：摆动段，足端抬高并向前返回。',10,ink,'bold')
txt(38,774,'机身相对地面有小幅起伏，因此图中 H 点的竖向极差与足端最高离地距离不同。',9.4,fog);footer(2)
title('VERIFICATION','换步时机、足端滑移与干涉检查')
metrics(132,[('每圈采样，含首尾','1,441'),('支撑期最大水平偏移',f'{M["peak_abs_slip_mm"]:.2f} mm'),('机身竖直起伏',f'{M["body_heave_mm"]:.2f} mm')]);line(37,187,558,187)
sec('05',215,'前半圈 A 组支撑，后半圈 B 组支撑')
for j,(a,b,cl) in enumerate([(0,180,org),(180,360,teal)]):
    x=37+j*261;rect0(x,232,258,25,cl);txt(x+129,249,'AB'[j]+' 组   /   '+str(a)+'° – '+str(b)+'°',10,white,'bold','c')
copy(37,281,['取八个足垫最低点的包络作为地面，半径按 5.35 mm 处理。两组高度相同的时刻定义为换步点。',
'一般位置有四足处于最低位；0°、180°、360° 瞬间八足等高。等高不代表各足分担相同的载荷。'])
sec('06',340,'支撑足并没有完全停在原地')
txt(556,339,'相对落脚点的水平偏移   /   mm',9,fog,'ya','r')
def chart(a,b):return 69+468*a/180,429-b*34
for h in [-1,0,1]:
    yy=chart(0,h)[1];line(69,yy,537,yy,'#94ACB7' if not h else linecol);txt(57,yy+3,str(h),8,fog,'num','r')
for phi in range(0,181,30):
    x=chart(phi,0)[0];line(x,368,x,491);txt(x,508,str(phi)+'°',8,fog,'num','c')
first=solve(START)['H'].real;pts=[(i/4,solve(START+i*m.pi/720)['H'].real-first+i/720*STEP) for i in range(721)]
for a,b in zip(pts,pts[1:]):line(*chart(*a),*chart(*b),teal,2.1)
x,y=chart(*max(pts,key=lambda q:abs(q[1])));disk(x,y,3.7,org);txt(x+6,y-14,'-1.56',9,org,'num')
copy(37,536,[f'机身名义速度为 {SPEED:.2f} mm/s。将机身前移量加到足端相对位移上，得到足垫中心对地的水平偏移。',
f'支撑半圈内累计往返 {M["cumulative_abs_slip_mm"]:.2f} mm，末端回到原位。这是几何偏移，不是摩擦试验结果，也未计足垫滚动。'])
sec('07',593,'验证结果与三个限制')
copy(37,619,[f'01   在 {M["samples"]:,} 个相位上，同侧腿按 4 mm 宽切片、8 个投影方向检查，未检出腿间相交。',
f'       单腿髋部筛查 {J["hip_pair_count"]} 对零件；相邻齿轮的采样最小轮廓间距为 {J["gear_mesh_min_gap_mm"]:.3f} mm。未连续扫掠全部零件。',
f'02   G 点最小传动角仅 {M["min_G_deg"]:.2f}°，D 点为 {M["min_D_deg"]:.2f}°。带载前需复核扭矩、轴承受力和间隙。',
'03   机身运动由模型预设，未引入地面接触力、摩擦或弹性，不能据此判定行走速度与稳定性。'])
rect0(37,701,521,73,'#EDF4F5');txt(49,723,'文件回读与数值检查',10,teal,'bold');txt(49,743,f'STEP：{S["solid_count"]} 个有效实体。Blender：{B["frames"]} 帧、{B["toe_checks"]} 次足端核对，最大误差 {B["max_toe_error_mm"]:.6f} mm。',9.6)
txt(49,760,f'最大杆长残差 {M["maxerr_mm"]:.2e} mm。详见 cycle.csv、metrics.json 和 interference.json。',9.6);footer(3)
c.save();r=PdfReader(str(fname));assert len(r.pages)==3 and '八足机械蜘蛛' in r.pages[0].extract_text();shutil.copyfile(fname,OUT/fname.name)
if shutil.which('pdftoppm'):subprocess.run(['pdftoppm','-scale-to','1050','-png',str(fname),str(TMP/'report')],check=True)
else:
    doc=pi.PdfDocument(str(fname))
    for i,page in enumerate(doc):page.render(scale=1.24).to_pil().save(TMP/f'report-{i+1}.png')
print(fname)


