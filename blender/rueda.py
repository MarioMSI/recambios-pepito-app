# La rueda de la portada, que se desmonta con el scroll.
# blender -b --factory-startup -P blender/rueda.py -- <salida> <d|m> [fotogramas]     PRUEBA=1 baja tamaño y muestras.
# El eje de la rueda es Y. La cara que ve el cliente mira a -Y. Se puede cortar y sigue por donde iba.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
AQUI = os.path.dirname(os.path.abspath(__file__)); LETRA = os.path.join(AQUI, 'unbounded.ttf')
salida, modo = args[0], args[1]; lista = [int(x) for x in args[2].split(',')] if len(args) > 2 else None
prueba, movil, N = bool(os.environ.get('PRUEBA')), modo == 'm', 120
limpiar(); random.seed(4)
motor(*((720, 1280) if movil else (1600, 900)), 24 if prueba else 72, True, .1); C.scene.render.resolution_percentage = 45 if prueba else 100

goma = mat('goma', '#17181A', .62, relieve=.12, escala=90); goma2 = mat('goma2', '#2B2C2F', .5)
llanta = mat('llanta', '#C9CDD2', .2, 1); llanta2 = mat('llanta2', '#33363B', .34, .9)
acero = mat('acero', '#B4B8BE', .24, 1); oscuro = mat('oscuro', '#3A3D42', .45, .9); fundido = mat('fundido', '#4B4E53', .7, .7, relieve=.25, escala=60)
rojo = mat('rojo', '#D4200F', .28, capa=1); blanco = mat('blanco', '#F4F1EA', .5); cromo = mat('cromo', '#E9ECF0', .06, 1)
ferodo = mat('ferodo', '#4A3A33', .95, relieve=.6, escala=140, var=.3); negro = mat('negro', '#141518', .4); zinc = mat('zinc', '#C8B26A', .3, 1)

disco_m = cepillado(mat('disco', '#C2C6CB', .26, 1))

# ---------- rueda (neumático y llanta) ----------
rueda = vacio('rueda')
P = [(-.19, .70), (-.225, .725), (-.252, .79), (-.258, .86), (-.246, .925), (-.222, .965), (-.196, .985), (-.15, .996), (-.146, .966), (-.122, .966), (-.118, 1.0), (-.055, 1.003), (-.051, .97), (-.024, .97), (-.02, 1.004)]
P = P + [(-y, r) for y, r in reversed(P)]; hombro = {5, 6, 7, len(P) - 6, len(P) - 7, len(P) - 8}; taco = {10, 11, len(P) - 11, len(P) - 12}
def dibujo(i, j, r):
    if i in hombro and j % 8 < 2: return r - .024
    if i in taco and (j + 4) % 8 < 1: return r - .02
    return r
torno(P, goma, rueda, n=480, f=dibujo)
for r in (.765, .905): torno([(-.2535 if r < .8 else -.2505, r - .004), (-.262 if r < .8 else -.257, r), (-.2535 if r < .8 else -.2505, r + .004)], goma2, rueda, n=200)
def arco(t, centro, r, tam, paso_):
    for k, ch in enumerate(t):
        a = math.radians(centro + (len(t) - 1) * paso_ / 2 - k * paso_)
        if ch != ' ': texto(ch, LETRA, tam, blanco if centro == 90 else goma2, rueda, (r * math.cos(a), -.259, r * math.sin(a)), (90, -(math.degrees(a) - 90), 0), .003)
arco('PEPITO', 90, .815, .082, 6.6); arco('205 45 R16', 270, .815, .055, 4.6)
torno([(-.225, .712), (-.243, .705), (-.243, .688), (-.215, .672), (-.12, .655), (-.02, .61), (.1, .61), (.19, .66), (.235, .69), (.235, .712), (.2, .70), (.1, .635), (-.02, .635), (-.12, .69), (-.2, .70)], llanta, rueda, n=200, cerrar=True)
vent = []
for k in range(5):
    c = 90 + 72 * k; vent += [sector(.235, .60, c - 27.5, c - 4.2, 10, 3), sector(.235, .60, c + 4.2, c + 27.5, 10, 3)]
