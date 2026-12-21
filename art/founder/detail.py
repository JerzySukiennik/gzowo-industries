"""Optics, tear-line, lashes, mouth anatomy and procedural surface fields."""
from anatomy import *
from scipy.interpolate import CubicSpline


def noise(rng,shape,dy,dx=None):
    if dx is None: dx=dy
    a=gaussian_filter(rng.normal(size=shape),(dy,dx),mode='wrap')
    return a/a.std()


def image(name,rgb):
    Image.fromarray(np.uint8(np.clip(rgb,0.,255.))).save(CACHE/name)


def complexion(route):
    # Blender material atlas. Only the central UV island samples the supplied
    # frontal portrait. Procedural melanin, short beard hairs, freckles and
    # occlusion cover the temples, ears, nape and scalp in the remaining UVs.
    rng=np.random.default_rng(411)
    Y,X=np.mgrid[0:ATLAS_H,0:ATLAS_W].astype(np.float32)
    y=(Y-549.)/4.238
    amp=np.abs(X-ATLAS_W*.5)
    x=np.interp(amp,CHART_PX,CHART_MM).astype(np.float32)
    source=np.asarray(Image.open(ROOT/'art/source/founder.png').convert('RGB'))
    assert source.shape==(1254,1254,3)
    origin=np.zeros((ATLAS_H,ATLAS_W,3),dtype=np.float32)
    start=ATLAS_W//2-631
    origin[:len(source),start:start+1254]=source
    fine=noise(rng,x.shape,.46).astype(np.float32)
    med=noise(rng,x.shape,1.26).astype(np.float32)
    broad=noise(rng,x.shape,7.23).astype(np.float32)
    variation=5.3*fine+4.4*med+3.1*broad
    freckles=smooth(1.93,3.8,med+.43*broad)*.31
    skin=np.stack([184.+variation+3.8*broad,128.+variation,93.+variation-1.6*broad],axis=-1)
    skin*=1.-freckles[...,None]
    temple=smooth(61.,86.,x)*smooth(113.,91.,x)
    skin*=1.-.145*temple[...,None]
    # The hairline is a follicle transition, with a much darker undercoat.
    line=np.interp(x,[0,18,40,58,68,76,84,93,98,105,110,116,124,141,148,159,167,180,208,262],
                   [-71,-73,-76,-73,-67,-54,-40,-17,-3,21,18,3,-8,-6,3,28,51,69,77,78])
    roots=smooth(4.,-4.1,y-line+.76*fine+1.23*broad)
    dark=smooth(11.,-.3,y-line+.48*fine+1.1*broad)
    skin*=1.-.27*dark[...,None]
    skin=mix(skin,np.array([52.,35.,28.])+variation[...,None],roots[...,None]*.96)
    # Lower jaw stubble follows the masseter, more sparse under the chin.
    beard_top=np.interp(x,[0,21,42,61,73,91,102,110,120],[101,97,74,55,47,37,31,43,73])
    beard=smooth(beard_top-10,beard_top+9,y)*smooth(119,96,x)*smooth(155,111,y)
    beard+=.48*smooth(110,95,x)*smooth(101,108,x)*smooth(11,31,y)*smooth(67,50,y)
    rng_x=np.where(X>ATLAS_W*.5,1,-1)
    tex=rng.random(x.shape)
    hair=(tex<.032*beard)*rng.uniform(.26,.65,x.shape)
    tracks=np.zeros_like(x)
    for k in range(7):
        tracks=np.maximum(tracks,np.roll(hair,k,axis=0)[np.arange(ATLAS_H)[:,None],
                          (X.astype(np.int32)+int(round(k*.46))*rng_x)%ATLAS_W]*(1.-.063*k))
    tracks=gaussian_filter(tracks,.46)
    skin*=1-.185*beard[...,None]
    skin*=1-.84*tracks[...,None]
    # Match the source boundary inside uncluttered cheek and feather over a
    # local band of a few millimetres. Nothing is mirrored at the jaw angle.
    edge=np.interp(y,[-110,-80,-64,-45,-18,-12,6,20,45,58,82,91,106,120,128,140],
                  [11,33,45,48,54,60,58,55,53,53,49,46,41,26,12,0])
    w=smooth(edge+5.25,edge-4.2,x+.33*med+.51*broad)*smooth(146.,126.,y)*smooth(-91.,-66.,y)
    complexion=mix(skin,origin,w[...,None])
    # Give the upper lid room to unfold over the entire iris. It uses its
    # own island in the area that the movable eyeball replaces.
    lid_x=abs(x-32.)
    edge_y=-4.5+.029*lid_x**2
    fade=smooth(15.,10.,lid_x)*smooth(edge_y-2.2,edge_y+.84,y)*smooth(4.5,2.1,y)
    fold=gauss((y+4.7-.014*lid_x**2)/.52,lid_x/14)
    base=np.array([147.,91.,66.])+variation[...,None]*(.67+.1*med[...,None])
    base*=1.-.24*fold[...,None]
    image('Complexion'+route+'.png',mix(complexion,base,fade[...,None]))


