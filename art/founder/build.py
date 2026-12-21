"""Blender 4.5 authoring and glTF export. Run from the repository root."""
from pathlib import Path
import json
import argparse
import sys
import os
import math
import numpy as np
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
CACHE=ROOT/'Niepotrzebne/founder'
parser=argparse.ArgumentParser()
parser.add_argument('variant',choices=['A','B'])
parser.add_argument('--export',action='store_true')
parser.add_argument('--save',action='store_true')
parser.add_argument('--view',default='front')
parser.add_argument('--pose',default='rest')
parser.add_argument('--size',type=int,default=760)
parser.add_argument('--samples',type=int,default=4)
parser.add_argument('--no-render',action='store_true')
parser.add_argument('--out')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
route=args.variant
with np.load(CACHE/f'head{route}.npz',allow_pickle=False) as src:
    data={"nodes":json.loads(str(src["meta"]))}
    for name,val in data['nodes'].items():
        for k in ('pivot','points','faces','uv','color'):
            val[k]=src.get(name+'_'+k)
        val['keys']={k:src[name+'_key_'+k] for k in val['keys']}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
objects={}
mats={}
tint=[]
origin=np.array([0.,1746.,85.])


def xyz(p):
    p=np.asarray(p,dtype=float)*.001
    return p[...,[0,2,1]]*np.array([1.,-1.,1.])


def parent(name,point=(0,0,0),group=None):
    e=bpy.data.objects.new(name,None)
    sc.collection.objects.link(e)
    e.location=xyz(point)
    e.empty_display_type='PLAIN_AXES'
    e.empty_display_size=.02
    if group: e.parent=objects[group]
    objects[name]=e
    return e


def shader(name,color=(1,1,1),rough=.5,albedo=None,normal=None,coating=0.,coatrough=.09,
           alpha=None,sss=0.,sides=False,vertex=False,ior=1.45,normal_strength=1.):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.use_backface_culling=not sides
    nt=m.node_tree
    b=nt.nodes.get("Principled BSDF")
    def put(prop,val):b.inputs[prop].default_value=val
    put('Base Color',(*color,1.))
    put('Roughness',.5 if isinstance(rough,str) else rough)
    put('Coat Weight',coating)
    if coating: put('Coat Roughness',coatrough)
    put('IOR',ior)
    if alpha:
        put('Alpha',alpha)
        m.surface_render_method='BLENDED'
    def texture(path,raw=False):
        a=nt.nodes.new("ShaderNodeTexImage")
        a.image=bpy.data.images.load(str(CACHE/path),check_existing=True)
        a.location=(-820,70-len(nt.nodes)*110)
        if raw: a.image.colorspace_settings.name='Non-Color'
        return a
    if albedo:
        a=texture(albedo)
        nt.links.new(a.outputs['Color'],b.inputs['Base Color'])
    if normal:
        n=texture(normal,True)
        c=nt.nodes.new('ShaderNodeNormalMap')
        c.inputs['Strength'].default_value=normal_strength
        c.location=(-445,-550)
        nt.links.new(n.outputs['Color'],c.inputs['Color'])
        nt.links.new(c.outputs['Normal'],b.inputs['Normal'])
    if isinstance(rough,str):
        n=texture(rough,True)
        sep=nt.nodes.new('ShaderNodeSeparateColor')
        sep.location=(-445,-310)
        nt.links.new(n.outputs['Color'],sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'],b.inputs['Roughness'])
    if sss:
        put('Subsurface Weight',sss)
        put('Subsurface Scale',.00145)
        put('Subsurface Radius',(1.0,.38,.21))
    if vertex: tint.append((m,b,albedo,alpha))
    mats[name]=m
    return m


def material_library():
    shader('Skin',rough='sebum'+route+'.png',albedo='Complexion'+route+'.png',
           normal='pores'+route+'.png',vertex=True,sss=.28 if route=='B' else .095,ior=1.405,
           normal_strength=.63 if route=='B' else 1.)
    shader('Sclera',rough=.17,albedo='Sclera.png',vertex=True,coating=.39,coatrough=.096,ior=1.376)
    shader('Iris',rough=.58,albedo='Iris'+route+'.png',vertex=True,ior=1.11)
    shader('Pupil',(.001,.0006,.00048),rough=.64,ior=1.03)
    for name,color,gain in [('Softbox',(.79,.92,1.),3.35),('Strip',(.22,.31,.37),.29),
                            ('Reflection',(.14,.20,.24),.13)]:
        ref=shader(name,color,rough=.13,sides=True)
        b=ref.node_tree.nodes.get('Principled BSDF')
        b.inputs['Emission Color'].default_value=(*color,1.)
        b.inputs['Emission Strength'].default_value=gain
    shader('Cornea',(.19,.28,.32),rough=.054,coating=1.,coatrough=.04,alpha=.061,ior=1.375)
    shader('Mucosa',(.294,.081,.065),rough=.22,coating=.84,coatrough=.11)
    shader('Wetline',(.38,.155,.13),rough=.105,coating=.87,coatrough=.067,ior=1.38)
    shader('Shadow',(.022,.007,.005),rough=.9,alpha=.997,vertex=True,ior=1.01)
    shader('Lash',(.032,.014,.009),rough=.61,sides=True,vertex=True)
    shader('Enamel',(.80,.68,.52),rough=.29,vertex=True,sss=.11)
    shader('Tongue',(.165,.043,.039),rough=.32,sss=.09)
    shader('Gum',(.12,.026,.021),rough=.38)
    card=shader('Locks',rough=.567,albedo='Locks.png',normal='Strands.png',vertex=True,sides=True,ior=1.28)
    nt=card.node_tree
    mask=nt.nodes.new('ShaderNodeMath')
    mask.operation='GREATER_THAN'
    mask.inputs[1].default_value=.461
    mask.location=(-450,-110)
    tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image.name.startswith('Locks'))
    nt.links.new(tex.outputs['Alpha'],mask.inputs[0])
    nt.links.new(mask.outputs[0],nt.nodes.get('Principled BSDF').inputs['Alpha'])
    shader('HairRoot',rough=.648,albedo='Comb.png',normal='Brush.png',vertex=True,ior=1.235)
    shader('HairFiber',(.041,.025,.016),rough=.58,vertex=True,sides=True,ior=1.266,alpha=.997)
    shader('Stubble',(.052,.026,.014),rough=.61,vertex=True,sides=True,ior=1.31)
    shader('Brow',(.043,.022,.013),rough=.52,vertex=True,sides=True,ior=1.32)


