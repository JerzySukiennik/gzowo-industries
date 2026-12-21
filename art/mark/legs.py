"""Anatomical thigh and calf tooling, floating knee cups and vector soles."""
from geometry import *


def build():
    for s, suffix in MIRRORS:
        sections = [
            (84,165,1,51,60,51),(131,164,1,49,60,51),
            (181,162,5,50,59,57),(243,158,9,55,61,66),
            (319,154,14,66,68,81),(381,150,13,70,72,87),
            (431,148,5,68,70,83),(491,144,-11,60,67,65),
            (547,141,-18,63,70,65),(588,137,-16,67,71,68),
            (632,133,-14,72,82,74),(692,128,-8,83,91,84),
            (752,121,-4,91,100,92),(811,114,0,96,105,99),
            (876,107,2,98,105,109),(928,102,4,96,103,116),
            (976,99,4,89,98,113),(1011,98,3,73,83,87),
            (1028,98,3,58,66,71)]
        form = loft([(z,x*s,y,w,a,b) for z,x,y,w,a,b in sections],.917)
        thigh(s,suffix,form)
        shin(s,suffix,form)
        boot(s,suffix,form)


def thigh(s,suffix,form):
    name = 'shell_thigh_'+suffix
    under = 'joint_thigh_'+suffix
    skin(under,SU,form,[540,578,611,657,692,743,784,819,863,907,955,995,1024],24,-11)
    for i in range(3):
        z = 594+i*11
        band(under,SU,form,z,z+6,-9,nu=20,nv=1)
    sector(under,SU,form,[(0,-26,46,646,641,-8),(.42,-47,53,724,743,-7),
                          (1,-51,38,874,896,-7)],side=s,nu=9,nv=5,
           bevel=1.48,depth=7,cuts=1)
    band(name,DK,form,623,955,-5,nu=24,nv=9)
    # Layered quadriceps and an offset, high-load champagne spar.
    outer = sector(name,PAINT,form,[(0,12,96,621,609,3),
                                  (.2,7,103,670,690,8),
                                  (.54,10,106,754,824,8),
                                  (.87,22,101,857,937,9),
                                  (1,35,86,904,964,7)],
                   side=s,nu=14,nv=11,bevel=2.24,depth=13,bulge=4.7,
                   crease=lambda u,v:7*sin(pi*u))
    # Narrow machined line from the floating hip plate down to the knee.
    inset(name,DK,outer,[(0,.52,.56,.14,.10,1.66),
                          (.44,.53,.564,.45,.45,1.52),
                          (1,.45,.481,.92,.905,1.81)],
          radial(s*63),nu=1,nv=12,bevel=.43,depth=3)
    inset(name,AU,outer,[(0,.137,.228,.13,.105,1.64),
                          (.57,.135,.187,.67,.67,1.71),
                          (1,.113,.148,.868,.88,1.39)],
          radial(s*32),nu=2,nv=11,bevel=.98,depth=4.5)
    lateral = radial(86*s)
    inset(name,DK,outer,[(0,.705,.865,.13,.172,1.34),
                          (1,.61,.739,.671,.682,1.57)],
          lateral,nu=4,nv=8,bevel=1.09,depth=3)
    for i in range(3):
        a,b = .31+i*.064,.675-i*.009
        inset(name,TI,outer,[(0,b,b+.16,a+.062,a,2.4),
                             (1,b-.012,b+.14,a+.089,a+.032,2.74)],
              lateral,nu=3,nv=1,bevel=.68,depth=4)
    rail = sector(name,AU,form,[(0,-26,6,645,626,5),
                                 (.3,-41,6,727,718,8),
                                 (.63,-42,10,814,817,10),
                                 (.9,-26,19,879,882,8),
                                 (1,-12,28,896,920,4)],
                  side=s,nu=9,nv=11,bevel=2.24,depth=13,bulge=3)
    inset(name,DK,rail,[(0,.15,.87,.27,.198,1.18),
                        (1,.166,.91,.284,.221,1.41)],-Y,nu=8,nv=1,bevel=.48)
    inset(name,TI,rail,[(0,.21,.272,.52,.555,1.57),
                        (1,.23,.269,.81,.82,1.74)],-Y,nu=2,nv=5,
          bevel=.77,depth=3.67)
    sector(name,PAINT,form,[(0,-113,-32,623,627,5),
                           (.4,-112,-47,741,741,6),
                           (.76,-112,-43,837,837,6),
                           (1,-98,-38,872,900,2)],
           side=s,nu=11,nv=7,bevel=2.09,depth=11,bulge=2.7)
    sector(name,TI,form,[(0,96,145,618,618,3),
                          (.41,111,146,751,757,4),
                          (1,102,138,941,940,3)],
           side=s,nu=6,nv=6,bevel=1.64,depth=9)
    rear = sector(name,PAINT,form,[(0,148,215,627,635,5),
                                  (.32,134,231,708,727,6),
                                  (.83,124,242,859,849,8),
                                  (1,119,231,928,887,7)],
                  side=s,nu=13,nv=9,bevel=2.3,depth=13,bulge=3.2,
                  crease=lambda u,v:-11*sin(pi*u))
    inset(name,DK,rear,[(0,.089,.852,.471,.406,1.13),
                        (1,.114,.889,.492,.426,1.57)],Y,nu=10,nv=1,bevel=.54)
    inset(name,AU,rear,[(0,.265,.434,.66,.68,1.8),
                        (1,.188,.653,.891,.874,2.45)],Y,nu=6,nv=4,bevel=1.5,depth=5)
    for i in range(2):
        a = 117 + 11*i
        cable(name,DK,[form(a*s,z,6) for z in range(653,908,24)],6.4)
        cable(name,TI,[form(a*s,z,10.2) for z in range(653,908,24)],3.3)
    # A separate hinged saddle around the hip joint.
    saddle = sector(name,PAINT,form,[(0,0,106,867,864,9),
                                    (.26,13,123,902,897,13),
                                    (1,39,119,988,981,9)],
                    side=s,nu=14,nv=6,bevel=2.17,depth=14,bulge=4.2,
                    crease=lambda u,v:13*sin(pi*u))
    inset(name,AU,saddle,[(0,.1,.79,.217,.151,1.61),
                          (1,.153,.705,.342,.21,1.88)],radial(s*54),
          nu=11,nv=2,bevel=.98,depth=4.9)
    for i in [0,1]:
        a = 59+i*39
        p = form(a*s,921,19)
        n = radial(a*s)
        disc(name,DK,p,n,7,6,1,12)
        bolt(name,p+n*1.41,n,5)
    for side in (-1,1):
        angle = 90*side
        sector(name,TI,form,[(0,angle-15,angle+13,549,550,6),
                              (.43,angle-19,angle+19,594,596,10),
                              (1,angle-12,angle+20,643,641,11)],
               side=s,nu=6,nv=4,bevel=1.93,depth=14)
    band(name,DK,form,604,626,2,nu=26,nv=2)
    sector(name,PAINT,form,[(0,-56,53,586,590,7),
                           (1,-68,58,649,642,9)],
           side=s,nu=14,nv=4,bevel=2.04,depth=11,
           crease=lambda u,v:-8*sin(pi*u))


