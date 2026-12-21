"""Blender 4.5 asset build. See README.md in this directory."""
import sys
import os
from pathlib import Path
src = Path(__file__).resolve().parent
root = src.parents[1]
sys.path.insert(0, str(src))

from geometry import *
import finish


def build():
    if os.getenv('GI_PREVIEW') and os.getenv('GI_VIEW'):
        out = root/'Niepotrzebne'/'mark'
        bpy.ops.wm.open_mainfile(filepath=str(out/'GI01.blend'))
        nodes.update({o.name:o for o in bpy.data.objects})
        finish.preview(os.environ['GI_VIEW'], out)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    skeleton()
    finish.finishes()
    parts = os.getenv('GI_PARTS', 'helmet,torso,arms,legs').split(',')
    for part in parts:
        __import__(part).build()
    counts = bake()
    out = root/'Niepotrzebne'/'mark'
    out.mkdir(exist_ok=True,parents=True)
    if os.getenv('GI_EXPORT', '1') != '0':
        partial = os.getenv('GI_EXPORT') == 'partial'
        assert partial or (len(parts) == 4 and len(counts) > 25)
        bpy.ops.export_scene.gltf(
            filepath=str(out/'export.glb'), export_format='GLB', export_yup=True,
            export_apply=False, export_normals=True, export_materials='EXPORT',
            export_cameras=False, export_lights=False, export_animations=False,
            export_extras=True)
        (out/'export.glb').replace((out/'partial.glb') if partial else (root/'public'/'models'/'mark.glb'))
    if os.getenv('GI_BLEND'):
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'GI01.blend'),compress=True)
    if os.getenv('GI_VIEW'):
        finish.preview(os.environ['GI_VIEW'], out)


build()
