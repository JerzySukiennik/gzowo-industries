"""Parametric hard-surface tooling for Gzowo's first flight suit.

Author in millimetres. Each formed plate gets a tessellated crown, a circular
border fillet, a return wall and a closed back. The sampled surface normals
are retained through export, including sharp breaks where plates overlap.
"""
import math
from math import sin, cos, pi, sqrt, radians, atan2, exp
from bisect import bisect_right
from collections import defaultdict
import bpy
import numpy as np
from mathutils import Vector as V, Matrix

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
MIRRORS = [(1, 'L'), (-1, 'R')]
PAINT, AU, TI, EM, GL, SU, DK = ('GI_' + s for s in
                               ['Paint', 'Alloy', 'Trim', 'Glow', 'Glass', 'Suit', 'Carbon'])
data = {}
nodes = {}
origins = {}
materials = {}
eps = 1e-5


def mix(a, b, t):
    return a + (b - a) * t


def clamp(a, lo=0.0, hi=1.0):
    return max(lo, min(hi, a))


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def power(x, exponent):
    return math.copysign(abs(x) ** exponent, x)


def curve(items, t, linear=False):
    """Shape-preserving piecewise cubic interpolation through section controls."""
    i = max(0, min(len(items) - 2, bisect_right(items, (t, math.inf)) - 1))
    a, b = items[i], items[i + 1]
    d = b[0] - a[0]
    q = clamp((t - a[0]) / d)
    if linear or q == 0 or q == 1:
        return [mix(x, y, q) for x, y in zip(a[1:], b[1:])]
    before = items[max(i - 1, 0)]
    after = items[min(i + 2, len(items) - 1)]
    f = d / max(a[0] - before[0], eps)
    g = d / max(after[0] - b[0], eps)
    u, v = 1 - q, q
    values = []
    for p0, p1, p2, p3 in zip(before[1:], a[1:], b[1:], after[1:]):
        h = p2 - p1
        left = (p1 - p0) * f if i else h
        right = (p3 - p2) * g if i + 2 < len(items) else h
        ma = 2 * left * h / (left + h) if left*h > 0 else 0
        mb = 2 * right * h / (right + h) if right*h > 0 else 0
        values.append(mix(p1, p2, smooth(q)) + u * v * (u * ma - v * mb))
    return values


def lin(values, t):
    return curve(values, t, True)[0]


def path(controls, t):
    return curve(controls, t)[0]


def steps(n):
    return [i/n for i in range(n + 1)] if isinstance(n, int) else n


def node(name, parent=None, location=None):
    if name in nodes:
        raise ValueError(f'Duplicate node {name}')
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.empty_display_type = 'PLAIN_AXES'
    obj.empty_display_size = 0.02
    ref = V((0, 0, 0))
    if parent:
        obj.parent = nodes[parent]
        ref = origins[parent]
    origins[name] = V(location) if location is not None else ref.copy()
    obj.location = (origins[name] - ref) * 0.001
    nodes[name] = obj
    return name


def skeleton():
    node('GI01')

    def joint(slot, parent, x, y, z):
        j = node('joint_' + slot, ('joint_' + parent) if parent else 'GI01', (x, y, z))
        node('shell_' + slot, j)

    joint('pelvis', None, 0, 0, 1000)
    joint('abdomen', 'pelvis', 0, 0, 1115)
    joint('chest', 'abdomen', 0, 0, 1285)
    joint('back', 'chest', 0, 0, 1350)
    joint('head', 'chest', 0, 0, 1645)
    node('visor', 'shell_head', (0, 9, 1763))
    for s, suffix in MIRRORS:
        joint('shoulder_' + suffix, 'chest', s*232, 0, 1510)
        joint('upperarm_' + suffix, 'shoulder_' + suffix, s*232, 0, 1510)
        joint('forearm_' + suffix, 'upperarm_' + suffix, s*304, 0, 1205)
        joint('hand_' + suffix, 'forearm_' + suffix, s*338, 0, 940)
        joint('thigh_' + suffix, 'pelvis', s*98, 0, 1000)
        joint('shin_' + suffix, 'thigh_' + suffix, s*141, -18, 548)
        joint('foot_' + suffix, 'shin_' + suffix, s*165, 0, 103)
        node('flap_' + suffix, 'shell_back', (s*119, 147, 1400))


class Batch:
    """One draw call per rigid part and material."""

    def __init__(self):
        self.v = []
        self.f = []
        self.n = []
        self.t = []

    def point(self, p, normal=None, uv=None):
        self.v.append(p)
        self.n.append(normal if normal is not None else (0, 0, 0))
        self.t.append(uv if uv is not None else (p[0] + p[1]*.39, p[2] + p[1]*.82))
        return len(self.v) - 1

    def add(self, *indices):
        self.f.append(tuple(indices))