def shin(s,suffix,form):
    name, under = 'shell_shin_'+suffix,'joint_shin_'+suffix
    skin(under,SU,form,[98,123,171,226,274,318,362,406,447,474,503,533,563],22,-9)
    ellipsoid(under,SU,(s*141,-18,548),(58,63,59),20,10)
    for i in range(6):
        z = 503 + 14*i
        band(under,SU,form,z,z+9,-5,nu=22,nv=1)
    motor(name,(s*217,-18,548),s*X,33,26)
    motor(name,(s*69,-18,548),-s*X,24,18)
    band(name,DK,form,130,501,-5,nu=26,nv=9)
    # Lower yoke wraps the calf and bridges over the rotating crank.
    sector(name,TI,form,[(0,45,139,446,435,4),
                          (.54,50,116,499,507,8),
                          (1,71,107,544,548,11)],
           side=s,nu=9,nv=5,bevel=1.76,depth=11,bulge=2.24)
    sector(name,TI,form,[(0,-131,-62,462,453,3),
                          (1,-103,-74,552,545,9)],
           side=s,nu=7,nv=4,bevel=1.74,depth=11)
    def cup(a,z,d):
        p = form(a,z,d)
        p.y -= (11 + 12*sin(pi*clamp((z-472)/124)))*max(0,cos(radians(a)))
        return p
    sector(name,DK,cup,[(0,-42,42,486,486,4),(.58,-75,75,558,558,4),
                         (1,-59,59,598,598,5)],nu=14,nv=6,bevel=1.98,depth=21)
    knee = sector(name,PAINT,cup,[(0,-21,21,487,487,8),
                                (.34,-49,49,521,521,11),
                                (.75,-53,53,575,575,13),
                                (1,-35,35,598,598,10)],
                  nu=14,nv=7,bevel=2.56,depth=15,bulge=3.84,
                  crease=lambda u,v:-7*sin(pi*u))
    inset(name,AU,knee,[(0,.18,.82,.689,.689,2.28),
                        (1,.124,.876,.797,.797,2.73)],
          -Y,nu=10,nv=2,bevel=1.31,depth=5)
    inset(name,DK,knee,[(0,.373,.627,.23,.23,1.29),
                        (1,.287,.713,.358,.358,1.55)],
          -Y,nu=6,nv=2,bevel=.87,depth=3.6)
    for i in [-1,1]:
        p = cup(57*i,565,11)
        bolt(name,p,radial(i*57),4.4)
    # Canted anterior shin with a raised keel and paired lateral shadow gaps.
    shinplate = sector(name,PAINT,form,[(0,-38,35,136,135,6),
                                      (.23,-46,38,219,218,8),
                                      (.6,-51,34,344,351,10),
                                      (.89,-57,41,437,448,11),
                                      (1,-48,42,481,487,9)],side=s,
                      nu=13,nv=11,bevel=2.17,depth=13,bulge=6.1,
                      crease=lambda u,v:13*sin(pi*u))
    inset(name,TI,shinplate,[(0,.58,.702,.163,.147,1.74),
                             (1,.551,.658,.862,.851,2.36)],
          -Y,nu=2,nv=11,depth=5.1,bevel=1.16)
    inset(name,DK,shinplate,[(0,.17,.804,.214,.147,1.82),
                             (1,.247,.828,.243,.176,1.97)],
          -Y,nu=9,nv=1,depth=3.3,bevel=.79)
    node('hp_shin_'+suffix,name,shinplate(.489,.609))
    sector(name,AU,form,[(0,34,76,151,154,5),
                          (.5,38,79,302,334,7),
                          (.87,42,83,420,438,9),
                          (1,48,69,467,487,10)],
           side=s,nu=7,nv=8,bevel=1.95,depth=11,bulge=1.8)
    sector(name,TI,form,[(0,-106,-49,134,149,4),
                          (.5,-106,-54,321,326,7),
                          (1,-127,-65,462,482,6)],
           side=s,nu=8,nv=6,bevel=1.93,depth=12)
    calf = sector(name,PAINT,form,[(0,75,163,137,156,4),
                                  (.28,73,173,235,243,6),
                                  (.74,81,165,395,428,9),
                                  (1,93,145,442,478,7)],
                  side=s,nu=12,nv=9,depth=13,bevel=2.11,bulge=3.21)
    inset(name,DK,calf,[(0,.17,.581,.231,.178,2.23),
                        (1,.218,.534,.633,.617,2.13)],radial(111*s),
          nu=5,nv=6,bevel=1,depth=4.7)
    for i in range(4):
        a = .303+.077*i
        inset(name,TI,calf,[(0,.25,.542,a+.04,a-.021,3.8),
                            (1,.244,.543,a+.072,a+.009,4.0)],
              radial(s*107),nu=4,nv=1,bevel=.82,depth=4.7)
    rear = sector(name,PAINT,form,[(0,143,224,132,142,6),
                                  (.39,161,256,269,282,7),
                                  (.77,165,252,401,418,7),
                                  (1,144,236,461,476,6)],
                  side=s,nu=11,nv=8,depth=13,bevel=1.96,bulge=3.4)
    inset(name,TI,rear,[(0,.164,.696,.358,.399,1.72),
                        (1,.217,.661,.414,.448,2.58)],
          Y,nu=7,nv=2,depth=4.12,bevel=1.19)
    for k in range(2):
        a = 169+18*k
        p0,p1,p2 = [form(s*a,z,d) for z,d in [(126,15),(207,22),(265,17)]]
        strut(name,DK,p0,p1,9.3)
        strut(name,TI,p1,p2,5.6)
        disc(name,AU,p1,p1-p0,10.45,12,1.68,16)
    band(name,TI,form,122,147,7,nu=24,nv=2)
    band(name,AU,form,149,161,7,nu=24,nv=1)
    band(name,DK,form,98,127,-2,nu=24,nv=3)


