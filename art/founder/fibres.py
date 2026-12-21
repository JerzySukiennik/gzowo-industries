"""Parametric scalp, swept guide cards, silhouette fibres and facial hair."""
from scipy.interpolate import RectBivariateSpline
from anatomy import *
from detail import grid_faces, image, noise


class Scalp:
    def __init__(self,v):
        self.v=v
        self.rng=np.random.default_rng(411)
        # Horizontal skull sections in polar coordinates about the crown.
        self.radius=RectBivariateSpline(
            np.array([-90,-80,-60,-44,-30,-12,5,20,43,55,69,81,92,103,113,119]),
            np.arange(0,181,15),np.array([
                [79,76,79,69,75,64,59,61,61,58,58,57,57],
                [78,79,78,81,76,68,64,64,61,58,57,57,57],
                [80,79,79,83,79,71,68,67,63,60,59,59,59],
                [93,78,83,85,81,74,71,69,68,65,63,64,64],
                [83,69,80,89,84,76,74,72,72,70,68,68,69],
                [81,75,81,88,84,75,76,77,77,75,74,73,75],
                [78,77,83,89,83,75,76,78,79,78,78,78,78],
                [81,84,88,89,81,75,77,80,80,80,79,78,78],
                [78,80,83,83,77,74,76,80,79,79,79,77,78],
                [76,78,81,81,75,73,74,78,78,77,77,75,75],
                [73,74,77,77,73,71,72,74,75,74,74,72,72],
                [69,70,71,72,69,67,67,71,71,70,70,66,65],
                [63,63,64,65,63,61,63,62,63,63,63,60,58],
                [53,53,53,52,52,50,50,51,52,52,52,45,48],
                [33,34,34,33,33,37,35,33,39,38,34,43,43],
                [0]*13]),kx=2,ky=2)
        self.border=PchipInterpolator([0,13,28,40,47,53,59,63,67,70,74,77,80,84,89,96,103,109,115,124,153,180],
                [71,73,76,73,67,53,36,22,6,-13,-23,-10,-4,4,8,7,-4,-27,-51,-69,-79,-78])
        self.full=.62 if v.complex else .28

    def hairline(self,a):
        phi=np.degrees(a)
        return self.border(np.abs((phi+180)%360-180))+.94*np.sin(9*a)+.8*np.sin(17*a)+.6*np.cos(35*a)

    def skin(self,a,y):
        phi=np.abs((np.degrees(a)+180)%360-180)
        radius=self.radius.ev(y,phi)
        n=norm(np.stack((np.sin(a),.69*y/np.sqrt(np.maximum(.001,119.01**2-y*y)),.83*np.cos(a)),axis=-1))
        p=np.stack([radius*np.sin(a),y,-76+radius*np.cos(a)/.8],axis=-1)
        return p,n

    def volume(self,a,y):
        # Taper from the skin to a short fade. Extra length in front is
        # swept across the crown, with the temples cropped close.
        edge=y-self.hairline(a)
        front=smooth(-.32,.89,np.cos(a))
        crown=smooth(39.,108.,y)
        full=self.full
        cut=1.6+1.6*full+(2.6+5.25*full)*crown
        cut+=front*crown*(.9+3.45*full)
        ridges=np.sin(18*a+.10*y)+.55*np.sin(29*a+.079*y+1.2)+.32*np.sin(37*a+.17*y)
        cut+=ridges*(.28+full*.61*crown)*smooth(116.,96.,y)
        return mix(-1.85,cut,smooth(-3.5,9.+5.*front,edge))

    def shell(self):
        n,m=30,133
        a=np.broadcast_to(np.linspace(-np.pi,np.pi,m)[None,:],(n,m))
        e=np.linspace(0.,1.,n)[:,None]
        b=self.hairline(a)-2.9
        y=mix(b,118.988,np.sin(e*np.pi/2.0))
        p,normal=self.skin(a,y)
        d=self.volume(a,y)
        p+=d[...,None]*normal
        p[-1,:,0]=0
        p[-1,:,2]=-76.
        p[-1,:,1]=np.median(p[-1,:,1])
        q=self.rng.uniform(.51,.81,(n,m))*mix(.65,.97,smooth(0.,12.,y-b))
        q=q.reshape(-1,1)
        c=np.column_stack([q,q*.94,q*.89,1+0*q])
        # Each growth line curves back around the temple into the crown.
        radial=np.arcsin(y/119.)
        sweep=(radial-.66)*(.19*np.cos(a)-.44*np.sin(2*a))
        u=a/(2*np.pi)+.5+sweep/(2*np.pi)
        uv=np.stack([u,(radial+1.)/2.61],axis=-1).reshape(-1,2)
        self.v.put('Scalp','HairRoot',p.reshape(-1,3),grid_faces(n,m),c,uv,parent='Hair')

    def flow(self,count,flyaway):
        # Grow card centrelines in spherical coordinates on the actual skull.
        # Projecting only once on a tangent plane leaves a blocky shelf above
        # the forehead and loses contact behind the ear.
        rng=self.rng
        n=8 if not flyaway else 7
        t=np.linspace(0.,1.,n)[None,:]
        a=rng.uniform(-np.pi,np.pi,count)[:,None]
        focus=rng.random(count)<.34
        a[focus,0]=rng.uniform(-1.36,1.36,focus.sum())
        b=self.hairline(a)
        root=rng.uniform(0.,1.,(count,1))**1.25
        edge=rng.random(count)<(.29 if flyaway else .20)
        root[edge,0]=rng.uniform(-.025,.045,edge.sum())
        y0=mix(b,117.,root)-rng.uniform(0.,2.8,(count,1))
        y0=np.minimum(y0,117.)
        front=smooth(-.25,.93,np.cos(a))
        top=smooth(41.,98.,y0)
        full=self.full
        elev=np.arcsin(y0/119.)
        direction=np.stack([np.sin(a)*np.cos(elev),np.sin(elev),np.cos(a)*np.cos(elev)],axis=-1)
        # Combed backwards with a slight part over the left temple.
        sway=.11*np.sin(11*a)+.14*np.cos(8*a+.075*y0)
        slope=rng.uniform(-.09,.09,(count,1))+sway
        vx=-.17-.48*(1. if self.v.complex else full)*front+.29*np.sin(a)+slope
        vy=.76+.13*np.cos(5*a)+.19*slope
        vz=-.50-.48*top-.16*front
        guide=np.stack([vx,vy,vz],axis=-1)
        tangent=norm(guide-direction*np.sum(guide*direction,axis=-1,keepdims=True))
        across=norm(np.cross(direction,tangent))
        wave=rng.uniform(0.,2*np.pi,(count,1))
        speed=rng.uniform(2.5,5.55,(count,1))
        step=rng.uniform(.74,1.28,(count,1))
        radius=(94.+14.*top)
        length=(14.+13.*top+full*(5.+17.*front))*step
        if flyaway:length*=rng.uniform(.43,.88,(count,1))
        arc=length*t/radius
        bend=(.75+2.6*full*top)*np.sin(speed*t+wave)*np.sin(np.pi*t)/radius
        path=norm(direction*np.cos(arc[...,None])+tangent*np.sin(arc[...,None])+across*bend[...,None])
        angle=np.arctan2(path[:,:,0],path[:,:,2])
        y=path[:,:,1]*118.985
        base,sn=self.skin(angle,y)
        offset=self.volume(angle,y)
        amplitude=(1.34+full*(1.55+1.84*top))*step
        if flyaway:amplitude*=rng.uniform(1.13,1.88,(count,1))
        lift=amplitude*np.sin(np.pi*t)**.93
        lift+=.55*np.sin(speed*t+wave)+rng.uniform(-1.3,-.03,(count,1))
        lift-=1.4*smooth(.65,1.,t)
        p=base+sn*(offset+lift)[...,None]
        width=(.69+np.sin(t*np.pi)*.34)*(1.-.94*t*t*t)
        if flyaway:
            width=width*rng.uniform(.049,.115,(count,1))
        else:
            width=width*rng.uniform(1.83,4.03,(count,1))*(1.+.11*top)
            # Narrow the base before it reaches the forehead. A gradient at
            # the texture edge alone can disappear in the smaller mip levels.
            width*=.21+.79*smooth(-.3,9.,y-self.hairline(angle))
        roll=rng.uniform(-.34,.34,(count,1))+.29*np.sin(4.3*t+wave)
        width_dir=norm(np.cross(sn,norm(np.gradient(p,axis=1))))
        width_dir=norm(width_dir*np.cos(roll[...,None])+sn*np.sin(roll[...,None]))
        if flyaway:width_dir=norm(width_dir+.6*sn)
        levels=np.array([-1.,1.])
        q=p[:,:,None,:]+width[...,None,None]*width_dir[:,:,None,:]*levels[None,None,:,None]
        # Sink card edges outside the hairline, especially at the temples.
        qa=np.arctan2(q[...,0],.8*(q[...,2]+76.))
        lift=smooth(5.,-1.,q[...,1]-self.hairline(qa))
        q-=sn[:,:,None,:]*lift[...,None]*2.05
        m=len(levels)
        f=grid_faces(n,m)
        f=(f[None,:,:]+np.arange(count)[:,None,None]*(m*n)).reshape(-1,4)
        factor=rng.uniform(.46,.91,(count,1))*mix(.57,1.,smooth(0,.35,t))
        if flyaway:factor*=.78
        factor=np.repeat(factor[...,None],m,axis=2).reshape(-1)
        c=np.column_stack([factor,.91*factor,.9*factor,np.ones_like(factor)])
        if flyaway:
            c[:,3]=np.repeat(np.broadcast_to(.91-.67*smooth(.52,1.,t),p.shape[:2]).ravel(),m)
        uv=None
        if not flyaway:
            strip=rng.integers(0,8,(count,1,1))
            u=(strip+.5+.487*levels[None,None,:])/8.
            u=np.repeat(u,n,axis=1)
            vv=np.broadcast_to(.005+.99*t[:,:,None],u.shape)
            uv=np.stack([u,vv],axis=-1).reshape(-1,2)
        self.v.put('Flyaways' if flyaway else 'Locks','HairFiber' if flyaway else 'Locks',
                 q.reshape(-1,3),f,c,uv,parent='Hair')


    def roots(self,count):
        # Individually tapered short wisps start below the edge of the dark
        # mass. Vary their width, curvature and length to break up its outline.
        rng=self.rng
        n=5
        t=np.linspace(0.,1.,n)[None,:]
        a=rng.uniform(-1.43,1.43,(count,1))
        side=smooth(.56,1.16,np.abs(a))
        start=self.hairline(a)-rng.uniform(-1.65,7.36,(count,1))
        length=rng.uniform(6.,16.,(count,1))
        y=start+length*t
        angle=a+t*length*(-.0056*(1.-side)+.0053*np.sign(a)*side)+rng.uniform(-.035,.035,(count,1))*t*t
        angle+=.014*np.sin(4.7*t+rng.uniform(-np.pi,np.pi,(count,1)))*t
        p,sn=self.skin(angle,y)
        d=np.maximum(.19,self.volume(angle,y))+np.sin(t*np.pi)*rng.uniform(.39,1.83,(count,1))
        d-=.53*(1.-t)**4+.11*t
        p+=sn*d[...,None]
        tangent=norm(np.gradient(p,axis=1))
        direction=norm(np.cross(sn,tangent)+.19*sn)
        half=direction*(rng.uniform(.061,.144,(count,1))*(1.-.86*t))[...,None]
        pts=np.stack([p-half,p+half],axis=2).reshape(-1,3)
        f=(grid_faces(n,2)[None,:,:]+np.arange(count)[:,None,None]*(2*n)).reshape(-1,4)
        shade=np.repeat(rng.uniform(.39,.91,(count,1)),2*n,axis=0)
        opacity=rng.uniform(.61,.96,(count,1))*smooth(-.14,.36,t)*smooth(1.17,.71,t)
        c=np.hstack([shade,.91*shade,.88*shade,np.repeat(opacity.ravel(),2)[:,None]])
        self.v.put('Hairline','HairFiber',pts,f,c,parent='Hair')