cara([circ(0, 0, .672, 160)] + vent, .075, llanta, rueda, -.165, .014)
cara([circ(0, 0, .662, 160)] + vent, .05, llanta2, rueda, -.115, .006)
torno([(-.2, .0001), (-.2, .105), (-.21, .115), (-.21, .15), (-.2, .165), (-.17, .19), (-.1, .2)], llanta, rueda, n=120)
eje(.098, .02, negro, rueda, 0, -.206, 0, 80); texto('P', LETRA, .115, blanco, rueda, (0, -.219, 0), (90, 0, 0), .003)
for k in range(5):
    a = math.radians(54 + 72 * k); x, z = .175 * math.cos(a), .175 * math.sin(a); eje(.03, .02, negro, rueda, x, -.203, z, 30, .004); eje(.02, .035, cromo, rueda, x, -.208, z, 6, .004)
eje(.012, .07, negro, rueda, .47, -.215, -.43, 16, .003)

# ---------- disco ----------
disco = vacio('disco'); tal = []
for k in range(12):
    for j in range(5): a = math.radians(30 * k + 7 * j); r = .30 + .05 * j; tal.append(circ(r * math.cos(a), r * math.sin(a), .0115, 16))
for y in (-.026, .026): cara([circ(0, 0, .55, 200), circ(0, 0, .245, 90)] + tal, .022, disco_m, disco, y, .003)
for k in range(48): a = 360 * k / 48; v = vacio('v', disco, (0, 0, 0), (0, a, 0)); caja(.24, .034, .012, oscuro, v, (.41, 0, 0), bisel=0)
torno([(.03, .25), (-.09, .235), (-.105, .22), (-.105, .085), (-.09, .082), (.0, .082)], oscuro, disco, n=140)
for k in range(5): a = math.radians(54 + 72 * k); eje(.021, .012, negro, disco, .155 * math.cos(a), -.103, .155 * math.sin(a), 30, .002)

# ---------- pinza y pastillas, a la derecha del disco ----------
pinza = vacio('pinza'); A0, A1 = -34, 34
for y, s in ((-.105, -1), (.105, 1)): cara([sector(.33, .64, A0, A1, 16, 3)], .085, rojo, pinza, y, .022)
for a0, a1 in ((A0 + 1, -13), (13, A1 - 1)): cara([sector(.575, .655, a0, a1, 10, 2)], .25, rojo, pinza, 0, .016)
for a in (-24, 24): t = math.radians(a); eje(.03, .03, zinc, pinza, .60 * math.cos(t), -.152, .60 * math.sin(t), 6, .004); eje(.03, .03, zinc, pinza, .60 * math.cos(t), .152, .60 * math.sin(t), 6, .004)
for a in (-15, 15): t = math.radians(a); eje(.062, .04, oscuro, pinza, .45 * math.cos(t), .055, .45 * math.sin(t), 50, .006); eje(.07, .02, rojo, pinza, .45 * math.cos(t), -.15, .45 * math.sin(t), 50, .008)
texto('PEPITO', LETRA, .073, blanco, pinza, (.555, -.151, 0), (90, 90, 0), .003)
past = [vacio('p1'), vacio('p2')]
for p, s in zip(past, (-1, 1)):
    cara([sector(.335, .545, -25, 25, 14, 2)], .016, negro, p, .072 * s, .003)
    cara([sector(.35, .53, -23, -1, 10, 2)], .026, ferodo, p, .053 * s, .004); cara([sector(.35, .53, 1, 23, 10, 2)], .026, ferodo, p, .053 * s, .004)
    for a in (-27, 27): t = math.radians(a); caja(.05, .014, .035, negro, p, (.44 * math.cos(t), .072 * s, .44 * math.sin(t)), (0, -a, 0), .004)

