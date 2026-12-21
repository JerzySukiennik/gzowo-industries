"""Generate original tileable maps and instrumentation atlases for the Pacific workshop."""
from pathlib import Path
from math import cos, sin, tau
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates, gaussian_filter

OUT = Path(__file__).resolve().parents[2] / "Niepotrzebne" / "hangar" / "maps"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(907)
N = 1024


def noise(nx, ny=None, n=None):
    """Periodic bicubic lattice with independently chosen knot spacing per axis."""
    n = n or N
    ny = ny or nx
    x = np.arange(n, dtype="f") / n
    grid = np.empty((2, n, n), dtype="f")
    grid[0] = (x * ny)[:, None]
    grid[1] = (x * nx)[None, :]
    return map_coordinates(rng.standard_normal((ny, nx), dtype="f"), grid, order=3, mode="grid-wrap")


def white(n=None):
    return rng.standard_normal((n or N, n or N), dtype="f")


def save(name, values, quality=91):
    Image.fromarray(np.clip(values, 0, 255).astype("uint8")).save(OUT / (name + ".jpg"), subsampling=0, quality=quality, optimize=False)


def tint(values, rgb):
    return values[..., None] * np.array(rgb, dtype="f")[None, None, :]


def normal(name, height, strength):
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * -strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    n = np.stack([dx, dy, np.ones_like(dx)], -1)
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 0.0001)
    save(name + "_N", (n + 1) * 127.5, 95)


def metalrough(name, rough, metal):
    r = np.empty((*rough.shape, 3), "f")
    r[..., 0] = 255
    r[..., 1] = rough * 255
    r[..., 2] = metal * 255
    save(name + "_MR", r, 96)


def coord(n):
    v = np.arange(n, dtype="f") / n
    return np.meshgrid(v, v)


def cast():
    x,y = coord(N)
    p = gaussian_filter(white(), .65, mode="wrap")
    holes = np.clip((-p - .9) * 3, 0, 1)
    streaks = noise(125, 3) + .4 * noise(530, 5)
    d = noise(7) * 5 + noise(20) * 2.8 + noise(85) * 3 + noise(240) * 2.8
    board = np.maximum(0, 1 - abs((x*4+.5) % 1 - .5) * 140)
    lines = np.maximum(0, 1 - abs((y*2+.5) % 1 - .5) * 320)
    # Negative impressions from an alternating pattern of form ties.
    hx = np.abs((x*4+.5) % 1 - .5) - .16
    hy = np.abs((y*2+.5) % 1 - .5) - .125
    dist = np.hypot(hx/4,hy/2)
    ties = np.clip(1 - (dist - .0032) * 1000, 0, 1)
    depression = gaussian_filter(ties, 2.4, mode="wrap")
    seams = board + lines * .75
    height = .07 * p + .015 * d - holes - seams - 1.1 * ties - 1.25 * depression
    a = 158 + d + streaks * 2.55 + white() * 4.8 + p * 7 - holes * 40 - 32 * seams - 72 * ties - 32 * depression
    save("form", tint(a, (1.02, .99, .95)))
    normal("form", height, .36)


def oak():
    x, y = coord(N)
    a = noise(65, 3) * .8 + noise(195, 10) * .52
    annual = np.cos((x*94 + noise(8,3)*.65 + noise(19,5)*.24 + a*.05)*tau)
    pores = noise(490,27) * 8 + noise(300,93) * 3.2 + white() * 3
    grain = annual * 7 + a * 11 + pores + noise(8, 2) * 7 + noise(165, 5) * 3
    save("timber", tint(149 + grain, (1.035, .686, .441)))
    normal("timber", grain, .00155)


