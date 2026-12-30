"""Infografiche 3D del README (Blender/Cycles).
Uso: blender -b --factory-startup -P render.py -- SCHERMATE USCITA [scala%] [campioni] [scena ...]"""
import math, re, sys
from pathlib import Path
import bpy
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]
FACES, OUT = Path(A[0]).resolve(), Path(A[1]).resolve(); SCALE = int(A[2]) if len(A) > 2 else 100; SAMPLES = int(A[3]) if len(A) > 3 else 160; ONLY = A[4:]
OUT.mkdir(parents=True, exist_ok=True)
src = (Path(__file__).resolve().parent.parent / "make_xml.py").read_text()
PALETTES = re.findall(r'\("(\w+)", "(\w{6})", "(\w{6})", "(\w{6})", "(\w{6})", "(\w{6})"\)', src)
NAMES = dict(canyon="Cañón", cyan="Azzurro", lime="Lime", violet="Viola", rose="Rosa", sage="Salvia", cream="Crema")
ORANGE, PINK = "FF7A45", "FE006F"
lin = lambda h: tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
    for d in p.devices: d.use = d.type == "METAL"
    c = s.cycles; c.device = "GPU"; c.samples = SAMPLES; c.use_denoising = True; c.max_bounces = 6; c.sample_clamp_indirect = 4
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, SCALE
    s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.004, .003, .007, 1)

def add(name, data, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, data); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(r) for r in rot]; o.parent = parent; return o

def mat(name, color, rough=.4, metal=0., emit=0., coat=0., spec=.5):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value = color; b["Roughness"].default_value = rough; b["Metallic"].default_value = metal; b["Coat Weight"].default_value = coat; b["Specular IOR Level"].default_value = spec
    b["Emission Color"].default_value = color; b["Emission Strength"].default_value = emit; return m

def screen(face, alpha=False):
    m = bpy.data.materials.new(face); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
    i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(str(FACES / f"{face}.png"), check_existing=True); i.extension = "CLIP"
    t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.05
    b.inputs["Base Color"].default_value = (.002, .002, .003, 1); b.inputs["Roughness"].default_value = .07; b.inputs["Specular IOR Level"].default_value = 0 if alpha else .35
    if alpha: t.links.new(i.outputs[1], b.inputs["Alpha"])
    return m

def lathe(name, prof, material, parent, seg=128, uv=None):
    """Solido di rotazione attorno a Z da coppie (raggio, z)."""
    v, f = [], []
    for r, z in prof: v += [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z) for k in range(seg)]
    for j in range(len(prof) - 1): f += [(j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k) for k in range(seg)]
    f += [tuple(range((len(prof) - 1) * seg, len(prof) * seg))]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(material)
    for p in me.polygons: p.use_smooth = True
    if uv:
        l = me.uv_layers.new()
        for q in me.loops: x, y, _ = me.vertices[q.vertex_index].co; l.data[q.index].uv = (.5 + x / (2 * uv), .5 + y / (2 * uv))
    return add(name, me, parent)

def strap(parent, sign, material):
    P = [Vector(p) for p in ((.80, -.13), (1.12, -.17), (1.42, -.38), (1.62, -.78), (1.66, -1.3), (1.5, -1.85))]
    n, v, f = 40, [], []; sec = [(-1, -.6), (-.94, -1), (.94, -1), (1, -.6), (1, .5), (.86, 1), (-.86, 1), (-1, .5)]
    def at(t):
        q = t * (len(P) - 1); i = min(int(q), len(P) - 2); u = q - i; a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    for i in range(n + 1):
        t = i / n; p = at(t); d = (at(min(t + .01, 1)) - at(max(t - .01, 0))).normalized(); nn = Vector((-d.y, d.x)); w = .66 - .17 * min(1, t * 1.8)
        for a, b in sec: q = p + nn * b * .075; v.append((a * w, sign * q.x, q.y))
    for i in range(n): f += [(i * 8 + k, i * 8 + (k + 1) % 8, (i + 1) * 8 + (k + 1) % 8, (i + 1) * 8 + k) for k in range(8)]
    f += [tuple(range(8)), tuple(range(n * 8, n * 8 + 8))]
    me = bpy.data.meshes.new("strap"); me.from_pydata(v, [], f); me.validate(); me.materials.append(material)
    for p in me.polygons: p.use_smooth = True
    o = add("strap", me, parent); b = o.modifiers.new("b", "BEVEL"); b.width = .02; b.segments = 3; b.limit_method = "ANGLE"; b.angle_limit = .5
    n_ = o.modifiers.new("n", "WEIGHTED_NORMAL")

