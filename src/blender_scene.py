"""Blender background import: mm, 30 fps. Generated data = to_blend.py output."""
import bpy,sys,mathutils,bmesh
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kin import *
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='ARACHNE 02 | 60 rpm';s.unit_settings.system='METRIC';s.unit_settings.scale_length=.001;s.unit_settings.length_unit='MILLIMETERS';s.render.fps=30;s.frame_start=1;s.frame_end=120
s.world=bpy.data.worlds.new('Foundry');s.world.use_nodes=True;sky=s.world.node_tree.nodes.get('Background');sky.inputs[0].default_value=(.023,.051,.09,1);sky.inputs[1].default_value=.43
s.render.engine='CYCLES';s.cycles.samples=24;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath='//renders/arachne_'
mats={}
for name,rgb in dict(steel=(.16,.24,.33),silver=(.68,.74,.82),graphite=(.022,.039,.061),gold=(.86,.47,.092),copper=(.98,.145,.014),carbon=(.018,.026,.042),sole=(.009,.014,.02),light=(.087,1.,1.),floor=(.035,.068,.095)).items():
    ma=bpy.data.materials.new(name);ma.use_nodes=True;ma.diffuse_color=(*rgb,1.);ma.metallic=.68 if name in ['steel','gold','silver'] else .23;ma.roughness=.27 if name not in ('sole','floor') else .62
    t=ma.node_tree;p=t.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=ma.diffuse_color;p.inputs['Metallic'].default_value=ma.metallic;p.inputs['Roughness'].default_value=ma.roughness
    if name=='light':p.inputs['Emission Color'].default_value=(*rgb,1);p.inputs['Emission Strength'].default_value=2.
    if name=='carbon':
        pic=t.nodes.new('ShaderNodeTexChecker');pic.inputs[1].default_value=(.015,.022,.035,1);pic.inputs[2].default_value=(.042,.058,.073,1);pic.inputs[3].default_value=1.5;pic.location=(-370,310)
        crd=t.nodes.new('ShaderNodeTexCoord');crd.location=(-600,370);t.links.new(crd.outputs['Object'],pic.inputs[0]);t.links.new(pic.outputs[0],p.inputs[0])
    mats[name]=ma

def new(n,data,coll):
    ob=bpy.data.objects.new(n,data);coll.objects.link(ob);return ob

def coll(n):
    cc=bpy.data.collections.new(n);s.collection.children.link(cc);return cc
parents={};cols={};camcoll=coll('00  |  Studio');root=new('Body translation (ideal)',None,camcoll);dolly=new('Camera dolly',None,camcoll)
for i,key in enumerate(poses(0)):
    c=cols[key]=coll(f'{i+1:02d}  |  '+key);o=parents[key]=new('Pose / '+key,None,c);o.empty_display_type='PLAIN_AXES';o.empty_display_size=3;o.parent=root
items=json.loads((TMP/'parts.json').read_text())
for it in items:
    mesh=bpy.data.meshes.new(it['label']);mesh.from_pydata(it['verts'],[],it['faces']);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
    ob=new(it['label'],mesh,cols[it['body']]);ob.parent=parents[it['body']];ma=it['material'];mesh.materials.append(mats[ma]);ob.color=mats[ma].diffuse_color
    edge=ob.modifiers.new(name='Edge highlight',type='BEVEL');edge.width=.045 if 'teeth' in ob.name else .15;edge.segments=2;edge.harden_normals=True
    ob['explode_mm']=it['shift']
for i in range(121):
    t=.82+i*W/30
    root.location=(i*SPEED/30,0,-plane(states(t)));dolly.location=(i*SPEED/30,0,0)
    for o in [root,dolly]:o.keyframe_insert(data_path='location',frame=i+1)
    for name,(pos,th) in poses(t).items():
        o=parents[name];o.location=(pos.real,0,pos.imag);o.rotation_euler=(0,-th,0)
        if name!='static':o.keyframe_insert(data_path='location',frame=i+1);o.keyframe_insert(data_path='rotation_euler',frame=i+1)
mesh=bpy.data.meshes.new('Floor');mesh.from_pydata([(-3000,-3000,0),(3000,-3000,0),(3000,3000,0),(-3000,3000,0)],[],[(0,1,2,3)]);floor=new('Studio floor',mesh,camcoll);mesh.materials.append(mats['floor']);floor.color=mats['floor'].diffuse_color

def look(o,at):o.rotation_euler=(mathutils.Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
for i,(xyz,a,j) in enumerate([((-180,-252,575),4300000,450),((496,120,406),3800000,255),((-78,395,295),3100000,176)]):
    data=bpy.data.lights.new('Strip '+str(i),type='AREA');data.energy=a;data.shape='RECTANGLE';data.size=j;data.size_y=j*.36;ob=new(data.name,data,camcoll);ob.location=xyz;look(ob,(0,0,70));ob.parent=dolly
for name,xyz,foc,ortho in [('A / Whole walker',(504,-614,402),(10,0,90),754),('B / Cranks',(101,-742,143),(11,-42,89),430),('C / Footfall',(0,0,810),(0,0,85),895)]:
    data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=ortho;data.clip_start=.01;data.clip_end=5000;o=new(name,data,camcoll);o.location=xyz;look(o,foc);o.parent=dolly
    if name.startswith('A'):s.camera=o
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            a=area.spaces.active;a.overlay.show_overlays=False;a.shading.type='SOLID';a.shading.color_type='MATERIAL';a.shading.show_cavity=True;a.clip_end=8000;a.region_3d.view_distance=616;a.region_3d.view_location=(150,0,80);a.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion();a.region_3d.view_perspective='ORTHO'
s.frame_set(1);info=bpy.data.texts.new('ABOUT.txt');info.write('ARACHNE 02 / 60 rpm. 30 fps, 120 frames = 4 cycles. Press Space. A: whole, B: hip, C: top. Rigid poses from src/kin.py + prescribed constant speed and height compensation. Not contact dynamics or a physical test. Cinematic editorial cuts are in src/edit.py.')
path=str(OUT/'ARACHNE_02.blend');bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=path,compress=True);bpy.ops.wm.open_mainfile(filepath=path)
sc=bpy.context.scene;assert len([o for o in sc.objects if o.type=='MESH'])==len(items)+1
errs=[]
for i in range(120):
    sc.frame_set(i+1);st=states(.82+i*W/30)
    for tag,x,sgn,j,y,z in LEGS:
        ob=bpy.data.objects['Pose / '+tag+'EGH'];p=ob.matrix_world@mathutils.Vector((H0.real,sgn*y,H0.imag));q=st[j]['H']+x+i*SPEED/30-plane(st)*1j
        errs.append(abs(complex(p.x,p.z)-q))
assert max(errs)<.0002;check=dict(cad_parts=len(items),frames=120,toe_checks=len(errs),max_toe_error_mm=max(errs));print('REOPEN_OK',check);(OUT/'blender_check.json').write_text(json.dumps(check,indent=2))