# ---------- buje y mangueta ----------
buje = vacio('buje')
torno([(-.02, .0001), (-.09, .03), (-.09, .075), (.0, .078), (.0, .215), (.035, .215), (.045, .13), (.16, .13), (.17, .0001)], acero, buje, n=120)
for k in range(5): a = math.radians(54 + 72 * k); eje(.017, .15, zinc, buje, .155 * math.cos(a), -.06, .155 * math.sin(a), 20, .003)
eje(.045, .05, zinc, buje, 0, -.095, 0, 6, .005)
cara([chaikin([(-.24, -.16), (.1, -.36), (.27, -.06), (.17, .22), (.07, .5), (-.09, .5), (-.17, .2)], 3), circ(0, 0, .1, 40)], .1, fundido, buje, .2, .025)
eje(.17, .12, fundido, buje, 0, .2, 0, 70, .02)
cara([sector(.09, .60, 42, 318, 60, 1)], .012, mat('chapa', '#8D939B', .42, .9), buje, .1, .004)  # chapa guardapolvo, sin ella se ve el fondo entre los radios

# ---------- amortiguador ----------
amor = vacio('amor'); e = vacio('e', amor, (-.01, .36, .28), (-5, 0, 0))
cil(.075, .72, negro, e, (0, 0, .28), bisel=.01); cil(.082, .05, acero, e, (0, 0, .64), bisel=.008); cil(.026, .95, cromo, e, (0, 0, 1.05), bisel=.004); caja(.13, .15, .26, fundido, e, (0, -.05, .02), bisel=.02)
for z in (-.03, .08): cil(.018, .19, zinc, e, (0, -.05, z), (0, 90, 0), 6, .003)
torno_plato = lambda z, r: cil(r, .022, negro, e, (0, 0, z), bisel=.008)
torno_plato(.42, .2); torno_plato(1.42, .19); cil(.12, .09, goma2, e, (0, 0, 1.47), bisel=.02); cil(.2, .02, acero, e, (0, 0, 1.52), bisel=.005); cil(.022, .1, zinc, e, (0, 0, 1.57), v=6, bisel=.003)
for a in (0, 120, 240): t = math.radians(a); cil(.012, .08, zinc, e, (.155 * math.cos(t), .155 * math.sin(t), 1.56), v=16, bisel=.002)
cil(.05, .16, goma2, e, (0, 0, .8), bisel=.02)
cu = D.curves.new('muelle', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .024; cu.bevel_resolution = 6; sp = cu.splines.new('POLY'); V = 5.6; n = 420; sp.points.add(n - 1)
for k in range(n):
    t = k / (n - 1); a = 2 * math.pi * V * t; z = .455 + .935 * (.04 * min(1, t / .1) + .92 * t + .04 * max(0, (t - .9) / .1)); sp.points[k].co = (.162 * math.cos(a), .162 * math.sin(a), z, 1)
poner(D.objects.new('muelle', cu), rojo, e)

# ---------- luz de estudio ----------
mundo('#F3F5F8', .5)
area((-4.2, -4.6, 3.4), (0, 0, .2), 3.2, 3.2, 420, '#FFFFFF'); area((4.6, -3.2, 1.2), (0, 0, 0), 1.2, 4, 240, '#FFF6E6'); area((0, -.5, 5.2), (0, 0, 0), 5, 2.2, 260, '#FFFFFF'); area((2.5, 4.5, 2.2), (0, 0, .3), 3, 3, 330, '#FFF1D2'); area((-1.5, -6, -2.6), (0, 0, 0), 4, 1, 70, '#FFC21A')

# ---------- guion ----------
cam = camara(50); cam.data.sensor_fit = 'VERTICAL' if movil else 'HORIZONTAL'; cam.data.clip_start = .05
# separación de cada pieza sobre el eje: (fotograma, desplazamiento en y)
Y = {'rueda': [(0, 0), (12, 0), (42, -2.3), (50, -2.4), (62, -7), (96, -7), (116, 0), (119, 0)],
     'disco': [(0, 0), (12, 0), (42, -1.05), (66, -1.05), (80, -5.5), (97, -5.5), (115, 0), (119, 0)],
     'pinza': [(0, 0), (14, 0), (42, -.1), (84, -.1), (94, -4.5), (97, -4.5), (114, 0), (119, 0)],
     'amor': [(0, 0), (12, 0), (42, 1.45), (98, 1.45), (114, 0), (119, 0)]}
Y['buje'] = [(0, 0), (12, 0), (42, .75), (80, .75), (93, -4.2), (97, -4.2), (114, 0), (119, 0)]
# En escritorio el texto va a la izquierda, así que buje y amortiguador se apartan mientras no les toca.
X = {'buje': [(0, 0), (119, 0)], 'amor': [(0, 0), (119, 0)]}; ABRE = [(0, 0), (20, 0), (44, 1), (84, 1), (92, 1), (112, 0), (119, 0)]
if not movil:
    Y['buje'] = [(0, 0), (12, 0), (42, .75), (97, .75), (114, 0), (119, 0)]
    X = {'buje': [(0, 0), (46, 0), (57, -4), (98, -4), (114, 0), (119, 0)], 'amor': [(0, 0), (46, 0), (57, -4), (82, -4), (93, 0), (119, 0)]}
    ABRE = [(0, 0), (20, 0), (44, 1), (47, 1), (56, 0), (64, 0), (77, 1), (92, 1), (112, 0), (119, 0)]
# cámara: posición, punto al que mira y desplazamiento del encuadre (x, y)
if movil:
    cam.data.lens = 60
    K = [(0, (-3.2, -7.9, 1.2, 0, .1, .1, 0, -.13)), (12, (-3.6, -7.7, 1.3, 0, .1, .1, 0, -.13)), (44, (-12.2, -8.2, 3.6, 0, -.45, .2, 0, -.1)), (60, (-3.9, -4.4, .9, 0, -1.05, 0, 0, -.16)), (80, (-2.4, -4.3, .9, .3, -.1, 0, 0, -.16)), (96, (-5, -4.8, 1.5, 0, 1.8, 1.05, 0, -.14)), (119, (0, -9.4, 0, 0, 0, 0, 0, 0))]
else:
    K = [(0, (-2.7, -5.6, .95, 0, .1, .22, -.2, 0)), (12, (-3.1, -5.4, 1.1, 0, .1, .22, -.2, 0)), (44, (-6.7, -3.7, 1.7, 0, -.35, .15, 0, 0)), (60, (-2.5, -3.2, .6, 0, -1.05, 0, -.24, 0)), (80, (-1.5, -2.7, .65, .42, -.1, 0, -.24, 0)), (96, (-3.1, -2.7, 1.3, 0, 1.8, 1.05, -.24, 0)), (119, (0, -6.6, 0, 0, 0, 0, 0, 0))]
def F(f):
    for n, o in (('rueda', rueda), ('disco', disco), ('pinza', pinza), ('buje', buje), ('amor', amor)): o.location.y = claves(Y[n], f)
    buje.location.x, amor.location.x = claves(X['buje'], f), claves(X['amor'], f); abre = claves(ABRE, f)
    for p, s in zip(past, (-1, 1)): p.location = (-.5 * abre, pinza.location.y + s * .1 * abre, 0)  # salen por la boca de la pinza, como en un coche
    pinza.location.x = 0; g = claves([(0, -24), (44, 24), (96, 24), (119, 0)], f); rueda.rotation_euler.y = math.radians(g); disco.rotation_euler.y = math.radians(claves([(0, 0), (44, 20), (72, 70), (96, 70), (119, 0)], f))
    v = spline(K, f); mirar(cam, v[:3], v[3:6]); cam.data.shift_x, cam.data.shift_y = v[6], v[7]
lanzar(F, N, salida, lista)