def watch(face, loc, yaw=0, pitch=8, roll=0, size=1., band=True):
    e = add("watch", None, None, loc, (90 - pitch, roll, yaw)); e.scale = (size,) * 3
    body = mat("body", (.16, .15, .155, 1), .22, 1.)
    lathe("case", [(.0, -.34), (.66, -.34), (.80, -.31), (.91, -.23), (.975, -.12), (1., 0), (.995, .05), (.975, .09)], body, e)
    dome = [(.975 * math.cos(a), .09 + .15 * math.sin(a)) for a in [math.pi / 2 * k / 24 for k in range(24)]] + [(.02, .24)]
    lathe("glass", dome, screen(face), e, uv=.90)
    c = lathe("crown", [(.0, 0), (.135, 0), (.15, .02), (.15, .1), (.13, .125), (.05, .13)], body, e, 48); c.location = (.97, 0, -.08); c.rotation_euler = (0, math.pi / 2, 0)
    if band: [strap(e, s, mat("band", (.022, .02, .026, 1), .55)) for s in (1, -1)]
    return e

FONT = {}
def text(s, loc, size, font="label", color="FFFFFF", emit=.35, depth=.12, yaw=0, align="CENTER", rx=90):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.align_x = align; c.extrude = size * depth; c.bevel_depth = size * .012; c.offset = -size * .012; c.bevel_resolution = 3
    c.font = bpy.data.fonts.load(str(FACES / f"{font}.ttf"), check_existing=True); c.materials.append(mat("t" + color + str(emit), lin(color), .3, 0, emit)); return add("t", c, None, loc, (rx, 0, yaw))

def light(loc, target, power, size, color="FFFFFF"):
    l = bpy.data.lights.new("l", "AREA"); l.energy = power; l.size = size; l.color = lin(color)[:3]; o = add("l", l, None, loc); o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o

def stage(cam, target, lens=50, a=ORANGE, b=PINK, floor=True, wall=6., power=1.):
    c = bpy.data.cameras.new("c"); c.lens = lens * .8; o = add("c", c, None, cam); o.rotation_euler = (Vector(target) - Vector(cam)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = o
    def plane(n, loc, rot, m): me = bpy.data.meshes.new(n); me.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); add(n, me, None, loc, rot)
    if floor: plane("floor", (0, 0, 0), (0, 0, 0), mat("floor", (.012, .01, .016, 1), .22))
    plane("wall", (0, wall, 0), (90, 0, 0), mat("wall", (.05, .045, .06, 1), .8))
    light((0, -5, 9), (0, 0, 1.5), 420 * power, 5).visible_glossy = False                                   # luce morbida dall'alto
    light((-9, 2.5, 4), (0, 0, 1.6), 700 * power, 2.5, a); light((9, 2.5, 4), (0, 0, 1.6), 700 * power, 2.5, b)   # controluce colorati
    light((-5.5, wall - 1.6, .4), (-4.5, wall, 4.5), 150 * power, 2, a); light((5.5, wall - 1.6, .4), (4.5, wall, 4.5), 150 * power, 2, b)

