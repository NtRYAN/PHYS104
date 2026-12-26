"""
PHYS 104 Studio-Grade Photorealistic Blender 4.2 Hardware Builder (Chapters 22–32).
Inspired by the industrial-design craft of rlc_blender_scene.py:
  - Floating-point Studio Softbox HDR world + 3-point soft disk lights + transparent film
  - True beveled ABS breadboards with 300+ recessed square contact sockets
  - Flared ceramic 4-band resistors, 5mm refracting glass LEDs, cross-vented electrolytic
    capacitors, enameled copper windings, 9V Duracell-style battery, ergonomic DMM probes,
    machined anodized optical benches, knurled brass binding posts, Helmholtz coil stands,
    vernier parallel-plate capacitors, porcelain knife switches, and machined brass compasses.
  - Exports BOTH:
      1) Interactive PBR .glb models (with named rig objects for Three.js GLTFLoader)
      2) Transparent-background Cycles studio hero PNGs + editable .blend source files.
"""
import argparse
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector, Matrix


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--chapter", type=int, default=27)
    p.add_argument("--frame", type=int, default=30)
    p.add_argument("--samples", type=int, default=36)
    p.add_argument("--res-x", type=int, default=1200)
    p.add_argument("--res-y", type=int, default=675)
    p.add_argument("--out", type=str, default="")
    p.add_argument("--export-glb", type=str, default="")
    p.add_argument("--save-blend", type=str, default="")
    p.add_argument("--data-dir", type=str, default="")
    return p.parse_args(argv)


