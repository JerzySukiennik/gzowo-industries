"""The active design island and its rolling teardown bench."""
from random import Random
from fabrication import *
from architecture import GROUND,DARK,CHAR,SILVER,TRIM,GAP,LIGHT,BRASS,RUBBER,STRIPE

R=Random(8823)
FIRE="PowderCoat/b44629"
MILK="Ceramic/e1dace"
ALU="Bright/e4e2e0"
LEATHER="Ebonite/79402d"
CABLE="Ebonite/191919"
JADE="PowderCoat/2b615e"
BLACK="Smoke/18242e"
WORKTOP=.814


def drawerbank(w,d,h,num,mat=CHAR):
    box(GAP,(0,0,h*.5),(w-.019,d-.063,h-.028),.008)
    for sign in (-1,1):
        box(mat,(sign*(w*.5-.015),0,h*.5),(.035,d,h),.005)
    for i in range(num):
        z=h/num*(i+.5)
        front=-d*.5
        box(mat,(0,front+.019,z),(w-.074,.045,h/num-.01),.006)
        box(GAP,(0,front-.005,z+.018),(w-.11,.016,.034))
        box(TRIM,(0,front-.022,z+.027),(w-.106,.027,.014),.003)
        box("PowderCoat/b7b09c",(-w*.26,front-.004,z-.026),(.086,.004,.014))
        if i==num-1:
            stem(ALU,(w*.285,front-.004,z-.025),(w*.285,front-.014,z-.025),.012,10)
    box(mat,(0,0,h-.006),(w,d,.013))
    box(DARK,(0,0,.012),(w,d,.022))


def caster(p,r=.051,ang=0):
    with local(p,yaw=ang):
        stem(RUBBER,(0,-r*.45,r),(0,r*.45,r),r,16,edge=.005)
        stem(SILVER,(0,-r*.57,r),(0,r*.57,r),r*.59,14)
        stem(CHAR,(0,-r*.72,r),(0,r*.72,r),r*.265,8)
        for side in (-1,1):
            box(CHAR,(r*.211,side*r*.525,r*1.72),(r*.601,r*.17,1.66*r),yaw=0)
        box(SILVER,(.18*r,0,r*2.39),(1.43*r,1.29*r,.27*r))


def display(i,width):
    height=width/1.6
    # Aluminum shell, bonded glass, a thin black mask and a single status pip.
    box(SILVER,(0,.012,0),(width+.024,.036,height+.024),.009)
    box(GAP,(0,-.006,0),(width+.018,.014,height+.017),.005)
    box(DARK,(0,.044,0),(width*.42,.053,height*.68),.018)
    plate("Screens",(0,-.0138,0),width,height,atlas=uvpatch(i,2,2,.002))
    box("Pilot",(width*.39,-.014,-height*.5-.005),(.018,.004,.0024))


