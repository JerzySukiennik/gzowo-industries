"""Blender modeling primitives for the workshop. Author everything in meters."""
from pathlib import Path
from math import sin, cos, pi, tau, radians, atan2, sqrt
from functools import lru_cache
from contextlib import contextmanager
from itertools import product
from array import array
from collections import defaultdict
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

BASE = Path(__file__).resolve().parents[2]
QA = BASE / "Niepotrzebne" / "hangar"
MAPS = QA / "maps"
EXPORT = BASE / "public" / "models" / "hangar.glb"

# Default sRGB tint, roughness, metallic, tiled PBR set, tile width in m.
SURFACES = {
    "Floor":       ("ffffff", .207, .35, "basalt", 24),
    "CastStone":   ("efebe4", .59, .05, "form", 4.65),
    "WhiteOak":    ("ffffff", .39, .00, "timber", 1.22),
    "MillFinish":  ("c9d0d5", .27, .85, "steel", 1.06),
    "Grid":        ("ffffff", .36, .62, "drill", .45),
    "PowderCoat":  ("3e474b", .32, .45, None, 0),
    "Ebonite":     ("171b1e", .46, .10, None, 0),
    "Bright":      ("d4d7da", .175, .91, None, 0),
    "Ceramic":     ("d8d1c5", .26, .15, None, 0),
    "Coachwork":   ("bdc9ce", .188, .73, None, 0),
    "Smoke":       ("17222b", .108, .36, None, 0),
    "Laminated":   ("526778", .083, .61, None, 0),
    "Screens":     ("ffffff", .24, .24, "console", 1),
    "Decals":      ("ffffff", .4, .11, "legend", 1),
}
# Emissive powers are kept separate for runtime dimming.
LED = {
    "Diffuser": ("96b6c4", .34),
    "DiffuserWarm": ("f6c68b", .58),
    "ShelfLamp": ("eac797", 1.64),
    "Service": ("d6efff", 5.2),
    "Linen": ("ffe4b9", 4.1),
    "Opal": ("d0eaff", 1.65),
    "Cove": ("ffc17d", 3.65),
    "Signal": ("ff781b", 4.1),
    "Pilot": ("51d8ff", 3.8),
    "RedLamp": ("ff3018", 2.4),
}
for k,(colour,_) in LED.items():
    SURFACES[k]=(colour, .29, .00, None, 0)


@lru_cache(maxsize=256)
def srgb(code):
    return tuple(int(code[i:i+2],16)/255 for i in (0,2,4))


@lru_cache(maxsize=256)
def linear(code):
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in srgb(code))


def shade(code, k):
    return "".join("%02x" % max(0,min(255,round(v*k*255))) for v in srgb(code))


