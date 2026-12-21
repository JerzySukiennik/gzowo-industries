"""A matched pair of rotary service manipulators uses two instances of this tool."""
import sys
from pathlib import Path
from math import sin, cos, tau, pi

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from toolkit import Mesh, PROJECT, material, empty, RX, export, reset, frame, area, environment
import bpy

reset()
carbon=material('Arm_Carbon','222933',.64,.32)
tire=material('Arm_Hose','0F161B',.12,.55)
paint=material('Arm_Enamel','E29429',.42,.235,coat=.71)
pale=material('Arm_Pearl','DCE2E2',.46,.22,coat=.58)
metal=material('Arm_Collar','A1AEBD',.95,.225)
copper=material('Arm_Spool','AC6041',.88,.27)
signal=material('Arm_Power','98EFFF',.4,.175,3.8)
root=empty('Manipulator')
base=empty('Plinth',parent=root)
boom=empty('Boom',(0,0,.42),base)
jib=empty('Jib',(0,0,1.10),boom)
wrist=empty('Wrist',(0,0,1.08),jib)


def screws(mesh,rad,n,z,r,anchor=0):
    for i in range(n):
        a=(i+.5)*tau/n
        x,y=rad*cos(a),rad*sin(a)
        if anchor:
            mesh.cyl(metal,(x,anchor,z+y),r,.008,RX,count=6,bevel=0)
            mesh.cyl(tire,(x,anchor+(-1 if anchor<0 else 1)*.004,z+y),r*.45,.001,RX,count=6,bevel=0)
        else:
            mesh.cyl(metal,(x,y,z),r,.012,count=6,bevel=.0005)
            mesh.cyl(tire,(x,y,z+.006),r*.51,.001,count=6,bevel=0)


def housing(g,z,r,d,cover,bolts=8):
    g.cyl(carbon,(0,0,z),r,d*2,RX,count=48,bevel=.006)
    for sign in (-1,1):
        for name,scale,h,width in [(metal,.935,0,.012),(cover,.881,.013,.022),
                                   (carbon,.752,.026,.008),(metal,.696,.033,.011),
                                   (tire,.512,.04,.008),(carbon,.437,.046,.017),
                                   (metal,.351,.056,.006),(copper,.268,.061,.006),
                                   (tire,.207,.064,.005)]:
            g.cyl(name,(0,sign*(d+h),z),r*scale,width,RX,count=32,bevel=.0011)
        screws(g,r*.608,bolts,z,min(.006,r*.055),sign*(d+.039))
        g.box(signal,(0,sign*(d+.067),z),(r*.22,.002,r*.062),.0008)
        g.box(pale,(-r*.797,sign*(d+.024),z+.003),(.011,.002,.005),.0005)


def column():
    g=Mesh(base)
    g.turn(carbon,(0,0,0),[(.271,-.012),(.273,.02),(.26,.041),(.233,.044),(.228,.087),(.214,.1),(.191,.153),(.174,.162)],count=56,bevel=.002)
    g.cyl(metal,(0,0,.013),.274,.013,count=56,bevel=.002)
    g.cyl(tire,(0,0,.097),.225,.014,count=48)
    g.cyl(paint,(0,0,.108),.222,.014,count=48)
    screws(g,.25,16,.045,.009)
    for z,r,h,m in [(.15,.199,.035,tire),(.17,.198,.013,metal),(.183,.197,.014,carbon),(.194,.196,.007,signal),(.212,.2,.027,carbon)]:
        g.cyl(m,(0,0,z),r,h,count=48,bevel=.002)
    for s in (-1,1):
        g.extrusion(paint,[(-.17,.216),(.164,.216),(.165,.291),(.124,.439),(.083,.498),(-.097,.49),(-.16,.33)],.068,(0,s*.105,0),.013,segments=3)
        g.extrusion(carbon,[(-.128,.237),(.119,.237),(.096,.29),(-.11,.29)],.006,(0,s*.138,0),.002)
        for i in range(9):g.box(metal,(-.087+i*.021,s*.142,.262),(.006,.005,.034),.0009,(0,.38,0))
    g.finish()