def surfaces(route):
    # Procedural normal and roughness fields in the same UV chart as the albedo.
    rng=np.random.default_rng(413)
    complexion(route)
    Y,X=np.mgrid[0:ATLAS_H,0:ATLAS_W]
    y,x=(Y-550)/4.22,(X-ATLAS_W*.5)/4.43
    a=np.abs(x)
    lips=gauss((y-80)/8.5,x/21)
    nose=gauss((y-35)/23,x/16)
    cheeks=gauss((a-43)/24,(y-25)/27)
    brow=gauss((a-35)/21,(y+11)/5)
    field=noise(rng,x.shape,.72)
    fine=noise(rng,x.shape,.34)
    mid=noise(rng,x.shape,1.25)
    pores=np.minimum(0.,field-.15)**2
    height=(.3*field+.19*fine+.42*mid-.30*pores)*(1+(.09 if route=='B' else .49)*cheeks)
    height+=1.2*lips*noise(rng,x.shape,3.,.6)
    height+=np.sin(y*3.86+np.sin(.08*x)+.12*mid)*gauss((y+32)/11,x/41)*.55
    dy,dx=np.gradient(height)
    amount=.089 if route=='B' else .055
    tangent=norm(np.stack((-amount*dx,amount*dy,np.ones_like(dx)),axis=-1))
    image('pores'+route+'.png',127.5*(1+tangent))
    grain=.055*field+.045*mid+.022*noise(rng,x.shape,6)
    if route=='B':
        nose=gauss((y-35)/22,x/12)
        grain*=.64
    rough=np.clip(.54-.143*nose-.158*lips-.026*cheeks+.18*brow+grain,.27,.81)
    image('sebum'+route+'.png',rough*255)
    del Y,X,y,x,tangent,dy,dx,height,field,fine,mid,rough
    # A custom polar iris field. Fibres branch, bunch, and break near the collarette.
    size=640
    y,x=(np.mgrid[0:size,0:size]-size*.5)/(size*.5)
    a=np.arctan2(y,x)
    r=np.sqrt(x*x+y*y)
    def angular(n,seed):
        q=(a+.017*np.sin(9*r+6*a)+.007*np.cos(17*r+11*a)+.063*np.sin(2*a+seed))*n/(2*np.pi)
        rand=rng.standard_normal(n)
        return np.interp(q%float(n),np.arange(n+1),np.r_[rand,rand[0]])
    rays=.79*angular(443,1)+.72*angular(717,2)+.41*angular(101,3)
    crypts=angular(47,4)
    ripple=noise(rng,x.shape,1.4)
    collarette=.53+.03*angular(37,5)+.008*ripple
    val=.19*rays+.13*crypts+.073*ripple+.055*noise(rng,x.shape,.45)
    val+=.3*gauss((r-collarette)/.022)+.17*gauss((r-.7)/.2)-.08*np.cos(r*90+crypts*.37)
    inner=(np.array([.407,.272,.106]) if route=='B' else np.array([.40,.29,.17]))
    outer=(np.array([.222,.235,.155]) if route=='B' else np.array([.19,.30,.34]))
    iris=mix(inner,outer,smooth(.40,.81,r+.045*crypts)[...,None])
    # Pigment thins gradually across the limbus. Avoid a concentric black
    # outline by varying its width along the outer iris fibres.
    limbus=.50+.50*smooth(1.02,.81,r+.022*crypts)
    iris*=((1+val)*(.22+.78*smooth(.28,.42,r))*limbus)[...,None]
    iris+=.018
    image('Iris'+route+'.png',255*iris)
    # Continuous sclera texture including subtle veins at the periphery.
    edge=smooth(.3,1.,r)
    vessels=(np.sin(53*a+27*r+3.8*np.sin(6*a-16*r)+np.sin(2*a+30*r))>.96).astype(float)
    veins=gaussian_filter(vessels,.78)*edge*.20+.018*ripple
    white=np.array([.736,.675,.606])[None,None,:]-edge[...,None]*np.array([.22,.31,.31])
    white-=np.stack((veins*.19,veins,veins),axis=-1)
    image('Sclera.png',white*255)


