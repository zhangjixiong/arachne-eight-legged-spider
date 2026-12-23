"""Discrete collision screens on the actual CAD outlines. No dynamics, tolerances or deflection."""
from parts import *
import shapely as sy
from itertools import combinations

def main():
    pp=design();n=1441;theta=np.linspace(0,m.tau,n);st=[poses(t) for t in theta]
    def sweep(name):
        v=np.array([q[name] for q in st]);return v[:,0],np.exp(1j*v[:,1].real)
    # All blade projections in the same Y slab, including washers, ties and pins.
    # Project unclipped vertices of a *clipped* extruded profile to each of 8 axes.
    # A gap on any one of the axes is a sufficient condition for separation.
    dirs=np.exp(-1j*np.arange(8)*m.pi/8);bins=np.arange(30,236,4);bd={};low=0; worst=[]
    for tag,_,s,i,y,h in LEGS:
        if s<0:continue # opposite side is reflected at a half-cycle shift
        groups={}
        for p in pp:
            if p.layer!=tag:continue
            for j,(a,b) in enumerate(zip(bins,bins[1:])):
                if p.plane=='front':
                    if p.lo>b or p.hi<a:continue
                    profile=p.poly
                else:
                    profile=p.poly.intersection(box(a,-300,b,300))
                    if profile.is_empty:continue
                u=sy.get_coordinates(profile.convex_hull);q=groups.setdefault((p.group,j),[])
                if p.plane=='front':q.extend(u[:,0]+1j*u[:,1])
                else:
                    _,x,ky,kz=p.plane;w=x+ky*u[:,0]+(kz+1j)*u[:,1];q.extend(w+p.lo);q.extend(w+p.hi)
        lower=np.full((len(bins)-1,n,8),1e5);upper=-lower
        for (group,j),q in groups.items():
            o,r=sweep(group);uv=np.array(q);xy=sy.get_coordinates(sy.convex_hull(sy.multipoints(np.stack([uv.real,uv.imag],1))))
            pts=o[:,None]+r[:,None]*(xy[:,0]+1j*xy[:,1]);low=min(low,float((pts.imag.min(1)-[plane(states(t)) for t in theta]).min())) if j>=33 else low
            a=(pts[:,:,None]*dirs).real;lower[j]=np.minimum(lower[j],a.min(1));upper[j]=np.maximum(upper[j],a.max(1))
        bd[tag]=lower,upper
    for a,b in combinations(bd,2):
        l,h=bd[a];l2,h2=bd[b];gap=np.maximum(l2-h,l-h2).max(2);j,k=np.unravel_index(np.argmin(gap),gap.shape);v=(float(gap[j,k]),a,b,float(theta[k]*RAD),int(bins[j]));worst.append(v);print('slab gap',v)
    # Profile check of distinct articulated bodies on a single station. Identical by construction on 8 legs.
    local=[p for p in pp if p.layer=='L1' and p.plane=='front' and p.hi<=54]
    def poses2(p):
        a,b=sweep(p.group);u=np.array(p.poly.exterior.coords);w=a[:,None]+b[:,None]*(u[:,0]+1j*u[:,1]);return w
    from functools import lru_cache
    @lru_cache(None)
    def transform(name):
        p=next(t for t in pp if t.name==name);a,b=sweep(p.group)
        def ring(r):
            u=np.array(r.coords);v=a[:,None]+b[:,None]*(u[:,0]+1j*u[:,1]);return sy.linearrings(np.stack([v.real,v.imag],2))
        ext=ring(p.poly.exterior);holes=[ring(r) for r in p.poly.interiors];return sy.polygons(ext,np.stack(holes,1) if holes else None)
    hits=[];tested=0
    for a,b in combinations(local,2):
        if a.group==b.group or min(a.hi,b.hi)<=max(a.lo,b.lo):continue
        tested+=1;u,v=transform(a.name),transform(b.name);idx=sy.intersects(u,v)
        if idx.any():
            area=sy.area(sy.intersection(u[idx],v[idx])).max()
            if area>1.e-6:hits.append([a.name,b.name,float(area)]);print('local hit',hits[-1])
    # all 6 meshes are translationally identical or reflected; verify a pair over a full revolution.
    u=transform('gear0_teeth');v=transform('gear1_teeth');dist=sy.distance(u,v);print('mesh gap',min(dist),'toe ground minimum',low)
    out=dict(samples=n,slab_mm=4,axes=8,leg_projected_gaps_mm=sorted(worst),min_lower_bound_same_slab_mm=min(worst)[0],hip_pair_count=tested,hip_intersections=hits,gear_mesh_min_gap_mm=min(dist),outer_solids_floor_min_mm=low)
    (OUT/'interference.json').write_text(json.dumps(out,indent=2));assert not hits and min(worst)[0]>0 and min(dist)>0 and low>-1e-5
if __name__=='__main__':main()
