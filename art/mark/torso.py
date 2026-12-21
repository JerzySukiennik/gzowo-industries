"""Chest monocoque, two-channel arc cell, spinal brakes and articulated waist."""
from geometry import *


def outline(name, mat, points, y, depth, bevel=1.1, cuts=2):
    badge(name,mat,[(x,y,z) for x,z in points], Y if y>0 else -Y,
          bevel=bevel,depth=depth,cuts=cuts)


def powercell(name):
    """Nested shadowed bezel. The glass sits below an isolated safety bridge."""
    def frame(w, h, c):
        return [(-w+c,1422-h),(w-c,1422-h),(w,1422-h+c),(w,1422+h-c),
                (w-c,1422+h),(-w+c,1422+h),(-w,1422+h-c),(-w,1422-h+c)]
    outline(name,DK,frame(40,70,21),-164,31,2.4)
    outline(name,TI,frame(37,66,19),-170.2,12,2.5,3)
    outline(name,AU,frame(32.4,61.1,17.1),-171.6,6,1.8)
    outline(name,DK,frame(29.3,58.4,15.2),-172.4,4,.9)
    outline(name,GL,frame(26.9,55.6,13),-173.5,4,1.1)
    for s, suffix in MIRRORS:
        def channel(mat, x, w, h, bend, y):
            shape = [(x,-h+2), (x+2,-h), (w-bend,-h), (w,-h+bend),
                     (w,h-bend), (w-bend,h), (x+2,h), (x,h-2)]
            outline(name,mat,[(s*p,1422+q) for p,q in shape], y,4,.72)
        channel(TI,3.8,24.3,51.4,12.4,-174.45)
        channel(EM,5.9,21.7,48.9,11.8,-175.51)
        for k in range(8):
            z = 1422+(k-3.5)*7.5
            outline(name,AU,[(s*26.8,z-1.6),(s*29.8,z-1.6),
                             (s*29.8,z+1.6),(s*26.8,z+1.6)],-174.4,4,.51,1)
        for t in [-1,1]:
            bolt(name,(s*29.9,-171.3,1422+t*51),-Y,2.35)
            outline(name, TI, [(s*2.9,1422+t*34),(s*7,1422+t*49),
                               (s*6,1422+t*54),(s*3,1422+t*53)],-176,7,.55,1)
    outline(name,DK,[(-2.2,1364),(2.2,1364),(2.2,1480),(-2.2,1480)],-176.5,7,.58)
    outline(name,AU,[(-1,1386),(1,1386),(1,1458),(-1,1458)],-177.3,5,.34)
    node('cell',name,(0,-177.4,1422))
    node('hp_chest',name,(0,-178,1422))