def grid_faces(n,m,circular=False,reverse=False):
    a,b=np.mgrid[0:n-1,0:(m if circular else m-1)]
    f=np.stack([m*a+b,m*a+(b+1)%m,m*(a+1)+(b+1)%m,m*(a+1)+b],axis=-1).reshape(-1,4)
    return f[:,::-1] if reverse else f


def revolve(v,name,mat,pivot,r,z,uv_scale,col=None,d=None,group=None,seg=56,reverse=False):
    t=np.arange(seg)*(np.pi*2/seg)
    x,y=np.cos(t)[None,:],np.sin(t)[None,:]
    u=np.array(r)[:,None]
    coords=lambda q:np.stack((q*x,q*y,np.array(z)[:,None]+0*x),axis=-1).reshape(-1,3)
    points=coords(u)
    uv=.5+.5*points[:,:2]/uv_scale
    keys={k:coords(q[:,None])-points for k,q in (d or {}).items()}
    color=None if col is None else np.repeat(np.array(col),seg,axis=0)
    return v.put(name,mat,points,grid_faces(len(r),seg,True,not reverse),color,uv,keys,group,pivot)


def eyes(v):
    for ii,(s,side) in enumerate(SIDES):
        tag=side[0]
        group='Eye_'+tag
        # The iris is a recessed annulus inside a convex cornea.
        # Close spacing at the limbus gives a continuous transition from the
        # dark iris into the translucent sclera even at a grazing angle.
        t=np.r_[np.arcsin(np.array([5.88,6.11,6.43,6.88])/GLOBE),
                np.linspace(np.arcsin(7.61/GLOBE),np.pi-.01,25)]
        rr=np.sin(t)*GLOBE
        zz=np.cos(t)*GLOBE
        color=[]
        for r,z in zip(rr,zz):
            c=.092+.72*smooth(5.65,7.63,r)
            color.append([c,c,c,1])
        revolve(v,'Sclera_'+tag,'Sclera',(0,0,0),rr,zz,15.8,color,group=group)
        r=np.array([2.24,2.32,2.69,3.36,4.,4.7,5.25,5.65,5.91,6.05])
        z=14.85-.40*sat((r-2)/4.)+.06*np.sin(r*2.)
        z[-1]=14.22
        d={'pupilDilate':r+1.4*sat((6.-r)/4.),'pupilConstrict':r-.72*sat((6.-r)/4.)}
        col=np.ones((len(r),4))
        col[0,:3]*=.17
        col[-2:,:3]*=.79
        col[:,:3]*=[.95,.96,.93] if ii else [1.,.98,.97]
        revolve(v,'Iris_'+tag,'Iris',(0,0,0),r,z,6.,col,d,group,seg=72)
        r=np.array([.001,1.4,2.24,2.32])
        d={'pupilDilate':r*1.579,'pupilConstrict':r*.699}
        revolve(v,'Pupil_'+tag,'Pupil',(0,0,0),r,[13.86,14.31,14.73,14.83],5.,d=d,group=group)
        r=np.linspace(.001,6.21,15)
        z=sphere_z(r+32.,0)+.033
        revolve(v,'Cornea_'+tag,'Cornea',(0,0,0),r,z,6.31,group=group,seg=64)
        # A softly graded occlusion surface on the eye globe. Each edge moves
        # with its own eyelid shape. The thin water line follows the lower rim.
        lids=v.rim[ii]
        idx=np.searchsorted(v.live,lids[3])
        # Cyclic splines fitted to the Catmull-Clark limit curve.
        def fit(arr,arc):
            return CubicSpline(np.arange(29),np.concatenate((arr,arr[:1])),bc_type='periodic')(arc%28.)
        arc=np.linspace(7.5,21.6,88)
        root=fit(v.V[idx],arc)
        root[:,2]+=.134
        root[:,1]+=.23
        d={k:fit(b[idx],arc) for k,b in v.D.items() if np.max(np.abs(b[idx]))>.01}
        # A fine, uneven meniscus follows the lid through a full blink.
        phase=np.linspace(0,np.pi,len(root))
        glints=.34+.66*smooth(-.52,.46,np.sin(25*phase+ii)+.6*np.cos(11*phase-ii))
        w=.039+.135*np.sin(phase)**.7*glints
        tube(v,"Tears_"+tag,'Wetline',root,w,d)
        # A shaded, vascular inner corner.
        p=np.array([s*18.58,-3.64,10.09])
        blob(v,'Caruncle_'+tag,'Mucosa',p,[2.62,.92,2.27],lat=8,lon=16)
        # Two soft occlusion gradients, rigged to the upper and lower margins.
        # Leave space for the corneal bulge as the eye tracks a moving target.
        arc=np.stack((np.linspace(-6.,6.,48),np.linspace(8.,21.55,48)))
        idx=np.searchsorted(v.live,lids[2])
        weights=np.array([[.49,-.29,-1.47,-2.79,-4.43,-6.11],
                          [-.36,.18,.53,.90,1.44,2.13]])
        def shade(Q):
            outer=fit(Q[idx],arc)
            yy=outer[:,None,:,1]+weights[:,:,None]
            xx=np.broadcast_to(outer[:,None,:,0],yy.shape)
            zz=sphere_z(s*xx,yy)+.31
            return np.stack((xx,yy,zz),axis=-1).reshape(-1,3)
        sh=shade(v.V)
        keys={k:shade(v.V+b)-sh for k,b in v.D.items() if np.max(np.abs(b[idx]))>.01}
        col=np.ones((len(sh),4))
        col[:,3]=.69*np.repeat([.91,.73,.47,.23,.064,0.,.61,.39,.23,.12,.043,0.],arc.shape[-1])
        grid=grid_faces(weights.shape[-1],arc.shape[-1],reverse=s<0)
        v.put("Occlusion_"+tag,'Shadow',sh,np.vstack((grid,grid+len(sh)//2)),col,d=keys)
        lashes(v,ii,s,tag,fit)
        reflections(v,tag,group)


def tube(v,name,mat,root,w,delta=None):
    tang=norm(np.gradient(root,axis=0))
    n=norm(np.cross(tang,[0,0,1.]))
    b=norm(np.cross(tang,n))
    a=np.arange(6)*2*np.pi/6
    pts=root[:,None,:]+w[:,None,None]*(n[:,None,:]*np.cos(a)[None,:,None]+b[:,None,:]*np.sin(a)[None,:,None])
    d={k:np.repeat(dp,6,axis=0) for k,dp in (delta or {}).items()}
    v.put(name,mat,pts.reshape(-1,3),grid_faces(len(root),6,True),d=d)


def lashes(v,ii,s,tag,fit):
    rng=np.random.default_rng(78+ii)
    allp,allf,allc,alld=[],[],[],defaultdict(list)
    offset=0
    for upper,count in ((True,94),(False,57)):
        arc=np.linspace(-5.4,4.35,count) if upper else np.linspace(11.,19.85,count)
        arc+=rng.normal(0,.028,count)
        idx=np.searchsorted(v.live,v.rim[ii][3])
        root=fit(v.V[idx],arc)
        t=np.linspace(0,1,4)
        weight=.49+.51*np.sin(np.linspace(0,np.pi,count))
        length=weight*(rng.uniform(3.2,6.95,count) if upper else rng.uniform(1.7,3.8,count))
        h=(length[:,None]*t[None,:])
        dx=h*(.32*s+.035*(root[:,0,None]-32.*s)+rng.normal(0,.12,(count,1)))
        dy=h*((-.21+.62*t[None,:]) if upper else -.61)+h*rng.normal(0,.10,(count,1))
        dz=h*(.63 if upper else .52)-.06
        mid=root[:,None,:]+np.stack([dx,dy,dz],axis=-1)
        radius=rng.uniform(.043,.091,count)[:,None]*(1.-.98*t[None,:])
        off=radius[...,None]*np.array([.68,.73 if upper else .28,.06])
        p=np.stack((mid+off,mid-off),axis=2).reshape(-1,3)
        f=np.vstack([grid_faces(len(t),2)+i*2*len(t) for i in range(count)])
        allp.append(p)
        allf.append(f+offset)
        offset+=len(p)
        col=rng.uniform(.45,1.,(count,1))
        allc.append(np.repeat(np.column_stack((col,col,col,col*0+1)),2*len(t),axis=0))
        for k,b in v.D.items():
            w=np.repeat(fit(b[idx],arc),2*len(t),axis=0)
            if upper and k=='eyeBlink'+('Left' if s>0 else 'Right'):
                w[:,1]-=np.repeat(h.ravel(),2)*.65
            alld[k].append(w)
    v.put('Lashes_'+tag,'Lash',np.vstack(allp),np.vstack(allf),np.vstack(allc),d={k:np.vstack(o) for k,o in alld.items()})


def oval(center,radii,lat=12,lon=24,power=1.,yaw=0.):
    def shape(x):
        return np.sign(x)*np.abs(x)**power
    a=np.linspace(-np.pi/2+.001,np.pi/2-.001,lat+1)[:,None]
    b=np.arange(lon)*2*np.pi/lon
    x=shape(np.cos(a)*np.sin(b))*radii[0]
    y=shape(np.sin(a)+np.zeros_like(b))*radii[1]
    z=shape(np.cos(a)*np.cos(b))*radii[2]
    p=np.stack([x*np.cos(yaw)+z*np.sin(yaw),y,z*np.cos(yaw)-x*np.sin(yaw)],axis=-1).reshape(-1,3)
    return p+center,grid_faces(lat+1,lon,True)


def blob(v,name,mat,center,radii,lat=12,lon=24,power=1.,jaw=False):
    p,f=oval(center,radii,lat,lon,power)
    return v.put(name,mat,p,f,d={'jawOpen':jaw_motion(p)} if jaw else {})


def mouth(v):
    # Individual incisors, canines and premolars on two arcs.
    for high in (True,False):
        allp,allf,allc=[],[],[]
        offset=0
        for s in (-1,1):
            widths=[8.25,6.84,7.23,7.15,7.8,9.3] if high else [5.67,6.08,6.84,7.7,8.,9.1]
            progress=0.
            for index,width in enumerate(widths):
                a=(progress+width*.5)/29.7
                d=18.45 if high else 15.8
                x=s*28.5*np.sin(a)
                z=d-31.*(1.-np.cos(a))
                y=(-76.1 if high else -88.7)+.4*index
                ry=[5.55,5.06,5.43,4.90,4.7,4.65][index]
                p,f=oval([x,y,z],[width*.52,ry,2.86+index*.47],lat=8,lon=14,power=.46,yaw=s*a)
                p[:,2]+=(p[:,1]-y)*.055*(-1 if high else 1)
                c=np.ones((len(p),4))
                c[:,:3]*=(.67-.085*index)*(.82+.18*gauss((p[:,1,None]-y)/ry))
                allp.append(p)
                allf.append(f+offset)
                allc.append(c)
                offset+=len(p)
                progress+=width
        p=np.vstack(allp)
        d={} if high else {'jawOpen':jaw_motion(p),'jawLeft':p*0+[7.6,-.66,-.61],
                            'jawRight':p*0+[-7.6,-.66,-.61],'jawForward':p*0+[0,-.8,7.4]}
        v.put('Maxilla' if high else 'Mandible','Enamel',p,np.vstack(allf),np.vstack(allc),d=d)
        blob(v,'GumTop' if high else 'GumBottom','Gum',[0,-66.6 if high else -96.1,-13.6],
             [28.,8.5,31.9],power=.76,jaw=not high)
    tongue=blob(v,'Tongue','Tongue',[0,-90.5,-19.],[20.6,7.2,32.4],power=.81,jaw=True)
    for name in ('GumBottom','Tongue'):
        entry=v.head['nodes'][name]
        zero=np.zeros_like(entry['points'])
        entry['keys'].update({'jawLeft':zero+[7.6,-.66,-.61],
                            'jawRight':zero+[-7.6,-.66,-.61],'jawForward':zero+[0,-.8,7.4]})
    p=tongue['points']
    t=smooth(-15.,12.,p[:,2])
    tongue['keys']['tongueOut']=np.column_stack([-.21*p[:,0]*t,4.75*t,21.*t])


def reflections(v,tag,group):
    # Analytic images of the workshop strip and rectangular key on the corneal
    # surface. Separate nodes allow the runtime to fade or replace them per shot.
    signs=1 if tag=='L' else -1
    fields=[('Softbox',-1.42-.22*signs,1.30,.51,.34,-.19),
            ('Strip',.36-.21*signs,1.78,.39,.085,-.31),
            ('Reflection',.43-.12*signs,-3.48,1.24,.104,-.055)]
    for name,cx,cy,dx,dy,angle in fields:
        nx,ny=8,4
        y,x=np.mgrid[-1:1:complex(ny),-1:1:complex(nx)]
        xx=x*dx
        yy=y*dy*(1-.46*np.abs(x)**4)+.065*x*x
        px=cx+xx*np.cos(angle)-yy*np.sin(angle)
        py=cy+yy*np.cos(angle)+xx*np.sin(angle)
        pz=sphere_z(px+32,py)+.169
        pts=np.stack([px,py,pz],axis=-1).reshape(-1,3)
        v.put(name+'_'+tag,name,pts,grid_faces(ny,nx),parent=group)
