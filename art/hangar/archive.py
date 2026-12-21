"""Curved four-bay armory gallery with one stockroom socket per stand."""
from fabrication import *
from architecture import GROUND,DARK,CHAR,SILVER,TRIM,GAP,BRASS,PALE

STAND=10.607
SILL=.149
FIRST=58
COUNT=4
PITCH=10


def mount_sockets(root):
    # The suit library already faces -Y in Blender. No scale conversion is required.
    for i in range(COUNT):
        a=radians(FIRST+PITCH*i)
        obj=bpy.data.objects.new(f"Archive_{i+1:02d}",None)
        bpy.context.scene.collection.objects.link(obj)
        obj.parent=root
        obj.location=(STAND*sin(a),STAND*cos(a)-2,SILL)
        obj.rotation_euler[2]=-a
        obj.empty_display_size=.14


def stand(i):
    # The structural pad is flush to the mount origin. Recessed rings double as uplights.
    cylinder(DARK,(0,0,.055),.653,.07,48,.011)
    cylinder("MillFinish/82878a",(0,0,.087),.617,.058,48,.009)
    band("Opal",.529,.581,.108,.122,48,b=.004)
    cylinder("PowderCoat/535c5f",(0,0,.122),.514,.039,48,.008)
    cylinder("Grid/cbd8dc",(0,0,.144),.433,.01,48,.003)
    for s in (-1,1):
        for j in range(3):
            with local(yaw=s*(.47+.064*j)):
                box(BRASS,(0,-.483,.141),(.014,.054,.009))
        for k in (-1,1):
            box(GAP,(s*.574,k*.487,.048),(.122,.221,.039),.01)
            box(SILVER,(s*.574,k*.487,.062),(.082,.201,.026),.008)
    # A ribbed backing and retractable carriage. Keep the suit envelope clear in front.
    box(GAP,(0,.688,1.416),(1.916,.198,2.77),.038)
    for u in (-1,1):
        for j in range(12):
            z=.227+j*.208
            box("PowderCoat/353e41",(u*.589,.563,z),(.671,.093,.194),.009)
        box("PowderCoat/49535a",(u*.264,.516,1.391),(.032,.122,2.491),.008)
        box(TRIM,(u*.266,.45,1.448),(.018,.021,2.345))
        box("Service",(u*.8,.483,1.474),(.041,.032,2.206))
        box("Grid",(u*.389,.51,2.403),(.142,.044,.193))
        box(CHAR,(u*.16,.459,1.532),(.081,.138,1.889),.008)
        for z in (.485,1.054,1.618,2.18):
            box(SILVER,(u*.16,.374,z),(.11,.082,.093),.009)
    box("MillFinish/5a6062",(0,.512,1.457),(.318,.133,2.493),.016)
    box(GAP,(0,.429,1.381),(.086,.048,2.218))
    box(BRASS,(0,.398,1.524),(.021,.017,1.89))
    # Top light cassette. Crosswise lenses leave a dark, articulated center.
    box(CHAR,(0,.018,2.809),(1.753,1.41,.148),.024)
    box(SILVER,(0,.042,2.727),(1.538,.947,.036),.009)
    for j in range(3):
        box("Opal" if j==1 else "Service",(0,-.226+j*.257,2.702),(1.243,.153,.022),.005)
    for side in (-1,1):
        box("PowderCoat/5c666b",(side*.764,-.621,1.419),(.066,.082,2.677),.009)
        box(TRIM,(side*.783,-.67,1.41),(.017,.027,2.574))
        for z in (.283,2.452):
            box(DARK,(side*.754,-.682,z),(.109,.058,.176),.013)
            stem(TRIM,(side*.748,-.715,z),(side*.748,-.721,z),.023,8)
    # Bonded safety glazing, embedded sill ID and a flush latch.
    plate("Laminated",(0,-.644,1.425),1.526,2.687)
    box(DARK,(0,-.689,2.789),(1.651,.131,.215),.017)
    legend(i+4,(0,-.762,2.782),.93,.137,c="f7efe0")
    box("Pilot",(-.569,-.761,2.789),(.126,.021,.015),.003)
    box(CHAR,(0,-.694,.039),(1.598,.16,.096),.012)
    box("MillFinish/aaa38f",(0,-.784,.038),(1.366,.037,.036),.008)


def divider():
    # A flared cast partition separates adjacent mockups while keeping them side-lit.
    outline=[(-.791,.051),(.681,.051),(.721,2.931),(-.794,2.907),
             (-.798,2.713),(-.575,2.414),(-.552,.398),(-.791,.233)]
    prism(PALE,outline,-.066,.066,axis=0)
    box(SILVER,(0,-.761,1.42),(.093,.093,2.648),.016)
    box(CHAR,(0,-.817,1.427),(.067,.041,2.624),.008)
    for side in (-1,1):
        with local((side*.079,-.279,1.388)):
            # Use two profiles to give the lightbox a real edge on oblique views.
            profile=[(-.22,-.941),(-.12,-1.097),(.183,-1.097),(.206,1.09),
                     (-.117,1.09),(-.22,.943)]
            prism("Opal",profile,-.018,.018,axis=0)
            box("Service",(side*.016,-.181,0),(.025,.027,1.856),.005)


def build():
    hi=radians(90-FIRST+PITCH/2)
    lo=hi-radians(COUNT*PITCH)
    with local((0,-2,0)):
        band(CHAR,9.743,11.377,GROUND-.012,.041,36,lo,hi,b=.026)
        band(BRASS,9.725,9.768,-.042,-.018,36,lo,hi)
        band("CastStone/ede8e4",9.688,11.495,2.854,3.407,36,lo,hi,b=.047)
        band(DARK,9.717,9.818,2.815,2.902,36,lo,hi,b=.013)
        band("Cove",9.697,9.723,3.303,3.336,36,lo,hi)
    for i in range(COUNT):
        with arcpos(STAND,radians(FIRST+PITCH*i)):
            stand(i)
    for i in range(COUNT+1):
        with arcpos(STAND,radians(FIRST+PITCH*(i-.5))):
            divider()
