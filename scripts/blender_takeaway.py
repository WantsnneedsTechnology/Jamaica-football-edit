import sys, math, os, time
sys.path.insert(0,'/home/claude/skillbuild/jamaica-football-edit/scripts')
import numpy as np, bpy, bmesh
from mathutils import Vector, Quaternion
import takeaway_cinematic as T
import takeaway_goal_scene as G
W,H=1280,720
OUT='/home/claude/blend/frames'; os.makedirs(OUT,exist_ok=True)
def X(p): return Vector((-p[0],p[1],p[2]))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('SPP','10')); sc.cycles.use_denoising=False
sc.cycles.max_bounces=2; sc.cycles.transparent_max_bounces=2; sc.cycles.filter_width=1.3
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=int(os.environ.get('PCT','100'))
sc.render.image_settings.file_format='PNG'; sc.view_settings.view_transform='Standard'
sc.render.threads=2
world=bpy.data.worlds.new('w'); sc.world=world; world.use_nodes=True; bg=world.node_tree.nodes['Background']
def emat(name,col,strength=1.0,wire=None,fill=0.25,px=1.6):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    if wire is None:
        e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=strength; nt.links.new(e.outputs[0],out.inputs[0]); return m
    w=nt.nodes.new('ShaderNodeWireframe'); w.use_pixel_size=True; w.inputs[0].default_value=px
    e1=nt.nodes.new('ShaderNodeEmission'); e1.inputs[0].default_value=(*col,1); e1.inputs[1].default_value=strength
    e2=nt.nodes.new('ShaderNodeEmission'); e2.inputs[0].default_value=(col[0]*fill,col[1]*fill,col[2]*fill,1); e2.inputs[1].default_value=1.0
    mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(w.outputs[0],mx.inputs[0]); nt.links.new(e2.outputs[0],mx.inputs[1]); nt.links.new(e1.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0]); return m
from mathutils import Matrix
def bake(o):
    o.data.transform(Matrix.Diagonal((*o.scale,1.0))); o.scale=(1,1,1)
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mk_cyl(mat,verts=10,rings=2):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=1,depth=1,end_fill_type='NGON'); o=bpy.context.object
    bm=bmesh.new(); bm.from_mesh(o.data); es=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>0.5]
    bmesh.ops.subdivide_edges(bm,edges=es,cuts=rings); bm.to_mesh(o.data); bm.free(); o.data.materials.append(mat); return o
def mk_sph(mat,r=1.0,seg=12,rg=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rg,radius=r); o=bpy.context.object; o.data.materials.append(mat); return o
# ---- materials
PURPLE=(0.30,0.15,0.75)
M_pitch=emat('pitch',(0.1,0.5,0.1),1.0)   # colour set per frame
M_line=emat('line',(1,1,1),1.0)
M_grid=emat('grid',(0.35,0.3,1.0),0.8)
M_stand=emat('stand',(0.25,0.12,0.6),0.6,wire=True,fill=0.18,px=1.0)
M_att=emat('att',(0.15,1.0,0.3),1.4,wire=True,fill=0.22)
M_att_hi=emat('atthi',(0.6,1.0,0.25),2.2,wire=True,fill=0.35)
M_def=emat('def',(0.15,0.4,1.0),1.5,wire=True,fill=0.22)
M_gk=emat('gk',(1.0,0.7,0.05),1.6,wire=True,fill=0.22)
M_ball=emat('ball',(1,1,1),2.0,wire=True,fill=0.4)
M_trace=emat('trace',(1.0,0.8,0.1),6.0)
M_dim=emat('dim',(1.0,0.8,0.1),6.0)
M_net=emat('net',(0.9,0.9,1.0),1.5)
# ---- static scene
bpy.ops.mesh.primitive_plane_add(size=1); pl=bpy.context.object; pl.scale=(160,120,1); bake(pl); pl.location=(0,10,-0.01); pl.data.materials.append(M_pitch)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=80,y_subdivisions=60,size=1); g=bpy.context.object; g.scale=(160,120,1); bake(g); g.location=(0,10,0.0); g.data.materials.append(M_grid)
wm=g.modifiers.new('w','WIREFRAME'); wm.thickness=0.025
def curve(points,mat,bevel=0.07,name='c'):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=bevel; cu.bevel_resolution=1
    sp=cu.splines.new('POLY'); sp.points.add(len(points)-1)
    for p,v in zip(sp.points,points): p.co=(*X(v),1)
    o=bpy.data.objects.new(name,cu); o.data.materials.append(mat); link(o); return o
