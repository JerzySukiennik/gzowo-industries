"""Architecture, launch door, acoustic baffles, stairs and service deck."""
from random import Random
from fabrication import *

R = Random(325)
GROUND = -.08
DARK="PowderCoat/242a2e"
CHAR="PowderCoat/393e43"
SILVER="MillFinish/b8c3c6"
TRIM="Bright/b8b3a5"
GAP="Ebonite/14171b"
LIGHT="MillFinish/ebe7d8"
BRASS="MillFinish/d7aa71"
RUBBER="Ebonite/1e2326"
STRIPE="PowderCoat/c98b39"
PALE="CastStone/fff9eb"


def ground():
    # A real hole in the slab keeps the inset service deck independent.
    outline=[(11.62,-2)]
    outline += [(11.62*cos(i*pi/84),11.62*sin(i*pi/84)-2) for i in range(1,85)]
    outline += [(-11.62,-2-8.55*i/24) for i in range(1,25)]
    outline += [(-11.62+23.24*i/62,-10.55) for i in range(1,63)]
    outline += [(11.62,-10.55+8.55*i/24) for i in range(1,24)]
    v=[]
    f=[]
    for i,(x,y) in enumerate(outline):
        a=atan2(y,x)
        v.extend([point(2.315,a,GROUND),(x,y,GROUND),(x,y,-.47)])
        k=i*3
        j=(k+3)%(3*len(outline))
        f.extend([(k,k+1,j+1,j),(k+1,k+2,j+2,j+1)])
    mesh("Floor",v,f)
    # Concealed undercroft and two embedded rows of approach lights.
    box(DARK,(0,-10.39,-.269),(23.15,.42,.34),.03)
    for x in (-2.47,2.47):
        for i in range(9):
            y=-2.46-.865*i
            box(CHAR,(x,y,-.081),(.083,.32,.014),.004)
            box(GAP,(x,y,-.074),(.067,.277,.009))
            for sy in (-.066,.066):
                box("Linen" if i%3 else "Service",(x,y+sy,-.068),(.024,.098,.008))
    for sign in (-1,1):
        for i in range(9):
            x=sign*(.88+.34*i)
            with local((x,-8.51,GROUND+.004),yaw=.355*sign):
                plate("PowderCoat/b8985f",(0,0,0),.108,.242,top=True)
    with local((0,-8.54,GROUND+.005),yaw=pi):
        legend(8,(0,0,0),1.46,.21,top=True,c="e2ca95")