def atlas():
    rng=np.random.default_rng(1303)
    # A dense undercoat and a finer normal field follow the guide direction.
    h,w=512,2048
    radial,angle=np.mgrid[0:h,0:w]
    shift=angle+4.*np.sin(.014*angle+.039*radial)+1.2*np.cos(.091*angle-.071*radial)
    shift+=1.3*noise(rng,angle.shape,9.,11.)
    def brush(n,blur):
        raw=noise(rng,angle.shape,n,blur)
        a=np.floor(shift).astype(int)
        return mix(raw[radial,a%w],raw[radial,(a+1)%w],shift-a)
    fine=brush(38.,.43)
    mid=brush(91.,2.5)
    shade=brush(104.,6.4)
    comb=np.clip(.9+.20*fine+.20*mid+.14*shade,.23,1.86)
    image('Comb.png',comb[...,None]*np.array([47.,34.,27.]))
    dx=np.gradient(.39*fine+.61*mid,axis=1)
    image('Brush.png',127.5*(1+norm(np.stack((-.58*dx,np.zeros_like(dx),np.ones_like(dx)),axis=-1))))
    h,w=512,96
    y,x=np.mgrid[0:h,0:w]
    t=1.-y/h
    stripes=[]
    bumps=[]
    for i in range(8):
        alpha=np.zeros((h,w))
        col=np.zeros((h,w))
        for j in range(28+i%4*6):
            start=rng.normal(.5,.183)*w
            length=rng.uniform(.48,1.13)
            center=start+np.sin(5.5*t+rng.uniform(-np.pi,np.pi))*rng.uniform(.43,3.8)*t
            center+=rng.normal(0.,4.)*t
            width=rng.uniform(.46,1.18)*smooth(length+.04,length-.43,t)
            onset=rng.uniform(-.04,.16)
            mask=smooth(width+.5,width-.19,np.abs(x-center))*smooth(length,length-.06,t)
            mask*=smooth(onset,onset+.065,t)
            alpha=np.maximum(alpha,mask)
            col=mix(col,rng.uniform(.47,1.75),mask)
        alpha=np.maximum(alpha,.31*gauss((x/w-.5)/.154)*smooth(.67,.31,t))
        alpha*=smooth(.0,.13,t)
        alpha*=.76+.24*np.cos(.384*x+1.34*np.sin(t*7.17+i))
        alpha*=smooth(.5,.38,np.abs(x/w-.5))
        gray=(.51+.65*col+.082*noise(rng,col.shape,4.,.54))
        rgb=gray[...,None]*np.array([49.,36.,30.])
        stripes.append(np.dstack((rgb,alpha*255.)))
        dx=np.gradient(col,axis=1)
        bumps.append(norm(np.stack((-.49*dx,np.zeros_like(dx),np.ones_like(dx)),axis=-1)))
    image('Locks.png',np.hstack(stripes))
    image('Strands.png',127.5*(1+np.hstack(bumps)))