def links(link,length,r,end,mat,tag,upper=False):
    g=Mesh(link)
    housing(g,0,r,.138 if not upper else .109,mat)
    h=.092 if not upper else .067
    # Tapered cast arms surround the two harness channels.
    profile=[(-r*.58,.033),(r*.69,.046),(r*.85,.155),(r*.46,length-.129),
             (end*.6,length-.02),(-end*.75,length-.02),(-r*.97,length-.19),(-r*1.13,.195)]
    g.extrusion(carbon,profile,h*1.84,bevel=.014,segments=3)
    for s in (-1,1):
        offset=s*h*.926
        panel=[(-r*.91,.165),(-r*.75,.132),(r*.62,.155),(r*.73,.222),
               (r*.378,length-.095),(-r*.49,length-.069),(-r*.775,length-.194)]
        g.extrusion(mat,panel,.027,(0,offset,0),.008,segments=3)
        # Recessed load spine with an inner aluminium highlight.
        g.extrusion(carbon,[(-r*.774,.231),(-r*.524,.268),(-r*.465,length-.193),(-r*.64,length-.215)],
                    .005,(0,offset+s*.014,0),.002)
        g.rod(metal,(-r*.652,offset+s*.017,.28),(-r*.539,offset+s*.017,length-.237),.0028,10,0)
        for x,z in [(-r*.73,.192),(r*.513,.197),(-r*.606,length-.221),(r*.239,length-.157)]:
            g.cyl(carbon,(x,offset+s*.014,z),.005,.004,RX,6,0)
        pad=(0,offset+s*.013,length*.62)
        g.box(carbon,pad,(r*.82,.008,.176),.003,(0,.03,0))
        for i in range(6):
            g.box(metal,(-.001+i*.00065,pad[1]+s*.005,pad[2]-.056+i*.022),(r*.61,.006,.007),.0011,(0,.04,0))
        g.letters(carbon,(-.006,offset+s*.0141,.354),tag,.039,(pi/2,0,0 if s<0 else pi))
        g.box(tire,(-.006,offset+s*.014,.391),(.088,.0014,.006),.0003)
        for i in range(3):g.box(tire,(.028-i*.014,offset+s*.014,.315),(.007,.0014,.019),.0004,(0,.27,0))
        x=r*1.03
        a=(x,s*h*.62,.16)
        b=(x-.033,s*h*.62,length-.116)
        mid=(x-.021,s*h*.62,length*.63)
        g.rod(metal,a,b,.012)
        g.rod(carbon,a,mid,.025)
        g.rod(copper,(mid[0],mid[1],mid[2]-.017),mid,.027)
        g.box(carbon,b,(.093,.034,.057),.008)
        g.box(metal,a,(.073,.043,.037),.005)
        g.cyl(metal,(a[0],s*h*.89,a[2]),.014,.016,RX,16,.001)
        # Conduit leaves the housing and returns before the next hinge.
        g.tube(tire,[(.008,s*(h+.034),.118),(-r*1.3,s*(h+.062),.182),(-r*1.52,s*h*.87,.32),(-r*1.41,s*h*.72,length*.59),(-r*1.14,s*h*.564,length-.166),(-end*.48,s*h*.57,length-.086)],.014,6,2)
        g.tube(carbon,[(-r*.284,s*(h+.042),.091),(-r*1.35,s*(h+.069),.154),(-r*1.69,s*h*.73,.332),(-r*1.58,s*h*.63,length*.62),(-r*1.23,s*h*.456,length-.144),(-end*.48,s*h*.38,length-.067)],.0081,5,1)
        for z in (.45,length-.327):
            g.box(metal,(-r*1.326,s*h*.754,z),(.101,.044,.022),.005)
    for i in range(3):
        g.box(tire,(-.036,0,.22+i*.021),(.25 if not upper else .171,h*1.82,.007),.001)
    g.finish()


def gripper():
    g=Mesh(wrist)
    housing(g,0,.082,.07,pale,6)
    for z,r,h,m in [(.08,.063,.072,carbon),(.119,.067,.012,metal),(.129,.066,.007,signal),
                    (.14,.075,.015,tire),(.157,.069,.021,paint),(.176,.071,.019,carbon)]:
        g.cyl(m,(0,0,z),r,h,count=28,bevel=.002)
    g.box(metal,(0,0,.189),(.201,.078,.025),.006)
    g.box(carbon,(0,0,.195),(.192,.081,.017),.003)
    g.cyl(metal,(0,0,.212),.025,.034)
    g.cyl(tire,(0,0,.23),.019,.008)
    for s in (-1,1):
        g.tube(tire,[(.048*s,-.043,.05),(.083*s,-.086,.092),(.097*s,-.077,.158),(.069*s,-.034,.176)],.006)
        g.rod(copper,(s*.043,-.055,.084),(s*.071,-.042,.174),.004,10)
    g.finish()
    for s,name in [(-1,'JawA'),(1,'JawB')]:
        jaw=empty(name,(s*.068,0,.204),wrist)
        g=Mesh(jaw)
        g.box(carbon,(0,0,0),(.059,.073,.03),.005)
        for k in (-1,1):
            g.extrusion(metal,[(s*x,z) for x,z in [(-.022,0),(.009,-.003),(.029,.031),(.009,.087),(-.019,.087),(.002,.036)]],.018,(0,k*.021,0),.003)
            g.cyl(carbon,(0,k*.034,.014),.012,.013,RX,20)
            g.cyl(copper,(0,k*.041,.014),.005,.006,RX,12)
        g.box(tire,(-s*.005,0,.091),(.042,.077,.019),.004)
        for i in range(4):g.box(carbon,(-s*.005,(i-1.5)*.017,.1),(.04,.01,.004),.0007)
        g.finish()


column()
links(boom,1.1,.143,.119,paint,'GI.6')
links(jib,1.08,.114,.082,pale,'M.1',True)
gripper()
export('arm')
if '--preview' in sys.argv:
    environment()
    boom.rotation_euler.y=-.31
    jib.rotation_euler.y=1.81
    wrist.rotation_euler.y=.84
    cover=empty('Backdrop')
    q=Mesh(cover)
    q.box(carbon,(0,0,-.076),(12,12,.14),.006)
    q.finish()
    area('soft',(-2,-2,3.4),(0,0,.81),180,1.8,2.2,(.66,.84,1))
    area('strip',(1.5,.4,2.6),(0,0,1),240,.4,2.8,(1,.86,.61))
    frame(PROJECT/'Niepotrzebne/gantry/arm.png',(1.9,-4.2,2.03),(.22,0,.9),65,967,768,4)