def title(s, sub, z, y=2.2, size=.8): text(s, (0, y, z), size, "title", emit=.75, depth=.06); text(sub, (0, y, z - size * .72), max(.27, size * .36), "text", "F2DCE5", .7, .04)
def caption(x, name, desc="", size=.36, y=-2.1, z=.5, dist=12.):
    k = (dist + y) / dist; yaw = -math.degrees(math.atan(x / dist))
    text(name, (x * k, y, z), size, depth=.05, yaw=yaw, emit=.7)
    if desc: text(desc, (x * k, y - .05, z - .27), .18, "text", "E9C9D6", .6, .03, yaw)
F = lambda e, l="mixed", f="rubik": f"{e}_{l}_{f}_canyon"

FONTS5 = (("rubik", "Rubik"), ("nunito", "Nunito"), ("nunito_solid", "Nunito pieno"), ("tilt", "Tilt Neon"), ("unbounded", "Unbounded"))

def hero():
    stage((0, -11.5, 2.5), (0, 0, 2.2), 48)
    text("Luce", (0, 2.6, 4.0), 2.1, "title", emit=.7, depth=.09); text("Watchface for Pixel Watch 5", (0, -2.4, .12), .36, "text", "FFE3EC", .75, .04)
    watch(F("rugiada", "digital", "nunito_solid"), (-3.35, .5, 1.72), -24, 6); watch(F("silk"), (0, -1.2, 1.78), 0, 9, 0, 1.08); watch(F("silk", "digital"), (3.35, .5, 1.72), 24, 6)

def effetti():
    stage((0, -12.2, 2.5), (0, 0, 2.4), 48); title("Tre effetti", "Che cosa incontra la luce", 4.75)
    for x, e, n, d in ((-3.7, "none", "Niente", "Solo il bagliore"), (0, "rugiada", "Rugiada", "Gocce che si accendono"), (3.7, "silk", "Seta", "Fili più vivi agli incroci")):
        watch(F(e, "digital"), (x, -.5 if x == 0 else .2, 2.05), -x * 5, 8, 0, 1.12); caption(x, n, d)

def layout():
    stage((0, -12.2, 2.5), (0, 0, 2.4), 48); title("Tre layout", "Lancette, cifre o entrambe", 4.75)
    for x, l, n, d in ((-3.7, "mixed", "Misto", "Lancette e cifre"), (0, "analog", "Analogico", "Solo lancette"), (3.7, "digital", "Digitale", "Solo cifre")):
        watch(F("rugiada", l), (x, -.5 if x == 0 else .2, 2.05), -x * 5, 8, 0, 1.12); caption(x, n, d)

def font():
    stage((0, -13, 2.5), (0, 0, 2.4), 48); title("Cinque font", "Cifre a contorno oppure piene", 4.75)
    for i, (f, n) in enumerate(FONTS5):
        x = (i - 2) * 2.35; watch(F("silk", "digital", f), (x, .3 * abs(i - 2), 1.95), -x * 5, 8, 0, .92); caption(x, n, size=.3)

def swatch(k, h, m, loc, slope, size=1.):
    """Pastiglia tonda bombata con le due luci della palette."""
    g = bpy.data.materials.new(k); g.use_nodes = True; t = g.node_tree; b = t.nodes["Principled BSDF"]
    co, ra = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeValToRGB"); mp = t.nodes.new("ShaderNodeMapping"); sp = t.nodes.new("ShaderNodeSeparateXYZ"); mp.inputs["Location"].default_value = (.5, 0, 0); mp.inputs["Rotation"].default_value = (0, 0, math.radians(35))
    t.links.new(co.outputs["Object"], mp.inputs[0]); t.links.new(mp.outputs[0], sp.inputs[0]); t.links.new(sp.outputs[0], ra.inputs[0]); t.links.new(ra.outputs[0], b.inputs["Base Color"]); t.links.new(ra.outputs[0], b.inputs["Emission Color"])
    ra.color_ramp.elements[0].position, ra.color_ramp.elements[1].position = .3, .7; ra.color_ramp.elements[0].color, ra.color_ramp.elements[1].color = lin(h), lin(m)
    b.inputs["Emission Strength"].default_value = .45; b.inputs["Roughness"].default_value = .12; b.inputs["Coat Weight"].default_value = 1; 
    e = add("disc", None, None, loc, (90, 0, -math.degrees(math.atan(slope)))); e.scale = (size,) * 3
    lathe("disc", [(.0, -.1), (.52, -.1), (.57, -.07), (.585, 0)] + [(.585 * math.cos(q), .17 * math.sin(q)) for q in [math.pi / 2 * n / 24 for n in range(1, 24)]] + [(.01, .17)], g, e)