def batch(name, mat):
    key = (name, mat)
    if key not in data:
        data[key] = Batch()
    return data[key]


def bake():
    counts = defaultdict(int)
    for (parent, mat), b in data.items():
        name = parent + '_' + mat[3:]
        mesh = bpy.data.meshes.new(name)
        offset = origins[parent]
        xyz = [(V(p) - offset) * .001 for p in b.v]
        mesh.from_pydata(xyz, [], b.f)
        mesh.update()
        mesh.materials.append(materials[mat])
        if mat in (PAINT, AU, TI, GL, SU):
            layer = mesh.uv_layers.new(name='Surface')
            uv = np.array(b.t, dtype=np.float32) / (104 if mat == SU else 178)
            idx = np.empty(len(mesh.loops), dtype=np.int32)
            mesh.loops.foreach_get('vertex_index', idx)
            layer.data.foreach_set('uv', uv[idx].ravel())
        mesh.polygons.foreach_set('use_smooth', np.ones(len(mesh.polygons), dtype=bool))
        mesh.normals_split_custom_set_from_vertices(b.n)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent = nodes[parent]
        mesh.calc_loop_triangles()
        counts[parent] += len(mesh.loop_triangles)
    print('Triangles', sum(counts.values()), 'Batches', len(data))
    for name in sorted(counts):
        print(f'  {name:24s}{counts[name]:7d}')
    return counts


def join_rings(b, a1, a2, reverse=False, closed=True):
    for i in range(-1 if closed else 0, len(a1)-1):
        ids = [a1[i], a1[i+1], a2[i+1], a2[i]]
        b.add(*ids[::-1] if reverse else ids)


def panel(name, mat, surface, nu=8, nv=6, *, hint=None, bevel=1.5, depth=6,
          cuts=2, back=True, offset=0, hard=False):
    """Roll a perimeter over a regular compound-curved patch.

    The outside is determined from the hint. A callable hint can follow a
    wrapping surface. Surface samples include both ends, with no doubled seam.
    """
    b = batch(name, mat)
    us, vs = steps(nu), steps(nv)
    nx, ny = len(us), len(vs)
    pos = [[V(surface(u, v)) for u in us] for v in vs]

    def at(i, j):
        return pos[max(0, min(j, ny - 1))][max(0, min(i, nx - 1))]

    def tangent(i, j, di, dj):
        a = at(i + di, j + dj) - at(i, j)
        c = at(i, j) - at(i - di, j - dj)
        if a.length < eps or c.length < eps:
            if hard:
                return a + c
            # Extrapolate the derivative at the edge for curved highlights.
            if a.length < eps:
                e = at(i - di, j - dj) - at(i - 2*di, j - 2*dj)
                a, c = c, e
            else:
                c = at(i + 2*di, j + 2*dj) - at(i + di, j + dj)
            al, cl = a.length, c.length
            return a.normalized() + (a.normalized() - c.normalized()) * (al / (al + cl + eps))
        return a.normalized() + c.normalized()

    m, n = nx // 2, ny // 2
    sign = 1
    if hint is not None:
        facing = hint(us[m], vs[n]) if callable(hint) else V(hint)
        if tangent(m, n, 1, 0).cross(tangent(m, n, 0, 1)).dot(facing) < 0:
            sign = -1
    norms = []
    rows = []
    dv = [0.] * nx
    for j in range(ny):
        row, ns = [], []
        du = 0.
        for i in range(nx):
            p = at(i, j)
            du += (p - at(i-1, j)).length
            dv[i] += (p - at(i, j-1)).length
            normal = tangent(i, j, 1, 0).cross(tangent(i, j, 0, 1)).normalized() * sign
            if normal.length < .5:
                raise ValueError(f'Degenerate surface {name}/{mat} {p} {(i, j)}')
            ns.append(normal)
            row.append(b.point(p + offset * normal, normal, (du, dv[i])))
        if j:
            join_rings(b, rows[-1], row, sign < 0, False)
        rows.append(row)
        norms.append(ns)

    border = (rows[0][:-1] + [r[-1] for r in rows[:-1]]
              + rows[-1][:0:-1] + [r[0] for r in rows[:0:-1]])
    if sign < 0:
        border.reverse()
    if depth <= 0:
        return
    side = []
    r = min(bevel, depth * .95)
    for i, index in enumerate(border):
        n = b.n[index]
        p = b.v[index]
        left = (p - b.v[border[i-1]]).normalized().cross(n).normalized()
        right = (b.v[border[(i+1) % len(border)]] - p).normalized().cross(n).normalized()
        side.append((left + right) / max(.82, 1 + left.dot(right)))
    last = border
    for j in range(1, cuts + 2):
        a = min(1, j / cuts) * pi * .5
        h = depth if j > cuts else r * (1 - cos(a))
        ring = []
        for i, index in enumerate(border):
            n = b.n[index]
            normal = (n * cos(a) + side[i] * sin(a)).normalized()
            p = b.v[index] + side[i] * (r*sin(a)) - n * h
            ring.append(b.point(p, normal, b.t[index]))
        join_rings(b, last, ring, True)
        last = ring
    if back:
        # Keep each return watertight. Use the same parameterization on its
        # inside to retain face clearance under the helmet and large plates.
        inner = []
        for j in range(ny):
            row = []
            for i in range(nx):
                n = norms[j][i]
                idx = rows[j][i]
                p = b.v[idx] - n * depth
                row.append(b.point(p, -n, b.t[idx]))
            if j:
                join_rings(b, inner[-1], row, sign > 0, False)
            inner.append(row)
        inside = (inner[0][:-1] + [a[-1] for a in inner[:-1]]
                  + inner[-1][:0:-1] + [a[0] for a in inner[:0:-1]])
        if sign < 0:
            inside.reverse()
        join_rings(b, last, inside, True)


