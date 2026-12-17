"""The 3D studio: builds the cast, props and village sets as real 3D models in Blender and renders a scene with
Cycles (soft light, real shadows). Runs in its own Python (Blender's "bpy" package), started by render3d.py:

    python studio3d.py job.json        # renders every frame of one scene into job["out"]/00000.jpg ...
"""
import json
import math
import random
import sys
import time

import bpy
import numpy as np
from mathutils import Vector

PI = math.pi
D = PI / 180


# ================================================================== materials
_M = {}


def lin(h):
    h = h.lstrip("#")
    return tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
                 for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))


def mat(color, kind="plain", color2=None, scale=1.0):
    """kind: plain skin cloth hair gloss metal glass glow wood wall grass stripes dots vcol leaf"""
    key = (color, kind, color2, scale)
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new(f"{kind}{len(_M)}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N, Lk = nt.nodes.new, nt.links.new
    c = (*lin(color), 1)
    b.inputs["Base Color"].default_value = c
    S = lambda k, v: b.inputs[k].__setattr__("default_value", v)
    rough = {"skin": .48, "cloth": .85, "hair": .42, "gloss": .18, "metal": .25, "wood": .6, "wall": .9, "grass": .9,
             "stripes": .85, "dots": .85, "leaf": .55, "glass": .05, "vcol": .48, "eye": .06}.get(kind, .5)
    S("Roughness", rough)
    if kind == "cloth" and color == "#FFFFFF" and scale == 1.0:
        S("Roughness", .8)
    if kind in ("skin", "vcol"):
        S("Subsurface Weight", .22)
        S("Subsurface Radius", (.10, .045, .025))
        S("Subsurface Scale", .6)
        S("Coat Weight", .08)
    if kind in ("cloth", "stripes", "dots"):
        S("Sheen Weight", .35)
        S("Sheen Roughness", .4)
    if kind == "cloud":
        S("Emission Color", c)
        S("Emission Strength", .28)
        S("Roughness", 1)
    if kind == "metal":
        S("Metallic", 1.0)
    if kind == "eye":
        S("Coat Weight", .6)
    if kind == "glass":
        S("Alpha", .045)
        S("Specular IOR Level", .9)
    if kind == "glow":
        S("Emission Color", c)
        S("Emission Strength", 5.0 * scale)
    tc = N("ShaderNodeTexCoord")
    bump_scale = {"cloth": (140, .10), "stripes": (140, .10), "dots": (140, .10), "hair": (30, .30), "wood": (9, .35),
                  "wall": (14, .35), "grass": (40, .6), "skin": (90, .02), "vcol": (90, .02), "leaf": (7, .5)}.get(kind)
    if bump_scale:
        n = N("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = bump_scale[0] * scale
        n.inputs["Detail"].default_value = 3
        if kind in ("hair", "wood"):  # long fibres
            mp = N("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (2.6, 2.6, .22) if kind == "hair" else (3, 3, .3)
            Lk(tc.outputs["Object"], mp.inputs[0])
            Lk(mp.outputs[0], n.inputs["Vector"])
        else:
            Lk(tc.outputs["Object"], n.inputs["Vector"])
        bp = N("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_scale[1]
        bp.inputs["Distance"].default_value = .02 if kind != "leaf" else .06
        Lk(n.outputs[0], bp.inputs["Height"])
        Lk(bp.outputs[0], b.inputs["Normal"])
        if kind in ("wall", "grass", "wood", "leaf", "hair"):  # natural colour variation
            n2 = N("ShaderNodeTexNoise")
            n2.inputs["Scale"].default_value = {"wall": 1.3, "grass": 2.5, "wood": 3, "leaf": 2.2, "hair": 5}[kind] * scale
            Lk((mp.outputs[0] if kind in ("hair", "wood") else tc.outputs["Object"]), n2.inputs["Vector"])
            r = N("ShaderNodeValToRGB")
            d2 = lin(color2) if color2 else tuple(v * (.62 if kind != "hair" else .5) for v in c[:3])
            r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .65
            r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*d2, 1), c
            Lk(n2.outputs[0], r.inputs[0])
            Lk(r.outputs[0], b.inputs["Base Color"])
    if kind in ("stripes", "dots"):
        mix = N("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value, mix.inputs[7].default_value = c, (*lin(color2 or "#FFFFFF"), 1)
        if kind == "stripes":
            sep = N("ShaderNodeSeparateXYZ")
            Lk(tc.outputs["Object"], sep.inputs[0])
            a = N("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = 4.6 * scale
            f = N("ShaderNodeMath"); f.operation = "FRACT"
            g = N("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .5
            Lk(sep.outputs[2], a.inputs[0]); Lk(a.outputs[0], f.inputs[0]); Lk(f.outputs[0], g.inputs[0])
        else:
            v = N("ShaderNodeTexVoronoi")
            v.inputs["Scale"].default_value = 5.2 * scale
            v.inputs["Randomness"].default_value = .15
            g = N("ShaderNodeMath"); g.operation = "LESS_THAN"; g.inputs[1].default_value = .26
            Lk(tc.outputs["Object"], v.inputs["Vector"]); Lk(v.outputs["Distance"], g.inputs[0])
        Lk(g.outputs[0], mix.inputs[0])
        Lk(mix.outputs[2], b.inputs["Base Color"])
    if kind == "vcol":
        at = N("ShaderNodeVertexColor")
        at.layer_name = "Col"
        Lk(at.outputs[0], b.inputs["Base Color"])
    _M[key] = m
    return m


# ================================================================== geometry
def link(ob, parent=None, loc=(0, 0, 0)):
    bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    ob.location = loc
    return ob


def empty(parent=None, loc=(0, 0, 0)):
    return link(bpy.data.objects.new("e", None), parent, loc)


def mesh(verts, faces, material, parent=None, loc=(0, 0, 0), smooth=True):
    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if material:
        me.materials.append(material)
    return link(bpy.data.objects.new("m", me), parent, loc)


def grid_faces(nu, nv, wrap=True):
    f = []
    for i in range(nv - 1):
        for j in range(nu if wrap else nu - 1):
            a, b = i * nu + j, i * nu + (j + 1) % nu
            f.append((a, b, b + nu, a + nu))
    return f


def curve_pts(pts, n):
    """Smooth (Catmull-Rom) curve through points."""
    p = np.asarray(pts, float)
    if len(p) == 2:
        return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for t in np.linspace(0, len(p) - 3 - 1e-9, n):
        i = int(t)
        f = t - i
        a, b, c, d = p[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(out)


def lathe(profile, material, parent=None, loc=(0, 0, 0), sy=1.0, seg=40, n=36, smooth=True, close=False):
    """Turned shape: profile = [(radius, z), ...] from bottom to top."""
    pr = curve_pts(profile, n) if smooth else np.asarray(profile, float)
    a = np.linspace(0, 2 * PI, seg, endpoint=False)
    v = [(max(0, r) * math.cos(t), max(0, r) * math.sin(t) * sy, z) for r, z in pr for t in a]
    f = grid_faces(seg, len(pr))
    if close:
        f += [tuple(reversed(range(seg))), tuple(range((len(pr) - 1) * seg, len(pr) * seg))]
    return mesh(v, f, material, parent, loc)


def tube(pts, radii, material, parent=None, loc=(0, 0, 0), seg=14, n=20, flat=1.0, caps=True):
    """Rounded tube along a smooth path; radii = one number or a list spread along the path."""
    p = curve_pts(pts, n)
    r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii) if hasattr(radii, "__len__") else np.full(n, radii)
    if caps:  # round ends
        d0, d1 = p[0] - p[1], p[-1] - p[-2]
        d0, d1 = d0 / (np.linalg.norm(d0) + 1e-9), d1 / (np.linalg.norm(d1) + 1e-9)
        k = [.35, .7, .92, 1.0]
        h = [math.sqrt(1 - q * q) for q in k]
        p = np.vstack([[p[0] + d0 * r[0] * q for q in [1.0] + h[:-1]], p, [p[-1] + d1 * r[-1] * q for q in h[:-1][::-1] + [1.0]]])
        r = np.concatenate([[.001] + [r[0] * q for q in k[:-1]], r, [r[-1] * q for q in k[:-1][::-1]] + [.001]])
    T = np.gradient(p, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    up = np.array([0, 1.0, 0]) if abs(T[0][1]) < .9 else np.array([1.0, 0, 0])
    v = []
    for c, t, rad in zip(p, T, r):
        s = np.cross(t, up); s /= np.linalg.norm(s) + 1e-9
        u = np.cross(s, t)
        up = u
        for a in np.linspace(0, 2 * PI, seg, endpoint=False):
            v.append(c + s * math.cos(a) * rad + u * math.sin(a) * rad * flat)
    return mesh(v, grid_faces(seg, len(p)), material, parent, loc)


def ball(r, material, parent=None, loc=(0, 0, 0), seg=40, rings=24):
    """Ellipsoid; r = radius or (rx, ry, rz)."""
    rx, ry, rz = r if hasattr(r, "__len__") else (r, r, r)
    v = [(rx * math.cos(p) * math.cos(a), ry * math.cos(p) * math.sin(a), rz * math.sin(p))
         for p in np.linspace(-PI / 2 + 1e-3, PI / 2 - 1e-3, rings) for a in np.linspace(0, 2 * PI, seg, endpoint=False)]
    return mesh(v, grid_faces(seg, rings), material, parent, loc)


def blob(r, material, parent=None, loc=(0, 0, 0), rough=.18, seed=0, sub=4):
    """Lumpy ball: leaves, bushes, clouds, rocks."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1)
    ob = bpy.context.object
    rx, ry, rz = r if hasattr(r, "__len__") else (r, r, r)
    rnd = np.random.default_rng(seed)
    dirs = rnd.normal(size=(14, 3))
    for v in ob.data.vertices:
        c = np.array(v.co)
        w = 1 + rough * sum(math.sin(3.1 * float(c @ d) + i) for i, d in enumerate(dirs)) / 5
        v.co = (c[0] * rx * w, c[1] * ry * w, c[2] * rz * w)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    ob.data.materials.append(material)
    if parent:
        ob.parent = parent
    ob.location = loc
    return ob


def box(size, material, parent=None, loc=(0, 0, 0), bevel=.02, rot=(0, 0, 0)):
    x, y, z = (s / 2 for s in size)
    v = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    ob = mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], material, parent, loc, smooth=False)
    if bevel:
        m = ob.modifiers.new("b", "BEVEL")
        m.width, m.segments = min(bevel, min(size) * .45), 3
    ob.rotation_euler = rot
    return ob


def torus(R, r, material, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=40, sc=(1, 1, 1)):
    a = np.linspace(0, 2 * PI, seg, endpoint=False)
    b = np.linspace(0, 2 * PI, 12, endpoint=False)
    v = [((R + r * math.cos(q)) * math.cos(p), (R + r * math.cos(q)) * math.sin(p), r * math.sin(q)) for q in b for p in a]
    f = grid_faces(seg, 12) + [(11 * seg + j, 11 * seg + (j + 1) % seg, (j + 1) % seg, j) for j in range(seg)]
    ob = mesh(v, f, material, parent, loc)
    ob.rotation_euler, ob.scale = rot, sc
    return ob


def cap(radius, angle, material, parent, n=10, seg=32):
    """Round patch on a ball, centred on -Y (the front): iris, pupil, eye shine."""
    v = []
    for q in np.linspace(.001, angle, n):
        for a in np.linspace(0, 2 * PI, seg, endpoint=False):
            v.append((radius * math.sin(q) * math.cos(a), -radius * math.cos(q), radius * math.sin(q) * math.sin(a)))
    return mesh(v, grid_faces(seg, n), material, parent)


# ================================================================== faces
# lid: how far the upper eyelid closes (0 open..1 shut), low: lower lid, slant: + sad / - angry,
# brow: raise, tilt (+ worried, - angry), pupil size, gaze (x, z), mouth: smile (-1..1), wide, open bias, round
FACE = {
    "neutral": dict(lid=.10, low=0, slant=0, brow=(0, 0), pupil=1.0, gaze=(0, 0), smile=.45, wide=.95, open=0, round=0),
    "happy": dict(lid=.08, low=.25, slant=0, brow=(.35, .05), pupil=1.08, gaze=(0, 0), smile=.95, wide=1.2, open=.16, round=0),
    "laugh": dict(lid=1.0, low=.6, slant=0, brow=(.55, .1), pupil=1, gaze=(0, 0), smile=1.0, wide=1.3, open=.55, round=0),
    "love": dict(lid=.22, low=.35, slant=.1, brow=(.3, .35), pupil=1.2, gaze=(0, 0), smile=.85, wide=1.05, open=0, round=0),
    "proud": dict(lid=.26, low=.15, slant=0, brow=(.5, 0), pupil=1, gaze=(0, .12), smile=.85, wide=1.1, open=0, round=0),
    "sad": dict(lid=.34, low=.10, slant=.75, brow=(.15, 1.0), pupil=1.12, gaze=(0, -.28), smile=-.85, wide=.85, open=0, round=0),
    "worried": dict(lid=.10, low=0, slant=.4, brow=(.35, .85), pupil=.95, gaze=(.1, 0), smile=-.5, wide=.8, open=0, round=.1),
    "scared": dict(lid=-.25, low=-.1, slant=.1, brow=(.75, .8), pupil=.68, gaze=(0, 0), smile=-.45, wide=1.1, open=.22, round=0),
    "shock": dict(lid=-.32, low=-.15, slant=0, brow=(1.1, .1), pupil=.72, gaze=(0, 0), smile=0, wide=.62, open=.62, round=1),
    "angry": dict(lid=.28, low=.15, slant=-.8, brow=(-.35, -1.0), pupil=.88, gaze=(0, 0), smile=-.65, wide=.9, open=0, round=0),
    "curious": dict(lid=-.02, low=0, slant=0, brow=(.55, .1), pupil=1.08, gaze=(.25, .25), smile=.2, wide=.62, open=0, round=.3),
    "sleepy": dict(lid=.68, low=.2, slant=.15, brow=(.1, .2), pupil=.95, gaze=(0, -.2), smile=.05, wide=.55, open=.1, round=.5),
    "cheeky": dict(lid=.28, low=.3, slant=-.1, brow=(.4, -.15), pupil=1, gaze=(.35, 0), smile=.85, wide=1.1, open=0, round=0),
    "sorry": dict(lid=.28, low=.05, slant=.55, brow=(.2, .8), pupil=1.08, gaze=(-.2, -.35), smile=-.35, wide=.7, open=0, round=0),
}


def mixf(a, b, q):
    o = {}
    for k in a:
        o[k] = tuple(x + (y - x) * q for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * q
    return o


class Face:
    """Eyes with moving lids, eyebrows and a mouth that follows the head's surface."""

    def __init__(self, head, surf, skin, eye_x, eye_z, eye_r, mouth_z, mouth_w, brow="#1A1210", brow_w=.030, iris="#3B2012",
                 mouth=True, brow_dz=1.55, lid_mat=None, out=.45, glint="#9A5A2C", lashes=False):
        self.head, self.surf, self.mouth_z, self.mouth_w = head, surf, mouth_z, mouth_w
        self.eyes = []
        self.eye_x, self.eye_z, self.er, self.brow_dz = eye_x, eye_z, eye_r, brow_dz
        lid_mat = lid_mat or mat(skin, "skin")
        for s in (-1, 1):
            y = surf(s * eye_x, eye_z) + eye_r * (1 - out)
            e = empty(head, (s * eye_x, y, eye_z))
            e.rotation_euler = (0, 0, s * .16)
            ball(eye_r, mat("#FBFBF8", "eye"), e)
            g = empty(e)
            cap(eye_r * 1.006, .62, mat(iris, "eye"), g)
            lt = cap(eye_r * 1.009, .30, mat(glint, "eye"), g, n=6, seg=24)  # warm light in the lower iris
            lt.rotation_euler, lt.scale = (.36, 0, 0), (1.35, 1, .62)
            pu = cap(eye_r * 1.012, .40, mat("#050303", "eye"), g)
            ir = cap(eye_r * 1.003, .68, mat("#1A0D07", "eye"), g)
            sh = cap(eye_r * 1.022, .14, mat("#FFFFFF", "glow", scale=.35), e)
            sh.rotation_euler = (-.36, 0, .30)
            sh2 = cap(eye_r * 1.022, .065, mat("#FFFFFF", "glow", scale=.25), e)
            sh2.rotation_euler = (.36, 0, -.28)
            lids = []
            for up in (1, -1):
                h = empty(e)
                R = eye_r * 1.055
                v = [(R * math.cos(p) * math.cos(a), R * math.cos(p) * math.sin(a), up * R * math.sin(p))
                     for p in np.linspace(0, PI / 2 - 1e-3, 12) for a in np.linspace(0, 2 * PI, 36, endpoint=False)]
                mesh(v, grid_faces(36, 12), lid_mat, h)
                if up == 1:  # lash line
                    torus(R, eye_r * .055, mat("#120A08", "gloss"), h)
                    if lashes:
                        for a in (-.95, -.62, -.30) if s < 0 else (.30, .62, .95):
                            c_, d_ = math.sin(a), -math.cos(a)
                            tube([(R * c_, R * d_, 0), (R * 1.16 * c_, R * 1.14 * d_, .035), (R * 1.30 * c_, R * 1.22 * d_, .10)], [eye_r * .055, eye_r * .045, .002],
                                 mat("#120A08", "gloss"), h, seg=6, n=6)
                lids.append(h)
            self.eyes.append((s, e, g, pu, ir, sh, sh2, lids))
        self.brows = []
        for s in (-1, 1):
            b = empty(head)
            w = eye_r * 1.05
            tube([(-w, .012, -.02), (0, -.02, eye_r * .20), (w, .012, -.02)], [brow_w * .6, brow_w, brow_w * .6], mat(brow, "hair"), b, seg=10, flat=.8)
            self.brows.append((s, b))
        self.has_mouth = mouth
        if mouth:
            self.nu, self.nv = 28, 9
            f = grid_faces(self.nu, self.nv, wrap=False)
            z = [(0, 0, 0)] * (self.nu * self.nv)
            self.m_in = mesh(z, f, mat("#4A0A12", "gloss"), head)
            self.m_teeth = mesh(z, f, mat("#FFFDF6", "gloss"), head)
            self.m_tongue = mesh(z, f, mat("#E8606A", "gloss"), head)
            nl = 40 * 8
            self.m_lip = mesh([(0, 0, 0)] * nl, grid_faces(8, 40) + [(39 * 8 + j, 39 * 8 + (j + 1) % 8, (j + 1) % 8, j) for j in range(8)],
                              mat("#8E3B2E", "skin"), head)
        self.tears = []
        for s in (-1, 1):
            t = lathe([(0, -.034), (.026, -.022), (.030, 0), (.016, .03), (0, .062)], mat("#9AD8FF", "gloss"), head, n=14, seg=14)
            t.hide_render = True
            self.tears.append((s, t))
        self.sweat = lathe([(0, -.04), (.03, -.026), (.035, 0), (.018, .036), (0, .075)], mat("#9AD8FF", "gloss"), head, n=14, seg=14)
        self.sweat.hide_render = True

    def pose(self, f, talk, blink, t, name):
        er = self.er
        for s, e, g, pu, ir, sh, sh2, lids in self.eyes:
            wide = 1 + max(0, -f["lid"]) * .38
            e.scale = (wide, wide, wide)
            g.rotation_euler = (-f["gaze"][1] * .9, 0, f["gaze"][0] * .9)
            pu.scale = (f["pupil"], 1, f["pupil"])
            ir.scale = (.5 + .5 * f["pupil"], 1, .5 + .5 * f["pupil"])
            lid = max(f["lid"], blink)
            shut = max(0.0, min(1.0, lid))
            lids[0].rotation_euler = ((-62 + 78 * shut) * D, s * f["slant"] * .42 * (1 - .6 * (shut > .9)), 0)
            lids[1].rotation_euler = ((62 - 42 * max(0, min(1, f["low"] + .55 * (shut > .9)))) * D, 0, 0)
            for h in (sh, sh2):
                h.hide_render = shut > .72
        for s, b in self.brows:
            up, tilt = f["brow"]
            if name in ("curious", "cheeky") and s > 0:
                up += .5
            x, z = s * self.eye_x * 1.02, self.eye_z + er * (self.brow_dz + .42 * up)
            b.location = (x, self.surf(x, z) - .012, z)
            b.rotation_euler = (0, s * tilt * 24 * D, s * 12 * D)
        if self.has_mouth:
            self._mouth(f, talk)
        for s, o in self.tears:
            o.hide_render = name != "sad"
            q = ((t / 1.7) + (.5 if s > 0 else 0)) % 1
            x, z = s * (self.eye_x + er * .25), self.eye_z - er * 1.0 - q * .42
            o.location = (x, self.surf(x, z) - .012, z)
            k = min(1, 6 * q, 5 * (1 - q)) + .01
            o.scale = (k, k, k)
        self.sweat.hide_render = name not in ("worried", "scared")
        q = (t / 1.9) % 1
        x, z = self.eye_x * 1.75, self.eye_z + er * 1.1 - q * .3
        self.sweat.location = (x, self.surf(x, z) - .012, z)

    def _mouth(self, f, talk):
        w = self.mouth_w * f["wide"] * (1 - .22 * talk * (1 - f["round"]))
        op = max(f["open"] * (.55 + .45 * talk), talk * (.62 if f["round"] < .5 else .95)) * self.mouth_w
        sm = f["smile"]
        u = np.linspace(-1, 1, self.nu)
        arc = sm * self.mouth_w * .42 * (u ** 2) - sm * self.mouth_w * .16  # corners up (smile) or down
        rnd = np.sqrt(np.clip(1 - u ** 2, 0, 1))
        shape = rnd * f["round"] + (1 - np.abs(u) ** 2.6) * (1 - f["round"])
        top = arc + op * shape * (.42 if sm > 0 else .72)
        bot = arc - op * shape * (1.15 if sm > 0 else .62)
        mz = self.mouth_z

        def strip(a, b, off, ob):
            v = []
            for q in np.linspace(0, 1, self.nv):
                for x, za, zb in zip(u * w, a, b):
                    z = mz + za + (zb - za) * q
                    v.extend((x, self.surf(x, z) - off, z))
            ob.data.vertices.foreach_set("co", v)
            ob.data.update()
        opened = op > self.mouth_w * .10
        for o in (self.m_in, self.m_teeth, self.m_tongue):
            o.hide_render = not opened
        if opened:
            strip(top, bot, .006, self.m_in)
            gap = top - bot
            lim = np.clip(gap, 0, None)
            th = np.minimum(lim * .5, self.mouth_w * .26) * (np.abs(u) < .86)
            strip(top - lim * .02, top - lim * .02 - th, .011, self.m_teeth)
            self.m_teeth.hide_render = f["round"] > .6
            th = lim * .45 * np.clip(1 - (u / .62) ** 2, 0, 1) ** .5
            strip(bot + th, bot + lim * .02, .010, self.m_tongue)
        # lips: a soft tube round the opening
        n = 20
        uu = np.linspace(-1, 1, n)
        path = [(x * w, z) for x, z in zip(uu, np.interp(uu, u, top))] + [(x * w, z) for x, z in zip(uu[::-1], np.interp(uu[::-1], u, bot))]
        r = self.mouth_w * (.085 if opened else .075)
        v = []
        P = np.array(path)
        c = P.mean(0)
        for x, z in P:
            nrm = np.array([x - c[0], (z - c[1])])
            if not opened:
                nrm = np.array([0, 1.0]) if len(v) < n * 8 * 3 else np.array([0, -1.0])
            nrm = nrm / (np.linalg.norm(nrm) + 1e-9)
            y = self.surf(x, mz + z)
            for a in np.linspace(0, 2 * PI, 8, endpoint=False):
                v.extend((x + nrm[0] * math.cos(a) * r, y - math.sin(a) * r * .8, mz + z + nrm[1] * math.cos(a) * r))
        self.m_lip.data.vertices.foreach_set("co", v)
        self.m_lip.data.update()


# ================================================================== people
def head_mesh(rx, ry, rz, cheek, skin, parent, blush="#E8604E"):
    def prof(z):
        q = max(-.9999, min(.9999, z / rz))
        c = math.sqrt(1 - q * q)
        return c * (1 + cheek * math.exp(-((q + .42) / .42) ** 2)) * (1 - .05 * max(0, q) ** 2)

    def surf(x, z):
        p = prof(z)
        k = 1 - (x / (rx * p + 1e-6)) ** 2
        return -ry * p * math.sqrt(max(0.0, k)) if k > 0 else 0.0
    seg, rings = 96, 64
    v = []
    for p in np.linspace(-PI / 2 + .002, PI / 2 - .002, rings):
        z = rz * math.sin(p)
        c = prof(z)
        for a in np.linspace(0, 2 * PI, seg, endpoint=False):
            v.append((rx * c * math.cos(a), ry * c * math.sin(a), z))
    ob = mesh(v, grid_faces(seg, rings), mat(skin, "vcol"), parent)
    base, red = np.array(lin(skin)), np.array(lin(blush))
    col = ob.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    buf = []
    for x, y, z in v:
        k = 0
        if y < 0:
            for s in (-1, 1):
                k += .42 * math.exp(-(((x - s * rx * .60) / (rx * .24)) ** 2 + ((z + rz * .24) / (rz * .17)) ** 2))
            k += .16 * math.exp(-((x / (rx * .16)) ** 2 + ((z + rz * .12) / (rz * .14)) ** 2))
        buf.extend((*(base * (1 - k) + red * k), 1))
    col.data.foreach_set("color", buf)
    return ob, surf


def hair_cap(rx, ry, rz, front, parent, color="#15100E", lift=1.07, side=-.15, back=-.55, wave=.05, lobes=7):
    """Hair shell over the head; front/side/back = how low it comes (fraction of head height)."""
    seg, rings = 96, 30
    v = []
    for i in range(rings):
        for a in np.linspace(0, 2 * PI, seg, endpoint=False):
            f = -math.sin(a)  # 1 = forehead, -1 = back
            low = side + (front - side) * max(0, f) ** 1.4 if f > 0 else side + (back - side) * (-f)
            low += wave * math.sin(lobes * a) * max(0, f)
            p0 = math.asin(max(-.98, min(.98, low)))
            p = p0 + (PI / 2 - .002 - p0) * i / (rings - 1)
            edge = 1 - .07 * math.exp(-i / 1.6)  # thickness rolls in at the hairline
            k = lift * edge * (1 + .012 * math.sin(26 * a + 3 * p))
            v.append((rx * k * math.cos(p) * math.cos(a), ry * k * math.cos(p) * math.sin(a), rz * k * math.sin(p)))
    return mesh(v, grid_faces(seg, rings), mat(color, "hair"), parent)


class Person:
    """Child or grandpa with jointed arms and legs. Native height 3.0, faces the camera (-Y)."""
    HIP, THIGH, SHIN, ANKLE = .98, .42, .42, .14

    def __init__(self, who, wear=()):
        self.who = who
        self.root = empty()
        self.hips = empty(self.root, (0, 0, self.HIP))
        self.spine = empty(self.hips, (0, 0, 0))
        S = dict(
            laddu=dict(skin="#BE7A4E", body=1.5, limb=1.25, head=(.60, .54, .56), cheek=.16),
            chintu=dict(skin="#C08256", body=.86, limb=.80, head=(.50, .48, .58), cheek=.03),
            pinky=dict(skin="#C58A5E", body=.92, limb=.84, head=(.54, .50, .55), cheek=.08),
            dadaji=dict(skin="#B67A50", body=.98, limb=.92, head=(.48, .47, .56), cheek=.0),
        )[who]
        self.S = S
        sk, B, lm = mat(S["skin"], "skin"), S["body"], S["limb"]
        self.skin = sk
        self.width = .55 * B + .35
        # ---- clothes + torso (z measured from the hips)
        if who == "laddu":
            cl = mat("#F7B211", "cloth")
            lathe([(.56, -.36), (.58, -.30), (.61, -.08), (.64, .18), (.56, .52), (.40, .80), (.22, .95), (.13, .98)], cl, self.spine, sy=.86)
            torus(.565, .022, mat("#E8641A", "cloth"), self.spine, (0, 0, -.345), sc=(1, .86, 1))
            torus(.165, .05, mat("#E8641A", "cloth"), self.spine, (0, 0, .955), sc=(1.1, 1, 1))
            box((.085, .03, .46), mat("#E8641A", "cloth"), self.spine, (0, -.435, .60), rot=(-.50, 0, 0))
            for z, y in ((.74, -.385), (.60, -.46), (.46, -.53)):
                ball(.024, mat("#FFF2C8", "gloss"), self.spine, (0, y, z), 14, 10)
            sleeve, pants, shoe, long_leg = cl, mat("#2460B8", "cloth"), mat("#6B3A1E", "gloss"), False
        elif who == "chintu":
            cl = mat("#F4F8F2", "stripes", "#27A454", 1.15)
            lathe([(.30, -.08), (.315, 0), (.31, .3), (.31, .6), (.25, .82), (.15, .95), (.11, .98)], cl, self.spine, sy=.74)
            torus(.125, .03, mat("#27A454", "cloth"), self.spine, (0, 0, .96))
            lathe([(.02, -.17), (.24, -.14), (.31, -.02), (.305, .05)], mat("#7A4A26", "cloth"), self.spine, sy=.76)
            sleeve, pants, shoe, long_leg = cl, mat("#7A4A26", "cloth"), mat("#D8242C", "gloss"), False
        elif who == "pinky":
            cl = mat("#F0559A", "dots", "#FFFFFF")
            lathe([(.60, -.42), (.60, -.38), (.46, -.12), (.31, .16), (.285, .3), (.31, .6), (.25, .82), (.15, .95), (.11, .98)], cl, self.spine, sy=.82)
            torus(.60, .022, mat("#FFFFFF", "cloth"), self.spine, (0, 0, -.41), sc=(1, .82, 1))
            torus(.288, .035, mat("#C42A72", "cloth"), self.spine, (0, 0, .25), sc=(1, .82, 1.2))
            torus(.15, .045, mat("#FFFFFF", "cloth"), self.spine, (0, 0, .93), sc=(1.1, 1, .8))
            sleeve, pants, shoe, long_leg = cl, mat("#F5C523", "cloth"), mat("#F2F2F2", "gloss"), True
        else:
            cl = mat("#F3EFE4", "cloth")
            lathe([(.40, -.62), (.41, -.56), (.36, -.2), (.34, .1), (.35, .55), (.28, .82), (.16, .95), (.11, .98)], cl, self.spine, sy=.80)
            torus(.405, .014, mat("#C9962E", "cloth"), self.spine, (0, 0, -.60), sc=(1, .8, 1))
            sh = mat("#7A4726", "cloth")
            tube([(-.30, -.10, .86), (-.16, -.27, .70), (-.17, -.33, .35), (-.19, -.34, -.15)], [.10, .12, .12, .11], sh, self.spine, flat=.35)
            tube([(.30, -.10, .86), (.16, -.27, .70), (.17, -.33, .35), (.19, -.34, -.05)], [.10, .12, .12, .11], sh, self.spine, flat=.35)
            tube([(-.32, -.02, .84), (0, .24, .90), (.32, -.02, .84)], [.12, .15, .12], sh, self.spine, flat=.5)
            for i in range(5):
                box((.2, .004, .02), mat("#E8B23A", "cloth"), self.spine, (-.19 if i < 3 else .19, -.385, -.10 + (i % 3) * .05), 0)
            sleeve, pants, shoe, long_leg = cl, mat("#F3EFE4", "cloth"), mat("#5A3218", "gloss"), True
        lathe([(.115, -.12), (.10, 0), (.12, .14)], sk, self.spine, (0, 0, 1.0), seg=24, n=12)
        if "muffler" in wear:
            rd = mat("#D81E2C", "cloth")
            torus(.20, .085, rd, self.spine, (0, -.01, .98), sc=(1.15, 1.1, 1.1))
            torus(.205, .07, mat("#E83A42", "cloth"), self.spine, (0, -.02, 1.05), sc=(1.1, 1.05, 1))
            tube([(.10, -.24, .95), (.16, -.36, .75), (.17, -.40, .42)], [.075, .085, .09], rd, self.spine, flat=.4)
            for z in (.50, .57):
                box((.185, .085, .022), mat("#FFD24A", "cloth"), self.spine, (.168, -.39, z), .01)
        # ---- legs
        self.legs = []
        for s in (-1, 1):
            hip = empty(self.hips, (s * .155 * (1 + (B - 1) * .6), 0, 0))
            r = .115 * lm
            tube([(0, 0, .02), (0, 0, -self.THIGH)], [r * 1.35, r * 1.02], pants, hip, n=8)
            if not long_leg:
                lathe([(r * 1.45, -self.THIGH + .04), (r * 1.6, -self.THIGH * .6), (r * 1.6, 0)], pants, hip, seg=24, n=10)
            knee = empty(hip, (0, 0, -self.THIGH))
            tube([(0, 0, 0), (0, .015, -self.SHIN * .45), (0, 0, -self.SHIN)], [r, r * .95, r * .72], pants if long_leg else sk, knee, n=10)
            foot = empty(knee, (0, 0, -self.SHIN))
            if who in ("chintu", "pinky"):
                tube([(0, .06, -.06), (0, -.06, -.065), (0, -.19, -.08)], [.085, .085, .075], shoe, foot, n=10)
                box((.17, .36, .04), mat("#FFFFFF", "gloss"), foot, (0, -.065, -.125), .02)
                for y in (-.10, -.15):
                    tube([(-.05, y, -.005), (.05, y, -.008)], .010, mat("#FFFFFF", "cloth"), foot, seg=8, n=5)
            else:
                tube([(0, .05, -.07), (0, -.06, -.075), (0, -.17, -.095)], [.07, .075, .06], sk, foot, n=10)
                box((.17, .36, .035), shoe, foot, (0, -.06, -.128), .02)
                tube([(-.085, -.10, -.115), (0, -.11, -.005), (.085, -.10, -.115)], .022, shoe, foot, seg=10, n=10)
            self.legs.append((s, hip, knee, foot))
        # ---- arms
        self.arms = []
        sx = {"laddu": .46, "dadaji": .33}.get(who, .29)
        for s in (-1, 1):
            sh = empty(self.spine, (s * sx, 0, .80))
            r = .085 * lm
            full = who in ("dadaji", "laddu")
            tube([(0, 0, 0), (0, 0, -.33)], [r * 1.45, r * (1.35 if full else 1.0)], sleeve if full else sk, sh, n=8)
            if not full:
                lathe([(r * 1.5, -.20), (r * 1.65, -.14), (r * 1.6, 0), (r * 1.0, .10), (0, .12)], sleeve, sh, seg=24, n=14)
            el = empty(sh, (0, 0, -.33))
            tube([(0, 0, 0), (0, 0, -.28)], [r * 1.02, r * .74], sk, el, n=8)
            if full:
                lathe([(r * 1.38, -.14 if who == "laddu" else -.24), (r * 1.4, -.08), (r * 1.33, .02)], sleeve, el, seg=24, n=8)
            ha = empty(el, (0, 0, -.30))
            ball((.075 * lm + .01, .05, .085), sk, ha, (0, 0, -.04), 24, 16)
            for k in range(4):  # fingers
                x = (-.045 + .030 * k) * (lm * .5 + .5)
                tube([(x, -.004, -.09), (x * 1.08, -.018, -.135), (x * 1.05, -.040, -.165 + .006 * abs(k - 1.5))], [.0215, .020, .017], sk, ha, seg=10, n=8)
            tube([(-s * .055, -.015, -.03), (-s * .10, -.035, -.065), (-s * .105, -.05, -.10)], [.026, .023, .019], sk, ha, seg=10, n=8)
            self.arms.append((s, sh, el, ha))
        # ---- head
        self.neck = empty(self.spine, (0, 0, 1.06))
        rx, ry, rz = S["head"]
        self.headc = empty(self.neck, (0, -.02, rz * .86))
        h = self.headc
        _, surf = head_mesh(rx, ry, rz, S["cheek"], S["skin"], h)
        for s in (-1, 1):
            big = 1.45 if who == "chintu" else 1.0
            e = empty(h, (s * rx * .97, .03, -.03))
            e.rotation_euler = (0, 0, -s * .5)
            ball((.055 * big, .085 * big, .125 * big), sk, e, seg=24, rings=16)
            ball((.03 * big, .055 * big, .085 * big), mat("#9A5636", "skin"), e, (s * .018, -.05 * big, 0), 20, 12)
        ball((.058, .060, .048), sk, h, (0, surf(0, -.07) - .018, -.085), 24, 16)
        for s in (-1, 1):
            ball((.030, .034, .028), sk, h, (s * .045, surf(s * .045, -.09) - .004, -.098), 16, 12)
        er = {"laddu": .128, "dadaji": .105}.get(who, .126)
        ez = {"dadaji": .05}.get(who, .07)
        self.face = Face(h, surf, S["skin"], {"laddu": .215, "dadaji": .18}.get(who, .20), ez, er, -rz * (.43 if who != "dadaji" else .50),
                         {"laddu": .17, "dadaji": .12}.get(who, .145), "#F2F2F2" if who == "dadaji" else "#15100E",
                         .036 if who == "dadaji" else .024, lashes=who == "pinky")
        self._hair(h, rx, ry, rz, surf, er, ez)
        self.top = self.HIP + 1.06 + rz * 1.9 + {"laddu": .18, "chintu": .22, "dadaji": .18}.get(who, .04)
        if who == "dadaji":
            self.stick = empty()
            tube([(0, 0, -.98), (0, 0, .10), (0, -.06, .20), (0, -.15, .19), (0, -.18, .11)], .026, mat("#5E3417", "wood"), self.stick, n=26)

    def _hair(self, h, rx, ry, rz, surf, er, ez):
        who, k = self.who, mat("#15100E", "hair")
        if who == "laddu":
            hair_cap(rx, ry, rz, .50, h, wave=.07, lobes=9)
            ball((.14, .13, .12), k, h, (0, .0, rz * 1.10))
            tube([(.02, 0, rz * 1.18), (.12, -.03, rz * 1.36), (.18, -.05, rz * 1.22), (.13, -.06, rz * 1.16)], [.075, .06, .045, .02], k, h)
            for i in range(7):
                a = (-.75 + .25 * i)
                x, z = rx * .62 * math.sin(a), rz * .63
                tube([(x * .8, surf(x * .8, rz * .8) - .05, rz * .84), (x, surf(x, z) - .045, z), (x * 1.12 + .02, surf(x * 1.12, z - .07) - .02, z - .085)], [.05, .045, .008], k, h, seg=10, n=12)
        elif who == "chintu":
            hair_cap(rx, ry, rz, .52, h, wave=.05, lobes=11)
            rnd = random.Random(4)
            for ring, (r0, n, ln) in enumerate(((.30, 9, .30), (.17, 6, .34), (.0, 1, .36))):
                for i in range(n):
                    a = 2 * PI * i / n + ring * .4
                    bx, by = r0 * math.cos(a) * rx / .5, r0 * math.sin(a) * ry / .5
                    bz = rz * math.sqrt(max(.1, 1 - (bx / rx) ** 2 - (by / ry) ** 2)) * 1.0
                    d = np.array([bx * 1.3, by * 1.1 - .04, .42])
                    d = d / np.linalg.norm(d) * ln * rnd.uniform(.85, 1.15)
                    tube([(bx, by, bz - .05), (bx + d[0] * .55, by + d[1] * .55, bz + d[2] * .5), (bx + d[0] * 1.15, by + d[1] * 1.15 - .02, bz + d[2])], [.105, .07, .006], k, h, seg=10, n=12)
            self._glasses(h, surf, .20, ez, .175, mat("#0E0C0C", "gloss"), rx)
        elif who == "pinky":
            hair_cap(rx, ry, rz, .46, h, wave=.0, side=-.25, back=-.75)
            for s in (-1, 1):  # fringe swept to both sides
                for i in range(5):
                    x = s * (.04 + .085 * i)
                    tube([(s * .02, surf(0, rz * .82) - .045, rz * .88), (x * .9, surf(x * .9, rz * .62) - .05, rz * .66), (x * 1.25, surf(min(abs(x * 1.25), rx * .8), rz * .42) - .03, rz * (.44 - .02 * i))], [.045, .05, .012], k, h, seg=10, n=12)
            self.tails = []
            for s in (-1, 1):
                p = empty(h, (s * rx * 1.0, .04, rz * .28))
                tube([(0, 0, 0), (s * .17, .0, .02), (s * .25, .0, -.20), (s * .20, -.01, -.46), (s * .24, -.02, -.60)], [.07, .115, .13, .10, .012], k, p, n=26, seg=16)
                rb = mat("#E01E30", "cloth")
                ball(.055, rb, p, (s * .05, -.03, .01), 18, 12)
                for q in (-1, 1):
                    b = ball((.11, .04, .07), rb, p, (s * .05 + q * .10, -.05, .05), 24, 14)
                    b.rotation_euler = (0, q * .45, 0)
                self.tails.append((s, p))
            c = empty(h, (.25, surf(.25, rz * .62) - .075, rz * .66))
            c.rotation_euler = (-.5, 0, .35)
            pts = [(.085 * (1 if i % 2 == 0 else .45) * math.sin(i * PI / 5), .085 * (1 if i % 2 == 0 else .45) * math.cos(i * PI / 5)) for i in range(10)]
            mesh([(x, -.018, z) for x, z in pts] + [(x, .018, z) for x, z in pts] + [(0, -.04, 0)],
                 [(i, (i + 1) % 10, 20) for i in range(10)] + [(i, i + 10, (i + 1) % 10 + 10, (i + 1) % 10) for i in range(10)], mat("#FFC91A", "gloss"), c, smooth=False)
        else:
            hair_cap(rx, ry, rz, .35, h, "#EDEDED", 1.03, side=-.10, back=-.6)
            tb = mat("#F08A1C", "cloth")
            for i, (z, R, r) in enumerate(((.24, .47, .10), (.35, .46, .115), (.46, .40, .12), (.56, .30, .12), (.63, .16, .12))):
                o = torus(R, r, mat("#F08A1C" if i % 2 else "#E67A10", "cloth"), h, (0, .02, z), rot=((.16 if i % 2 else -.10) - .12, (.13 if i % 2 else -.13), 0), sc=(1, .98, .95))
            ball((.36, .36, .22), tb, h, (0, .03, .50))
            ball((.07, .05, .07), mat("#E22C3A", "gloss"), h, (0, -.55, .42))
            torus(.075, .018, mat("#E8B83A", "metal"), h, (0, -.56, .42), rot=(PI / 2, 0, 0))
            tube([(.12, .05, .70), (.20, .02, .88), (.30, .0, .86), (.33, 0, .74)], [.05, .07, .06, .02], tb, h, flat=.5)
            mw = mat("#F5F5F5", "hair")
            for s in (-1, 1):
                yy = surf(s * .12, -.17)
                tube([(s * .01, surf(0, -.16) - .045, -.155), (s * .14, yy - .055, -.195), (s * .29, surf(s * .29, -.22) - .05, -.23), (s * .40, surf(s * .36, -.2) - .04, -.15), (s * .39, surf(s * .36, -.1) - .04, -.07), (s * .33, surf(s * .33, -.1) - .05, -.09)],
                     [.052, .075, .062, .045, .032, .012], mw, h, n=30, seg=14)
            self._glasses(h, surf, .18, ez, .145, mat("#E0AA36", "metal"), rx)

    def _glasses(self, h, surf, x, z, r, m, rx):
        y = surf(x, z) - .105
        for s in (-1, 1):
            torus(r, .018, m, h, (s * x, y, z), rot=(PI / 2, 0, s * .10))
            tube([(s * (x + r), y + .01, z + .02), (s * rx * 1.02, -.12, z + .03), (s * rx * 1.04, .05, z)], .013, m, h, seg=8, n=10)
        tube([(-(x - r), y, z + .02), (0, y - .012, z + .04), (x - r, y, z + .02)], .014, m, h, seg=8, n=8)

    # -------------------------------------------------------------- acting
    def pose(self, P):
        """P: joint values from acting(): everything in radians / native units."""
        self.root.rotation_euler = (P.get("pitch", 0), P.get("roll", 0), P["yaw"])
        lean = P.get("lean", 0)
        ext = []
        for (s, hip, knee, foot), (a, k) in zip(self.legs, P["legs"]):
            hip.rotation_euler = (-a, -s * P.get("spread", .03), 0)
            knee.rotation_euler = (k, 0, 0)
            foot.rotation_euler = (a - k + P.get("toe", 0) * max(0, math.sin(k)), 0, 0)
            ext.append(self.THIGH * math.cos(a) + self.SHIN * math.cos(a - k))
        z = self.HIP - (self.THIGH + self.SHIN - max(ext))
        if "hipz" in P:
            z = P["hipz"]
        self.hips.location = (P.get("sway", 0), 0, z + P.get("up", 0))
        self.hips.rotation_euler = (0, P.get("hiproll", 0), P.get("hipyaw", 0))
        br = P.get("breath", 0)
        self.spine.rotation_euler = (lean, P.get("side", 0), P.get("twist", 0))
        self.spine.scale = (1 + br * .6, 1 + br, 1 + br * .3)
        for (s, sh, el, ha), (fwd, out, bend, turn) in zip(self.arms, P["arms"]):
            sh.rotation_euler = (-fwd, -s * out, 0)
            el.rotation_euler = (-bend, s * turn, 0)
            ha.rotation_euler = (P.get("hand", -.15), 0, s * .25)
        self.neck.rotation_euler = (P["head"][0], P["head"][1], P["head"][2])
        if hasattr(self, "tails"):
            for s, p in self.tails:
                p.rotation_euler = (P.get("swing", 0) * .5, -s * .05 + P.get("swing", 0) * .35, 0)


def acting(action, face, t, talk, seed, speed=0.0, size=1.0, since=9.0, who=""):
    """Body language for one moment: what the legs, arms and head do."""
    ph = seed * 1.7
    s = math.sin
    old = who == "dadaji"
    P = dict(yaw=0, legs=[(0, .04), (0, .04)], arms=[(.06, .16, .22, 0), (.06, .16, .22, 0)], head=[.03 * s(t * 1.1 + ph), .03 * s(t * .9 + ph), .06 * s(t * .7 + ph)],
             breath=.012 * s(t * 2.1 + ph), sway=.018 * s(t * .8 + ph), hiproll=.02 * s(t * .8 + ph), swing=.15 * s(t * 1.3))
    if old and action not in ("walk", "run"):
        P["arms"][0] = (.42, .22, .55, 0)
    A = P["arms"]
    free = [1] if old else [0, 1]

    if action in ("walk", "run") and speed > 0:
        run = action == "run"
        amp, rate = (.78, 1.0) if run else (.44, 1.0)
        stride = 4 * .84 * math.sin(amp) * (1.35 if run else 1.0) * size
        c = 2 * PI * t * speed / stride
        legs = []
        for k in (0, PI):
            a = amp * s(c + k) + (.16 if run else .0)
            lift = max(0, math.cos(c + k))
            legs.append((a + lift * (.35 if run else .12), .12 + lift * (1.55 if run else .95) + (.2 if run else 0) * max(0, s(c + k))))
        P["legs"] = legs
        P["toe"] = .3
        arm = .95 if run else .48
        P["arms"] = [(-arm * s(c) + (.1 if run else 0), .14, 1.45 if run else .35 + .15 * s(c), .12), (arm * s(c) + (.1 if run else 0), .14, 1.45 if run else .35 - .15 * s(c), .12)]
        if old:
            P["arms"][0] = (.45 + .2 * s(c), .2, .5, 0)
        P["lean"] = .26 if run else .05
        P["up"] = (.10 * abs(s(c + .6)) if run else .0)
        P["twist"], P["hipyaw"] = .16 * s(c) * (1.3 if run else 1), -.10 * s(c)
        P["hiproll"] = .05 * s(c)
        P["sway"] = 0
        P["head"] = [-.10 if run else 0, 0, -.1 * s(c)]
        P["swing"] = 1.0 * s(2 * c) if run else .4 * s(2 * c)
        return P

    # ---- feeling in the body
    if face == "sad":
        P["lean"], P["head"][0] = .16, .34 + .03 * s(t * 2)
        P["arms"] = [(.10, .05, .10, 0), (.10, .05, .10, 0)]
        if talk < .1 and (t + ph) % 5 < 2.2:  # wiping tears
            P["arms"][1] = (1.15, -.12, 2.15 + .06 * s(t * 9), .55)
        P["breath"] = .02 * abs(s(t * 5))
    elif face == "sorry":
        P["lean"], P["head"][0], P["head"][1] = .08, .24, .10
        P["arms"] = [(.42, -.02, .95, .55), (.42, -.02, .95, .55)]
        P["twist"] = .12 * s(t * 1.4)
    elif face in ("worried",):
        P["arms"] = [(.60, .0, 1.35, .5), (.60, .0, 1.35, .5)]
        P["lean"], P["head"][1] = .05, .08 * s(t * 1.7)
    elif face == "scared":
        j = .02 * s(t * 47)
        P["arms"] = [(.95 + j, .02, 1.95, .35), (.95 - j, .02, 1.95, .35)]
        P["legs"] = [(.16, .42), (.16, .42)]
        P["lean"], P["side"], P["head"][0] = -.06 + j, j, -.02 + j
    elif face == "shock":
        q = min(1, since / .22)
        P["arms"] = [(.75 * q, .62 * q, 1.65 * q, .0), (.75 * q, .62 * q, 1.65 * q, .0)]
        P["lean"], P["head"][0] = -.14 * q, -.10 * q
        P["up"] = .12 * s(PI * since / .35) if since < .35 else 0
    elif face == "angry":
        P["arms"] = [(-.28, .72, 1.55, -1.1), (-.28, .72, 1.55, -1.1)]
        P["head"][0], P["lean"] = .10, .07
        P["head"][2] = .05 * s(t * 6)
    elif face == "proud":
        P["arms"] = [(-.28, .72, 1.55, -1.1), (-.28, .72, 1.55, -1.1)]
        P["head"][0], P["lean"], P["breath"] = -.14, -.08, .03
    elif face == "curious":
        P["head"][1], P["head"][0] = .17, -.04
        P["arms"][1] = (1.02, -.10, 2.05, .42)
    elif face == "love":
        P["arms"] = [(.74, -.06, 1.72, .62), (.74, -.06, 1.72, .62)]
        P["head"][1] = .12 + .03 * s(t * 1.5)
    elif face == "laugh":
        b = abs(s(t * 9))
        P["arms"] = [(.42, .16, 1.35, .75), (.42, .16, 1.35, .75)]
        P["lean"], P["head"][0], P["up"] = .10 + .05 * b, -.16 + .08 * b, .012 * b
    elif face == "sleepy":
        P["head"][0], P["head"][1] = .22 + .12 * s(t * 1.1), .12
        P["lean"], P["side"] = .06, .03 * s(t * .9)
    elif face == "happy":
        P["head"][1] = .07 * s(t * 2.4 + ph)
        P["arms"] = [(.20, .26, .55, 0), (.20, .26, .55, 0)]
    elif face == "cheeky":
        P["head"][1], P["head"][2] = -.12, .14
        P["arms"] = [(.55, .02, 1.55, .45 + .06 * s(t * 10)), (.55, .02, 1.55, .45 - .06 * s(t * 10))]

    if old:
        P["arms"][0] = (.42, .22, .55, 0)
    # ---- talking with the hands
    if talk > .05 and face not in ("scared", "shock", "angry", "proud", "laugh"):
        g = talk
        for i in free:
            b = s(t * 3.1 + i * 2.1 + ph)
            f0, o0, b0, t0 = P["arms"][i]
            P["arms"][i] = (f0 * (1 - g) + g * (.62 + .22 * b), o0 * (1 - g) + g * (.26 + .10 * b), b0 * (1 - g) + g * (1.25 + .35 * s(t * 3.1 + i * 2.1 + ph + .8)), t0 * (1 - g) - g * .25)
        P["head"][0] += g * .06 * s(t * 5.3)
        P["head"][2] += g * .07 * s(t * 2.3)

    # ---- asked-for actions
    if action in ("hop", "bounce", "jump"):
        f, h = {"hop": (.62, .30), "bounce": (.95, .07), "jump": (.75, .5)}[action]
        if face in ("sad", "sorry", "worried", "sleepy"):
            h *= .12
        q = (t * f + ph) % 1
        air = s(PI * min(1, max(0, (q - .25) / .55)))
        cr = .55 * h / .3 * (math.exp(-((q - .14) / .08) ** 2) + math.exp(-((q - .90) / .07) ** 2))
        P["legs"] = [(cr + .25 * air * h / .3, 2 * cr + .7 * air * h / .3)] * 2
        P["up"] = P.get("up", 0) + h * air
        if action != "bounce" and face in ("happy", "laugh", "neutral", "proud"):
            for i in free:
                P["arms"][i] = (.4 + 1.9 * air, .30 + .35 * air, .6, 0)
    elif action == "dance":
        c = t * 2 * PI * .9
        P["hiproll"], P["sway"], P["side"] = .13 * s(c), .10 * s(c), -.14 * s(c)
        P["legs"] = [(.25 * max(0, s(c)), .55 * max(0, s(c))), (.25 * max(0, -s(c)), .55 * max(0, -s(c)))]
        P["arms"] = [(.5, 1.5 + .5 * s(c), .9, -.5), (.5, 1.5 - .5 * s(c), .9, -.5)]
        if old:
            P["arms"][0] = (.42, .22, .55, 0)
        P["twist"], P["head"][1], P["swing"] = .2 * s(c / 2), .16 * s(c), s(c)
    elif action == "wobble":
        c = t * 2 * PI * .6
        P["roll"] = .13 * s(c)
        P["head"][1] = -.2 * s(c + .5)
        P["arms"] = [(.2, .9 + .3 * s(c), .4, 0), (.2, .9 - .3 * s(c), .4, 0)]
    elif action == "shake":
        j = s(t * 2 * PI * 6)
        P["twist"], P["side"] = .045 * j, .02 * j
        P["head"][2] += .05 * j
    elif action == "spin":
        P["yaw_add"] = 2 * PI * ((t * .6) % 1)
        P["arms"] = [(.1, 1.2, .2, 0), (.1, 1.2, .2, 0)]
    elif action == "sit":
        P["legs"] = [(1.45, 1.35), (1.45, 1.35)]
        P["hipz"], P["spread"] = .30, .22
    elif action == "sleep":
        P["legs"] = [(1.45, 1.35), (1.45, 1.35)]
        P["hipz"], P["spread"] = .30, .22
        P["head"] = [.42 + .05 * s(t * 1.6), .18, 0]
        P["lean"], P["breath"] = .12, .035 * s(t * 1.6)
        P["arms"] = [(.35, .08, .8, .5), (.35, .08, .8, .5)]
    elif action == "wave":
        P["arms"][1] = (.2, 2.35, .5 + .1, -.35 + .45 * s(t * 11))
    elif action == "clap":
        c = .28 * abs(s(t * 10))
        P["arms"] = [(1.0, .02, 1.05, .55 - c), (1.0, .02, 1.05, .55 - c)]
    elif action == "point":
        P["arms"][1] = (1.45 + .04 * s(t * 6), .10, .08, 0)
        P["lean"] = .05
    elif action == "give":
        P["arms"] = [(1.05, .02, .55, .25), (1.05, .02, .55, .25)]
        P["lean"] = .12
    elif action == "eat":
        P["arms"][1] = (1.05, -.08, 2.0 + .12 * s(t * 8), .5)
    elif action == "cheer":
        P["arms"] = [P["arms"][0], (.2, 2.6 - .2 * s(t * 9), .25, 0)] if old else [(.2, 2.6 + .2 * s(t * 9), .25, 0), (.2, 2.6 - .2 * s(t * 9), .25, 0)]
        P["up"] = .10 * abs(s(t * 6))
    elif action == "laugh" and face != "laugh":
        P["up"] = .015 * abs(s(t * 9))
    return P


# ================================================================== animals
class Animal:
    """Four legs: goat, puppy, cat, cow."""

    def __init__(self, kind="goat", wear=()):
        C = dict(goat=("#F4EFE6", "#A86E42", "#F3C9B8"), puppy=("#D9984E", "#FFF1DC", "#7A4520"), cat=("#F0A24A", "#FFF4E2", "#C8702A"),
                 cow=("#F6F2EA", "#4A2E20", "#F2B5A6"))[kind]
        self.kind = kind
        fur, spot = mat(C[0], "cloth", scale=.5), mat(C[1], "cloth", scale=.5)
        self.root = empty()
        self.body = empty(self.root, (0, 0, .95))
        self.width, self.top = .75, 2.15
        b = tube([(0, .62, .02), (0, .2, 0), (0, -.25, .02), (0, -.50, .08)], [.36, .43, .42, .33], fur, self.body, seg=32, n=26)
        if kind in ("goat", "cow"):
            for x, y, z, r in ((.33, .25, .12, .20), (-.35, -.05, .10, .17), (.22, -.15, .30, .14), (-.18, .50, .22, .16)):
                o = ball((r, r * 1.1, r), spot, self.body, (x * .82, y, z * .9), 24, 16)
        else:
            ball((.27, .40, .30), spot, self.body, (0, -.36, -.13))
        self.legs = []
        for s in (-1, 1):
            for y in (-.38, .50):
                h = empty(self.body, (s * .21, y, -.18))
                tube([(0, 0, .05), (0, 0, -.34)], [.135, .085], fur, h, n=8)
                k = empty(h, (0, 0, -.34))
                tube([(0, 0, 0), (0, 0, -.32)], [.083, .07], fur, k, n=8)
                if kind in ("goat", "cow"):
                    lathe([(.095, -.43), (.092, -.36), (.075, -.31)], mat("#3A241A", "gloss"), k, n=8, seg=20, close=True)
                else:
                    ball((.10, .13, .07), spot if kind == "puppy" else fur, k, (0, -.035, -.36), 24, 14)
                self.legs.append((s, y, h, k))
        self.tail = empty(self.body, (0, .90, .16))
        if kind == "goat":
            tube([(0, 0, 0), (0, .12, .10), (0, .16, .24)], [.07, .075, .015], fur, self.tail)
        elif kind == "cow":
            tube([(0, 0, 0), (0, .12, -.1), (0, .13, -.5)], [.035, .03, .028], fur, self.tail)
            ball((.06, .06, .11), spot, self.tail, (0, .13, -.58))
        else:
            tube([(0, 0, 0), (0, .18, .12), (0, .22, .36), (0, .14, .48)], [.06, .065, .055, .02], fur, self.tail)
        self.neck = empty(self.body, (0, -.46, .22))
        tube([(0, .06, -.12), (0, -.05, .12), (0, -.10, .34)], [.27, .20, .18], fur, self.neck, n=14, seg=24)
        self.headc = h = empty(self.neck, (0, -.14, .52))
        rx, ry, rz = (.33, .36, .37) if kind == "goat" else (.42, .38, .37) if kind in ("puppy", "cat") else (.36, .38, .40)
        skin = C[0]
        _, surf0 = head_mesh(rx, ry, rz, .05, skin, h, blush="#F0A090")
        # muzzle
        mz = {"goat": (.20, .25, .17), "cow": (.27, .24, .18), "puppy": (.20, .20, .145), "cat": (.15, .10, .10)}[kind]
        my = -ry * .62
        ball(mz, mat("#FBEBDD" if kind != "cow" else "#F2B9A8", "skin"), h, (0, my, -.16))

        def surf(x, z):
            a = surf0(x, z)
            k = 1 - (x / mz[0]) ** 2 - ((z + .16) / mz[2]) ** 2
            return min(a, my - mz[1] * math.sqrt(k)) if k > 0 else a
        nose = mat("#3A211A" if kind != "cat" else "#E8808A", "gloss")
        if kind in ("puppy", "cat"):
            ball((.075, .05, .052) if kind == "puppy" else (.04, .03, .03), nose, h, (0, surf(0, -.09) - .01, -.085))
        else:
            for s in (-1, 1):
                ball((.022, .014, .03), nose, h, (s * .06, surf(s * .06, -.11) - .002, -.11), 16, 10)
        self.face = Face(h, surf, skin, rx * .48, .10, .098 if kind != "puppy" else .108, -.235, .085 if kind != "puppy" else .10, {"goat": "#8A5A38", "cow": "#4A2E20"}.get(kind, "#7A4520"),
                         .020, lid_mat=mat(skin, "skin"), brow_dz=1.45, out=.5)
        self.ears = []
        for s in (-1, 1):
            e = empty(h, (s * rx * .82, .04, rz * (.45 if kind != "cat" else .70)))
            if kind in ("goat", "cow"):
                tube([(0, 0, 0), (s * .20, -.01, -.02), (s * .38, -.02, -.12)], [.05, .10, .015], fur, e, flat=.4)
                tube([(s * .05, -.03, 0), (s * .20, -.045, -.025), (s * .32, -.04, -.09)], [.02, .055, .01], mat("#F0B0A4", "skin"), e, flat=.3)
            elif kind == "puppy":
                tube([(0, 0, .06), (s * .13, -.02, .02), (s * .17, -.04, -.22), (s * .12, -.05, -.42)], [.07, .12, .13, .05], mat(C[2], "cloth", scale=.5), e, flat=.45)
            else:
                tube([(0, 0, -.05), (s * .03, 0, .16), (s * .05, 0, .30)], [.13, .08, .012], fur, e, flat=.5)
            self.ears.append((s, e))
        if kind in ("goat", "cow"):
            for s in (-1, 1):
                tube([(s * .12, 0, rz * .86), (s * .17, .03, rz * 1.25), (s * .20, .16, rz * 1.52)], [.055, .042, .008], mat("#B8A48C", "wood"), h)
        if kind == "goat":
            ball((.17, .10, .12), spot, h, (0, surf0(0, .26) + .06, .27))
            tube([(0, surf(0, -.30) + .06, -.29), (0, -.50, -.44), (0, -.47, -.58)], [.06, .045, .006], fur, h)
            torus(.262, .040, mat("#1E6BD0", "cloth"), self.neck, (0, -.03, .06), rot=(.30, 0, 0))
            lathe([(.085, -.10), (.075, -.07), (.06, .0), (.02, .04), (0, .045)], mat("#F2B92C", "metal"), self.neck, (0, -.335, -.05), n=18, seg=24)
        if kind == "cat":
            for s in (-1, 1):
                for q in (-1, 0, 1):
                    tube([(s * .08, my - .07, -.15), (s * .36, my - .05, -.15 + q * .06)], .005, mat("#FFFFFF", "gloss"), h, seg=6, n=6)
        if "muffler" in wear:
            torus(.235, .075, mat("#D81E2C", "cloth"), self.neck, (0, -.04, .14), rot=(.25, 0, 0))
            tube([(.10, -.25, .10), (.14, -.36, -.06), (.14, -.38, -.30)], [.07, .08, .085], mat("#D81E2C", "cloth"), self.neck, flat=.4)

    def animate(self, action, face, t, talk, seed, speed, size, since):
        s = math.sin
        z = .95
        legs = [(0, 0)] * 4
        pitch = 0
        if action in ("walk", "run") and speed > 0:
            run = action == "run"
            amp = .75 if run else .42
            c = 2 * PI * t * speed / (4 * .68 * math.sin(amp) * (1.3 if run else 1) * size)
            off = (0, PI, PI, 0) if not run else (0, PI * .85, .3, PI * 1.1)
            legs = [(amp * s(c + o), max(0, math.cos(c + o)) * (1.2 if run else .8)) for o in off]
            z += .10 * abs(s(c)) if run else .02 * abs(s(c))
            pitch = .10 * s(c) if run else 0
        elif action in ("hop", "bounce", "dance", "jump", "cheer") and face not in ("sad", "worried"):
            h = .10 if action in ("bounce", "dance") else .34
            q = (t * .8 + seed * .3) % 1
            air = s(PI * min(1, max(0, (q - .2) / .6)))
            legs = [(.25 * air, .6 * air)] * 4
            z += h * air
            pitch = -.12 * air
        elif action in ("sit", "sleep"):
            pitch, z = -.42, .78
            legs = [(.42, 0) if y < 0 else (1.5, 1.9) for _, y, _, _ in self.legs]
        else:
            z += .006 * s(t * 2.2 + seed)
        j = .02 * s(t * 45) if face == "scared" or action == "shake" else 0
        self.body.location, self.body.rotation_euler = (j, 0, z), (pitch, j * 1.5, 0)
        for (sd, y, h, k), (a, b) in zip(self.legs, legs):
            h.rotation_euler, k.rotation_euler = (-a - pitch, 0, 0), (b, 0, 0)
        happy = face in ("happy", "laugh", "love", "proud", "cheeky")
        self.tail.rotation_euler = (0 if happy else -.5, 0, (.55 if happy else .12) * s(t * (13 if happy else 3)))
        nod = {"sad": .38, "sorry": .30, "worried": .15, "scared": .12, "shock": -.18, "proud": -.20, "laugh": -.15 + .07 * s(t * 18), "sleepy": .3}.get(face, 0)
        self.neck.rotation_euler = (nod + .04 * s(t * 1.7 + seed) + talk * .10 * s(t * 9), 0, 0)
        self.headc.rotation_euler = (-nod * .3 - pitch * .6, (.16 if face == "curious" else 0) + .05 * s(t * 1.2), .08 * s(t * .8 + seed))
        for sd, e in self.ears:
            e.rotation_euler = (0, sd * ({"sad": .5, "scared": .6, "worried": .35, "shock": -.5, "happy": -.15}.get(face, 0) + .08 * s(t * 2.6)), 0)


class Bird:
    """Two legs and wings: parrot, hen, chick, duck."""

    def __init__(self, kind="parrot", wear=()):
        C = dict(parrot=("#3CC455", "#B8E85A", "#E2242F"), chick=("#FFD02A", "#FFE678", "#F08A1E"), hen=("#F6EFE2", "#FFFFFF", "#F0A01E"), duck=("#FFFFFF", "#F4F4F4", "#F59A1E"))[kind]
        self.kind, self.root = kind, empty()
        f = mat(C[0], "cloth", scale=.45)
        self.body = empty(self.root, (0, 0, 1.05))
        self.width, self.top = .62, 2.9
        lathe([(0, -.72), (.26, -.62), (.44, -.30), (.46, .05), (.34, .42), (.24, .62)], f, self.body, sy=.92)
        ball((.34, .16, .46), mat(C[1], "cloth", scale=.45), self.body, (0, -.31, -.12))
        self.wings = []
        for s in (-1, 1):
            w = empty(self.body, (s * .40, -.02, .30))
            tube([(0, 0, 0), (s * .10, .03, -.34), (s * .03, .12, -.80)], [.14, .24, .03], f, w, flat=.28, n=22, seg=20)
            if kind == "parrot":
                for i, c in enumerate(("#1E8A3C", "#2070D8", "#1850A8")):
                    tube([(s * (.10 + .02 * i), .02 + .03 * i, -.28 - .08 * i), (s * .09, .08 + .03 * i, -.60 - .08 * i), (s * .03, .16 + .03 * i, -.92 - .07 * i)], [.05, .07, .015], mat(c, "cloth", scale=.45), w, flat=.3)
            self.wings.append((s, w))
        self.tail = empty(self.body, (0, .30, -.50))
        for i, c in enumerate(("#1E8A3C", "#2070D8", "#1850A8") if kind == "parrot" else (C[0],) * 3):
            L = .85 if kind == "parrot" else .35
            tube([(0, 0, 0), ((i - 1) * .10, L * .5, -L * .45), ((i - 1) * .16, L * .8, -L)] if kind == "parrot" else [(0, 0, 0), ((i - 1) * .08, .2, .12), ((i - 1) * .14, .3, .34)], [.07, .075, .02], mat(c, "cloth", scale=.45), self.tail, flat=.4)
        self.legs = []
        o = mat(C[2] if kind != "parrot" else "#F08A2A", "gloss")
        for s in (-1, 1):
            h = empty(self.body, (s * .17, 0, -.62))
            tube([(0, 0, 0), (0, 0, -.36)], .038, o, h, n=6)
            for a in (-.5, 0, .5):
                tube([(0, 0, -.38), (math.sin(a) * .20, -math.cos(a) * .20, -.405)], [.035, .02], o, h, n=6, seg=10)
            tube([(0, 0, -.38), (0, .11, -.405)], [.032, .018], o, h, n=5, seg=10)
            self.legs.append((s, h))
        self.neck = empty(self.body, (0, 0, .56))
        self.headc = h = empty(self.neck, (0, -.04, .36))
        _, surf = head_mesh(.47, .45, .45, .04, C[0], h, blush="#F58A8A")
        if kind == "parrot":
            torus(.30, .038, mat("#E8508A", "cloth"), self.body, (0, 0, .56), sc=(1, .95, 1))
            torus(.31, .022, mat("#1A1A1A", "cloth"), self.body, (0, 0, .50), sc=(1, .95, 1))
            for i, a in enumerate((-.3, .05, .4)):
                tube([(0, .02 + .06 * i, .40), (a * .25, .10 + .06 * i, .62), (a * .6, .02 + .05 * i, .80 - .05 * i)], [.05, .06, .01], f, h)
        if kind == "hen":
            for i in range(3):
                ball((.04, .09, .10), mat("#E2242F", "skin"), h, (0, -.12 + .13 * i, .46))
        y = surf(0, -.10)
        bk = mat(C[2], "gloss")
        if kind == "parrot":
            tube([(0, y + .06, .0), (0, y - .16, -.03), (0, y - .20, -.20), (0, y - .13, -.27)], [.13, .12, .065, .01], bk, h, n=20, seg=20)
            self.jaw = empty(h, (0, y + .04, -.16))
            tube([(0, 0, 0), (0, -.11, -.05)], [.09, .04], mat("#A8141E", "gloss"), self.jaw, n=8)
        else:
            w = 1.6 if kind == "duck" else 1
            o1 = tube([(0, y + .05, -.05), (0, y - .17, -.07)], [.09, .025], bk, h, n=10)
            o1.scale = (w, 1, 1)
            self.jaw = empty(h, (0, y + .05, -.10))
            tube([(0, 0, 0), (0, -.15, -.02)], [.06, .02], bk, self.jaw, n=8)
        self.face = Face(h, surf, C[0], .20, .08, .125, -.3, .1, "#14602E" if kind == "parrot" else "#8A6A3A", .022, mouth=False, lid_mat=mat(C[0], "skin"))

    def animate(self, action, face, t, talk, seed, speed, size, since):
        s = math.sin
        up, flap, legs = 0, .05 * s(t * 2 + seed), (0, 0)
        if action in ("walk", "run") and speed > 0:
            c = 2 * PI * t * speed / (.9 * size)
            legs = (.5 * s(c), -.5 * s(c))
            up = .05 * abs(s(c))
            flap = .3 * abs(s(c)) if action == "run" else .05
        elif action in ("hop", "dance", "bounce", "jump", "cheer") or face in ("laugh", "shock"):
            q = abs(s(t * 5 + seed))
            up, flap = .16 * q, .9 * abs(s(t * 11))
        if talk > .1:
            flap = max(flap, .35 + .3 * s(t * 7))
        if action == "sleep":
            up = -.1
        self.body.location = (0, 0, 1.05 + up)
        self.body.rotation_euler = (.05 * s(t * 2), .06 * s(t * 2.3 + seed), 0)
        for (sd, w) in self.wings:
            w.rotation_euler = (0, -sd * flap, 0)
        for (sd, l), a in zip(self.legs, legs):
            l.rotation_euler = (a, 0, 0)
        nod = {"sad": .3, "sorry": .25, "proud": -.18, "shock": -.15, "sleepy": .3}.get(face, 0)
        self.neck.rotation_euler = (nod + talk * .12 * s(t * 8), .14 if face == "curious" else .06 * s(t * 1.9 + seed), .10 * s(t * 1.1 + seed))
        self.jaw.rotation_euler = (talk * .55, 0, 0)


class Quilt:
    """Somebody hiding under a patchwork quilt."""

    def __init__(self, feet=2, wear=()):
        self.root = empty()
        self.body = empty(self.root)
        self.width, self.top = .85, 2.5
        seg, rings = 96, 46
        v = []
        for i in range(rings):
            q = i / (rings - 1)
            for a in np.linspace(0, 2 * PI, seg, endpoint=False):
                r = .78 * (1 - q ** 3.2) ** .5 + .02
                fold = 1 + (.07 * math.sin(9 * a) + .035 * math.sin(17 * a + 1)) * (1 - q) ** .7 + .03 * math.sin(5 * a + 3) * (1 - q)
                v.append((r * fold * math.cos(a), r * fold * .85 * math.sin(a), .20 + 2.2 * q + .03 * math.sin(9 * a) * (1 - q)))
        o = mesh(v, grid_faces(seg, rings), None, self.body)
        cols = ["#D92E3E", "#F5B92A", "#2468C8", "#EE6AA4", "#2FA45A", "#7A42BE"]
        for c in cols:
            o.data.materials.append(mat(c, "cloth"))
        for p in o.data.polygons:
            i, j = p.index // seg, p.index % seg
            p.material_index = (j // 8 * 2 + i // 5 * 3) % 6
        for i in range(0, rings - 2, 5):  # stitched seams
            tube([v[i * seg + j] for j in range(0, seg, 3)] + [v[i * seg]], .012, mat("#FFF3D0", "cloth"), self.body, seg=6, n=90, caps=False)
        self.legs = []
        n = feet
        for i in range(n):
            x = (-.45 + .9 * i / max(1, n - 1)) if n > 2 else (-.2 + .4 * i)
            h = empty(self.root, (x, -.28 if n > 2 else -.05, .3))
            tube([(0, 0, 0), (0, 0, -.2)], .075, mat("#B9744A", "skin"), h, n=6)
            tube([(0, .05, -.22), (0, -.16, -.235)], [.08, .075], mat(["#6B3A1E", "#D8242C", "#2468C8"][i // 2 % 3], "gloss"), h, n=8)
            self.legs.append((1 if i % 2 else -1, h))
        h = empty(self.body, (0, 0, 1.72))
        surf = lambda x, z: -.62 - .10 * math.cos(x * 3) + .12 * z
        for s in (-1, 1):
            ball((.185, .05, .185), mat("#1A0E1E", "cloth"), h, (s * .23, surf(.23, 0) + .02, 0))
            torus(.18, .022, mat("#FFF3D0", "cloth"), h, (s * .23, surf(.23, 0) - .02, 0), rot=(PI / 2, 0, 0))
        self.face = Face(h, surf, "#1A0E1E", .23, 0, .13, -.4, .1, "#1A0E1E", .001, mouth=False, lid_mat=mat("#1A0E1E", "cloth"), out=.8)

    def animate(self, action, face, t, talk, seed, speed, size, since):
        s = math.sin
        c = 2 * PI * t * (speed / (1.0 * size) if speed else 0)
        for sd, h in self.legs:
            h.rotation_euler = (.5 * s(c + (PI if sd > 0 else 0)) if speed else 0, 0, 0)
        up = .12 * abs(s(t * 2.2)) if action in ("hop", "dance") else .05 * abs(s(t * 3)) if action == "bounce" else .03 * abs(s(c))
        self.body.location = (0, 0, up)
        self.body.rotation_euler = (.03 * s(t * 2), .06 * s(c if speed else t * 1.8), 0)


def build_cast(cid, info):
    wear = [w for w in ("muffler",) if w in cid or w in (info.get("wear") or [])]
    words = f"{cid} {info.get('species', '')}".lower()
    for who in ("laddu", "chintu", "pinky", "dadaji"):
        if cid.startswith(who) or info.get("base") == who:
            return Person(who, wear)
    if "quilt" in words or "blanket" in words:
        return Quilt(6 if "six" in cid else 2)
    for keys, kind in (("goat golu", "goat"), ("puppy dog", "puppy"), ("kitten cat", "cat"), ("cow calf buffalo", "cow")):
        if any(k in words.split() or cid.startswith(k) for k in keys.split()):
            return Animal(kind, wear)
    for keys, kind in (("parrot mirchi", "parrot"), ("chick", "chick"), ("hen rooster chicken", "hen"), ("duck duckling", "duck"), ("bird sparrow", "parrot")):
        if any(k in words.split() or cid.startswith(k) for k in keys.split()):
            return Bird(kind, wear)
    return Animal("puppy", wear)


# ================================================================== props
def prop(kind, parent, color=None, text=None):
    """Small 3D things that stand on the ground at the parent's origin, about 1 unit high."""
    P = parent
    col = lambda d: color or d
    if kind in ("pot", "matka"):
        c = mat(col("#B5552C"), "wall", scale=2)
        lathe([(.0, 0), (.24, .01), (.46, .25), (.48, .48), (.34, .72), (.22, .80), (.26, .88), (.29, .90), (.24, .90), (.18, .80), (.10, .6), (0, .55)], c, P, n=60)
        for z, r in ((.44, .487), (.54, .468)):
            torus(r, .012, mat("#FFF1D0", "cloth"), P, (0, 0, z))
        for i in range(16):
            a = 2 * PI * i / 16
            ball(.02, mat("#FFD24A", "cloth"), P, (.485 * math.cos(a), .485 * math.sin(a), .49), 10, 8)
    elif kind == "egg":
        lathe([(0, 0), (.22, .06), (.33, .30), (.30, .58), (.17, .84), (0, .95)], mat(col("#FFF3DF"), "skin"), P, n=40)
    elif kind == "big_egg":
        lathe([(0, 0), (.30, .08), (.44, .40), (.39, .80), (.22, 1.14), (0, 1.28)], mat(col("#7FDDB8"), "dots", "#FFD24A", .8), P, n=44)
    elif kind in ("nest", "basket"):
        for i in range(7):
            torus(.34 + .035 * i, .045, mat("#C08A3A" if i % 2 else "#A8742A", "wood"), P, (0, 0, .05 + .05 * i), rot=(.03 * (-1) ** i, .03 * (-1) ** (i // 2), i))
        ball((.42, .42, .10), mat("#E0B45A", "wood"), P, (0, 0, .16))
        if kind == "nest":
            r = random.Random(1)
            for i in range(60):
                a, z = r.uniform(0, 2 * PI), r.uniform(.05, .38)
                R = .36 + z * .55
                tube([(R * math.cos(a), R * math.sin(a), z), ((R + .07) * math.cos(a + .25), (R + .07) * math.sin(a + .25), z + r.uniform(-.03, .06))], .010, mat("#E8C46A", "wood"), P, seg=5, n=4)
        else:
            tube([(-.5, 0, .35), (-.4, 0, .85), (0, 0, 1.05), (.4, 0, .85), (.5, 0, .35)], .035, mat("#A8742A", "wood"), P)
    elif kind in ("laddoo", "ladoo", "laddoos", "sweets"):
        lathe([(0, .0), (.22, .0), (.30, .03), (.46, .12), (.44, .13), (.28, .06), (0, .05)], mat("#D9A23A", "metal"), P, n=30)
        for x, y, z in [(-.17, -.08, .18), (.17, -.08, .18), (0, .16, .18), (0, 0, .42), (0, -.24, .18)]:
            blob(.15, mat(col("#F39A1E"), "wall", scale=6), P, (x, y, z), .05, 2, 3)
    elif kind in ("jalebi", "jalebis"):
        lathe([(0, .0), (.22, .0), (.30, .03), (.46, .12), (.44, .13), (.28, .06), (0, .05)], mat("#D8D8DC", "metal"), P, n=30)
        for i in range(3):
            q = np.linspace(0, 5.2 * PI, 44)
            o = tube([((.05 + .012 * a) * math.cos(a), (.05 + .012 * a) * math.sin(a), 0) for a in q], .034, mat("#F27A12", "gloss"), P, (-.12 + .13 * i, -.05 * i, .16 + .07 * i), n=120, seg=10)
    elif kind == "box":
        c = mat(col("#B8823F"), "wood", scale=.6)
        box((.95, .75, .70), c, P, (0, 0, .35), .03)
        box((.12, .77, .71), mat("#E6C98A", "cloth"), P, (0, 0, .355), .01)
        for s in (-1, 1):
            box((.46, .74, .025), c, P, (s * .67, 0, .585), .01, rot=(0, s * .55, 0))
    elif kind == "gift":
        box((.75, .75, .65), mat(col("#E0304A"), "gloss"), P, (0, 0, .325), .03)
        g = mat("#FFD23A", "gloss")
        box((.12, .77, .67), g, P, (0, 0, .33), .01); box((.77, .12, .67), g, P, (0, 0, .33), .01)
        for s in (-1, 1):
            torus(.14, .035, g, P, (s * .13, 0, .76), rot=(PI / 2, s * .6, 0))
    elif kind == "ball":
        ball(.36, mat(col("#E8323A"), "stripes", "#FFE24A", .7), P, (0, 0, .36))
    elif kind == "table":
        w = mat(col("#8A5426"), "wood")
        box((1.5, .8, .08), w, P, (0, 0, .78), .03)
        for x in (-.62, .62):
            for y in (-.3, .3):
                box((.09, .09, .76), w, P, (x, y, .38), .02)
    elif kind in ("lantern", "diya", "lamp"):
        if kind == "diya":
            lathe([(0, 0), (.2, .02), (.30, .14), (.26, .15), (0, .06)], mat("#B5552C", "wall"), P, n=20)
            lathe([(0, .14), (.06, .20), (.04, .30), (0, .42)], mat("#FF9A1E", "glow", scale=.45), P, n=20, seg=16)
        else:
            lathe([(.22, 0), (.24, .05), (.16, .10)], mat("#C9962E", "metal"), P, n=10, close=True)
            lathe([(.16, .10), (.21, .30), (.15, .50)], mat("#FFC45A", "glow", scale=.5), P, n=16)
            lathe([(.20, .50), (.14, .60), (.04, .66), (0, .66)], mat("#C9962E", "metal"), P, n=12)
            torus(.15, .015, mat("#C9962E", "metal"), P, (0, 0, .78), rot=(PI / 2, 0, 0))
    elif kind in ("book", "books"):
        for i, c in enumerate(("#E0304A", "#2468C8", "#2FA45A")):
            box((.62, .46, .10), mat(c, "cloth"), P, (.03 * (-1) ** i, 0, .06 + .115 * i), .015, rot=(0, 0, .12 * (-1) ** i))
            box((.60, .44, .075), mat("#FFF8E6", "cloth"), P, (.03 * (-1) ** i + .02, -.02, .06 + .115 * i), .005, rot=(0, 0, .12 * (-1) ** i))
    elif kind in ("balloon", "balloons"):
        for i, c in enumerate((color,) if color else ("#E8323A", "#2F7FE0", "#FFC91A")):
            x = (i - 1) * .42 if not color else 0
            lathe([(0, 1.35), (.05, 1.38), (.20, 1.55), (.29, 1.82), (.22, 2.08), (0, 2.18)], mat(c, "gloss"), P, (x, 0, .12 * (i % 2)), n=30)
            tube([(x, 0, 1.36 + .12 * (i % 2)), (x * .5, 0, .8), (0, 0, .05)], .007, mat("#FFFFFF", "cloth"), P, seg=6)
    elif kind in ("apple", "mango", "guava", "orange", "tomato", "lemon"):
        c = {"apple": "#D8202C", "mango": "#F7A61E", "guava": "#9ACB4A", "orange": "#F5861E", "tomato": "#E23224", "lemon": "#F6D82E"}[kind]
        lathe([(0, .03), (.16, .0), (.34, .22), (.36, .42), (.24, .62), (.07, .60), (0, .56)] if kind != "mango" else [(0, 0), (.22, .06), (.34, .30), (.26, .58), (.10, .74), (0, .76)], mat(col(c), "gloss"), P, n=34)
        tube([(0, 0, .56), (.03, 0, .74)], .02, mat("#5A3A1A", "wood"), P, seg=8, n=6)
        tube([(.03, 0, .68), (.14, -.02, .78), (.28, -.02, .72)], [.02, .07, .01], mat("#3FA03A", "leaf"), P, flat=.25)
    elif kind == "banana":
        for i in range(3):
            tube([(-.35, .07 * i, .42), (-.1, .07 * i, .10), (.25, .07 * i, .10), (.42, .07 * i, .36)], [.03, .085, .085, .025], mat("#FBD22E", "gloss"), P)
    elif kind == "carrot":
        tube([(0, 0, .02), (0, 0, .75)], [.02, .16], mat("#F07A1A", "gloss"), P)
        for a in range(5):
            tube([(0, 0, .80), (.16 * math.cos(a * 1.26), .16 * math.sin(a * 1.26), 1.15)], [.03, .012], mat("#3FA03A", "leaf"), P, seg=8, n=8)
    elif kind in ("bat", "cricket_bat"):
        box((.26, .09, .85), mat(col("#D8A860"), "wood"), P, (0, 0, .45), .03); tube([(0, 0, .85), (0, 0, 1.3)], .04, mat("#B02A2A", "cloth"), P)
    elif kind == "kite":
        c = empty(P, (0, 0, .9)); c.rotation_euler = (0, PI / 4, 0)
        box((.85, .02, .85), mat(col("#E8324A"), "cloth"), c, bevel=.004)
        box((.42, .024, .42), mat("#FFD23A", "cloth"), c, (-.2, 0, .2), .002); box((.42, .024, .42), mat("#2F7FE0", "cloth"), c, (.2, 0, -.2), .002)
        tube([(0, 0, .3), (.12, 0, .15), (-.05, 0, .05), (.1, 0, -.0)], .012, mat("#FFD23A", "cloth"), P)
    elif kind in ("bed", "charpai", "cot"):
        w = mat("#7A4A22", "wood")
        for x in (-1, 1):
            for y in (-.45, .45):
                lathe([(.05, 0), (.07, .2), (.05, .45), (.07, .62)], w, P, (x, y, 0), n=12, seg=16, close=True)
        box((2.1, 1.0, .07), w, P, (0, 0, .46)); box((1.95, .88, .10), mat(col("#E8E0CC"), "stripes", "#C8412E", 2), P, (0, 0, .54), .04)
        box((.45, .7, .16), mat("#FFFFFF", "cloth"), P, (-.72, 0, .66), .07)
    elif kind in ("bush", "plant"):
        cs = [(.22 * math.cos(i * 1.6), .18 * math.sin(i * 1.6), .28 + .07 * i, .30) for i in range(4)]
        for c in cs:
            blob(.27, mat("#2C6E2A", "leaf"), P, c[:3], .2, 1, 2)
        leaves(P, cs, 1500, .12, ["#4FAE3C", "#3B9434"], random.Random(5))
    elif kind == "rock":
        blob((.42, .34, .26), mat(col("#8C8880"), "wall", scale=2), P, (0, 0, .18), .22, 3, 3)
    elif kind in ("flower", "flowers", "flower_pot"):
        flower_pot(P, random.Random(3), 1.3)
    elif kind == "bicycle":
        for x in (-.55, .55):
            torus(.36, .03, mat("#1E1E1E", "gloss"), P, (x, 0, .38), rot=(PI / 2, 0, 0))
            for i in range(6):
                a = i * PI / 6
                tube([(x - .34 * math.cos(a), 0, .38 - .34 * math.sin(a)), (x + .34 * math.cos(a), 0, .38 + .34 * math.sin(a))], .005, mat("#D8D8DC", "metal"), P, seg=5, n=3)
        f = mat(col("#E0304A"), "gloss")
        for a, b in (((-.55, .38), (-.15, .85)), ((-.15, .85), (.42, .80)), ((-.05, .35), (.42, .80)), ((-.55, .38), (-.05, .35)), ((-.05, .35), (-.18, .95)), ((.55, .38), (.38, 1.02))):
            tube([(a[0], 0, a[1]), (b[0], 0, b[1])], .03, f, P, seg=10, n=4)
        ball((.16, .09, .05), mat("#2A1A12", "gloss"), P, (-.18, 0, .99)); tube([(.36, -.22, 1.04), (.38, 0, 1.05), (.36, .22, 1.04)], .025, mat("#1E1E1E", "gloss"), P)
    else:
        return False
    return True


def svg_prop(shapes, parent):
    """A drawn prop (SVG shapes already turned into polygons) becomes a thick, rounded 3D relief."""
    for i, sh in enumerate(shapes):
        cu = bpy.data.curves.new("c", "CURVE")
        cu.dimensions = "2D"
        cu.fill_mode = "BOTH"
        big = sh["size"]
        cu.extrude = max(.012, min(.16, big * .16)) if sh["fill"] else .015
        cu.bevel_depth = min(.05, big * .07)
        cu.bevel_resolution = 3
        for poly in sh["polys"]:
            sp = cu.splines.new("POLY")
            sp.points.add(len(poly) - 1)
            for p, (x, z) in zip(sp.points, poly):
                p.co = (x, z, 0, 1)
            sp.use_cyclic_u = True
        ob = link(bpy.data.objects.new("c", cu), parent, (0, -sh["depth"], 0))
        ob.rotation_euler = (PI / 2, 0, 0)
        cu.materials.append(mat(sh["color"], "gloss"))


# ================================================================== sets
def leaves(parent, centres, n, size, cols, rnd):
    """Thousands of small leaves around the crown, so trees look real."""
    for c in cols:
        v, f = [], []
        for _ in range(n // len(cols)):
            x, y, z, r = rnd.choice(centres)
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1) + .2)).normalized()
            p = Vector((x, y, z)) + d * r * rnd.uniform(.88, 1.16)
            a = d.cross(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))).normalized()
            b = (a.cross(d) + d * rnd.uniform(-.5, .9)).normalized()
            L, w = size * rnd.uniform(.7, 1.3), size * .30
            i = len(v)
            v += [p - b * L * .5, p + a * w, p + b * L * .6, p - a * w]
            f.append((i, i + 1, i + 2, i + 3))
        mesh(v, f, mat(c, "leaf", scale=.5), parent, smooth=False)


def flower_pot(parent, rnd, k=1.0):
    g = empty(parent); g.scale = (k, k, k)
    lathe([(.13, 0), (.15, .02), (.20, .24), (.23, .25), (.23, .30), (.18, .30), (.16, .22), (0, .22)], mat("#B5552C", "wall", scale=2), g, n=30, seg=24)
    c = rnd.choice(["#F7A316", "#FFCC1E", "#E83A5A", "#F06AA8"])
    for i in range(9):
        a, r = rnd.uniform(0, 2 * PI), rnd.uniform(.02, .20)
        x, y, z = r * math.cos(a), r * math.sin(a), rnd.uniform(.42, .62)
        tube([(x * .3, y * .3, .22), (x, y, z)], .011, mat("#3F8A34", "leaf"), g, seg=6, n=5)
        blob(.062, mat(c, "cloth", scale=.3), g, (x, y, z), .35, i, 2)
    for i in range(6):
        a = i * 1.05
        tube([(0, 0, .25), (.14 * math.cos(a), .14 * math.sin(a), .36), (.26 * math.cos(a), .26 * math.sin(a), .33)], [.015, .045, .006], mat("#3F9A3A", "leaf"), g, flat=.25, seg=8, n=10)
    return g


def tree(parent, rnd, h=3.6, fruit=None):
    tk = mat("#6E4526", "wood", scale=.5)
    tube([(0, 0, -.1), (.05, 0, h * .25), (-.04, 0, h * .5), (.05, 0, h * .68)], [.30, .20, .17, .10], tk, parent, n=24, seg=16)
    for s in (-1, 1):
        tube([(0, 0, h * .42), (s * .35, 0, h * .56), (s * .7, .05, h * .68)], [.11, .08, .04], tk, parent)
    cs = []
    for i in range(15):
        a, r, z = rnd.uniform(0, 2 * PI), rnd.uniform(.1, 1.15), rnd.uniform(.60, 1.0)
        sz = rnd.uniform(.42, .68) * h / 3.6
        cs.append((r * math.cos(a) * h / 3.6, r * .8 * math.sin(a) * h / 3.6, h * z, sz))
        blob(sz * .90, mat("#2C6E2A", "leaf", scale=3), parent, cs[-1][:3], .2, i, 3)
        if fruit and i % 2:
            ball(.085, mat(fruit, "gloss"), parent, (r * 1.15 * math.cos(a), -abs(r * math.sin(a)) - .45, h * z - .30), 16, 12)
    leaves(parent, cs, 15000, .115, ["#4FAE3C", "#3B9434", "#79C24C"], rnd)


def house(parent, rnd, wall, trim, roof="tile"):
    w, d, h = 3.0, 2.2, 2.0
    box((w, d, h), mat(wall, "wall"), parent, (0, 0, h / 2), .06)
    box((w + .10, d + .1, .34), mat(trim, "wall"), parent, (0, 0, .17), .04)
    for i in range(9):  # painted folk pattern
        x = -w / 2 + .25 + i * (w - .5) / 8
        torus(.085, .012, mat("#FFFFFF", "cloth"), parent, (x, -d / 2 - .055, .22), rot=(PI / 2, 0, 0))
        ball((.03, .01, .03), mat("#FFFFFF", "cloth"), parent, (x, -d / 2 - .055, .22), 12, 8)
    dr = mat("#7A3E1C", "wood")
    box((.78, .08, 1.36), mat(trim, "wood"), parent, (-.55, -d / 2 - .02, .68), .03)
    box((.62, .08, 1.26), dr, parent, (-.55, -d / 2 - .05, .64), .03)
    box((.02, .09, 1.22), mat("#3A1C0C", "wood"), parent, (-.55, -d / 2 - .055, .64), 0)
    ball(.035, mat("#E8B83A", "metal"), parent, (-.46, -d / 2 - .11, .66), 12, 8)
    box((.80, .08, .72), mat(trim, "wood"), parent, (.72, -d / 2 - .02, 1.12), .03)
    box((.64, .06, .56), mat("#2A3A4A" if not house.night else "#FFC56A", "gloss" if not house.night else "glow", scale=1 if not house.night else .7), parent, (.72, -d / 2 - .045, 1.12), .01)
    for x in (.58, .72, .86):
        box((.025, .07, .56), mat(trim, "wood"), parent, (x, -d / 2 - .06, 1.12), .005)
    rm = mat("#B5502E" if roof == "tile" else "#C8A050", "wood", scale=.8)
    for s in (-1, 1):
        o = box((w + .6, 1.65, .12), rm, parent, (0, s * .66, h + .42), .03, rot=(s * -.60, 0, 0))
        if s < 0 and roof == "tile":
            for i in range(19):
                x = -w / 2 - .24 + i * (w + .48) / 18
                tube([(x, -1.36, h - .02), (x, 0, h + .92)], .085, rm if i % 2 else mat("#C8623A", "wood", scale=.8), parent, n=8, seg=10)
        elif s < 0:
            for i in range(46):
                x = -w / 2 - .28 + i * (w + .56) / 45
                tube([(x, -1.42, h - .08 + rnd.uniform(-.06, .04)), (x, -.05, h + .95)], rnd.uniform(.035, .055), mat(rnd.choice(["#C8A050", "#B88C3E", "#D8B466"]), "wood", scale=.8), parent, n=4, seg=6)
    m = mat("#F7A316", "cloth", scale=.4)  # marigold garland over the door
    for i in range(13):
        q = i / 12
        blob(.05, m if i % 3 else mat("#E8462A", "cloth", scale=.4), parent, (-.95 + .8 * q, -d / 2 - .10, 1.52 - .22 * math.sin(PI * q)), .3, i, 2)


house.night = False


def fence(parent, x0, x1, y, color="#B07A44"):
    n = int((x1 - x0) / .28)
    m = mat(color, "wood")
    for i in range(n + 1):
        box((.12, .05, .78), m, parent, (x0 + i * .28, y, .40), .03, rot=(0, .03 * math.sin(i * 3), 0))
    for z in (.28, .58):
        box((x1 - x0 + .2, .04, .08), m, parent, ((x0 + x1) / 2, y + .04, z), .01)


def grass(rnd, n, area, avoid=0.0, color="#4FA03A"):
    """Tufts of grass blades in one mesh."""
    v, f = [], []
    for _ in range(n):
        x, y = rnd.uniform(-area[0], area[0]), rnd.uniform(area[1], area[2])
        if abs(x) < avoid and y < .7:
            continue
        for _ in range(5):
            a, h = rnd.uniform(0, 2 * PI), rnd.uniform(.05, .13)
            w = .010
            bx, by = x + rnd.uniform(-.05, .05), y + rnd.uniform(-.05, .05)
            dx, dy = math.cos(a), math.sin(a)
            i = len(v)
            v += [(bx - dy * w, by + dx * w, 0), (bx + dy * w, by - dx * w, 0), (bx + dx * h * .35, by + dy * h * .35, h)]
            f.append((i, i + 1, i + 2))
    if f:
        mesh(v, f, mat(color, "plain"))


def light(kind, energy, color, rot=None, loc=(0, 0, 0), size=1.0):
    l = bpy.data.lights.new("l", kind)
    l.energy, l.color = energy, lin(color)
    if kind == "SUN":
        l.angle = size
    elif kind == "AREA":
        l.size = size
    else:
        l.shadow_soft_size = size
    o = link(bpy.data.objects.new("l", l), None, loc)
    if rot:
        o.rotation_euler = rot
    return o


def sky(top, horizon, strength):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.inputs[1].default_value = strength
    tc, sep, r = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[2], r.inputs[0])
    nt.links.new(r.outputs[0], bg.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = .0, (*lin(horizon), 1)
    e[1].position, e[1].color = .55, (*lin(top), 1)


def build_set(desc, tod, seed):
    """Village places, chosen from the words of the scene's background description."""
    d = (desc or "").lower()
    rnd = random.Random(seed)
    has = lambda *w: any(x in d for x in w)
    night, sunset = tod == "night" or "night" in d, tod == "sunset" or "sunset" in d
    house.night = night
    inside = tod == "indoor" or has("kitchen", "bedroom", "living room", "classroom", "inside", "room ", "interior", "shop interior")
    if night:
        sky("#101C58", "#3A4A9A", .55)
        light("SUN", 1.5, "#9DB6FF", (.75, .25, .5), size=.06)
    elif sunset:
        sky("#5A62C8", "#FF9A52", 1.0)
        light("SUN", 4.2, "#FFB070", (1.05, .1, .9), size=.05)
    elif tod == "morning":
        sky("#1E78E6", "#B4DCFF", 1.2)
        light("SUN", 4.0, "#FFE2B4", (.95, .1, .75), size=.05)
    else:
        sky("#1268E0", "#9AD4FF", 1.25)
        light("SUN", 4.6, "#FFF3DC", (.72, .15, .6), size=.05)
    warm = "#FFB868"
    if inside:
        wall = rnd.choice(["#F2C879", "#8FC7B8", "#F0A98A", "#A9C4E8"])
        if has("yellow"): wall = "#F2C24E"
        if has("blue"): wall = "#7FB2E0"
        if has("green"): wall = "#94C98A"
        mesh([(-7, -7, 0), (7, -7, 0), (7, 3, 0), (-7, 3, 0)], [(0, 1, 2, 3)], mat("#A8673E", "wall", scale=.7))
        box((14, .2, 7), mat(wall, "wall"), None, (0, 2.4, 3.5), 0)
        box((14, .24, .5), mat("#A8452E", "wall"), None, (0, 2.36, .25), .01)
        for i in range(24):
            torus(.10, .012, mat("#FFF4DC", "cloth"), None, (-5.5 + i * .48, 2.23, .27), rot=(PI / 2, 0, 0))
        lathe([(0, .012), (1.75, .014), (1.8, .0)], mat("#C43A3A", "stripes", "#F2D08A", .001), None, (0, .2, 0), seg=64, n=4, smooth=False)
        torus(1.6, .02, mat("#F2D08A", "cloth"), None, (0, .2, .015)); torus(1.2, .02, mat("#F2D08A", "cloth"), None, (0, .2, .015))
        w = empty(None, (1.25, 2.28, 2.55))  # window
        box((1.5, .12, 1.5), mat("#7A4320", "wood"), w, bevel=.03)
        box((1.28, .14, 1.28), mat("#20357E" if night else "#BFE4FF", "glow", scale=.12 if night else .5), w, bevel=.01)
        if night:
            ball((.17, .02, .17), mat("#FFF6D0", "glow", scale=.6), w, (.25, -.08, .25))
        box((.06, .18, 1.3), mat("#7A4320", "wood"), w); box((1.3, .18, .06), mat("#7A4320", "wood"), w)
        for k, z in enumerate((2.2, 3.1)):  # shelf with pots
            box((2.3, .42, .07), mat("#7A4320", "wood"), None, (-1.35, 2.05, z))
            for i in range(4):
                p = empty(None, (-2.2 + i * .56, 2.0, z + .04)); p.scale = (.48,) * 3
                if has("kitchen") or i % 2:
                    lathe([(0, 0), (.3, .02), (.46, .3), (.36, .6), (.24, .72), (.32, .80)], mat(rnd.choice(["#D9A23A", "#C8C8CE", "#C8703A"]), "metal"), p, n=26)
                else:
                    flower_pot(p, rnd, 1.6) if k else prop("books", p)
        if has("kitchen", "stove"):
            s = empty(None, (2.5, 1.5, 0))
            box((1.3, .9, .7), mat("#B5683E", "wall"), s, (0, 0, .35), .10)
            blob((.28, .2, .12), mat("#FF7A1E", "glow", scale=1.6), s, (0, -.35, .25), .3, 1, 3)
            p = empty(s, (0, 0, .7)); p.scale = (.6,) * 3; prop("pot", p, "#3A3A40")
        if has("class", "school"):
            box((3.0, .1, 1.5), mat("#1E5A3E", "wall"), None, (0, 2.26, 2.6)); box((3.2, .08, 1.7), mat("#8A5426", "wood"), None, (0, 2.29, 2.6), .03)
        if has("bed", "sleep"):
            b = empty(None, (-2.2, 1.2, 0)); prop("bed", b)
        light("AREA", 300 if not night else 190, warm if night else "#FFE8C8", (.85, 0, .35), (2.2, -3.2, 4.2), 2.5)
        light("AREA", 130 if not night else 90, "#BFD8FF", (1.0, 0, -.7), (-3.4, -3.0, 3.0), 3)
        if night:
            p = empty(None, (-.2, 1.95, 3.14)); p.scale = (.6,) * 3; prop("lantern", p)
            light("POINT", 60, warm, loc=(-.2, 1.5, 3.2), size=.25)
        return
    # ---- outdoors
    gcol, gcol2 = ("#5FA83E", "#8DBB4C") if not has("courtyard", "lane", "market", "yard", "street", "veranda", "potter", "stall") else ("#C9986A", "#B98456")
    sandy = gcol == "#C9986A"
    n = 60
    xs, ys = np.linspace(-26, 26, n), np.linspace(-9, 46, n)
    v = [(x, y, .0 if y < 6 else .02 * (y - 6) ** 1.35 * (1 + .25 * math.sin(x * .4))) for y in ys for x in xs]
    mesh(v, grid_faces(n, n, wrap=False), mat(gcol, "grass", gcol2, .6 if not sandy else .4))
    if sandy:
        grass(rnd, 1500, (7, 2.4, 9), 0, "#4E9638")
    else:
        grass(rnd, 3500, (1.9, -4.6, -2.6), .0, "#57A83C")
        grass(rnd, 7000, (5.0, -3.2, 8), .0, "#57A83C")
        grass(rnd, 4000, (4.0, -3.2, 6), .0, "#7CC04A")
    for i in range(7):  # far hills
        blob((rnd.uniform(6, 11), 4, rnd.uniform(2.2, 4.2)), mat(rnd.choice(["#4C9A4A", "#5AA85A", "#68B070"]), "grass", scale=.3), None, (-21 + i * 7, 34 + rnd.uniform(-3, 5), 1.0), .10, i, 3)
    if not night:
        for i in range(7):
            c = empty(None, (rnd.uniform(-17, 17), 42, rnd.uniform(10, 21)))
            for j in range(5):
                R_ = rnd.uniform(1.0, 1.8) * (1.15 - .22 * abs(j - 2))
                blob((R_ * 1.25, R_, R_ * .8), mat("#FFFFFF", "cloud"), c, (j * 1.25 - 2.5, 0, R_ * .45), .07, j, 4)
    else:
        ball(2.0, mat("#FFF4CC", "glow", scale=.45), None, (7, 44, 19))
        for i in range(90):
            ball(rnd.uniform(.03, .07), mat("#FFFFFF", "glow", scale=.8), None, (rnd.uniform(-22, 22), 45, rnd.uniform(6, 30)), 6, 5)
    walls = [("#3F8ED0", "#F2EBD8"), ("#F2B93A", "#B5402E"), ("#E8806A", "#FFF1DC"), ("#6ABFA4", "#F5E3B8"), ("#F0DDBE", "#B5552C")]
    if has("blue"): walls.insert(0, walls.pop(0))
    elif has("yellow"): walls.insert(0, walls.pop(1))
    else: rnd.shuffle(walls)
    if not has("pond", "river", "forest", "field only", "hill top", "sky"):
        spots = [(-2.35, 5.0, .10), (3.0, 6.6, -.18), (-7.4, 8.6, .2), (8.2, 9.5, -.25)]
        for (x, y, r), (a, b) in zip(spots[:2 if has("farm", "hen", "field", "garden", "orchard") else 4], walls):
            h = empty(None, (x, y, 0)); h.rotation_euler = (0, 0, r); h.scale = (1.08,) * 3
            house(h, rnd, a, b, "thatch" if has("farm", "hen", "hut") or rnd.random() < .3 else "tile")
    fr = "#F7A61E" if has("mango") else "#C8DC5A" if has("guava") else "#D8202C" if has("apple") else None
    for x, y, h in [(2.2, 3.5, 3.5), (-4.9, 4.6, 4.2), (5.6, 5.4, 4.4)] + ([(-1.3, 4.8, 3.8), (.6, 7, 4.5)] if has("forest", "orchard", "garden", "jungle") else []):
        t = empty(None, (x, y, 0)); t.rotation_euler = (0, 0, rnd.uniform(0, 1)); tree(t, rnd, h, fr)
    if has("banyan"):
        t = empty(None, (-1.6, 4.4, 0)); t.scale = (1.3,) * 3; tree(t, rnd, 4.2)
    if has("fence", "farm", "hen", "garden", "field", "yard") or not sandy:
        fence(None, -5.5, 5.5, 2.75)
    for x, y in [(-1.55, 2.0), (1.75, 2.1), (-2.2, 2.5), (2.35, 2.45)]:
        p = empty(None, (x + rnd.uniform(-.1, .1), y, 0)); flower_pot(p, rnd, 1.15)
    for x in (-3.2, 3.4, -4.0, 4.3):
        p = empty(None, (x, 2.3, 0)); prop("bush", p)
    if has("hay", "farm", "hen", "cow"):
        g = empty(None, (-2.6, 3.4, 0))
        blob((.95, .8, .85), mat("#E2B64C", "wood", scale=1.5), g, (0, 0, .55), .10, 2, 4)
        for i in range(160):
            a, z = rnd.uniform(0, 2 * PI), rnd.uniform(.05, 1.2)
            R = .95 * math.sqrt(max(0, 1 - ((z - .5) / .95) ** 2))
            tube([(R * math.cos(a), R * .85 * math.sin(a), z), ((R + .12) * math.cos(a + .1), (R + .1) * .85 * math.sin(a + .1), z - .12)], .010, mat("#F0CC6A", "wood"), g, seg=4, n=3)
    if has("pot", "potter"):
        for i, (x, y, k) in enumerate(((-1.9, 2.8, .9), (-1.35, 3.1, .7), (2.0, 3.0, .8), (-2.5, 3.0, .6))):
            p = empty(None, (x, y, 0)); p.scale = (k,) * 3; prop("pot", p, ["#B5552C", "#C8703A", "#8E3E1E", "#D98A4A"][i])
    if has("stall", "market", "shop", "mela", "fair"):
        s = empty(None, (1.7, 3.6, 0))
        box((2.2, .9, .9), mat("#8A5426", "wood"), s, (0, 0, .45), .04)
        for x in (-1.05, 1.05):
            tube([(x, -.4, 0), (x, -.4, 2.3)], .05, mat("#6E4020", "wood"), s)
        for i in range(8):
            box((.30, 1.3, .05), mat("#E0304A" if i % 2 else "#FFF4DC", "cloth"), s, (-1.05 + i * .30, -.25, 2.3), .015, rot=(.28, 0, 0))
        for i, k in enumerate(("laddoo", "jalebi", "lantern")):
            p = empty(s, (-.7 + i * .7, -.1, .9)); p.scale = (.55,) * 3; prop(k, p)
    if has("cot", "charpai"):
        p = empty(None, (-1.9, 2.9, 0)); p.rotation_euler = (0, 0, .25); prop("charpai", p)
    if has("swing"):
        s = empty(None, (2.0, 3.0, 0))
        for x in (-.8, .8):
            tube([(x, 0, 0), (x, 0, 2.4)], .06, mat("#8A5426", "wood"), s); tube([(x * .6, 0, 2.4), (x * .6, -.1, .7)], .015, mat("#E8D8A8", "cloth"), s, seg=6)
        tube([(-.9, 0, 2.4), (.9, 0, 2.4)], .07, mat("#8A5426", "wood"), s); box((1.1, .4, .06), mat("#E0304A", "wood"), s, (0, -.1, .68))
    if has("pond", "river", "lake"):
        lathe([(0, .02), (3.2, .02), (3.4, .0)], mat("#3A8ED8", "gloss"), None, (0, 5.5, 0), sy=.5, seg=64, n=3, smooth=False)
        for i in range(8):
            ball((.32, .30, .015), mat("#3F9A3A", "leaf"), None, (rnd.uniform(-2.4, 2.4), 5.5 + rnd.uniform(-1.1, 1.1), .035), 20, 8)
    if has("well"):
        p = empty(None, (-1.9, 3.1, 0)); lathe([(.62, 0), (.62, .6), (.48, .6), (.48, 0)], mat("#A89A88", "wall", scale=2), p, n=4, smooth=False)
    # lamps and bunting
    if night or sunset or has("lamp", "lantern", "diwali", "festival", "garland", "mela"):
        for i in range(17):
            q = i / 16
            x, z = -4 + 8 * q, 3.35 - .5 * math.sin(3 * PI * q) ** 2
            ball(.065, mat("#FFC860", "glow", scale=2.2 if night else .8), None, (x, 3.0, z), 12, 8)
        tube([(-4 + 8 * q, 3.0, 3.42 - .5 * math.sin(3 * PI * q) ** 2) for q in np.linspace(0, 1, 33)], .010, mat("#2A1A12", "cloth"), None, seg=5, n=66)
    if night:
        for x, y in ((-1.35, 1.7), (1.5, 1.8)):
            p = empty(None, (x, y, 0)); p.scale = (.75,) * 3; prop("lantern", p)
            light("POINT", 34, warm, loc=(x, y - .25, .55), size=.15)
        light("AREA", 115, "#FFCF96", (.95, 0, .5), (2.8, -3.6, 3.4), 2.2)
        light("AREA", 60, "#9DB6FF", (1.0, 0, -.8), (-3.6, -2.6, 3.2), 3)
    else:
        light("AREA", 95, "#FFF0DC", (1.15, 0, -.55), (-2.6, -4.2, 2.4), 3)
    light("AREA", 70 if not night else 40, "#FFF4E6", (1.36, 0, 0), (.2, -6.4, 2.6), 3.2)  # soft light on the faces
    # flowers close to the camera, out of focus: depth, like a film picture
    for x, y in ((-.60, -2.3), (.62, -2.4), (-1.75, -1.6), (1.8, -1.7)):
        g = empty(None, (x, y, -.02))
        for i in range(9):
            a, q, hh = rnd.uniform(0, 2 * PI), rnd.uniform(.02, .26), rnd.uniform(.16, .36)
            X, Y = q * math.cos(a), q * math.sin(a)
            tube([(X * .5, Y * .5, 0), (X, Y, hh)], .008, mat("#3F8A34", "leaf"), g, seg=6, n=5)
            blob(.052, mat(rnd.choice(["#FFC61E", "#FF7A2A", "#F0559A", "#FFFFFF"]), "cloth", scale=.3), g, (X, Y, hh), .35, i, 2)
            tube([(X * .4, Y * .4, 0), (X * .9 + .05, Y * .9, hh * .5), (X * 1.3 + .10, Y * 1.3, hh * .55)], [.010, .030, .003], mat("#4FA03A", "leaf"), g, flat=.25, seg=8, n=8)
    if sandy:  # pebbles and fallen petals
        for i in range(70):
            x, y = rnd.uniform(-3.5, 3.5), rnd.uniform(-3, 2.6)
            if rnd.random() < .55:
                ball((rnd.uniform(.015, .04),) * 2 + (.015,), mat(rnd.choice(["#A98A6A", "#8C7A66", "#C9B394"]), "plain"), None, (x, y, .006), 10, 7)
            else:
                o = ball((.035, .020, .004), mat(rnd.choice(["#FF9A2A", "#F0559A", "#FFD24A"]), "cloth"), None, (x, y, .010), 10, 6)
                o.rotation_euler = (0, 0, rnd.uniform(0, 3))
    light("AREA", 110, "#FFE2B8" if not night else "#A8C0FF", (-1.15, 0, .5), (1.6, 3.0, 3.4), 2)  # rim light from behind


def freeze_set():
    """The set never moves: melt it into one object, so that every new frame is prepared much faster."""
    dg = bpy.context.evaluated_depsgraph_get()
    verts, loops, starts, mats, smooth_, slots, nv, nl = [], [], [], [], [], [], 0, 0
    old = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for o in old:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        n, l, p = len(me.vertices), len(me.loops), len(me.polygons)
        if p:
            co, vi, st, mi, sm = np.empty(n * 3, "f"), np.empty(l, "i"), np.empty(p, "i"), np.empty(p, "i"), np.empty(p, "?")
            me.vertices.foreach_get("co", co); me.loops.foreach_get("vertex_index", vi)
            me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("material_index", mi); me.polygons.foreach_get("use_smooth", sm)
            M = np.array(o.matrix_world)
            verts.append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
            idx = []
            for m in o.data.materials:
                if m not in slots:
                    slots.append(m)
                idx.append(slots.index(m))
            loops.append(vi + nv); starts.append(st + nl); mats.append(np.array(idx or [0])[np.minimum(mi, max(0, len(idx) - 1))]); smooth_.append(sm)
            nv, nl = nv + n, nl + l
        ev.to_mesh_clear()
    if not verts:
        return
    me = bpy.data.meshes.new("set")
    me.vertices.add(nv); me.loops.add(nl); me.polygons.add(sum(map(len, starts)))
    me.vertices.foreach_set("co", np.concatenate(verts).astype("f").ravel())
    me.loops.foreach_set("vertex_index", np.concatenate(loops).astype("i"))
    me.polygons.foreach_set("loop_start", np.concatenate(starts).astype("i"))
    for m in slots:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.concatenate(mats).astype("i"))
    me.polygons.foreach_set("use_smooth", np.concatenate(smooth_))
    me.update(calc_edges=True)
    for o in old:
        bpy.data.objects.remove(o)
    for o in [o for o in bpy.context.scene.objects if o.type == "EMPTY"]:
        bpy.data.objects.remove(o)
    link(bpy.data.objects.new("set", me))


# ================================================================== the scene
def smooth(q):
    q = max(0.0, min(1.0, q))
    return q * q * (3 - 2 * q)


def all_children(o):
    out = [o]
    for c in o.children:
        out += all_children(c)
    return [x for x in out if x.type != "EMPTY"]


class Actor:
    U = 300.0  # stage units per metre

    def __init__(self, pl, info, seed):
        self.pl, self.id = pl, pl["id"]
        self.m = build_cast(self.id, info)
        self.h = float(pl.get("height", 420)) / self.U
        native = getattr(self.m, "top", 3.0)
        self.k = self.h / native
        self.m.root.scale = (self.k,) * 3
        self.seed = seed
        self.person = isinstance(self.m, Person)
        self.half = getattr(self.m, "width", .6) * self.k
        self.depth = (930 - float(pl.get("y", 930))) / self.U * .9
        self.prev = None
        # moves: where the character is, and what it is doing, at every moment
        self.moves = pl["_moves"]

    def state(self, t):
        x, act, spd, dirn, t_in = self.moves[0]["x"] / self.U, "idle", 0.0, 0, t
        for mv in self.moves:
            if t < mv["t0"]:
                break
            act, t_in = mv["do"], t - mv["t0"]
            x, spd, dirn = mv["x"], 0.0, 0
            if mv.get("to") is not None and mv["t1"] > mv["t0"]:
                q = (t - mv["t0"]) / (mv["t1"] - mv["t0"])
                if q < 1:
                    x = mv["x"] + (mv["to"] - mv["x"]) * q
                    spd = abs(mv["to"] - mv["x"]) / (mv["t1"] - mv["t0"]) / self.U
                    dirn = 1 if mv["to"] > mv["x"] else -1
                else:
                    x, act = mv["to"], mv.get("after", "idle")
                    t_in = t - mv["t1"]
        return (x - 960) / self.U, act, spd, dirn, t_in


def cur(events, t):
    c = events[0]
    for e in events:
        if e[0] <= t:
            c = e
    prev = c
    for e in events:
        if e[0] < c[0]:
            prev = e
    return c[1], (t - c[0] if c[0] > 0 else 9.0), prev[1]


def main(job):
    t_start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    W, H, fps = job["w"], job["h"], job["fps"]
    vertical = H > W
    scene = job["scene"]
    build_set(scene.get("background", ""), scene.get("time_of_day", "day"), job["set_seed"])
    freeze_set()
    actors = [Actor(pl, job["cast"].get(pl["id"], {}), i + 1) for i, pl in enumerate(scene.get("characters", []))]
    U = Actor.U
    xs = [960.0]
    spans, tops = [], []
    for a in actors:
        for mv in a.moves[-1:]:
            x = ((mv.get("to") if mv.get("to") is not None else mv["x"]) - 960) / U
            spans += [x - a.half, x + a.half]
            tops.append(a.h * 1.06)
        for mv in a.moves[:-1]:
            if mv.get("to") is not None and 640 <= mv["to"] <= 1280:
                spans.append((mv["to"] - 960) / U)
    for p in scene.get("props", []):
        g = empty(None, ((p["x"] - 960) / U, (930 - p.get("y", 930)) / U * .9 + p.get("back", .22), p.get("z", 0)))
        k = p.get("size", 200) / U
        g.scale = (k,) * 3
        g.rotation_euler = (0, 0, p.get("turn", 0) * D)
        if prop(p["id"], g, p.get("color")):
            spans += [(p["x"] - 960) / U - .5 * k, (p["x"] - 960) / U + .5 * k]
            tops.append(k * 1.05 + p.get("z", 0))
    if job.get("svg"):
        g = empty(None, (0, .12, 0))
        svg_prop(job["svg"]["shapes"], g)
        spans += job["svg"]["x"]
        tops.append(job["svg"]["top"])
    lo, hi = (min(spans), max(spans)) if spans else (-.6, .6)
    cx, width, top = (lo + hi) / 2, hi - lo, max(tops or [1.4])
    # ---- camera: feet on a fixed line above the captions, everybody inside the picture
    asp = W / H
    feet, head = (.735, .335 if job.get("card") else .27) if vertical else (.82, .16)
    vis = max(top / (feet - head), (width / (.90 if vertical else .86)) / asp, 1.9 if vertical else 1.5)
    fov = 34 * D if vertical else 30 * D  # vertical angle of view
    dist = vis / 2 / math.tan(fov / 2)
    cam = bpy.data.cameras.new("c")
    cam.sensor_fit = "VERTICAL"
    cam.angle = fov
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = 1.6 if vertical else 2.4
    co = link(bpy.data.objects.new("c", cam))
    sc.camera = co
    cz = (feet - .5) * vis
    cam.clip_end = 200
    co.location = (cx, -dist, cz)  # level camera; camera moves are added afterwards (render3d.py)
    co.rotation_euler = (PI / 2, 0, 0)
    cam.dof.focus_distance = dist
    sun = next(o for o in sc.objects if o.type == "LIGHT" and o.data.type == "SUN") if any(
        o.type == "LIGHT" and o.data.type == "SUN" for o in sc.objects) else None
    sd = sun.matrix_basis.to_3x3() @ Vector((0, 0, -1)) if sun else Vector((0, 0, -1))
    # ---- render settings
    r = sc.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 94
    r.use_persistent_data = True
    cy = sc.cycles
    cy.device = "CPU"
    cy.samples = job.get("samples", 10)
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = .08
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 3, 2, 2, 2, 6
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.sample_clamp_indirect = 4
    cy.seed = 7
    cy.use_light_tree = False
    cy.debug_bvh_type = "DYNAMIC_BVH"  # only what moved is prepared again
    cy.debug_use_spatial_splits = False
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    sc.view_settings.exposure = (.55 if scene.get("time_of_day") in ("indoor", "sunset") else .78) if scene.get("time_of_day") != "night" else .85
    n = int(round(job["dur"] * fps))
    # ---- the empty set is painted once, carefully; after that only the part with the characters is drawn
    for a in actors:
        a.hide = [o for o in all_children(a.m.root)] + (all_children(a.m.stick) if hasattr(a.m, "stick") else [])
        for o in a.hide:
            o.hide_render = True
    cy.samples = job.get("samples", 8) * 8
    r.filepath = f"{job['out']}/plate.png"
    r.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    cy.samples = job.get("samples", 8)
    for a in actors:
        for o in a.hide:
            o.hide_render = False
    print(f"3D set painted in {time.time() - t_start:.1f}s", flush=True)
    r.use_border = r.use_crop_to_border = True
    places = {}

    def screen(x, y, z):
        d_ = dist + y
        return .5 + (x - cx) / (2 * d_ * math.tan(fov / 2) * asp), .5 - (z - cz) / (2 * d_ * math.tan(fov / 2))
    rng = random.Random(job["seed"])
    blinks = {a.id: [rng.uniform(.6, 2)] for a in actors}
    for a in actors:
        while blinks[a.id][-1] < job["dur"]:
            blinks[a.id].append(blinks[a.id][-1] + rng.uniform(2, 4.6))
    frames = job.get("frames") or range(n)
    talk_s = {a.id: 0.0 for a in actors}
    yaw_s, body_s = {}, {}
    done = 0
    first = True
    for i in (range(max(frames) + 1) if job.get("frames") else frames):
        t = i / fps
        p = smooth(t / max(.01, job["dur"]))
        speaker = next((c for c, arr in job["talk"].items() if min(i, len(arr) - 1) >= 0 and arr[min(i, len(arr) - 1)] > .5), None)
        pos = {a.id: a.state(t) for a in actors}
        for a in actors:
            x, act, spd, dirn, t_in = pos[a.id]
            name, since, before = cur(a.pl["_faces"], t)
            f = mixf(FACE.get(before, FACE["neutral"]), FACE.get(name, FACE["neutral"]), smooth(since / .22))
            env = job["mouth"].get(a.id)
            goal = env[min(i, len(env) - 1)] if env else 0.0
            talk_s[a.id] += (goal - talk_s[a.id]) * min(1, 14 / fps * 1.6)
            tl = job["talk"].get(a.id)
            gest = tl[min(i, len(tl) - 1)] if tl else 0.0
            blink = 0.0
            for b in blinks[a.id]:
                if abs(t - b) < .11:
                    blink = 1 - abs(t - b) / .11 * .6
            if act == "sleep":
                blink = 1.0
            # face the friend, the listener or the way you are going
            others = [pos[o.id][0] - x for o in actors if o is not a]
            side = a.pl.get("facing", "right")
            want = (.42 if side == "right" else -.42)
            if speaker and speaker != a.id and speaker in pos:
                want = .62 if pos[speaker][0] > x else -.62
            elif speaker == a.id and others:
                want = .34 if min(others, key=abs) > 0 else -.34
            elif not speaker and not others:
                want *= .5
            if not a.person:
                want *= 1.5 if isinstance(a.m, Animal) else 1.0
            if dirn:
                want = dirn * 1.22
            yaw_s.setdefault(a.id, want)
            yaw_s[a.id] += (want - yaw_s[a.id]) * min(1, 7 / fps)
            yaw = yaw_s[a.id]
            appear = 1.0
            if a.pl.get("enter") == "pop":
                q = (t - float(a.pl.get("start", .4))) / .45
                appear = 0.001 if q <= 0 else 1 + 2.7 * (min(1, q) - 1) ** 3 + 1.7 * (min(1, q) - 1) ** 2
            a.m.root.location = (x, a.depth, 0)
            a.m.root.scale = (a.k * max(.001, appear),) * 3
            if a.person:
                P = acting(act, name, t, gest, a.seed, spd, a.k, since, a.m.who)
                if act not in ("walk", "run", "spin"):  # blend between poses, never snap
                    old = body_s.get(a.id)
                    if old:
                        q = min(1, 9 / fps)
                        P["arms"] = [tuple(o + (n_ - o) * q for o, n_ in zip(oa, na)) for oa, na in zip(old["arms"], P["arms"])]
                        P["legs"] = [tuple(o + (n_ - o) * min(1, q * 2) for o, n_ in zip(oa, na)) for oa, na in zip(old["legs"], P["legs"])]
                        P["head"] = [o + (n_ - o) * q for o, n_ in zip(old["head"], P["head"])]
                        P["lean"] = old.get("lean", 0) + (P.get("lean", 0) - old.get("lean", 0)) * q
                body_s[a.id] = P
                Q = dict(P, yaw=yaw + P.get("yaw_add", 0), head=[P["head"][0], P["head"][1], P["head"][2] - yaw * (.42 if not dirn else .35)])
                a.m.pose(Q)
                if hasattr(a.m, "stick"):
                    bpy.context.view_layer.update()
                    w = a.m.arms[0][3].matrix_world @ Vector((0, -.04, -.06))
                    a.m.stick.location, a.m.stick.rotation_euler = w, (0, 0, Q["yaw"])
                    a.m.stick.scale = (a.m.root.scale[0],) * 2 + (max(.05, w.z) / .98,)
            else:
                a.m.root.rotation_euler = (0, 0, yaw)
                a.m.animate(act, name, t, gest if a.m.__class__ is not Animal else talk_s[a.id], a.seed, spd, a.k, since)
                if isinstance(a.m, Animal):  # show the face to the camera
                    hr = a.m.headc.rotation_euler
                    a.m.headc.rotation_euler = (hr[0], hr[1], hr[2] - yaw * .62)
            gx = f["gaze"]
            if name not in ("curious", "cheeky", "sorry", "sad") and speaker and speaker != a.id and speaker in pos:
                f["gaze"] = (.30 if pos[speaker][0] > x else -.30, gx[1])
            a.m.face.pose(f, talk_s[a.id], blink, t, name)
        if job.get("frames") and i not in frames:
            continue
        busy = any(v[1] in ("walk", "run", "spin", "jump", "hop", "dance", "cheer", "wave", "clap", "wobble") and (v[1] not in ("walk", "run") or v[3]) for v in pos.values())
        busy = busy or any(a.pl.get("enter") == "pop" and 0 <= t - float(a.pl.get("start", .4)) < .5 for a in actors)
        if fps >= 20 and i % 2 and not busy and not job.get("frames"):
            continue
        pts = []
        for a in actors:
            x = pos[a.id][0]
            w_, h_ = max(a.half * 1.7, a.h * .52), a.h * 1.42
            for dx in (-w_, w_):
                pts += [screen(x + dx, a.depth, 0), screen(x + dx, a.depth, h_), screen(x + dx, a.depth - .42 * a.h, -.02)]
                if sd.z < -.1:
                    q = a.h / -sd.z
                    pts.append(screen(x + dx * .6 + sd.x * q, a.depth + sd.y * q, 0))
        x0, x1 = max(0, min(p[0] for p in pts)), min(1, max(p[0] for p in pts))
        y0, y1 = max(0, min(p[1] for p in pts)), min(1, max(p[1] for p in pts))
        if x1 - x0 < .02 or y1 - y0 < .02:  # nobody in the picture yet
            places[f"{i:05d}"] = None
            continue
        px0, px1, py0, py1 = int(x0 * W), math.ceil(x1 * W), int(y0 * H), math.ceil(y1 * H)
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = px0 / W, px1 / W, 1 - py1 / H, 1 - py0 / H
        places[f"{i:05d}"] = (px0, py0)
        r.image_settings.file_format = "JPEG"
        r.image_settings.quality = 95
        r.filepath = f"{job['out']}/{i:05d}.jpg"
        bpy.ops.render.render(write_still=True)
        done += 1
        if first:
            print(f"3D set ready + first frame in {time.time() - t_start:.1f}s", flush=True)
            first, t1 = False, time.time()
    json.dump(dict(places=places, anchor=list(screen(cx, 0, 0))), open(f"{job['out']}/places.json", "w"))
    if done > 1:
        print(f"3D: {done} frames, {(time.time() - t1) / (done - 1):.2f}s each", flush=True)


def prop_pictures(sc, job):
    r = sc.render
    r.engine, r.resolution_x, r.resolution_y, r.film_transparent = "CYCLES", 700, 700, True
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    cy = sc.cycles
    cy.samples, cy.use_denoising, cy.use_light_tree = 32, True, False
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "AgX", "AgX - Punchy", .75
    cam = bpy.data.cameras.new("c")
    cam.type = "ORTHO"
    co = link(bpy.data.objects.new("c", cam))
    sc.camera = co
    for pid, out in job["props"].items():
        old = set(sc.objects)
        g = empty(None)
        g.rotation_euler = (0, 0, .35 if pid not in ("kite", "bat", "bicycle") else 0)
        if prop(pid, g):
            bpy.context.view_layer.update()
            pts = [o.matrix_world @ Vector(c) for o in sc.objects if o not in old and o.type == "MESH" for c in o.bound_box]
            lo, hi = [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]
            c = Vector([(a + b) / 2 for a, b in zip(lo, hi)])
            cam.ortho_scale = max(hi[0] - lo[0], hi[2] - lo[2] + .3) * 1.12
            co.location = c + Vector((0, -8, 2.2))
            co.rotation_euler = (c - co.location).to_track_quat("-Z", "Y").to_euler()
            r.filepath = out
            bpy.ops.render.render(write_still=True)
        for o in [o for o in sc.objects if o not in old]:
            bpy.data.objects.remove(o)


def portraits(job):
    """Cut-out pictures of one character (transparent background): job["shots"] = [{face, do, talk, yaw, out}]."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sky("#BFE0FF", "#FFF3E0", 1.0)
    light("SUN", 2.6, "#FFF3DC", (.75, .1, .5), size=.25)
    light("AREA", 170, "#FFF6EA", (1.25, 0, -.45), (-2.2, -4.5, 3.0), 2.5)
    light("AREA", 210, "#FFD9A0", (-1.15, 0, .6), (1.8, 2.6, 3.2), 1.6)
    light("AREA", 150, "#A8D0FF", (-1.15, 0, -.6), (-1.8, 2.6, 2.6), 1.6)
    if job.get("props"):  # objects for the thumbnails
        return prop_pictures(sc, job)
    info = job.get("info", {})
    m = build_cast(job["id"], info)
    top = getattr(m, "top", 3.0)
    W, H = 900, int(900 * 1.5)
    r = sc.render
    r.engine, r.resolution_x, r.resolution_y, r.film_transparent = "CYCLES", W, H, True
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    cy = sc.cycles
    cy.samples, cy.use_denoising, cy.denoiser, cy.use_light_tree = 48, True, "OPENIMAGEDENOISE", False
    cy.max_bounces = 4
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "AgX", "AgX - Punchy", .75
    cam = bpy.data.cameras.new("c")
    cam.sensor_fit, cam.angle = "VERTICAL", 22 * D
    co = link(bpy.data.objects.new("c", cam))
    sc.camera = co
    span = top * 1.36
    co.location = (0, -span / 2 / math.tan(11 * D), top * .56)
    co.rotation_euler = (PI / 2, 0, 0)
    for sh in job["shots"]:
        f, yaw, t = dict(FACE[sh["face"]]), sh.get("yaw", .25), 1.0
        if isinstance(m, Person):
            P = acting(sh.get("do", "idle"), sh["face"], t, 0, 1, who=m.who)
            m.pose(dict(P, yaw=yaw, head=[P["head"][0], P["head"][1], P["head"][2] - yaw * .5]))
            if hasattr(m, "stick"):
                bpy.context.view_layer.update()
                w = m.arms[0][3].matrix_world @ Vector((0, -.04, -.06))
                m.stick.location, m.stick.scale = w, (1, 1, max(.05, w.z) / .98)
        else:
            m.root.rotation_euler = (0, 0, yaw * (2.2 if isinstance(m, Animal) else 1))
            m.animate("idle", sh["face"], t, sh.get("talk", 0), 1, 0, 1, 9)
            if isinstance(m, Animal):
                hr = m.headc.rotation_euler
                m.headc.rotation_euler = (hr[0], hr[1], hr[2] - yaw * 1.7)
        f["gaze"] = (sh.get("look", 0), f["gaze"][1])
        if sh["face"] == "laugh" or sh["face"] == "happy":
            f["lid"] = min(f["lid"], .05)
        m.face.pose(f, sh.get("talk", 0), 0, .55, sh["face"])
        r.filepath = sh["out"]
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    _job = json.load(open(sys.argv[-1]))
    (portraits if "shots" in _job or "props" in _job else main)(_job)