def boot(s,suffix,form):
    name, under = 'shell_foot_'+suffix,'joint_foot_'+suffix
    # Toe kick is elevated and splayed four degrees. Sections run from the
    # ball to the heel to keep the hard sole distinct from the soft boot.
    def foot(angle,z,d=0):
        width,front,back,cy = curve([
            (0,59,167,119,-48),(16,63,171,124,-48),(29,65,171,126,-48),
            (48,66,164,122,-47),(60,65,158,120,-46),(81,62,132,116,-43),
            (98,58,104,99,-29),(117,54,76,83,-16),(139,52,66,74,-9),
            (153,47,63,64,-4)],z)
        p = oval(0,cy,z,width,front,back,angle,d,.73)
        p.x *= 1 + .132*sin((-p.y-84)*pi/188)
        p.x += s*(165 - p.y*.076)
        p.z += 13*smooth((-p.y-152)/70)
        return p
    skin(under,SU,foot,[0,16,31,53,66,87,105,121,139],24,-8)
    # Upper shoe, tread surround and floating heel bumper.
    band(name,DK,foot,1,27,-1,nu=32,nv=2)
    band(name,TI,foot,21,34,2,nu=32,nv=1)
    band(name,DK,foot,34,56,1,nu=32,nv=2)
    toe = sector(name,PAINT,foot,[(0,-75,75,33,33,3),
                                (.56,-71,71,54,54,5),
                                (1,-50,50,77,77,4)],nu=18,nv=6,
                 bevel=2.34,depth=13,bulge=1.75,crease=lambda u,v:-3*sin(pi*u))
    inset(name,TI,toe,[(0,.168,.832,.164,.164,1.25),
                       (1,.22,.78,.342,.342,1.62)],-Y,nu=12,nv=1,depth=4,bevel=.91)
    sector(name,DK,foot,[(0,-66,66,61,61,3),
                          (1,-56,56,125,125,3)],
           nu=16,nv=6,bevel=1.52,depth=13)
    for k in range(3):
        z = 76+16*k
        sector(name,PAINT if k!=1 else AU,foot,[(0,-65,65,z,z,7),
                                               (1,-58,58,z+13,z+13,8)],
               nu=14,nv=3,bevel=1.68,depth=11,
               crease=lambda u,v:4*sin(pi*u))
    for sign in (-1,1):
        side = sign*s
        rail = sector(name,PAINT,foot,[(0,65,152,36,39,4),
                                     (.52,54,148,66,81,6),
                                     (1,60,128,121,136,7)],
                      side=side,nu=12,nv=6,depth=11,bevel=2.17)
        inset(name,AU,rail,[(0,.082,.837,.289,.218,1.55),
                             (1,.163,.811,.441,.398,1.71)],
              side*X,nu=8,nv=2,bevel=1.09,depth=4.7)
        p = V((165*s+64*side,0,103))
        disc(name,DK,p,side*X,24.5,14,1.66,22)
        ring(name,TI,p+side*X*1.8,side*X,21.6,4.4,6,22)
        disc(name,AU,p+side*X*2.52,side*X,13.4,8,1.27,18)
        bolt(name,p+side*X*3.1,side*X,6.6)
    sector(name,PAINT,foot,[(0,126,234,28,28,3),(.52,134,226,76,76,7),
                           (1,122,238,131,131,8)],nu=12,nv=6,
           bevel=2.08,depth=11,crease=lambda u,v:7*sin(pi*u))
    for i in range(2):
        z = 51+18*i
        sector(name,TI,foot,[(0,143,217,z,z,11),
                              (1,147,213,z+10,z+10,11)],
               nu=8,nv=1,bevel=1.34,depth=7)
    # Tread pads flank each emitter, keeping the luminous face off the floor.
    for sign in [-1,1]:
        for k in range(5):
            y = -163+42*k
            x = s*(165-.076*y)
            w = 51 if k<4 else 46
            pad = [(x+sign*a,y+b,0) for a,b in
                   [(w-11,-12),(w+1,-16),(w+1,13),(w-11,17)]]
            badge(name,DK,pad,-Z,depth=9,bevel=1.46)
    center = V((s*167,-26,1.18))
    ring(name,TI,center,-Z,41,7,12,30)
    ring(name,AU,center+Z*.6,-Z,32,4,9,28)
    disc(name,EM,center+Z*1.8,-Z,24,12,1.82,24)
    node('sole_'+suffix,name,center+Z*1.8)
    center = V((s*175,-127,1.18))
    ring(name,TI,center,-Z,28,5,8,24)
    disc(name,DK,center+Z*.4,-Z,21,12,1.3,20)
    ring(name,AU,center+Z*.25,-Z,17.1,2.4,4,20)