# ---------------------------------------------------------------------------
# Studio Engine & Softbox HDR Environment (matching rlc_blender_scene.py)
# ---------------------------------------------------------------------------
def reset_scene(res_x=1200, res_y=675, samples=36):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    if hasattr(sc.render, "use_persistent_data"):
        sc.render.use_persistent_data = True

    # GPU probe with safe CPU fallback
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        found_gpu = False
        for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            prefs.compute_device_type = backend
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == backend]
            if devs:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                sc.cycles.device = "GPU"
                found_gpu = True
                break
        if not found_gpu:
            prefs.compute_device_type = "NONE"
            sc.cycles.device = "CPU"
    except Exception:
        sc.cycles.device = "CPU"

    # Floating-point dual-softbox Studio HDR environment (exact photographic look)
    world = bpy.data.worlds.new("PHYS104SoftboxHDR")
    sc.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    bg = nodes.get("Background")
    img = bpy.data.images.new("StudioSoftboxHDR", 192, 96, float_buffer=True)
    pixels = []
    for j in range(96):
        for i in range(192):
            q = (
                0.20
                + 4.2 * math.exp(-((i - 42) / 18.0) ** 4 - ((j - 66) / 13.0) ** 4)
                + 2.4 * math.exp(-((i - 138) / 26.0) ** 4 - ((j - 56) / 10.0) ** 4)
            )
            pixels.extend((q * 0.89, q * 0.94, q * 1.0, 1.0))
    img.pixels[:] = pixels
    img.pack()
    env = nodes.new("ShaderNodeTexEnvironment")
    env.image = img
    world.node_tree.links.new(env.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.95

    vt_items = [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items]
    sc.view_settings.view_transform = "AgX" if "AgX" in vt_items else "Filmic"
    sc.view_settings.exposure = -0.25
    return sc


def make_mat(name, col, metallic=0.0, roughness=0.35, transmission=0.0, ior=1.49,
             emission=None, emission_strength=0.0, alpha=1.0, bump_scale=0.0, bump_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*col[:3], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = transmission
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Alpha"].default_value = alpha
    if emission is not None and emission_strength > 0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission[:3], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    if bump_scale > 0 and bump_strength > 0:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.004
        nt.links.new(noise.outputs[0], bump.inputs["Height"])
        nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return m


def make_palette():
    return {
        "abs_white": make_mat("ABS_White", (0.80, 0.81, 0.83), 0.0, 0.46, bump_scale=380, bump_strength=0.08),
        "anodized": make_mat("Anodized_Dark", (0.045, 0.048, 0.068), 0.55, 0.34),
        "slate": make_mat("Lab_Slate", (0.075, 0.078, 0.098), 0.15, 0.42),
        "porcelain": make_mat("Porcelain", (0.88, 0.87, 0.84), 0.0, 0.16),
        "bakelite": make_mat("Bakelite_Red", (0.42, 0.032, 0.025), 0.0, 0.22),
        "graphite": make_mat("Graphite", (0.015, 0.018, 0.028), 0.05, 0.38),
        "rubber": make_mat("Rubber_Black", (0.022, 0.024, 0.030), 0.0, 0.65),
        "nickel": make_mat("Nickel", (0.72, 0.75, 0.79), 0.94, 0.18),
        "aluminum": make_mat("Brushed_Alu", (0.68, 0.71, 0.76), 0.88, 0.26),
        "brass": make_mat("Machined_Brass", (0.82, 0.60, 0.20), 0.92, 0.22),
        "copper": make_mat("Enamel_Copper", (0.78, 0.25, 0.06), 0.88, 0.22),
        "gold": make_mat("Gold_Band", (0.85, 0.54, 0.10), 0.82, 0.24),
        "ceramic": make_mat("Resistor_Tan", (0.79, 0.56, 0.31), 0.0, 0.34),
        "red": make_mat("Enamel_Red", (0.72, 0.022, 0.026), 0.02, 0.26),
        "blue": make_mat("Cap_Cobalt", (0.032, 0.11, 0.42), 0.05, 0.24),
        "orange": make_mat("Band_Orange", (0.95, 0.24, 0.015), 0.0, 0.32),
        "brown": make_mat("Band_Brown", (0.20, 0.055, 0.018), 0.0, 0.35),
        "yellow": make_mat("Band_Yellow", (0.94, 0.74, 0.02), 0.0, 0.30),
        "violet": make_mat("Band_Violet", (0.34, 0.06, 0.66), 0.0, 0.30),
        "white_gloss": make_mat("White_Stripe", (0.92, 0.93, 0.95), 0.0, 0.25),
        "glass_clear": make_mat("Borosilicate_Glass", (0.84, 0.90, 1.0), 0.0, 0.06, transmission=0.88, ior=1.47, alpha=0.38),
        "glass_dielectric": make_mat("Dielectric_Crystal", (0.60, 0.52, 0.98), 0.0, 0.09, transmission=0.78, ior=1.52, alpha=0.52),
        "glass_copper": make_mat("Cutaway_Copper", (0.82, 0.32, 0.10), 0.72, 0.22, transmission=0.55, ior=1.45, alpha=0.45),
        "charge_pos": make_mat("Charge_Pos", (0.76, 0.018, 0.038), 0.14, 0.11, emission=(0.95, 0.04, 0.08), emission_strength=0.45),
        "charge_neg": make_mat("Charge_Neg", (0.018, 0.20, 0.88), 0.14, 0.11, emission=(0.05, 0.28, 1.0), emission_strength=0.45),
        "led_red": make_mat("LED_Red", (0.92, 0.06, 0.015), 0.0, 0.12, transmission=0.84, ior=1.49, emission=(1.0, 0.08, 0.02), emission_strength=2.6),
        "led_amber": make_mat("LED_Amber", (0.95, 0.78, 0.02), 0.0, 0.12, transmission=0.82, ior=1.49, emission=(1.0, 0.84, 0.04), emission_strength=2.4),
        "led_violet": make_mat("LED_Violet", (0.48, 0.34, 1.0), 0.0, 0.12, transmission=0.82, ior=1.49, emission=(0.56, 0.42, 1.0), emission_strength=2.2),
        "glow_acid": make_mat("Glow_Acid", (0.88, 1.0, 0.02), 0.0, 0.18, emission=(0.90, 1.0, 0.02), emission_strength=2.0),
        "glow_violet": make_mat("Glow_Violet", (0.46, 0.28, 1.0), 0.0, 0.20, emission=(0.50, 0.32, 1.0), emission_strength=1.5),
        "glow_arc": make_mat("Glow_Arc", (0.35, 0.92, 1.0), 0.0, 0.05, emission=(0.45, 0.96, 1.0), emission_strength=8.5),
    }


def setup_studio_lights():
    specs = [
        ("KeySoftbox", (-0.85, -1.05, 1.55), 110.0, 0.95, (1.0, 0.99, 0.98)),
        ("FillCool", (1.10, -0.35, 0.95), 48.0, 0.85, (0.78, 0.84, 1.0)),
        ("RimWarm", (0.20, 1.25, 0.95), 90.0, 0.80, (1.0, 0.88, 0.78)),
    ]
    for name, loc, energy, size, col in specs:
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "DISK"
        ld.size = size
        ld.energy = energy
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def setup_camera(loc=(0.28, -1.35, 0.88), target=(0.0, 0.0, 0.06), lens=50.0, fstop=2.8):
    cd = bpy.data.cameras.new("MacroCam")
    cd.lens = lens
    cd.dof.use_dof = True
    cd.dof.focus_distance = (Vector(loc) - Vector(target)).length
    cd.dof.aperture_fstop = fstop
    co = bpy.data.objects.new("MacroCam", cd)
    bpy.context.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co
    return co


# ---------------------------------------------------------------------------
# Precision Sculpted Geometry Helpers
# ---------------------------------------------------------------------------
def finish(ob, mat, bevel=0.0, parent=None, name=None):
    if name:
        ob.name = name
    if ob.data and hasattr(ob.data, "materials"):
        ob.data.materials.append(mat)
    if bevel > 0 and ob.type == "MESH":
        bm = ob.modifiers.new("Bevel", "BEVEL")
        bm.width = bevel
        bm.segments = 3
        bm.limit_method = "ANGLE"
    if ob.type == "MESH":
        for p in ob.data.polygons:
            p.use_smooth = True
    if parent is not None:
        ob.parent = parent
    return ob


def make_empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.location = loc
    if parent is not None:
        e.parent = parent
    return e


def add_box(loc, dims, mat, bevel=0.006, parent=None, name=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = rot
    return finish(o, mat, bevel, parent, name)


def add_rod(start, end, r, mat, bevel=0.002, verts=32, parent=None, name=None):
    v1, v2 = Vector(start), Vector(end)
    dv = v2 - v1
    if dv.length < 1e-6:
        return None
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=dv.length, location=(v1 + v2) * 0.5)
    o = bpy.context.active_object
    o.rotation_euler = dv.to_track_quat("Z", "Y").to_euler()
    return finish(o, mat, bevel, parent, name)


def add_sphere(loc, r, mat, segs=32, parent=None, name=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, radius=r, location=loc)
    o = bpy.context.active_object
    return finish(o, mat, 0.0, parent, name)


def add_hollow_cylinder(center, r_inner, r_outer, length, mat, axis="X", segs=48, bevel=0.002, parent=None, name="HollowTube"):
    """True manifold hollow cylindrical tube / annular flange ring with an open central bore."""
    verts, faces = [], []
    half = length * 0.5
    cx, cy, cz = center
    for i in range(segs):
        ang = (i / segs) * math.tau
        ca, sa = math.cos(ang), math.sin(ang)
        for rad in (r_inner, r_outer):
            for axial in (-half, half):
                if axis == "X":
                    verts.append((cx + axial, cy + rad * ca, cz + rad * sa))
                elif axis == "Y":
                    verts.append((cx + rad * ca, cy + axial, cz + rad * sa))
                else:
                    verts.append((cx + rad * ca, cy + rad * sa, cz + axial))
    for i in range(segs):
        ni = (i + 1) % segs
        a = i * 4
        b = ni * 4
        # a+0=(in,-), a+1=(in,+), a+2=(out,-), a+3=(out,+)
        faces.append((a + 2, b + 2, b + 3, a + 3))  # outer wall
        faces.append((a + 0, a + 1, b + 1, b + 0))  # inner bore wall
        faces.append((a + 0, b + 0, b + 2, a + 2))  # -axial end cap (annulus)
        faces.append((a + 1, a + 3, b + 3, b + 1))  # +axial end cap (annulus)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    return finish(ob, mat, bevel, parent, name)


def add_wire(points, r, mat, kind="BEZIER", res=3, parent=None, name=None):
    c = bpy.data.curves.new(name or "Wire", "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = r
    c.bevel_resolution = res
    sp = c.splines.new(kind)
    pts = sp.bezier_points if kind == "BEZIER" else sp.points
    pts.add(len(points) - 1)
    for p, v in zip(pts, points):
        if kind == "BEZIER":
            p.co = v
            p.handle_left_type = p.handle_right_type = "AUTO"
        else:
            p.co = (*v, 1.0)
    o = bpy.data.objects.new(name or "Wire", c)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    if parent is not None:
        o.parent = parent
    return o


def add_arrow(origin, direction, length, mat, shaft_r=0.006, parent=None, name="Arrow"):
    v = Vector(direction).normalized()
    p1 = Vector(origin)
    pm = p1 + v * (length * 0.72)
    p2 = p1 + v * length
    add_rod(p1, pm, shaft_r, mat, 0.0, 12, parent, name + "_s")
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=shaft_r * 2.5, radius2=0.0, depth=length * 0.30, location=(pm + p2) * 0.5)
    cone = bpy.context.active_object
    cone.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    finish(cone, mat, 0.0, parent, name + "_h")


# ---------------------------------------------------------------------------
# Reusable Photorealistic Lab Hardware Components (1 unit = 1 meter, ~1.0m stage)
# ---------------------------------------------------------------------------
def build_optical_bench(P, w=1.06, d=0.58, h=0.042, z_top=0.0, parent=None):
    """Machined dark-anodized lab baseplate with beveled edges and 4 rubber feet."""
    zc = z_top - h * 0.5
    add_box((0, 0, zc), (w, d, h), P["anodized"], bevel=0.008, parent=parent, name="OpticalBenchBase")
    # Chamfered metallic trim rail along front & back
    add_box((0, -d * 0.5 + 0.006, z_top - 0.004), (w - 0.04, 0.008, 0.004), P["aluminum"], 0.001, parent, "BenchTrimF")
    add_box((0, d * 0.5 - 0.006, z_top - 0.004), (w - 0.04, 0.008, 0.004), P["aluminum"], 0.001, parent, "BenchTrimB")
    # 4 corner rubber isolation feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            fx, fy = sx * (w * 0.5 - 0.065), sy * (d * 0.5 - 0.065)
            add_rod((fx, fy, z_top - h - 0.016), (fx, fy, z_top - h), 0.026, P["rubber"], 0.003, 20, parent)
            add_rod((fx, fy, z_top - 0.001), (fx, fy, z_top + 0.004), 0.010, P["brass"], 0.001, 16, parent)


def build_binding_post(P, x, y, z, color_key="red", scale=1.0, parent=None, name="BindingPost"):
    """Knurled brass + insulated banana-jack binding post."""
    s = scale
    add_rod((x, y, z), (x, y, z + 0.010 * s), 0.020 * s, P["brass"], 0.002 * s, 20, parent, name + "_base")
    add_rod((x, y, z + 0.010 * s), (x, y, z + 0.046 * s), 0.017 * s, P[color_key], 0.003 * s, 20, parent, name + "_collar")
    add_rod((x, y, z + 0.046 * s), (x, y, z + 0.062 * s), 0.011 * s, P["brass"], 0.002 * s, 16, parent, name + "_nut")
    add_rod((x, y, z + 0.062 * s), (x, y, z + 0.065 * s), 0.006 * s, P["graphite"], 0.0, 12, parent, name + "_hole")


def build_breadboard(P, scale=0.095, z_top=0.0, parent=None):
    """Exact rlc_blender_scene.py 400-tie-point ABS breadboard with 300+ recessed sockets."""
    s = scale
    # Main body & bus strips
    add_box((0, 0, z_top - 0.34 * s), (11.9 * s, 5.4 * s, 0.53 * s), P["abs_white"], 0.10 * s, parent, "BreadboardBase")
    for sign in (-1, 1):
        add_box((0, sign * 0.93 * s, z_top - 0.12 * s), (11.85 * s, 1.58 * s, 0.24 * s), P["abs_white"], 0.045 * s, parent)
        add_box((0, sign * 2.20 * s, z_top - 0.12 * s), (11.85 * s, 0.84 * s, 0.24 * s), P["abs_white"], 0.050 * s, parent)
        for off, ck in ((0.33, "red"), (-0.33, "blue")):
            add_box((0, (sign * 2.20 + off) * s, z_top + 0.004 * s), (11.3 * s, 0.028 * s, 0.008 * s), P[ck], 0.0, parent)

    # Single merged mesh of recessed dark square pin sockets (ultra fast & photorealistic!)
    verts, faces = [], []
    for i in range(-17, 18):
        for y in (0.3, 0.6, 0.9, 1.2, 1.5, 2.05, 2.35):
            for sign in (-1, 1):
                if y > 2.0 and i % 6 == 3:
                    continue
                x = i * 0.3 * s
                yy = sign * y * s
                k = len(verts)
                for w, z in ((0.080 * s, z_top + 0.003 * s), (0.052 * s, z_top + 0.009 * s)):
                    for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        verts.append((x + dx * w, yy + dy * w, z))
                for j in range(4):
                    faces.append((k + j, k + (j + 1) % 4, k + 4 + (j + 1) % 4, k + 4 + j))
                faces.append((k + 4, k + 5, k + 6, k + 7))
    mesh = bpy.data.meshes.new("BreadboardSockets")
    mesh.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new("BreadboardSockets", mesh)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(P["graphite"])
    if parent is not None:
        ob.parent = parent
    return ob


def build_resistor(P, x1, x2, y, z_h, bands=("red", "red", "brown", "gold"), scale=0.095, z_top=0.0, parent=None, name="Resistor"):
    """Flared hourglass ceramic dog-bone resistor with 4 color bands and bent nickel leads."""
    s = scale
    x1s, x2s, ys, zs = x1 * s, x2 * s, y * s, z_top + z_h * s
    xm = 0.5 * (x1s + x2s)
    # Bent axial nickel leads plugged directly into breadboard sockets
    add_wire(
        [(x1s, ys, z_top), (x1s, ys, z_top + z_h * 0.74 * s), (x1s + 0.12 * s, ys, zs),
         (x2s - 0.12 * s, ys, zs), (x2s, ys, z_top + z_h * 0.74 * s), (x2s, ys, z_top)],
        0.034 * s, P["nickel"], "BEZIER", 3, parent, name + "_lead"
    )
    # Ceramic waist + flared end caps
    add_rod((xm - 0.88 * s, ys, zs), (xm + 0.88 * s, ys, zs), 0.245 * s, P["ceramic"], 0.08 * s, 28, parent, name + "_body")
    for dx in (-0.64, 0.64):
        add_rod((xm + (dx - 0.23) * s, ys, zs), (xm + (dx + 0.23) * s, ys, zs), 0.290 * s, P["ceramic"], 0.08 * s, 28, parent)
    # 4 color-code rings
    for bx, br, ck in zip((-0.58, -0.22, 0.08, 0.62), (0.294, 0.250, 0.250, 0.294), bands):
        add_rod((xm + (bx - 0.055) * s, ys, zs), (xm + (bx + 0.055) * s, ys, zs), br * s, P[ck], 0.003 * s, 28, parent)


def build_led(P, x, y, mat_key="led_amber", scale=0.095, z_top=0.0, parent=None, name="LED"):
    """Realistic 5mm refracting glass domed LED with flange collar, internal anvil, and twin legs."""
    s = scale
    grp = make_empty(name, (x * s, y * s, z_top), parent)
    # Twin vertical metal legs plugging into sockets
    for dx in (-0.28 * s, 0.28 * s):
        add_rod((dx, 0, 0), (dx, 0, 0.92 * s), 0.033 * s, P["nickel"], 0.0, 12, grp)
    # Internal metal anvil & emitter cup visible through transparent glass dome
    add_box((-0.07 * s, 0, 0.90 * s), (0.14 * s, 0.05 * s, 0.20 * s), P["nickel"], 0.005 * s, grp)
    # Glass cylinder, flared base skirt, and smooth dome
    mat = P[mat_key]
    add_rod((0, 0, 0.58 * s), (0, 0, 1.12 * s), 0.345 * s, mat, 0.0, 28, grp, name + "_lens")
    add_rod((0, 0, 0.56 * s), (0, 0, 0.69 * s), 0.398 * s, mat, 0.015 * s, 28, grp, name + "_flange")
    add_sphere((0, 0, 1.12 * s), 0.345 * s, mat, 28, grp, name + "_dome")
    return grp


def build_electrolytic_cap(P, x, y, scale=0.095, z_top=0.0, parent=None, name="ElectrolyticCap"):
    """Blue cylindrical electrolytic capacitor with scored silver top vent & white polarity stripe."""
    s = scale
    xs, ys = x * s, y * s
    for dx in (-0.30 * s, 0.30 * s):
        add_rod((xs + dx, ys, z_top), (xs + dx, ys, z_top + 0.45 * s), 0.034 * s, P["nickel"], 0.0, 12, parent)
    add_rod((xs, ys, z_top + 0.22 * s), (xs, ys, z_top + 1.92 * s), 0.58 * s, P["blue"], 0.06 * s, 32, parent, name + "_can")
    add_rod((xs, ys, z_top + 1.92 * s), (xs, ys, z_top + 1.96 * s), 0.51 * s, P["nickel"], 0.0, 32, parent, name + "_vent")
    # Cross-scored safety vent groove on top
    for ang in (-0.75, 0.75):
        v = Vector((math.cos(ang), math.sin(ang), 0)) * (0.40 * s)
        c = Vector((xs, ys, z_top + 1.965 * s))
        add_rod(c - v, c + v, 0.009 * s, P["graphite"], 0.0, 8, parent)
    # White polarity stripe along front-right face
    add_box((xs + 0.42 * s, ys - 0.40 * s, z_top + 1.07 * s), (0.17 * s, 0.025 * s, 1.52 * s), P["white_gloss"], 0.0, parent, rot=(0, 0, 0.78))


def build_diode(P, x1, x2, y, z_h=0.42, scale=0.095, z_top=0.0, parent=None, name="Diode"):
    """1N4007 matte black axial diode with silver cathode ring & bent leads."""
    s = scale
    x1s, x2s, ys, zs = x1 * s, x2 * s, y * s, z_top + z_h * s
    xm = 0.5 * (x1s + x2s)
    add_wire(
        [(x1s, ys, z_top), (x1s, ys, z_top + z_h * 0.74 * s), (x1s + 0.12 * s, ys, zs),
         (x2s - 0.12 * s, ys, zs), (x2s, ys, z_top + z_h * 0.74 * s), (x2s, ys, z_top)],
        0.034 * s, P["nickel"], "BEZIER", 3, parent
    )
    add_rod((xm - 0.58 * s, ys, zs), (xm + 0.58 * s, ys, zs), 0.18 * s, P["graphite"], 0.03 * s, 24, parent, name)
    add_rod((xm + 0.28 * s, ys, zs), (xm + 0.42 * s, ys, zs), 0.184 * s, P["nickel"], 0.0, 24, parent)


def build_ferrite_coil(P, x1, x2, y, z_h=0.64, turns=18, scale=0.095, z_top=0.0, parent=None, name="InductorCoil"):
    """Tightly wound enamel copper inductor on dark ferrite core with bent copper leads."""
    s = scale
    x1s, x2s, ys, zs = x1 * s, x2 * s, y * s, z_top + z_h * s
    x_core1, x_core2 = x1s + 0.36 * s, x2s - 0.36 * s
    add_rod((x_core1, ys, zs), (x_core2, ys, zs), 0.30 * s, P["graphite"], 0.02 * s, 24, parent, name + "_core")
    xw1, xw2 = x_core1 + 0.10 * s, x_core2 - 0.10 * s
    r_coil = 0.40 * s
    pts = []
    segs = turns * 18
    for i in range(segs + 1):
        u = i / segs
        ang = u * turns * math.tau
        pts.append((xw1 + (xw2 - xw1) * u, ys + r_coil * math.cos(ang), zs + r_coil * math.sin(ang)))
    add_wire(pts, 0.050 * s, P["copper"], "POLY", 3, parent, name + "_winding")
    add_wire([(x1s, ys, z_top), (x1s, ys, zs), (xw1, ys + r_coil, zs)], 0.048 * s, P["copper"], "BEZIER", 3, parent)
    add_wire([(xw2, ys + r_coil, zs), (x2s, ys, zs), (x2s, ys, z_top)], 0.048 * s, P["copper"], "BEZIER", 3, parent)


def build_probe(P, tip_pos, axis_vec, color_key="red", scale=0.095, parent=None, name="Probe"):
    """Sculpted ergonomic multimeter probe with needle tip, finger guard, handle, and curved cable."""
    s = scale
    grp = make_empty(name, tip_pos, parent)
    dv = Vector(axis_vec).normalized()
    mat_c = P[color_key]
    segments = [
        (0.00, 0.72, 0.040, P["nickel"]),
        (0.72, 1.30, 0.105, mat_c),
        (1.30, 1.44, 0.240, mat_c),
        (1.44, 3.35, 0.170, mat_c),
        (3.35, 3.68, 0.095, P["rubber"]),
    ]
    for l0, l1, rad, mat in segments:
        add_rod(dv * (l0 * s), dv * (l1 * s), rad * s, mat, 0.010 * s, 20, grp)
    tip = dv * (3.68 * s)
    side = -1.0 if color_key == "red" else 1.0
    add_wire(
        [tip, tip + dv * (0.65 * s), tip + dv * (1.25 * s) + Vector((side * 0.4 * s, 0.3 * s, -0.35 * s)),
         tip + dv * (2.2 * s) + Vector((side * 1.4 * s, 1.2 * s, -0.8 * s))],
        0.060 * s, mat_c, "BEZIER", 3, grp
    )
    return grp


def build_battery_9v(P, loc, z_top=0.0, parent=None, name="Battery9V"):
    """Duracell-style 9V battery with matte-black body, brushed copper shoulder, snap cap & leads."""
    bx, by = loc
    grp = make_empty(name, (bx, by, z_top), parent)
    # Matte black lower housing + brushed copper-gold upper shoulder
    add_box((0, 0, 0.105), (0.145, 0.235, 0.205), P["graphite"], 0.012, grp, "BatBody")
    add_box((0, 0, 0.230), (0.145, 0.235, 0.068), P["copper"], 0.010, grp, "BatCopperTop")
    # Snap-on black vinyl connector cap on top with red/black positive/negative terminals
    add_box((0, 0, 0.278), (0.120, 0.195, 0.032), P["rubber"], 0.006, grp, "BatSnapCap")
    add_rod((0, 0.048, 0.264), (0, 0.048, 0.298), 0.018, P["nickel"], 0.002, 16, grp)
    add_rod((0, -0.048, 0.264), (0, -0.048, 0.298), 0.022, P["brass"], 0.002, 16, grp)
    return grp


def build_helix_coil(P, center, radius, length, turns, wire_r, axis="X", mat_key="copper", parent=None, name="HelixCoil"):
    pts = []
    segs = max(140, turns * 18)
    cx, cy, cz = center
    for i in range(segs + 1):
        u = i / segs
        ang = u * turns * math.tau
        if axis == "X":
            pts.append((cx + (u - 0.5) * length, cy + radius * math.cos(ang), cz + radius * math.sin(ang)))
        else:
            pts.append((cx + radius * math.cos(ang), cy + radius * math.sin(ang), cz + (u - 0.5) * length))
    return add_wire(pts, wire_r, P[mat_key], "POLY", 3, parent, name)


# ---------------------------------------------------------------------------
# All 11 Chapter Photorealistic Hardware Builders
# ---------------------------------------------------------------------------
def build_chapter(ch, data, frame_idx, P, for_glb=False):
    frame = data["frames"][min(frame_idx, len(data["frames"]) - 1)]

    # ================================================================ CH 22: Electric Field
    if ch == 22:
        setup_camera(loc=(0.28, -1.68, 0.86), target=(0.0, 0.0, 0.18), lens=44.0, fstop=3.2)
        build_optical_bench(P, w=1.08, d=0.52, h=0.042, z_top=0.0)
        # Central precision graduated steel rail along X
        add_box((0, 0, 0.012), (0.94, 0.068, 0.024), P["aluminum"], 0.004, name="OpticalRail")
        add_box((0, 0, 0.025), (0.90, 0.020, 0.004), P["graphite"], 0.0, name="RailGroove")
        build_binding_post(P, -0.46, -0.17, 0.0, "red", 0.95)
        build_binding_post(P, 0.46, -0.17, 0.0, "blue", 0.95)

        q_pos = frame["charges"][0]["pos"]
        q_neg = frame["charges"][1]["pos"]
        half_x = abs(q_pos[0]) if not for_glb else 0.24

        for tag, x0, mat_k, post_k in (("ChargePos", -half_x, "charge_pos", "red"), ("ChargeNeg", half_x, "charge_neg", "blue")):
            grp = make_empty(tag, (x0, 0.0, 0.024))
            # Sliding anodized carriage + brass collet + borosilicate insulating stalk + glossy sphere
            add_box((0, 0, 0.018), (0.11, 0.11, 0.036), P["slate"], 0.005, grp)
            add_rod((0, 0, 0.036), (0, 0, 0.068), 0.024, P["brass"], 0.003, 20, grp)
            add_rod((0, 0, 0.068), (0, 0, 0.225), 0.012, P["glass_clear"], 0.0, 18, grp)
            add_rod((0, 0, 0.220), (0, 0, 0.242), 0.022, P["brass"], 0.002, 20, grp)
            add_sphere((0, 0, 0.305), 0.072, P[mat_k], 32, grp, tag + "_Sphere")
        # Curved feeder leads connecting binding posts cleanly into the fixed energized optical rail ends
        add_wire([(-0.46, -0.17, 0.035), (-0.46, -0.10, 0.055), (-0.44, -0.030, 0.016)], 0.007, P["red"])
        add_wire([(0.46, -0.17, 0.035), (0.46, -0.10, 0.055), (0.44, -0.030, 0.016)], 0.007, P["blue"])

        if not for_glb:
            for i, fl in enumerate(frame["field_lines"]):
                pts = [(p[0], p[2], p[1] + 0.33) for p in fl]
                add_wire(pts, 0.0045, P["glow_violet"], "POLY", 3, name=f"FL_{i}")
            for i, s in enumerate(frame["sensors"]):
                sp = s["pos"]
                orig = (sp[0], sp[2], sp[1] + 0.33)
                dvec = (s["dir"][0], s["dir"][2], s["dir"][1])
                em = s["emission"]
                add_arrow(orig, dvec, 0.075 + 0.11 * em, P["glow_acid"] if em > 0.52 else P["glow_violet"], 0.0055, name=f"Vec_{i}")

    # ================================================================ CH 23: Gauss's Law
    elif ch == 23:
        setup_camera(loc=(0.28, -1.48, 0.78), target=(0.0, 0.0, 0.30), lens=50.0, fstop=2.8)
        # Circular machined aluminum lab pedestal with concentric brass ring
        add_rod((0, 0, -0.040), (0, 0, 0.0), 0.44, P["anodized"], 0.008, 48, name="GaussPedestal")
        add_rod((0, 0, 0.0), (0, 0, 0.006), 0.36, P["brass"], 0.002, 48)
        add_rod((0, 0, 0.002), (0, 0, 0.009), 0.34, P["slate"], 0.001, 48)
        for k in range(3):
            a = k * math.tau / 3.0 + 0.5
            add_rod((0.36 * math.cos(a), 0.36 * math.sin(a), -0.060), (0.36 * math.cos(a), 0.36 * math.sin(a), -0.040), 0.028, P["brass"], 0.003, 18)

        # Vertical insulated stalk + central enclosed charge
        add_rod((0, 0, 0.008), (0, 0, 0.32), 0.011, P["glass_clear"], 0.0, 18)
        add_rod((0, 0, 0.008), (0, 0, 0.046), 0.028, P["brass"], 0.003, 20)
        q_in = make_empty("QInCore", (0, 0, 0.34))
        add_sphere((0, 0, 0), 0.068, P["charge_pos"], 32, q_in, "QInSphere")

        # Borosilicate glass Gaussian sphere + delicate brass equatorial measurement ring
        gs = make_empty("GaussSphere", (0, 0, 0.34))
        add_sphere((0, 0, 0), 0.25, P["glass_clear"], 40, gs, "GaussGlass")
        bpy.ops.mesh.primitive_torus_add(major_radius=0.254, minor_radius=0.006, major_segments=56, minor_segments=14, location=(0, 0, 0))
        eq_ring = bpy.context.active_object
        finish(eq_ring, P["brass"], 0.0, gs, "GaussBrassRing")

        # External orbiting charge on a curved brass arm
        q_out = make_empty("QOutOrbit", (0.44, 0.0, 0.34))
        add_sphere((0, 0, 0), 0.046, P["charge_pos"], 24, q_out, "QOutSphere")
        add_rod((0, 0, -0.08), (0, 0, -0.044), 0.014, P["brass"], 0.002, 16, q_out)

        if not for_glb:
            sgn = 1.0 if frame.get("flux_sign", 1) >= 0 else -1.0
            golden = math.pi * (3.0 - math.sqrt(5.0))
            for i in range(18):
                yy = 1.0 - (i / 17.0) * 2.0
                rr = math.sqrt(max(0.0, 1.0 - yy * yy))
                th = golden * i
                n = Vector((math.cos(th) * rr, math.sin(th) * rr, yy)).normalized()
                orig = Vector((0.0, 0.0, 0.34)) + n * (0.265 if sgn > 0 else 0.40)
                add_arrow(orig, n * sgn, 0.135, P["glow_acid"], 0.006, name=f"Flux_{i}")

    # ================================================================ CH 24: Electric Potential
    elif ch == 24:
        setup_camera(loc=(0.45, -1.62, 1.08), target=(0.0, 0.0, 0.10), lens=48.0, fstop=3.2)
        # Machined aluminum instrumentation frame around the 1.24x1.24 potential surface
        fw, fd, th = 1.32, 1.32, 0.048
        add_box((0, -fd * 0.5, 0.0), (fw, th, 0.055), P["anodized"], 0.006, name="FrameS")
        add_box((0, fd * 0.5, 0.0), (fw, th, 0.055), P["anodized"], 0.006, name="FrameN")
        add_box((-fw * 0.5, 0, 0.0), (th, fd - th, 0.055), P["anodized"], 0.006, name="FrameW")
        add_box((fw * 0.5, 0, 0.0), (th, fd - th, 0.055), P["anodized"], 0.006, name="FrameE")
        for sx in (-1, 1):
            for sy in (-1, 1):
                fx, fy = sx * (fw * 0.5), sy * (fd * 0.5)
                add_rod((fx, fy, -0.070), (fx, fy, -0.025), 0.030, P["brass"], 0.004, 20)
                add_rod((fx, fy, 0.025), (fx, fy, 0.040), 0.022, P["aluminum"], 0.003, 18)
        build_binding_post(P, -fw * 0.5, 0.0, 0.028, "red", 1.05)
        build_binding_post(P, fw * 0.5, 0.0, 0.028, "blue", 1.05)

        if not for_glb:
            # High-res sculpted undulating dipole potential surface mesh
            n = 36
            verts, faces = [], []
            for iz in range(n):
                vz = -0.58 + (iz / (n - 1)) * 1.16
                for ix in range(n):
                    vx = -0.58 + (ix / (n - 1)) * 1.16
                    r1 = math.sqrt((vx + 0.26) ** 2 + vz ** 2 + 0.012)
                    r2 = math.sqrt((vx - 0.26) ** 2 + vz ** 2 + 0.012)
                    V = 8.98755e9 * (6e-9 / r1 - 6e-9 / r2)
                    h = max(-0.26, min(0.26, V / 1450.0))
                    verts.append((vx, vz, h))
            for iz in range(n - 1):
                for ix in range(n - 1):
                    a = iz * n + ix
                    faces.append((a, a + 1, a + n + 1, a + n))
            mesh = bpy.data.meshes.new("PotentialSurface")
            mesh.from_pydata(verts, [], faces)
            for p in mesh.polygons:
                p.use_smooth = True
            ob = bpy.data.objects.new("PotentialSurface", mesh)
            bpy.context.collection.objects.link(ob)
            # Height-driven color ramp shader
            m = bpy.data.materials.new("PotentialRamp")
            m.use_nodes = True
            nt = m.node_tree
            bsdf = nt.nodes.get("Principled BSDF")
            bsdf.inputs["Roughness"].default_value = 0.20
            bsdf.inputs["Metallic"].default_value = 0.18
            geom = nt.nodes.new("ShaderNodeNewGeometry")
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value = -0.24
            mr.inputs["From Max"].default_value = 0.24
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].color = (0.04, 0.28, 0.94, 1.0)
            mid = ramp.color_ramp.elements.new(0.5)
            mid.color = (0.26, 0.20, 0.50, 1.0)
            ramp.color_ramp.elements[1].color = (0.94, 0.22, 0.36, 1.0)
            nt.links.new(geom.outputs["Position"], sep.inputs[0])
            nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
            nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
            ob.data.materials.append(m)
            tp = frame.get("test_pos", [-0.14, 0.08, 0.10])
            add_sphere((tp[0], tp[2], max(-0.24, min(0.24, tp[1])) + 0.048), 0.042, P["glow_acid"], 28, name="TestCharge")

    # ================================================================ CH 25: Capacitors & Dielectrics
    elif ch == 25:
        setup_camera(loc=(0.30, -1.42, 0.66), target=(0.04, 0.0, 0.24), lens=50.0, fstop=2.8)
        build_optical_bench(P, w=1.08, d=0.58, h=0.042, z_top=0.0)
        # 4 borosilicate glass standoff columns supporting the bottom plate
        for sx in (-0.28, 0.28):
            for sy in (-0.17, 0.17):
                add_rod((sx, sy, 0.0), (sx, sy, 0.025), 0.022, P["brass"], 0.002, 16)
                add_rod((sx, sy, 0.025), (sx, sy, 0.13), 0.014, P["glass_clear"], 0.0, 16)
                add_rod((sx, sy, 0.12), (sx, sy, 0.145), 0.020, P["brass"], 0.002, 16)

        # Lower & upper thick chamfered brushed-aluminum parallel plates
        add_box((0, 0, 0.155), (0.68, 0.44, 0.028), P["aluminum"], 0.006, name="BotPlate")
        add_box((0, 0, 0.375), (0.68, 0.44, 0.028), P["aluminum"], 0.006, name="TopPlate")

        # Overhead precision gantry arch + brass vernier micrometer knob holding TopPlate
        for sx in (-0.39, 0.39):
            add_rod((sx, 0.0, 0.0), (sx, 0.0, 0.52), 0.018, P["nickel"], 0.002, 18)
            add_rod((sx, 0.0, 0.0), (sx, 0.0, 0.032), 0.030, P["anodized"], 0.003, 20)
        add_box((0, 0, 0.52), (0.84, 0.065, 0.034), P["anodized"], 0.006, name="VernierBridge")
        add_rod((0, 0, 0.388), (0, 0, 0.60), 0.018, P["brass"], 0.002, 24, name="MicrometerStem")
        add_rod((0, 0, 0.57), (0, 0, 0.63), 0.044, P["brass"], 0.005, 28, name="MicrometerKnob")

        # Binding posts & curved red/blue power feeder cables to plates
        build_binding_post(P, -0.45, -0.21, 0.0, "red", 0.95)
        build_binding_post(P, 0.45, -0.21, 0.0, "blue", 0.95)
        add_wire([(-0.45, -0.21, 0.045), (-0.44, -0.18, 0.28), (-0.34, -0.12, 0.375)], 0.008, P["red"])
        add_wire([(0.45, -0.21, 0.045), (0.42, -0.18, 0.12), (0.34, -0.12, 0.155)], 0.008, P["blue"])

        # Sliding beveled dielectric crystal slab with anodized pull handle
        ins = frame.get("insertion", 0.55)
        slab_x = (1.0 - ins) * 0.46 if not for_glb else 0.18
        slab = make_empty("DielectricSlab", (slab_x, 0.0, 0.265))
        add_box((0, 0, 0), (0.64, 0.40, 0.175), P["glass_dielectric"], 0.008, slab, "DielectricCrystal")
        add_box((0.335, 0, 0), (0.030, 0.26, 0.095), P["anodized"], 0.005, slab, "SlabHandle")
        add_rod((0.35, 0, 0), (0.39, 0, 0), 0.016, P["brass"], 0.003, 16, slab)

        if not for_glb and frame.get("breakdown", False):
            pts = [(-0.22, 0.0, 0.36), (-0.20, 0.03, 0.30), (-0.24, -0.02, 0.23), (-0.21, 0.01, 0.17)]
            add_wire(pts, 0.007, P["glow_arc"], "POLY", 3, name="BreakdownSpark")

    # ================================================================ CH 26: Current & Resistance
    elif ch == 26:
        setup_camera(loc=(0.18, -1.35, 0.62), target=(0.0, 0.0, 0.22), lens=50.0, fstop=2.8)
        build_optical_bench(P, w=1.18, d=0.52, h=0.042, z_top=0.0)
        # Twin high-voltage ribbed ceramic porcelain standoffs with brass cable clamps
        for sx, pk in ((-0.45, "red"), (0.45, "blue")):
            add_rod((sx, 0, 0.0), (sx, 0, 0.024), 0.056, P["brass"], 0.003, 24)
            add_rod((sx, 0, 0.024), (sx, 0, 0.19), 0.032, P["porcelain"], 0.004, 24)
            for rz in (0.065, 0.11, 0.155):
                add_rod((sx, 0, rz - 0.010), (sx, 0, rz + 0.010), 0.046, P["porcelain"], 0.006, 24)
            add_box((sx, 0, 0.24), (0.062, 0.16, 0.085), P["brass"], 0.006)
            build_binding_post(P, sx, -0.18, 0.0, pk, 0.95)
            add_wire([(sx, -0.18, 0.042), (sx, -0.14, 0.18), (sx, -0.075, 0.24)], 0.009, P[pk])

        # Outer black heavy-duty cable jacket on both ends (cut away in the center)
        add_rod((-0.56, 0, 0.24), (-0.34, 0, 0.24), 0.125, P["rubber"], 0.008, 32, name="JacketLeft")
        add_rod((0.34, 0, 0.24), (0.56, 0, 0.24), 0.125, P["rubber"], 0.008, 32, name="JacketRight")
        # Translucent cutaway copper conductor tube in center
        add_rod((-0.36, 0, 0.24), (0.36, 0, 0.24), 0.105, P["glass_copper"], 0.004, 36, name="WireSleeve")

        # Copper crystal-lattice ion spheres cleanly arranged inside the cutaway
        if not for_glb:
            for ix in range(-4, 5):
                for iy, iz in ((-0.045, -0.035), (0.045, 0.035), (0.0, -0.052)):
                    add_sphere((ix * 0.078, iy, 0.24 + iz), 0.018, P["copper"], 16)
            for k, el in enumerate(frame["electrons"][:28]):
                add_sphere((el[0] * 0.56, el[2] * 0.56, 0.24 + el[1] * 0.56), 0.013, P["glow_acid"], 14, name=f"e_{k}")

    # ================================================================ CH 27: DC Circuits (Breadboard Crown Jewel!)
    elif ch == 27:
        setup_camera(loc=(0.32, -1.36, 0.98), target=(0.0, -0.02, 0.06), lens=52.0, fstop=2.2)
        s = 0.095
        build_breadboard(P, scale=s, z_top=0.0)
        # 9V battery positioned on left side of breadboard with curved red/black feeder wires into + / - bus!
        build_battery_9v(P, (-0.42, 0.02), z_top=0.0)
        add_wire([(-0.42, 0.068, 0.295), (-0.42, 0.18, 0.32), (-0.36, 0.223, 0.14), (-0.342, 0.223, 0.0)], 0.0075, P["red"], name="BatLeadPos")
        add_wire([(-0.42, -0.028, 0.295), (-0.44, -0.18, 0.28), (-0.38, -0.223, 0.12), (-0.342, -0.223, 0.0)], 0.0075, P["rubber"], name="BatLeadNeg")

        # 3 Flared 4-band ceramic resistors plugged cleanly into breadboard holes
        # R1 = 220 Ω (red-red-brown-gold), R2 = 330 Ω (orange-orange-brown-gold), R3 = 470 Ω (yellow-violet-brown-gold)
        build_resistor(P, -2.4, 0.6, 1.2, 0.44, ("red", "red", "brown", "gold"), s, 0.0, name="R1_220")
        build_resistor(P, -1.8, 1.2, -0.6, 0.44, ("orange", "orange", "brown", "gold"), s, 0.0, name="R2_330")
        build_resistor(P, 2.1, 5.1, -1.2, 0.44, ("yellow", "violet", "brown", "gold"), s, 0.0, name="R3_470")

        # 2 Realistic 5mm domed glass LEDs plugged cleanly into sockets
        build_led(P, 1.5, 1.2, "led_amber", s, 0.0, name="LED1")
        build_led(P, 2.1, -0.6, "led_violet", s, 0.0, name="LED2")

        # Organic curved jumper wires connecting rails & branches cleanly
        add_wire([(-3.0 * s, 2.35 * s, 0), (-3.0 * s, 2.2 * s, 0.07), (-2.4 * s, 1.8 * s, 0.10), (-2.4 * s, 1.5 * s, 0)], 0.0046, P["red"])
        add_wire([(-2.4 * s, 0.9 * s, 0), (-2.3 * s, 0.2 * s, 0.09), (-1.8 * s, -0.3 * s, 0.08), (-1.8 * s, -0.6 * s, 0)], 0.0046, P["orange"])
        add_wire([(1.8 * s, 0.9 * s, 0), (1.9 * s, -0.4 * s, 0.11), (1.8 * s, -1.7 * s, 0.06), (1.8 * s, -2.05 * s, 0)], 0.0046, P["rubber"])
        add_wire([(2.4 * s, -0.9 * s, 0), (2.6 * s, -1.5 * s, 0.07), (2.4 * s, -2.05 * s, 0)], 0.0046, P["rubber"])
        add_wire([(5.1 * s, -1.5 * s, 0), (5.1 * s, -1.8 * s, 0.05), (5.1 * s, -2.05 * s, 0)], 0.0046, P["rubber"])

        # 2 Ergonomic sculpted multimeter probes with needle tips & curved cables
        build_probe(P, (-3.0 * s, 2.05 * s, 0.004), (-0.42, 0.72, 0.62), "red", s, name="ProbeRed")
        build_probe(P, (4.2 * s, -2.05 * s, 0.004), (0.85, -0.22, 0.54), "graphite", s, name="ProbeBlack")

    # ================================================================ CH 28: Magnetic Fields (Helmholtz)
    elif ch == 28:
        setup_camera(loc=(0.24, -1.52, 0.68), target=(0.0, 0.0, 0.36), lens=50.0, fstop=2.8)
        build_optical_bench(P, w=1.08, d=0.64, h=0.044, z_top=0.0)
        # Twin precision anodized stanchions supporting the two vertical-axis Helmholtz coils
        for sx in (-0.39, 0.39):
            add_box((sx, 0, 0.28), (0.055, 0.075, 0.56), P["anodized"], 0.006)
            add_box((sx, 0, 0.022), (0.11, 0.14, 0.044), P["slate"], 0.006)
        # Dual flanged aluminum Helmholtz bobbins wound with thick copper coils
        for name_c, zc in (("HelmholtzBot", 0.18), ("HelmholtzTop", 0.54)):
            for dz in (-0.030, 0.030):
                bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.012, major_segments=56, minor_segments=14, location=(0, 0, zc + dz))
                finish(bpy.context.active_object, P["aluminum"], 0.0)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.355, minor_radius=0.028, major_segments=64, minor_segments=18, location=(0, 0, zc))
            finish(bpy.context.active_object, P["copper"], 0.0, name=name_c)
        # Central evacuated borosilicate glass electron-beam bulb + metallic cathode gun
        add_rod((0, 0, 0.0), (0, 0, 0.16), 0.044, P["slate"], 0.004, 24)
        add_rod((0, 0, 0.15), (0, 0, 0.19), 0.028, P["brass"], 0.003, 20)
        add_sphere((0, 0, 0.36), 0.185, P["glass_clear"], 36, name="CathodeBulb")
        add_rod((0.12, 0, 0.23), (0.17, 0, 0.25), 0.018, P["nickel"], 0.002, 16, name="ElectronGun")
        build_binding_post(P, -0.45, -0.24, 0.0, "red", 0.95)
        build_binding_post(P, 0.45, -0.24, 0.0, "blue", 0.95)

        if not for_glb:
            pts = []
            for k in range(100):
                u = k / 99.0
                ang = u * 2.5 * math.tau
                pts.append((0.115 * math.cos(ang), 0.115 * math.sin(ang), 0.24 + u * 0.24))
            add_wire(pts, 0.006, P["glow_acid"], "POLY", 3, name="LorentzBeam")
            add_sphere(pts[68], 0.018, P["glow_arc"], 18, name="ElectronPulse")

    # ================================================================ CH 29: Sources of Magnetic Field
    elif ch == 29:
        setup_camera(loc=(0.16, -1.48, 0.82), target=(0.0, 0.0, 0.22), lens=50.0, fstop=2.8)
        build_optical_bench(P, w=1.18, d=0.62, h=0.042, z_top=0.0)
        # Left Station: Vertical thick copper busbar passing through circular compass stage + 8 brass compasses
        add_rod((-0.30, 0, 0.0), (-0.30, 0, 0.12), 0.032, P["porcelain"], 0.004, 20)
        add_rod((-0.30, 0, 0.115), (-0.30, 0, 0.130), 0.27, P["glass_clear"], 0.003, 40, name="CompassStage")
        add_rod((-0.30, 0, 0.0), (-0.30, 0, 0.56), 0.020, P["copper"], 0.002, 24, name="StraightWire")
        add_rod((-0.30, 0, 0.54), (-0.30, 0, 0.58), 0.032, P["brass"], 0.003, 20)
        for k in range(8):
            th = k * math.tau / 8.0
            cx, cy = -0.30 + 0.205 * math.cos(th), 0.205 * math.sin(th)
            # Miniature machined brass compass housing & white dial
            add_rod((cx, cy, 0.130), (cx, cy, 0.148), 0.038, P["brass"], 0.003, 24)
            add_rod((cx, cy, 0.132), (cx, cy, 0.146), 0.031, P["white_gloss"], 0.0, 20)
            # Named pivoting compass needle (red north half + silver south half)
            nd = make_empty(f"CompassNeedle_{k}", (cx, cy, 0.150))
            nd.rotation_euler = (0, 0, th + math.pi * 0.5)
            add_box((0.013, 0, 0), (0.026, 0.008, 0.004), P["red"], 0.001, nd)
            add_box((-0.013, 0, 0), (0.026, 0.008, 0.004), P["nickel"], 0.001, nd)
            add_rod((0, 0, -0.003), (0, 0, 0.005), 0.005, P["brass"], 0.0, 12, nd)

        # Right Station: Horizontal wound copper solenoid on twin porcelain standoffs
        for sx in (0.14, 0.50):
            add_rod((sx, 0, 0.0), (sx, 0, 0.15), 0.024, P["porcelain"], 0.003, 18)
            add_rod((sx, 0, 0.14), (sx, 0, 0.17), 0.034, P["brass"], 0.003, 18)
        add_rod((0.12, 0, 0.24), (0.52, 0, 0.24), 0.088, P["glass_clear"], 0.0, 28, name="SolenoidTube")
        build_helix_coil(P, (0.32, 0, 0.24), 0.098, 0.36, 12, 0.011, "X", "copper", name="SolenoidWinding")
        build_binding_post(P, -0.50, -0.22, 0.0, "red", 0.90)
        build_binding_post(P, 0.50, -0.22, 0.0, "blue", 0.90)

        if not for_glb:
            for rr in (0.11, 0.19, 0.27):
                bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=0.005, major_segments=56, minor_segments=10, location=(-0.30, 0, 0.36))
                finish(bpy.context.active_object, P["glow_violet"], 0.0)

    # ================================================================ CH 30: Faraday's Law
    elif ch == 30:
        setup_camera(loc=(0.46, -1.36, 0.72), target=(0.0, 0.0, 0.22), lens=48.0, fstop=2.8)
        build_optical_bench(P, w=1.14, d=0.58, h=0.042, z_top=0.0)
        # Flanged hollow bakelite coil bobbin mounted on anodized cradle — TRUE OPEN CENTRAL BORE!
        add_box((0, 0, 0.045), (0.30, 0.22, 0.09), P["slate"], 0.006, name="CoilCradle")
        # Twin hollow annular bakelite end-flanges (inner bore radius 0.092 m, outer flange 0.185 m)
        for sx, tag in ((-0.155, "FlangeL"), (0.155, "FlangeR")):
            add_hollow_cylinder((sx, 0, 0.24), 0.092, 0.185, 0.022, P["bakelite"], "X", 48, 0.003, name=tag)
        # Inner hollow insulated bobbin barrel connecting both flanges (clear tunnel for magnet!)
        add_hollow_cylinder((0, 0, 0.24), 0.090, 0.106, 0.31, P["graphite"], "X", 48, 0.0, name="BobbinBoreTube")
        # Tightly wound multi-turn enameled copper wire around outer barrel
        build_helix_coil(P, (0, 0, 0.24), 0.132, 0.285, 16, 0.012, "X", "copper", name="FaradayCoil")

        # Chrome-bezel indicator LED housing on front right wired directly to the coil
        add_box((0.36, -0.16, 0.055), (0.15, 0.15, 0.11), P["anodized"], 0.006, name="LEDHousing")
        add_rod((0.36, -0.16, 0.11), (0.36, -0.16, 0.125), 0.048, P["nickel"], 0.003, 24)
        build_led(P, 0.36 / 0.11, -0.16 / 0.11, "led_amber", 0.11, 0.065, name="FaradayLED")
        build_binding_post(P, 0.24, -0.19, 0.0, "red", 0.90)
        build_binding_post(P, 0.48, -0.19, 0.0, "blue", 0.90)
        add_wire([(0.12, -0.13, 0.20), (0.18, -0.16, 0.11), (0.24, -0.19, 0.042)], 0.007, P["copper"])
        add_wire([(-0.12, -0.13, 0.20), (-0.06, -0.23, 0.08), (0.48, -0.19, 0.042)], 0.007, P["copper"])

        # Oscillating chamfered Alnico bar magnet (Red N / Blue S) gliding cleanly through the open bore
        mx = frame["magnet_x"] if not for_glb else 0.16
        mag = make_empty("BarMagnet", (mx, 0.0, 0.24))
        add_box((-0.072, 0, 0), (0.144, 0.068, 0.068), P["red"], 0.007, mag, "MagnetN")
        add_box((0.072, 0, 0), (0.144, 0.068, 0.068), P["blue"], 0.007, mag, "MagnetS")
        add_box((0, 0, 0), (0.012, 0.070, 0.070), P["nickel"], 0.001, mag, "MagnetSeam")

    # ================================================================ CH 31: Inductance & Back-EMF
    elif ch == 31:
        setup_camera(loc=(0.20, -1.42, 0.74), target=(0.04, 0.0, 0.20), lens=50.0, fstop=2.6)
        build_optical_bench(P, w=1.18, d=0.58, h=0.042, z_top=0.0)

        # Heavy iron-core inductor bobbin on left
        add_box((-0.30, 0.03, 0.045), (0.38, 0.24, 0.09), P["slate"], 0.006, name="InductorMount")
        add_box((-0.30, 0.03, 0.20), (0.42, 0.095, 0.095), P["graphite"], 0.006, name="IronCore")
        for sx in (-0.46, -0.14):
            add_box((sx, 0.03, 0.20), (0.022, 0.22, 0.22), P["bakelite"], 0.005)
        build_helix_coil(P, (-0.30, 0.03, 0.20), 0.105, 0.30, 15, 0.012, "X", "copper", name="InductorCoil")

        # Classic porcelain-base brass Knife Switch on right
        add_box((0.28, 0.02, 0.034), (0.44, 0.24, 0.068), P["porcelain"], 0.008, name="SwitchPorcelainBase")
        # Brass hinge post (left) and split contact jaw clip (right)
        add_box((0.12, 0.02, 0.115), (0.045, 0.055, 0.10), P["brass"], 0.004, name="HingePost")
        add_box((0.42, -0.016, 0.115), (0.042, 0.012, 0.105), P["brass"], 0.002, name="JawL")
        add_box((0.42, 0.056, 0.115), (0.042, 0.012, 0.105), P["brass"], 0.002, name="JawR")
        build_binding_post(P, 0.09, -0.16, 0.0, "red", 0.90)
        build_binding_post(P, 0.45, -0.16, 0.0, "blue", 0.90)
        add_wire([(-0.14, 0.03, 0.16), (-0.02, -0.08, 0.12), (0.09, -0.16, 0.042)], 0.009, P["red"])
        add_wire([(-0.46, 0.03, 0.16), (-0.48, -0.20, 0.09), (0.45, -0.16, 0.042)], 0.009, P["rubber"])

        # Named pivoting copper knife blade + lathe-turned bakelite insulated handle
        piv = make_empty("KnifeBladePivot", (0.12, 0.02, 0.155))
        piv.rotation_euler = (0.0, -0.42 if not for_glb else 0.0, 0.0)
        add_box((0.165, 0, 0), (0.33, 0.016, 0.032), P["copper"], 0.003, piv, "KnifeBlade")
        add_rod((0.32, 0, 0), (0.46, 0, 0), 0.026, P["bakelite"], 0.006, 22, piv, "KnifeHandle")
        add_rod((0.31, 0, 0), (0.34, 0, 0), 0.022, P["brass"], 0.002, 18, piv)

        if not for_glb:
            arc_pts = [
                (0.41, 0.02, 0.165), (0.39, 0.04, 0.22), (0.38, -0.01, 0.255), (0.37, 0.02, 0.29)
            ]
            add_wire(arc_pts, 0.009, P["glow_arc"], "POLY", 3, name="BackEMFArc")

    # ================================================================ CH 32: AC & RLC Resonance (Full RLC Breadboard!)
    elif ch == 32:
        setup_camera(loc=(0.32, -1.36, 0.98), target=(0.0, -0.02, 0.07), lens=52.0, fstop=2.0)
        s = 0.095
        build_breadboard(P, scale=s, z_top=0.0)
        # Authentic series RLC breadboard matching rlc_blender_scene.py!
        build_diode(P, -5.1, -3.0, 0.9, 0.42, s, 0.0, name="RLC_Diode")
        build_ferrite_coil(P, -3.0, 0.0, 0.9, 0.64, 18, s, 0.0, name="RLC_Inductor")
        build_electrolytic_cap(P, 0.45, 1.5, s, 0.0, name="RLC_Capacitor")
        build_resistor(P, 0.0, 3.0, 0.3, 0.44, ("red", "red", "brown", "gold"), s, 0.0, name="RLC_Resistor")
        build_led(P, 3.3, 0.9, "led_red", s, 0.0, name="ResonanceLED")

        # Return jumper wires & curved AC supply leads
        for xj, dx in ((0.9, -0.60), (3.6, 0.36)):
            add_wire([(xj * s, 0.6 * s, 0), (xj * s, 0.55 * s, 0.31 * s), ((xj + dx) * s, -0.28 * s, 1.22 * s),
                      (xj * s, -1.7 * s, 0.40 * s), (xj * s, -2.05 * s, 0)], 0.046 * s, P["rubber"])
        add_wire([(-5.1 * s, 0.6 * s, 0), (-5.1 * s, 0.4 * s, 0.5 * s), (-5.5 * s, -1.0 * s, 0.85 * s), (-7.2 * s, -1.2 * s, 0.15 * s)], 0.078 * s, P["red"])
        add_wire([(-4.8 * s, -2.05 * s, 0), (-4.8 * s, -2.0 * s, 0.33 * s), (-6.0 * s, -2.15 * s, 0.50 * s), (-7.2 * s, -1.6 * s, 0.15 * s)], 0.078 * s, P["rubber"])

        # Ergonomic oscilloscope probes across the RLC capacitor & ground rail
        build_probe(P, (0.0, 1.2 * s, 0.004), (-0.55, 0.80, 0.50), "red", s, name="ScopeProbeRed")
        build_probe(P, (4.2 * s, -2.05 * s, 0.004), (0.90, 0.16, 0.56), "graphite", s, name="ScopeProbeBlack")


