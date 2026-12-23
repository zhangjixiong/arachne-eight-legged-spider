"""ARACHNE 02. All positions in mm. +X forward, +Y left, +Z up. Angles in rad.
B,D,E and E,G,H are rigid ternary links. C,F are fixed rocker pivots.
Only one independent input. In X+iZ, positive input turns the OUTPUT clockwise.
No SciPy, keyframe trajectories or fitted splines are required for this solve.
"""
from pathlib import Path
import json,math as m,csv
from cmath import rect,phase
OUT=Path(__file__).resolve().parent.parent
TMP=OUT.parent.parent/'tmp'/'arachne';TMP.mkdir(exist_ok=True,parents=True)
R=7.35160;P0=-2.358768;B0=rect(R,P0)
C=6.82681+23.79324j;D0=-6.70801+19.42448j;E0=-25.52546+3.60181j
F=-19.25823+34.51708j;G0=-32.24782+34.89678j;H0=28.49175-78j
BD=abs(B0-D0);CD=abs(C-D0);EG=abs(E0-G0);FG=abs(F-G0)
RPM=60;PERIOD=60/RPM;W=m.tau/PERIOD;RAD=180/m.pi;PAD=5.35
Z=20;MOD=2.;PA=m.radians(20);THIN=.085;PITCH=Z*MOD*2
# id, station, side, phase group, foot plane, knee height in reference pose
LEGS=[(side+str(i+1),(1.5-i)*PITCH,sgn,(i+(sgn<0))%2,[174,224,226,173][i],[70,79,69,61][i]) for side,sgn in [('L',1),('R',-1)] for i in range(4)]
GEARS=[(i*40,'gear'+str(i)) for i in range(-3,4)]
def cc(a,b,ra,rb,ref):
    d=abs(b-a);u=(b-a)/d;v=(ra*ra-rb*rb+d*d)/(2*d);h=m.sqrt(ra*ra-v*v)
    ang=m.asin(min(1.,h*d/(ra*rb)))*RAD
    return a+(v+1j*m.copysign(h,ref))*u,ang

def solve(p):
    b=rect(R,P0-p);d,mu=cc(C,b,CD,BD,((D0-C)/(B0-C)).imag);u=(d-b)/(D0-B0);e=b+u*(E0-B0)
    g,nu=cc(F,e,FG,EG,((G0-F)/(E0-F)).imag);v=(g-e)/(G0-E0);h=e+v*(H0-E0)
    errs=[abs(b)-R,abs(d-C)-CD,abs(d-b)-BD,abs(e-b)-abs(E0-B0),abs(e-d)-abs(E0-D0),abs(g-e)-EG,abs(g-F)-FG,abs(h-g)-abs(H0-G0),abs(h-e)-abs(H0-E0)]
    return dict(B=b,D=d,E=e,G=g,H=h,mu=mu,nu=nu,err=max(map(abs,errs)),u=u,v=v)
# Angle zero is a true support change: equality of toe heights, solved by bisection.
def diff(p):return solve(p)['H'].imag-solve(p+m.pi)['H'].imag
lo=-1.79;hi=-1.4
assert diff(lo)>0 and diff(hi)<0
for _ in range(64):
    mid=(lo+hi)/2
    if diff(mid)>0:lo=mid
    else:hi=mid
START=(lo+hi)*.5;STEP=(solve(START)['H']-solve(START+m.pi)['H']).real;SPEED=2*STEP/PERIOD

def states(t):return [solve(START+t+k*m.pi) for k in range(2)]
def poses(t):
    st=states(t);pos={'static':(0j,0.)}
    for x,n in GEARS:pos[n]=(complex(x),-t if (int(x/40)%2) else t)
    for tag,x,s,i,y,z in LEGS:
        a=st[i];b,d,e,g,h=[a[k] for k in 'BDEGH'];p=START+t+i*m.pi
        pos[tag+'AB']=(complex(x),P0-p)
        for key,org,ref,w in [('CD',C,C,(d-C)/(D0-C)),('FG',F,F,(g-F)/(G0-F)),('BDE',b,B0,a['u']),('EGH',e,E0,a['v'])]:
            pos[tag+key]=(x+org-w*ref,phase(w))
    return pos

def plane(st):return min(a['H'].imag for a in st)-PAD

def report():
    n=1440;rows=[];allst=[];slip=[];za=[];gaps=[];nr=0
    for i in range(n+1):
        t=i*m.tau/n;st=states(t);allst+=st;a,b=st;h=a['H'];k=b['H'];z=plane(st);grp='AB' if abs(h.imag-k.imag)<1.e-8 else 'A' if h.imag<k.imag else 'B'
        assert grp==('AB' if i%(n//2)==0 else 'A' if i<n//2 else 'B')
        travel=t*STEP/m.pi;v=None
        if i<=n//2:
            v=h.real+travel-rows[0][4] if rows else 0.;slip.append(v);za.append(h.imag)
        gaps.append(abs(h.imag-k.imag));rows.append([i*PERIOD/n,360*i/n,grp,4*len(grp),h.real,h.imag,k.real,k.imag,z,h.imag-PAD-z,k.imag-PAD-z,travel,v,a['mu'],a['nu'],a['err'],*[f for key in 'BDEG' for f in (a[key].real,a[key].imag)]])
    with (OUT/'cycle.csv').open('w',newline='',encoding='utf-8-sig') as fp:
        w=csv.writer(fp);w.writerow('time_s phase_deg support_group nominal_feet HAx_mm HAz_mm HBx_mm HBz_mm ground_body_mm gapA_mm gapB_mm travel_mm slipA_from_touchdown_mm mu_D_deg mu_G_deg max_error_A_mm Bx_mm Bz_mm Dx_mm Dz_mm Ex_mm Ez_mm Gx_mm Gz_mm'.split());w.writerows(rows)
    data=dict(samples=n+1,rpm=RPM,period_s=PERIOD,step_half_cycle_mm=STEP,stride_mm=2*STEP,speed_nominal_mm_s=SPEED,foot_lift_ground_mm=max(gaps),foot_vertical_range_body_mm=max(a['H'].imag for a in allst)-min(za),body_heave_mm=max(za)-min(za),peak_abs_slip_mm=max(map(abs,slip)),cumulative_abs_slip_mm=sum(abs(p-q) for p,q in zip(slip,slip[1:])),support_change_deg=[0,180,360],start_deg=START*RAD,min_D_deg=min(a['mu'] for a in allst),min_G_deg=min(a['nu'] for a in allst),maxerr_mm=max(a['err'] for a in allst),return_error_mm=max(abs(allst[0][k]-allst[-2][k]) for k in 'BDEGH'),links_mm=dict(AB=R,BD=BD,CD=CD,BE=abs(B0-E0),DE=abs(D0-E0),EG=EG,FG=FG,EH=abs(E0-H0),GH=abs(G0-H0)))
    assert data['maxerr_mm']<1e-9 and data['return_error_mm']<1e-9
    (OUT/'metrics.json').write_text(json.dumps(data,indent=2));print(json.dumps(data,indent=1))
if __name__=='__main__':report()