def local_tint():
    # The glTF exporter applies COLOR_0 automatically. The source rig gets the
    # same multiplication as a node for Blender's path-traced close-up.
    for m,b,albedo,alpha in tint:
        nt=m.node_tree
        a=nt.nodes.new('ShaderNodeVertexColor')
        a.layer_name='Tint'
        a.location=(-830,340)
        c=nt.nodes.new('ShaderNodeMixRGB')
        c.blend_type='MULTIPLY'
        c.inputs[0].default_value=1.
        c.inputs[1].default_value=b.inputs['Base Color'].default_value
        c.location=(-420,190)
        if albedo:
            nt.links.new(b.inputs['Base Color'].links[0].from_socket,c.inputs[1])
        nt.links.new(a.outputs['Color'],c.inputs[2])
        nt.links.new(c.outputs['Color'],b.inputs['Base Color'])
        if alpha:nt.links.new(a.outputs['Alpha'],b.inputs['Alpha'])


def geometry(name,spec):
    parent=objects[spec['parent']]
    P=spec['points']
    centered=spec['parent'].startswith('Eye_')
    pts=xyz(P)
    offset=np.zeros(3) if centered else origin
    mesh=bpy.data.meshes.new(name+'Shape')
    mesh.from_pydata(pts.tolist(),[],spec['faces'].tolist())
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
    obj=bpy.data.objects.new(name,mesh)
    sc.collection.objects.link(obj)
    obj.parent=parent
    if spec['material'] in ('Softbox','Strip','Reflection','Shadow','Cornea'):
        obj.visible_shadow=False
    obj.location=xyz(spec['pivot']+offset)
    objects[name]=obj
    if spec["uv"] is not None:
        layer=mesh.uv_layers.new(name='SurfaceUV')
        idx=np.empty(len(mesh.loops),dtype=np.int32)
        mesh.loops.foreach_get('vertex_index',idx)
        uv=np.asarray(spec['uv'][idx],dtype=np.float32)
        if name=='Face':
            quads=uv[:,0].reshape(-1,4)
            seam=np.ptp(quads,axis=1)>.55
            quads[seam]=np.mod(quads[seam]+.5,1.)-.5
        layer.data.foreach_set('uv',uv.ravel())
    if spec["color"] is not None:
        color=mesh.color_attributes.new(name="Tint",type='FLOAT_COLOR',domain='POINT')
        color.data.foreach_set('color',np.asarray(spec['color'],dtype=np.float32).ravel())
        mesh.color_attributes.active_color_index=0
    mesh.materials.append(mats[spec['material']])
    if spec["keys"]:
        obj.shape_key_add(name="Basis",from_mix=False)
        for key,d in spec["keys"].items():
            k=obj.shape_key_add(name=key,from_mix=False)
            k.data.foreach_set("co",np.asarray(pts+xyz(d),dtype=np.float32).ravel())
    return obj


