"""Small machine shop, cooling manifolds and propulsion test stand."""
from math import hypot
from random import Random
from fabrication import *
from architecture import GROUND,DARK,CHAR,SILVER,TRIM,GAP,LIGHT,BRASS,RUBBER,STRIPE,PALE
from bench import caster, drawerbank, display, fastener, FIRE, ALU, JADE, CABLE, MILK

R=Random(153)
OAT="PowderCoat/b2b3a5"
IRON="MillFinish/878782"
MINE="PowderCoat/354352"
INK="PowderCoat/2b3135"
SAGE="PowderCoat/79867e"
PLUM="PowderCoat/73332b"
FLEX="Ebonite/202224"
BRONZE="MillFinish/af7747"


def meter(p,r=.076,angle=.75):
    with local(p,pitch=pi/2):
        cylinder(SILVER,(0,0,.013),r,.034,20,.003)
        cylinder("Ceramic/e5dec8",(0,0,.031),r*.833,.007,18)
        for i in range(9):
            with local(yaw=-.48+i*.518):
                box(CHAR,(r*.707,0,.035),(r*.147,r*.05,.004))
        with local(yaw=angle):
            box(FIRE,(r*.19,0,.036),(r*.985,r*.062,.007))
        cylinder(GAP,(0,0,.042),r*.132,.009,10)


def paddles(p,n=4,step=.059):
    with local(p):
        for i in range(n):
            x=(i-(n-1)*.5)*step
            stem(GAP,(x,.006,0),(x,-.013,0),.021,12)
            stem(("Opal","Pilot",FIRE,CHAR)[i%4],(x,-.011,0),(x,-.019,0),.014,12)


def louvers(p,w,h,n):
    with local(p):
        box(GAP,(0,0,0),(w,.026,h),.005)
        for i in range(n):
            z=-h*.5+h*(i+.5)/n
            with local((0,-.015,z),pitch=-.295):
                box(INK,(0,0,0),(w*.95,.023,.55*h/n))


def power_station():
    # Porcelain switch bank and conduit routed to the soffit.
    for i in range(4):
        x=-.234+.146*i
        tube(FLEX if i==0 else IRON,[(x,0,2.117),(x,.074,2.525),(x-.137,.154,2.728),(x-.137,.188,3.407)],.021,8,3)
    box(IRON,(0,.022,2.639),(.758,.112,.083),.012)
    box(GAP,(0,0,.091),(.824,.431,.198),.016)
    box(OAT,(0,0,1.237),(.891,.549,2.238),.041)
    for i in range(2):
        z=.699+1.079*i
        box(SAGE,(0,-.27,z),(.809,.077,1.059),.017)
        box("PowderCoat/8f9b94",(-.053,-.308,z),(.667,.027,.968),.007)
        box(CHAR,(.317,-.321,z+.079),(.047,.036,.204),.005)
        box(ALU,(.323,-.339,z+.112),(.035,.045,.089),.004)
        for side in (-1,1):
            box(CHAR,(-.397,-.302,z+side*.31),(.039,.039,.127),.004)
    louvers((-.037,-.331,.543),.522,.297,8)
    box(DARK,(-.058,-.323,1.794),(.552,.065,.406),.016)
    with local((-.058,-.364,1.825)):
        display(2,.337)
    paddles((-.085,-.361,1.64),5)
    legend(11,(-.063,-.328,2.153),.529,.074)
    box(STRIPE,(.094,-.325,1.362),(.261,.016,.034))
    for j in range(4):
        box(CHAR,(-.003+j*.063,-.335,1.362),(.018,.012,.029))
    for side in (-1,1):
        tube(FLEX,[(.432,side*.1,.796),(.546,side*.1,.664),(.487,side*.13,.132),(.392,side*.14,.021)],.014,7,3)