def brushed():
    x, y = coord(N)
    scratch = Image.new("L", (N,N))
    d = ImageDraw.Draw(scratch)
    for i in range(1450):
        u,v = rng.uniform(0,N,2)
        phi = rng.uniform(-1.5,1.5)
        l = rng.uniform(4,110) * (1 if i<70 else .31)
        d.line((u,v,u+l*cos(phi),v+l*sin(phi)), rng.integers(10,155).item())
    s = np.asarray(scratch).astype("f")*.008
    brushing = white()*.3 + noise(3,713) + noise(21,420)*.38
    scuffs = noise(9)*.3 + noise(36)*.26 + noise(65,6)*.18
    save("steel", tint(223 + scuffs*7 + brushing*5 - s*30, (.952,.977,1)))
    normal("steel", .41*s + .058*brushing, .085)
    metalrough("steel", .28 + .043 * scuffs + .019 * brushing + .09 * s, .854)


def perforations():
    x, y = coord(512)
    d = np.hypot((x*24+.5)%1-.5, (y*24+.5)%1-.5)
    d = np.minimum(d, np.hypot((x*24)%1-.5,(y*24)%1-.5))
    i = np.clip((d-.18)*25,0,1)
    ring = np.clip(1-abs(d-.23)*16,0,1)
    save("drill", tint(i * 83 + ring*20 + white(512)*4+15, (.88,.94,1)))
    normal("drill", i+.14*ring, .85)


def epoxy():
    n = 2048
    x,y = coord(n)
    x = x*24-12
    y = 12-y*24
    r = np.hypot(x,y)
    value = 98 + white(n) * 2 + noise(27,n=n) * 3 + noise(84,n=n) * 1.7 + noise(340,n=n)*2
    fine = noise(587,n=n) * .4 + noise(96,n=n) * .35 + noise(16,n=n)*.7
    # Straight expansion cuts in the poured sections and expansion gap around the plinth.
    gx = np.abs(x % 2.45 - 1.225)
    gy = np.abs(y % 2.05 - 1.025)
    seam = np.minimum(gx,gy)
    outer = np.minimum(seam, abs(r - 2.421))
    slit = np.clip((.017 - outer) * 93,0,1)
    dirt = np.exp(-28*outer) * 9 + np.exp(-12 * abs(r-2.37)) * 30
    band = np.clip((.016-np.abs(abs(x)-2.46))*185,0,1)*((y<-1.85)&(y>-9.55))
    # Local wear. Scattered arcs are shallow polishing marks, not embedded reflections.
    scratches = Image.new("L",(n,n))
    dd = ImageDraw.Draw(scratches)
    for _ in range(1500):
        u,v = rng.uniform(80,n-80,2)
        if _ < 330:
            q = rng.uniform(0,360)
            w = rng.uniform(24,62)
            dd.arc((u-w,v-w,u+w,v+w), q, q+rng.uniform(30,155), fill=rng.integers(20,103).item())
        else:
            phi = rng.uniform(-3.14,3.14)
            length = rng.uniform(4,41)
            dd.line((u,v,u+cos(phi)*length, v+sin(phi)*length),fill=rng.integers(30,108).item())
    scuffs = np.asarray(scratches).astype("f")/255
    # Penumbrae for static props. The moving door, pilot and assembly arms cast dynamic shadows.
    ao = np.clip(1-.48*np.exp(-np.abs(np.hypot(x,np.maximum(y+2,0))-11.57)*2.8), .42,1)
    def occlude(px,py,w,h,ang=0,weight=.43,blur=.16):
        c,s = cos(ang),sin(ang)
        u = np.maximum(np.abs((x-px)*c + (y-py)*s)-w*.5,0)
        v = np.maximum(np.abs((y-py)*c - (x-px)*s)-h*.5,0)
        ao[:] *= 1 - weight*np.exp(-(u*u+v*v)/(blur*blur))
    occlude(-5.65,3.28,3.61,1.64,-.158,.62,.44)
    occlude(4.4,3.83,3.2,.9,-.55,.59,.22)
    occlude(2.46,3.12,.99,.6,.05,.38,.16)
    occlude(.2,6.52,5.25,.78,0,.37,.31)
    for sign in (-1,1):
        occlude(sign*4.86,-9.6,.64,1,.0,.55,.16)
        occlude(sign*8.01,-4.45,.76,.53,.0,.49,.15)
    c = tint((value - 40 * slit - dirt - 9 * scuffs) * ao, (.91,.967,1.006))
    c += tint(band, (68,61,44))
    save("basalt", c)
    metalrough("basalt", .201 + fine*.033 + .28*slit + scuffs*.20 + .064*band, .347-.19*slit)
    normal("basalt", .012*noise(512,n=n)+fine*.05 - slit, .22)