def create_material(key):
    colour, rough, metal, tex, _ = SURFACES[key]
    m=bpy.data.materials.new(name=key if key=="Floor" else "Bay_"+key)
    m.use_nodes=True
    m.use_backface_culling=key!="Laminated"
    m.diffuse_color=(*linear(colour),1.)
    nt=m.node_tree
    bs=nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metal
    bs.inputs["Base Color"].default_value=(1,1,1,1)
    def img(f, y, data=False):
        suffix=".png" if f=="legend" else ".jpg"
        p=MAPS/(f+suffix)
        if not p.exists(): raise FileNotFoundError(f"Run textures.py first: {p}")
        im=bpy.data.images.load(str(p),check_existing=True)
        im.name="Workshop_"+f
        if data:im.colorspace_settings.name="Non-Color"
        node=nt.nodes.new("ShaderNodeTexImage")
        node.image=im
        node.location=(-920,y)
        return node
    if tex:
        albedo=img(tex,480)
        nt.links.new(albedo.outputs["Color"],bs.inputs["Base Color"])
        if (MAPS/(tex+"_N.jpg")).exists():
            norm=img(tex+"_N",-430,True)
            bump=nt.nodes.new("ShaderNodeNormalMap")
            bump.location=(-370,-240)
            nt.links.new(norm.outputs["Color"],bump.inputs["Color"])
            nt.links.new(bump.outputs["Normal"],bs.inputs["Normal"])
        if (MAPS/(tex+"_MR.jpg")).exists():
            packed=img(tex+"_MR",30,True)
            separate=nt.nodes.new("ShaderNodeSeparateColor")
            separate.location=(-345,5)
            nt.links.new(packed.outputs["Color"],separate.inputs["Color"])
            nt.links.new(separate.outputs[1],bs.inputs["Roughness"])
            nt.links.new(separate.outputs[2],bs.inputs["Metallic"])
        if key=="Decals":
            m.blend_method="CLIP"
            nt.links.new(albedo.outputs["Alpha"],bs.inputs["Alpha"])
        elif key=="Screens":
            nt.links.new(albedo.outputs["Color"],bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value=1.65
    if key in LED:
        bs.inputs["Emission Color"].default_value=(*linear(colour),1.)
        bs.inputs["Emission Strength"].default_value=LED[key][1]
    if key=="Laminated":
        bs.inputs["Alpha"].default_value=.136
        m.surface_render_method="BLENDED"
    if key=="Coachwork":
        bs.inputs["Coat Weight"].default_value=.88
        bs.inputs["Coat Roughness"].default_value=.106
    # Active color is exported independently of image and BSDF sockets.
    return m


class Part:
    def __init__(self):
        self.vertices=[]
        self.faces=[]
        self.smooth=array('b')
        self.colors=array('f')
        self.uv=array('f')


DATA=defaultdict(Part)
FRAME=Matrix.Identity(4)
BRANCH=None
ROOTS={"Hangar":(0,0,0),"Door":(0,-10,0)}


def reset():
    global FRAME, BRANCH
    bpy.ops.wm.read_factory_settings(use_empty=True)
    DATA.clear()
    FRAME=Matrix.Identity(4)
    BRANCH="Hangar"


def basis_matrix(p=(0,0,0),yaw=0,pitch=0,roll=0):
    return Matrix.Translation(Vector(p)) @ Euler((pitch,roll,yaw),"XYZ").to_matrix().to_4x4()


@contextmanager
def local(p=(0,0,0),yaw=0,pitch=0,roll=0,matrix=None):
    global FRAME
    was=FRAME
    FRAME=FRAME @ (basis_matrix(p,yaw,pitch,roll) if matrix is None else matrix)
    try:yield
    finally:FRAME=was


@contextmanager
def parent(name):
    global BRANCH
    was=BRANCH
    BRANCH=name
    try:yield
    finally:BRANCH=was


def xy(radius,a):
    return radius*cos(a), radius*sin(a)


def point(r,a,z):
    return (*xy(r,a),z)


def arcpos(r,a,z=0):
    return local((r*sin(a), r*cos(a)-2, z), yaw=-a)


def mesh(mat, vertices, faces, smooth=False, uv=None, colors=None, uv_auto=True):
    """Append a mesh to the active material batch. UVs, when supplied, are per vertex."""
    key,_,c=mat.partition("/")
    c=c or SURFACES[key][0]
    part=DATA[BRANCH,key]
    start=len(part.vertices)
    v=[FRAME @ Vector(x) for x in vertices]
    part.vertices.extend(v)
    if colors is None:
        part.colors.extend((*linear(c),1.)*len(v))
    else:
        for col in colors: part.colors.extend((*linear(col),1.))
    scale=SURFACES[key][4]
    for i,face in enumerate(faces):
        part.faces.append(tuple(j+start for j in face))
        part.smooth.append(int(smooth if isinstance(smooth,bool) else smooth[i]))
        if not scale:continue
        if uv is not None:
            for j in face:part.uv.extend(uv[j])
        elif key=="Floor":
            for j in face:part.uv.extend((.5+v[j].x/24,.5+v[j].y/24))
        else:
            va,vb,vc=(v[j] for j in face[:3])
            nx,ny,nz=(vb-va).cross(vc-va)
            ax,ay,az=abs(nx),abs(ny),abs(nz)
            if az>max(ax,ay):
                a,b=(0,1)
            elif ax>ay:
                a,b=(1,2)
            else:
                a,b=(0,2)
            for j in face:part.uv.extend((v[j][a]/scale,v[j][b]/scale))


def quad(mat,a,b,c,d,uv=None,colors=None):
    mesh(mat,[a,b,c,d],[(0,1,2,3)],uv=uv,colors=colors)


def uvpatch(i,cols,rows,margin=.002):
    u0=(i%cols)/cols+margin
    u1=(i%cols+1)/cols-margin
    v1=1-(i//cols)/rows-margin
    v0=1-(i//cols+1)/rows+margin
    return [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]


def plate(mat,p,w,h,top=False,atlas=None):
    x,y,z=p
    u=w*.5
    v=h*.5
    if top:
        pts=[(x-u,y-v,z),(x+u,y-v,z),(x+u,y+v,z),(x-u,y+v,z)]
    else:
        pts=[(x-u,y,z-v),(x+u,y,z-v),(x+u,y,z+v),(x-u,y,z+v)]
    quad(mat,*pts,uv=atlas)


def legend(i,p,w,h,top=False,c="ffffff"):
    plate("Decals/"+c,p,w,h,top=top,atlas=uvpatch(i,2,8,.0006))


# Unit chamfered cuboid. Face order is precomputed once with outward winding.
@lru_cache(maxsize=2)
def cuboid(chamfer):
    points=[]
    faces=[]
    ids={}
    corners=list(product((-1,1),repeat=3))
    for signs in corners:
        for axis in (range(3) if chamfer else (0,)):
            ids[signs,axis]=len(points)
            points.append((signs,axis))
    def face(entries):
        ids_here=[ids[s,k if chamfer else 0] for s,k in entries]
        xyz=[Vector([s[j]*(1 if j==k or not chamfer else .74) for j in range(3)]) for s,k in entries]
        mid=sum(xyz,Vector())/len(xyz)
        z=mid.normalized()
        x=(xyz[0]-mid).normalized()
        y=z.cross(x).normalized()
        order=sorted(range(len(xyz)),key=lambda i:atan2((xyz[i]-mid).dot(y),(xyz[i]-mid).dot(x)))
        faces.append(tuple(ids_here[i] for i in order))
    for k in range(3):
        for sign in (-1,1):
            face([(s,k) for s in corners if s[k]==sign])
    if chamfer:
        for a,b in ((0,1),(0,2),(1,2)):
            for sa,sb in product((-1,1),repeat=2):
                face([(s,k) for s in corners if s[a]==sa and s[b]==sb for k in (a,b)])
        for s in corners:
            face([(s,k) for k in range(3)])
    return points,faces


def box(mat,p,dims,b=0,yaw=0):
    if yaw:
        with local(p,yaw):box(mat,(0,0,0),dims,b)
        return
    assert min(dims)>0,(mat,dims)
    b=min(min(dims)*.49,b)
    points,faces=cuboid(bool(b))
    h=tuple(d/2 for d in dims)
    verts=[tuple(p[j]+s[j]*(h[j]-(b if j!=k else 0.)) for j in range(3)) for s,k in points]
    mesh(mat,verts,faces)


def prism(mat,polygon,a,b,axis=2):
    """Extrude a 2D closed outline along Z, X or Y."""
    poly=list(polygon)
    if sum(u[0]*v[1]-v[0]*u[1] for u,v in zip(poly,poly[1:]+poly[:1]))<0:
        poly.reverse()
    def coord(x,y,z):
        return (x,y,z) if axis==2 else (z,x,y) if axis==0 else (x,z,y)
    v=[coord(x,y,z) for z in (a,b) for x,y in poly]
    n=len(poly)
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    f.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
    if axis==1:f=[tuple(reversed(face)) for face in f]
    mesh(mat,v,f)


def cylinder(mat,p,r,h,n=24,b=0):
    assert r>0 and h>0
    x,y,z=p
    b=min(b,h*.475,r*.45)
    profile=[(r-b,z-h/2),(r,z-h/2+b),(r,z+h/2-b),(r-b,z+h/2)] if b else [(r,z-h/2),(r,z+h/2)]
    cs=[xy(1,tau*i/n) for i in range(n)]
    v=[(x+t*ca,y+t*sa,u) for t,u in profile for ca,sa in cs]
    f=[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]
    for j in range(len(profile)-1):
        for i in range(n):
            a=j*n+i
            c=j*n+(i+1)%n
            f.append((a,c,c+n,a+n))
    sm=[False,False]+[(n>=10 and j==(1 if b else 0)) for j in range(len(profile)-1) for i in range(n)]
    mesh(mat,v,f,sm)


def lathe(mat,profile,n=48,start=0,end=tau,caps=True,smooth=False,loop=False):
    """Spin a CCW profile in radius/height. Hard or smoothly rounded cross sections."""
    closed=abs(end-start-tau)<.00001
    count=n if closed else n+1
    v=[]
    f=[]
    s=[]
    pr=list(profile)
    for i in range(count):
        a=start+(end-start)*i/n
        v.extend(point(r,a,z) for r,z in pr)
    w=len(pr)
    for i in range(n):
        vi=i*w
        vj=(i+1)%count*w
        for j in range(w if loop else w-1):
            k=(j+1)%w
            f.append((vi+j,vj+j,vj+k,vi+k))
            s.append(smooth or (n>9 and abs(pr[j][0]-pr[k][0])<.00001))
    if caps and not closed:
        f.extend([tuple(range(w)),tuple(reversed(range(len(v)-w,len(v))))])
        s.extend([False,False])
    mesh(mat,v,f,s)


def band(mat,ri,ro,bottom,top,n=80,start=0,end=tau,b=0):
    assert 0<ri<ro and top>bottom
    b=min((ro-ri)*.46,(top-bottom)*.46,b)
    if b:
        p=[(ro-b,bottom),(ro,bottom+b),(ro,top-b),(ro-b,top),(ri+b,top),(ri,top-b),(ri,bottom+b),(ri+b,bottom)]
    else:
        p=[(ro,bottom),(ro,top),(ri,top),(ri,bottom)]
    lathe(mat,p,n,start,end,loop=True)


def stem(mat,a,b,r,n=10,edge=0):
    a=Vector(a)
    b=Vector(b)
    m=Matrix.Translation((a+b)*.5) @ (b-a).to_track_quat("Z","Y").to_matrix().to_4x4()
    with local(matrix=m):
        cylinder(mat,(0,0,0),r,(b-a).length,n,edge)


def beam(mat,a,b,w,d,edge=0):
    a=Vector(a)
    b=Vector(b)
    m=Matrix.Translation((a+b)*.5) @ (b-a).to_track_quat("Z","Y").to_matrix().to_4x4()
    with local(matrix=m):
        box(mat,(0,0,0),(w,d,(b-a).length),edge)


def spline(points,subdiv=4):
    p=[Vector(x) for x in points]
    out=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]
        for j in range(subdiv):
            t=j/subdiv
            out.append(.5*(2*b + (-a+c)*t + (2*a-5*b+4*c-d)*t*t + (-a+3*b-3*c+d)*t*t*t))
    out.append(p[-1])
    return out


def tube(mat,path,r,n=8,subdiv=1,loop=False):
    pts=spline(path,subdiv) if subdiv>1 else [Vector(p) for p in path]
    v=[]
    f=[]
    x=None
    for i,p in enumerate(pts):
        tangent=(pts[(i+1)%len(pts) if loop else min(i+1,len(pts)-1)]-pts[i-1 if loop else max(i-1,0)]).normalized()
        if x is None:
            x=tangent.orthogonal().normalized()
        y=tangent.cross(x).normalized()
        x=y.cross(tangent).normalized()
        for j in range(n):
            ca,sa=xy(r,tau*j/n)
            v.append(p+x*ca+y*sa)
    for i in range(len(pts) if loop else len(pts)-1):
        for j in range(n):
            a=i*n+j
            b=i*n+(j+1)%n
            f.append((a,b,(b+n)%len(v),(a+n)%len(v)))
    mesh(mat,v,f,True)


def finish(mounts=None):
    roots={}
    for name,p in ROOTS.items():
        obj=bpy.data.objects.new(name,None)
        bpy.context.scene.collection.objects.link(obj)
        if name!="Hangar":
            obj.parent=roots["Hangar"]
        obj.location=p
        roots[name]=obj
    mats={k:create_material(k) for k in SURFACES if any(j==k for _,j in DATA)}
    for (branch,key),part in DATA.items():
        name=("Exit_" if branch=="Door" else "Shop_")+key
        geo=bpy.data.meshes.new(name)
        origin=Vector(ROOTS[branch])
        geo.from_pydata([v-origin for v in part.vertices],[],part.faces,shade_flat=False)
        geo.polygons.foreach_set("use_smooth",part.smooth)
        if part.uv:
            layer=geo.uv_layers.new(name="UVMap",do_init=False)
            layer.data.foreach_set("uv",part.uv)
        if key not in LED and key not in ("Floor","Screens","Laminated"):
            color=geo.color_attributes.new(name="Tint",type="BYTE_COLOR",domain="POINT")
            color.data.foreach_set("color",part.colors)
            geo.color_attributes.active_color=color
        elif key=="Laminated":
            mats[key].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*linear(SURFACES[key][0]),1.)
        # Blender cannot derive MikkTSpace tangents on non-triangular cap polygons.
        # Triangulate only n-gons to preserve the intended smooth normals across strips.
        if part.uv and any(len(f)>4 for f in part.faces):
            bm=bmesh.new()
            bm.from_mesh(geo)
            bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
            bm.to_mesh(geo)
            bm.free()
        geo.materials.append(mats[key])
        geo.update()
        obj=bpy.data.objects.new(name,geo)
        obj.parent=roots[branch]
        bpy.context.scene.collection.objects.link(obj)
        print(f"{name:26} {len(part.vertices):8} vertices, {sum(len(f)-2 for f in part.faces):8} triangles")
    if mounts: mounts(roots["Hangar"])
    bpy.context.view_layer.update()
    DATA.clear()
    temp=QA/"hangar.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(temp),export_format="GLB",export_animations=False,
        export_lights=False,export_cameras=False,export_vertex_color="ACTIVE",
        export_active_vertex_color_when_no_material=True,export_yup=True,export_apply=True,
        export_tangents=True,export_image_format="AUTO",export_jpeg_quality=94,export_copyright="Gzowo Industries")
    print(f"Workshop payload {temp.stat().st_size/1e6:.2f} MB")
    if temp.stat().st_size > 45_000_000:raise ValueError("Exceeded the 45 MB GLB ceiling")
    temp.replace(EXPORT)
