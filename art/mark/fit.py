"""Check the gate sweep against the exported founder and shell in millimetres.

Run in Blender after a GI_BLEND=1 build. The founder is imported only into
this disposable verification scene. Hair is tucked away in flight.
"""
import os
import sys
from pathlib import Path
src = Path(__file__).resolve().parent
root = src.parents[1]
sys.path.insert(0,str(src))
from geometry import *
from mathutils.bvhtree import BVHTree


def load_rig():
    bpy.ops.wm.open_mainfile(filepath=str(root/'Niepotrzebne/mark/GI01.blend'))
    nodes.update({o.name:o for o in bpy.data.objects})
    bpy.ops.import_scene.gltf(filepath=str(root/'public/models/founder.glb'))
    nodes.update({o.name:o for o in bpy.data.objects})
    for obj in [nodes['Hair'], *nodes['Hair'].children_recursive]:
        obj.hide_render = True


def mesh(name, evaluate=False):
    node = nodes[name]
    if evaluate:
        node = node.evaluated_get(bpy.context.evaluated_depsgraph_get())
    positions = [node.matrix_world @ v.co * 1000 for v in node.data.vertices]
    triangles = [tuple(tri.vertices) for tri in node.data.loop_triangles]
    return positions,triangles


def geometry(names, evaluate=False):
    verts, faces, labels = [], [], []
    for name in names:
        positions, triangles = mesh(name,evaluate)
        faces.extend([tuple(i+len(verts) for i in tri) for tri in triangles])
        labels.extend([name]*len(triangles))
        verts.extend(positions)
    return BVHTree.FromPolygons(verts,faces,all_triangles=True),verts,faces,labels


def assess(target, shell, description, reject=True, verbose=False):
    a_av,a_p,a_f,a_names=target
    b_av,b_p,b_f,b_names=shell
    clash = a_av.overlap(b_av)
    if clash:
        groups = defaultdict(list)
        for id_a,id_b in clash:
            groups[a_names[id_a]+' to '+b_names[id_b]].extend([a_p[i] for i in a_f[id_a]])
        for name,points in groups.items():
            xyz = np.asarray(points)
            print('overlap', description, name, len(points)//3,
                  xyz.min(axis=0).round(1),xyz.max(axis=0).round(1))
        if reject:
            return False
    if not clash and verbose:
        location,_,index,d=min((b_av.find_nearest(p) for p in a_p),key=lambda q:q[3])
        print('clearance',description, b_names[index], round(d,2),tuple(round(i,1) for i in location))
    return True


def verify():
    static=[o.name for o in nodes['shell_head'].children if o.type=='MESH']
    moving=[o.name for o in nodes['visor'].children if o.type=='MESH']
    parts=['Face','Brow','Stubble']
    bpy.context.view_layer.update()
    fixed=geometry(static)
    ok=True
    faces=[]
    fast=os.getenv('GI_FAST')
    for jaw in ([0] if fast else [0,.45,1.0]):
        nodes['Face'].data.shape_keys.key_blocks['jawOpen'].value=jaw
        bpy.context.view_layer.update()
        person=geometry(parts,True)
        ok &= assess(person,fixed,f'jaw={jaw} / cradle',verbose=True)
        faces.append((jaw, person))
    for angle in ([0,.35,1,1.5,2.5,3.5] if fast else sorted([*range(0,91,5),.5,1.5,2.5,84])):
        nodes['visor'].rotation_euler.x=radians(-angle)
        bpy.context.view_layer.update()
        gate=geometry(moving)
        if os.getenv('GI_INTERFERENCE'):
            assess(fixed,gate,f'gate={angle} / structure',reject=False)
        for jaw,person in faces:
            ok &= assess(person,gate,f'jaw={jaw} / gate={angle}',verbose=angle in (0,15,45,70,90))
    print('fit', 'PASS' if ok else 'FAIL')
    assert ok


def portrait():
    import finish
    if os.getenv('GI_OPEN'):
        nodes['visor'].rotation_euler.x = radians(-float(os.environ['GI_OPEN']))
    finish.preview(os.environ['GI_VIEW'],root/'Niepotrzebne/mark')


if __name__ == '__main__':
    load_rig()
    if os.getenv('GI_VIEW'):
        portrait()
    else:
        verify()
