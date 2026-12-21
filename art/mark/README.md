# GI01

From the repository root with Blender 4.5 on the path, build all 19 shells and the internal pressure suit. Save a verification scene and test against the exported founder.

```sh
GI_BLEND=1 blender -b --factory-startup --threads 4 --python-exit-code 1 --python art/mark/generate.py
blender -b --factory-startup --threads 4 --python-exit-code 1 --python art/mark/fit.py
node scripts/inspect.mjs public/models/mark.glb
```

Use GI_VIEW=mask or GI_VIEW=angle for a studio frame. GI_EXPORT=0 skips writing the runtime mesh during look development. All pivots and attachment directions follow art/CONTRACT.md.
