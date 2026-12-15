import bpy, sys, re, math
from mathutils import Vector
import os; R=os.environ.get('HSM_DIR','/home/claude/hsm/r')+'/'
def load(fn, name):
    src=open(R+fn).read()
    ns={'Vector':Vector}
    code=src[src.index('verts = ['):src.index('mesh = bpy.data.meshes.new')]
    exec(code,ns)
    me=bpy.data.meshes.new(name); me.from_pydata(ns['verts'],[],ns['faces']); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