def export_chapter(ch, data_dir, renders_dir, assets_dir, frame_idx=30, samples=32, res_x=1120, res_y=630):
    data_path = Path(data_dir) / f"ch{ch}.json"
    data = json.loads(data_path.read_text(encoding="utf-8"))

    # 1) Build clean interactive GLB rig (without static Cycles-only field curves/smoke)
    reset_scene(res_x=res_x, res_y=res_y, samples=samples)
    P = make_palette()
    build_chapter(ch, data, frame_idx, P, for_glb=True)
    # Convert curve objects to clean meshes so GLB exports solid copper coils & curved wires!
    for ob in list(bpy.context.scene.objects):
        if ob.type == "CURVE":
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.convert(target="MESH")
    glb_path = Path(assets_dir) / f"ch{ch}.glb"
    glb_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_lights=False,
        export_cameras=False,
    )

    # 2) Build full Cycles Studio Hero scene (with lights, camera, field curves/arcs) + save .blend + render PNG
    reset_scene(res_x=res_x, res_y=res_y, samples=samples)
    P2 = make_palette()
    setup_studio_lights()
    build_chapter(ch, data, frame_idx, P2, for_glb=False)

    blend_path = Path(renders_dir) / f"ch{ch}.blend"
    blend_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    out_png = Path(renders_dir) / f"ch{ch}_hero.png"
    bpy.context.scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    print(f"[PHYS104] CH {ch} DONE -> GLB: {glb_path.stat().st_size//1024}KB | PNG: {out_png}")


def main():
    args = parse_args()
    root = Path(__file__).resolve().parent.parent
    data_dir = Path(args.data_dir) if args.data_dir else root / "data"
    renders_dir = root / "renders"
    assets_dir = root / "assets"
    export_chapter(args.chapter, data_dir, renders_dir, assets_dir, args.frame, args.samples, args.res_x, args.res_y)


if __name__ == "__main__":
    main()
