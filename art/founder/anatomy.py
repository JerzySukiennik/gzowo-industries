"""Fit an adult hm08 head to GI's fictional portrait. Millimetres in eye space.
X = subject's left, Y = up, Z = forward. The Blender pass converts units.
"""
from pathlib import Path
from collections import defaultdict, Counter
import hashlib
import subprocess
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from scipy import sparse
from scipy.ndimage import gaussian_filter
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "Niepotrzebne/founder"
CACHE.mkdir(exist_ok=True, parents=True)
REV = "30c159e4632ce72a6c0c6ec9650987cf432608cc"
BASE = f"https://raw.githubusercontent.com/makehumancommunity/mpfb2/{REV}/src/mpfb/data"
GLOBE = 15.65
IPD = 64.
SIDES = [(1,'Left'),(-1,'Right')]
ATLAS_W,ATLAS_H=1536,1344
CHART_MM=[0.,54.,80.,110.,150.,205.,261.]
CHART_PX=[0.,54.*4.435,338.,410.,490.,615.,752.]
SOURCE_HASHES = {
    'base.obj': '8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c',
    'caucasian-male-young.target.gz': 'ffe69537e53148edff2776204ba48cf3bf1f3cbc72966592c8a562ab80b07333',
    'caucasian-male-old.target.gz': '123cb7758c86aa2aa71d80ea0c8f5f4b3e96f394180edc1682e34720c4949df6',
    'universal-male-young-maxmuscle-averageweight.target.gz': '833caafc302bd9306de494f32ee1bc51d3a2e6641183329b031ac06ef0f4277e',
}


def asset(path):
    f = CACHE / path.rsplit('/',1)[1]
    if not f.exists():
        subprocess.run(["curl","-fsSL","--retry","3",f"{BASE}/{path}","-o",str(f)],check=True)
    if hashlib.sha256(f.read_bytes()).hexdigest() != SOURCE_HASHES[f.name]:
        raise ValueError(f'Unexpected asset bytes for {f.name}. Verify the pinned revision before rebuilding.')
    return f


def sat(x):
    return np.clip(x,0.,1.)


def smooth(a,b,x):
    t = sat((x-a)/(b-a))
    return t*t*(3-2*t)


def gauss(*v):
    return np.exp(-sum(a*a for a in v))


def mix(a,b,t):
    return a+(b-a)*t


def norm(v):
    return v / np.maximum(1e-8,np.linalg.norm(v,axis=-1,keepdims=True))


def normals(p,f):
    n = np.zeros_like(p)
    w = np.cross(p[f[:,2]]-p[f[:,0]],p[f[:,3]]-p[f[:,1]])
    for i in f.T:
        np.add.at(n,i,w)
    return norm(n)


def cc(vert_count,faces):
    """Catmull-Clark as a reusable sparse operator for every shape and attribute."""
    edges = np.stack((faces,np.roll(faces,-1,axis=1)),axis=2).reshape(-1,2)
    unique,ids,count = np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True)
    assert count.max()==2
    ids=ids.flatten()
    ne,nf,nv=len(unique),len(faces),vert_count
    rng=np.arange
    def map_to(rows,cols,n,m):
        r=sparse.csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(n,m))
        return sparse.diags(1./np.maximum(r.sum(axis=1).A.ravel(),1.))@r
    I=sparse.eye(nv,format='csr')
    F=map_to(np.repeat(rng(nf),4),faces.ravel(),nf,nv)
    H=map_to(np.repeat(rng(ne),2),unique.ravel(),ne,nv)
    W=sparse.diags((count==2)*.5)
    E=H+W@(map_to(ids,np.repeat(rng(nf),4),ne,nf)@F-H)
    avg=map_to(unique.ravel(),np.repeat(rng(ne),2),nv,ne)
    n=np.bincount(unique.ravel(),minlength=nv)
    div=sparse.diags(1./np.maximum(n,1))
    V=I+div@(2*avg@H+map_to(faces.ravel(),np.repeat(rng(nf),4),nv,nf)@F-3*I)
    border=unique[count==1]
    B=map_to(border.ravel(),np.repeat(np.where(count==1)[0],2),nv,ne)@H
    V+=sparse.diags(np.isin(rng(nv),border)*1.)@(.5*(B+I)-V)
    ids=ids.reshape(-1,4)+nv
    return sparse.vstack([V,E,F],format='csr'), np.column_stack((faces.ravel(),ids.ravel(),
                         np.repeat(rng(nf)+nv+ne,4),np.roll(ids,1,1).ravel()))