Z=0.02
for pts in ([(-34,0,Z),(34,0,Z)],[(-34,0,Z),(-34,30,Z)],[(34,0,Z),(34,30,Z)],[(-34,30,Z),(34,30,Z)],
            [(-9.16,0,Z),(-9.16,5.5,Z),(9.16,5.5,Z),(9.16,0,Z)],[(-20.16,0,Z),(-20.16,16.5,Z),(20.16,16.5,Z),(20.16,0,Z)],
            [(9.15*math.cos(a),11+9.15*math.sin(a),Z) for a in np.linspace(math.radians(37),math.radians(143),24)]): curve(pts,M_line,0.07)
# goal
for pts in ([(-3.66,0,0),(-3.66,0,2.44),(3.66,0,2.44),(3.66,0,0)],): curve(pts,M_line,0.07,'goal')
def netplane(loc,scale,rot):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=int(scale[0]/0.35),y_subdivisions=int(scale[1]/0.35),size=1); o=bpy.context.object
    o.scale=(scale[0],scale[1],1); bake(o); o.location=X(loc); o.rotation_euler=rot; o.data.materials.append(M_net); m=o.modifiers.new('w','WIREFRAME'); m.thickness=0.008
netplane((0,-2,1.1),(7.32,2.2),(math.pi/2,0,0))
netplane((0,-1,2.3),(7.32,2.0),(0,0,0))
netplane((-3.66,-1,1.15),(2.0,2.3),(0,math.pi/2,0)); netplane((3.66,-1,1.15),(2.0,2.3),(0,math.pi/2,0))
# stands behind goal
for i in range(7):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(120,3,1.2); bake(o); o.location=(0,-14-i*3.2,1.5+i*1.5); o.data.materials.append(M_stand)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=6); bm.to_mesh(o.data); bm.free()
# ---- humanoid pool
sys.path.insert(0,'/home/claude/skillbuild/jamaica-football-edit/scripts'); os.environ.setdefault('HSM_DIR','/home/claude/hsm/r')
import human_rig as HR
from holo_materials import holo
HR.set_face_mat(holo('face',(0.03,0.03,0.08),1.0,1.0,0.9,(0.01,0.01,0.03)))
def HM(n,c,fill,fc,st=2.0,px=0.9): return holo(n,c,st,fill,px,fc)
BODY_A=HM('bodyA',(1,0.7,0.25),0.12,(0.36,0.18,0.04),1.5,0.7); BODY_D=HM('bodyD',(0.85,0.8,1),0.12,(0.2,0.17,0.36),1.5,0.7)
SH_A=HM('shA',(0.2,0.4,1.0),1.0,(0.04,0.14,0.8),1.4); SO_A=HM('soA',(0.15,0.3,0.9),1.0,(0.03,0.09,0.6),1.4)
SH_D=HM('shD',(0.1,0.9,0.3),1.0,(0.03,0.45,0.1),1.4); SO_D=HM('soD',(0.08,0.7,0.2),1.0,(0.02,0.32,0.08),1.4)
SH_K=HM('shK',(1.0,0.75,0.1),1.0,(0.55,0.35,0.02),2.0); SO_K=HM('soK',(0.9,0.6,0.05),1.0,(0.4,0.25,0.02),2.0)
from holo_materials import flat
BOOT=flat('boot',(0.03,0.03,0.05),1.0); SOLE=flat('sole',(0.9,0.9,0.95),1.2)  # solid black boots, white sole and studs
class Fig: pass
def mkfig(name,bm,sh,so,pitchmode=False):
    f=Fig(); f.ao,f.objs=HR.make_figure(name,bm,sh,so,True,{},(0,0,0),0.0,boot_mat=BOOT,sole_mat=SOLE)
    ao=f.ao; bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='POSE')
    f.tgt={}; f.pole={}
    for sd in 'RL':
        for bn,key in (('shin','leg'),('farm','arm')):
            e1=bpy.data.objects.new(f'{name}_{key}{sd}',None); e2=bpy.data.objects.new(f'{name}_{key}{sd}p',None); link(e1); link(e2)
            c=ao.pose.bones[bn+sd].constraints.new('IK'); c.target=e1; c.pole_target=e2; c.pole_angle=math.radians(-90); c.chain_count=2
            f.tgt[key+sd]=e1; f.pole[key+sd]=e2
    bpy.ops.object.mode_set(mode='OBJECT'); return f