def spindle_mill():
    # Two-axis machining cell. All moving elements are parked inside the main chamber.
    box(GAP,(0,0,.128),(1.758,1.246,.258),.037)
    box(MINE,(0,0,.464),(1.938,1.375,.634),.049)
    box("MillFinish/939d9d",(0,0,.774),(1.972,1.437,.119),.015)
    for s in (-1,1):
        box(CHAR,(s*.461,-.684,.456),(.878,.069,.502),.014)
        louvers((s*.479,-.721,.435),.657,.221,8)
        box(SILVER,(s*.457,-.729,.625),(.41,.049,.034),.006)
        box("PowderCoat/7e847e",(s*.891,.078,1.59),(.162,1.197,1.683),.034)
        box(MINE,(s*.883,-.519,1.448),(.197,.249,1.354),.014)
        box(STRIPE,(s*.848,-.654,1.321),(.052,.031,.968),.007)
    box("PowderCoat/545b5c",(0,.577,1.507),(1.747,.192,1.517),.014)
    for i in range(11):
        box(IRON,(0,.451,.971+i*.104),(1.724,.063,.078))
    box(OAT,(0,0,2.281),(1.976,1.418,.375),.039)
    box(CHAR,(0,-.704,2.225),(1.795,.037,.141),.012)
    legend(2,(-.457,-.727,2.229),.758,.108)
    box("Service",(0,-.369,2.092),(1.378,.131,.039),.006)
    # Bellows and bearings on a sliding beam.
    for y in (-.177,.262):
        stem(ALU,(-.847,y,1.937),(.845,y,1.937),.038,12)
    box(IRON,(0,.238,1.913),(1.717,.292,.194),.028)
    for i in range(16):
        box(DARK,(-.717+i*.096,.068,1.921),(.071,.064,.209),.012)
    with local((.106,-.11,1.916)):
        box(MINE,(0,0,0),(.46,.521,.38),.036)
        for mat,z,r,h in ((SILVER,-.214,.169,.138),(ALU,-.322,.122,.119),(CHAR,-.391,.099,.074),(BRASS,-.442,.052,.054),(ALU,-.513,.025,.129)):
            cylinder(mat,(0,0,z),r,h,18,.007)
        for s in (-1,1):
            tube(MINE,[(.174*s,-.193,-.082),(.226*s,-.252,-.357),(.147*s,-.211,-.524),(.083*s,-.141,-.564)],.018,8,4)
            stem(FIRE,(.094*s,-.145,-.551),(.071*s,-.112,-.578),.023,8)
        paddles((.012,-.259,0),3)
    for s in (-1,1):
        box(IRON,(s*.424,-.072,.894),(.098,.995,.108),.018)
    box(CHAR,(0,-.076,.997),(1.191,.863,.145),.032)
    for i in range(8):
        box(SILVER,(0,-.456+i*.109,1.084),(1.159,.081,.043),.006)
    with local((.106,-.11,1.106)):
        cylinder(GAP,(0,0,.027),.293,.054,32,.005)
        cylinder(BRASS,(0,0,.081),.229,.075,36,.009)
        for i in range(15):
            with local(yaw=tau*i/15):
                prism(BRONZE,[(.041,-.013),(.158,.008),(.218,.045),(.209,.066),(.122,.032),(.044,.014)],.116,.165)
        cylinder(ALU,(0,0,.139),.046,.072,16,.007)
    # Roller door, handles, and side control pendant.
    for side in (-1,1):
        plate("Laminated",(side*.39,-.584,1.498),.781,1.259)
        box(IRON,(side*.039,-.594,1.446),(.026,.068,1.263))
        tube(ALU,[(side*.086,-.599,1.197),(side*.086,-.694,1.197),(side*.086,-.694,1.614),(side*.086,-.599,1.614)],.013,8)
    with local((.765,-.708,1.637),yaw=-.139):
        box(SAGE,(0,0,0),(.407,.229,.674),.019)
        with local((0,-.127,.106)):
            display(1,.329)
        for j in range(4):
            for i in range(6):
                box(CHAR if i<5 else STRIPE,((i-2.5)*.043,-.114,-.058-.046*j),(.037,.018,.036))
        stem(STRIPE,(.093,-.126,-.251),(.093,-.146,-.251),.059,16)
        stem(FIRE,(.093,-.141,-.251),(.093,-.181,-.251),.039,16)
    cylinder(DARK,(.706,.233,2.528),.046,.151,16)
    for i,c in enumerate(("Pilot","PowderCoat/d08d2f",FIRE)):
        cylinder(c,(.706,.233,2.611+i*.057),.053,.052,16,.005)
    tube(FLEX,[(-.771,.441,2.091),(-.932,.425,2.618),(-.714,.446,2.724),(.515,.435,2.673),(.627,.435,2.439)],.032,8,4)