def jaw_motion(p):
    """Condylar hinge followed by the forward glide of the mandible."""
    x,y,z = p.T
    a = .302
    y0,z0 = y+36,z+58
    return np.column_stack((np.zeros_like(x),y0*(np.cos(a)-1)-z0*np.sin(a)-1.4,
                            y0*np.sin(a)+z0*(np.cos(a)-1)+3.8))


def sphere_z(x,y):
    # The clear lens is steeper than the sclera.
    d2=(x-IPD/2)**2+y*y
    return np.sqrt(np.maximum(.001,GLOBE*GLOBE-d2)) + .61*sat(1-d2/41.)**2


class Founder:
    def __init__(self,route):
        self.route=route
        self.complex=route=='B'
        self.load_base()
        self.form()
        self.build_masks()
        self.build_lids()
        self.make_uv()
        self.expressions()
        self.finish()

    def load_base(self):
        groups=defaultdict(list)
        verts=[]
        for line in asset("3dobjs/base.obj").open():
            t=line.split()
            if not t: continue
            if t[0]=='v': verts.append([float(w) for w in t[1:4]])
            elif t[0]=='g': g=t[1]
            elif t[0]=='f': groups[g].append([int(w.split('/')[0])-1 for w in t[1:]])
        p=np.asarray(verts)
        for t,b in [('caucasian-male-young',.84),('caucasian-male-old',.16),
                    ('universal-male-young-maxmuscle-averageweight',.34)]:
            k=np.loadtxt(asset('targets/macrodetails/'+t+'.target.gz'))
            p[k[:,0].astype(int)]+=k[:,1:]*b
        p*=100
        p[:,1:]-=p[np.array(groups['joint-l-eye'])].mean(axis=(0,1))[1:]
        f=np.array(groups['body'])
        f=f[p[f,1].min(axis=1)>-163]
        self.raw=p
        base=np.unique(f)
        self.mirror=np.arange(len(p))
        dist,idx=cKDTree(p[base]).query(p[base]*[-1,1,1])
        self.mirror[base]=base[idx]
        assert dist.max()<.1
        # Identify edge loops from their two adjacent anchor vertices.
        self.neighbours=A=defaultdict(dict)
        for row in f:
            for i,j,k in zip(row,np.roll(row,-1),np.roll(row,-2)):
                A[j][i]=k
        self.lids=np.array([self.loop(*edge) for edge in [
            (7773,7774),(7747,7748),(13353,13352),(6784,6785),(11466,11465),
            (6786,6787),(6788,6789),(11514,11515),(6873,6874),(6929,6930),
            (6946,6947),(6952,6953)]])
        self.lips=np.array([self.loop(*edge) for edge in [
            (605,7342),(588,7327),(571,7312),(554,7297),(537,7282),(520,7267),
            (474,7229),(468,7224),(509,7257),(467,7223),(466,7222),(455,7214),
            (362,7118),(5342,11945)]])
        # Preserve the waterline and remove the buried eye proxy under each globe.
        keep=np.ones(len(p),bool)
        for loop,seed in [(self.lids[0],7799),(self.mirror[self.lids[0]],self.mirror[7799])]:
            keep[self.flood(loop,seed)]=False
        self.faces=f[keep[f].all(axis=1)]
        self.keys={}

    def loop(self,i,j):
        row=[i]
        while j!=row[0]:
            row.append(j)
            adj=self.neighbours[j]
            assert len(adj)==4
            i,j=j,adj[adj[i]]
        return row

    def flood(self,edge,point):
        todo=[point]
        done=set()
        block=set(edge)
        while todo:
            i=todo.pop()
            if i in done or i in block: continue
            done.add(i)
            todo.extend(self.neighbours[i].keys())
        return list(done)

    def form(self):
        # Rebuild the skull, jaw, cheek plane and the bridge independently of UVs.
        u,v,w=self.raw.T
        a=np.abs(u)
        frontal=smooth(-78,-10,w)
        jaw=gauss((v+81)/37)*smooth(-94,-30,w)
        ear=smooth(-31,-61,w)*smooth(-131,-92,w)*smooth(56,76,a)*smooth(25,2,v)*smooth(-81,-54,v)
        lip=gauss((v+71)/17,(a-16)/29)*smooth(-12,10,w)
        cheek=gauss((v+21)/27,(a-45)/20)*frontal
        nose=gauss((v+40)/16,a/19)*smooth(12,26,w)
        x=u*(1.079+.041*frontal+.105*jaw+.073*lip-.046*ear)
        x+=np.sign(u)*(2.6*cheek+(1.35 if self.complex else -1.5)*jaw*smooth(18,38,a))
        # Taper the neck into the pressure suit without carrying the shoulders.
        neck=smooth(-82,-126,v)*smooth(-14,-62,w)
        theta=np.arctan2(u,w+96.)
        tendon=gauss((np.abs(theta)-1.04-.0094*(v+113))/.216)*neck
        radius=51.2+6.6*smooth(-112,-160,v)+3.3*tendon
        x=mix(x,np.sin(theta)*radius,neck)
        y=PchipInterpolator([-166,-145,-115,-99,-80.4,-71.8,-70.44,-63.7,-50.7,-43.1,-40,0,60,109],
                            [-176,-154,-131,-113,-90,-80.2,-79.75,-72.6,-53.9,-47.6,-43,0,66,119.35],
                            extrapolate=True)(np.maximum(v,-180))
        y+=1.25*gauss((v+74)/19,(a-19)/16)*frontal
        y-=2.2*ear
        z=mix(w,.9*w,smooth(-48,12,w))
        z+=1.4*cheek+1.6*jaw-1.6*lip-.55*nose
        z+=2.25*gauss((v+101)/12,a/27)*frontal
        z-=1.1*gauss((v+90)/4.3,a/21)*frontal
        z+=1.9*gauss((v-12)/9,(a-32)/26)*frontal
        z+=3.0*gauss((v+49)/30,(a-38)/20)*frontal
        z+=.95*gauss((v+45)/5,(a-11)/5)*nose
        larynx=gauss(theta/.205,(v+138.)/11.)
        z=mix(z,-92.+np.cos(theta)*(54.6+2.6*tendon+4.15*larynx),neck)
        boundary=Counter(tuple(sorted((i,j))) for row in self.faces for i,j in zip(row,np.roll(row,1)))
        rim=[u for edge,n in boundary.items() if n==1 for u in edge if v[u]<-112.]
        y[rim]=-175.
        # The lower jaw and occipital plane ease into the throat.
        y=mix(y,.94*y-7.7,smooth(-125,-145,y))
        # Mild asymmetry in the lip line, glabella, septum, brow, and chin.
        if self.complex:
            x+=1.47*nose+.70*lip-.55*jaw
            y+=.44*lip*np.sign(x)+1.4*gauss((v-15)/8,(u+35)/20)*frontal
            z-=1.6*gauss((v+54)/16,(a-47)/14)*frontal
            z+=1.7*gauss((v+18)/11,(a-48)/16)*frontal
            z+=1.1*gauss((v-13)/13,(a-18)/20)*frontal
            # A smoother philtrum and a subtle mental crease.
            z-=.68*gauss((v+101)/5.5,u/4)*frontal
            y-=.72*gauss((v+37)/8,(u-8)/9)*frontal
        self.p=np.stack([x,y,z],axis=1)
        self.ear=ear

    def build_masks(self):
        p=self.p
        x,y,z=p.T
        a=np.abs(x)
        upper=np.zeros(len(p))
        lower=np.zeros(len(p))
        lower_jaw=smooth(-76,-88,y)
        cheek_weight=smooth(-54,-18,z)
        lip_region=np.zeros(len(p))
        rad=np.arange(38)
        d=np.minimum(rad,38-rad)
        self.inner=inner=np.zeros(len(p))
        inner[self.flood(self.lips[6],520)]=1.
        for ring,row in enumerate(self.lips):
            top=smooth(12.35,9.3,d)
            bottom=smooth(10.2,13.4,d)
            # The commissure glides gradually. A hard threshold would give
            # an open mouth straight vertical sides.
            corner=np.array([0.,0.,0.,0.,.01,.04,.10,.18,.28,.39,.485,
                             .57,.644,.714,.783,.85,.938,.975,.999,1.])[d]
            strength=[.18,.38,.55,.72,.92,.99,1,1,1,1,.98,.90,.65,.3][ring]
            upper[row]=top*strength
            lower[row]=bottom*strength
            lower_jaw[row]=corner
            lip_region[row]=strength
        # Resolve the original one-millimetre parting of the lips into a relaxed seal.
        q=gauss(a/24)
        p[:,1]-=.48*q*upper
        p[:,1]+=.31*q*lower
        self.lip=(upper,lower,lip_region)
        jaw=lower_jaw.copy()
        jaw=mix(jaw,smooth(-58,-108,y),.66*smooth(28,66,a))
        jaw*=smooth(-72,-28,z)*smooth(-167,-134,y)
        jaw[self.lips[:9]]=lower_jaw[self.lips[:9]]
        jaw*=1.-.18*smooth(32,64,a)
        self.jaw=jaw

    def build_lids(self):
        # Ring order runs from the socket towards the cheek.
        self.rim=[]
        self.blink=[]
        self.ring_values=[]
        arc_x=np.array([36,32,28,24.5,21.8,20.1,18.3,17.1,17.4,18.7,20.5,22,24.5,28,32,36.3,
                        40,42.6,44.2,44.95,45.68,46.18,46.4,46.2,45.35,44.3,42.8,39.6])
        arc_y=np.array([3.06,3.54,3.12,2.04,.56,-.92,-2.16,-3.35,-4,-4.13,-3.68,-3.47,-3.78,
                       -4.43,-4.94,-4.88,-4.34,-3.77,-3.2,-2.96,-2.73,-2.6,-2.45,-2.25,-1.47,
                       -.3,.95,2.22])
        r=np.arange(28)
        top=(r<=7)|(r>=22)
        low=~top
        zone=smooth(17.,23.4,arc_x)*smooth(46.75,41.,arc_x)
        water=np.array([-.65,-.31,-.23,0,.49,1.52,2.4,3.15,4.36,5.51,7.15,9.92])
        # Eyelid visibility factors and radial profiles.
        for sign,side in SIDES:
            rings=self.lids if sign==1 else self.mirror[self.lids]
            a_y=arc_y.copy()
            if self.complex:
                a_y+=(.13 if sign==1 else -.18)*zone*np.where(top,1.,-.5)
                # The cheek supports the temporal corner. The lowest point of
                # the lower margin is slightly lateral to the pupil.
                a_y+=low*zone*(.58*gauss((arc_x-23.4)/4.2)
                                   +.71*gauss((arc_x-42)/4.5)-.26*gauss((arc_x-34)/4.7))
            else:
                a_y+=np.where(top,.93*zone,-.33*zone)
            rest=self.p[rings].copy()
            blink=[]
            for n,row in enumerate(rings):
                base=rest[n]
                xx=arc_x+sign*(base[:,0]-rest[3,:,0])*.92
                if n<=2:
                    xx=arc_x+sign*(rest[2,:,0]-rest[3,:,0])*.36
                xx=mix(xx,sign*base[:,0],smooth(5.,11.3,n))
                extrap_y=(base[:,1]-rest[3,:,1])*.98
                if n<=2:
                    extrap_y=np.where(top,.12,-.12)
                yy=a_y+extrap_y
                yy=mix(yy,base[:,1]+.28*zone,smooth(5.,11.8,n))
                h=np.abs(xx-32)
                # Front wall is tangent to the globe, with a round free margin and a recessed crease.
                outer=base[:,2]+1.15
                fold=np.where(top,-.72*gauss((n-7.45)/1.31),-.47*gauss((n-8.3)/1.29))
                thickness=[-2.95,-.89,.25,1.32,1.68,1.75,1.59,1.3,1.28,1.55,1.66,1.42][n]
                if self.complex:
                    roll=low*zone
                    yy+=roll*(.23*gauss((n-2.2)/1.15)-.23*gauss((n-5)/1.44))
                    thickness+=roll*(.43*gauss((n-4.1)/1.32)-.18*gauss((n-6.7)/1.25))
                contact=sphere_z(xx,yy)+thickness
                skew=smooth(28,16,xx)*10.25+smooth(37,47,xx)*5.82
                edge=np.maximum(contact,skew+thickness)
                edge=mix(edge,outer,.51*smooth(37,47,xx)+.62*smooth(25,17,xx))
                zz=mix(edge,outer,smooth(4.1,10.5,n))+fold
                zz=np.maximum(zz,sphere_z(xx,yy)+np.minimum(thickness,.53))
                if n<2: zz-=.5
                if n==0: zz-=2.1
                now=np.column_stack([sign*xx,yy,zz])
                self.p[row]=now
                # Both margins meet on the arc of the same sphere. Slight overtravel
                # at the two hidden rings prevents a sclera sliver at full closure.
                seam=-2.83-.45*gauss((xx-32)/8)-.25*smooth(24.,17.,xx)
                w=[1.,1.,1.,1.,.94,.76,.58,.47,.29,.12,.04,.0][n]
                if n<=3:
                    # Preserve contact when upward gaze is added to a blink.
                    yb=seam+np.where(top,-.51,.44)
                    yb=mix(yy,yb,smooth(16.5,19.3,xx)*smooth(46.9,44.5,xx))
                else:
                    yb=yy+w*np.where(top,seam-a_y,seam-a_y)*zone
                zb=zz+(sphere_z(xx,yb)-sphere_z(xx,yy))*zone
                zb+=np.where(top,.24,-.1)*zone*w
                zb=np.maximum(zb,sphere_z(xx,yb)+np.minimum(thickness,.46))
                blink.append(np.stack((xx*0,yb-yy,zb-zz),axis=1))
            self.rim.append(rings)
            self.blink.append(np.array(blink))
            self.ring_values.append((top,zone))

    def make_uv(self):
        x,y,z=self.p.T
        a=np.abs(x)
        # Preserve frontal registration, then unwrap about the cranial axis.
        # Avoid mirrored strips across the cheeks and stretching onto the throat.
        side=smooth(-31,-102,z)
        under=np.maximum(smooth(-130,-148,y),smooth(-85,-126,y)*smooth(-11,-61,z))
        scalp=smooth(68,89,y)
        phi=np.degrees(np.arctan2(a,.8*(z+76.+16.*under)))
        q=a+.73*np.logaddexp(0.,(1.-z)/3.)*3.*smooth(28,48,a)
        ax=mix(q,phi*1.45,smooth(4,-27,z))
        cx=629+2.6*gauss((y+5)/70)+5.7*gauss((y+46)/14,x/23)
        py=549-y*4.238
        px=cx+np.sign(x)*np.interp(ax,CHART_MM,CHART_PX)
        # The pinna faces obliquely to the head. Give its local relief a UV
        # component along X to avoid stretching along the outer helix.
        px+=np.sign(x)*(a-75.)*2.35*self.ear
        px+=3.5*gauss((y+44)/15,x/20)
        py+=2.2*gauss((y+49)/12,x/19)
        py-=2.75*gauss((y+81)/15,x/44)
        # Approximate socket, beard and ear occlusion for the game shader.
        ear=self.ear
        self.tint=np.ones((len(x),4))
        self.tint[:,:3]=[.87,.91,.975]
        self.tint[:,:3]*=1-.19*side[:,None]
        self.tint[:,:3]*=1-.42*under[:,None]
        self.tint[:,:3]*=1-.61*scalp[:,None]
        self.tint[:,:3]*=mix(np.ones((len(x),3)),np.array([.92,.72,.71]),ear[:,None])
        self.tint[:,:3]*=1-.48*gauss(x/23,(y+51)/4)[:,None]*smooth(39,29,z)[:,None]
        self.tint[:,:3]*=1-.36*gauss(x/33,(y+81)/2.6)[:,None]*smooth(25,16,z)[:,None]
        self.tint[:,:3]*=mix(np.ones((len(x),3)),np.array([.135,.045,.04]),self.inner[:,None])
        for ring,n in zip(self.lips[:7],[.08,.12,.13,.16,.21,.38,.71]):
            self.tint[ring,:3]=np.array([.85,.56,.58])*n
        self.tint[self.lips[7],:3]*=[.95,.85,.85]
        for (s,_),rings in zip(SIDES,self.rim):
            # UVs along the closed opening never sample the painted sclera or iris.
            ex=np.array([36.,32.,28.,24.5,21.8,20.1,18.3,17.1,17.4,18.7,20.5,22.,24.5,28,32,36.3,
                         40,42.6,44.2,44.95,45.68,46.18,46.4,46.2,45.35,44.3,42.8,39.6])
            uy=np.array([531,530,532,538,546,552,557,562,569,569,567,568,569,572,575,575,
                        572,569,567,566,565,564,563,562,558,551,543,535])
            for n,r in enumerate(rings[:9]):
                t=smooth(3,8.5,n)
                oy=self.p[r,1]-self.p[rings[3],1]
                ox=self.p[r,0]-self.p[rings[3],0]
                target_x=632+s*(ex*4.45)+ox*4.3
                # Reserve a separate strip of periocular skin for the part
                # of the tarsal plate exposed only when the lid closes.
                arc=(np.arange(28)<=7)|(np.arange(28)>=22)
                follow=np.where(arc,smooth(18.5,26.,ex)*smooth(46.3,40.,ex),0.)
                stretch=np.interp(n,[0,3,4,5,6,7,8],[19.,19.,15.,11.,6.,2.,0.])
                target_y=uy-oy*3.1+(1 if s<0 else 0)+stretch*follow
                px[r]=mix(target_x,px[r],t)
                py[r]=mix(target_y,py[r],t)
                if n<=2:
                    self.tint[r,:3]=[.91,.54,.52]
                    px[r]=target_x
                    py[r]=uy+np.where(arc,-2.,1.)+stretch*follow
                if n==3: self.tint[r,:3]*=np.where(arc,.46,.66 if self.complex else .46)[:,None]
                if n==4: self.tint[r,:3]*=.80
        self.uv=np.stack((sat((px+ATLAS_W*.5-631)/ATLAS_W),sat(1-py/ATLAS_H)),axis=1)
        # Offset duplicate samples at the nape, the only cylindrical seam.
        self.uv[(z < -91)&(a<.01),0]=.992

    def expressions(self):
        p=self.p
        x,y,z=p.T
        a=np.abs(x)
        top,bot,lip=self.lip
        face=smooth(-46,-4,z)*(1-.98*self.inner)
        outside=smooth(-72,-3,z)*(1-.82*self.inner)
        nose=gauss((y+47)/14,a/21)*smooth(9,24,z)
        eyelids=np.zeros(len(x))
        def add(name,X=0,Y=0,Z=0):
            delta=np.column_stack(np.broadcast_arrays(X,Y,Z,x)[:3]).astype(float)
            # Sparse keys without far-field floating point drift.
            delta[np.linalg.norm(delta,axis=1)<.008]=0.
            self.keys[name]=delta
            return delta

        for rings in self.rim:
            eyelids[rings]=np.repeat(np.array([1.,1.,1.,1.,1.,1.,1.,.98,.83,.49,.21,.03])[:,None],28,axis=1)
        brow=gauss((y-14.5)/16)*face*(1-eyelids)*smooth(59,46,a)
        frown=gauss(a/11,(y-17)/14)*face
        wrinkle=np.cos((y-28)*1.06+.0014*x*x)*gauss((y-37)/10,x/43)*face
        add('browInnerUp',-.62*brow*np.tanh(x/6)*gauss(x/15),
            8.6*brow*gauss(a/23)+.4*wrinkle,1.08*brow*gauss(a/28)+.54*wrinkle)
        jaw=jaw_motion(p)*self.jaw[:,None]
        # The corner is tethered to both mandibular and maxillary tissue.
        jaw*=1.-.29*gauss((a-29)/13,(y+80)/15)[:,None]
        jaw[:,0]-=.109*x*lip
        jaw[:,1]+=(2.88*top-5.77*bot)*gauss(a/21.)
        jaw[:,2]+=.77*bot*gauss(a/22.)
        add('jawOpen',*jaw.T)
        add('jawForward',0,-.8*self.jaw,7.4*self.jaw)
        round_mouth=gauss(x/36,(y+80)/18)*smooth(-11,9,z)
        add('mouthClose',0,-jaw[:,1]*round_mouth*.9+top*.62,-jaw[:,2]*round_mouth*.64)
        add('mouthFunnel',-x*(.21*lip+.12*round_mouth),4.4*(top-bot)*gauss(a/19),5.5*lip+2.7*round_mouth)
        add('mouthPucker',-x*(.26*lip+.112*round_mouth),1.9*(bot-top)*gauss(a/22),7.4*lip+3.1*round_mouth)
        add('mouthRollLower',0,2.7*bot,-5.7*bot)
        add('mouthRollUpper',0,-2.5*top,-6.2*top)
        add('mouthShrugLower',0,3.8*bot+4.4*face*gauss(x/24,(y+95)/13),2.3*bot)
        add('mouthShrugUpper',0,3.9*top+1.6*face*gauss(x/21,(y+66)/8),2.9*top)
        puff=gauss((a-46)/22,(y+65)/28)*outside
        add('cheekPuff',7.9*np.sign(x)*puff,1.8*puff,5.4*puff)
        for ii,(s,side) in enumerate(SIDES):
            side_mask=smooth(-9,9,x*s)
            hemi=smooth(-2.2,3.2,x*s)
            brow_in=gauss((a-16)/20.5)*brow*side_mask
            furrow=frown*side_mask*np.sin(x*1.1)
            add('browDown'+side,-2.65*s*brow_in,-5.7*brow_in,1.13*brow_in+1.17*s*furrow)
            brow_out=gauss((a-41)/19)*brow*side_mask
            add('browOuterUp'+side,1.15*s*brow_out,8*brow_out,.78*brow_out+.38*wrinkle*hemi)
            rings=self.rim[ii]
            rim,zone=self.ring_values[ii]
            add('eyeBlink'+side)[rings]=self.blink[ii]
            crow=gauss((x*s-50)/6.7,(y+4)/6.2)*face*np.sin(1.48*y-.07*a)
            add('eyeSquint'+side,Y=1.3*gauss((x*s-36)/22,(y+10)/9)*face,Z=.46*crow)
            for name in ['eyeWide','eyeLookUp','eyeLookDown','eyeLookIn','eyeLookOut']:
                add(name+side)
            for j,row in enumerate(rings):
                influence=[1.,1.,1.,1.,.94,.85,.67,.55,.44,.28,.14,.08][j]
                w=zone*influence
                xx=s*x[row]
                yy=y[row]
                for name,dy in [('eyeWide',np.where(rim,3.5,-1.30)),
                                ('eyeSquint',np.where(rim,-1.0,2.9)),
                                ('eyeLookUp',np.where(rim,2.12,1.18)),
                                ('eyeLookDown',np.where(rim,-3.18,-.9)),
                                ('eyeLookIn',np.where(rim,-.39,.16)),
                                ('eyeLookOut',np.where(rim,-.34,.08))]:
                    dy=dy*w
                    dx=w*.83*(-1 if name=='eyeLookIn' else (1 if name=='eyeLookOut' else 0))
                    dz=sphere_z(xx+dx,yy+dy)-sphere_z(xx,yy)
                    self.keys[name+side][row]=np.column_stack([s*dx,dy,dz])
            malar=gauss((x*s-42)/22,(y+24)/16)*outside*(1-.82*eyelids)
            add('cheekSquint'+side,1.7*s*malar,5.9*malar,3.6*malar+.48*crow)
            snarl=gauss((x*s-14)/15,(y+46)/16)*face*(1-.98*eyelids)
            add('noseSneer'+side,-1.27*s*snarl,4.4*snarl+2.9*top*side_mask,2.22*snarl)
            add('jaw'+side,7.6*s*self.jaw,-.66*self.jaw,-.61*self.jaw)
            add('mouth'+side,s*(5.2*lip+4.5*round_mouth),0,-1.7*side_mask*round_mouth)
            corner=gauss((x*s-27)/15,(y+80)/12)*smooth(-12,10,z)
            fold=gauss((x*s-(20-.46*(y+51)))/3.3,(y+69)/19)*face
            cheek=gauss((x*s-40)/22,(y+55)/23)*outside
            smile=corner+.23*lip*side_mask
            add('mouthSmile'+side,s*(6.4*smile+1.6*cheek),8.35*smile+3.54*cheek+2.91*top*side_mask,
                -4.5*smile+2.35*cheek-1.32*fold)
            add('mouthFrown'+side,-.95*s*corner,-7.1*corner-1.7*bot*side_mask,2.6*corner)
            add('mouthDimple'+side,2.66*s*corner,2.14*corner,-4.38*corner-1.64*fold)
            add('mouthStretch'+side,7.65*s*(corner+.29*lip*side_mask),-.93*corner,-3.8*corner)
            add('mouthPress'+side,.4*s*corner,(bot-top)*side_mask*2.7,-3.35*lip*side_mask)
            lower=bot*side_mask
            upper=top*side_mask
            add('mouthLowerDown'+side,s*1.79*lower,-7.65*lower,-1.89*lower)
            add('mouthUpperUp'+side,-s*1.73*upper,7.13*upper+1.36*snarl,-.79*upper-.77*fold)
        # G-load acts on flesh, with the hard landmarks pinned.
        slack=(gauss((a-45)/21,(y+46)/32)+.41*gauss(a/25,(y+95)/26))*outside
        add('loadDown',.96*np.sign(x)*slack,-4.9*slack,-2.75*slack)
        add('loadLeft',5.1*slack,-.75*slack,-2.75*slack)
        add('loadRight',-5.1*slack,-.75*slack,-2.75*slack)
        add('swallow',0,3.1*gauss(x/18,(y+152)/12)*smooth(-71,-41,z),
                      4.1*gauss(x/15,(y+154)/9)*smooth(-71,-41,z))

    def finish(self):
        used,ids=np.unique(self.faces.ravel(),return_inverse=True)
        self.live=used
        S,F=cc(len(used),ids.reshape(-1,4))
        self.S=S
        self.V=S@self.p[used]
        self.F=F
        self.C=S@self.tint[used]
        angles=self.uv[used,0]*2*np.pi
        angle=np.arctan2(S@np.sin(angles),S@np.cos(angles))
        self.U=np.column_stack(((angle/(2*np.pi))%1,S@self.uv[used,1]))
        self.D={key:S@d[used] for key,d in self.keys.items()}
        self.N=normals(self.V,F)
        self.head={"nodes":{},"materials":{}}
        self.put("Face","Skin",self.V,F,self.C,self.U,self.D)

    def put(self,name,mat,p,f,c=None,uv=None,d=None,parent='Founder',pivot=(0,0,0)):
        node={"material":mat,"parent":parent,"pivot":np.asarray(pivot),"points":np.asarray(p),
              "faces":np.asarray(f),"uv":uv,"color":c,"keys":{}}
        if d:
            for k,v in d.items():
                if np.any(np.abs(v)>.001):
                    node["keys"][k]=v
        self.head["nodes"][name]=node
        return node

    def save(self):
        import json
        meta={}
        fields={}
        for name,val in self.head['nodes'].items():
            meta[name]={k:val[k] for k in ('material','parent')}
            meta[name]['keys']=list(val['keys'])
            for k in ('pivot','points','faces','uv','color'):
                if val[k] is not None:
                    fields[name+'_'+k]=np.asarray(val[k],dtype=np.int32 if k=='faces' else np.float32)
            for key,delta in val['keys'].items():
                fields[name+'_key_'+key]=delta.astype(np.float32)
        np.savez(CACHE/f'head{self.route}.npz',meta=json.dumps(meta),**fields)
        print('Saved',self.route,sum(len(b['points']) for b in self.head['nodes'].values()),'vertices')