def deck():
    # Pilot and pedestal mounts share a single reference height. Keep the deck surface
    # free of coplanar details. Each annulus has its own radius and all bolt heads,
    # engravings and LEDs have real depth even under a grazing camera.
    cylinder(GAP,(0,0,-.183),2.313,.164,160)
    cylinder("Grid/c7ced4",(0,0,-.048),.566,.096,112,.007)
    band(DARK,.569,.603,-.096,-.003,128,b=.004)
    band(SILVER,.606,.656,-.091,-.008,128,b=.005)
    band(GAP,.66,.846,-.096,-.033,144)
    band(TRIM,.667,.683,-.045,-.007,144,b=.003)
    band(SILVER,.804,.84,-.044,-.004,144,b=.004)

    def captive(radius,angle,top):
        x,y=xy(radius,angle)
        cylinder(GAP,(x,y,top),.0165,.008,12)
        cylinder(TRIM,(x,y,top+.0045),.009,.007,6)

    for i in range(12):
        a=(i+.5)*tau/12
        h=.182 if i in (2,3,8,9) else .201
        band("Opal" if h<.2 else "Service",.705,.787,-.039,-.012,13,a-h,a+h,b=.003)
        with local(yaw=a+pi/12):
            prism(CHAR,[(.689,-.041),(.796,-.045),(.796,.045),(.689,.041)],-.043,-.006)
            for x in (.718,.742,.766):
                box(GAP,(x,0,-.006),(.012,.057,.007))
            captive(.631,0,-.008)
    # Radial panels. The two robot mounts are completely flat across the broad tread.
    band(GAP,.851,2.273,-.094,-.054,160)
    for i in range(12):
        a=i*pi/6
        s,e=a-pi/12+.003,a+pi/12-.003
        band("MillFinish/"+R.choice(("777e83","777e83","7b8286","747b80")),.856,1.065,-.066,-.009,15,s,e,b=.005)
        band("Grid/e1e5e3",1.074,1.183,-.064,-.007,15,s,e,b=.005)
        band("MillFinish/"+R.choice(("92999d","92999d","8c949d","a1a5a5")),1.193,1.872,-.071,0,15,s,e,b=.007)
        band("MillFinish/717b82",1.879,1.933,-.059,-.011,15,s,e,b=.004)
        for t in (a-.195,a+.195):
            for r in (.909,1.905,2.156):
                captive(r,t,-.009 if r<1 else -.011)
        # Heat exchanger cassettes with an actual sunken slot, instead of dark
        # rectangles floating on a continuous metal cover.
        outer="MillFinish/535b62"
        band(outer,1.94,2.2,-.067,-.011,6,s,a-.119,b=.005)
        band(outer,1.94,2.2,-.067,-.011,6,a+.119,e,b=.005)
        band(outer,1.94,1.97,-.069,-.011,9,a-.119,a+.119,b=.005)
        band(outer,2.161,2.2,-.068,-.011,9,a-.119,a+.119,b=.005)
        with local(yaw=a):
            if i%3!=1:
                for j in range(8):
                    x=1.981+.022*j
                    box(CHAR,(x,0,-.039),(.012,.411-.008*abs(3-j),.052),.003)
            else:
                for side in (-1,1):
                    box(DARK,(2.06,.124*side,-.038),(.134,.207,.045),.009)
                    box("Pilot",(2.06,.124*side,-.014),(.015,.132,.007),.002)
            if i in (0,3,6,9):
                for j in range(5):box(STRIPE,(1.029,(j-2)*.034,-.009),(.029,.013,.008),yaw=.3)
            for t in (-.234,.234):
                with local(yaw=t):
                    box(GAP,(1.794,0,.0001),(.095,.021,.009),.003)
    # The outer light is sunk behind a machined lip. The lip sits inside the
    # hole in the slab, independent of both the service bay floor and trench.
    band(SILVER,2.207,2.268,-.078,-.004,180,b=.008)
    band(DARK,2.273,2.299,-.094,-.019,180,b=.004)
    band(GAP,2.301,2.312,-.109,-.067,180)
    for i in range(10):
        a=i*pi/5
        band("Opal",2.3,2.307,-.057,-.039,12,a-.126,a+.126)
    for a in (0,pi):
        with local(yaw=a):
            box(DARK,(0,-1.543,.001),(.619,.125,.007),.0025)
            legend(0,(0,-1.543,.0085),.557,.076,True,"f8ebd1")