def build():
    body = loft([
        (892,0,-4,69,67,82),(922,0,2,130,94,115),
        (977,0,4,170,114,124),(1024,0,2,172,114,121),
        (1086,0,0,151,108,113),(1136,0,-1,148,104,111),
        (1222,0,-1,158,113,117),(1290,0,-1,177,128,123),
        (1356,0,0,199,143,134),(1422,0,0,207,149,137),
        (1475,0,0,212,141,124),(1513,0,0,211,113,113),
        (1542,0,2,195,94,92),(1565,0,3,155,83,79),
        (1580,0,3,117,72,78),(1593,0,0,86,67,69),
    ],.897)
    skin('joint_pelvis',SU,body,[890,904,924,940,978,1008,1045,1087,1118,1132],32,-14)
    skin('joint_abdomen',SU,body,[1082,1118,1140,1166,1204,1239,1276,1302,1324],32,-14)
    skin('joint_chest',SU,body,[1258,1285,1330,1375,1413,1451,1489,1511,
                               1537,1557,1571,1582,1592],32,-15)
    for name,z in [('pelvis',1063),('abdomen',1118),('abdomen',1276),('chest',1314)]:
        band('joint_'+name,SU,body,z,z+14,-12,nu=28,nv=2,wave=lambda a:sin(radians(a)*2)*3)
    for s, suffix in MIRRORS:
        sector('joint_chest',SU,body,[(0,3,58,1363,1403,-9.6),
                                       (.6,2,65,1447,1450,-10),
                                       (1,9,47,1503,1522,-11)],
               side=s,nu=9,nv=6,bulge=4,bevel=1.7,depth=7,cuts=1)
        for i in range(4):
            z = 1142+i*38
            sector('joint_abdomen',SU,body,[(0,5,55,z-14,z+9,-11),
                                               (1,5,60,z+11,z+38,-10)],
                   side=s,nu=7,nv=2,bevel=1.6,depth=6,cuts=1)
        sector('joint_chest',DK,body,[(0,129,160,1336,1314,-9),
                                        (1,115,171,1505,1547,-9)],
               side=s,nu=8,nv=5,bevel=1.5,depth=7,cuts=1)
    # A ribbed compression seal continues inside the helmet. Its upper lip is
    # fitted to the founder's short neck.
    neck = loft([(1510,0,0,91,89,82),(1564,0,0,76,71,74),
                 (1610,0,1,65,63,69),(1634,0,3,68,64,71),
                 (1653,0,2,58,58,56)])
    skin('joint_head',SU,neck,[1510,1550,1570,1594,1613,1630,1653],26)
    for i in range(6):
        band('joint_head',SU,neck,1564+i*10,1570+i*10,2,nu=22,nv=1)
    breast(body,neck)
    dorsal(body)
    abdomen(body)
    belt(body)


