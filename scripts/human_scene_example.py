import sys; import os; sys.path.insert(0,os.path.dirname(__file__))
from human_rig import *
from holo_materials import flat
import human_rig as HR
out=sys.argv[sys.argv.index('--')+1]; KIT=sys.argv[sys.argv.index('--')+2]=='kit'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True
sc.render.resolution_x=1600; sc.render.resolution_y=1000; sc.render.filepath=out
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.02,0.012,0.05,1)
bpy.ops.mesh.primitive_plane_add(size=40); fl=bpy.context.object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=39); bpy.ops.object.mode_set(mode='OBJECT')
fl.data.materials.append(holo('floor',(0.4,0.25,1.0),0.9,0.03,0.6,(0.035,0.02,0.11)))
M=lambda n,c,f,fc,st=2.0: holo(n,c,st,f,0.8,fc)
lav=M('lav',(0.85,0.8,1),0.12,(0.2,0.17,0.36),2.6); gold=M('gold',(1,0.65,0.2),0.12,(0.36,0.18,0.04),2.6)
cs=M('cs',(0.1,0.9,0.3),1.0,(0.03,0.45,0.1)); ch=M('ch',(0.08,0.7,0.2),1.0,(0.02,0.32,0.08))
js=M('js',(0.2,0.4,1.0),1.0,(0.04,0.14,0.8)); jh=M('jh',(0.15,0.3,0.9),1.0,(0.03,0.09,0.6))
HR.set_face_mat(holo('face',(0.03,0.03,0.08),1.0,1.0,0.9,(0.01,0.01,0.03)))
# model faces -Y; heading rotates about Z. Defender faces +X? place on x axis facing each other along X
defpose={'thigh'+'R':(-35,0,8),'shin'+'R':(55,0,0),'thighL':(15,0,-6),'shinL':(25,0,0),'spine':(-18,0,0),'uarmR':(-50,0,-20),'farmR':(-60,0,0),'uarmL':(-40,0,25),'farmL':(-70,0,0),'head':(10,0,0)}
atkpose={'thighR':(-55,0,4),'shinR':(80,0,0),'thighL':(35,0,-4),'shinL':(15,0,0),'footL':(30,0,0),'spine':(-22,0,0),'uarmR':(35,0,-12),'farmR':(-80,0,0),'uarmL':(-45,0,12),'farmL':(-85,0,0),'head':(14,0,0)}
D,_=make_figure('def',lav,cs,ch,KIT,defpose,(1.0,0,0),math.radians(-90),boot_mat=flat('bootS',(0.03,0.03,0.05),1.0),sole_mat=flat('soleS',(0.9,0.9,0.95),1.2))
A,_=make_figure('att',gold,js,jh,KIT,atkpose,(-1.0,0.2,0),math.radians(90),boot_mat=flat('bootS2',(0.03,0.03,0.05),1.0),sole_mat=flat('soleS2',(0.9,0.9,0.95),1.2))
cam=bpy.data.cameras.new('c'); cam.lens=50; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(0,-6.0,1.3); co.rotation_euler=(Vector((0,0,0.95))-co.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.render.render(write_still=True)