def launch():
    # Outer wall runs, split by a nine-meter-wide flight slot.
    for sign in (-1,1):
        with local((sign*8.15,-10.12,0)):
            box("CastStone/eee5d9",(0,0,.224),(6.96,.59,.63),.046)
            box(DARK,(0,.022,.591),(6.92,.34,.114),.016)
            box("CastStone",(0,0,4.24),(6.98,.65,.944),.057)
            box(GAP,(0,0,3.737),(6.93,.36,.15),.015)
            plate("Laminated",(0,.001,2.16),6.89,3.12)
            for x in (-3.29,-1.645,0,1.645,3.29):
                box(CHAR,(x,0,2.17),(.051,.125,3.179),.009)
                box(TRIM,(x,.068,2.17),(.014,.019,3.14))
            box("Linen",(0,.194,.546),(6.57,.026,.016))
        with local((4.932*sign,-9.957,0)):
            box("CastStone",(.11*sign,-.04,2.33),(.911,1.0,4.83),.071)
            box(DARK,(-.103*sign,.44,2.232),(.639,.191,4.65),.027)
            box(TRIM,(-.334*sign,.545,2.23),(.025,.049,4.613),.008)
            box("MillFinish/999da0",(.092*sign,.559,2.21),(.166,.093,4.601),.009)
            for z in (.092,.85,1.6,2.37,3.14,3.91):
                box("PowderCoat/373b40",(-.109*sign,.565,z),(.306,.074,.331),.018)
                for k in (-1,1):
                    box("Signal",(-.110*sign,.605,z+.057*k),(.215,.018,.018))
                for k in (-1,1):
                    stem(TRIM,(-.221*sign,.593,z+k*.117),(-.221*sign,.614,z+k*.117),.018,6)
            for y in (-.297,.254):
                box(CHAR,(-.411*sign,y,2.165),(.082,.083,4.55),.009)
    box("CastStone",(0,-9.97,4.55),(9.48,.981,.395),.067)
    box(DARK,(0,-9.48,4.367),(9.26,.234,.176),.029)
    box("Service",(0,-9.35,4.337),(8.64,.018,.035))
    with parent("Door"),local((0,-10,0)):
        box(CHAR,(0,0,.279),(9.17,.23,.69),.027)
        box("PowderCoat/434b54",(0,0,3.945),(9.17,.193,.835),.027)
        for z in (.634,3.495):
            box(GAP,(0,0,z),(9.17,.223,.126),.011)
            box(SILVER,(0,.109,z),(9.09,.033,.036),.005)
        box(GAP,(0,0,-.043),(9.08,.348,.069),.014)
        for i in range(6):
            x=1.507*(i-2.5)
            box("MillFinish/697379",(x,.113,.273),(1.481,.077,.491),.022)
            box("MillFinish/626a71",(x,.117,3.971),(1.483,.075,.683),.023)
            for j in range(7):
                box(DARK,(x,.155,3.837+.051*j),(1.241,.013,.014))
            for side in (-1,1):
                for z in (.133,.43):
                    stem(TRIM,(x+side*.61,.147,z),(x+side*.61,.163,z),.023,8)
            box("Signal" if i in (0,5) else "Opal",(x,.153,.277),(.384,.025,.023),.006)
        for x in (-4.47,-2.729,2.729,4.47):
            box(DARK,(x,0,2.017),(.105,.18,2.91),.018)
            box(TRIM,(x,.091,2.015),(.019,.023,2.9))
        # A continuous view of the horizon through smoked safety glass.
        plate("Laminated",(0,0,2.04),9.134,2.93)
        with local((0,.166,3.99),yaw=pi):
            box(DARK,(0,.001,0),(2.683,.045,.396),.015)
            legend(1,(0,-.025,0),2.42,.303,c="e2d6c1")


