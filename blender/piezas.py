# Fotos de producto de la tienda, una por referencia. Fondo transparente.
# blender -b --factory-startup -P blender/piezas.py -- <salida> [REF,REF]     PRUEBA=1 baja tamaño y muestras.
# Las etiquetas son de Pepito. No se copian los logotipos de los fabricantes.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
LETRA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'unbounded.ttf')
salida = args[0]; pedidas = args[1].split(',') if len(args) > 1 else None; prueba = bool(os.environ.get('PRUEBA'))

def materiales():
    global goma, negro, gris, acero, cromo, oscuro, rojo, amarillo, blanco, zinc, papel, carbon, ferodo, vidrio, laton, disco_m, tinta, crema, laca
    goma = mat('goma', '#17181A', .6, relieve=.1, escala=90); negro = mat('negro', '#1B1C1F', .38); gris = mat('gris', '#4A4D52', .45); tinta = mat('tinta', '#111113', .5)
    acero = mat('acero', '#B4B8BE', .24, 1); cromo = mat('cromo', '#E9ECF0', .06, 1); oscuro = mat('oscuro', '#3A3D42', .42, .9); zinc = mat('zinc', '#C8B26A', .3, 1)
    rojo = mat('rojo', '#D4200F', .28, capa=1); amarillo = mat('amarillo', '#FFC21A', .45); blanco = mat('blanco', '#F4F1EA', .3, capa=.5); crema = mat('crema', '#EAD9A8', .8); laca = mat('laca', '#1A1B1E', .16, capa=1)
    papel = mat('papel', '#E3C987', .85, relieve=.15, escala=160); carbon = mat('carbon', '#2A2C30', .9, relieve=.4, escala=220); ferodo = mat('ferodo', '#4A3A33', .95, relieve=.6, escala=140, var=.3)
    vidrio = mat('vidrio', '#FFFFFF', .02, trans=1, ior=1.45); laton = mat('laton', '#C79A45', .25, 1); disco_m = cepillado(mat('disco', '#C2C6CB', .26, 1))

def letrero(t, tam, m, p, x, y, z, rot=(90, 0, 0), alin='CENTER'): return texto(t, LETRA, tam, m, p, (x, y, z), rot, .003, 0, alin)
def alrededor(t, r, z, tam, m, p, centro=-113, paso=None):
    """Texto pegado a un cilindro vertical."""
    for k, ch in enumerate(t):
        q = centro + (k - (len(t) - 1) / 2) * (paso or math.degrees(tam * .86 / r)); a = math.radians(q)
        if ch != ' ': texto(ch, LETRA, tam, m, p, (r * math.cos(a), r * math.sin(a), z), (90, 0, q + 90), .003)
def en_pie(p=None, pos=(0, 0, 0)): return vacio('t', p, pos, (90, 0, 0))  # torno() gira sobre Y y aquí se pone vertical
def vuelta(perfil, m, p=None, pos=(0, 0, 0), n=140, f=None, cerrar=False): return torno(perfil, m, en_pie(p, pos), n=n, f=f, cerrar=cerrar)

def bateria(cap, sub, w=1.8):
    caja(w, 1.05, 1.12, negro, pos=(0, 0, .56), bisel=.05); caja(w + .06, 1.11, .2, gris, pos=(0, 0, 1.2), bisel=.04); caja(w * .72, .5, .07, negro, pos=(0, .12, 1.32), bisel=.03)
    for x, m in ((-w * .38, rojo), (w * .38, tinta)): cil(.13, .06, m, pos=(x, -.3, 1.33), bisel=.015); cil(.085, .17, acero, pos=(x, -.3, 1.42), bisel=.012, r2=.075)
    for s in (-1, 1): caja(.09, .09, .22, negro, pos=(s * w * .43, .1, 1.38), bisel=.03)
    caja(w * .86, .09, .08, negro, pos=(0, .1, 1.5), bisel=.03)
    for k in range(9): caja(.035, .03, .16, negro, pos=(-w * .44 + k * w * .11, -.53, .12), bisel=.008)
    caja(w * .86, .02, .66, amarillo, pos=(0, -.525, .65), bisel=.008); letrero('PEPITO', .13, tinta, None, -w * .38, -.54, .87, alin='LEFT'); letrero(cap, .3, tinta, None, -w * .38, -.54, .6, alin='LEFT'); letrero(sub, .085, tinta, None, -w * .38, -.54, .4, alin='LEFT')