def basis(normal):
    n = V(normal).normalized()
    x = (Z if abs(n.z) < .93 else X).cross(n).normalized()
    y = n.cross(x).normalized()
    return x, y, n


def turned(name, mat, center, axis, profile, segments=20, caps=True, phase=0, faceted=False):
    """Machine an axial profile from (axial distance, radius) pairs."""
    b = batch(name, mat)
    center = V(center)
    x, y, n = basis(axis)
    rays = [x*cos(2*pi*i/segments + phase) + y*sin(2*pi*i/segments + phase)
            for i in range(segments)]
    rings = []
    for k, (t, radius) in enumerate(profile):
        a = profile[max(k-1, 0)]
        c = profile[min(k+1, len(profile)-1)]
        slope = (V((t-a[0], a[1]-radius)).normalized() +
                 V((c[0]-t, radius-c[1])).normalized()).normalized()
        ring = [b.point(center + n*t + r*radius, r*slope.x + n*slope.y) for r in rays]
        if rings:
            join_rings(b, rings[-1], ring)
        rings.append(ring)
    if caps:
        for index, direction in [(0, -1), (-1, 1)]:
            ring = [b.point(b.v[idx], n*direction) for idx in rings[index]]
            b.add(*ring[::direction])


def disc(name, mat, center, axis, radius, length=2, edge=.45, segments=16):
    e = min(edge, length*.4, radius*.33)
    turned(name, mat, center, axis, [(-length, radius-e), (-length+e, radius),
                                     (-e, radius), (0, radius-e)], segments)


def bolt(name, center, axis, radius=2.2, mat=TI, segments=10):
    c, n = V(center), V(axis).normalized()
    turned(name, mat, c, n,
           [(-.55*radius, radius), (-.12*radius, radius), (0, .8*radius)],
           segments)
    turned(name, DK, c + n*.04, n, [(-.03, radius*.43), (.01, radius*.4)], 6)


def ring(name, mat, center, axis, radius, width=2, length=3, segments=24):
    e = min(width*.33, length*.33)
    turned(name, mat, center, axis,
           [(-length, radius), (-e, radius), (0, radius-e), (0, radius-width+e),
            (-e, radius-width), (-length, radius-width)], segments, False)


def cable(name, mat, points, radius, sides=8):
    b = batch(name, mat)
    last = None
    pts = list(map(V, points))
    x = None
    for i, p in enumerate(pts):
        tangent = (pts[min(i+1, len(pts)-1)] - pts[max(0, i-1)]).normalized()
        if x is None:
            x = basis(tangent)[0]
        y = tangent.cross(x).normalized()
        x = y.cross(tangent).normalized()
        ray = [x*cos(2*pi*k/sides) + y*sin(2*pi*k/sides) for k in range(sides)]
        r = radius[i] if isinstance(radius, list) else radius
        ids = [b.point(p + r*n, n) for n in ray]
        if last:
            join_rings(b, last, ids)
        else:
            b.add(*ids[::-1])
        last = ids
    b.add(*last)


