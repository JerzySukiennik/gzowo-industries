# Founder

The character is fictional. Both routes use the same head topology, portrait, lens and expression interface. A has a cropped groom, lighter iris and a simpler surface. B uses a swept groom, hazel eyes and more layered surface detail.

From the project root, run Python 3 with numpy, scipy and Pillow installed. The generator verifies each downloaded CC0 mesh or target against the hashes in anatomy.py. All intermediates go to the ignored work directory.

```sh
python3 art/founder/generate.py B
blender -b --factory-startup --threads 4 --python-exit-code 1 --python art/founder/build.py -- B --export --no-render
blender -b --factory-startup --threads 4 --python-exit-code 1 --python art/founder/build.py -- B --view three --pose rest
```

Generate each route immediately before its Blender pass. The grooming and eye maps share a work directory. Do not export the alternative route into a running session unless it has passed the helmet sweep in art/mark/fit.py. The active runtime export is public/models/founder.glb.
