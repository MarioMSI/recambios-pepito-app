# Utilidades para todas las escenas. Uso: blender -b --factory-startup -P escena.py -- <salida> <modo> [fotogramas]
import bpy, sys, os, math, random
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
C = bpy.context; D = bpy.data

def limpiar():
    for o in list(D.objects): D.objects.remove(o, do_unlink=True)
    for col in (D.meshes, D.materials, D.lights, D.cameras, D.curves):
        for x in list(col): col.remove(x)

def motor(w, h, muestras=96, alfa=False, exposicion=0, look='AgX - Medium High Contrast', transform='AgX'):
    s = C.scene; s.render.engine = 'CYCLES'
    p = C.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    c = s.cycles; c.device = 'GPU'; c.samples = muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    try: c.denoising_use_gpu = True
    except Exception: pass
    c.max_bounces = 8; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 6; c.caustics_reflective = False; c.caustics_refractive = False
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.film_transparent = alfa; r.use_persistent_data = True
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA' if alfa else 'RGB'; r.image_settings.compression = 15
    s.view_settings.view_transform = transform
    try: s.view_settings.look = look
    except Exception as e: print('look', e)
    s.view_settings.exposure = exposicion

def rgb(h, a=1):
    h = h.lstrip('#'); v = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v) + (a,)

def mat(nombre, color='#888888', rug=.5, metal=0, emis=None, fuerza=0, trans=0, ior=1.45, capa=0, relieve=0, escala=200, var=0, brillo=0):
    m = D.materials.new(nombre)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs
    i['Base Color'].default_value = rgb(color); i['Roughness'].default_value = rug; i['Metallic'].default_value = metal
    i['Transmission Weight'].default_value = trans; i['IOR'].default_value = ior; i['Coat Weight'].default_value = capa; i['Coat Roughness'].default_value = .08
    if brillo: i['Sheen Weight'].default_value = brillo
    if emis: i['Emission Color'].default_value = rgb(emis); i['Emission Strength'].default_value = fuerza
    if relieve or var:
        co = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = 6
        nt.links.new(co.outputs['Object'], n.inputs['Vector'])
        if relieve:
            bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = relieve; bu.inputs['Distance'].default_value = .02
            nt.links.new(n.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], i['Normal'])
        if var:
            r = nt.nodes.new('ShaderNodeValToRGB'); c = rgb(color)
            r.color_ramp.elements[0].color = tuple(x * (1 - var) for x in c[:3]) + (1,); r.color_ramp.elements[1].color = tuple(min(1, x * (1 + var)) for x in c[:3]) + (1,)
            r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
            nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], i['Base Color'])
    return m

def imagen(nombre, ruta, fuerza=1.0, rug=.6, emite=True):
    m = D.materials.new(nombre)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(os.path.abspath(ruta)); t.extension = 'EXTEND'
    b.inputs['Roughness'].default_value = rug
    if emite:
        b.inputs['Base Color'].default_value = (0, 0, 0, 1); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = fuerza
    else: nt.links.new(t.outputs[0], b.inputs['Base Color'])
    return m

def poner(o, m=None, padre=None, pos=None, rot=None, esc=None, suave=False):
    if o.name not in C.scene.collection.all_objects: C.scene.collection.objects.link(o)
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if padre: o.parent = padre
    if pos is not None: o.location = pos
    if rot is not None: o.rotation_euler = [math.radians(a) for a in rot]
    if esc is not None: o.scale = esc
    if suave and o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
    return o

def vacio(nombre='v', padre=None, pos=(0, 0, 0), rot=(0, 0, 0)):
    return poner(D.objects.new(nombre, None), None, padre, pos, rot)

def _malla(op, **k):
    op(**k); return C.active_object

