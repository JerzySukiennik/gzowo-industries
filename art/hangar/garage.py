"""Roadster display under the glazed inspection hood."""
import bpy
from fabrication import *
from architecture import GROUND, DARK, CHAR, SILVER, TRIM, GAP, BRASS
from bench import caster, drawerbank, display, FIRE, ALU, CABLE
from machinery import hand_tools, SAGE, MINE, IRON, STRIPE

CAR_CENTER=(-5.65,3.28,GROUND)
CAR_HEADING=-.158


def mount_vehicle(root):
    """Import the owner's Ano White Roadster at its native metric scale."""
    src=BASE/"art"/"source"/"roadster.glb"
    bpy.ops.import_scene.gltf(filepath=str(src))
    car=bpy.data.objects["Roadster"]
    car.parent=root
    car.location=CAR_CENTER
    car.rotation_mode="XYZ"
    car.rotation_euler[2]=pi/2+CAR_HEADING
    # Preserve the white pigment, glass, running lights and all original mesh normals.
    paint=bpy.data.materials["RS_Ano_White"].node_tree.nodes["Principled BSDF"]
    paint.inputs["Coat Weight"].default_value=.79
    paint.inputs["Coat Roughness"].default_value=.137


def gallery():
    # Raking, frosted inspection light behind the car, with a folded concrete hood.
    with arcpos(10.785,radians(-43)):
        box("CastStone/dfd9cf",(0,.071,1.606),(6.36,.562,3.376),.076)
        box(DARK,(0,-.249,1.975),(5.864,.129,1.901),.035)
        with local((0,-.412,1.946),pitch=.245):
            box(CHAR,(0,.032,0),(5.9,.079,1.577),.026)
            for i in range(9):
                x=(i-4)*.626
                box("DiffuserWarm" if i in (2,3,7) else "Diffuser",(x,-.016,0),(.594,.039,1.416),.018)
                box(TRIM,(x+.302,-.048,.0),(.011,.043,1.434))
        box("CastStone",(0,-.558,2.903),(6.142,.657,.228),.042)
        box(DARK,(0,-.557,1.055),(5.89,.719,.174),.026)
        box(SILVER,(0,-.911,1.04),(5.759,.044,.059),.009)
        box(CHAR,(0,-.361,.469),(5.721,.321,.911),.027)
        box(GAP,(0,-.534,.584),(5.527,.036,.311),.009)
        for i in range(7):
            box(CHAR,(0,-.573,.459+i*.042),(5.486,.046,.012))
        for side in (-1,1):
            box("Cove",(side*2.913,-.553,1.832),(.027,.043,2.371))
            box(BRASS,(side*2.978,-.532,1.784),(.074,.224,2.541),.011)



def charging_post():
    box(GAP,(0,.051,.041),(.462,.343,.088),.014)
    box(CHAR,(0,.061,.705),(.407,.268,1.333),.033)
    box(SILVER,(0,.038,1.296),(.537,.308,.691),.062)
    box(DARK,(0,-.116,1.302),(.433,.063,.563),.027)
    box("Opal",(0,-.159,1.528),(.346,.026,.015))
    with local((0,-.155,1.353)):
        display(3,.344)
    legend(11,(0,-.165,1.121),.373,.056)
    # Braided cable loop and removable plug retained in a holster.
    with local((-.031,-.084,.932),pitch=pi/2):
        cylinder(GAP,(0,0,.043),.104,.126,16,.011)
        cylinder(SILVER,(0,0,.11),.093,.037,16,.004)
        for i in range(2):
            p=[]
            for j in range(29):
                t=j*tau/28
                p.append((.181*sin(t),-.253+.323*cos(t),.077-.045*i+.01*sin(2*t)))
            tube(CABLE,p,.018,8,loop=True)
    tube(CABLE,[(.099,-.209,.889),(.257,-.198,.777),(.296,-.143,.286),(.155,-.147,.125),(-.143,-.125,.132),(-.306,-.129,.473),(-.284,-.141,1.055)],.018,8,4)
    stem(DARK,(-.278,-.134,1.023),(-.282,-.135,1.216),.042,12,.006)
    stem(SILVER,(-.281,-.135,1.216),(-.226,-.025,1.265),.051,12,.004)
    for i in range(3):
        box("Pilot",(-.285,-.177,1.127+.019*i),(.022,.011,.008))
    tube(IRON,[(0,.146,.947),(0,.171,1.937),(.193,.194,2.095),(.192,.352,2.931)],.019,8,3)