def breast(body,neck):
    name = 'shell_chest'
    band(name,DK,neck,1550,1590,10,nu=32,nv=5,wave=lambda a:11*(-cos(radians(a))))
    band(name,TI,neck,1571,1583,12,nu=34,nv=2,wave=lambda a:12*(-cos(radians(a))))
    for s, suffix in MIRRORS:
        sector(name,PAINT,neck,[(0,3,168,1520,1536,23),(.4,2,175,1543,1568,17),
                               (1,1,175,1569,1597,14)],side=s,nu=20,nv=5,
               bevel=2.2,depth=8,bulge=1.8,crease=lambda u,v:6*sin(pi*u))
        # Shoulder bridge flows into the pressure collar on both sides.
        def brace(u,v):
            x = mix(78,215,u)
            z = 1578 - 41*u + 10*sin(pi*u) - 53*(2*v-1)**2
            y = (2*v-1)*mix(91,70,u)
            return V((s*x,y,z))
        panel(name, PAINT, brace, 9, 14,hint=Z,bevel=2.6,depth=14,cuts=3)
        for u in [.13,.84]:
            inset(name,TI,brace,[(0,u,u+.036,.11,.11,1.7),
                                 (1,u+.022,u+.046,.91,.91,1.9)],Z,
                  nu=1,nv=10,depth=4,bevel=.79)
        for i in range(3):
            inset(name,DK,brace,[(0,.36+.025*i,.69+.022*i,.26+i*.066,.24+i*.066,1.4),
                                 (1,.32+.029*i,.7+.022*i,.29+i*.066,.27+i*.066,1.7)],Z,
                  nu=5,nv=1,depth=3,bevel=.62)
        # Exposed fastening rails at the clavicle.
        sector(name,DK,body,[(0,.05,79,1461,1464,2),(.55,.05,76,1493,1511,6),
                             (1,.05,72,1537,1544,7)],side=s,nu=13,nv=6,
               depth=23,bevel=2)
        rail = sector(name,TI,body,[(0,3,53,1491,1514,11),
                                    (1,6,51,1517,1536,11)],
                      side=s,nu=10,nv=3,depth=12,bevel=1.5,bulge=1.4)
        for u in [.158,.72]:
            p = rail(u,.62)
            n = (V((s*u,-1,.7))).normalized()
            bolt(name,p+n*1.14,n,3.1)
        sector(name,AU,body,[(0,8,39,1491,1514,14),
                              (1,9,44,1497,1523,14)],side=s,nu=8,nv=2,
               bevel=1.13,depth=7)
        # Main clamshell. The lower edge is a compound curve, shoulder return
        # and sternum return both change tangent before the bottom seam.
        def wing(u,v):
            a,b,l,h,d = curve([
                (0,7.0,65,1298,1381,12),
                (.15,9.0,69,1324,1396,12),
                (.37,12.4,73,1375,1433,11),
                (.67,12.3,71,1444,1478,10),
                (.88,9.3,61,1474,1507,11),
                (1,5.5,54,1490,1521,11)],v)
            f = lin([(0,0),(.31,.28),(.337,.305),(.81,.8),(1,1)],u)
            theta = mix(a,b,f)
            rise = lin([(0,0),(.26,-2),(.41,5),(.74,12),(.85,9),(1,0)],u)
            z = mix(l,h,f) + rise*(1-v) + v*sin(pi*u)*7
            flute = lin([(0,0),(.05,3),(.22,4),(.62,2),(.85,-2),(1,-4)],u)
            return body(s*theta,z,d+flute+8*sin(pi*v)*sin(pi*u))
        us = [0,.025,.052,.11,.16,.22,.26,.31,.38,.43,.50,.57,.62,.68,.74,.80,.85,.91,.96,1]
        panel(name,PAINT,wing,us,12,hint=radial(s*34),bevel=2.25,depth=20,cuts=3)
        # Recessed split line, louver pack and latch on the shoulder return.
        inset(name,DK,wing,[(0,.045,.089,.147,.179,1.02),(.55,.62,.675,.18,.192,1.15),
                            (1,.907,.961,.32,.361,1.15)],radial(29*s),nu=2,nv=13,
              bevel=.40,depth=2)
        inlet = inset(name,DK,wing,[(0,.602,.93,.745,.690,1.23),
                                    (.72,.669,.901,.853,.810,1.55),
                                    (1,.755,.89,.887,.856,1.7)],
                      radial(54*s),nu=6,nv=4,bevel=1.4,depth=3.3)
        for i in range(5):
            a = .16 + .152*i
            inset(name,TI,inlet,[(0,a-.045,a+.015,.098,.098,1.25),
                                  (1,a+.044,a+.11,.78,.78,1.31)],
                  radial(54*s),nu=1,nv=2,depth=2,bevel=.49)
        inset(name,AU,wing,[(0,.204,.45,.896,.90,1.58),
                             (1,.223,.504,.933,.93,1.65)],radial(s*23),nu=5,nv=1,
              depth=3.1,bevel=.77)
        p = wing(.845,.522)
        n = radial(s*58)
        disc(name,DK,p+n*1.35,n,6.45,3,.52,16)
        bolt(name,p+n*2.13,n,5.2,TI,12)
        # Split intake below each wing and a lower floating rib cover.
        sector(name,DK,body,[(0,7,92,1263,1316,1),
                             (.62,6,83,1300,1397,3),
                             (1,1,65,1376,1432,4)],side=s,nu=13,nv=5,bevel=2,depth=16)
        lower = sector(name,PAINT,body,[(0,5,78,1258,1319,11),
                                        (.39,5,75,1274,1343,12),
                                        (1,8,67,1295,1375,10)],side=s,nu=14,nv=5,
                       bulge=1.6,bevel=1.55,depth=14,crease=lambda u,v:-4*sin(pi*u))
        inset(name,AU,lower,[(0,.362,.85,.51,.53,1.4),
                             (1,.409,.905,.59,.664,2.1)],radial(s*39),nu=11,nv=2,
              depth=5,bevel=1.04)
        sector(name,TI,body,[(0,57,98,1336,1370,4),
                              (1,77,109,1425,1439,7)],side=s,nu=6,nv=4,bevel=2,depth=15)
        # Inner edge of the yoke just under the power cell.
        sector(name,TI,body,[(0,.1,9,1254,1261,12),
                              (.45,.1,7,1291,1304,12),
                              (1,.1,8,1357,1361,11)], side=s,nu=4,nv=4,bevel=1.1,depth=17)
    powercell(name)


