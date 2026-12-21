"""Shared industrial finishes and a small studio for fast look development."""
from geometry import *
import os


def roughness_image(key, base, spread, grain):
    """Tiled microvariation at physical scale. Green carries glTF roughness."""
    rng = np.random.default_rng(5500 + len(materials))
    size = 768 if key in (PAINT, AU) else 384
    image = bpy.data.images.new(key+'_milled', size, size, alpha=False, is_data=True)
    pixels = np.ones((size, size, 4), dtype=np.float32)
    def noise(h, w):
        f = rng.normal(0, 1, (size, size))
        x = np.fft.fftfreq(size)[:,None]
        y = np.fft.fftfreq(size)[None,:]
        falloff = np.exp(-((x*h)**2 + (y*w)**2))
        a = np.fft.ifft2(np.fft.fft2(f) * falloff).real
        return a / max(.01, a.std())
    grain_map = rng.normal(0, 1, (size, size))
    field = noise(22, 24)*.29 + noise(85, 91)*.16
    if grain == 'wire':
        field += noise(1.7, 45)*.84 + noise(7, 149)*.22 + grain_map*.51
    elif grain == 'ceramic':
        y, x = np.indices((size, size))
        field += .56*np.sin((x+y) * 2*pi / 6) * np.sin((x-y)*2*pi / 6) + grain_map*.37
    else:
        field += grain_map*.71 + noise(5, 5)*.24
    # Short, narrow handling scratches. Tiled so there is no seam on a plate.
    if grain != 'ceramic':
        for _ in range(int(size*1.1)):
            k = rng.integers(6, int(size * .095))
            t = rng.uniform(-pi, pi)
            x, y = rng.integers(0, size, 2)
            line = np.arange(k)
            dx, dy = (line*cos(t)).astype(int), (line*sin(t)).astype(int)
            field[(y+dy)%size, (x+dx)%size] += rng.uniform(.26, 2.8) * np.sin(line*pi/k)
    pixels[:,:,1] = np.clip(base + field*spread, .05, .96)
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    return image


def finish(key, color, metallic, rough, coat=0, coat_rough=.1, texture=None, glow=0):
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    m.use_backface_culling = True
    m.diffuse_color = (*color, 1)
    m.metallic = metallic
    m.roughness = rough
    shader = m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Coat Weight'].default_value = coat
    shader.inputs['Coat Roughness'].default_value = coat_rough
    if glow:
        shader.inputs['Emission Color'].default_value = (*color, 1)
        shader.inputs['Emission Strength'].default_value = glow
    if texture and not os.getenv('GI_FLAT'):
        tex = m.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = roughness_image(key, rough, *texture)
        tex.location = (-775, 280)
        separate = m.node_tree.nodes.new('ShaderNodeSeparateColor')
        separate.location = (-470, 240)
        m.node_tree.links.new(tex.outputs['Color'], separate.inputs['Color'])
        m.node_tree.links.new(separate.outputs['Green'], shader.inputs['Roughness'])
    materials[key] = m


def finishes():
    # The factory demonstrator is bare metal. Each finish remains independent
    # so a full custom paint job does not recolour seals or optical glass.
    finish(PAINT, (.477, .493, .506), .925, .31, .12, .19, (.012, 'wire'))
    finish(AU, (.705, .486, .265), .93, .295, .12, .18, (.011, 'wire'))
    finish(TI, (.239, .259, .277), .89, .305, .07, .27, (.013, 'wire'))
    finish(DK, (.023, .030, .039), .56, .356)
    finish(SU, (.022, .027, .036), .22, .47, texture=(.047, 'ceramic'))
    finish(GL, (.009, .021, .034), .48, .153, .95, .09)
    finish(EM, (.43, .807, 1.), .13, .22, glow=7.1)


def camera(scene, location, look, lens, resolution):
    cam = bpy.data.cameras.new('StudioLens')
    obj = bpy.data.objects.new('StudioLens', cam)
    bpy.context.collection.objects.link(obj)
    obj.location = V(location)
    cam.lens = lens
    cam.sensor_fit = 'VERTICAL'
    cam.sensor_height = 30
    cam.clip_start = .02
    obj.rotation_euler = (V(look)-obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = obj
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = int(os.getenv('GI_SIZE','100'))


def light(location, target, wh, intensity, rgb):
    data = bpy.data.lights.new('Softbox', 'AREA')
    data.energy = intensity
    data.shape = 'RECTANGLE'
    data.size, data.size_y = wh
    data.color = rgb
    obj = bpy.data.objects.new('Softbox', data)
    bpy.context.collection.objects.link(obj)
    obj.location = V(location)
    obj.rotation_euler = (V(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def preview(target, path):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = int(os.getenv('GI_SAMPLES', '4'))
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 2
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 3
    scene.view_settings.exposure = -1.08
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.world = bpy.data.worlds.new('Studio')
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (.20, .255, .30, 1)
    bg.inputs['Strength'].default_value = .51
    views = {
        'front': ((0,-5.18,1.30),(0,0,.967),74,(840,1440)),
        'angle': ((2.34,-4.25,1.41),(0,0,.967),69,(880,1440)),
        'side': ((4.7,-.01,1.4),(0,0,.967),67,(780,1370)),
        'back': ((-1.47,4.7,1.31),(0,0,.967),70,(850,1440)),
        'dorsal': ((-.67,2.1,1.69),(0,0,1.426),62,(1200,1110)),
        'chest': ((-.79,-2.14,1.42),(0,0,1.507),70,(1160,1040)),
        'mask': ((.005,-1.23,1.753),(0,0,1.728),99,(1248,920)),
        'face': ((.67,-1.17,1.775),(0,0,1.736),101,(1120,920)),
        'profile': ((1.38,-.14,1.732),(0,-.015,1.736),101,(1120,920)),
        'occiput': ((.82,1.12,1.823),(0,-.015,1.736),101,(1120,920)),
        'open': ((.55,-1.36,1.656),(0,0,1.73),82,(1080,940)),
        'fist': ((1.38,-.68,1.0),(.337,-.02,.98),88,(870,1150)),
        'legs': ((1.21,-2.37,1.04),(0,0,.556),63,(900,1260)),
    }
    camera(scene, *views[target])
    if target == 'open':
        nodes['visor'].rotation_euler.x = radians(-84)
    front = -1 if target in ('back','dorsal') else 1
    aim = (0,0,1.23)
    light((-1.4,-1.48*front,2.79), aim, (.88,1.71), 108, (1,.84,.68))
    light((1.76,-1.2*front,2.1), aim, (.24,2.4), 92, (.61,.77,1))
    light((-.4,.66*front,3.98), aim, (2.65,.4), 140, (.96,.98,1))
    light((-1.38,1.59*front,1.7), aim, (.23,2.16), 141, (.39,.60,1))
    light((1.01,1.17*front,1.63), aim, (.19,2.33), 126, (1,.45,.21))
    light((.12,-2.7*front,1.59), aim, (1.42,.18), 25, (.72,.86,1))
    light((-.71,-.86*front,.36), (0,0,.7), (.11,1.2), 14, (.86,.91,1))
    bpy.ops.mesh.primitive_plane_add(size=10, location=(0,0,-.00015))
    floor = bpy.data.materials.new('StudioFloor')
    floor.diffuse_color = (.055,.064,.073,1)
    floor.roughness = .37
    floor.metallic = .46
    bpy.context.object.data.materials.append(floor)
    scene.render.filepath = str(path/(target+'.png'))
    scene.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