def palette():
    stage((0, -11.5, 3.1), (0, 0, 2.45), 48, "9A6BFF", PINK); title("Sette palette", "Due luci per ogni colore", 4.75)
    watch(F("silk"), (-3.3, -.3, 2.05), 14, 8, 0, 1.3)
    for i, (k, h, m, *_ ) in enumerate(PALETTES):
        row = i >= 4; x = (-.35 + 1.5 * i) if not row else (.4 + 1.5 * (i - 4)); z = 2.75 if not row else 1.05; y = -.2 if not row else -.9
        swatch(k, h, m, (x, y, z), x / 11.5)
        caption(x, NAMES[k], size=.24, y=y - .45, z=z - .88)

def luce_del_giorno():
    stage((0, -13, 2.5), (0, 0, 2.4), 48, "FFB45A", "3F55FF"); title("Luce del giorno", "La luce gira e cambia colore con le ore", 4.75)
    for i, (f, n, d) in enumerate((("alba", "Alba", "Ambra, dal basso"), ("mezzogiorno", "Mezzogiorno", "Chiara, dall'alto"), ("tramonto", "Tramonto", "Arancio, dal basso"), ("notte", "Notte", "Blu, dall'alto"))):
        x = (i - 1.5) * 2.75; watch("day_" + f, (x, .15 * abs(i - 1.5), 2.0), -x * 5, 8, 0, 1.03); caption(x, n, d, size=.32)

def movimento():
    stage((0, -12.2, 2.5), (0, 0, 2.4), 48); title("Eco, Fluido e always-on", "Pensata per consumare poco", 4.75, size=.62)
    for x, f, n, d, r in ((-3.7, F("silk", "digital"), "Eco", "Immagine ferma a riposo", 0), (0, "fluid_digital", "Fluido", "I colori scorrono con il polso", -32), (3.7, "aod_digital", "Always-on", "Solo contorni, anti burn-in", 0)):
        watch(f, (x, -.5 if x == 0 else .2, 2.05), -x * 5, 8, r, 1.12); caption(x, n, d)

def livelli():
    stage((0, -12, 2.7), (0, 0, 2.45), 48); title("Com'è fatta", "Cinque livelli, uno sopra l'altro", 4.75)
    rim = mat("rim", (.5, .4, .45, 1), .2, 1.)
    for i, (l, n) in enumerate((("light", "Luce e seta"), ("hands", "Lancette"), ("digits", "Cifre"), ("arcs", "Batteria e passi"), ("data", "Complicazioni"))):
        x = (i - 2) * 1.93 - .15; e = add("l", None, None, (x, .9 - .45 * i, 2.15), (90, 0, 42 - 1.1 * math.degrees(math.atan(x / 12)))); e.scale = (1.3,) * 3
        me = bpy.data.meshes.new("d"); v = [(.97 * math.cos(2 * math.pi * k / 128), .97 * math.sin(2 * math.pi * k / 128), 0) for k in range(128)]; me.from_pydata(v, [], [tuple(range(128))]); u = me.uv_layers.new()
        for q in me.loops: c = me.vertices[q.vertex_index].co; u.data[q.index].uv = (.5 + c.x / 1.94, .5 + c.y / 1.94)
        me.materials.append(screen("layer_" + l, True)); add("d", me, e)
        bpy.ops.mesh.primitive_torus_add(major_radius=1., minor_radius=.018, major_segments=128); r = bpy.context.object; r.parent = e; r.data.materials.append(rim); [setattr(p, "use_smooth", True) for p in r.data.polygons]
        caption(x, n, size=.25, y=-2)