def dorsal(body):
    name = 'shell_back'
    # Segmented tools spine and suspended rear equipment bay.
    sector(name,DK,body,[(0,100,260,1279,1279,1),(.38,91,269,1382,1382,5),
                          (.8,90,270,1486,1486,6),(1,97,263,1540,1540,3)],
           nu=24,nv=10,depth=21,bevel=2)
    for i in range(6):
        z = 1298+39*i
        w = 12.6 - i*.48
        bridge = sector(name,TI if i not in (2,4) else PAINT,body,
                        [(0,180-w+2.7,180+w-2.7,z,z,11),
                         (.38,180-w,180+w,z+14,z+14,15),
                         (1,180-w,180+w,z+35,z+35,16)],
                        nu=7,nv=[0,.23,.39,.78,1],bevel=1.44,depth=13,
                        crease=lambda u,v: -7*sin(pi*u))
        if i in (0,1,5):
            inset(name,DK,bridge,[(0,.13,.87,.43,.43,1.3),
                                  (1,.21,.79,.69,.69,1.7)],Y,nu=5,nv=1,bevel=.68)
    cover = [(-19,1381),(19,1381),(26,1394),(26,1469),
             (17,1480),(-17,1480),(-26,1469),(-26,1394)]
    outline(name,DK,cover,157,24,1.52)
    outline(name,TI,[(x*.86,1430+(z-1430)*.91) for x,z in cover],160,9,1.25)
    for s, suffix in MIRRORS:
        outline(name,DK,[(s*4,1394),(s*16,1401),(s*16,1461),(s*4,1466)],161.5,4,.9)
        for k in range(4):
            z = 1401+k*14.75
            outline(name, EM if k<3 else AU, [(s*7,z),(s*12,z+2),
                                               (s*12,z+11),(s*7,z+9)],162.35,2,.61,1)
        # Oblique lower back returns and side hydraulic drives.
        sector(name,PAINT,body,[(0,90,167,1284,1288,7),
                               (.52,95,162,1360,1331,10),
                               (1,110,164,1416,1359,12)],
               side=s,nu=13,nv=5,bevel=2.24,depth=18,bulge=4.4)
        sector(name,AU,body,[(0,102,159,1361,1342,11),
                              (1,111,160,1399,1358,14)],
               side=s,nu=10,nv=2,bevel=1.73,depth=10)
        # Fan plenums, exposed between each airbrake and the spine.
        casing = sector(name,TI,body,[(0,116,161,1391,1361,16),
                                        (.62,121,164,1477,1450,21),
                                        (1,124,165,1538,1543,25)],
                        side=s,nu=11,nv=8,depth=25,bevel=2.7,bulge=2.4)
        cooling = inset(name,DK,casing,[(0,.14,.95,.12,.17,2.1),
                                         (1,.21,.89,.97,.94,2.7)],
                        radial(s*144),nu=7,nv=5,bevel=1.95,depth=6)
        for k in range(7):
            a = .04+.131*k
            inset(name,TI,cooling,[(0,.08,.91,a+.035,a,2.0),
                                    (1,.06,.93,a+.083,a+.043,4.1)],
                  radial(s*144),nu=6,nv=1,depth=6,bevel=.7)
        for y,z in [(46,1340),(45,1400)]:
            p = V((s*194,y,z))
            axis = V((s,.25,0)).normalized()
            disc(name,DK,p,axis,15,12,1.8,16)
            disc(name,TI,p+axis*1.1,axis,10,7,1.4,16)
            bolt(name,p+axis*2.7,axis,4.6)
        flap = 'flap_'+suffix
        # The brake hinges at the bottom. Its rear face catches the sky,
        # the inner face and exposed pistons remain legible when deployed.
        def aero(u,v):
            x0,x1,z0,z1,lift = curve([
                (0,73,137,1390,1419,8),(.11,67,154,1405,1435,14),
                (.65,56,201,1497,1498,24),
                (.89,72,196,1540,1526,21),
                (1,101,168,1553,1541,16)],v)
            x = mix(x0,x1,u)
            z = mix(z0,z1,u) + 10*sin(pi*u)*v
            y = 154 - (x/202)**2*79 - 26*v + lift + 6.3*sin(pi*u)
            return V((s*x,y,z))
        panel(flap,PAINT,aero,[0,.06,.16,.3,.38,.48,.58,.7,.84,.96,1],10,
              hint=Y,depth=10,bevel=2.35,cuts=3)
        inset(flap,AU,aero,[(0,.088,.29,.12,.16,2.2),(.63,.071,.165,.67,.67,2.0),
                           (1,.128,.235,.897,.893,2.0)],Y,nu=3,nv=8,depth=4,bevel=1.18)
        inset(flap,DK,aero,[(0,.231,.872,.22,.18,1.31),
                            (1,.266,.81,.252,.212,1.32)],Y,nu=7,nv=1,bevel=.41)
        for i in range(3):
            a = .656+.069*i
            inset(flap,DK,aero,[(0,.47+i*.023,.86,a,a-.038,1.66),
                               (1,.51+i*.024,.82,a+.038,a,2.12)],
                  Y,nu=6,nv=1,depth=3.1,bevel=.6)
        for u in [.32,.78]:
            p = aero(u,.335)
            n = V((s*.44,1,.1)).normalized()
            bolt(flap,p+n*1.3,n,3.55)
        a,b = V((61*s,139,1394)),V((139*s,110,1427))
        strut(flap,TI,a,b,8.4)
        strut(flap,AU,a.lerp(b,.35),a.lerp(b,.49),10)
        strut(name,TI,(89*s,103,1417),(102*s,130,1482),7)
        strut(name,AU,(102*s,130,1482),(109*s,126,1505),4)
    node('hp_back',name,(0,162.6,1430))