def pastillas(esc=1, ceramica=False):
    for k, (x, y, g, gi) in enumerate(((-.36, .16, 8, 0), (.36, .3, -14, 0), (-.05, -.36, 14, 180))):
        p = vacio('p', None, (x * esc, y * esc, 0), (0, 0, g + gi)); q = vacio('q', p, (0, 0, -.33 * esc)); q.scale = (esc,) * 3
        S = lambda r0, r1, a: sector(r0, r1, 90 - a, 90 + a, 14, 2)
        cara([S(.42, .92, 31)], .05, negro, q, 0, .01)
        for c in (-15.5, 15.5): cara([sector(.46, .88, 90 + c - 13.5, 90 + c + 13.5, 10, 2)], .11, ferodo, q, -.08, .014)
        for s in (-1, 1): a = math.radians(90 + s * 33); caja(.12, .045, .1, negro, q, (.62 * math.cos(a), 0, .62 * math.sin(a)), (0, -s * 33, 0), .01)
        letrero('PEPITO', .085, amarillo, q, 0, .029, .68, (90, 0, 180))

def disco(p, R=1.0, ranuras=False):
    T = []
    if ranuras: T = [[(r * math.cos(a) + d * math.sin(a), r * math.sin(a) - d * math.cos(a)) for r, d in ((.6, -.012), (.92, -.012), (.92, .012), (.6, .012))] for a in (math.radians(60 * k) for k in range(6))]
    else: T = [circ(r * math.cos(a), r * math.sin(a), .02, 16) for k in range(12) for j in range(5) for a, r in ((math.radians(30 * k + 7 * j), .56 + .085 * j),)]
    g = vacio('g', p); g.scale = (R,) * 3
    for y in (-.045, .045): cara([circ(0, 0, 1, 200), circ(0, 0, .45, 90)] + T, .036, disco_m, g, y, .005)
    for k in range(48): v = vacio('v', g, (0, 0, 0), (0, 7.5 * k, 0)); caja(.44, .056, .02, oscuro, v, (.75, 0, 0), bisel=0)
    torno([(.05, .46), (-.16, .43), (-.19, .40), (-.19, .16), (-.16, .155), (0, .155)], oscuro, g, n=140)
    for k in range(5): a = math.radians(54 + 72 * k); eje(.038, .02, negro, g, .28 * math.cos(a), -.188, .28 * math.sin(a), 30, .003)
def discos(R=1.0, ranuras=False):
    disco(vacio('a', None, (.42, .5, R), (0, 0, -20)), R, ranuras); disco(vacio('b', None, (-.42, -.28, R), (0, 20, -20)), R, ranuras)

def garrafa(m, t):
    P = chaikin([(-.72, 0), (.72, 0), (.72, 1.35), (.5, 1.78), (.05, 1.86), (-.72, 1.86)], 3); H = chaikin([(-.52, 1.2), (.12, 1.42), (.12, 1.66), (-.5, 1.68)], 3)
    placa([P, H], .62, m, None, (0, 0, 0), (90, 0, 0), .07); cil(.17, .12, m, pos=(.36, 0, 1.84), bisel=.02); cil(.2, .2, rojo, pos=(.36, 0, 1.96), bisel=.02)
    for k in range(24): a = 2 * math.pi * k / 24; caja(.02, .02, .16, rojo, pos=(.36 + .2 * math.cos(a), .2 * math.sin(a), 1.96), rot=(0, 0, math.degrees(a)), bisel=.005)
    placa([rect(0, .62, 1.16, .9, .07)], .02, amarillo, None, (0, -.315, 0), (90, 0, 0), .004)
    letrero('PEPITO', .13, tinta, None, -.48, -.33, .93, alin='LEFT'); letrero(t, .235, tinta, None, -.48, -.33, .65, alin='LEFT'); letrero('SINTÉTICO  5 L', .08, tinta, None, -.48, -.33, .4, alin='LEFT')
