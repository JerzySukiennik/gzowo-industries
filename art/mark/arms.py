"""Articulated humeral drive, vented bracers and individual finger armour."""
from geometry import *


def build():
    for s, suffix in MIRRORS:
        sections = [
            (919,340,-5,37,44,43),(948,337,-3,42,49,47),
            (994,332,-3,46,53,52),(1056,324,-1,57,62,60),
            (1108,318,3,68,70,69),(1148,313,5,65,66,67),
            (1188,306,6,56,55,61),(1206,304,6,55,54,60),
            (1242,295,4,58,62,63),(1303,280,2,68,78,73),
            (1360,267,0,73,82,75),(1403,257,0,76,80,81),
            (1456,244,0,82,91,88),(1503,232,0,80,86,86),
            (1534,231,0,70,72,72),(1557,231,0,45,46,47),
            (1572,231,0,20,20,19)]
        form = loft([(z,s*x,y,w,a,b) for z,x,y,w,a,b in sections],.908)
        shoulder(s,suffix,form)
        arm(s,suffix,form)
        forearm(s,suffix,form)
        hand(s,suffix)


def shoulder(s,suffix,form):
    name = 'shell_shoulder_'+suffix
    ellipsoid('joint_shoulder_'+suffix,SU,(s*225,0,1492),(84,83,73),22,12)
    # Press a flat central deck into the cap with front and rear rolled
    # returns. The equipment seat retains its original position at v=.75.
    section = [V((d,h)) for d,h in [(-.968,-.135),(-1,.426),(-.923,.754),
               (-.736,.931),(-.448,.989),(0,1),(.448,.989),(.736,.931),
               (.923,.754),(1,.426),(.968,-.135)]]
    radii = [.33,.24,.21,.4,.47,.4,.21,.24,.33]
    deck = bent_line(section,5,radii).y

    def arch(u,v):
        x,z0,z1,width = curve([
            (0,185,1495,1553,76),(.16,202,1485,1570,90),
            (.4,247,1463,1574,102),(.595,284,1449,1571,100),
            (.69,301,1441,1557,94),(.75,311.2719,1437,1542.4277,88),
            (.855,329,1428,1513,70),(.93,337,1423,1480,51),
            (1,340,1420,1454,28)],v)
        d,h = bent_line(section,u*10,radii)
        z = mix(z0,z1,h/deck)
        shift = d*d * (8.5 - v*22)
        return V((s*(x+shift),width*d,z))
    panel(name, PAINT, arch, rail_samples(11,radii,2),
          [0,.064,.13,.2,.26,.34,.43,.52,.595,.63,.69,.75,.81,.855,.9,.95,1],
          hint=V((s*.48,0,1)),bevel=2.65,depth=12,cuts=3)
    # Continuous raked inset across the casting. Front and rear strips
    # taper to a common air scoop on the lateral face.
    inset(name,DK,arch,[(0,.02,.98,.168,.168,1.58),
                         (1,.022,.978,.193,.193,1.81)],
          Z,nu=17,nv=1,bevel=.61,depth=3)
    for flip in [False,True]:
        def half(u,v):
            return arch(1-u if flip else u,v)
        hint = V((.35*s,1 if flip else -1,.37)).normalized()
        inset(name,AU,half,[(0,.069,.081,.203,.224,1.66),(.6,.102,.136,.493,.524,2.28),
                            (1,.149,.17,.703,.739,1.97)],
              hint,nu=3,nv=8,depth=4,bevel=1.28)
        inset(name,DK,half,[(0,.239,.253,.452,.455,1.5),
                            (1,.284,.293,.828,.841,2.05)],
              hint,nu=1,nv=8,bevel=.47,depth=3)
    lateral = V((s,.0,.23)).normalized()
    inlet = inset(name,DK,arch,[(0,.28,.72,.792,.792,1.74),
                                (.61,.32,.68,.886,.886,2.37),
                                (1,.37,.63,.914,.914,1.9)],
                  lateral,nu=9,nv=4,depth=5,bevel=1.37)
    for i in range(6):
        a = .102 + .148*i
        inset(name,TI,inlet,[(0,a,a+.045,.089,.089,1.18),
                             (1,a+.018,a+.06,.84,.84,1.44)],
              lateral,nu=1,nv=2,bevel=.41,depth=2)
    for u in [.13,.87]:
        n = V((s,1 if u>.5 else -1,.5)).normalized()
        bolt(name,arch(u,.71)+n*1.14,n,3.8)
    sector(name,DK,form,[(0,5,171,1437,1441,4),
                          (.48,-6,182,1479,1484,8),
                          (1,-24,196,1517,1516,7)],side=s,
           nu=16,nv=4,bevel=1.48,depth=14,crease=lambda u,v:-17*sin(pi*u))
    sector(name,PAINT,form,[(0,8,168,1432,1437,7),
                           (1,2,173,1454,1458,9)],
           side=s,nu=16,nv=2,bevel=2.14,depth=10,crease=lambda u,v:-15*sin(pi*u))
    node('hp_shoulder_'+suffix,name,arch(.5,.75))