TNOW=[0.0]
def joints(pos,h,phase,pose=None,amp=1.0,kick=0.0,arms=None):
    pose=pose or {}; x,y=pos; d=np.array([math.cos(h),math.sin(h)]); sd=np.array([-d[1],d[0]])
    t_=TNOW[0]; idle=0.12*math.sin(t_*1.9+x*3.1)
    hipz=pose.get('hipz',0.95); a=pose.get('a',0.0); ld=np.array(pose.get('ld',d))
    if not pose: hipz=0.95-0.045*amp*(1-math.cos(2*phase))/2-0.012*math.sin(t_*1.4+x)
    if not pose: a=0.10+0.22*min(1.0,amp)+0.03*math.sin(t_*1.1+y)
    hip=np.array([x,y,hipz]); st=0.62
    sh=hip+np.array([ld[0]*math.sin(a)*st,ld[1]*math.sin(a)*st,math.cos(a)*st]); hd=sh+np.array([ld[0]*math.sin(a)*0.3,ld[1]*math.sin(a)*0.3,math.cos(a)*0.3])
    legs=[]
    for s_ in (1,-1):
        hj=hip+np.array([sd[0]*s_*0.11,sd[1]*s_*0.11,0])
        if pose.get('legs')=='dive':
            dirf=-ld; ft=hj+np.array([dirf[0]*0.7,dirf[1]*0.7,0]); ft[2]=max(0.05,hipz-0.35); kn=(hj+ft)/2+np.array([0,0,-0.1*s_])
        else:
            ph=phase+(0 if s_>0 else math.pi); kk=kick if s_>0 else 0
            if kk==0:
                sw=math.sin(ph); stride=0.42*amp+0.07
                lift=0.26*amp*max(0.0,math.cos(ph))+0.012
                ft=np.array([x+d[0]*sw*stride+sd[0]*s_*(0.13+0.03*amp),y+d[1]*sw*stride+sd[1]*s_*(0.13+0.03*amp),lift])
                kb=(0.10+0.28*max(0.0,math.cos(ph)))*amp+0.07
                kn=(hj+ft)/2+np.array([d[0]*kb,d[1]*kb,0.05])
            else:
                ang=kk*1.1; ft=np.array([x+d[0]*ang*0.55+sd[0]*s_*0.11,y+d[1]*ang*0.55+sd[1]*s_*0.11,0.12*(1-abs(kk))])
                kn=(hj+ft)/2+np.array([d[0]*0.1*abs(ang),d[1]*0.1*abs(ang),0.04])
        legs.append((hj,kn,ft))
    arms_=[]
    for s_ in (1,-1):
        sj=sh+np.array([sd[0]*s_*0.2,sd[1]*s_*0.2,-0.04]); mode=arms or 'run'
        if mode=='up': hn=sj+np.array([sd[0]*s_*0.15,sd[1]*s_*0.15,0.6]); el=(sj+hn)/2
        elif mode=='dive': hn=sj+np.array([ld[0]*0.55,ld[1]*0.55,0.25]); el=(sj+hn)/2
        else:
            sw=-math.sin(phase+(0 if s_>0 else math.pi))*min(1.0,amp+0.15)+0.35*idle*s_
            el=sj+np.array([d[0]*sw*0.16+sd[0]*s_*0.07,d[1]*sw*0.16+sd[1]*s_*0.07,-0.27])
            hn=sj+np.array([d[0]*(sw*0.34+0.10)+sd[0]*s_*0.06,d[1]*(sw*0.34+0.10)+sd[1]*s_*0.06,-0.30+0.10*max(0.0,sw)])
        arms_.append((sj,el,hn))
    return hip,sh,hd,legs,arms_