def shell():
    # Concrete back wall. Panel joints remain legible across the whole arc.
    with local((0,-2,0)):
        for start,end in ((0,11*pi/20),(13*pi/20,pi)):
            band(DARK,11.629,11.877,-.31,4.96,65,start,end)
            band(CHAR,11.385,11.54,-.092,.075,69,start,end)
            band(TRIM,11.402,11.503,.076,.091,69,start,end)
        band(DARK,11.629,11.877,2.738,4.96,15,11*pi/20,13*pi/20)
        for i in range(20):
            a=pi*i/20+.00036
            b=pi*(i+1)/20-.00036
            band("CastStone/"+R.choice(("e7e2dc","f5ede7","eeebe7")),11.51,11.635,2.74 if i in (11,12) else -.11,4.93,7,a,b,b=.011)
        band("CastStone",9.878,11.59,3.548,4.953,126,0,pi,b=.108)
        band(DARK,9.892,10.192,3.398,3.571,126,0,pi)
        band(TRIM,9.891,10.183,3.379,3.399,126,0,pi)
        for start,end in ((0,1.687),(2.09,pi)):
            band("ShelfLamp",9.882,9.918,3.441,3.482,70,start,end)
        # Return fins. The timber grain changes direction across the outer soffit.
        for i in range(184):
            a=(i+.5)*pi/184
            with local(point(10.814,a,3.502),yaw=a):
                box("WhiteOak/"+R.choice(("ffede0","e4e6f4","d6cbbf","f6f7ee")),(0,0,0),(1.181,.126,.118))
        for i in range(18):
            a=(i+.5)*pi/18
            x,y=xy(10.548,a)
            cylinder(GAP,(x,y,3.415),.101,.099,16)
            cylinder("Linen",(x,y,3.362),.071,.013,16)
    # The outer ceiling follows the facade, leaving an actual recess for the center gantry.
    box("CastStone/ddd8cd",(0,-6.27,4.916),(23.38,8.6,.362),.039)
    with local((0,-2,0)):
        band("CastStone/ddd8cd",.16,11.66,4.745,5.095,96,0,pi)
        cylinder("CastStone/ddd8cd",(0,0,4.926),.166,.35,32)
    for sign in (-1,1):
        x=sign*11.52
        box(PALE,(x,-6.06,.269),(.48,8.39,.709),.037)
        box(DARK,(x,-6.06,.68),(.424,8.39,.111),.007)
        box(PALE,(x,-6.06,4.194),(.575,8.39,1.125),.042)
        box(CHAR,(x,-6.06,3.608),(.349,8.39,.091),.012)
        box(TRIM,(x-sign*.161,-6.06,3.565),(.025,8.39,.021))
        with local((x,-6.06,2.11),yaw=-sign*pi/2):
            plate("Laminated",(0,0,0),8.424,2.89)
            for i in range(6):
                xx=(i-2.5)*1.62
                box(DARK,(xx,0,.05),(.048,.175,2.98),.006)
                box(TRIM,(xx,-.092,.05),(.021,.012,2.913))
        # Two long, raking struts, parted to expose their inner bronze spines.
        for sy in (-4.45,-8.67):
            with local((8.01*sign,sy,0),yaw=0 if sign==1 else pi):
                for side in (-1,1):
                    profile=[(-.343,-.111),(.287,-.109),(1.48,3.659),(1.816,4.743),(.68,4.752),(.55,4.178)]
                    prism("CastStone/e4e2dc",profile,side*.206-.13,side*.206+.13,axis=1)
                beam(BRASS,(.003,0,-.06),(1.133,0,4.713),.183,.213)
                beam("Cove",(-.301,0,.037),(.576,0,4.068),.035,.119)
                box(DARK,(0,0,.061),(.803,.789,.267),.026)
                box("MillFinish/989289",(0,0,.211),(.782,.779,.059),.011)
        # Side ceiling beams with integrated uplight.
        box(PALE,(sign*9.772,-6.037,4.056),(1.725,8.103,1.383),.081)
        box(DARK,(sign*9.673,-6.037,3.327),(1.389,8.103,.1),.027)
        box("Linen",(sign*9.265,-6.037,3.282),(.034,7.89,.019))
        box("Linen",(sign*10.023,-6.037,3.282),(.034,7.89,.019))


def ceiling():
    # Crown rail. A split structural drum carries the transverse service crane.
    cylinder("Ebonite/20262b",(0,0,4.628),4.101,.227,108)
    band("CastStone/d8cbb7",4.052,4.797,3.934,4.817,154,b=.091)
    band("WhiteOak",4.253,4.67,3.891,3.963,152)
    band(DARK,4.053,4.237,3.862,4.007,140,b=.017)
    band(TRIM,4.035,4.076,3.857,3.949,140,b=.012)
    band("Cove",4.703,4.726,3.945,3.969,144)
    band("Service",4.139,4.188,3.854,3.869,152)
    band(DARK,3.722,3.985,4.07,4.553,128,b=.032)
    band("MillFinish/747d84",3.662,3.87,4.053,4.116,128,b=.018)
    band(GAP,2.647,3.721,4.379,4.617,126)
    for i in range(32):
        a=tau*i/32
        with local((0,0,0),yaw=a):
            box(CHAR,(3.191,0,4.337),(1.148,.067,.153),.016)
            if i%2==0:
                box(SILVER,(3.697,0,4.167),(.076,.124,.216),.016)
                cylinder(GAP,(3.417,0,4.218),.156,.15,16,.014)
                cylinder("Linen" if i%4==0 else "Service",(3.417,0,4.137),.112,.024,16)
        if i%2==0:
            band("Opal",3.121,3.198,4.21,4.25,8,a+.035,a+tau/16-.035)
    for x in (-1.75,1.75):
        box(CHAR,(x,0,4.356),(.198,5.491,.274),.022)
        box(SILVER,(x,0,4.218),(.233,5.49,.045),.009)
        for sign in (-1,1):
            box(GAP,(x+sign*.058,0,4.193),(.035,5.47,.012))
    for y in (-1.49,1.49):
        box(CHAR,(0,y,4.021),(3.926,.295,.221),.026)
        for i in (-1,1):
            box("MillFinish/72767b",(1.705*i,y,4.084),(.44,.532,.212),.035)
            box(TRIM,(1.705*i,y,3.98),(.365,.423,.052),.009)
        for j in range(4):
            box("Service",((j-1.5)*.686,y,3.91),(.651,.142,.017))
    for i in range(8):
        a=tau*i/8
        with local((0,0,0),yaw=a):
            # Tracks diminish into the shadows behind the main architecture.
            box(DARK,(6.582,0,4.58),(4.06,.089,.256),.011)
            for d in (5.148,6.608):
                cylinder(GAP,(d,0,4.336),.122,.245,16,.013)
                cylinder("Linen",(d,0,4.215),.087,.026,16)
    # Linear warm coves cross the launch axis without entering its clear height.
    for y in (-6.22,-7.95):
        box(CHAR,(0,y,4.594),(16.2,.214,.276),.023)
        for i in range(8):
            box("Linen",((i-3.5)*1.991,y,4.452),(1.927,.072,.026))