def caja(x, y, z, m, padre=None, pos=(0, 0, 0), rot=(0, 0, 0), bisel=.02, seg=3):
    o = _malla(bpy.ops.mesh.primitive_cube_add, size=1); o.scale = (x, y, z); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bisel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = min(bisel, x * .49, y * .49, z * .49); b.segments = seg; b.limit_method = 'ANGLE'
        for p in o.data.polygons: p.use_smooth = True
        w = o.modifiers.new('w', 'WEIGHTED_NORMAL')
    return poner(o, m, padre, pos, rot)

def cil(r, h, m, padre=None, pos=(0, 0, 0), rot=(0, 0, 0), v=64, bisel=.01, r2=None):
    if r2 is None: o = _malla(bpy.ops.mesh.primitive_cylinder_add, radius=r, depth=h, vertices=v)
    else: o = _malla(bpy.ops.mesh.primitive_cone_add, radius1=r, radius2=r2, depth=h, vertices=v)
    for p in o.data.polygons: p.use_smooth = True
    if bisel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bisel; b.segments = 3; b.limit_method = 'ANGLE'
        o.modifiers.new('w', 'WEIGHTED_NORMAL')
    return poner(o, m, padre, pos, rot)

def esfera(r, m, padre=None, pos=(0, 0, 0), esc=None, seg=48):
    o = _malla(bpy.ops.mesh.primitive_uv_sphere_add, radius=r, segments=seg, ring_count=seg // 2)
    return poner(o, m, padre, pos, None, esc, True)

def circ(cx, cy, r, n=48): return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
def rect(cx, cy, w, h, r, n=12):
    P = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); P.append((cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (h / 2 - r) + r * math.sin(a)))
    return P

def placa(perfiles, grosor, m, padre=None, pos=(0, 0, 0), rot=(0, 0, 0), bisel=.015):
    """Primer perfil, contorno. Los demás, agujeros. Se extruye en Z."""
    c = D.curves.new('placa', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(grosor / 2 - bisel, .001); c.bevel_depth = bisel; c.bevel_resolution = 2; c.offset = -bisel
    for P in perfiles:
        s = c.splines.new('POLY'); s.points.add(len(P) - 1); s.use_cyclic_u = True
        for p, q in zip(s.points, P): p.co = (q[0], q[1], 0, 1)
    return poner(D.objects.new('placa', c), m, padre, pos, rot)

def texto(t, fuente, tam, m, padre=None, pos=(0, 0, 0), rot=(0, 0, 0), extr=.02, bisel=0, alin='CENTER'):
    c = D.curves.new('texto', 'FONT'); c.body = t; c.size = tam; c.extrude = extr; c.bevel_depth = bisel; c.bevel_resolution = 4; c.align_x = alin; c.align_y = 'CENTER'
    if fuente: c.font = D.fonts.load(os.path.abspath(fuente))
    return poner(D.objects.new('texto', c), m, padre, pos, rot)

def area(pos, hacia, w, h, pot, color='#ffffff', visible=False):
    l = D.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = w; l.size_y = h; l.energy = pot; l.color = rgb(color)[:3]
    o = poner(D.objects.new('a', l), None, None, pos); o.rotation_euler = (Vector(hacia) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = visible
    return o
def punto(pos, pot, color='#ffffff', r=.05, padre=None):
    l = D.lights.new('p', 'POINT'); l.energy = pot; l.color = rgb(color)[:3]; l.shadow_soft_size = r
    return poner(D.objects.new('p', l), None, padre, pos)
def sol(rot, pot, color='#ffffff', ang=2):
    l = D.lights.new('s', 'SUN'); l.energy = pot; l.color = rgb(color)[:3]; l.angle = math.radians(ang)
    return poner(D.objects.new('s', l), None, None, (0, 0, 10), rot)
def mundo(color='#ffffff', fuerza=1):
    w = D.worlds.new('w'); C.scene.world = w
    try: w.use_nodes = True
    except Exception: pass
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = rgb(color); b.inputs[1].default_value = fuerza
    return w

def camara(mm=50):
    c = D.cameras.new('cam'); c.lens = mm; c.sensor_fit = 'AUTO'; o = poner(D.objects.new('cam', c)); C.scene.camera = o; return o
def mirar(cam, pos, a, giro=0):
    cam.location = pos; q = (Vector(a) - Vector(pos)).to_track_quat('-Z', 'Y'); cam.rotation_euler = q.to_euler()
    if giro: cam.rotation_euler.rotate_axis('Z', math.radians(giro))

def suave(a, b, x):
    x = max(0, min(1, (x - a) / (b - a))); return x * x * x * (x * (6 * x - 15) + 10)
def mez(a, b, t): return a + (b - a) * t
def mezv(a, b, t): return tuple(mez(x, y, t) for x, y in zip(a, b))
def claves(K, f):
    """K = [(fotograma, valor o tupla)], con entrada y salida suaves entre claves."""
    if f <= K[0][0]: return K[0][1]
    for (f0, v0), (f1, v1) in zip(K, K[1:]):
        if f <= f1:
            t = suave(0, 1, (f - f0) / (f1 - f0)); return mezv(v0, v1, t) if isinstance(v0, tuple) else mez(v0, v1, t)
    return K[-1][1]
def spline(K, f):
    """Camino continuo (Catmull-Rom) para que la cámara no se pare en cada punto."""
    fs = [k[0] for k in K]; f = max(fs[0], min(fs[-1], f)); i = max(j for j in range(len(K) - 1) if fs[j] <= f); t = (f - fs[i]) / (fs[i + 1] - fs[i])
    p = [K[max(0, min(len(K) - 1, j))][1] for j in (i - 1, i, i + 1, i + 2)]
    return tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*p))