def desktop():
    # A shallow radius makes space for elbows. Drawers anchor both ends.
    front=[(-1.703,-.429),(-1.632,-.551),(-1.294,-.551),(-1.112,-.51),(-.851,-.439)]
    for i in range(13):
        t=i/12
        front.append((-.855+t*1.71,-.339-.098*(t*2-1)**2))
    front.extend([(.975,-.473),(1.182,-.528),(1.376,-.55),(1.616,-.55),(1.716,-.458)])
    plan=front+[(1.716,.392),(1.662,.461),(1.386,.509),(-1.511,.509),(-1.642,.439),(-1.703,.375)]
    prism(DARK,plan,.682,.772)
    prism(TRIM,plan,.768,.803)
    prism("MillFinish/7b8182",plan,.803,WORKTOP)
    tube(ALU,[(x,y,WORKTOP-.004) for x,y in plan],.005,6,loop=True)
    for sign in (-1,1):
        with local((sign*1.214,-.036,.01)):
            box(RUBBER,(0,0,-.047),(.563,.673,.086),.013)
            drawerbank(.627,.781,.676,5,"PowderCoat/42494e")
            box("Linen",(0,-.401,.672),(.583,.013,.019))
        box(CHAR,(sign*.888,.014,.61),(.041,.867,.157),.018)
    # Back rail and one articulated support per arm. Lightly drooping cables.
    box(DARK,(0,.413,.48),(2.848,.123,.427),.014)
    box("Grid",(0,.347,.496),(1.906,.013,.291))
    for j in range(12):
        box(CHAR,((j-5.5)*.156,.335,.484),(.011,.027,.306))
    for i in (-1,0,1):
        x=.761*i
        y=.207-.144*abs(i)
        z=1.214-.022*abs(i)
        center=x-.088 if i>=0 else x+.099
        for radius,height,at,mat in ((.074,.024,WORKTOP+.013,CHAR),(.045,.054,WORKTOP+.04,ALU),(.018,.458,WORKTOP+.253,ALU),(.027,.069,z,DARK)):
            cylinder(mat,(center,.375,at),radius,height,20)
        stem(ALU,(center,.375,z),(x+.062,.269,z-.013),.018,12)
        stem(DARK,(x+.062,.269,z-.013),(x,y+.05,z),.029,12)
        cylinder(SILVER,(x+.062,.269,z-.013),.031,.076,16)
        with local((x,y,z),yaw=-i*.379,pitch=-.081):
            display((1,0,3)[i+1],.786 if i==0 else .719)
        for j in (-1,1):
            tube(CABLE,[(x+j*.033,y+.029,z-.05),(center+.079*j,.304,z-.181),(center+.077*j,.391,WORKTOP+.022),(center+.043*j,.439,WORKTOP+.012)],.006,6,4)
    # A low-profile keyboard, jog control and an independent annunciator tablet.
    with local((-.058,-.215,WORKTOP),yaw=-.064):
        box(TRIM,(0,0,.011),(.468,.164,.022),.009)
        box(DARK,(0,0,.021),(.457,.153,.012),.005)
        for row in range(5):
            for col in range(16):
                if row==0 and 4<=col<=10:continue
                code="Ebonite/2b2e31" if row else CHAR
                if row==4 and col==0:code=FIRE
                box(code,((col-7.5)*.0277,(row-2)*.0278,.033),(.025,.025,.011))
        box(RUBBER,(-.014,-.055,.033),(.19,.023,.011))
    with local((.373,-.246,WORKTOP)):
        box(GAP,(0,0,.005),(.193,.177,.01),.004)
        cylinder(CHAR,(0,0,.018),.059,.028,24,.005)
        cylinder("Pilot",(0,0,.032),.051,.004,24)
        cylinder(ALU,(0,0,.046),.048,.025,24,.004)
        cylinder(DARK,(0,0,.058),.036,.003,24)
    with local((-.597,-.23,WORKTOP+.049),yaw=.18,pitch=radians(75)):
        display(2,.292)
    # Recessed active pencil and touch strip.
    box("Smoke",(0,-.043,WORKTOP+.004),(.398,.048,.009),.004)
    for i in range(7):
        box("Opal" if i<4 else "Pilot",(-.167+i*.053,-.046,WORKTOP+.009),(.029,.006,.003))


def chair():
    # Swiveling task chair. Upholstered side bolsters tilt into the pressed shell.
    with local((.104,-.839,GROUND),yaw=-.409):
        for i in range(5):
            a=tau*i/5
            caster(point(.29,a,0),.032,a+1.22)
            beam(CHAR,point(.29,a,.081),point(.035,a,.143),.044,.031,.009)
        cylinder(DARK,(0,0,.247),.057,.26,20,.009)
        cylinder(ALU,(0,0,.408),.03,.187,18)
        cylinder(CHAR,(0,0,.5),.124,.059,22,.013)
        box(DARK,(0,.018,.524),(.458,.449,.057),.027)
        box(LEATHER,(0,.021,.576),(.451,.466,.084),.04)
        for side in (-1,1):
            with local((.203*side,.026,.598),roll=-side*.24):
                box("Ebonite/6c3826",(0,0,0),(.084,.442,.075),.032)
            stem(DARK,(.18*side,-.037,.501),(.255*side,-.023,.77),.017,10)
            box(CHAR,(.255*side,.002,.768),(.054,.227,.031),.014)
            box(LEATHER,(.255*side,.002,.798),(.064,.229,.038),.015)
        with local((0,-.244,.782),pitch=.188):
            box(CHAR,(0,0,0),(.445,.064,.502),.029)
            box("Ebonite/6f3a29",(0,.037,.029),(.457,.069,.478),.032)
            for i in range(5):
                box(LEATHER,(0,.078,.115-i*.064),(.389,.042,.053),.019)
            for side in (-1,1):
                beam(TRIM,(.161*side,-.036,-.205),(.173*side,-.036,.221),.026,.018,.005)
            box(CHAR,(0,-.034,-.142),(.333,.021,.144),.009)
            legend(9,(0,-.047,-.128),.189,.028,c="bdad93")
            tube(CHAR,[(-.102,0,.192),(-.102,-.007,.304),(.102,-.007,.304),(.102,0,.192)],.013,8)
            box(LEATHER,(0,.006,.334),(.301,.089,.129),.041)


def fastener(p,r=.011):
    cylinder(ALU,p,r,.009,8)
    cylinder(GAP,(p[0],p[1],p[2]+.005),r*.52,.0017,6)


