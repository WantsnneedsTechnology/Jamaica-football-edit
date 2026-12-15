import bpy,bmesh,sys,math; import os; sys.path.insert(0,os.path.dirname(__file__))
from human_load import *; from holo_materials import holo
from mathutils import Vector, Euler, Matrix
flat_dark=None
def set_face_mat(m):
    global flat_dark; flat_dark=m
def make_figure(name,body_mat,shirt_mat,short_mat,kit=True,pose=None,loc=(0,0,0),heading=0.0,boot_mat=None,face=True,sole_mat=None):
    h=load('add_human.py',name+'_body'); s=load('add_human_t_shirt.py',name+'_shirt'); s.location.z+=0.949356
    p=load('add_human_pants.py',name+'_shorts'); p.location.z+=1.03598; p.location.y+=0.01044
    for v in p.data.vertices:
        if v.co.z>-0.06: v.co.z+=0.09
    # crop pants to shorts
    bm=bmesh.new(); bm.from_mesh(p.data)
    kill=[v for v in bm.verts if v.co.z< -0.36]; bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(p.data); bm.free()
    for v in s.data.vertices:
        if v.co.z<0.12: v.co.z-=0.17
    for pg in h.data.polygons:
        pg.material_index=1 if (boot_mat is not None and max(h.data.vertices[i].co.z for i in pg.vertices)<0.17) else 0
    if kit:
        bmh=bmesh.new(); bmh.from_mesh(h.data)
        def covered(f):
            c=f.calc_center_median(); x,z=c.x,c.z
            return (x<0.215 and 0.90<z<1.49) or (0.20<=x<0.40 and 1.28<z<1.49) or (0.66<z<0.95)
        bmesh.ops.delete(bmh,geom=[f for f in bmh.faces if covered(f)],context='FACES')
        bmesh.ops.delete(bmh,geom=[v for v in bmh.verts if not v.link_faces],context='VERTS'); bmh.to_mesh(h.data); bmh.free()
    boots=None
    if boot_mat is not None:
        bm2=bmesh.new(); bm2.from_mesh(h.data)
        keep=[f for f in bm2.faces if max(v.co.z for v in f.verts)<0.17]
        drop=[f for f in bm2.faces if f not in keep]; bmesh.ops.delete(bm2,geom=drop,context='FACES')
        bmesh.ops.delete(bm2,geom=[v for v in bm2.verts if not v.link_faces],context='VERTS')
        for v in bm2.verts:
            v.co.x=0.105+(v.co.x-0.105)*1.22; v.co.y=-0.02+(v.co.y+0.02)*1.12
            v.co.z=v.co.z*1.0-0.004 if v.co.z>0.01 else 0.0
        mb=bpy.data.meshes.new(name+'_boots'); bm2.to_mesh(mb); bm2.free()
        for pg in mb.polygons:
            pg.material_index=1 if max(mb.vertices[i].co.z for i in pg.vertices)<0.012 else 0
        boots=bpy.data.objects.new(name+'_boots',mb); bpy.context.scene.collection.objects.link(boots)
    objs=([boots] if boots else [])+[h]+([s,p] if kit else [])
    for o in (s,p):
        for v in o.data.vertices: pass
    # materials/modifiers (mirror + subsurf applied after skin via armature order: armature first)
    for o in (s,p):
        for v in o.data.vertices: v.co.x*=1.10; v.co.y=(v.co.y-0.0)*1.18
    # armature
    arm=bpy.data.armatures.new(name+'_arm'); ao=bpy.data.objects.new(name+'_rig',arm); bpy.context.scene.collection.objects.link(ao)
    bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n,a,b,par=None):
        e=arm.edit_bones.new(n); e.head=a; e.tail=b
        if par: e.parent=arm.edit_bones[par]; 
        return e
    V3=Vector
    bone('pelvis',V3((0,0,0.92)),V3((0,0,1.05)))
    bone('spine',V3((0,0,1.05)),V3((0,0,1.36)),'pelvis')
    bone('neck',V3((0,0,1.5)),V3((0,0,1.62)),'spine')
    bone('head',V3((0,0,1.62)),V3((0,0,1.82)),'neck')
    for sd,sg in (('R',1),('L',-1)):
        bone('uarm'+sd,V3((sg*0.19,0,1.44)),V3((sg*0.30,0,1.15)),'spine')
        bone('farm'+sd,V3((sg*0.30,0,1.15)),V3((sg*0.36,0,0.93)),'uarm'+sd)
        bone('hand'+sd,V3((sg*0.36,0,0.93)),V3((sg*0.375,0,0.80)),'farm'+sd)
        bone('thigh'+sd,V3((sg*0.09,0,0.93)),V3((sg*0.10,0,0.50)),'pelvis')
        bone('shin'+sd,V3((sg*0.10,0,0.50)),V3((sg*0.10,0,0.09)),'thigh'+sd)
        bone('foot'+sd,V3((sg*0.10,0,0.09)),V3((sg*0.10,-0.18,0.03)),'shin'+sd)
    bpy.ops.object.mode_set(mode='OBJECT')
    # mirror+apply on meshes so left side exists, then weights
    mats_for={id(h):body_mat}
    if boots: mats_for[id(boots)]=boot_mat
    mats_for[id(s)]=shirt_mat; mats_for[id(p)]=short_mat
    for o in objs:
        m=mats_for[id(o)]
        bpy.context.view_layer.objects.active=o
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True)
        mm=o.modifiers.new('m','MIRROR'); mm.use_clip=True; mm.use_mirror_merge=True
        bpy.ops.object.modifier_apply(modifier='m')
        if o.name.endswith('_shirt') or o.name.endswith('_boots'):
            o.modifiers.new('sol','SOLIDIFY').thickness=(0.012 if o.name.endswith('_shirt') else 0.008)
            bpy.ops.object.modifier_apply(modifier='sol')
        o.data.materials.append(m)
        if o is h and boot_mat is not None: o.data.materials.append(boot_mat)
        if boots is not None and o is boots: o.data.materials.append(sole_mat or boot_mat)
        for f in o.data.polygons: f.use_smooth=True
    for o in objs:
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active=ao
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
        ss=o.modifiers.new('ss','SUBSURF'); ss.levels=1; ss.render_levels=1
    if boot_mat is not None:
        import bmesh as _bm
        for sd,sg in (('R',1),('L',-1)):
            bm_=_bm.new()
            for (dx,dy) in ((-0.035,-0.15),(0.035,-0.15),(-0.03,-0.07),(0.03,-0.07),(-0.025,0.03),(0.025,0.03)):
                _bm.ops.create_cone(bm_,cap_ends=True,segments=8,radius1=0.011,radius2=0.007,depth=0.024,matrix=Matrix.Translation((sg*0.105+dx,dy,-0.004)))
            ms=bpy.data.meshes.new(name+'_studs'+sd); bm_.to_mesh(ms); bm_.free()
            so=bpy.data.objects.new(name+'_studs'+sd,ms); bpy.context.scene.collection.objects.link(so)
            so.data.materials.append(sole_mat or boot_mat)
            vg=so.vertex_groups.new(name='foot'+sd); vg.add(list(range(len(ms.vertices))),1.0,'REPLACE')
            so.parent=ao; am_=so.modifiers.new('arm','ARMATURE'); am_.object=ao
    if face:
        facemat=flat_dark
        parts=[]
        for sx in (-1,1):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0115,segments=10,ring_count=6,location=(sx*0.034,-0.111,1.738)); e=bpy.context.object; e.scale=(1,0.6,1.1); parts.append(e)
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-0.126,1.668)); mo=bpy.context.object; mo.scale=(0.05,0.008,0.006); parts.append(mo)
        for sx in (-1,1):
            bpy.ops.mesh.primitive_cube_add(size=1,location=(sx*0.036,-0.112,1.762)); br=bpy.context.object; br.scale=(0.034,0.008,0.006); br.rotation_euler=(0,sx*0.12,0); parts.append(br)
        for q in parts:
            q.data.materials.append(facemat); vg=q.vertex_groups.new(name='head'); vg.add(list(range(len(q.data.vertices))),1.0,'REPLACE')
            q.parent=ao; mm_=q.modifiers.new('arm','ARMATURE'); mm_.object=ao
    # pose
    bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='POSE')
    for n,(rx,ry,rz) in (pose or {}).items():
        pb=ao.pose.bones[n]; pb.rotation_mode='XYZ'; pb.rotation_euler=Euler((math.radians(rx),math.radians(ry),math.radians(rz)))
    bpy.ops.object.mode_set(mode='OBJECT')
    ao.rotation_euler=(0,0,heading); ao.location=loc
    bpy.context.view_layer.update()
    # ground fix: lowest vertex of body
    dg=bpy.context.evaluated_depsgraph_get(); ev=h.evaluated_get(dg); me=ev.to_mesh()
    zmin=min((ev.matrix_world@v.co).z for v in me.vertices); ev.to_mesh_clear()
    ao.location.z-=zmin
    return ao,objs