def hand_tools():
    # A shallow pegboard. Individual sockets, drivers, insulated pliers and end wrenches.
    box(CHAR,(0,.031,0),(1.482,.099,.966),.012)
    box("Grid",(0,-.029,0),(1.42,.022,.911))
    for i in range(7):
        x=-.613+i*.089
        h=.159+.018*i
        stem(ALU,(x,-.072,.348),(x,-.072,.348-h),.011+.001*i,8)
        with local((x,-.072,.348),pitch=pi/2):
            band(ALU,.012+.001*i,.024+.001*i,-.012,.013,10)
        with local((x,-.072,.348-h),pitch=pi/2):
            band(ALU,.021+.001*i,.029+.001*i,-.011,.011,10,-.896,4.039)
    box(CHAR,(.359,-.066,.084),(.638,.086,.057))
    for i in range(7):
        x=.109+i*.082
        stem(ALU,(x,-.083,-.093),(x,-.083,.197),.009,8)
        stem(FIRE if i<3 else MINE,(x,-.082,.109),(x,-.082,.255+i*.012),.029,9,.006)
        stem(GAP,(x,-.082,.145),(x,-.082,.179),.03,9)
    for i in range(4):
        x=-.589+i*.146
        for sign in (-1,1):
            stem(FIRE if i%2 else STRIPE,(x+sign*.043,-.069,-.393),(x+sign*.009,-.071,-.201),.012,8)
            stem(TRIM,(x+sign*.009,-.071,-.207),(x-sign*.022,-.076,-.131),.009,6)
        stem(ALU,(x,-.058,-.194),(x,-.093,-.194),.028,9)
    for i in range(3):
        box(MINE if i else SAGE,(.109+i*.203,-.121,-.306),(.191,.183,.143),.008)
        box(ALU,(.109+i*.203,-.215,-.311),(.088,.014,.025))
        for j in range(3):
            cylinder(IRON,(.055+j*.043+i*.203,-.116,-.242),.017,.041+.017*j,8)


def parts_station():
    with local((0,0,.076)):
        drawerbank(1.46,.827,.813,6,FIRE)
    box(DARK,(0,0,.039),(1.396,.762,.084),.014)
    box("MillFinish/91999d",(0,-.03,.921),(1.504,.939,.067),.013)
    with local((0,.365,1.583)):
        hand_tools()
    for s in (-1,1):
        box(SAGE,(s*.368,.29,2.239),(.716,.443,.373),.016)
        box(TRIM,(s*.369,.056,2.153),(.302,.034,.027),.006)
    box("Linen",(0,.121,2.035),(1.377,.053,.025))
    # A vise, cut stock, two cans and the wrapped line of a soldering station.
    with local((-.396,-.248,.955),yaw=-.036):
        cylinder(CHAR,(0,0,.028),.137,.055,18,.006)
        box(MINE,(0,0,.119),(.142,.278,.171),.014)
        for s in (-1,1):
            box(MINE,(0,.062*s,.196),(.213,.079,.161),.013)
            box(IRON,(0,.061*s,.272),(.216,.066,.029))
        stem(SILVER,(0,0,.147),(0,-.227,.147),.035,12)
        stem(ALU,(-.103,-.211,.073),(.103,-.211,.222),.011,9)
    for x in (-.032,.073,.178):
        cylinder(R.choice((SILVER,DARK,STRIPE)),(x,.025,1.076),.041,.235,14,.004)
        cylinder(ALU,(x,.025,1.193),.026,.018,12)
    with local((.441,-.148,.954)):
        box(SAGE,(0,0,.113),(.281,.177,.223),.023)
        meter((-.029,-.084,.13),.067)
        tube(CABLE,[(.113,-.077,.151),(.167,-.159,.113),(.194,-.193,.009),(-.021,-.231,.012),(-.121,-.31,.012)],.006,6,3)


def cylinder_set():
    for s in (-1,1):
        x=s*.133
        cylinder(GAP,(x,0,.076),.126,.149,20,.009)
        cylinder(JADE if s==1 else BRONZE,(x,0,.773),.119,1.391,20,.041)
        cylinder(ALU,(x,0,1.479),.053,.083,16,.005)
        cylinder(BRASS,(x,0,1.531),.034,.061,12)
        for z in (.317,1.066):
            band(SILVER,.115,.126,z-.021,z+.021,18)
        with local((x,-.027,1.608)):
            meter((0,-.025,0),.052)
        tube(CABLE if s<0 else FIRE,[(x,-.043,1.519),(x-.063,-.154,1.173),(x*.733,-.185,.184),(.174*s,-.119,.043),(.251*s,.098,.413),(.246*s,.148,.722)],.011,8,4)
    box(CHAR,(0,.156,.736),(.463,.085,1.411),.011)
    box(IRON,(0,0,.014),(.544,.419,.038),.008)


def build():
    with arcpos(10.98,radians(28.42),GROUND):
        power_station()
    with arcpos(10.522,radians(36.53),GROUND):
        spindle_mill()
    with arcpos(10.81,radians(46.43),GROUND):
        parts_station()
    with arcpos(10.562,radians(51.579),GROUND):
        cylinder_set()
