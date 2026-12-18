# R-13 y R-502: frente al cuadernillo, coherencia del calculo con distintas
# parejas de datos y el submenu de refrigerantes.
#   python3 pruebas/test_refrigerantes.py
import sys
from harness import carga, PROGRAMA

ns = carga(PROGRAMA)
SUST = {}
for _g in ns["GASES"] + ns["REFRIS"]:
    SUST[_g[0]] = _g
calcula = ns["calcula"]
fallos = 0
KGCM2 = 98.0665     # kPa por kg/cm2


def mal(texto):
    global fallos
    fallos += 1
    print("FALLO", texto)


def punto(nombre, k, todo=False):
    p = calcula(SUST[nombre], k)
    if isinstance(p, str):
        mal("%s %s: %s" % (nombre, k, p))
        return None
    if todo:
        return p
    return p["val"]


def soluciones(p):
    # (T, P) de la solucion principal y de las otras que da el programa
    r = p["r"]
    sol = [(p["val"]["T"], p["val"]["P"])]
    if len(r) > 4:
        sol = sol + list(r[4])
    return sol


# ---------------------------------------------------------------------------
# 1. R-13 frente a su hoja del cuadernillo (P en kg/cm2, origen h = s = 0 en
#    liquido saturado a -123.15 C). La hoja es antigua y la ecuacion actual
#    (Platzer 1990) se separa algo: P hasta 0.7 %, vg hasta 1.4 %, h < 1 kJ/kg.
# (t C, P, vf, vg, hf, hg, sf, sg)
HOJA_R13 = [
    (-70, 1.838361, .000677, 0.083930, 45.020, 188.750, 0.255804, 0.962591),
    (-60, 2.873984, .000697, 0.054941, 54.473, 192.455, 0.300166, 0.947512),
    (-50, 4.298418, .000718, 0.037304, 64.229, 195.902, 0.344438, 0.934504),
    (-40, 6.190534, .000742, 0.026089, 74.282, 199.034, 0.387911, 0.922980),
    (-30, 8.631871, .000770, 0.018677, 84.638, 201.777, 0.430638, 0.912393),
    (-20, 11.706754, .000803, 0.013606, 95.327, 204.035, 0.472758, 0.902180),
    (-10, 15.503953, .000843, 0.010022, 106.423, 205.660, 0.514553, 0.891665),
    (0, 20.121380, .000894, 0.007405, 118.088, 206.396, 0.556588, 0.879881),
    (1, 20.632467, .000900, 0.007182, 119.297, 206.404, 0.560842, 0.878578),
]
# R-502, Tabla 11 (P en bar, v' en dm3/kg, h' = 500 y s' = 1 a 0 C)
# (t C, P, v', v'', h', h'', s', s'')
TABLA11 = [
    (-70, 0.2792, 0.6421, 0.53120, 437.51, 614.68, 0.7398, 1.6119),
    (-60, 0.4884, 0.6552, 0.31585, 444.92, 619.40, 0.7754, 1.5940),
    (-50, 0.8103, 0.6690, 0.19716, 452.81, 624.11, 0.8114, 1.5791),
    (-40, 1.2834, 0.6839, 0.12831, 461.20, 628.79, 0.8481, 1.5669),
    (-30, 1.9520, 0.6999, 0.08652, 470.12, 633.40, 0.8853, 1.5569),
    (-20, 2.8648, 0.7172, 0.06015, 479.56, 637.91, 0.9231, 1.5486),
    (-10, 4.0745, 0.7361, 0.04290, 489.52, 642.28, 0.9614, 1.5419),
    (0, 5.6362, 0.7571, 0.03127, 500.00, 646.45, 1.0000, 1.5362),
    (10, 7.6070, 0.7805, 0.02320, 510.96, 650.35, 1.0389, 1.5311),
    (20, 10.0461, 0.8073, 0.01746, 522.37, 653.90, 1.0778, 1.5264),
    (30, 13.0157, 0.8386, 0.01327, 534.21, 656.96, 1.1167, 1.5216),
    (40, 16.5831, 0.8762, 0.01014, 546.46, 659.36, 1.1554, 1.5160),
    (50, 20.8272, 0.9237, 0.00774, 559.19, 660.81, 1.1942, 1.5087),
    (60, 25.8500, 0.9882, 0.00584, 572.62, 660.78, 1.2337, 1.4983),
]


