"""Blender helpers. Coordinates in metres. Front is -Y, profile camera at +X."""
from math import pi, cos, sin, isfinite, radians
from mathutils import Vector, Quaternion
import bpy


def match(front, side, front_cal, side_cal, tolerance, flip_side=False):
    """Pair clicks in order. Each calibration is (origin_u, origin_v, pixels_per_metre)."""
    def read(point, cal):
        u, v, scale = cal
        if not (scale > 0 and all(map(isfinite, (*point, *cal)))):
            raise ValueError('Invalid image calibration or point')
        return ((point[0]-u)/scale, (v-point[1])/scale)
    if not front or len(front) != len(side):
        raise ValueError('Need corresponding nonempty point lists')
    out = []
    for i, (a, b) in enumerate(zip(front, side)):
        x, z = read(a, front_cal)
        y, h = read(b, side_cal)
        if abs(z-h) > tolerance:
            raise ValueError(f'Landmark {i} height mismatch {abs(z-h):.6f} m')
        out.append((x, -y if flip_side else y, (z+h)/2))
    return out


def project(point, yaw, cal):
    """Predict (u,v) in an aligned orthographic view, yaw in degrees toward +X."""
    x, y, z = point
    u, v, scale = cal
    a = radians(yaw)
    return u + scale*(x*cos(a)+y*sin(a)), v - scale*z


def rings(name, sections, material=None, collection=None):
    """Connect circularly ordered cross sections. Normals of rings follow path."""
    rows, n = len(sections), len(sections[0])
    if rows < 2 or n < 3 or any(len(row) != n for row in sections):
        raise ValueError('Need matching rings with at least three vertices')
    verts = [tuple(v) for row in sections for v in row]
    if any(not isfinite(x) for v in verts for x in v):
        raise ValueError('Non-finite coordinate')
    faces, uv = [], []
    for j in range(rows-1):
        for i in range(n):
            a, b = j*n+i, j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
            uv.extend(((i+di)/n, .76*(j+dj)/(rows-1))
                      for di,dj in ((0,0),(1,0),(1,1),(0,1)))
    for j, cx, order in [(0,.25,range(n-1,-1,-1)), (rows-1,.75,range(n))]:
        faces.append(tuple(j*n+i for i in order))
        uv.extend((cx+.10*cos(2*pi*i/n),.88+.10*sin(2*pi*i/n)) for i in order)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if mesh.validate() or any(p.area <= 0 for p in mesh.polygons):
        bpy.data.meshes.remove(mesh)
        raise ValueError(f'{name} has invalid or collapsed faces')
    layer = mesh.uv_layers.new(name='Strip')
    for loop, pair in zip(layer.data, uv):
        loop.uv = pair
    for poly in mesh.polygons:
        poly.use_smooth = poly.index < len(faces)-2
    if material is not None:
        mesh.materials.append(material)
    obj = bpy.data.objects.new(name,mesh)
    (collection if collection is not None else bpy.context.collection).objects.link(obj)
    return obj


def loft(name, levels, sides=24, **kwargs):
    """Bottom to top rings (z, left_x, right_x, front_y, back_y)."""
    sections = []
    last = float('-inf')
    for z, left, right, front, back in levels:
        if z <= last or left >= right or front >= back:
            raise ValueError(f'{name}: order levels upward with positive spans')
        last = z
        sections.append([((left+right+(right-left)*cos(2*pi*i/sides))/2,
                          (front+back+(back-front)*sin(2*pi*i/sides))/2,z)
                         for i in range(sides)])
    if not sections:
        raise ValueError('Missing levels')
    return rings(name, sections, **kwargs)


def lock(name, samples, width_axis=(1,0,0), sides=10, **kwargs):
    """Sweep elliptical rings down a lock. Rows (x,y,z,half_width,half_depth,roll_deg)."""
    if len(samples) < 2 or sides < 3:
        raise ValueError('Provide at least two samples and three sides')
    points = [Vector(s[:3]) for s in samples]
    segments = [b-a for a,b in zip(points,points[1:])]
    if any(v.length < 1e-8 for v in segments):
        raise ValueError('Merge duplicate path samples')
    directions = [v.normalized() for v in segments]
    base = Vector(width_axis)
    prev = None
    sections = []
    for k, (p, row) in enumerate(zip(points,samples)):
        w,d,angle = row[3:]
        if min(w,d) <= 0:
            raise ValueError('Use positive radii, even at tips')
        tangent = directions[max(k-1,0)] + directions[min(k,len(directions)-1)]
        if tangent.length < 1e-5:
            raise ValueError('Split hairpin reversals')
        tangent.normalize()
        if prev is not None:
            base = prev.rotation_difference(tangent) @ base
        base -= tangent*base.dot(tangent)
        if base.length < 1e-6:
            raise ValueError('Choose a width axis transverse to the first segment')
        base.normalize()
        prev = tangent
        axis = Quaternion(tangent, radians(angle)) @ base
        normal = tangent.cross(axis)
        sections.append([p + w*cos(i*2*pi/sides)*axis + d*sin(i*2*pi/sides)*normal
                         for i in range(sides)])
    return rings(name, sections, **kwargs)
