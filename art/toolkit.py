"""Small, deterministic hard surface tools for Blender 4.5 in metre space."""
import math
from math import cos, sin, tau, pi
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

PROJECT = Path(__file__).resolve().parents[1]
RX = (pi/2, 0, 0)
RY = (0, pi/2, 0)
ZERO = (0, 0, 0)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    bpy.context.scene.unit_settings.system = 'METRIC'


def color(hexcode):
    c = bytes.fromhex(hexcode)
    return tuple((v / 3294.6 if v <= 10 else ((v / 255 + .055) / 1.055)**2.4) for v in c) + (1.,)


def material(name, tint, metal=0, rough=.35, glow=0, coat=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF').inputs
    b['Base Color'].default_value = color(tint)
    b['Metallic'].default_value = metal
    b['Roughness'].default_value = rough
    b['Coat Weight'].default_value = coat
    b['Coat Roughness'].default_value = .1
    if glow:
        b['Emission Color'].default_value = color(tint)
        b['Emission Strength'].default_value = glow
    m.diffuse_color = color(tint)
    return m


def empty(name, at=ZERO, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    o.location = at
    o.empty_display_size = .08
    return o


class Mesh:
    """Group bevelled details by material under one local part transform."""
    def __init__(self, parent):
        self.parent = parent
        self.pieces = []

    def object(self, data, mat, p, rot, bevel, segments=2):
        o = bpy.data.objects.new('piece', data)
        bpy.context.collection.objects.link(o)
        o.location = p
        o.rotation_euler = rot
        data.materials.append(mat)
        if bevel:
            b = o.modifiers.new('Rolled edge', 'BEVEL')
            b.width = bevel
            b.segments = segments
            b.limit_method = 'ANGLE'
            b.angle_limit = math.radians(27)
            b.harden_normals = True
            b.use_clamp_overlap = True
            n = o.modifiers.new('Surface normals','WEIGHTED_NORMAL')
            n.keep_sharp = True
            n.weight = 70
        self.pieces.append(o)
        return o

    def custom(self, mat, verts, faces, p=ZERO, rot=ZERO, bevel=0, smooth=False, segments=2):
        data = bpy.data.meshes.new('solid')
        data.from_pydata(verts, [], faces)
        data.update()
        bm = bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        if smooth:
            for f in bm.faces:
                f.smooth = True
            for e in bm.edges:
                if e.is_manifold and e.calc_face_angle(0) > .71:
                    e.smooth = False
        bm.to_mesh(data)
        bm.free()
        return self.object(data, mat, p, rot, bevel, segments)

    def extrusion(self, mat, profile, width, p=ZERO, bevel=.002, rot=ZERO, segments=2):
        verts = [(x,y,z) for y in (-width/2,width/2) for x,z in profile]
        n = len(profile)
        faces = [list(range(n)), list(reversed(range(n,n*2)))]
        for i in range(n):
            j = (i+1)%n
            faces.append((j,i,i+n,j+n))
        return self.custom(mat,verts,faces,p,rot,bevel,True,segments)

    def box(self, mat, p, scale, bevel=.002, rot=ZERO, segments=2):
        a,b,c = (x*.5 for x in scale)
        return self.extrusion(mat,[(-a,-c),(a,-c),(a,c),(-a,c)],b*2,p,bevel,rot,segments)

    def turn(self, mat, p, profile, rot=ZERO, count=32, bevel=0, closed=False):
        verts = [(r*cos(i*tau/count),r*sin(i*tau/count),z) for r,z in profile for i in range(count)]
        faces = []
        n = len(profile)
        for k in range(n if closed else n-1):
            o,h=k*count,((k+1)%n)*count
            for i in range(count):
                j=(i+1)%count
                faces.append((o+i,o+j,h+j,h+i))
        if not closed:
            faces.extend([list(reversed(range(count))),list(range((n-1)*count,n*count))])
        return self.custom(mat,verts,faces,p,rot,bevel,True)

    def cyl(self, mat, p, radius, length, rot=ZERO, count=32, bevel=.001):
        return self.turn(mat,p,[(radius,-length*.5),(radius,length*.5)],rot,count,bevel)

    def rod(self, mat, a,b,radius,count=18,bevel=.001):
        direction = Vector(b)-Vector(a)
        return self.cyl(mat,(Vector(a)+Vector(b))*.5,radius,direction.length,direction.to_track_quat('Z','Y').to_euler(),count,bevel)

    def tube(self, mat, points, radius, steps=4, resolution=1):
        curve = bpy.data.curves.new('line','CURVE')
        curve.dimensions = '3D'
        curve.bevel_depth = radius
        curve.bevel_resolution = resolution
        curve.resolution_u = steps
        curve.use_fill_caps = True
        path = curve.splines.new('BEZIER')
        path.bezier_points.add(len(points)-1)
        for coord,p in zip(points,path.bezier_points):
            p.co = coord
            p.handle_left_type=p.handle_right_type='AUTO'
        return self.object(curve,mat,ZERO,ZERO,0)

    def letters(self, mat, p, string, size, rot=RX, align='CENTER'):
        data = bpy.data.curves.new('marking','FONT')
        data.body=string
        data.size=size
        data.resolution_u=3
        data.align_x=align
        data.align_y='CENTER'
        data.space_character=1.08
        return self.object(data,mat,p,rot,0)

    def finish(self, name=None):
        bpy.ops.object.select_all(action='DESELECT')
        for o in self.pieces:
            o.select_set(True)
        bpy.context.view_layer.objects.active=self.pieces[0]
        bpy.ops.object.convert(target='MESH')
        bpy.ops.object.join()
        merged=bpy.context.object
        merged.name=name or self.parent.name+'_body'
        merged.data.name=merged.name
        merged.data.transform(merged.matrix_world.copy())
        merged.matrix_world=Matrix.Identity(4)
        merged.parent=self.parent
        self.pieces.clear()
        return merged


def export(name):
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(
        filepath=str(PROJECT/'public'/'models'/f'{name}.glb'),export_format='GLB',export_apply=True,
        export_yup=True,export_cameras=False,export_lights=False,export_animations=False,export_extras=True)


def environment(name='studio',power=.35):
    world = bpy.data.worlds.new('Reflections')
    bpy.context.scene.world=world
    world.use_nodes=True
    nt=world.node_tree
    tex=nt.nodes.new('ShaderNodeTexEnvironment')
    path = Path(bpy.utils.system_resource('DATAFILES'))/'studiolights'/'world'/(name+'.exr')
    tex.image=bpy.data.images.load(str(path),check_existing=True)
    bg=nt.nodes.get('Background')
    bg.inputs['Strength'].default_value=power
    nt.links.new(tex.outputs['Color'],bg.inputs['Color'])
    return world


def area(name, p, target, power, width, height, tint=(1,1,1), spread=pi):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='RECTANGLE'
    data.size=width
    data.size_y=height
    data.spread=spread
    data.color=tint
    o = bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(o)
    o.location=p
    o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    return o


def frame(path, p, target, lens=52, w=1080, h=720, spp=4, aperture=0, engine='CYCLES', focus=None, keep_camera=False):
    scene=bpy.context.scene
    camera=bpy.data.cameras.new('Sensor')
    camera.lens=lens
    camera.clip_start=.01
    camera.clip_end=5000
    if aperture:
        camera.dof.use_dof=True
        camera.dof.focus_distance=(Vector(focus or target)-Vector(p)).length
        camera.dof.aperture_fstop=aperture
        camera.dof.aperture_blades=9
    o=bpy.data.objects.new('Camera',camera)
    bpy.context.collection.objects.link(o)
    o.location=p
    o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    scene.camera=o
    scene.render.engine=engine
    scene.render.resolution_percentage=100
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.threads_mode='FIXED'
    scene.render.threads=4
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(path)
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    if engine=='CYCLES':
        scene.cycles.samples=spp
        scene.cycles.use_denoising=True
        scene.cycles.max_bounces=4
        scene.cycles.diffuse_bounces=1
        scene.cycles.glossy_bounces=2
        scene.cycles.sample_clamp_indirect=4
    else:
        scene.eevee.taa_render_samples=spp
        if hasattr(scene.eevee,'use_gtao'):
            scene.eevee.use_gtao=True
    bpy.ops.render.render(write_still=True)
    if not keep_camera:
        bpy.data.objects.remove(o,do_unlink=True)
