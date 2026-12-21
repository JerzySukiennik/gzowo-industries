"""Bolt-on shells use -Y as the outward axis. Each has a second mechanical seat."""
import sys
from pathlib import Path
from math import cos,sin,pi,tau
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from toolkit import Mesh,material,empty,reset,export,RX

reset()
root=empty('Equipment')
shell=material('GI_Paint','B1B6BA',.82,.235,coat=.45)
brace=material('GI_Trim','434C58',.88,.27)
gold=material('GI_Alloy','C4AB80',.91,.25)
rubber=material('GI_Suit','101419',.17,.54)
light=material('GI_Glow','B6F4FF',.35,.17,glow=6)


def plate(g,m,w,h,d,y=0,z=0,x=0,b=.003,c=.19):
    cut=c*min(w,h)
    g.extrusion(m,[(-w*.5,h*.5-cut),(-w*.5+cut,h*.5),(w*.5-cut,h*.5),(w*.5,h*.5-cut),
               (w*.5,-h*.5+cut*1.6),(w*.5-cut,-h*.5),(-w*.5+cut,-h*.5),(-w*.5,-h*.5+cut*1.6)],d,(x,y,z),b,segments=3)


def inlet(g,p,r):
    x,y,z=p
    g.cyl(brace,p,r,.023,RX,36,.002)
    g.cyl(gold,(x,y-.012,z),r*.928,.004,RX,36,.0006)
    g.cyl(rubber,(x,y-.014,z),r*.823,.003,RX,36,.0006)
    g.cyl(light,(x,y-.016,z),r*.522,.002,RX,32,.0004)
    for k in range(12):
        a=k*tau/12
        g.box(brace,(x+r*.668*sin(a),y-.016,z+r*.668*cos(a)),(r*.125,.004,r*.25),.0004,(0,a+.35,0))


def screws(g,w,z,y):
    for s in (-1,1):
        g.cyl(brace,(w*s,y,z),.004,.003,RX,12,.0005)
        g.cyl(rubber,(w*s,y-.0017,z),.0021,.0004,RX,6,0)


def bay(name,kind):
    top=empty(name+'_'+str(kind),parent=root)
    g=Mesh(top)
    return g


def finish(g,deep,z=0):
    empty(g.parent.name+'_port',(0,-deep,z),g.parent)
    g.finish()