def facial(v,brow):
    rng=np.random.default_rng(87 if brow else 89)
    V,F,N=v.V,v.F,v.N
    # Surface-embedded roots, sampled by true face area with all shape-key deltas.
    tri=np.vstack((F[:,[0,1,2]],F[:,[2,3,0]]))
    cp=V[tri].mean(axis=1)
    x,y,z=cp.T
    a=np.abs(x)
    weights=np.linalg.norm(np.cross(V[tri[:,1]]-V[tri[:,0]],V[tri[:,2]]-V[tri[:,0]]),axis=1)
    if brow:
        ridge=10.1+2.83*gauss((a-37)/15)-1.9*smooth(48,58,a)
        density=gauss((y-ridge)/2.62)*smooth(7,17,a)*smooth(60,50,a)*smooth(-6,8,z)
        count=368 if v.complex else 246
    else:
        moustache=gauss((y+60.5+.32*a)/4.3,(a-11)/17)*smooth(8,19,z)
        chin=gauss((y+96)/3.1,x/12)*smooth(9,18,z)
        beard=smooth(-47,-81,y)*smooth(-58,-26,z)*smooth(27,52,a)
        beard+=smooth(-90,-113,y)*gauss((y+119)/12)*smooth(-30,9,z)
        beard+=.41*smooth(-19,-38,y)*smooth(47,64,a)*smooth(-58,-36,z)
        beard*=smooth(-135,-123,y)
        density=.72*beard+1.25*moustache+.65*chin
        count=1580 if v.complex else 860
    nz=N[tri].mean(axis=1)
    density*=smooth(-.18,.43,nz[:,2])
    ids=rng.choice(len(tri),count,p=weights*density/np.sum(weights*density))
    ii=tri[ids]
    bary=rng.dirichlet([1.,1.,1.],count)
    def sample(field):
        return np.sum(field[ii]*bary[...,None],axis=1)
    p=sample(V)
    sn=norm(sample(N))
    a=np.abs(p[:,0])
    sign=np.sign(p[:,0])
    n=4 if brow else 2
    t=np.linspace(0.,1.,n)
    if brow:
        e=rng.uniform(-.32,.32,count)
        tangent=np.stack([sign,.91-1.11*smooth(12,53,a)+e,rng.normal(.0,.11,count)],axis=1)
        length=rng.uniform(1.38,4.96,count)
        width=rng.uniform(.047,.105,count)
        lift=.31+.44*np.sin(np.pi*t)
    else:
        tangent=np.stack([sign*(.61-1.09*smooth(30,53,a))+rng.normal(0,.25,count),
                          -1.+rng.normal(0,.22,count),rng.normal(0.,.26,count)],axis=1)
        length=rng.uniform(.59,1.94,count)
        width=rng.uniform(.035,.106,count)
        lift=.28+.38*t
    tangent=norm(tangent-np.sum(tangent*sn,axis=1,keepdims=True)*sn)
    bitangent=norm(np.cross(tangent,sn))
    length=length[:,None]*t
    mid=p[:,None,:]+tangent[:,None,:]*length[...,None]
    mid+=sn[:,None,:]*(-.071+length[...,None]*lift[None,:,None]*.39)
    half=bitangent[:,None,:]*(width[:,None]*np.linspace(1.,.18,n))[...,None]
    points=np.stack((mid+half,mid-half),axis=2).reshape(-1,3)
    faces=(grid_faces(n,2)[None,:,:]+np.arange(count)[:,None,None]*2*n).reshape(-1,4)
    q=np.repeat(rng.uniform(.37,.95,count),2*n)
    c=np.column_stack((q,q*.91,q*.87,np.ones_like(q)))
    d={}
    for k,b in v.D.items():
        delta=sample(b)
        if np.max(np.abs(delta))>.09:
            d[k]=np.repeat(delta,2*n,axis=0)
    v.put('Brow' if brow else 'Stubble','Brow' if brow else 'Stubble',points,faces,c,d=d)


def groom(v):
    atlas()
    scalp=Scalp(v)
    scalp.shell()
    scalp.flow(1370 if v.complex else 935,False)
    scalp.flow(825 if v.complex else 588,True)
    scalp.roots(895 if v.complex else 672)
    facial(v,True)
    facial(v,False)