def abdomen(body):
    name = 'shell_abdomen'
    # Two pressed sliders. The flared top of each one slips under the next
    # shell. Straight sections beside the midline interrupt the belt-like
    # highlight of an elliptical loft. Leave a flexible seal above the hips.
    band(name,DK,body,1090,1310,-2,nu=40,nv=10)
    stamp(name,PAINT,[
        [(0,113,1112),(38,111,1113),(75,103,1121),(92,96,1126),(101,86,1139)],
        [(0,116,1153),(41,114,1154),(82,105,1161),(103,94,1169),(114,82,1179)],
        [(0,114,1194),(43,112,1194),(86,104,1201),(107,92,1210),(119,79,1221)]],
        -Y,fold=[.28,.19,.16],sweep=.41,samples=(3,3),bevel=1.65,depth=11,cuts=3)
    stamp(name,PAINT,[
        [(0,121,1186),(43,119,1187),(86,110,1194),(109,98,1204),(119,86,1213)],
        [(0,126,1225),(46,124,1226),(91,114,1233),(115,102,1246),(127,88,1258)],
        [(0,130,1268),(48,128,1269),(96,117,1277),(120,103,1290),(132,89,1304)]],
        -Y,fold=[.28,.19,.16],sweep=.44,samples=(3,3),bevel=1.65,depth=11,cuts=3)
    for i in range(4):
        z = 1101+i*48
        sector(name,TI,body,[(0,139,221,z+11,z+11,3),
                             (1,125,235,z+65,z+65,8)],
               nu=14,nv=3,bevel=1.76,depth=12,bulge=1.5,
               crease=lambda u,v:-10*sin(pi*u))
    # One dark side return and a captive pin per slider. The pins are
    # bronze, matching the cell frame and upper arm bushings.
    for i in range(2):
        z = 1101+i*82
        for s, suffix in MIRRORS:
            outer = sector(name,TI,body,
                           [(0,41,113,z+37,z+22,4),
                            (.54,45,118,z+82,z+63,7),
                            (1,50,123,z+118,z+97,7)],
                           side=s,nu=11,nv=5,bevel=1.6,depth=12,bulge=1.8)
            inset(name,DK,outer,[(0,.36,.78,.34,.25,1.25),
                                 (1,.279,.784,.496,.376,1.64)],
                  radial(s*86),nu=6,nv=2,bevel=.72,depth=4)
            p = outer(.84,.52)
            n = radial(109*s)
            bolt(name,p+n*1.45,n,4,AU)
    for s, suffix in MIRRORS:
        for i in range(2):
            a = 125+6*i
            cable(name,DK,[body(a*s,z,7) for z in range(1100,1311,32)],5.4)
            cable(name,TI,[body(a*s,z,11.1) for z in range(1100,1311,32)],2.9)
        sector(name,PAINT,body,[(0,152,176,1122,1112,8),
                               (.47,155,178,1213,1198,11),
                               (1,161,177,1287,1282,13)],side=s,
               nu=6,nv=6,depth=13,bevel=2)


