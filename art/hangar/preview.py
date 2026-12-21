"""A short single-frame reimport check, without dependencies on the game or suit files."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import lighting
from fabrication import EXPORT, QA, reset, Vector

shots={
    "service": ((0,-4,1.5),(0,.526,1.025),31),
    "wide": ((.23,-7.869,2.242),(.27,.29,1.067),25),
    "bench": ((1.66,.661,1.422),(4.58,4.24,1.189),33),
    "console": ((3.278,2.24,1.302),(4.4,3.89,1.25),37),
    "rear": ((-2.2,-4,1.2),(0,.044,1.05),38),
    "port": ((2.2,-4,1.2),(0,.044,1.05),38),
    "car": ((-.46,-2.61,1.302),(-5.72,3.28,.561),44),
    "sprint": ((-4.77,-2.05,.72),(-5.72,3.28,.538),37),
    "launch": ((0,3.94,1.77),(0,-7.503,1.442),27),
    "detail": ((-1.402,-2.142,1.413),(0,.04,-.075),32),
    "gallery": ((3.54,-2.843,1.447),(10.017,1.203,1.34),31),
    "high": ((-5.133,-4.08,3.037),(.21,.455,1.16),24),
    "machinery": ((5.472,-.451,1.504),(6.442,4.951,1.30),36),
    "atrium": ((1.11,.22,1.62),(-1.35,7.53,1.61),29),
}

args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
view=args[0] if args else "wide"
width=int(args[1]) if len(args)>1 else 920
samples=int(args[2]) if len(args)>2 else 4
tag=args[3] if len(args)>3 else ""
reset()
bpy.ops.import_scene.gltf(filepath=str(EXPORT))
scene=bpy.context.scene
lighting.setup()
world=bpy.data.worlds.new("Dusk")
scene.world=world
world.use_nodes=True
nodes=world.node_tree.nodes
bg=nodes.get("Background")
bg.inputs["Color"].default_value=(.056,.116,.196,1)
bg.inputs["Strength"].default_value=.54
cam=bpy.data.cameras.new("Check")
ob=bpy.data.objects.new("Check",cam)
scene.collection.objects.link(ob)
scene.camera=ob
p,q,f=shots[view]
ob.location=p
ob.rotation_euler=(Vector(q)-Vector(p)).to_track_quat("-Z","Y").to_euler()
cam.lens=f
cam.clip_start=.025
scene.render.engine="CYCLES"
scene.cycles.samples=samples
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.cycles.transmission_bounces=2
scene.cycles.diffuse_bounces=1
scene.cycles.glossy_bounces=2
scene.cycles.sample_clamp_indirect=7
scene.cycles.caustics_reflective=False
scene.cycles.caustics_refractive=False
scene.render.threads_mode="FIXED"
scene.render.threads=4
scene.render.resolution_x=width
scene.render.resolution_y=int(width*9/16)
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.filepath=str(QA/f"{view}{tag}.png")
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
scene.view_settings.exposure=-.08
bpy.ops.render.render(write_still=True)