def arm(s,suffix,form):
    name, under = 'shell_upperarm_'+suffix,'joint_upperarm_'+suffix
    skin(under,SU,form,[1196,1212,1245,1274,1310,1350,1381,1413,1443,1479,1507],20,-10)
    band(under,SU,form,1254,1266,-8,nu=20,nv=1)
    # Biceps fairing and crossing longitudinal channel.
    sector(name,DK,form,[(0,-78,128,1248,1239,-4),(1,-84,123,1429,1447,-3)],
           side=s,nu=16,nv=4,bevel=1.45,depth=9)
    bicep = sector(name,AU,form,[(0,-27,46,1275,1255,6),
                                   (.21,-49,55,1293,1284,6),
                                   (.63,-58,48,1371,1383,6),
                                   (1,-37,36,1426,1447,3)],
                    side=s,nu=13,nv=8,bevel=2.1,bulge=4.2,depth=12,
                    crease=lambda u,v:7*sin(pi*u)**2)
    inset(name,DK,bicep,[(0,.13,.84,.61,.47,1.36),
                         (1,.176,.926,.631,.494,1.53)],
          -Y,nu=11,nv=1,bevel=.42,depth=3)
    inset(name,TI,bicep,[(0,.41,.474,.145,.164,1.26),
                         (1,.372,.404,.386,.421,1.43)],
          -Y,nu=2,nv=4,bevel=.52,depth=2.61)
    outer = sector(name,PAINT,form,[(0,69,178,1242,1251,5),
                                   (.38,51,208,1309,1304,8),
                                   (.78,62,196,1379,1387,7),
                                   (1,52,182,1441,1443,3)],
                   side=s,nu=15,nv=9,depth=13,bevel=2.24,bulge=3)
    insert = inset(name,DK,outer,[(0,.212,.48,.112,.14,1.81),
                                  (.24,.21,.49,.314,.32,2.14),
                                  (1,.298,.42,.748,.78,1.8)],
                  radial(s*104),nu=5,nv=7,bevel=1.47,depth=4)
    for a in [.14,.59]:
        inset(name,TI,insert,[(0,a,a+.20,.06,.06,2.23),
                              (1,a+.06,a+.152,.883,.884,2.63)],
              radial(s*104),nu=1,nv=5,bevel=.87,depth=4)
    sector(name,TI,form,[(0,192,284,1246,1259,3),
                          (1,199,300,1438,1415,1)],
           side=s,nu=10,nv=6,depth=11,bevel=1.78)
    for i in range(4):
        z = 1208+i*12
        band(under,SU,form,z,z+7,-7,nu=18,nv=1)
    # Elbow link plunges into the bearing groove, independent of the forearm.
    sector(name,TI,form,[(0,67,118,1208,1205,4),
                          (.42,64,126,1236,1236,6),
                          (1,86,131,1270,1278,7)],
           side=s,nu=6,nv=4,depth=12,bevel=2)
    sector(name,PAINT,form,[(0,138,220,1222,1215,3),
                           (1,130,221,1269,1274,4)],
           side=s,nu=7,nv=3,depth=9,bevel=1.77)