def strut(name, mat, a, b, radius, segments=12, edge=.7):
    a, b = V(a), V(b)
    disc(name, mat, b, b-a, radius, (b-a).length, edge, segments)


def slab(name, mat, points, hint, *, bevel=1, depth=4, cuts=1):
    """Four corners ordered bottom left, bottom right, top right, top left."""
    a, b, c, d = map(V, points)
    panel(name, mat, lambda u,v: mix(mix(a, b, u), mix(d, c, u), v),
          1, 1, hint=hint, bevel=bevel, depth=depth, cuts=cuts)


def oval(x, y, z, width, front, back, angle, expand=0, shape=.9):
    c, s = cos(radians(angle)), sin(radians(angle))
    return V((x + (width+expand) * power(s, shape),
              y - ((front if c > 0 else back)+expand) * power(c, shape), z))


def loft(sections, shape=.93):
    """Cross sections are (height, x, y, half-width, front, rear)."""
    def point(angle, z, expand=0):
        x, y, width, fwd, rear = curve(sections, z)
        return oval(x, y, z, width, fwd, rear, angle, expand, shape)
    return point


def radial(a):
    a = radians(a)
    return V((sin(a), -cos(a), 0))


def sector(name, mat, form, profile, *, side=1, nu=8, nv=5,
           bevel=1.6, depth=6, cuts=2, back=True, bulge=0, crease=None, linear=False):
    """Loft a plate between two curved longitudinal cuts on the same form.

    Profile lists interpolation time, left and right cut angles, left and
    right elevations, radial offset. Optional cross sections shape the crown.
    """
    def coords(u, v):
        a, b, l, h, d = curve(profile, v, linear)
        z = mix(l, h, u)
        if crease:
            z += crease(u, v)
        return side * mix(a, b, u), z, d + bulge * sin(pi*u) * sin(pi*v)
    def surface(u, v):
        return form(*coords(u, v))
    panel(name, mat, surface, nu, nv,
          hint=lambda u,v: radial(coords(u,v)[0]), bevel=bevel,
          depth=depth, cuts=cuts, back=back)
    return surface


def band(name, mat, form, z0, z1, d=0, *, nu=28, nv=3, wave=None):
    """Continuous closed circumferential laminate, including its rolled lips."""
    b = batch(name, mat)
    rows = []
    samples = [(z0, d-2), (z0 + .9, d)]
    samples += [(mix(z0, z1, j/nv), d) for j in range(1, nv)]
    samples += [(z1-.9, d), (z1, d-2)]
    for k, (z, r) in enumerate(samples):
        row = []
        for i in range(nu):
            a = 360*i/nu
            p = form(a, z + (wave(a) if wave else 0), r)
            normal = None
            if k in (0, len(samples)-1):
                normal = (radial(a) + Z*(-2 if k == 0 else 2)).normalized()
            row.append(b.point(p, normal))
        if k:
            join_rings(b, rows[-1], row)
        rows.append(row)


def skin(name, mat, form, heights, nu=24, rise=0):
    """Seamless loft for the flexible body beneath independently moving shells."""
    b = batch(name, mat)
    prev = None
    for z in heights:
        row = [b.point(form(i/nu*360, z, rise)) for i in range(nu)]
        if prev is None:
            b.add(*row[::-1])
        else:
            join_rings(b, prev, row)
        prev = row
    b.add(*prev)


def ellipsoid(name, mat, center, radii, nu=18, nv=10):
    c = V(center)
    def position(a, h, d):
        x, y, z = radii
        return c + V((x*cos(h)*sin(radians(a)), -y*cos(h)*cos(radians(a)), z*sin(h)))
    skin(name, mat, position, [mix(-1.54, 1.54, j/nv) for j in range(nv + 1)], nu)


def inset(name, mat, parent, profile, hint, *, nu=6, nv=3, bevel=.7, depth=2.2, cuts=1,
          back=True, linear=False):
    """Attach detail to a parent surface in its local two-parameter domain."""
    def sample(u, v):
        a, b, j, k, height = curve(profile, v, linear)
        x, y = mix(a,b,u), mix(j,k,u)
        p = V(parent(x, y))
        du = V(parent(min(1, x+.002), y)) - V(parent(max(0, x-.002), y))
        dv = V(parent(x, min(1, y+.002))) - V(parent(x, max(0, y-.002)))
        n = du.cross(dv).normalized()
        if n.dot(hint) < 0:
            n.negate()
        return p + n*height
    panel(name, mat, sample, nu, nv, hint=hint, bevel=bevel, depth=depth, cuts=cuts, back=back)
    return sample