def compara(nombre, filas, kp, kvl, tols):
    # tols: P relativa, v' relativa, v'' relativa, h (kJ/kg), s (kJ/kgK)
    peor = [0.0] * 5
    for f in filas:
        T = f[0] + 273.15
        a = punto(nombre, {"T": T, "x": 0.0})
        b = punto(nombre, {"T": T, "x": 1.0})
        if a is None or b is None:
            continue
        e = [abs(a["P"] / kp / f[1] - 1), abs(a["v"] * kvl / f[2] - 1),
             abs(b["v"] / f[3] - 1),
             max(abs(a["h"] - f[4]), abs(b["h"] - f[5])),
             max(abs(a["s"] - f[6]), abs(b["s"] - f[7]))]
        print("  %4d C  P %8.4f/%8.4f  hf %7.2f/%7.2f  hg %7.2f/%7.2f" % (
            f[0], a["P"] / kp, f[1], a["h"], f[4], b["h"], f[5]))
        for i in range(5):
            peor[i] = max(peor[i], e[i])
            if e[i] > tols[i]:
                mal("%s %d C: desvio %d = %.4g > %.4g" % (nombre, f[0], i, e[i], tols[i]))
    print("  peor: P %.2f%%  v' %.2f%%  v'' %.2f%%  h %.2f kJ/kg  s %.4f kJ/kgK" % (
        100 * peor[0], 100 * peor[1], 100 * peor[2], peor[3], peor[4]))


print("1. R-13 frente a la hoja del cuadernillo (P en kg/cm2)")
compara("R-13", HOJA_R13, KGCM2, 1.0, (0.008, 0.005, 0.015, 1.0, 0.004))
print("2. R-502 frente a la Tabla 11 (P en bar)")
compara("R-502", TABLA11, 100.0, 1000.0, (0.004, 0.003, 0.007, 1.0, 0.005))
a = punto("R-502", {"T": 273.15, "x": 0.0})
if abs(a["h"] - 500) > 1e-6 or abs(a["s"] - 1) > 1e-9:
    mal("R-502 a 0 C: h' = %.6f, s' = %.8f (deben ser 500 y 1)" % (a["h"], a["s"]))

# ---------------------------------------------------------------------------
# 3. R-13 en una fase frente a CoolProp 8.1.0 (la misma ecuacion), ya con la
#    referencia del programa: (T K, P kPa, v, h, s)
COOLPROP_R13 = [
    (220.00, 300.0, 0.05369921933, 196.3435019, 0.960764131),
    (260.00, 1000.0, 0.0172814928, 212.1524987, 0.9423445867),
    (320.00, 2000.0, 0.01070574221, 247.3258168, 1.017621615),
    (400.00, 5000.0, 0.005311250094, 296.3596222, 1.093281843),
    (200.00, 3000.0, 0.0006672310861, 43.30364612, 0.2374168693),
    (280.00, 6000.0, 0.0008724460011, 123.024748, 0.5612151831),
]
print("3. R-13 en una fase frente a CoolProp")
for T, P, v, h, s in COOLPROP_R13:
    q = punto("R-13", {"T": T, "P": P})
    if q is None:
        continue
    e = max(abs(q["v"] / v - 1), abs(q["h"] - h) / 100, abs(q["s"] - s))
    print("  T %6.2f P %7.1f  h %9.4f / %9.4f" % (T, P, q["h"], h))
    if e > 1e-7:
        mal("R-13 (%g K, %g kPa): desvio %.2e" % (T, P, e))

# ---------------------------------------------------------------------------
# 4. Coherencia: el estado de (T, P) se vuelve a calcular con otras parejas.
#    Con T y h (o T y s) en liquido comprimido hay dos soluciones (una mezcla
#    con x casi 0 y el liquido): basta con que el estado este entre ellas.
print("4. Coherencia con otras parejas de datos")
ESTADOS = {"R-13": [(220.0, 300.0), (300.0, 3000.0), (200.0, 3000.0), (350.0, 1000.0)],
           "R-502": [(260.0, 150.0), (330.0, 1600.0), (250.0, 2000.0), (400.0, 2500.0)]}