def botella(t):
    vuelta([(0, .0001), (0, .36), (.03, .4), (1.05, .4), (1.2, .36), (1.38, .17), (1.5, .16), (1.5, .0001)], blanco); cil(.19, .2, rojo, pos=(0, 0, 1.56), bisel=.02)
    vuelta([(.22, .402), (.22, .408), (.92, .408), (.92, .402)], amarillo); alrededor('PEPITO', .41, .78, .09, tinta, None); alrededor(t, .41, .56, .17, tinta, None); alrededor('LÍQUIDO DE FRENOS', .41, .36, .045, tinta, None)

def filtro_rosca():
    vuelta([(0, .0001), (0, .4), (.03, .47), (.1, .5), (1.05, .5), (1.2, .46), (1.25, .38), (1.25, .0001)], laca, f=lambda i, j, r: r - (.018 if i in (4, 5) and False else 0))
    for k in range(20): a = 2 * math.pi * k / 20; cil(.03, .28, laca, pos=(.485 * math.cos(a), .485 * math.sin(a), 1.02), v=16, bisel=.01)
    vuelta([(-.03, .3), (-.03, .44), (.02, .46), (.02, .3)], goma, cerrar=True)
    vuelta([(.2, .501), (.2, .508), (.78, .508), (.78, .501)], amarillo); alrededor('PEPITO', .51, .6, .15, tinta, None); alrededor('FILTRO DE ACEITE', .51, .36, .06, tinta, None)
def pliegues(r0, r1, h, m, n=52, z=0): vuelta([(z, r1), (z + h, r1)], m, n=n * 4, f=lambda i, j, r: r0 + (r1 - r0) * abs((j % 4) - 2) / 2)
def filtro_cartucho():
    pliegues(.36, .5, 1.1, papel, z=.06); vuelta([(.06, .2), (1.16, .2)], oscuro)
    for z in (0, 1.13): vuelta([(z, .19), (z, .52), (z + .08, .52), (z + .08, .19)], goma, cerrar=True)
def filtro_panel(marco, tela, w=1.9, h=1.3):
    p = vacio('p', None, (0, 0, .75), (62, 0, 0))
    for y in (-h / 2, h / 2): caja(w + .16, .1, .3, marco, p, (0, y, 0), bisel=.03)
    for x in (-w / 2, w / 2): caja(.1, h, .3, marco, p, (x, 0, 0), bisel=.03)
    n = 34; V, F = [], []
    for k in range(n * 2 + 1): x = -w / 2 + w * k / (2 * n); z = .11 if k % 2 else -.1; V += [(x, -h / 2, z), (x, h / 2, z)]
    for k in range(n * 2): F.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    me = D.meshes.new('pl'); me.from_pydata(V, [], F); poner(D.objects.new('pl', me), tela, p)
    for y in (-.22, .22): caja(w, .03, .02, marco, p, (0, y, .115), bisel=.005)
def filtro_gasoil():
    vuelta([(0, .0001), (0, .3), (.06, .42), (.12, .44), (1.0, .44), (1.06, .42), (1.12, .3), (1.12, .0001)], acero)
    for x in (-.17, .17): cil(.055, .34, cromo, pos=(x, 0, 1.26), bisel=.01); cil(.07, .04, cromo, pos=(x, 0, 1.36), bisel=.012)
    cil(.06, .16, tinta, pos=(0, 0, -.06), v=6, bisel=.01); vuelta([(.25, .441), (.25, .448), (.85, .448), (.85, .441)], amarillo); alrededor('PEPITO', .45, .66, .13, tinta, None); alrededor('DIÉSEL', .45, .42, .1, tinta, None)

def bujia(p, punta):
    vuelta([(1.62, .0001), (1.62, .06), (1.56, .075), (1.5, .05), (1.46, .075), (1.4, .075), (1.4, .0001)], cromo, p)
    vuelta([(1.4, .085), (1.36, .1), (1.3, .1), (1.28, .088), (1.22, .1), (1.2, .088), (1.14, .1), (1.12, .09), (1.06, .105), (.8, .12), (.78, .0001)], blanco, p)
    cil(.2, .2, cromo, p, (0, 0, .72), v=6, bisel=.012); vuelta([(.62, .16), (.6, .185), (.55, .185), (.54, .13)], acero, p); vuelta([(.54 - .013 * k, .125 if k % 2 else .108) for k in range(34)] + [(.1, .08), (.1, .0001)], acero, p)
    vuelta([(.1, .055), (.05, .035), (.05, .0001)], blanco, p); cil(.016, .07, punta, p, (0, 0, .04), v=16, bisel=.002)
    caja(.035, .03, .13, acero, p, (.09, 0, .045), bisel=.006); caja(.115, .03, .025, acero, p, (.045, 0, -.012), bisel=.006)