def forearm(s,suffix,form):
    name, under = 'shell_forearm_'+suffix,'joint_forearm_'+suffix
    skin(under,SU,form,[930,951,999,1032,1065,1095,1118,1141,1168,1194,1211],20,-10)
    ellipsoid(under,SU,(304*s,5,1205),(50,51,54),18,10)
    for i in range(4):
        z = 1153 + i*11
        band(under, SU, form,z,z+7,-7,nu=20,nv=1)
    motor(name,(365*s,6,1205),s*X,27,24)
    sector(name,PAINT,form,[(0,131,232,1122,1118,6),
                           (.57,110,221,1172,1176,8),
                           (1,146,209,1218,1222,10)],side=s,
           nu=12,nv=6,depth=14,bevel=2.21,crease=lambda u,v: 10*sin(pi*u))
    sector(name,TI,form,[(0,57,114,1120,1117,8),
                          (1,72,109,1198,1207,5)],side=s,nu=7,nv=4,depth=12,bevel=2)
    band(name,DK,form,951,1155,-5,nu=26,nv=6)
    main = sector(name,PAINT,form,[(0,-37,51,958,953,3),
                                  (.35,-62,61,1014,1013,7),
                                  (.74,-68,58,1083,1090,7),
                                  (.93,-54,51,1123,1138,6),
                                  (1,-43,32,1138,1154,4)],
                  side=s,nu=13,nv=9,bevel=2.05,depth=13,bulge=3.1)
    inset(name,DK,main,[(0,.219,.743,.177,.13,1.51),
                        (1,.294,.762,.203,.157,1.65)],-Y,nu=7,nv=1,bevel=.48)
    inset(name,AU,main,[(0,.712,.83,.344,.304,1.7),
                        (1,.647,.773,.862,.811,1.85)],-Y,nu=3,nv=7,bevel=.95,depth=4)
    # Dorsal access hatch for a clip-on nav unit.
    side = sector(name,PAINT,form,[(0,59,135,955,959,6),
                                 (.41,62,140,1030,1044,11),
                                 (.76,67,126,1107,1114,14),
                                 (1,66,107,1163,1164,9)],side=s,nu=10,nv=8,
                  bevel=2.2,depth=16,bulge=3.4,crease=lambda u,v:5*sin(pi*u))
    inset(name,TI,side,[(0,.12,.87,.288,.296,1.63),
                         (1,.146,.788,.317,.353,1.97)],
          s*X,nu=7,nv=1,bevel=.75,depth=4)
    for i in range(3):
        a = .651+.062*i
        inset(name,DK,side,[(0,.24,.89,a,a-.067,1.5),
                            (1,.27,.87,a+.029,a-.032,1.7)],
              s*X,nu=6,nv=1,bevel=.64,depth=3)
    node('hp_forearm_'+suffix,name,side(.5,.5))
    sector(name,TI,form,[(0,136,208,959,958,5),
                          (.64,137,231,1081,1072,5),
                          (1,130,237,1125,1129,3)],side=s,
           nu=11,nv=6,bevel=1.87,depth=11)
    sector(name,PAINT,form,[(0,189,304,962,959,6),
                           (.61,201,294,1064,1061,6),
                           (1,238,286,1133,1137,4)],
           side=s,nu=12,nv=7,bevel=2.16,depth=11)
    for i in range(3):
        a = 148+13*i
        cable(name,DK,[form(s*a,z,8) for z in range(976,1110,23)],4.7)
        cable(name,AU if i==1 else TI,[form(s*a,z,10.5) for z in range(976,1110,23)],2.8)
    band(name,AU,form,951,966,6,nu=24,nv=2)
    band(name,TI,form,937,950,2,nu=24,nv=2)