for nom in ESTADOS:
    for T, P in ESTADOS[nom]:
        q = punto(nom, {"T": T, "P": P})
        if q is None:
            continue
        for k in ({"P": P, "h": q["h"]}, {"P": P, "s": q["s"]}, {"T": T, "v": q["v"]},
                  {"T": T, "h": q["h"]}, {"T": T, "s": q["s"]}):
            r = punto(nom, k, True)
            if r is None:
                continue
            e = min(max(abs(t2 / T - 1), abs(p2 / P - 1)) for t2, p2 in soluciones(r))
            if e > 1e-6:
                mal("%s (%g K, %g kPa) con %s: %s" % (nom, T, P, sorted(k), soluciones(r)))
        print("  %-5s T %5.1f K P %6.0f kPa: v %.6g h %.3f s %.5f  ok" % (nom, T, P, q["v"], q["h"], q["s"]))
    # mezcla: (x, h) y (x, s) devuelven la T de (T, x)
    q = punto(nom, {"T": 250.0, "x": 0.3})
    for k in ({"x": 0.3, "h": q["h"]}, {"x": 0.3, "s": q["s"]}, {"P": q["P"], "x": 0.3}):
        r = punto(nom, k)
        if r is None or abs(r["T"] / 250.0 - 1) > 1e-6:
            mal("%s mezcla con %s" % (nom, sorted(k)))

# ---------------------------------------------------------------------------
# 5. Menu: Enter pasa de pagina, "Refrigerantes" abre el submenu, 0 vuelve
print("5. Menu de sustancias y submenu de refrigerantes")
cola = ["2", "1",                 # T en C, P en kPa
        "", "",                   # Enter, Enter: pagina 2 del menu y vuelta a la 1
        "10", "0",                # Refrigerantes y volver
        "10", "9", "5",           # Refrigerantes, un numero que no existe, R-502
        "1 3", "-20", "1",        # punto 1: vapor saturado a -20 C
        "3", "1", "", "1658.31", "80",   # compresor hasta 16.5831 bar, 80 %
        "2", "10", "6",           # otra sustancia: R-13
        "1 3", "-50", "0",        # liquido saturado a -50 C
        "7", "1"]                 # salir
pantalla = []
largas = []     # lineas impresas o preguntas de mas de 21 caracteres
desde = []      # lineas impresas desde la ultima respuesta
altas = []      # preguntas que llegan con mas de 7 lineas en pantalla


def fake_input(texto=""):
    r = "" if texto == "[Ent]sig [p]ant " else cola.pop(0)
    # La pantalla deja leer 7 lineas: lo impreso desde la ultima respuesta
    # mas la pregunta tiene que caber ("Calculando..." puede irse por arriba)
    if len([l for l in desde if l != "Calculando..."]) + 1 > 7:
        altas.append(texto)
    desde[:] = []
    pantalla.append(texto + r)
    if len(texto) > 21:
        largas.append(texto)
    return r


def fake_print(*a):
    l = " ".join(str(x) for x in a)
    pantalla.append(l)
    desde.append(l)
    if len(l) > 21:
        largas.append(l)


ns["input"] = fake_input
ns["print"] = fake_print
ns["PUNTOS"].clear()
ns["main"]()
for l in pantalla:
    print("  |" + l)
if largas:
    mal("lineas de mas de 21 caracteres: %s" % largas)
if altas:
    mal("pantallas de mas de 7 lineas antes de: %s" % altas)
if cola:
    mal("entradas sin usar: %s" % cola)
for esperado in ("1 R-134a    2 R-22", "3 R-717 NH3 4 R-12", "5 R-502     6 R-13",
                 "0 Volver", "?Refrigerante: 5", "1: vapor saturado", "11 Datos tablas 2 a 5"):
    if esperado not in pantalla:
        mal("no aparece en pantalla: %r" % esperado)
pts = ns["PUNTOS"]
if sorted(pts) != ["1", "2", "2s", "3"] or pts["1"]["g"][0] != "R-502" or pts["3"]["g"][0] != "R-13":
    mal("puntos guardados: %s" % sorted(pts))
else:
    w = pts["2"]["val"]["h"] - pts["1"]["val"]["h"]
    print("  R-502 compresor -20 C -> 16.58 bar, eta 0.8: w = %.2f kJ/kg, T2 = %.1f C" % (
        w, pts["2"]["val"]["T"] - 273.15))

print("FALLOS:", fallos)
sys.exit(1 if fallos else 0)