def combinazioni(effect, name):
    stage((0, -14.5, 3.6), (0, 0, 3.25), 46, wall=5); title("Effetto " + name, "Sopra il layout Misto, sotto il Digitale", 6.15, 1.6, .66)
    caption(-4.85, "Analogico", size=.3, y=-1, z=1.2, dist=14.5); watch(F(effect, "analog"), (-4.85, -.2, 3.05), 12, 6, 0, 1.3, False)
    for r, (l, n) in enumerate((("mixed", "Misto"), ("digital", "Digitale"))):
        for i, (f, m) in enumerate(FONTS5):
            x = -2. + 1.78 * i; watch(F(effect, l, f), (x, 0 - .5 * r, 4.05 - 2.4 * r), -x * 2, 6, 0, .8, False); caption(x, m, size=.23, y=-.6 - .5 * r, z=2.86 - 2.4 * r, dist=14.5)

def telegram():
    """Verticale 4:5, da condividere: solo l'essenziale."""
    r = bpy.context.scene.render; r.resolution_x, r.resolution_y = 1440, 1800
    stage((0, -15, 5.3), (0, 0, 5.3), 56, wall=5, power=1.5)
    light((-7, 3.2, 6), (-3, 5, 8), 260, 3, ORANGE); light((7, 3.2, 6), (3, 5, 8), 260, 3, PINK)
    text("Luce", (0, 0, 9.35), 1.75, "title", emit=.75, depth=.08); text("Luce che accende fili di seta", (0, 0, 8.72), .44, "text", "FFE3EC", .8, .04)
    watch("rugiada_digital_solid_cyan", (-3.2, 1.6, 5.75), -20, 4, 0, 1.3); watch("silk_digital_tilt_lime", (3.2, 1.6, 5.75), 20, 4, 0, 1.3)
    watch(F("silk"), (0, -.6, 5.6), 0, 4, 0, 1.75)
    for i, (k, h, m, *_ ) in enumerate(PALETTES): swatch(k, h, m, ((i - 3) * .98, -1.6, 2.98), (i - 3) * .98 / 15, .62)
    for x, n, d in ((-2.75, "33 stili", "effetti, layout, font"), (0, "7 colori", "due luci ciascuno"), (2.75, "Modalità Eco", "ferma a riposo")):
        text(n, (x, -1.6, 1.88), .5, emit=.8, depth=.04); text(d, (x, -1.6, 1.5), .27, "text", "F2DCE5", .8, .03)
    text("Gratis su GitHub per Pixel Watch 5", (0, -1.6, .72), .39, "label", "FFB3CF", .85, .04)

def play():
    """Immagine in evidenza del Play Store, 1024x500."""
    r = bpy.context.scene.render; r.resolution_x, r.resolution_y = 1024, 500
    stage((0, -11.5, 2.5), (0, 0, 2.3), 50); text("Luce", (-3.15, 0, 1.95), 1.6, "title", emit=.75, depth=.08)
    watch(F("silk", "digital"), (4.3, 1.2, 2.2), 22, 6, 0, 1.15); watch(F("silk"), (1.45, -.6, 2.2), 6, 7, 0, 1.45)

SCENES = dict(play=play, telegram=telegram, hero=hero, effetti=effetti, layout=layout, font=font, palette=palette, luce_del_giorno=luce_del_giorno, movimento=movimento, livelli=livelli,
              combinazioni_niente=lambda: combinazioni("none", "Niente"), combinazioni_seta=lambda: combinazioni("silk", "Seta"), combinazioni_rugiada=lambda: combinazioni("rugiada", "Rugiada"))
for n, f in SCENES.items():
    if ONLY and n not in ONLY: continue
    reset(); f(); bpy.context.scene.render.filepath = str(OUT / f"{n}.png"); bpy.ops.render.render(write_still=True); print("FATTO", n, flush=True)