def staircase():
    with local((0,-2,0)):
        band(DARK,11.297,11.49,-.079,3.545,38,1.119,11*pi/20)
        band(DARK,11.297,11.49,2.69,3.545,18,11*pi/20,2.043)
    # Book-matched slats behind the access stair.
    for i in range(84):
        a=(i-42.5)*.0106
        with arcpos(11.221,a):
            tone=R.choice(("fbf1dc","fcf7f0","d6d3ce","e7e1d9","d5c9b8","f1dfd0"))
            if a < -pi/20:
                box("WhiteOak/"+tone,(0,0,3.109),(.099,.209,.693),.004)
            else:
                box("WhiteOak/"+tone,(0,0,1.683),(.099,.209,3.546),.004)
    with local((0,-2,0)):
        band("ShelfLamp",11.078,11.206,3.308,3.367,33,1.136,1.701)
        band(DARK,11.038,11.247,3.356,3.485,42,1.111,2.04,b=.017)
    for x in (-.413,1.25,2.88):
        y=sqrt(11.026**2-x*x)-2
        cylinder(DARK,(x,y,-.028),.13,.098,18,.006)
        cylinder("Cove",(x,y,.024),.08,.016,16)
    instrument_room()
    with local((1.098,0,0)):
        steps()


def instrument_room():
    # A two-bay opening in the circular retaining wall. Recessed racks add
    # a second depth plane behind the suit and a narrow beam on the floor.
    with arcpos(11.418,-pi/10):
        box("Floor",(0,1.384,-.14),(3.88,2.874,.124))
        box(DARK,(0,1.08,2.787),(4.13,3.38,.21),.029)
        box("CastStone/88827c",(0,2.71,1.342),(3.914,.144,2.859),.03)
        for side in (-1,1):
            box("CastStone/b3aeaa",(1.776*side,1.034,1.317),(.244,3.089,2.829),.032)
            box(CHAR,(1.681*side,-.491,1.33),(.163,.22,2.819),.018)
            box(TRIM,(1.581*side,-.386,1.31),(.036,.246,2.769),.006)
            box("WhiteOak",(1.754*side,-.613,1.316),(.288,.072,2.762),.008)
            for x in (-.71,.71):
                box(TRIM,(side*.826+x,2.074,1.297),(.033,.062,2.612),.006)
            for i,z in enumerate((.129,.827,1.395,1.994,2.481)):
                box(CHAR,(side*.814,2.298,z),(1.552,.529,.069),.008)
                if i in (2,4):box("ShelfLamp",(side*.841,2.207,z-.046),(1.27,.065,.018),.003)
                if i==4:continue
                for j in range(4):
                    if (i+j+side)%5==0: continue
                    x=side*.814+(j-1.5)*.352
                    h=(.253,.327,.15,.197)[(i+j+side)%4]
                    k=[DARK,"MillFinish/686c6c","PowderCoat/475662","PowderCoat/8d5934"][(i*j+side)%4]
                    box(k,(x,2.312,z+.036+h*.5),(.326,.419,h),.014)
                    box(TRIM,(x,2.10,z+h*.47),(.164,.019,.041),.004)
                    box(GAP,(x,2.087,z+h*.47),(.123,.018,.024),.003)
        box("Screens",(1.483,.527,1.575),(.246,.364,.474),.012)
        for i in range(4):
            box("Pilot",(-1.593,.203,.984+.064*i),(.017,.041,.013))
        tube(STRIPE,[(-1.446,1.985,.702),(-1.325,1.152,-.06),(-.859,.872,-.06),(-.79,1.083,-.06),(-1.223,2.25,-.06)],.014,9,5)


