"""Measure the exported bay, inspect the corridor and probe deck depth after GLB reimport."""
import math
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from fabrication import EXPORT,reset
from architecture import GROUND
import archive

reset()
bpy.ops.import_scene.gltf(filepath=str(EXPORT))
bpy.context.view_layer.update()
objects=bpy.data.objects
root=objects["Hangar"]
door=objects["Door"]
assert door.parent==root
car=objects["Roadster"]
assert car.parent==root
for i in range(archive.COUNT):
    dock=objects[f"Archive_{i+1:02d}"]
    p=dock.matrix_world.translation
    f=dock.matrix_world.to_quaternion() @ Vector((0,-1,0))
    assert abs(p.z-archive.SILL)<1e-5
    assert (Vector((0,-2,p.z))-p).normalized().dot(f)>.999
print("Display mounts and vehicle root OK")
lo=min((o.matrix_world @ Vector(v)).z for o in car.children if o.type=="MESH" for v in o.bound_box)
assert abs(lo-GROUND)<.001,lo
# A face crossing the path can have all its vertices outside the path. Cast a
# dense grid of straight paths from just inside the pad to the outside edge.
obstacles=[]
deck=[]
for ob in objects:
    if ob.type!="MESH" or ob.parent==door: continue
    pts=[ob.matrix_world @ v.co for v in ob.data.vertices]
    faces=[tuple(f.vertices) for f in ob.data.polygons]
    obstacles.append((ob.name,BVHTree.FromPolygons(pts,faces,all_triangles=True)))
    if ob.parent!=root: continue
    idx=[abs(p.x)<2.334 and abs(p.y)<2.334 and -.125<p.z<.028 for p in pts]
    top=[face for face in faces if all(idx[i] for i in face)]
    if not top: continue
    deck.append((ob.name,BVHTree.FromPolygons(pts,top,all_triangles=True)))
for name,tree in obstacles:
    for x in range(-40,41):
        for z in range(1,41):
            hit=tree.ray_cast((x*.1,-.027,z*.1),(0,-1,0),10.75)[0]
            assert hit is None,(name,hit)
print("8 m by 4 m path clear to threshold")
# Compare depth values at each material boundary, including the original
# orbit-view camera. Sub-pixel contacts at intersecting edges are expected.
def depth_test(eye,near,far=50):
    eye=Vector(eye)
    fwd=(Vector((0,1,1.3))-eye).normalized()
    layers=[]
    limit=(2**24-1)*near*far/(far-near)
    risk=0
    count=0
    for i in range(134):
        x=-2.3+(i+.318)*4.6/134
        for j in range(134):
            y=-2.3+(j+.386)*4.6/134
            if x*x+y*y>2.31**2: continue
            ray=Vector((x,y,0))-eye
            ray.normalize()
            layers.clear()
            for name,tree in deck:
                p,n,face,distance=tree.ray_cast(eye,ray)
                if p is None or n.dot(ray)>0: continue
                layers.append((distance*ray.dot(fwd),name))
            count+=1
            if len(layers)<2:continue
            layers.sort()
            a,b=layers[0][0],layers[1][0]
            if abs(1/a-1/b)*limit<1:
                print("Depth tie",x,y,layers[:2])
                risk+=1
    print(f"Near {near:.3f} m, eye {tuple(round(v,3) for v in eye)}: {risk} depth ties in {count} rays")
    assert risk/count<.001

for eye in ((5.239,-3.314,2.91),(1.7,-5.6,1.92),(0,-3.9,.65)):
    depth_test(eye,.092)