def hand(s,suffix):
    name, under = 'shell_hand_'+suffix,'joint_hand_'+suffix
    palm = loft([(825,s*348,-4,18,33,28),(842,s*348,-5,22,44,41),
                 (870,s*345,-5,26,49,48),(902,s*342,-4,29,46,43),
                 (933,s*339,-4,32,42,40),(951,s*337,-4,31,37,36)],.78)
    skin(under,SU,palm,[827,843,868,886,904,928,949],18,-1)
    for i in range(3):
        band(under,SU,palm,912+8*i,918+8*i,1.3,nu=16,nv=1)
    # Knuckles follow a cascade and the thumb opposes the curled index.
    gauntlet = sector(name,PAINT,palm,[(0,24,142,847,852,5),
                                     (.26,11,168,864,870,7),
                                     (.74,2,181,903,904,7.4),
                                     (1,28,149,931,930,7.6)],side=s,
                      nu=13,nv=7,bulge=3.3,bevel=1.89,depth=10)
    inset(name,DK,gauntlet,[(0,.146,.902,.58,.568,1.65),
                            (1,.174,.881,.71,.68,2.1)],
          s*X,nu=9,nv=2,depth=3.5,bevel=.93)
    inset(name,AU,gauntlet,[(0,.268,.811,.624,.595,2.48),
                            (1,.312,.712,.683,.657,2.77)],
          s*X,nu=7,nv=1,depth=3.4,bevel=.61)
    sector(name,TI,palm,[(0,167,297,853,853,4),
                          (1,164,309,923,922,4)],
           side=s,nu=12,nv=5,bevel=1.76,depth=8)
    p = V((s*310,-7,884))
    n = -s*X
    disc(name,DK,p,n,29.3,16,1.6,22)
    ring(name,AU,p+n*1.6,n,26.8,4.2,5,26)
    ring(name,TI,p+n*2.7,n,21.1,2.3,6,24)
    disc(name,EM,p+n*2.4,n,16.9,6,1.8,24)
    node('palm_'+suffix,name,p+n*2.5)
    for idx, (y,z,length,radius) in enumerate([
            (-39,849,89,10.55),(-15,845,97,11.28),(10,847,91,10.43),(33,855,74,9.23)]):
        curl = 13+5*idx
        def at(x,dz,dy=0):
            return V((s*x,y+dy,z-dz))
        points = [at(349,0),at(351,length*.426,-1),
                  at(349-curl*.42,length*.743,-1),at(345-curl,length*.915,1)]
        finger(name,under,points,radius,s,idx)
    points = [V((s*x,y,z)) for x,y,z in
              [(335,-35,912),(318,-57,885),(309,-63,861),(292,-58,845)]]
    finger(name,under,points,12.4,s,4)


def finger(name,under,points,radius,s,index):
    # A full flexible inner glove stays visible between rigid phalanges.
    cable(under,SU,points,[radius,radius*.98,radius*.91,radius*.77],9)
    for i, p in enumerate(points):
        r = radius*(1-.065*i)
        ellipsoid(under,SU,p,(r,r,r),9,5)
    for i,(a,b) in enumerate(zip(points,points[1:])):
        r = radius*(1-.065*i)
        axis = (b-a).normalized()
        outward = V((s,-.5 if index==4 else 0,0))
        out = (outward-axis*axis.dot(outward)).normalized()
        across = axis.cross(out)
        start = a.lerp(b, .14 if i else .04)
        end = b.lerp(a, .08 if i<2 else -.10)
        def knuckle(u,v):
            t = (u-.5)*3.95
            direction = out*cos(t)+across*sin(t)
            p = mix(start,end,v)
            return p+direction*((r+2.7)*(1-v*.074)+.92*sin(pi*v))
        panel(name,AU if i==1 else PAINT,knuckle,6,2,hint=out,
              bevel=1.08,depth=4,cuts=1)
        if index in (0,3,4) and i != 2:
            n = -Y if index in (0,4) else Y
            axis_pos = b+n*(r+.3)
            disc(name,TI,axis_pos,n,r*.56,5,.79,10)
            bolt(name,axis_pos+n*.61,n,r*.31,AU,8)
        if i==0:
            disc(name,DK,a+out*(r+3),out,r*.82,6,.83,10)
            disc(name,TI,a+out*(r+3.8),out,r*.61,3,.68,10)
        if i==2:
            disc(name,TI,b+axis*(r*.86),axis,r*.87,8,1.84,10)
