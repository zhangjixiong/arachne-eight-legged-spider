"""Realtime studio. CAD-derived triangle meshes, SS contact occlusion and procedural flooring."""
from geom import *
from PIL import Image
import moderngl as gl
VS='''#version 330
uniform mat4 vp,model; uniform mat3 basis;
in vec3 at,normal;in float matid;
out vec3 n,world,loc;flat out int id;
void main(){vec4 pt=model*vec4(at,1.);world=pt.xyz;loc=at;n=basis*mat3(model)*normal;id=int(matid+.1);gl_Position=vp*pt;}
'''
FS='''#version 330
in vec3 n,loc,world; flat in int id;out vec4 col;
uniform float opacity;uniform mat3 basis;uniform vec3 tint;
float bar(float v,float m,float w){float h=(v-m)/w;return exp(-h*h);}
void main(){
 vec3 N=normalize(n);float edge=1.-abs(N.z);vec3 R=reflect(vec3(0.,0.,-1.),N);vec3 nw=N*basis;
 vec3 steel=vec3(.42,.515,.61);vec3 base=steel;
 if(id==1)base=vec3(.125,.158,.197);if(id==2)base=vec3(.85,.87,.90);
 if(id==3)base=vec3(1.08,.324,.054);if(id==4)base=vec3(1.,.625,.22);
 if(id==5||id==7)base=vec3(.067,.088,.109);
 float rim=pow(edge,3.);float sky=smoothstep(-.51,.65,R.y);
 float diffuse=.27+.21*sky+.30*max(dot(N,vec3(.41,.79,.46)),0.)+.08*nw.z+.12*max(N.z,0.);
 float band=R.x+.35*R.y-.077*R.z+dot(world,vec3(.00046,.00026,.00081));
 float spec=.50*bar(band,-.55,.205)+.30*bar(band,.38,.155)+.43*bar(R.y,-.5,.13)+.31*bar(R.y,.98,.11);
 float st=bar(R.x,.855,.094)+bar(R.y,.66,.122)*.84+bar(R.y,-.83,.07)+bar(R.x,-.945,.056);
 float hot=pow(max(dot(N,normalize(vec3(.32,.26,1.))),0.),83.);
 float coat=id==1?.55:id==7?.14:id==5?.44:id==3?.42:1.;
 vec3 c1=base*(diffuse+.92*spec+.27*rim+.42*hot);
 c1+=mix(vec3(.49,.8,1.),vec3(1.,.98,.93),R.x*.5+.5)*(.47*st+.47*hot+.27*rim)*coat;
 c1+=vec3(.15,.69,1.)*max(0.,-N.x*.79-N.y*.12)*.27*coat;
 c1+=vec3(.96,.47,.14)*max(0.,N.x*.85-N.y*.4)*.12*coat;
 c1+=base*.015*sin((loc.x+loc.z*.17+loc.y*.02)*165.);
 if(id==5){vec2 l=vec2(loc.x+loc.y*.93+loc.z*.41,loc.x-loc.y+loc.z*1.26)*1.75;
   float k=sin(l.x*3.14)*sin(l.y*3.14);float g=smoothstep(.45,3.0,length(fwidth(l)));
   c1+=mix(.078*max(k,0.)+.032*abs(k),.024,g)*(.6+.6*sky);}
 if(id==6)c1=vec3(.47,1.,1.);
 if(opacity<.999)c1=mix(vec3(.12,.79,1.),c1,.32);
 c1=mix(c1,tint,.61*step(.1,tint.g));col=vec4(c1,opacity);
}
'''
QUAD='''#version 330
out vec2 uv;void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=p;gl_Position=vec4(p*2.-1.,0.,1.);}
'''
POST='''#version 330
uniform sampler2D parts,depth;uniform vec2 px;uniform float strength;in vec2 uv;out vec4 final;
uniform mat4 inv;uniform float ground,travel,showfloor,mark;uniform vec4 feet[8];
float sq(float t){return t*t;}
float grid(vec2 xy,float stepwidth){vec2 q=xy/stepwidth;vec2 g=abs(fract(q-.5)-.5)/max(vec2(.0001),fwidth(q));return 1.-min(1.,min(g.x,g.y));}
void main(){
 vec2 q=2.*uv-1.;vec3 glow=vec3(.085,.164,.20)*exp(-.8*sq(q.x+.56)-4.*sq(q.y-.16));
 vec3 bg=vec3(.022,.036,.056)+glow+vec3(.047,.066,.082)*exp(-1.*sq(q.x-.84)-6.*sq(q.y+.04));
 vec4 A=inv*vec4(q,0.,1.);vec4 B=inv*vec4(q,-.08,1.);vec3 P=A.xyz/A.w;vec3 D=normalize(B.xyz/B.w-P);
 float r=(ground-P.z)/min(-.00001,-abs(D.z));vec2 floorpos=P.xy-r*D.xy;
 float g=0.;vec2 mv=floorpos+vec2(travel,0.);g=grid(mv,40.)*.046+grid(mv,200.)*.056;
 if(showfloor>.001 && D.z>.0005){
   floorpos=P.xy-r*D.xy;mv=floorpos+vec2(travel,0.);
   float rad=dot(floorpos,floorpos);float vis=showfloor*exp(-rad/430000.);
   float e=exp(-sq((floorpos.x+130.)/194.)-sq((floorpos.y-154.)/216.));
   float slot=abs(abs(mv.y)-254.);float track=(1.-smoothstep(.25,1.25,slot))*smoothstep(1.2,1.6,abs(mod(mv.x,36.)-18.));
   float ticks=(1.-smoothstep(.11,1.05,abs(mod(mv.x,20.)-10.)))*(1.-smoothstep(4.,6.,slot));
   float sh=.65*exp(-sq(floorpos.x/169.)-sq(floorpos.y/73.));float ring=0.;vec3 band=vec3(0.);
   for(int i=0;i<8;i++){
     vec4 ft=feet[i];vec2 d=floorpos-ft.xy;float dd=dot(d,d);
     sh+=.54*exp(-dd/(90.+ft.z*16.)-ft.z*.08)+.27*exp(-dd/1190.-ft.z*.041);
     vec2 u=ft.xy-vec2(float(3-2*(i%4))*40.,sign(ft.y)*32.);vec2 v=d+u*clamp(-dot(d,u)/dot(u,u),0.,1.);sh+=.28*exp(-dot(v,v)/665.);
     if(mark>0.)band+=mark*mix(vec3(1.,.29,.055),vec3(.16,.88,1.),ft.w)*exp(-sq((sqrt(dd)-13.)/1.5)-ft.z*.8);
   }
   vec3 fl=vec3(.105,.139,.17)+vec3(.13,.18,.21)*e+vec3(.067,.094,.117)*exp(-rad/144000.)+g*vec3(.76,.88,.93);
   fl+=vec3(.54,.26,.12)*(.52*track+.44*ticks);bg=mix(bg,fl*(1.-min(.86,sh))+band,vis*smoothstep(.0,.17,D.z));
 }
 float noise=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))));bg=bg*(1.-.20*dot(q,q))+.009*(noise-.5);
 vec4 p=texture(parts,uv);if(p.a<.001){final=vec4(bg,1.);return;}
 float z=texture(depth,uv).r,aa=0.;vec2 xy=vec2(.868,.496);mat2 rot=mat2(-.7374,.6755,-.6755,-.7374);
 for(int i=0;i<15;i++){
  xy=rot*xy;float a=1.25+float(i)*1.14;float b=z-texture(depth,uv+xy*px*a).r;
  aa+=(smoothstep(.00018,.002,b)*(1.-smoothstep(.021,.057,b)));
 }
 vec3 obj=p.rgb*(1.-min(.59,aa*strength));final=vec4(obj+bg*(1.-p.a),1.);
}
'''
class Studio:
    def __init__(self,w=1080,h=1920,samples=4):
        self.w=w;self.h=h;self.aspect=w/h;c=self.c=gl.create_standalone_context(require=330);self.samples=samples;print('Studio',w,h,c.info['GL_RENDERER'])
        self.tex=c.texture((w,h),4);self.dep=c.depth_texture((w,h));self.dep.compare_func='';self.dep.repeat_x=self.dep.repeat_y=False;self.dep.filter=(gl.NEAREST,gl.NEAREST)
        self.main=c.framebuffer([self.tex],self.dep)
        self.fb=c.framebuffer([c.renderbuffer((w,h),4,samples=samples)],c.depth_renderbuffer((w,h),samples=samples)) if samples else self.main
        self.out=c.simple_framebuffer((w,h),components=4)
        self.pg=p=c.program(vertex_shader=VS,fragment_shader=FS);self.buff=[]
        for (g,vec,layer,mot),arr in meshes():
            va=c.vertex_array(p,[(c.buffer(arr.tobytes()),'3f 3f 1f','at','normal','matid')]);self.buff.append((layer,g,vec,mot,va))
        self.post=pp=c.program(vertex_shader=QUAD,fragment_shader=POST);pp['parts'].value=1;pp['depth'].value=2;pp['px'].value=(1/w,1/h)
        self.quad=c.vertex_array(pp,[]);self.c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
    def render(self,t,az=60,el=29,width=570,focus=(10,0,0),center=.5,persp=.36,roll=0,expl=0,case=1,legs=1,floor=1,mark=0,only='',wash=0,drive=1):
        vp,basis=view(az,el,width,self.aspect,focus,center,persp,roll);self.vp=vp
        c=self.c;self.fb.use();self.fb.clear(0,0,0,0,depth=1.);c.enable_only(gl.DEPTH_TEST)
        pos=poses(t);p=self.pg;p['basis'].write(basis.T.copy());p['vp'].write(vp.T.copy());st=states(t);z=plane(st)
        feet=[];col={}
        for tag,x,s,i,y,_ in LEGS:
            h=st[i]['H'];feet.append([x+h.real,s*y,h.imag-z-PAD,i]);col[tag]=(1,.31,.04) if not i else (.03,.73,.92)
        def alpha(l):return case if l=='case' else drive if l=='drive' else 1. if l==only else legs
        for l,g,vec,mot,v in sorted(self.buff,key=lambda u:-alpha(u[0])):
            a=alpha(l)
            if a<.001:continue
            if a<.999:c.enable(gl.BLEND)
            p['tint'].value=col[l] if wash and l in col else (0,0,0);p['opacity'].value=a
            p['model'].write(mat(g,pos,expl,vec).T.copy());v.render(gl.TRIANGLES)
        c.disable(gl.BLEND);c.disable(gl.DEPTH_TEST)
        if self.samples:c.copy_framebuffer(self.main,self.fb)
        self.out.use();self.tex.use(1);self.dep.use(2);pp=self.post;pp['strength'].value=.045 if width<185 else .035
        pp['feet'].write(np.array(feet,'f4'));pp['ground'].value=z;pp['travel'].value=t/m.pi*STEP;pp['showfloor'].value=floor;pp['mark'].value=mark;pp['inv'].write(np.linalg.inv(vp).T.copy())
        self.quad.render(gl.TRIANGLES,vertices=3)
        b=self.out.read(components=4,alignment=1);return Image.frombytes('RGBA',(self.w,self.h),b,'raw','RGBA',0,-1)
if __name__=='__main__':
    import time
    s=Studio(1000,920);t=time.time()
    for i,kw in enumerate([dict(),dict(az=88,el=12,width=550,mark=1),dict(az=12,el=21,width=140,case=0,legs=0,focus=(29,0,0),persp=.12,floor=0),dict(az=47,el=48,width=788,floor=0,expl=.86),dict(az=29,el=46,width=586),dict(az=110,el=49,width=522,persp=.34),dict(az=76,el=33,width=126,case=0,legs=0,only='R1',focus=(111,-40,9),persp=.12,floor=0)]):
        im=s.render(1.12,**kw);im.convert('RGB').save(TMP/f'studio{i}.jpg',quality=95)
    print('per frame:',(time.time()-t)/7)