def lanzar(fotograma, total, salida, lista=None):
    """Salta los fotogramas que ya existen, así se puede cortar y seguir."""
    os.makedirs(salida, exist_ok=True)
    for f in (lista if lista else range(total)):
        r = os.path.join(os.path.abspath(salida), f'{f:03d}.png')
        if not lista and os.path.exists(r): continue
        fotograma(f); C.view_layer.update(); C.scene.render.filepath = r; bpy.ops.render.render(write_still=True)

def cepillado(m):
    """Brillo circular del disco mecanizado."""
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTangent'); t.direction_type = 'RADIAL'; t.axis = 'Z'
    b.inputs['Anisotropic'].default_value = .8; nt.links.new(t.outputs[0], b.inputs['Tangent']); return m

def torno(perfil, m, padre=None, pos=(0, 0, 0), n=180, f=None, cerrar=False):
    """Revoluciona [(y, r)] alrededor de Y. f(i, j, r) permite tallar dibujos según el ángulo."""
    V, F, k = [], [], len(perfil)
    for j in range(n):
        a = 2 * math.pi * j / n
        for i, (y, r) in enumerate(perfil):
            r = f(i, j, r) if f else r; V.append((r * math.cos(a), y, r * math.sin(a)))
    for j in range(n):
        q = (j + 1) % n
        for i in range(k if cerrar else k - 1):
            s = (i + 1) % k; F.append((j * k + i, j * k + s, q * k + s, q * k + i))
    me = D.meshes.new('torno'); me.from_pydata(V, [], F); me.update()
    o = poner(D.objects.new('torno', me), m, padre, pos, suave=True)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    me.set_sharp_from_angle(angle=math.radians(35)); return o

def chaikin(P, n=3):
    for _ in range(n):
        Q = []
        for a, b in zip(P, P[1:] + P[:1]): Q += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        P = Q
    return P
def sector(r0, r1, a0, a1, n=14, red=2):
    A = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    return chaikin([(r1 * math.cos(a), r1 * math.sin(a)) for a in A] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in reversed(A)], red)
def cara(perfiles, grosor, m, padre, y, bisel=.012): return placa(perfiles, grosor, m, padre, (0, y, 0), (90, 0, 0), bisel)
def eje(r, h, m, padre, x, y, z, v=40, bisel=.006, r2=None): return cil(r, h, m, padre, (x, y, z), (90, 0, 0), v, bisel, r2)
