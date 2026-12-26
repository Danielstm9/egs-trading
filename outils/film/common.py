import bpy,os,time,sys,math
from mathutils import Vector
WD=os.path.join(os.path.dirname(bpy.__file__));import glob
def setup(w=960,h=540,spp=64,exp=0,look='AgX - Medium High Contrast'):
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.max_bounces=7;c.diffuse_bounces=3;c.glossy_bounces=4;c.transmission_bounces=6;c.sample_clamp_indirect=4;c.caustics_reflective=False;c.caustics_refractive=False
    s.render.resolution_x=w;s.render.resolution_y=h;s.view_settings.view_transform='AgX'
    try:s.view_settings.look=look
    except Exception as e:print(e)
    s.view_settings.exposure=exp;s.render.use_persistent_data=True;return s
def world(name,strength=1,rot=0,tint=None):
    p=os.path.abspath(f'hdr/{name}.exr')
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;b=next(x for x in n if x.type=='BACKGROUND')
    e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(p);c=n.new('ShaderNodeTexCoord');m=n.new('ShaderNodeMapping');m.inputs['Rotation'].default_value=(0,0,rot);l.new(c.outputs['Generated'],m.inputs[0]);l.new(m.outputs[0],e.inputs[0])
    if tint:
        x=n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;x.inputs['B'].default_value=(*tint,1);l.new(e.outputs[0],x.inputs['A']);l.new(x.outputs['Result'],b.inputs[0])
    else:l.new(e.outputs[0],b.inputs[0])
    b.inputs[1].default_value=strength;return w
def camera(loc,tgt,lens=50,f=None,focus=None):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=6000
    if f:c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=(Vector(focus or tgt)-Vector(loc)).length
    bpy.context.scene.camera=o;return o
def area(loc,tgt,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.color=col;l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def render(path):
    k=float(os.environ.get('K',1));d=bpy.context.scene.camera.data;d.sensor_fit='HORIZONTAL'
    if k!=1:d.lens*=k;d.shift_x=float(os.environ['SX'])*k;d.shift_y=float(os.environ['SY'])*k;d.dof.aperture_fstop*=k
    bpy.context.scene.render.filepath=os.path.abspath(path);t=time.time();bpy.ops.render.render(write_still=True);print('RENDER',path,round(time.time()-t,1),flush=True)

def sky(elev,rot,strength=.1,intensity=1,dust=1.5,cam=None):
    """Lumière : ciel physique ; pour la caméra, dégradé avec nuages fins."""
    w=bpy.data.worlds.new('sky');bpy.context.scene.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;b=next(x for x in n if x.type=='BACKGROUND');out=next(x for x in n if x.type=='OUTPUT_WORLD')
    e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(os.path.abspath('hdr/%s.exr'%intensity));c=n.new('ShaderNodeTexCoord');m=n.new('ShaderNodeMapping');m.inputs['Rotation'].default_value=(0,0,rot);l.new(c.outputs['Generated'],m.inputs[0]);l.new(m.outputs[0],e.inputs[0]);l.new(e.outputs[0],b.inputs[0]);b.inputs[1].default_value=strength
    sx=n.new('ShaderNodeSeparateXYZ');l.new(c.outputs['Generated'],sx.inputs[0]);rp=n.new('ShaderNodeValToRGB');l.new(sx.outputs[2],rp.inputs[0]);E=rp.color_ramp.elements
    while len(E)<len(cam):E.new(.5)
    for q,(p,k) in zip(E,cam):q.position=p;q.color=(*k,1)
    mm=n.new('ShaderNodeMapping');mm.inputs['Scale'].default_value=(1.2,1.2,7);l.new(c.outputs['Generated'],mm.inputs[0]);ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.7;ns.inputs['Detail'].default_value=9;ns.inputs['Roughness'].default_value=.55;ns.inputs['Distortion'].default_value=.6;l.new(mm.outputs[0],ns.inputs['Vector'])
    mr=n.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.46;mr.inputs['From Max'].default_value=.72;mr.inputs['To Max'].default_value=.75;l.new(ns.outputs[0],mr.inputs['Value'])
    mx=n.new('ShaderNodeMix');mx.data_type='RGBA';l.new(mr.outputs[0],mx.inputs['Factor']);l.new(rp.outputs[0],mx.inputs['A']);mx.inputs['B'].default_value=(*[min(1,v*1.0) for v in elev],1)
    b2=n.new('ShaderNodeBackground');l.new(mx.outputs['Result'],b2.inputs[0]);b2.inputs[1].default_value=dust;lp=n.new('ShaderNodeLightPath');ms=n.new('ShaderNodeMixShader');mxr=n.new('ShaderNodeMath');mxr.operation='MAXIMUM';l.new(lp.outputs['Is Camera Ray'],mxr.inputs[0]);l.new(lp.outputs['Is Glossy Ray'],mxr.inputs[1]);l.new(mxr.outputs[0],ms.inputs[0]);l.new(b.outputs[0],ms.inputs[1]);l.new(b2.outputs[0],ms.inputs[2]);l.new(ms.outputs[0],out.inputs[0])
def text(b,ch,mat,cap,depth,bevel=.01):
    c=bpy.data.curves.new(ch,'FONT');c.font=bpy.data.fonts.load(os.path.abspath('tex/o600.ttf'),check_existing=True);c.body=ch;c.size=1;c.align_x='LEFT';o=bpy.data.objects.new(ch,c);b.link(o,mat);bpy.context.view_layer.update();h=.70;c.size=cap/h;c.extrude=depth/2;c.bevel_depth=bevel;c.bevel_resolution=3;c.resolution_u=24;bpy.context.view_layer.update();return o,o.dimensions.x