def badge(name, mat, outline, hint, *, bevel=.6, depth=2.0, cuts=2):
    """Beveled planar badge, housing or local cover with a convex outline."""
    b = batch(name, mat)
    normal = V(hint).normalized()
    points = list(map(V, outline))
    if (points[1]-points[0]).cross(points[2]-points[1]).dot(normal) < 0:
        points.reverse()
    ids = [b.point(p, normal) for p in points]
    b.add(*ids)
    side = []
    for i, p in enumerate(points):
        left = (p - points[i-1]).normalized().cross(normal)
        right = (points[(i+1) % len(points)] - p).normalized().cross(normal)
        side.append((left + right) / max(.7, 1 + left.dot(right)))
    last = ids
    for j in range(1, cuts+2):
        a = min(1, j/cuts)*pi*.5
        h = depth if j > cuts else bevel*(1 - cos(a))
        loop = []
        for i,p in enumerate(points):
            n = (normal*cos(a) + side[i]*sin(a)).normalized()
            loop.append(b.point(p + side[i]*(bevel*sin(a)) - normal*h, n))
        join_rings(b, last, loop, True)
        last = loop
    b.add(*last[::-1])


def motor(name, center, axis, radius=33, segments=28):
    """Flanged bearing with a recessed six-lobed service plug and a lock ring."""
    p = V(center)
    x, y, n = basis(axis)
    s = radius / 33.
    disc(name, DK, p - n*s*3, n, radius*1.12, 14*s, 2*s, segments)
    ring(name, TI, p + n*s*1.3, n, radius, 6*s, 6*s, segments)
    ring(name, AU, p + n*s*1.6, n, radius*.77, 2.4*s, 6*s, segments)
    disc(name, TI, p - n*s, n, radius*.67, 4*s, 1.3*s, segments)
    disc(name, DK, p + n*s, n, radius*.42, 4*s, 1*s, 12)
    disc(name, AU, p + n*s*1.3, n, radius*.27, 1.2*s, .5*s, 6)
    for k in range(4):
        t = pi*.5*k + pi*.25
        v = x*cos(t) + y*sin(t)
        bolt(name, p + s*(1.7*n + v*30), n, 1.8*s, TI, 8)



def bent_line(points, t, radius):
    """Piecewise straight rail with tangent-continuous rolled corners.

    Work along integer control stations. Each corner has its own radius in
    units of the adjacent spans. A short bend reads as a pressed break line.
    """
    t = clamp(t, 0, len(points)-1)
    i = round(t)
    if 0 < i < len(points)-1:
        r = radius if isinstance(radius, (int, float)) else radius[i-1]
        if abs(t-i) < r:
            a = (t-i+r) / (2*r)
            center = points[i]
            return center + (points[i-1]-center) * (r*(1-a)**2) + (points[i+1]-center) * (r*a*a)
    i = min(len(points)-2, int(t))
    return mix(points[i], points[i+1], t-i)


def rail_samples(count, rounding, stride):
    # Extra rows bound short rolls to keep their highlights crisp.
    samples = set(steps((count-1)*stride))
    for k in range(1, count-1):
        r = rounding if isinstance(rounding, (int, float)) else rounding[k-1]
        if .025 < r < .32:
            samples.update([(k-d)/(count-1) for d in [r,-r]])
    return sorted(samples)


def stamp(name, mat, rows, facing, *, side=0, fold=.36, sweep=.42, samples=(2,2),
          bevel=1.35, depth=5, cuts=2, back=True, fit=None):
    """Form a rolled sheet through a hand-shaped net of millimetre stations.

    Coordinates are (half breadth, forward, altitude). side=0 makes a
    continuous bilaterally symmetric part across the sagittal plane.
    """
    points = [[V((x*(side or 1), -d, z)) for x,d,z in row] for row in rows]
    if not side:
        if not isinstance(fold, (int,float)):
            fold = [*reversed(fold), .49, *fold]
        for j, row in enumerate(points):
            assert row[0].x == 0
            points[j] = [V((-p.x, p.y, p.z)) for p in row[:0:-1]] + row
    nx, ny = len(points[0]), len(points)
    assert all(len(row) == nx for row in points)

    def form(u, v):
        row = [bent_line(rail, u*(nx-1), fold) for rail in points]
        point = bent_line(row, v*(ny-1), sweep)
        return fit(point) if fit else point

    panel(name,mat,form,rail_samples(nx,fold,samples[0]),rail_samples(ny,sweep,samples[1]),
          hint=facing,bevel=bevel,depth=depth,cuts=cuts,back=back)
    return form
