"""Blender (Cycles, CPU): AI resmi derinlik haritasıyla 3B yüzeye dönüştürür, alan derinliği ve
uçuşan ışık tozlarıyla kamerayı içinde gezdirir.
blender -b -P sahne.py -- <sahne klasörü> <iş.json> <çıkış klasörü>"""
import bpy, sys, json, os, math, random
from mathutils import Vector
args = sys.argv[sys.argv.index("--") + 1:]
src, jobfile, out = args
jobs = json.load(open(jobfile))
NAMES = ["s1", "s2", "s3", "s5"]
PATH = [((-0.12, 0.04, 3.35), (0.1, -0.03, 2.95), 0.45), ((0.12, 0.06, 3.35), (-0.1, 0.0, 3.0), 0.4),
        ((0.0, -0.06, 3.4), (0.08, 0.03, 2.95), 0.5), ((-0.1, 0.0, 3.0), (0.08, 0.05, 3.35), 0.4)]


def build(i):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 24
    sc.cycles.use_denoising = False; sc.cycles.samples = 48
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0, 0, 0)
    img = bpy.data.images.load(os.path.join(src, f"a_{NAMES[i]}.png"))
    dep = bpy.data.images.load(os.path.join(src, f"a_{NAMES[i]}_depth.png")); dep.colorspace_settings.name = "Non-Color"
    asp = img.size[0] / img.size[1]
    bpy.ops.mesh.primitive_plane_add(size=2); pl = bpy.context.object
    pl.scale = (asp, 1, 1); bpy.ops.object.transform_apply(scale=True)
    pl.rotation_euler = (math.pi / 2, 0, 0)  # XZ düzlemine dik dursun
    m = pl.modifiers.new("sub", "SUBSURF"); m.subdivision_type = "SIMPLE"; m.levels = m.render_levels = 8
    tex = bpy.data.textures.new("d", "IMAGE"); tex.image = dep; tex.extension = "EXTEND"
    dm = pl.modifiers.new("disp", "DISPLACE"); dm.texture = tex; dm.texture_coords = "UV"
    dm.strength = PATH[i][2]; dm.mid_level = 0.5; dm.direction = "NORMAL"
    mat = bpy.data.materials.new("m"); mat.use_nodes = True; nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img
    em = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(ti.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], o.inputs[0])
    pl.data.materials.append(mat)
    # ışık tozları: kameraya yakın küçük parlayan küreler
    dust = bpy.data.materials.new("dust"); dust.use_nodes = True
    e2 = dust.node_tree.nodes["Principled BSDF"]
    e2.inputs["Emission Color"].default_value = (1.0, 0.85, 0.6, 1); e2.inputs["Emission Strength"].default_value = 10
    random.seed(i)
    motes = []
    for k in range(40):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.006, 0.016), segments=8, ring_count=6,
                                             location=(random.uniform(-0.7, 0.7), random.uniform(0.4, 2.2), random.uniform(-0.9, 0.9)))
        s = bpy.context.object; s.data.materials.append(dust); motes.append((s, s.location.copy(), random.random() * 6.28))
    cam_d = bpy.data.cameras.new("c"); cam_d.lens_unit = "FOV"; cam_d.angle = math.radians(32) * 0.5625 * 0.9
    cam_d.sensor_fit = "HORIZONTAL"
    cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 0.9
    cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    return sc, cam, cam_d, motes


def place(cam, cam_d, motes, i, t):
    a, b, _ = PATH[i]; e = t * t * (3 - 2 * t)
    x, y, z = (a[k] + (b[k] - a[k]) * e for k in range(3))

    cam.location = (x, -z, y)  # düzlem -Y yönüne bakar; kamera önünde durur
    d = Vector((0, 0, 0)) - Vector(cam.location)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam_d.dof.focus_distance = d.length * 0.97
    for s, base, ph in motes:
        s.location = base + Vector((0.04 * math.sin(t * 6 + ph), 0, 0.05 * t + 0.02 * math.cos(t * 5 + ph)))


cur = None
for n, i, t in jobs:
    if cur != i:
        sc, cam, cam_d, motes = build(i); cur = i
    place(cam, cam_d, motes, i, t)
    sc.render.filepath = os.path.join(out, f"f{n:05d}.jpg")
    bpy.ops.render.render(write_still=True)