def pose(name):
    values={}
    yaw,pitch=0.,0.
    if name=='smirk':
        values={'mouthSmileRight':.73,'mouthSmileLeft':.16,'mouthDimpleLeft':.32,
                'cheekSquintRight':.37,'browOuterUpLeft':.69,'browDownRight':.29,
                'browInnerUp':.26,'eyeSquintRight':.32,'jawOpen':.11}
        yaw,pitch=6.,1.
    elif name=='blink':
        values={'eyeBlinkLeft':1.,'eyeBlinkRight':1.,'jawOpen':.035}
    elif name=='boost':
        values={'browDownLeft':.77,'browDownRight':.91,'eyeSquintLeft':.72,'eyeSquintRight':.65,
                'cheekSquintLeft':.44,'cheekSquintRight':.53,'loadDown':.87,'loadLeft':.41,
                'noseSneerLeft':.35,'noseSneerRight':.44,'mouthStretchRight':.48,
                'mouthStretchLeft':.38,'mouthUpperUpLeft':.27,'jawOpen':.16}
        yaw,pitch=-4.,1.
    elif name=='alarm':
        values={'browInnerUp':.78,'browOuterUpLeft':.57,'browOuterUpRight':.55,
                'eyeWideLeft':.86,'eyeWideRight':.92,'jawOpen':.42,'mouthFunnel':.18}
        yaw,pitch=-10.,5.
    elif name=='open':
        values={'jawOpen':1.,'mouthSmileLeft':.34,'mouthSmileRight':.43}
    elif name!='rest':
        values={name:1.}
    for obj in objects.values():
        if obj.type=='MESH' and obj.data.shape_keys:
            for k in obj.data.shape_keys.key_blocks:
                k.value=values.get(k.name,0.)
    for s,tag in [(1,'L'),(-1,'R')]:
        objects['Eye_'+tag].rotation_euler=(math.radians(-pitch),0,math.radians(yaw-s*1.35))


def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def softbox(name,at,color,w,h,power,target=(0,-.076,1.728)):
    light=bpy.data.lights.new(name,'AREA')
    light.energy=power
    light.color=color
    light.shape='RECTANGLE'
    light.size=w
    light.size_y=h
    obj=bpy.data.objects.new(name,light)
    sc.collection.objects.link(obj)
    obj.location=at
    aim(obj,target)


def preview():
    pose(args.pose)
    sc.render.engine='CYCLES'
    sc.cycles.samples=args.samples
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=3
    sc.cycles.diffuse_bounces=1
    sc.cycles.glossy_bounces=2
    sc.cycles.transparent_max_bounces=8
    sc.render.threads_mode='FIXED'
    sc.render.threads=3
    sc.render.resolution_percentage=100
    sc.render.resolution_x=args.size
    sc.render.resolution_y=args.size
    sc.render.image_settings.file_format='PNG'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.world=bpy.data.worlds.new("Stage")
    sc.world.color=(.024,.033,.052)
    cam=bpy.data.cameras.new("PortraitCamera")
    obj=bpy.data.objects.new('Portrait',cam)
    sc.collection.objects.link(obj)
    sc.camera=obj
    cam.clip_start=.001
    cam.lens=82.
    dist=.77
    angle=0.
    look=(0,-.043,1.748)
    if args.view=='three': angle=32.
    if args.view=='left': angle=-32.
    if args.view=='profile': angle=75.
    if args.view=='eyes':
        look=(0,-.102,1.746)
        dist=.35
        sc.render.resolution_y=round(.45*args.size)
    if args.view=='hud':
        look=(0,-.102,1.713)
        dist=.395
        cam.lens=70.
        sc.render.resolution_y=round(.78*args.size)
    phi=math.radians(angle)
    obj.location=(dist*math.sin(phi),look[1]-dist*math.cos(phi),look[2]+.017)
    aim(obj,look)
    softbox('Key',(-.34,-.44,2.035),(1.,.797,.633),.283,.39,6.6)
    softbox('Fill',(.35,-.32,1.789),(.54,.727,1.),.29,.34,1.74)
    softbox('Rim',(.20,.145,1.89),(.47,.71,1.),.12,.46,7.6)
    softbox('Bounce',(-.14,-.28,1.465),(.98,.51,.29),.38,.18,.65)
    softbox('Eye',(-.036,-.32,1.769),(.69,.88,1.),.051,.019,.062)
    sc.render.filepath=str(CACHE/(args.out or f'{route}-{args.view}-{args.pose}.png'))
    bpy.ops.render.render(write_still=True)


parent('Founder')
parent('Hair',group='Founder')
parent('Eye_L',origin+[32.,0,0],'Founder')
parent('Eye_R',origin+[-32.,0,0],'Founder')
material_library()
for name,spec in data['nodes'].items():
    geometry(name,spec)
bpy.context.view_layer.update()
if args.export:
    sys.path.insert(0,str(Path(__file__).parent))
    from pack import package
    raw=CACHE/f'Founder{route}.raw.glb'
    bpy.ops.export_scene.gltf(
        filepath=str(raw),export_format='GLB',export_animations=False,
        export_image_format='JPEG',export_image_quality=96,
        export_yup=True,export_normals=True,export_tangents=True,export_vertex_color='ACTIVE',export_materials='EXPORT',
        export_morph=True,export_morph_normal=True,export_try_sparse_sk=True,export_try_omit_sparse_sk=True,
        export_cameras=False,export_lights=False,export_skins=False)
    package(raw,ROOT/'public/models/founder.glb')
local_tint()
if args.save:
    bpy.ops.wm.save_as_mainfile(filepath=str(CACHE/f'Founder{route}.blend'))
if not args.no_render:
    preview()