def mot(fn,tau):
    sp=np.linalg.norm(np.array(fn(tau+0.05))-np.array(fn(max(0,tau-0.05))))/0.1
    amp=max(0.12,min(1.0,sp/5.5)); ph=T.runph(fn,tau)+1.3*TNOW[0]*(1-amp)
    return ph,amp
def place(f,jt,hd_,ph=0.0,amp=0.5,look=None,seed=0.0):
    hip,sh,hd,legs,arms=jt; ao=f.ao
    phi=math.atan2(-math.cos(hd_),-math.sin(hd_))
    ao.rotation_euler=(0,0,phi); H=X(hip); ao.location=(H[0],H[1],H[2]-0.93)
    v=(X(sh)-H).normalized(); c,s_=math.cos(-phi),math.sin(-phi)
    lx=v[0]*c-v[1]*s_; ly=v[0]*s_+v[1]*c; lz=v[2]
    al=math.atan2(-ly,lz); be=math.atan2(lx,lz)
    tw=0.20*min(1.0,amp)*math.sin(ph)+0.05*math.sin(TNOW[0]*1.3+seed)
    pb=ao.pose.bones['spine']; pb.rotation_mode='XYZ'; pb.rotation_euler=(-al,be+0.05*math.sin(ph)*amp,tw)
    pp=ao.pose.bones['pelvis']; pp.rotation_mode='XYZ'; pp.rotation_euler=(0,0.06*math.sin(ph)*amp,-0.55*tw)
    # head: look at a point (ball), clamped, plus small nod
    yaw=0.0; pit=0.0
    if look is not None:
        hw=ao.matrix_world.inverted()@X(look); hl=ao.matrix_world.inverted()@X(hd)
        vv=hw-hl; fwd=-vv.y
        yaw=max(-0.9,min(0.9,math.atan2(vv.x,max(fwd,0.05)))); pit=max(-0.35,min(0.4,math.atan2(-vv.z,max(fwd,0.3))))
        yaw-=tw
    pit+=0.05*math.sin(TNOW[0]*2.1+seed)-0.05*min(1.0,amp)
    for bn,k in (('neck',0.35),('head',0.65)):
        b=ao.pose.bones[bn]; b.rotation_mode='XYZ'; b.rotation_euler=(pit*k,0,yaw*k)
    R=Vector((math.cos(phi),math.sin(phi),0))
    for (hj,kn,ft) in legs:
        sd='R' if (X(hj)-H).dot(R)>0 else 'L'
        f.tgt['leg'+sd].location=X(ft)+Vector((0,0,0.09)); f.pole['leg'+sd].location=X(kn)
    for (sj,el,hn) in arms:
        sd='R' if (X(sj)-X(sh)).dot(R)>0 else 'L'
        f.tgt['arm'+sd].location=X(hn); f.pole['arm'+sd].location=X(el)
