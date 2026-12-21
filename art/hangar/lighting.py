"""Static practical lighting for Blender integration. Camera, settings and sky belong to the shot."""
import math
import bpy
from mathutils import Vector

COOL=(.54,.785,1.)
IVORY=(1.,.844,.621)
HONEY=(1.,.522,.224)
PALE=(.8,.913,1.)
PASTEL=(1.,.693,.441)
SALT=(.205,.513,1.)


def _fixture(name,p,target,watt,color,width,height=0,beam=0,blend=.62):
    name="GI_Bay_"+name
    ob=bpy.data.objects.get(name)
    if not ob:
        data=bpy.data.lights.new(name,"SPOT" if beam else "AREA")
        ob=bpy.data.objects.new(name,data)
        bpy.context.scene.collection.objects.link(ob)
    data=ob.data
    data.energy=watt
    data.color=color
    if beam:
        data.shadow_soft_size=width
        data.spot_size=math.radians(beam)
        data.spot_blend=blend
    else:
        data.shape="RECTANGLE"
        data.size=width
        data.size_y=height or width
    ob.location=p
    ob.rotation_euler=(Vector(target)-Vector(p)).to_track_quat("-Z","Y").to_euler()
    return ob


def setup():
    """Create or update the area and spot fixtures only. Does not touch the camera or world."""
    add=_fixture
    # Crane strips. Deliberately leave room for a shot-specific key, eye light and rim.
    add("Portico",(0,-1.47,3.83),(0,.3,.28),119.,PALE,2.88,.275)
    add("Dorsal",(0,1.47,3.83),(0,-.25,.84),144.,COOL,2.88,.285)
    # A broad dusk reflection is visible in the long glass facade.
    add("Ocean",(-2.87,-9.27,2.108),(0,.24,.8),255.,SALT,6.401,1.87)
    add("Threshold",(0,-9.107,4.168),(0,-8.05,.08),88.,PALE,6.574,.11)
    add("Runner",(.42,-5.988,4.263),(.25,-4.855,-.044),144.,IVORY,5.9,.215)
    for sign,side in ((-1,"West"),(1,"East")):
        add(side+"Day", (sign*10.91,-6.331,2.32),(sign*2.7,-2.14,.42),176.,SALT,4.41,1.718)
        add(side+"Pillar",(sign*7.63,-4.39,.308),(sign*8.34,-4.48,3.72),64.,HONEY,.123,beam=23,blend=.68)
        add(side+"Run",(sign*4.704,-7.583,4.197),(sign*4.79,-9.593,1.54),90.,IVORY,.118,beam=57)
    # Pools across the oak acoustic treatment.
    for i,x in enumerate((-.413,1.25,2.88)):
        y=math.sqrt(11.026**2-x*x)-2
        add("Oak"+str(i),(x,y,.089),(x*1.022,y+.205,1.901),45.,HONEY,.093,beam=31,blend=.86)
    add("OakCove",(-.4,8.52,3.203),(-.42,9.43,2.10),55.,PASTEL,5.67,.118)
    add("ServiceRoom",(-4.74,9.957,2.466),(-3.949,10.647,.7),25.,COOL,.61,.163)
    add("ServiceExit",(-3.62,9.84,2.416),(-2.116,5.72,.017),41.,SALT,1.35,.24)
    add("Stair",(-1.023,5.936,3.65),(-1.724,6.564,-.035),64.,IVORY,.221,beam=51)
    add("Landing",(1.345,5.763,4.161),(1.829,6.706,1.51),67.,PASTEL,.13,beam=42)
    # Car and service wing. Opposing strip shapes describe changing curvature in both clearcoats.
    add("CoupeKey",(-5.864,2.417,3.641),(-5.37,3.61,.3),62.,PALE,3.16,.45)
    add("CoupeProfile",(-6.07,5.442,2.681),(-5.771,3.379,1.045),48.,IVORY,3.961,.298)
    add("CoupeLow",(-3.389,1.514,1.269),(-5.54,3.348,.745),19.,COOL,.208,1.628)
    add("Garage",(-8.645,.439,3.279),(-8.547,-.22,.797),125.,IVORY,2.15,.394)
    # Bench island, machine shop and gallery.
    add("Counter",(4.392,3.687,3.47),(4.353,3.75,.673),143.,PALE,2.637,.376)
    add("ScreenReturn",(4.136,3.66,1.437),(3.3,2.1,1.013),12.,(.18,.607,1.),2.015,.423)
    add("PartsCart",(2.504,2.902,3.768),(2.512,3.104,.811),56.,IVORY,.117,beam=33)
    add("Fab",(6.243,5.101,2.466),(6.168,5.28,1.),78.,PALE,2.733,.194)
    add("Storage",(8.241,3.193,3.209),(8.669,3.21,.218),82.,COOL,.176,beam=58)
    add("Shop",(8.421,-3.577,3.14),(9.677,-2.45,.458),106.,PALE,1.823,.266)
    for i in range(4):
        t=math.radians(58+10*i)
        x,y=math.sin(t),math.cos(t)
        add("Gallery"+str(i),(x*10.096,y*10.096-2,2.965),(x*10.875,y*10.875-2,.428),46.,COOL,1.,.37)