fonts = {}
def font(size,bold=False,mono=False):
    key = (size,bold,mono)
    if key not in fonts:
        face = ("Menlo" if mono else "Avenir Next") + ".ttc"
        options = ["/System/Library/Fonts/"+face, "/usr/share/fonts/truetype/dejavu/DejaVuSans"+("Mono" if mono else "")+("-Bold" if bold else "")+".ttf"]
        path = next((p for p in options if Path(p).exists()), None)
        fonts[key] = ImageFont.truetype(path,size,index=(1 if mono else 2) if bold and path.endswith(".ttc") else 0) if path else ImageFont.load_default(size=size)
    return fonts[key]


def instruments():
    sheet = Image.new("RGB",(2048,1280))
    blue = (93,185,218)
    white = (178,227,227)
    dim = (52,107,128)
    dark = (28,64,78)
    graphite = (16,38,53)
    orange = (245,147,73)
    for k,caption in enumerate(("ANALIZA PRZEPŁYWU","STABILIZACJA","NAPĘD   /   KANAŁ B","ZASILANIE")):
        tile = Image.new("RGB",(1024,640),(6,21,30))
        d = ImageDraw.Draw(tile)
        def label(x,y,t,col=blue,size=16,bold=False,mono=True):
            d.text((x,y),t,col,font=font(size,bold,mono),anchor="lt")
        def line(points,col=dim,w=1):
            d.line(points,col,w)
        def box(x,y,w,h,col=dim,bg=None):
            d.rectangle((x,y,x+w,y+h),outline=col,fill=bg,width=1)
        def radial(x,y,r,num,c=blue,ang=0):
            for i in range(num):
                a = ang+tau*i/num
                l = 13 if i%5==0 else 4
                line((x+cos(a)*(r-l),y+sin(a)*(r-l),x+cos(a)*r,y+sin(a)*r),c,2 if i%5==0 else 1)
        for i in range(26,997,25):
            line((i,78,i,595),(13,35,47))
        for i in range(70,600,25):
            line((24,i,1000,i),(13,35,47))
        box(0,0,1023,64,dim,graphite)
        label(22,16,"GI",white,33,True,False)
        label(82,20,caption,white,23,True,False)
        label(712,23,"STACJA 03    •    LOKALNIE",blue,17)
        line((25,60,220,60),orange,5)
        label(26,84,"GZOWO INDUSTRIES   /   FC-16",blue,15)
        label(460,84,f"Q{k+1}     +   1 : {k+1}   +",dim,14)
        box(687,86,311,496,dark,(7,25,34))
        for j in range(3):
            y = 106+j*157
            label(703,y,["IMPULS","CIŚNIENIE","OBCIĄŻENIE"][j],blue,15)
            label(841,y-2,["780.4 N","42.8 kPa","037.5 %"][j],white,19,True)
            for u in range(5):line((702,y+32+19*u,977,y+32+19*u),dark)
            for z in range(2):
                graph = []
                for i in range(276):
                    t = i/275
                    v = 12*sin(11*t+k+j)+7*cos(28*t-j)+rng.normal(0,2)+z*11
                    v += 13*sin((k+1)*64*t)*np.exp(-65*(t-.47)**2)
                    graph.append((701+i,y+70+v))
                line(graph,[blue,orange][z],2)
            line((890,y+21,890,y+119),dim)
            label(704,y+118,"0        T+14.28     100",dim,13)
        for i in (0,1):
            x = 349
            for radius in (206,214):
                d.arc((x-radius,336-radius,x+radius,336+radius),i*180+24,i*180+161,dim,width=2)
            d.arc((x-201,135,x+201,537),i*180+61,i*180+117,blue,width=4)
        radial(349,336,196,120,dim)
        radial(349,336,237,80,dark)
        if k in (0,2):
            # Parametric wire sections of a contra-rotating impeller.
            for j in range(17):
                theta = j*tau/17
                for m in range(7):
                    curve=[]
                    for u in range(31):
                        t=u/30
                        phi = theta+.56*t+.026*m + .047*sin(t*4)
                        rad=58+t*(121-2*m)
                        curve.append((349+rad*cos(phi),336+rad*sin(phi)))
                    line(curve,dim if m%3 else blue,2 if m%3==0 else 1)
            for r in (16,25,26,43,59,64,182):
                d.ellipse((349-r,336-r,349+r,336+r),outline=orange if r==43 else blue, width=2)
            radial(349,336,56,31,white)
            radial(349,336,32,14,dim)
        else:
            # Segmented vector plot for a two-channel power pack.
            for i in range(12):
                a=tau*i/12
                poly=[]
                for j in range(15):
                    theta = a+j*.027
                    r = 124+24*sin(a*3+1.6)+7*sin(j*.7)
                    poly.append((349+r*cos(theta),336+r*sin(theta)))
                line(poly,blue if i%3 else orange,6)
            for j in range(2):
                x0 = 349 + (j-.5)*53
                for i in range(14):
                    w=32 if i in (0,13) else 39
                    y0 = 234+15*i
                    box(x0-w*.5,y0,w,10,blue,dim if i<3 else graphite)
                for i in range(5):
                    a=tau*i/5
                    line([(x0,338),(x0+cos(a)*81,338+sin(a)*88)],dark)
            for r in (99,103,166,171,174):
                d.ellipse((349-r,336-r,349+r,336+r),outline=dim,width=1)
        for i in range(6):
            y = 153 + i*62
            line((27,y+24,94,y+24),dim,1)
            label(27,y,f"{rng.uniform(1,90):05.2f}",white,17)
            line((27,y+24,27+rng.uniform(17,67),y+24),blue if i!=2 else orange,4)
        for i,col in enumerate((orange,blue,white)):
            x,y = [(162,479),(495,262),(409,432)][i]
            line([(x,y),(x+40,y-40),(x+122,y-40)],col,1)
            label(x+48,y-61,("160 Hz","12.7 A","9.24 V")[i],col,14)
            d.ellipse((x-3,y-3,x+3,y+3),fill=col)
        line((26,596,999,596),dim)
        label(26,609,"UKŁAD STABILNY     •     KALIBRACJA     99.87%",white,15)
        for i in range(50):
            box(696+i*6,607,3,14,orange if i>=45 else dim)
        sheet.paste(tile,(1024*(k%2),640*(k//2)))
    sheet.save(OUT/"console.jpg",quality=96,subsampling=0)


def legends():
    # Physical decals for small serial tags, threshold and loading gauge.
    sheet = Image.new("RGBA",(2048,1024),(240,234,216,0))
    lines = ["GZOWO INDUSTRIES","01    /    PACIFIC","SERWIS  •  03","PRÓŻNIA   06","A  01","A  02","A  03","A  04","UWAGA   /   WYLOT","GI  /  XR  12","CHŁODZENIE","08   /   240 V","PODNOŚNIK","DOSTĘP  04","WARSZTAT","GZOWO"]
    for i,words in enumerate(lines):
        part = Image.new("RGBA",(1024,128),(240,234,216,0))
        d = ImageDraw.Draw(part)
        f = font(98,True,i in (4,5,6,7,9,11))
        w = d.textlength(words,font=f)
        if w>1008:f=font(int(98*1008/w),True,False)
        d.text((512,63),words,(244,239,222,255),font=f,anchor="mm")
        sheet.paste(part,(1024*(i%2),128*(i//2)))
    sheet.save(OUT/"legend.png")


if __name__ == "__main__":
    for job in (cast,oak,brushed,perforations,epoxy,instruments,legends):
        print(job.__name__,flush=True)
        job()