shooter=mkfig('shooter',BODY_A,SH_A,SO_A); attacker=mkfig('attacker',BODY_A,SH_A,SO_A); defs=[mkfig(f'def{i}',BODY_D,SH_D,SO_D) for i in range(4)]; keeper=mkfig('keeper',BODY_D,SH_K,SO_K)
ball=mk_sph(M_ball,0.12,14,10)
cam_d=bpy.data.cameras.new('cam'); cam_d.sensor_width=36; cam_d.sensor_fit='HORIZONTAL'; cam=bpy.data.objects.new('cam',cam_d); link(cam); sc.camera=cam
trace=[None]; dim=[None]; tgt=bpy.data.objects.new('tgt',None)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3,segments=12,ring_count=8); tg=bpy.context.object; tg.data.materials.append(emat('tg',(1,0.2,0.2),4.0)); tg.hide_render=True
def mixc(a,b,m): return tuple(a[i]*(1-m)+b[i]*m for i in range(3))
def setframe(t):
    TNOW[0]=t; tau=T.tau_of(t); m=T.mval(t); cm=T.camk(t)
    M_pitch.node_tree.nodes['Emission'].inputs[0].default_value=(*mixc((0.03,0.35,0.03),(0.02,0.03,0.20),m),1)
    M_grid.node_tree.nodes['Emission'].inputs[1].default_value=0.2+1.2*m
    bg.inputs[0].default_value=(*mixc((0.25,0.45,0.8),(0.01,0.0,0.06),m),1)
    C=cm.C; cam.location=X(C); d=X(cm.fw*10+C)-X(C); cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=d.to_track_quat('-Z','Y'); cam_d.lens=cm.F*36/W
    S=T.S_pos(tau); hs=-1.46 if tau>=1.2 else (T.head(T.S_pos,tau) or -1.46); ph,amp0=mot(T.S_pos,tau)
    kick=0.0
    if tau<1.4: kick=0.0
    elif tau<1.65: kick=-1+2*G.sm((tau-1.4)/0.25)
    elif tau<2.0: kick=1-2*G.sm((tau-1.65)/0.35)
    if 1.2<=tau<1.4: kick=-G.sm((tau-1.2)/0.2)
    ph,amp=mot(T.S_pos,tau)
    if tau>=1.2: amp=min(amp,0.3)
    place(shooter,joints(S,hs,ph,None,amp,kick,None),hs,ph,amp,T.ball(tau),0.3)
    A=T.A_pos(tau); ha=T.head(T.A_pos,tau) or -2.2; pa,aa=mot(T.A_pos,tau); place(attacker,joints(A,ha,pa,None,aa,0,None),ha,pa,aa,T.ball(tau),1.1)
    for pl,keys in zip(defs,T.DEF):
        f=(lambda q,keys=keys: G.K(q,keys)); p=f(tau); h=T.head(f,tau); hh=h if h is not None else 1.0; pq,qa=mot(f,tau); place(pl,joints(p,hh,pq,None,qa,0,None),hh,pq,qa,T.ball(tau),float(len(str(p))))
    kh,kz,ka=T.keeper(tau); kp={'hipz':kz,'a':ka,'ld':(-1,0),'legs':'dive'} if ka>0.1 else None
    place(keeper,joints(kh,math.pi/2,0,kp,0.0,0,'dive' if ka>0.1 else None),math.pi/2,0.0,0.2,T.ball(tau),2.2)
    b=T.ball(tau); ball.location=X(b); bpy.context.view_layer.update()
    if trace[0] is not None: bpy.data.objects.remove(trace[0],do_unlink=True); trace[0]=None
    if tau>=1.62 and t<8.4:
        pts=[tuple(T.ball(q)) for q in np.linspace(1.62,min(tau,3.0),20)]; trace[0]=curve(pts,M_trace,0.09,'trace')
    if dim[0] is not None: bpy.data.objects.remove(dim[0],do_unlink=True); dim[0]=None
    labels=[]
    if 2.5<t<5.0:
        u=G.sm((t-2.5)/0.6); a=np.array([S[0],S[1],0.45]); e=np.array([-3.0,0.2,1.9]); q=a*(1-u)+e*u
        dim[0]=curve([tuple(a),tuple(q)],M_dim,0.05,'dim')
        if u>0.7: mid=(a+e)/2; pm=cm.P(mid[0],mid[1],0.4); labels.append((pm[0],pm[1],'~16 m',44,(0,215,255)))
    tg.hide_render=not(3.7<t<7.6); tg.location=X(T.TARGET)
    if 3.7<t<7.6:
        c=cm.P(*T.TARGET); labels.append((c[0],c[1]-max(34,0.6*c[2]),'TOP LEFT',30,(80,90,255)))
    return tau,m,labels
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]
    for s_ in a:
        t=float(s_); t0=time.time(); tau,m,labels=setframe(t); sc.render.filepath=f'{OUT}/f_{int(round(t*30)):04d}.png'; bpy.ops.render.render(write_still=True); print(t,round(time.time()-t0,1),flush=True)