def bujias(punta):
    for k in range(4): bujia(vacio('b', None, ((k - 1.5) * .44, (k % 2) * .16, .1), (0, 0, 30 * k)), punta)

def escobilla(L, p):
    R = 6.0; n = 40; G = [(R * math.sin(t), R * math.cos(t) - R) for t in ((k / n - .5) * L / R for k in range(n + 1))]
    for off, r, m in ((0, .07, laca), (-.09, .04, goma), (-.16, .02, goma)):
        c = D.curves.new('e', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; s = c.splines.new('POLY'); s.points.add(n)
        for q, (x, z) in zip(s.points, G): q.co = (x, 0, z + off, 1)
        o = poner(D.objects.new('e', c), m, p); o.scale = (1, 1.5 if off == 0 else 1, 1)
    placa([chaikin([(-L * .3, 0), (L * .3, 0), (L * .16, .09), (-L * .16, .09)], 2)], .05, laca, p, (0, 0, .02), (90, 0, 0), .01)
    caja(.34, .15, .13, negro, p, (0, 0, .07), bisel=.03); caja(.16, .155, .06, amarillo, p, (0, 0, .1), bisel=.01)
def escobillas(a, b):
    escobilla(a, vacio('a', None, (0, .32, .2), (60, -24, 0))); escobilla(b, vacio('b', None, (.1, -.32, .05), (60, -24, 0)))

def bombilla(p, h4=False):
    vuelta([(.55, .0001), (.55, .13), (.6, .15), (1.25, .15), (1.36, .1), (1.42, .03), (1.43, .0001)], vidrio, p); vuelta([(1.3, .145), (1.37, .1), (1.435, .032), (1.445, .0001)], oscuro, p)
    cil(.014, .5, cromo, p, (.05, 0, .85), v=12, bisel=0); cil(.014, .4, cromo, p, (-.05, 0, .8), v=12, bisel=0)
    f = D.curves.new('fil', 'CURVE'); f.dimensions = '3D'; f.bevel_depth = .006; s = f.splines.new('POLY'); s.points.add(120)
    for k, q in enumerate(s.points): a = k * .9; q.co = (.018 * math.cos(a), .018 * math.sin(a), .92 + .2 * k / 120, 1)
    poner(D.objects.new('fil', f), mat('fil', '#FFB347', .3, emis='#FFB347', fuerza=9), p)
    cil(.17, .3, cromo, p, (0, 0, .42), bisel=.01); cil(.34 if h4 else .27, .035, acero, p, (0, 0, .3), bisel=.008)
    if h4:
        for k in range(3): a = math.radians(90 + 120 * k); caja(.14, .1, .03, acero, p, (.38 * math.cos(a), .38 * math.sin(a), .3), (0, 0, 90 + 120 * k), .006)
    cil(.19, .2, tinta, p, (0, 0, .18), bisel=.015)
    for x in ((-.1, 0, .1) if h4 else (-.07, .07)): caja(.075, .02, .26, laton, p, (x, 0, 0), (0, 0, 90 if h4 and x else 0), .003)
def par_bombillas(h4=False): bombilla(vacio('a', None, (.38, .25, .12), (0, 0, 20)), h4); bombilla(vacio('b', None, (-.38, -.15, .12), (0, 0, -10)), h4)
def led(p):
    caja(.17, .06, .8, laton, p, (0, 0, 1.15), bisel=.01); caja(.05, .075, .42, mat('chip', '#FFE680', .4, emis='#FFF3C4', fuerza=2.5), p, (0, 0, 1.2), bisel=.005); cil(.25, .05, acero, p, (0, 0, .74), bisel=.008); cil(.16, .16, laca, p, (0, 0, .64), bisel=.01)
    for k in range(7): cil(.27, .035, laca, p, (0, 0, .54 - k * .065), bisel=.006)
    cil(.2, .5, laca, p, (0, 0, .33), bisel=.01); cil(.28, .06, amarillo, p, (0, 0, .05), bisel=.01)

def amortiguador(p, trasero=False):
    if trasero:
        for z in (0, 2.25): cil(.13, .16, goma, p, (0, 0, z), (90, 0, 0), bisel=.015); cil(.06, .2, acero, p, (0, 0, z), (90, 0, 0), bisel=.008)
        cil(.14, 1.1, laca, p, (0, 0, .66), bisel=.02); cil(.165, .85, negro, p, (0, 0, 1.66), bisel=.03); cil(.05, .4, cromo, p, (0, 0, 1.3), bisel=.004); z = .7
    else:
        caja(.26, .3, .5, oscuro, p, (0, -.1, .2), bisel=.03); cil(.15, 1.25, laca, p, (0, 0, .75), bisel=.02); cil(.33, .04, laca, p, (0, 0, .95), bisel=.012); cil(.165, .07, acero, p, (0, 0, 1.39), bisel=.01); cil(.05, 1.05, cromo, p, (0, 0, 1.85), bisel=.004); cil(.035, .2, zinc, p, (0, 0, 2.45), bisel=.004); cil(.07, .06, zinc, p, (0, 0, 2.38), v=6, bisel=.005); z = 1.17
        for q in (.08, .32): cil(.035, .36, zinc, p, (0, -.14, q), (0, 90, 0), 6, .005)
    r = .142 if trasero else .152; g = vacio('g', p, (0, 0, z)); vuelta([(-.09, r), (-.09, r + .004), (.13, r + .004), (.13, r)], amarillo, g); alrededor('PEPITO', r + .006, .02, .085, tinta, g)
def amortiguadores(tr=False): amortiguador(vacio('a', None, (.42, .25, .3), (0, 12, 0)), tr); amortiguador(vacio('b', None, (-.36, -.1, .3), (0, 12, 0)), tr)

def distribucion(bomba=False):
    g = vacio('g', None, (0, 0, 1.05), (0, 0, 14)); R = [((-.55, .45), .42), ((.55, .45), .42), ((0, -.72), .24)]; n = 60
    def contorno(d):  # envolvente convexa de los tres círculos
        P = sorted((c[0] + (r + d) * math.cos(a), c[1] + (r + d) * math.sin(a)) for c, r in R for a in (2 * math.pi * k / n for k in range(n))); H = []
        for S in (P, P[::-1]):
            q = []
            for p in S:
                while len(q) > 1 and (q[-1][0] - q[-2][0]) * (p[1] - q[-2][1]) - (q[-1][1] - q[-2][1]) * (p[0] - q[-2][0]) <= 0: q.pop()
                q.append(p)
            H += q[:-1]
        return H
    def densa(P, paso):
        Q = []
        for a, b in zip(P, P[1:] + P[:1]): l = math.dist(a, b); m = max(1, int(l / .004)); Q += [mezv(a, b, k / m) for k in range(m)]
        return Q
    fuera, base = contorno(.1), densa(contorno(.045), 0); dentro = []; largo = 0
    for a, b in zip(base, base[1:] + base[:1]):
        t = (largo % .075) / .075; l = math.dist(a, b) or 1; e = .035 * (1 if .25 < t < .75 else 0); nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l; dentro.append((a[0] + nx * e, a[1] + ny * e)); largo += l
    placa([fuera, dentro[::3]], .36, goma, g, (0, 0, 0), (90, 0, 0), .006)
    for (c, r), dientes in zip(R, (36, 36, 20)):
        D_ = [((r + (.03 if (k % 4) < 2 else -.005)) * math.cos(2 * math.pi * k / (dientes * 4)), (r + (.03 if (k % 4) < 2 else -.005)) * math.sin(2 * math.pi * k / (dientes * 4))) for k in range(dientes * 4)]
        ag = [circ(r * .55 * math.cos(math.radians(72 * k)), r * .55 * math.sin(math.radians(72 * k)), r * .17, 30) for k in range(5)] if r > .3 else []
        placa([D_, circ(0, 0, r * .16, 30)] + ag, .33, acero, g, (c[0], 0, c[1]), (90, 0, 0), .006); eje(r * .24, .4, oscuro, g, c[0], 0, c[1], 40, .01); eje(r * .13, .44, zinc, g, c[0], 0, c[1], 6, .006)
    eje(.17, .36, laca, g, .72, 0, -.42, 60, .02); eje(.09, .4, amarillo, g, .72, 0, -.42, 40, .01)
    if bomba:
        b = vacio('b', None, (-.95, -.75, .42), (0, 0, -25)); torno([(-.2, .0001), (-.2, .2), (-.12, .24), (-.1, .36), (0, .38), (.04, .38), (.04, .0001)], acero, b, n=120); eje(.27, .16, oscuro, b, 0, -.28, 0, 60, .015); eje(.06, .2, zinc, b, 0, -.36, 0, 6, .006)
        for k in range(5): a = math.radians(72 * k); eje(.035, .1, zinc, b, .31 * math.cos(a), -.1, .31 * math.sin(a), 6, .004)

PIEZAS = {
    'BT-400': lambda: bateria('45 Ah', 'ARRANQUE', 1.55), 'BT-500': lambda: bateria('60 Ah', 'ARRANQUE'), 'BT-550': lambda: bateria('60 Ah', 'EFB  START-STOP'), 'BT-700': lambda: bateria('70 Ah', 'AGM  START-STOP', 2.0),
    'PF-101': lambda: pastillas(1.05), 'PF-102': lambda: pastillas(1), 'PF-120': lambda: pastillas(1.1), 'PF-201': lambda: pastillas(.8), 'DF-110': lambda: discos(), 'DF-115': lambda: discos(1.0, True), 'LF-050': lambda: botella('DOT 4'),
    'FA-310': filtro_rosca, 'FA-311': filtro_cartucho, 'FA-320': lambda: filtro_panel(goma, papel), 'FH-330': lambda: filtro_panel(blanco, carbon, 1.8, 1.4), 'FC-340': filtro_gasoil,
    'AC-530': lambda: garrafa(laca, '5W-30'), 'AC-540': lambda: garrafa(acero, '5W-40'), 'BJ-610': lambda: bujias(cromo), 'BJ-620': lambda: bujias(laton), 'ES-710': lambda: escobillas(3.0, 2.0), 'ES-720': lambda: escobillas(3.1, 2.4),
    'LH-910': lambda: par_bombillas(), 'LH-920': lambda: par_bombillas(True), 'LH-930': lambda: (led(vacio('a', None, (.36, .25, .12), (0, 0, 35))), led(vacio('b', None, (-.36, -.15, .12), (0, 0, 20)))),
    'AM-810': lambda: amortiguadores(), 'AM-820': lambda: amortiguadores(True), 'CD-950': lambda: distribucion(), 'CD-951': lambda: distribucion(True)}

os.makedirs(salida, exist_ok=True)
for ref, hacer in PIEZAS.items():
    ruta = os.path.join(os.path.abspath(salida), ref + '.png')
    if (pedidas and ref not in pedidas) or (not pedidas and os.path.exists(ruta)): continue
    limpiar(); random.seed(4); motor(900, 900, 24 if prueba else 110, True, -.35, 'None', 'Standard'); C.scene.render.resolution_percentage = 36 if prueba else 100; materiales(); hacer()
    piezas = [o for o in D.objects if o.type in ('MESH', 'CURVE', 'FONT')]
    mundo('#F3F5F8', .5); area((-4.2, -4.6, 4.4), (0, 0, .8), 3.2, 3.2, 420); area((4.6, -3.2, 2), (0, 0, .8), 1.2, 4, 240, '#FFF6E6'); area((0, -.5, 6), (0, 0, .8), 5, 2.2, 260); area((2.5, 4.5, 3), (0, 0, 1), 3, 3, 330, '#FFF1D2')
    cam = camara(85); mirar(cam, (-3.6, -8.6, 4.0), (0, 0, .8)); C.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
    for o in piezas: o.select_set(True)
    bpy.ops.view3d.camera_to_view_selected(); atras = cam.matrix_world.to_quaternion() @ Vector((0, 0, 1)); cam.location += atras * 1.1
    C.scene.render.filepath = ruta; bpy.ops.render.render(write_still=True)