def steps():
    # Cast stringer with luminous treads. The first landing is under the circular gallery.
    dx=.293
    dz=.145
    sx=-3.16
    sy=6.265
    count=17
    ex=sx+dx*count
    for side in (-1,1):
        y=sy+side*.48
        prism("PowderCoat/353536",[(sx-.115,GROUND),(sx+.343,GROUND),(ex+.02,GROUND+dz*count-.235),(ex+.021,GROUND+dz*count-.089),(sx-.115,GROUND+.019)],y-.065,y+.065,axis=1)
    for i in range(count):
        x=sx+dx*i
        z=GROUND+dz*(i+1)
        box("WhiteOak/eeece1",(x,sy,z-.043),(.323,1.479,.087),.008)
        box(CHAR,(x,sy,z-.103),(.249,1.328,.038),.004)
        box("Linen",(x-.072,sy-.691,z-.099),(.141,.018,.025))
        if i%3==0:
            for side in (-1,1):
                box(SILVER,(x+.061,sy+.708*side,z+.081),(.037,.045,.231),.005)
    z0=GROUND+.086
    z1=z0+dz*count
    for side in (-1,1):
        y=sy+.709*side
        for i in range(4):
            u=i/4+.001
            v=(i+1)/4-.001
            a=sx+u*(ex-sx)-.095
            b=sx+v*(ex-sx)-.095
            za=z0+u*(z1-z0)
            zb=z0+v*(z1-z0)
            quad("Laminated",(a,y,za),(b,y,zb),(b,y,zb+.935),(a,y,za+.935))
            stem(TRIM,(a,y,za+.928),(b,y,zb+.928),.017,10)
        stem("WhiteOak",(sx-.189,y,z0+.926),(ex+.068,y,z1+1.037),.031,14)
    # Upper landing and pocket doors, independent of the back wall.
    z=GROUND+dz*count
    box("CastStone",(2.692,6.418,z-.17),(2.018,1.973,.331),.065)
    box(DARK,(2.692,6.418,z-.031),(2.036,1.987,.045),.013)
    box("WhiteOak",(2.723,6.422,z+.001),(1.958,1.944,.034),.006)
    box("CastStone/ecd9c5",(3.389,6.376,1.054),(.47,1.783,2.33),.065)
    for side in (-1,1):
        y=sy+.708*side
        quad("Laminated",(ex-.099,y,z+.035),(3.655,y,z+.035),(3.655,y,z+1.02),(ex-.099,y,z+1.02))
        stem("WhiteOak",(ex-.096,y,z+1.032),(3.704,y,z+1.032),.029,12)
    box(DARK,(3.722,6.252,3.477),(.131,1.788,2.592),.039)
    for i in (-1,1):
        box("MillFinish/53585d",(3.655,6.26+i*.344,3.493),(.087,.676,1.975),.021)
        box("Opal",(3.593,6.26+i*.704,3.496),(.026,.028,1.768))
    # Lower stair landing, with a matte core and one thin handrail extending into the workshop.
    box("CastStone",(-3.51,6.31,-.018),(.422,1.832,.128),.022)
    box(DARK,(-3.798,6.261,.037),(.164,1.919,.225),.024)


def build():
    ground()
    deck()
    launch()
    shell()
    # Keep the outbound corridor above 4 m even under the crane housings.
    with local(matrix=Matrix.Translation((0,0,.958)) @ Matrix.Diagonal((1,1,.8,1))):
        ceiling()
    staircase()
