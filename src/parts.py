from kin import *
from shapely.geometry import Point,Polygon,LineString,box
from shapely import affinity as af
from dataclasses import dataclass
import numpy as np

def circ(x,z,r,n=8):return Point(x,z).buffer(r,quad_segs=n)
def seg(a,b,r):return LineString([a,b]).buffer(r,quad_segs=6)
def roundbox(x,z,w,h,r):return box(x+r,z+r,w-r,h-r).buffer(r,quad_segs=4)
def gear(off):
    rp=Z*MOD/2; rb=rp*m.cos(PA); root=rp-1.25*MOD; add=rp+MOD
    def half(r):
        a=m.acos(rb/r); return (m.pi*.5*MOD-THIN)/(2*rp)+m.tan(PA)-PA-m.tan(a)+a
    pp=[]
    for j in range(Z):
        phi=off+j*m.tau/Z
        def xy(r,a):return (r*m.cos(phi+a),r*m.sin(phi+a))
        pp.extend([xy(root,-m.pi/Z),xy(root,-half(rb))]); pp.extend(xy(r,-half(r)) for r in np.linspace(rb,add,5))
        pp.append(xy(add,0)); pp.extend(xy(r,half(r)) for r in np.linspace(add,rb,5)); pp.append(xy(root,half(rb)))
    poly=Polygon(pp).difference(circ(0,0,3.3))
    for i in range(6):
        ang=off+m.pi*i/3; slot=roundbox(7,-3.9,15,3.9,2.45)
        poly=poly.difference(af.rotate(slot,ang,origin=(0,0),use_radians=True))
    return poly

@dataclass
class Part:
    name:str; group:str; plane:object; poly:object; lo:float; hi:float; mat:str; bev:float; shift:tuple; layer:str

def xy(q):return q.real,q.imag
def cr(q,r,n=7):return circ(*xy(q),r,n)
def bar(a,b,r):return seg(xy(a),xy(b),r)
def ch(poly,n):return poly.buffer(n,quad_segs=3).buffer(-n,quad_segs=3)
COLORS=dict(steel='607389',graphite='242f3c',silver='c9d6e5',copper='f56214',gold='ffab40',carbon='19222f',light='86ffff',sole='101622')
def matrix(plane):
    # columns = profile axis 1, profile axis 2, extrusion axis; last = translation
    if plane=='front':return np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0]],float)
    if plane=='top':return np.eye(3,4)
    if plane=='nose':return np.array([[0,0,1,0],[1,0,0,0],[0,1,0,0]],float)
    s,a,b,c=plane;return np.array([[b,c,1,a],[s,0,0,0],[0,1,0,0]],float)