def tire_stand():
    # A cantilever rack for two pairs of spare track tires.
    for s in (-1,1):
        for t in (-1,1):
            box(CHAR,(s*.763,t*.338,1.047),(.067,.071,2.088),.009)
            box(IRON,(s*.763,t*.338,.052),(.103,.109,.106),.01)
        beam(CHAR,(-.761,s*.337,.149),(.76,s*.337,1.738),.036,.016,.004) if s==1 else None
        box(CHAR,(s*.765,0,1.123),(.062,.783,.059),.009)
    for z in (.156,1.052):
        for s in (-1,1):
            stem(SILVER,(-.774,s*.21,z),(.774,s*.21,z),.033,12)
        for i in range(4):
            with local(((i-1.5)*.352,0,z+.334),roll=pi/2):
                profile=[(.248,-.121),(.287,-.142),(.341,-.137),(.367,-.102),(.371,.105),(.346,.139),(.287,.146),(.248,.119)]
                lathe("Ebonite/282b2d",profile,32,loop=True,smooth=True)
                for k in (-1,0,1):
                    band(GAP,.367,.372,k*.046-.006,k*.046+.006,32)
                if i==3:
                    band("Ebonite/515456",.264,.268,.124,.136,32)
                    band(CHAR,.309,.313,.13,.145,32)
    box("MillFinish/747d80",(0,0,2.101),(1.816,.859,.094),.023)
    box("Linen",(0,-.361,2.051),(1.481,.059,.028),.004)
    for i in range(3):
        with local((-.551+i*.551,0,2.155)):
            box(MINE if i else SAGE,(0,0,.144),(.509,.623,.276),.023)
            box(CHAR,(0,0,.286),(.521,.652,.045),.009)
            box(TRIM,(0,-.313,.115),(.17,.015,.029))


def rolling_chest():
    for s in (-1,1):
        for t in (-1,1):
            caster((s*.537,t*.264,0),.059,t*.25)
    with local((0,0,.141)):
        drawerbank(1.327,.699,.766,7,"PowderCoat/9a3e2f")
    box("WhiteOak/e5e2ce",(0,0,.948),(1.364,.751,.092),.012)
    with local((0,.242,1.542)):
        hand_tools()
    for s in (-1,1):
        box(CHAR,(s*.614,.293,1.468),(.052,.042,.977))
    box(CHAR,(0,.184,2.067),(1.527,.379,.087),.018)
    box("Linen",(0,.034,2.024),(1.366,.05,.021))
    tube(SILVER,[(-.647,-.275,.838),(-.762,-.275,.838),(-.762,.272,.838),(-.647,.272,.838)],.021,10)
    for j in range(5):
        h=.137+.043*(j%3)
        x=-.543+j*.106
        cylinder([STRIPE,CHAR,SILVER,FIRE,CHAR][j],(x,-.124,.995+h*.5),.041,h,14,.004)
        cylinder(ALU,(x,-.124,.995+h),.032,.024,12)
    box(MINE,(.338,-.124,1.049),(.432,.228,.105),.012)
    for i in range(8):
        cylinder(SILVER,(.162+i*.05,-.135,1.119),.021,.036,10,.003)
        cylinder(GAP,(.162+i*.05,-.135,1.139),.013,.005,6)
    for i in (-1,1):
        box(TRIM,(.339,-.16+i*.081,1.115),(.387,.016,.029))


def build():
    gallery()
    with arcpos(10.785,radians(-65.674),GROUND):
        charging_post()
    with arcpos(10.072,radians(-73.46),GROUND):
        rolling_chest()
    with arcpos(10.69,radians(-84.283),GROUND):
        tire_stand()