def tools():
    # Open notebook, dimensioned sketches, loose probes and a used cup.
    with local((.742,-.281,WORKTOP),yaw=-.172):
        for j in range(4):
            box("Ceramic/e6dfca",(0,0,.004+j*.004),(.366,.258,.004),yaw=.023*j)
        box("WhiteOak/d1b498",(0,0,.023),(.308,.201,.008),.003)
        for s in (-1,1):
            with local((s*.075,0,.036),roll=-s*.036):
                box(MILK,(0,0,0),(.142,.195,.019),.002)
                for k in range(8):
                    box("PowderCoat/87928d",(.006,.069-.012*k,.0098),(.091+.016*sin(k*7),.0014,.0008))
                for i in range(3):
                    band("PowderCoat/3d6374",.012,.013,.0097,.0107,14) if not i and s==1 else None
        stem(FIRE,(-.099,-.059,.054),(.056,-.083,.058),.005,9)
        stem(ALU,(.056,-.083,.058),(.073,-.086,.059),.005,8)
    with local((1.038,-.243,WORKTOP)):
        cylinder(DARK,(0,0,.003),.061,.006,24)
        cylinder("Ceramic/d7d2c3",(0,0,.064),.041,.118,24,.005)
        cylinder("Ebonite/321a12",(0,0,.124),.034,.003,24)
        tube(MILK,[(.03,0,.091),(.067,0,.091),(.082,0,.061),(.069,0,.034),(.033,0,.035)],.007,8,3)
    with local((-1.087,-.227,WORKTOP)):
        cylinder("Laminated",(0,0,.068),.035,.134,24)
        band(ALU,.032,.036,.129,.135,24)
        cylinder(BRASS,(0,0,.006),.034,.012,24)
    with local((-1.271,-.099,WORKTOP)):
        cylinder(GAP,(0,0,.03),.058,.061,20,.006)
        cylinder("MillFinish/c06b43",(0,0,.148),.051,.193,24,.007)
        band(CHAR,.045,.054,.23,.269,24)
        cylinder(ALU,(0,0,.268),.046,.023,24,.004)
        cylinder(DARK,(0,0,.289),.036,.025,22)
        box("Pilot",(0,-.052,.212),(.023,.002,.003))
    # Calibration board and meter.
    with local((1.389,-.182,WORKTOP),yaw=.173):
        box(DARK,(0,0,.009),(.378,.414,.018),.007)
        box(JADE,(0,0,.026),(.231,.171,.014),.004)
        for k in range(8):
            box(GAP,((k%4-1.5)*.041,(k//4-.5)*.044,.041),(.032,.024,.016))
            for s in (-1,1):
                box(BRASS,((k%4-1.5)*.041,(k//4-.5)*.044+s*.014,.041),(.022,.007,.007))
        for k in range(10):
            cylinder(ALU,((k-4.5)*.018,.063,.045),.006,.026,8)
        for k in range(7):
            fastener((R.uniform(-.135,.119),R.uniform(-.183,-.106),.023),.007)
        for s in (-1,1):
            tube(FIRE if s==1 else CABLE,[(.087,.018*s,.041),(.138,.053*s,.089),(.169,.117*s,.039),(.12,.179*s,.033),(.096,.126*s,.039)],.004,6,4)
    # Adjustable task lamp. Double arm with tension spring and pivot pins.
    with local((-1.467,.153,WORKTOP),yaw=-.42):
        cylinder(DARK,(0,0,.022),.092,.039,18,.007)
        cylinder(SILVER,(0,0,.091),.036,.143,18)
        stem(SILVER,(0,0,.118),(-.094,0,.429),.014,12)
        for sign in (-1,1):
            beam(CHAR,(.016,sign*.028,.112),(-.094,sign*.028,.426),.024,.016,.005)
            beam(CHAR,(-.094,sign*.028,.426),(.173,sign*.028,.573),.024,.016,.005)
        for x,z in ((.006,.113),(-.094,.426),(.173,.573)):
            stem(TRIM,(x,-.047,z),(x,.047,z),.023,12)
        with local((.214,0,.526),roll=-.419):
            cylinder(DARK,(0,0,.039),.055,.077,18,.008)
            cylinder(FIRE,(0,0,.047),.056,.016,18)
            cylinder("Linen",(0,0,0),.044,.012,18)
        tube(CABLE,[(0,0,.025),(-.089,0,.062),(-.172,0,.37),(-.138,0,.481),(.138,0,.607),(.194,0,.564)],.006,6,3)


def rotor():
    # A disassembled side-jet on a portable cradle. The bellmouth points diagonally at the pad.
    for sign in (-1,1):
        box(DARK,(sign*.145,0,.032),(.056,.364,.064),.009)
        prism(SILVER,[(-.139,.043),(.139,.043),(.126,.142),(.08,.069),(-.089,.069),(-.122,.141)],sign*.145-.019,sign*.145+.019,axis=0)
    with local((0,0,.202),pitch=pi*.5,roll=.263):
        for z,r,h,mat in [(-.183,.133,.097,SILVER),(-.121,.158,.039,CHAR),(-.074,.162,.055,BRASS),
                          (.017,.145,.143,DARK),(.083,.175,.057,SILVER),(.117,.165,.029,CHAR),(.137,.165,.012,ALU)]:
            cylinder(mat,(0,0,z),r,h,30,.004)
        for i in range(14):
            with local((0,0,0),yaw=tau*i/14):
                box("MillFinish/928d80",(.149,0,.002),(.016,.023,.115),.004)
                box(BRASS,(.154,0,-.069),(.024,.024,.082),.004)
                fastener((.152,0,.148),.008)
        cylinder(BLACK,(0,0,.146),.139,.009,32)
        band(SILVER,.132,.147,.147,.19,32,b=.003)
        for i in range(12):
            with local(yaw=tau*i/12):
                prism(SILVER,[(.027,-.004),(.083,-.018),(.126,-.051),(.126,-.024),(.087,.004),(.036,.015)],.153,.164)
        cylinder(DARK,(0,0,.174),.048,.057,20,.008)
        cylinder("Pilot",(0,0,.203),.034,.003,20)
        cylinder(ALU,(0,0,.207),.024,.011,18,.003)
    for j in range(3):
        y=.084+j*.032
        tube((FIRE,CABLE,BRASS)[j],[(.086,y,.239),(.188,y,.273),(.231,y,.191),(.225,y-.011,.041),(.103,y-.024,.058)],.009,7,3)


def parts_cart():
    with local((2.249,3.14,GROUND),yaw=-.29):
        for dx in (-.431,.431):
            for dy in (-.26,.26):
                caster((dx,dy,0),.046,dy*4+.314)
                box(CHAR,(dx,dy,.481),(.046,.044,.748),.007)
                box(ALU,(dx,dy,.159),(.061,.061,.099),.005)
        for z in (.23,.817):
            box(CHAR,(0,0,z),(.978,.628,.057),.011)
            box(SILVER,(0,0,z+.029),(.961,.611,.013),.004)
            box(GAP,(0,0,z+.037),(.914,.568,.007))
        with local((.096,.037,.278)):
            drawerbank(.669,.442,.299,3,"PowderCoat/314452")
        tube(SILVER,[(-.434,-.26,.712),(-.535,-.26,.96),(-.535,.26,.96),(-.434,.26,.712)],.015,9)
        with local((-.091,.027,.856),yaw=-.369):
            rotor()
        with local((.302,.112,.856),yaw=.094):
            box(FIRE,(0,0,.029),(.208,.236,.055),.011)
            box(DARK,(0,0,.062),(.186,.21,.019),.006)
            plate("Screens",(0,0,.073),.153,.096,top=True,atlas=uvpatch(2,2,2))
            cylinder(ALU,(.051,-.079,.077),.02,.022,14,.004)
        with local((.34,-.151,.857)):
            box(ALU,(0,0,.009),(.242,.182,.018),.005)
            box(CHAR,(0,0,.016),(.222,.163,.012),.003)
            for i in range(7):
                fastener((.062*cos(i*1.77),.056*sin(i*1.76),.027),.011)
        with local((-.29,.028,.274)):
            band(SILVER,.143,.163,.003,.085,32,b=.003)
            for j in range(8):
                cylinder(BRASS,(.153*cos(j*pi/4),.153*sin(j*pi/4),.094),.009,.022,10)
        tube(FIRE,[(.291,.006,.903),(.486,-.16,.877),(.496,-.324,.747),(.362,-.424,.466),(.18,-.411,.604),(.104,-.331,.827),(-.02,-.169,.966)],.007,8,6)
        for i in range(2):
            y=-.042+i*.034
            stem(CHAR,(.184,y,.869),(.324,y,.869),.014,10)
            stem(ALU,(.324,y,.869),(.447,y,.869),.006,8)
            stem(FIRE,(.188,y,.869),(.211,y,.869),.016,10)
        tube(CABLE,[(.348,.104,.909),(.498,.137,.762),(.516,.196,.268),(.47,.222,.227),(.363,.259,.412)],.01,8,4)


def build():
    with local((4.4,3.83,0),yaw=-.55):
        desktop()
        chair()
        tools()
    parts_cart()