def design():
    parts=[]
    def add(n,g,p,lo,hi,mt,be=.25,sh=(0,0,0),pl='front',layer='case'):
        assert p.is_valid and p.geom_type=='Polygon' and lo<hi, (n,p.geom_type)
        p=p.simplify(.00001,preserve_topology=True)
        parts.append(Part(n,g,pl,p,lo,hi,mt,min(be,(hi-lo)*.43),sh,layer))
    def mount(n,p,h,k,mt,sh=(0,0,0),pl='top',be=.4,ly='case'):add(n,'static',p,h,k,mt,be,sh,pl,ly)
    # Spur train: one input M, three even-indexed rotating wheels, four outputs.
    for x,g in GEARS:
        out=int(x/40)%2;h=0 if out else m.pi/Z;d=(x*.29,-53,6)
        add(g+'_teeth',g,gear(h),-26,-19,'silver' if out else 'copper',.085,d,'front','drive')
        add(g+'_boss',g,cr(0j,6.15)-cr(0j,3.3),-29,-26,'copper' if out else 'steel',.28,d,'front','drive')
        add(g+'_shaft',g,cr(0j,3.14),-41.5 if out else -36,41.5 if out else -16 if not x else 36,'steel',.16,(x*.29,-7,6),'front','drive')
        if not out:add(g+'_lock',g,cr(0j,2.3,2),-36.55,-36,'graphite',.12,d,'front','drive')
    for i,(a,b,r,mat) in enumerate([(-16,-12,13,'graphite'),(-12,-9,16,'copper'),(-9,15,16,'steel'),(15,18,16,'copper'),(18,23,14,'graphite'),(23,29,11,'steel'),(29,32,10,'graphite')]):
        mount('motor_'+str(i),cr(0j,r,12),a,b,mat,(0,33,-31),'front',.51,'drive')
    mount('motor_saddle',roundbox(-21,-22.5,21,4,2.2)-cr(0,16.07,12),-8,14,'steel',(0,33,-31),'front',.28,'drive')
    for x in [-120,-40,40,120,-80,80]:
        for j in [-1,1]:
            a,b=sorted([j*27,j*32]) if j==1 else [-32,-29]
            mount(f'bush_{x}_{j}',cr(x,5.45)-cr(x,3.36),a,b,'gold',(x*.29,j*24,4),'front',.2,'drive')
    side=Polygon([(-148,-8),(-130,-22.5),(111,-22.5),(149,-6),(152,18),(126,32),(92,32),(77,25),(-143,25)])
    for x,g in GEARS:side-=cr(x,3.38)
    for i,x in enumerate([-120,-40,40,120]):
        side=side.union(Polygon([(x-32,13),(x-25,38),(x-19,41),(x+12,30),(x+14,12)]))-cr(x+C,2)-cr(x+F,2)
    for x in [-100,-60,-20,20,60,100]:side-=roundbox(x-12,-11,x+12,12,4)
    for s in [-1,1]:
        mount(f'lateral_{s}',side,*sorted([s*32,s*36]),'steel',(0,s*43,0),'front',.37)
        for x in [-80,0,80]:
            mount(f'cheek_{s}_{x}',roundbox(x-15,15,x+11,20,1.8),*sorted([s*36,s*37]),'copper',(0,s*43,0),'front',.25)
    # Rigid bridge plates with a segmented carbon monocoque, dorsal inlay and vents.
    deck=Polygon([(-149,-25),(-127,-32),(116,-32),(153,-25),(168,-14),(168,14),(153,25),(116,32),(-127,32),(-149,25)])
    mount('keel',deck,-26,-22.5,'graphite',(0,0,-61))
    mount('dorsal',deck,24,29,'carbon',(0,0,54))
    for x in [-135,-100,-60,-20,20,60,100,136]:
        for s in [-1,1]:
            mount('strut'+str(x)+'_'+str(s),circ(x,s*29.83,2.17),-22.5,24,'steel',(0,s*27,-27))
    # Skinned central ridge and six independently removable shields.
    for j,x in enumerate([-123,-79,-35,9,53,97]):
        w=[24,29,31,31,30,27][j];k=[37,41,44,44,42,38][j]
        shield=Polygon([(x-17,-w+6),(x-11,-w),(x+8,-w),(x+23,-11),(x+23,11),(x+8,w),(x-11,w),(x-17,w-6),(x-8,0)])
        if j in [1,2,3,4]:
            for s in [-1,1]:
                for dx in [-5,3,11]:shield-=seg((x+dx,s*10),(x+dx-6,s*21),1.63)
        mount(f'shell{j}',shield,29,k,'carbon' if j not in (0,5) else 'steel',((j-2)*14,0,74),be=1.0)
        mount(f'dorsal_stripe{j}',Polygon([(x-8,0),(x-10,4),(x+14,4),(x+20,0),(x+14,-4),(x-10,-4)]),k,k+1.1,'copper',((j-2)*14,0,74))
        for s in [-1,1]:
            mount(f'deck_screw{j}_{s}',circ(x+15,s*8,1.84,3),k,k+.8,'silver',((j-2)*14,0,74))
    # Sensor face aimed along +X. Small cyan lenses are decorative, not a control model.
    for j,(a,b,w,h,mat) in enumerate([(121,144,27,7,'graphite'),(144,156,26,6,'copper'),(156,171,25,5,'carbon')]):
        mount(f'brow{j}',roundbox(-w,29,w,36+h,3),a,b,mat,(50,0,57),'nose',.65)
    mount('sensor_block',roundbox(-24,-19,24,24,7),146,175,'graphite',(62,0,4),'nose',1.4)
    for j,sgn in enumerate([-1,1]):
        for k,(a,b,r,mat) in enumerate([(175,179,10,'steel'),(179,181,8,'copper'),(181,183,6.6,'sole'),(183,183.8,4.4,'light')]):
            mount(f'eye_{j}_{k}',circ(sgn*11.5,7,r),a,b,mat,(69,sgn*6,4),'nose',.32)
        mount(f'fang{j}',roundbox(sgn*12-8,-13,sgn*12+8,-9,1.5),175,176,'silver',(64,sgn*4,-4),'nose')
    for tag,x,s,i,yt,zk in LEGS:
        sx=x*.33
        def a(n,g,p,u,v,mat,be=.21,ex=0):
            lo,hi=sorted([s*u,s*v]);sh=(sx,s*(62+ex),0)
            add(tag+'_'+n,tag+g if g else 'static',p,lo,hi,mat,be,sh,'front',tag)
        def pin(n,g,q,y0,y1,r=1.72,cap=3.55,ex=0):
            a(n+'Pin',g,cr(q,r),y0,y1,'steel',.13,ex)
            a(n+'Cap',g,cr(q,cap)-cr(q,1.55,2),y1,y1+1.15,'copper',.21,ex)
            a(n+'Key',g,cr(q,1.5,2),y1,y1+.99,'graphite',.09,ex)
        # CD, AB, FG are coplanar. BDE bridges them; EGH is mounted further out.
        a('crank','AB',(cr(0j,4.68)|bar(0j,R,3.55)|cr(R,3.65))-cr(0j,3.24)-cr(R,1.85),38,41.5,'copper',.28)
        for key,o,q in [('CD',C,D0),('FG',F,G0)]:
            a(key,key,bar(o,q,4.05)-cr(o,1.9)-cr(q,1.9),38,41.5,'silver',.33)
            pin(key[0],'',x+o,32.05,41.6,ex=0)
        # Windowed triangular coupler
        tri=Polygon([xy(q) for q in [B0,D0,E0]])
        web=tri.buffer(4.2,quad_segs=6)-tri.buffer(-4.2).buffer(1.6)
        for q in [B0,D0,E0]:web-=cr(q,1.9)
        a('link','BDE',web,43,46.5,'steel',.33,15)
        pin('B','AB',R,38,46.6,ex=17);pin('D','CD',D0,38,46.6,ex=17)
        a('carrier','EGH',bar(E0,G0,5.6)-cr(E0,1.9)-cr(G0,1.9)-bar(E0+(G0-E0)*.25,E0+(G0-E0)*.75,2.32),49,54,'copper',.38,32)
        # flush rivets under the external blade
        a('Epin','EGH',cr(E0,1.78),43,54,'silver',.15,32);a('Gpin','EGH',cr(G0,1.78),38,54,'silver',.15,32)
        a('Gspacer','EGH',cr(G0,3.31)-cr(G0,1.88),41.65,48.84,'gold',.17,32)
        # Oblique chevron blade: X is an affine function of (|Y|,Z) through E,G,H.
        kz=((G0-E0).real/(G0-E0).imag);ky=(H0.real-E0.real-kz*(H0.imag-E0.imag))/(yt-54)
        pl=(s,E0.real-54*ky-kz*E0.imag,ky,kz);yk=54+.615*(yt-54);end=yt-6
        def blade(n,p,u,v,mat,be=.36,ex=0):
            add(tag+'_'+n,tag+'EGH',p,u,v,mat,be,(sx+ex,s*117,17),pl,tag)
        # Open metal truss, black carbon inlays, flared knee, two pin bosses.
        poly=Polygon([(54,.2),(54,37),(yk-16,zk+6),(yk+1,zk+10),(yk+11,zk+4),(yk+19,zk-27),(end,-68),(end,-80),(end-5,-79),(yk-3,zk-22),(yk-11,zk-20),(73,6)])
        void=Polygon([(65,15),(65,31),(yk-15,zk-5),(yk-15,zk-27)]).intersection(poly.buffer(-6.1)).buffer(-2).buffer(2,quad_segs=3).simplify(.06)
        def taper(j,t):
            return (yk+10+(end-yk-10)*t+j,zk-21+(-67-zk+21)*t)
        slot=Polygon([taper(-6,.16),taper(1.5,.16),taper(1.1,.66),taper(-1.8,.66)]).intersection(poly.buffer(-3.0))
        if not slot.is_empty and slot.geom_type=='Polygon' and slot.area>45:poly-=slot
        poly=poly-void-circ(yk,zk-4,6.45)
        blade('arch',poly,-4.5,4.5,'silver',.57)
        upper=Polygon([(57,34),(yk-12,zk+5),(yk+1,zk+7),(yk-7,zk-3),(60,27)]).intersection(poly.buffer(-1.7)).difference(circ(yk,zk-4,10.2)).simplify(.16)
        lower=Polygon([(yk+2,zk-16),(yk+15,zk-22),(end-1,-70),(end-4,-72),(yk-3,zk-21)]).intersection(poly.buffer(-1.15)).difference(circ(yk,zk-4,10.2)).simplify(.13)
        for mside in [-1,1]:
            u,v=sorted([4.5*mside,5.85*mside]);outer=mside*6.9
            if upper.geom_type=='Polygon':blade('spine'+str(mside),upper,u,v,'carbon',.24,outer)
            if lower.geom_type=='Polygon':blade('sabre'+str(mside),lower,u,v,'carbon',.24,outer)
            u,v=sorted([4.5*mside,6.5*mside]);blade('knee'+str(mside),circ(yk,zk-4,10,10)-circ(yk,zk-4,5.55),u,v,'copper',.42,outer)
            u,v=sorted([5.5*mside,7.1*mside]);blade('bolt'+str(mside),circ(yk,zk-4,5.1,3)-circ(yk,zk-4,2.6,2),u,v,'silver',.26,outer)
        blade('hub',circ(yk,zk-4,5.38),-5.5,5.5,'graphite')
        a('shoe','EGH',cr(H0,PAD,24)-cr(H0,2.5),yt-6,yt+6,'sole',.58,117)
        a('ankle','EGH',cr(H0,2.4),yt-6,yt+6.6,'copper',.18,117)
    assert len(set(p.name for p in parts))==len(parts)
    return parts
if __name__=='__main__':
    a=design();print('parts',len(a));print([(p.name,round(p.poly.area,1)) for p in a if p.layer=='R1'])


