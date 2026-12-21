# Pacific workshop

All measurements are in metres. The room has an eight metre clear opening, four numbered archive sockets and a single sliding door. The static Roadster comes from art/source/roadster.glb.

Build from the repository root with numpy, scipy, Pillow and Blender 4.5.

```sh
python3 art/hangar/textures.py
blender -b --factory-startup --threads 4 --python-exit-code 1 --python art/hangar/build.py
blender -b --factory-startup --threads 4 --python-exit-code 1 --python art/hangar/validate.py
```

The check reimports the final GLB, verifies the floor contact, traces the launch path, then probes the first two visible surfaces of the deck from three player viewpoints. Use a near clipping distance of 92 mm when orbiting the full bay. The lighting rig is separate so the same GLB works in the game and in art/photography.py.
