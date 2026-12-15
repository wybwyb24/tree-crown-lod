"""World-scale, deterministic, closed canopy lobes, independent of bpy.

Call crown_arrays("pine" or "broadleaf", detail_index, seed) once per prototype.
Return float32 xyz, int32 triangular faces and float32 per-vertex linear RGB.
All heights are fractions of a single tree; origin at the root, z is up.
Trunk penetrates soil. No camera, raster image or geometry created at import.
"""
import math
from random import Random
import numpy as np

_GOLD=math.pi*(3-math.sqrt(5))
_TAU=2*math.pi
_Z=np.array((0.,0.,1.))
def _v(a,r,h):
    return np.array((r*math.cos(a),r*math.sin(a),h))

def crown_arrays(species='pine',lod=1,seed=0):
    """Approx 8000, 1000, 240, 64, 24 tris for lod -1, 0, 1, 2, 3."""
    if species not in ('pine','broadleaf') or lod not in (-1,0,1,2,3):
        raise ValueError((species,lod))
    pine=species=='pine'
    rng=Random(18371+int(seed)*2053+int(pine)*1031)
    u=rng.uniform
    mean=u(.69,1.23)
    # Dark blue-green current-year whorls and broadleaf flushes in small,
    # coherent groups. Saturation and density vary tree by tree.
    if pine:
        foliage=[u(.025,.049),u(.076,.118),u(.030,.058)]
    else:
        foliage=[u(.042,.082),u(.101,.156),u(.028,.056)]
    foliage=np.array(foliage)*mean
    bark=np.array((.076,.052,.034))*u(.74,1.34)
    points=[]; tri=[]; colours=[]
    def node(pt,c):
        points.append(pt)
        colours.append(c)
        return len(points)-1
    def branch(a,b,r0,r1,sides=3):
        # Frustum between any two 3-D points.
        d=b-a
        d=d/np.linalg.norm(d)
        x=np.array((d[2],0,-d[0])) if abs(d[1])<.94 else np.array((0,d[2],-d[1]))
        x=x/np.linalg.norm(x)
        y=np.cross(d,x)
        j=len(points)
        for i in range(sides):
            ang=_TAU*i/sides
            e=math.cos(ang)*x+math.sin(ang)*y
            k=j+2*i
            m=j+2*((i+1)%sides)
            node(a+e*r0,bark*.8)
            node(b+e*r1,bark)
            tri.extend(((k,m,m+1),(m+1,k+1,k)))
    def cloud(o,a,r,w,h,tint,n=4,fine=False):
        # Solid tuft. An offset skirt and drooping apex break regular rings.
        axis=_v(a,r,0); side=_v(a+math.pi/2,w,0); up=h*_Z
        colour=foliage*tint
        top=node(o+axis*u(-.23,.4)+up*u(.84,1.22),colour*u(1.06,1.36))
        low=node(o-axis*u(-.12,.38)-up*u(.7,1.04),colour*u(.48,.68))
        phase=u(.0,_TAU)
        rings=[]
        for i in range(n):
            theta=phase+_TAU*(i+u(-.158,.158))/n
            radius=math.cos(theta)*axis+math.sin(theta)*side
            dz=u(-.24,.02) if pine else u(-.21,.16)
            c=colour*u(.75,1.23)
            idx=node(o+radius*u(.72,1.25)+up*dz,c*.88)
            if fine:
                b=node(o+radius*u(.47,.96)+up*u(.32,.78)+side*u(-.28,.27),c*1.12)
                # A lateral spray protrudes from every other point.
                if i%2==0:
                    s=node(o+radius*u(1.15,1.56)+up*u(-.56,.63),c*1.16)
                    tri.append((idx,s,b))
            else: b=idx
            rings.append((idx,b))
        for (q,s),(r0,t) in zip(rings,rings[1:]+rings[:1]):
            tri.extend(((top,s,t),(low,r0,q)))
            if fine: tri.extend(((q,r0,t),(q,t,s)))

    lean=_v(u(0,_TAU),u(.025,.11),.0)
    crook=_v(u(0,_TAU),u(.012,.05),.0)
    def spine(t):
        return _Z*t+lean*t+crook*math.sin(t*4.2)
    radius=u(.011,.021) if pine else u(.015,.027)
    yaw=u(0,_TAU)
    size=u(.86,1.17)
    base=u(.265,.49) if pine else u(.22,.43)
    count=(11 if pine else 9) if lod==-1 else (8,10,7,3)[lod]
    hmax=.92 if pine else .89
    # Precompute the main stems before smaller subdivisions, preserving
    # overall scale and habit across prototype seeds.
    limbs=[]
    for i in range(count):
        p=i/(count-1)
        a=yaw+_GOLD*i+u(-.38,.38)
        z=base+(hmax-base)*p
        if pine:
            extent=size*u(.131,.2)*(1-p**1.67)
            rise=u(.01,.06)
        else:
            extent=size*u(.132,.226)*(.84+math.sin(math.pi*p)*.24-.75*p**3)
            rise=u(.115,.187)
        if lod>=2: extent*=.67
        if lod==3: extent*=.53
        start=spine(z-rise)
        end=spine(z)+_v(a,extent,u(-.027,.027))
        limbs.append((a,start,end,p))
    if lod==-1:
        # The middle distance can resolve woody forks, ragged whorls and
        # individual leaf tips. Each terminal rosette has a solid irregular
        # outer ring and projecting, folded leaves/needles. The crown stays
        # open between branch groups and does not face the camera.
        levels=(-.142,.047,.19,.37,.53,.702,.83,hmax)
        for t0,t1 in zip(levels,levels[1:]):
            branch(spine(t0),spine(t1),radius*(1-t0*.93),radius*(1-t1*.93),6)
        for a,p,q,t in limbs:
            tilt=_v(a+.8,u(.006,.031),u(-.035,.013) if pine else u(-.028,.054))
            arm=(p+q)*.5+tilt
            wood=radius*u(.33,.57)*(1.-.58*t)
            branch(p,arm,wood,wood*.63,4)
            branch(arm,q,wood*.63,wood*.23)
            step=u(.89,1.1)*(.94+.23*t)
            span=size*(1.-.49*t*t if pine else 1.-.25*t*t)
            for j in range(4 if pine else 5):
                b=a+u(-1.92,1.92)
                start=arm if j<=1 else q
                end=start+_v(b,u(.038,.106)*span,u(-.009,.054) if pine else u(.025,.084))
                branch(start,end,.0042*(1.-.46*t),.0017)
                for k in range(5):
                    direction=b+_GOLD*k+u(-.6,.6)
                    spot=end+_v(direction,span*u(.021,.064),u(-.032,.036) if pine else u(-.045,.058))
                    branch(end,spot,.00168,.00062)
                    length=u(.031,.054)*span
                    width=length*(.94 if pine else .82)
                    height=u(.016,.034) if pine else u(.031,.062)
                    tint=step*u(.87,1.13)
                    cloud(spot,direction,length,width,height,tint,n=5)
                    for jleaf in range(7):
                        theta=direction+jleaf*_GOLD
                        scale=u(.91,1.33)
                        h=height*u(-.4,1.12)
                        root=spot+_v(theta,.41*length,h*.37)
                        center=spot+_v(theta,length*scale,h)
                        tip=spot+_v(theta+u(-.16,.16),length*(scale+.53),h+height*u(-.31,.47))
                        side=_v(theta+math.pi*.5,width*u(.094,.33),height*u(-.27,.27))
                        color=foliage*tint*u(.82,1.16)
                        o=node(root,color*.74)
                        s=node(center-side,color*.88)
                        t1=node(tip,color*1.29)
                        e=node(center+side,color*1.06)
                        tri.extend(((o,s,t1),(o,t1,e)))
                        if jleaf%2==0:
                            spur=node(tip+side*1.6+_Z*height*.32,color*1.17)
                            tri.append((o,t1,spur))
        pos=np.asarray(points,dtype='f')
        pos/=pos[:,2].max()
        if pine:pos[:,:2]*=.89
        return pos,np.asarray(tri,dtype=np.int32),np.asarray(colours,dtype='f')
    if lod<=1:
        heights=(-.133,.19,.46,.68,hmax)
        for j,(t0,t1) in enumerate(zip(heights,heights[1:])):
            branch(spine(t0),spine(t1),radius*(1-t0*.94),radius*(1-t1*.94),4 if lod==0 else 3)
    else:
        branch(spine(-.137),spine(.79),radius,radius*.38)
    for a,p,q,t in limbs:
        factor=u(.94,1.05)*(.94+.23*t)
        rad=size*(1-.51*t**2 if pine else 1.-.15*t)
        if lod>=2:
            r=rad*((.209 if pine else .262) if lod==2 else (.323 if pine else .386))
            cloud(q,a,r,r*(.87 if lod==3 else .91),(.153 if pine else .19)*(1.46 if lod==3 else 1.),factor,3 if lod==3 else 4)
            continue
        branch(p,q,radius*(.55-.26*t),.0031)
        if lod==1:
            r=rad*(.148 if pine else .171)
            cloud(q,a,r,r*.96,.106 if pine else .144,factor,8)
            continue
        for j in range(4):
            b=a+_GOLD*j+u(-.5,.5)
            bud=q+_v(b,rad*u(.026,.089),u(-.026,.074) if pine else u(-.022,.108))
            radius_b=rad*u(.066,.103)*(.86 if pine else 1.)
            branch(q,bud,.0035,.0015)
            cloud(bud,b,radius_b*1.2,radius_b,(u(.048,.092) if pine else u(.084,.14)),factor*u(.84,1.12),5,True)
    pos=np.asarray(points,dtype='f')
    pos/=pos[:,2].max()
    return pos,np.asarray(tri,dtype=np.int32),np.asarray(colours,dtype='f')