def belt(body):
    name = 'shell_pelvis'
    band(name,DK,body,1022,1092,2,nu=36,nv=4)
    band(name,TI,body,1074,1101,5,nu=36,nv=2,wave=lambda a: -7*cos(radians(2*a)))
    sector(name,PAINT,body,[(0,-16,16,910,910,13),
                           (.33,-19,19,955,955,12),
                           (.89,-24,24,1021,1021,9),
                           (1,-21,21,1039,1039,9)],
           nu=12,nv=8,bevel=2.45,depth=13,bulge=4,
           crease=lambda u,v:-11*sin(pi*u))
    sector(name,TI,body,[(0,-6,6,930,930,18),
                          (1,-13,13,1006,1006,16)],
           nu=6,nv=4,bevel=1.57,depth=6,crease=lambda u,v: -7*sin(pi*u))
    for s, suffix in MIRRORS:
        sector(name,DK,body,[(0,13,81,941,982,5),
                              (1,20,99,1041,1086,5)],side=s,nu=10,nv=4,depth=12)
        armor = sector(name,PAINT,body,[(0,17,95,961,998,12),
                                      (.4,21,108,1002,1034,11),
                                      (1,14,104,1046,1072,10)],
                       side=s,nu=13,nv=5,bevel=2.4,depth=14,bulge=4)
        inset(name,AU,armor,[(0,.215,.91,.39,.29,2.23),
                             (1,.283,.89,.57,.45,2.8)],radial(64*s),
              nu=8,nv=2,bevel=1.27,depth=5.1)
        sector(name,PAINT,body,[(0,96,176,966,928,4),
                               (.59,103,175,1012,980,8),
                               (1,96,178,1071,1041,10)],side=s,
               nu=11,nv=6,bevel=2.25,depth=13,bulge=2.3)
        strap = sector(name,TI,body,[(0,13,96,1045,1064,10),
                                      (1,19,99,1080,1106,10)],
                       side=s,nu=12,nv=3,bevel=1.6,depth=13)
        for u in [.21,.34,.47]:
            inset(name,DK,strap,[(0,u,u+.061,.113,.113,2),
                                  (1,u+.023,u+.084,.797,.797,2.46)],
                  radial(45*s),nu=2,nv=2,depth=4,bevel=.8)
        sector(name,PAINT,body,[(0,98,174,1054,1035,9),
                               (1,99,179,1104,1088,9)],side=s,nu=10,nv=3,bevel=1.8,depth=12)
        p = body(78*s,1086,18)
        n = radial(s*78)
        disc(name,DK,p,n,19,14,1.55,18)
        disc(name,AU,p+n*2.1,n,14.5,8,1.44,16)
        bolt(name,p+n*3.1,n,8)
    outline(name,DK,[(-37,1020),(37,1020),(52,1060),(49,1077),(-49,1077),(-52,1060)],
            -125,16,1.84)
    outline(name,TI,[(-31,1028),(31,1028),(46,1056),(40,1071),(-40,1071),(-46,1056)],
            -130,10,2.24)
    outline(name,PAINT,[(-21,1034),(21,1034),(34,1064),(-34,1064)],-133,8,1.67)
    outline(name,AU,[(-9,1049),(7,1049),(12,1054),(-5,1054)],-135,4,.66)
