import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
def V(*a): return np.array(a,float)
def nrm(v): return v/np.linalg.norm(v)
def bake(o): o.data.transform(Matrix.Diagonal((*o.scale,1.0))); o.scale=(1,1,1)
# ---------- materials
def holo(name,col,strength=2.0,fill=0.12,px=0.9,fillcol=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); w=nt.nodes.new('ShaderNodeWireframe'); w.use_pixel_size=True; w.inputs[0].default_value=px
    e1=nt.nodes.new('ShaderNodeEmission'); e1.inputs[0].default_value=(*col,1); e1.inputs[1].default_value=strength
    fc=fillcol or tuple(c*fill for c in col)
    e2=nt.nodes.new('ShaderNodeEmission'); e2.inputs[0].default_value=(*fc,1); e2.inputs[1].default_value=1.0
    mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(w.outputs[0],mx.inputs[0]); nt.links.new(e2.outputs[0],mx.inputs[1]); nt.links.new(e1.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0]); return m
def flat(name,col,strength=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=strength; nt.links.new(e.outputs[0],out.inputs[0]); return m
# ---------- skeleton FK (body frame: f forward, r right, z up)
def dirv(f,r,a,b): return nrm(f*math.sin(a)*math.cos(b)+r*math.sin(b)+V(0,0,-1)*math.cos(a)*math.cos(b))
def pose_joints(P,h,p):
    f=V(math.cos(h),math.sin(h),0); r=V(f[1],-f[0],0); z=V(0,0,1)
    lean=p.get('lean',0.1); tw=p.get('twist',0.0)
    s=nrm(f*math.sin(lean)+z*math.cos(lean)); J={}
    J['pelvis']=P.copy(); J['spine']=P+s*0.27; J['chest']=P+s*0.45; J['neck']=P+s*0.58
    hl=nrm(f*math.sin(lean*0.5+p.get('headpitch',0))+z*math.cos(lean*0.5)); J['head_base']=J['neck']+hl*0.06; J['head']=J['neck']+hl*0.15; J['head_top']=J['neck']+hl*0.215
    rt=r*math.cos(tw)+f*math.sin(tw)
    for sd,sg in (('R',1),('L',-1)):
        J['sh'+sd]=J['neck']+rt*0.21*sg-z*0.04+s*(-0.03)
        a,b=p['arm'+sd][:2]; e=p['arm'+sd][2]
        J['el'+sd]=J['sh'+sd]+dirv(f,r,a,b)*0.29
        d2=dirv(f,r,a+e,b*0.6); J['wr'+sd]=J['el'+sd]+d2*0.26
        J['palm'+sd]=J['wr'+sd]+d2*0.07; J['fing'+sd]=J['palm'+sd]+d2*0.09
        J['thumb'+sd]=J['wr'+sd]+nrm(d2*0.5+rt*sg*-0.0+f*0.6)*0.07+z*0.0
        J['f1'+sd]=J['palm'+sd]+d2*0.08+r*0.012*sg; J['f2'+sd]=J['palm'+sd]+d2*0.085-r*0.012*sg
        J['hip'+sd]=P+r*0.095*sg-z*0.05
        a,b=p['leg'+sd][:2]; k=p['leg'+sd][2]
        J['kn'+sd]=J['hip'+sd]+dirv(f,r,a,b)*0.44
        d3=dirv(f,r,a-k,b*0.5); J['an'+sd]=J['kn'+sd]+d3*0.42
        fp=p['foot'+sd] if 'foot'+sd in p else 0.0
        ff=nrm(f*math.cos(fp)+z*math.sin(-fp)); 
        J['toe'+sd]=J['an'+sd]+ff*0.2-z*0.06; J['ball'+sd]=J['an'+sd]+ff*0.11-z*0.07; J['heel'+sd]=J['an'+sd]-ff*0.05-z*0.07
        J['shin'+sd]=J['an'+sd]-d3*0.09
    return J
# ---------- skin mesh builder
def skin_obj(name,verts,edges,radii,root,mat,subd=2,smooth=0.6,loc=None):
    me=bpy.data.meshes.new(name); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    bm=bmesh.new(); idx={}; lay=bm.verts.layers.skin.verify()
    for k,p in verts.items(): idx[k]=bm.verts.new(tuple(p))
    bm.verts.ensure_lookup_table()
    for a,b in edges:
        try: bm.edges.new((idx[a],idx[b]))
        except ValueError: pass
    for k,v in idx.items():
        rr=radii.get(k,(0.04,0.04)); v[lay].radius=rr; 
        if k==root: v[lay].use_root=True
    bm.to_mesh(me); bm.free()
    m=o.modifiers.new('skin','SKIN'); m.branch_smoothing=smooth; m.use_smooth_shade=True
    s=o.modifiers.new('sub','SUBSURF'); s.levels=subd; s.render_levels=subd
    o.data.materials.append(mat); return o
BONES=[('pelvis','spine'),('spine','chest'),('chest','neck'),('neck','head_base'),('head_base','head'),('head','head_top')]
def limb_edges(sd): return [('chest','sh'+sd),('sh'+sd,'el'+sd),('el'+sd,'wr'+sd),('wr'+sd,'palm'+sd),('palm'+sd,'fing'+sd),('wr'+sd,'thumb'+sd),('palm'+sd,'f1'+sd),('palm'+sd,'f2'+sd),
    ('pelvis','hip'+sd),('hip'+sd,'kn'+sd),('kn'+sd,'an'+sd)]
RB={'pelvis':(0.165,0.105),'spine':(0.155,0.10),'chest':(0.18,0.115),'neck':(0.05,0.05),'head_base':(0.05,0.052),'head':(0.098,0.108),'head_top':(0.078,0.085)}
def rad_body(sd):
    return {'sh'+sd:(0.066,0.066),'el'+sd:(0.040,0.040),'wr'+sd:(0.027,0.022),'palm'+sd:(0.048,0.02),'fing'+sd:(0.04,0.014),'thumb'+sd:(0.012,0.010),'f1'+sd:(0.011,0.009),'f2'+sd:(0.010,0.008),
            'hip'+sd:(0.088,0.088),'kn'+sd:(0.058,0.058),'an'+sd:(0.040,0.040)}
class Human:
    def __init__(s,name,body_mat,kit=None,boot_mat=None,shirt_mat=None,short_mat=None,subd=2):
        s.name=name; s.subd=subd; s.objs=[]; s.mats=(body_mat,boot_mat,shirt_mat,short_mat); s.kit=kit
    def build(s,P,h,p):
        J=pose_joints(np.array(P,float),h,p)
        # ground fix
        lowz=min(J[k][2] for k in J if k.startswith(('toe','heel','ball')))-0.0
        off=V(0,0,-lowz-0.005); J={k:v+off for k,v in J.items()}
        s.J=J; body_mat,boot_mat,shirt_mat,short_mat=s.mats
        verts={k:J[k] for k in ['pelvis','spine','chest','neck','head_base']}
        edges=[('pelvis','spine'),('spine','chest'),('chest','neck'),('neck','head_base')]; rad=dict(RB)
        for sd in 'RL':
            for k in ['sh','el','wr','palm','fing','thumb','f1','f2','hip','kn','an']: verts[k+sd]=J[k+sd]
            edges+=limb_edges(sd); rad.update(rad_body(sd))
        s.objs.append(skin_obj(s.name+'_body',verts,edges,rad,'pelvis',body_mat,s.subd))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1.0,location=tuple(J['head']+V(0,0,0.02)))
        hd=bpy.context.object; hd.name=s.name+'_head'; hd.scale=(0.098,0.098,0.112); hd.rotation_euler=(0,0,h); 
        bpy.ops.object.shade_smooth(); hd.data.materials.append(body_mat); s.objs.append(hd)
        for sd in 'RL':
            bv={k:J[k+sd] for k in ['shin','an','ball','toe']}; bv={ 'shin':J['shin'+sd],'an':J['an'+sd],'ball':J['ball'+sd],'toe':J['toe'+sd],'heel':J['heel'+sd]}
            be=[('shin','an'),('an','ball'),('ball','toe'),('an','heel')]
            br={'shin':(0.048,0.048),'an':(0.056,0.062),'ball':(0.046,0.05),'toe':(0.034,0.034),'heel':(0.04,0.045)}
            s.objs.append(skin_obj(s.name+'_boot'+sd,bv,be,br,'an',boot_mat,s.subd))
        if shirt_mat:
            P0=J['pelvis']; sv={'hem':J['pelvis']+V(0,0,-0.15),'spine':J['spine'],'chest':J['chest'],'collar':J['neck']}
            se=[('hem','spine'),('spine','chest'),('chest','collar')]; sr={'hem':(0.215,0.15),'spine':(0.21,0.145),'chest':(0.23,0.155),'collar':(0.095,0.095)}
            for sd in 'RL':
                mid=J['sh'+sd]*0.45+J['el'+sd]*0.55
                sv['sh'+sd]=J['sh'+sd]; sv['sl'+sd]=mid; se+=[('chest','sh'+sd),('sh'+sd,'sl'+sd)]; sr['sh'+sd]=(0.105,0.105); sr['sl'+sd]=(0.07,0.07)
            s.objs.append(skin_obj(s.name+'_shirt',sv,se,sr,'hem',shirt_mat,3))
            tv={}; te=[('hR','hL')]; tr={}
            for sd in 'RL':
                mid=J['hip'+sd]*0.5+J['kn'+sd]*0.5; hz=J['pelvis']+V(0,0,-0.02)
                tv['h'+sd]=J['hip'+sd]; tv['m'+sd]=J['hip'+sd]*0.38+J['kn'+sd]*0.62; te+=[('h'+sd,'m'+sd)]; tr['h'+sd]=(0.13,0.13); tr['m'+sd]=(0.095,0.095)
            s.objs.append(skin_obj(s.name+'_shorts',tv,te,tr,'hR',short_mat,3,smooth=1.0))