for kind in (1,2):
    # The emitter mount takes either a circular inductor or paired ceramic fins.
    g=bay('chest',kind)
    plate(g,brace,.09,.133,.019,.004)
    plate(g,shell,.087,.134,.009,-.007)
    if kind==1:
        inlet(g,(0,-.013,0),.059)
        for side in (-1,1):
            screws(g,.023,side*.057,-.012)
        finish(g,.026,-.058)
    else:
        plate(g,rubber,.085,.118,.007,-.014)
        for side in (-1,1):
            x=.021*side
            g.box(gold,(x,-.021,.001),(.028,.009,.101),.004,(0,-side*.235,0))
            g.box(light,(x,-.026,.001),(.018,.006,.094),.002,(0,-side*.235,0))
        plate(g,brace,.033,.022,.005,-.017,-.057)
        finish(g,.022,-.055)

    g=bay('back',kind)
    plate(g,brace,.177,.29,.066,.007,-.029)
    plate(g,shell,.158,.253,.03,-.034,-.012)
    plate(g,rubber,.105,.211,.009,-.051,-.017)
    if kind==1:
        for i in range(8):
            g.box(gold if i==0 else brace,(0,-.058,.064-i*.021),(.103,.016,.013),.002,(-.42,0,0))
        for s in (-1,1):
            for m,x in [(brace,.091),(shell,.117)]:
                g.extrusion(m,[(s*p,q) for p,q in [(.041,-.131),(.106,-.083),(x+.012,.097),(x-.029,.12),(.054,.11)]],.027,(0,-.036,0),.005)
            g.box(light,(s*.063,-.053,.052),(.005,.004,.046),.001)
        finish(g,.064,-.111)
    else:
        for s in (-1,1):
            for mat,r,h,z in [(brace,.052,.248,-.015),(shell,.055,.157,.021),(gold,.056,.014,-.068),
                              (rubber,.044,.035,-.134),(brace,.051,.041,-.142),(light,.039,.005,-.163)]:
                g.cyl(mat,(s*.059,-.074,z),r,h,count=36,bevel=.003)
            inlet(g,(s*.059,-.123,.042),.038)
        finish(g,.128,-.053)

    g=bay('shoulder',kind)
    plate(g,brace,.116,.107,.049,.001,-.014)
    if kind==1:
        plate(g,shell,.143,.115,.027,-.031,-.018,b=.006)
        g.extrusion(gold,[(-.048,.026),(.048,.026),(.032,.015),(-.032,.015)],.006,(0,-.046,0),.001)
        plate(g,brace,.071,.036,.004,-.046,-.032)
        screws(g,.049,-.041,-.045)
        finish(g,.051,-.033)
    else:
        plate(g,shell,.114,.14,.041,-.035,-.023,b=.006)
        plate(g,brace,.089,.092,.008,-.056,-.015)
        for i in range(3):
            for j in range(2):
                x=(i-1)*.025
                z=.008-j*.029
                g.cyl(rubber,(x,-.062,z),.011,.007,RX,16,.0008)
                g.cyl(gold,(x,-.066,z),.0077,.002,RX,16,.0006)
                g.cyl(brace,(x,-.067,z),.0055,.001,RX,12,0)
        finish(g,.058,-.068)

    g=bay('forearm',kind)
    plate(g,brace,.072,.178,.032,.006,.018)
    plate(g,shell,.063,.17,.028,-.012,.013)
    if kind==1:
        plate(g,brace,.047,.145,.01,-.029,.014)
        for s in (-1,1):
            g.rod(gold,(s*.019,-.034,-.076),(s*.019,-.034,.077),.005)
            g.box(light,(s*.018,-.039,.052),(.003,.003,.035),.001)
        plate(g,rubber,.034,.04,.019,-.035,-.068)
        g.cyl(light,(0,-.035,-.09),.009,.005,count=20)
        finish(g,.036,.006)
    else:
        for s in (-1,1):
            x=s*.018
            g.cyl(brace,(x,-.032,.025),.018,.136,bevel=.002)
            for i in range(6):g.cyl(gold,(x,-.032,.011+i*.01),.019,.003,count=20)
            g.cyl(gold,(x,-.032,-.065),.011,.05)
            g.cyl(rubber,(x,-.032,-.092),.016,.031)
            g.cyl(light,(x,-.032,-.108),.009,.002)
        finish(g,.053,.042)

    g=bay('shin',kind)
    plate(g,brace,.091,.195,.034,.004,-.013)
    plate(g,shell,.095,.183,.029,-.014,-.012)
    if kind==1:
        for side in (-1,1):
            g.extrusion(gold,[(side*x,z) for x,z in [(.012,.065),(.033,.072),(.039,.039),(.009,-.082)]],.008,(0,-.029,0),.001)
        screws(g,.029,.052,-.033)
    else:
        plate(g,brace,.078,.147,.008,-.029,-.007)
        for i in range(6):
            g.box(shell if i else gold,(0,-.035,-.056+i*.018),(.064-i*.002,.017,.013),.002,(.31,0,0))
    finish(g,.04,.064)

for name in ['stripe','beacon']:
    g=Mesh(empty(name,parent=root))
    plate(g,brace,.046,.026,.008,.001,b=.0015)
    plate(g,gold,.04,.022,.003,-.004,b=.0006)
    if name=='beacon':
        plate(g,rubber,.034,.017,.003,-.006,b=.0005)
        g.box(light,(0,-.008,0),(.024,.002,.006),.0008)
    else:
        for i in range(-1,2):
            g.box(brace,(i*.008,-.006,0),(.004,.002,.019),.0004,(0,.29,0))
    g.finish()

export('equipment')
