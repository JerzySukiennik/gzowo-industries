"""Reassemble the actual game GLBs for the matched look-development cameras."""
from pathlib import Path
import math
import sys
import argparse
import bpy
from mathutils import Vector
src=Path(__file__).parent.resolve()
sys.path.insert(0,str(src))
sys.path.insert(0,str(src/'hangar'))
import toolkit as kit
import lighting

parser=argparse.ArgumentParser()
parser.add_argument('shot',choices=['bay','armor','portrait','macro','back','eyes'])
parser.add_argument('--width',type=int,default=1280)
parser.add_argument('--samples',type=int,default=6)
parser.add_argument('--output',default='')
parser.add_argument('--save',action='store_true')
parser.add_argument('--exposure',type=float,default=-1.24)
parser.add_argument('--previous',action='store_true')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])

kit.reset()
root=kit.PROJECT
out=root/'Niepotrzebne'/'m0'
out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene

def asset(name):
    path=root/'public'/'models'/f'{name}.glb'
    if args.previous and name=='mark':
        path=out/'round.glb'
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path),import_pack_images=True)
    for obj in set(bpy.data.objects)-before:
        obj.rotation_mode='XYZ'
    return {o.name.split('.')[0]:o for o in set(bpy.data.objects)-before}

def aim(arm,sign,x,y,z,pitch):
    origin=(sign*1.45,.52,0)
    arm['Manipulator'].location=origin
    x-=origin[0]
    y-=origin[1]
    dx=math.hypot(x,y)-.306*math.sin(pitch)
    dy=z-.42-.306*math.cos(pitch)
    r=min(2.17999,max(.02001,math.hypot(dx,dy)))
    shoulder=math.atan2(dx,dy)-math.acos((1.10**2+r*r-1.08**2)/(2*r*1.10))
    elbow=math.acos((r*r-1.10**2-1.08**2)/(2*1.1*1.08))
    arm['Plinth'].rotation_euler.z=math.atan2(y,x)
    arm['Boom'].rotation_euler.y=shoulder
    arm['Jib'].rotation_euler.y=elbow
    arm['Wrist'].rotation_euler.y=pitch-elbow-shoulder

asset('hangar')
suit=asset('mark')
for s in [-1,1]:
    arm=asset('arm')
    aim(arm,s,s*(.63 if s==1 else .755),.06 if s==1 else .14,1.49 if s==1 else .965,2.1 if s==1 else 2.43)
    for o in arm.values(): o.name+=('_L' if s==1 else '_R')
for s,side in [(1,'L'),(-1,'R')]:
    suit['joint_upperarm_'+side].rotation_euler.y=-s*.061
    suit['joint_forearm_'+side].rotation_euler.x=-.14 if s==1 else -.083
    suit['joint_hand_'+side].rotation_euler.z=.146*s
suit['joint_head'].rotation_euler.x=-.044
suit['joint_head'].rotation_euler.z=.119
if args.shot in ['portrait','eyes']:
    suit['joint_head'].rotation_euler.x=0
    suit['joint_head'].rotation_euler.z=0
    suit['visor'].rotation_euler.x=-math.radians(84)
    head=asset('founder')
    for child in head['Hair'].children_recursive:child.hide_render=True
    head['Hair'].hide_render=True
    if args.shot=='eyes':
        for name,obj in suit.items():
            obj.hide_render=True
    for o in head.values():
        if o.type=='MESH' and o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks:
                k.value={'browInnerUp':.18,'jawOpen':.044,'mouthSmileLeft':.16,
                         'mouthSmileRight':.037,'eyeWideLeft':.13,'eyeWideRight':.11}.get(k.name,0)
    for s,side in [(1,'L'),(-1,'R')]:
        head['Eye_'+side].rotation_euler.z=.036-s*.021

lighting.setup()
for fixture in bpy.data.lights:
    if 'GI_Bay' in fixture.name: fixture.energy *= .39
world=bpy.data.worlds.new('Afterglow')
world.use_nodes=True
scene.world=world
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.084,.146,.204,1)
bg.inputs['Strength'].default_value=.31

# A grazing light pairs two very different surfaces at the mechanical seams.
area=kit.area
focus=(0,0,1.29)
area('Octa',(-1.9,-1.08,2.93),focus,61,.64,1.26,(1,.84,.72))
area('Sea',(1.71,-.74,2.04),focus,69,.15,2.42,(.43,.68,1))
area('Copper edge',(1.06,1.52,1.9),focus,89,.212,2.19,(1,.463,.198))
area('Blue edge',(-.88,1.43,1.81),focus,75,.18,2.08,(.444,.698,1))
area('Shin',(-.96,-1.31,.33),(0,0,.53),5.6,.089,.95,(.67,.82,1))
area('Lens',(-.49,-2.36,2.58),(0,0,1.58),6,.81,.132,(.82,.94,1))
if args.shot in ['eyes','portrait']:
    area('Eye',(0,-.418,1.756),(0,-.093,1.73),.52,.083,.026,(.66,.86,1))
    area('Monitor',(.2,-.18,1.636),(0,-.093,1.73),.21,.083,.013,(.22,.7,1))

for m in bpy.data.materials:
    if m.name in ('Bay_Service','Bay_Linen','Bay_Opal'):
        bs=m.node_tree.nodes.get('Principled BSDF')
        if bs:bs.inputs['Emission Strength'].default_value*=.58
    if m.name.startswith('GI_Glow'):
        bs=m.node_tree.nodes.get('Principled BSDF')
        if bs:bs.inputs['Emission Strength'].default_value=15

scene.view_settings.exposure=args.exposure
scene.cycles.caustics_reflective=False
scene.cycles.caustics_refractive=False
scene.render.use_compositing=True
scene.use_nodes=True
nt=scene.node_tree
nt.nodes.clear()
rl=nt.nodes.new('CompositorNodeRLayers')
glow=nt.nodes.new('CompositorNodeGlare')
glow.glare_type='FOG_GLOW'
glow.quality='HIGH'
if glow.inputs.get('Threshold'):glow.inputs['Threshold'].default_value=3.1
if glow.inputs.get('Size'):glow.inputs['Size'].default_value=.36
if glow.inputs.get('Strength'):glow.inputs['Strength'].default_value=.24
comp=nt.nodes.new('CompositorNodeComposite')
nt.links.new(rl.outputs['Image'],glow.inputs['Image'])
nt.links.new(glow.outputs['Image'],comp.inputs['Image'])

shots={
    'bay':((1.27,-4.89,.817),(0,0,1.003),35,1.97,1.59),
    'armor':((-.721,-2.646,.832),(0,0,1.425),45,1.83,1.83),
    'portrait':((.092,-1.00,1.764),(0,-.078,1.721),76,1.76,3.8),
    'macro':((.316,-.796,1.693),(0,-.054,1.733),66,1.77,4.2),
    'eyes':((.024,-.467,1.747),(0,-.085,1.743),76,1.8,5.2),
    'back':((1.07,2.67,1.63),(0,0,1.365),58,1.8,2.4)
}
pos,target,lens,aspect,aperture=shots[args.shot]
kit.frame(out/((args.output or args.shot)+'.png'),pos,target,lens,args.width,round(args.width/aspect),
          args.samples,aperture,keep_camera=args.save,focus=(0,-.111 if args.shot in ['portrait','eyes'] else -.14,target[2]))
if args.save:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'lighting.blend'),compress=True)
