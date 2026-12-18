# Genera las entradas REFS["R-502"] y REFS["R-13"] de TERMO.py.
# Se usa en el ordenador (no en la calculadora) y necesita CoolProp, numpy
# y scipy:   pip install CoolProp numpy scipy
#   python3 herramientas/genera_r13_r502.py            # escribe las entradas
#   python3 herramientas/genera_r13_r502.py --ajusta   # repite el ajuste del R-502
#
# R-13: ecuacion de Platzer et al. (1990) tal como la trae CoolProp. Solo se
#   reescribe en la forma del programa: tau = Tc/T con la Tc del punto critico
#   de la ecuacion, y una densidad reductora que deja los terminos
#   exp(-g de^2) como exp(-de^2). h y s: minimos cuadrados con la hoja del
#   cuadernillo (origen en liquido saturado a -123.15 C).
# R-502 (R-22/R-115, 48.8/51.2 % en masa): mezcla de las ecuaciones de R-22
#   (Kamei 1995) y R-115 (Lemmon y Span 2016) a composicion fija, como un
#   fluido puro. CoolProp no reproduce bien la Tabla 11 (presiones 1-3 %
#   bajas), asi que se ajustan a esa tabla la temperatura y la densidad
#   reductoras, tres terminos de mezcla n de^d tau^t y una correccion
#   constante del cp de gas ideal. h' = 500 kJ/kg y s' = 1 kJ/kgK a 0 C.
import json
import os
import sys
from math import log

import numpy as np
import CoolProp.CoolProp as CP
from scipy.optimize import fsolve, least_squares

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "pruebas"))
from harness import carga, PROGRAMA     # noqa: E402

ns = carga(PROGRAMA)
r_ders = ns["r_ders"]
r_P = ns["r_P"]
r_eval = ns["r_eval"]
r_sat = ns["r_sat"]

# Exponentes de las ecuaciones auxiliares (solo dan valores iniciales)
TP = [1, 1.5, 2, 2.5, 3.5, 5, 7]
TL = [0, 1 / 3.0, 2 / 3.0, 1, 5 / 3.0, 16 / 3.0, 43 / 3.0]
TV = [0, 1 / 3.0, 2 / 3.0, 1, 4 / 3.0, 3, 37 / 6.0, 71 / 6.0]

# Filas leidas del cuadernillo
# R-13, hoja final (t C, P kg/cm2, vf, vg, hf, hg, sf, sg)
HOJA_R13 = [
    (-70, 1.838361, .000677, 0.083930, 45.020, 188.750, 0.255804, 0.962591),
    (-65, 2.312377, .000687, 0.067564, 49.708, 190.631, 0.277726, 0.954754),
    (-60, 2.873984, .000697, 0.054941, 54.473, 192.455, 0.300166, 0.947512),
    (-55, 3.532726, .000707, 0.045086, 59.314, 194.214, 0.322403, 0.940788),
    (-50, 4.298418, .000718, 0.037304, 64.229, 195.902, 0.344438, 0.934504),
    (-45, 5.180991, .000730, 0.031094, 69.219, 197.512, 0.366273, 0.928590),
    (-40, 6.190534, .000742, 0.026089, 74.282, 199.034, 0.387911, 0.922980),
    (-35, 7.337364, .000756, 0.022018, 79.421, 200.459, 0.409361, 0.917603),
    (-30, 8.631871, .000770, 0.018677, 84.638, 201.777, 0.430638, 0.912393),
    (-25, 10.084748, .000786, 0.015913, 89.938, 202.975, 0.451761, 0.907278),
    (-20, 11.706754, .000803, 0.013606, 95.327, 204.035, 0.472758, 0.902180),
    (-15, 13.509275, .000822, 0.011667, 100.817, 204.839, 0.493671, 0.897010),
    (-10, 15.503953, .000843, 0.010022, 106.423, 205.660, 0.514553, 0.891665),
    (-5, 17.703550, .000867, 0.008617, 112.169, 206.162, 0.535487, 0.886013),
    (0, 20.121380, .000894, 0.007405, 118.088, 206.396, 0.556588, 0.879881),
    (1, 20.632467, .000900, 0.007182, 119.297, 206.404, 0.560842, 0.878578)]
# R-502, Tabla 11 (t C, P bar, v' dm3/kg, v'' m3/kg, h', h'', s', s'')
TABLA11 = [
    (-90, 0.0751, 0.6180, 1.80113, 424.00, 605.28, 0.6700, 1.6598),
    (-80, 0.1500, 0.6297, 0.94585, 430.55, 609.96, 0.7047, 1.6336),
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
    (70, 31.8054, 1.0894, 0.00424, 587.65, 657.94, 1.2763, 1.4812),
    (80, 38.9873, 1.3448, 0.00260, 609.94, 645.47, 1.3378, 1.4384)]

# R-502: terminos de mezcla (d, t) y parametros ajustados
# [Tr K, rr kg/m3, n1, n2, n3, correccion de cp0/R]
MEZCLA = [(1, 3), (2, 5), (3, 2)]
P502 = [3.533506e+02, 5.707522e+02, -1.234039e-02, 1.346700e-03,
        4.140277e-04, -3.603862e-01]


def eos(nombre):
    return json.loads(CP.get_fluid_param_string(nombre, "JSON"))[0]["EOS"][0]


def ar_terminos(e, peso=1.0):
    # Terminos residuales de CoolProp: (n, d, t, l, g) = n de^d tau^t exp(-g de^l)
    out = []
    for a in e["alphar"]:
        if a["type"] == "ResidualHelmholtzPower":
            for n, d, t, l in zip(a["n"], a["d"], a["t"], a["l"]):
                out.append((peso * n, d, t, l, 1.0))
        elif a["type"] == "ResidualHelmholtzExponential":
            for n, d, t, l, g in zip(a["n"], a["d"], a["t"], a["l"], a["g"]):
                out.append((peso * n, d, t, l, g))
        else:
            raise ValueError(a["type"])
    return out


def a0_terminos(e, Tred, peso=1.0):
    # Parte ideal con tau = Tred/T, sin constantes ni terminos lineales (solo
    # mueven la referencia de h y s). Tipos del programa: 0 c tau^e,
    # 1 c ln tau, 2 c ln(1 - exp(-e tau))
    k = e["STATES"]["reducing"]["T"] / Tred
    out = []
    lnt = 0.0
    for a in e["alpha0"]:
        t = a["type"]
        if t in ("IdealGasHelmholtzLead", "IdealGasHelmholtzEnthalpyEntropyOffset"):
            continue
        if t == "IdealGasHelmholtzLogTau":
            lnt += a["a"]
        elif t == "IdealGasHelmholtzCP0Constant":
            lnt += a["cp_over_R"]
        elif t == "IdealGasHelmholtzCP0PolyT":
            for c, tt in zip(a["c"], a["t"]):
                if tt == 0:
                    lnt += c
                else:
                    out.append((0, -peso * c * Tred ** tt / (tt * (tt + 1)), -tt))
        elif t == "IdealGasHelmholtzPlanckEinstein":
            for n, th in zip(a["n"], a["t"]):
                out.append((2, peso * n, th * k))
        else:
            raise ValueError(t)
    return [(1, peso * lnt, 0)] + out


def a_programa(ar, kT, kd):
    # (n, d, t, l, g) en (de, tau) -> terminos del programa en (de', tau'),
    # con de = kd de' y tau = kT tau'. Hace falta g kd^l = 1 si l > 0
    out = []
    for n, d, t, l, g in ar:
        if l > 0:
            assert abs(g * kd ** l - 1) < 1e-12
        out.append((0, n * kd ** d * kT ** t, d, t, l))
    return out


def a0_programa(a0, kT):
    out = []
    for tipo, c, e in a0:
        if tipo == 0:
            out.append((0, c * kT ** e, e))
        elif tipo == 1:
            out.append((1, c, 0))
        else:
            out.append((2, c, e * kT))
    return out


def ajusta_anc(F, sat, Tmin, Tmax, n=600):
    # Ecuaciones auxiliares de TERMO.py ajustadas a sat(T) = (P, rho', rho'')
    Tc = F["Tc"]
    Ts = Tmin + (Tmax - Tmin) * (1 - (1 - np.linspace(0, 1, n)) ** 2)
    th = 1 - Ts / Tc
    S = np.array([sat(T) for T in Ts])
    A = np.array([[(Tc / T) * t ** e for e in TP] for T, t in zip(Ts, th)])
    nP = np.linalg.lstsq(A, np.log(S[:, 0] / F["Pc"]), rcond=None)[0]
    A = np.array([[t ** e for e in TL] for t in th])
    nL = np.linalg.lstsq(A, S[:, 1] / F["rc"] - 1, rcond=None)[0]
    A = np.array([[t ** e for e in TV] for t in th])
    nV = np.linalg.lstsq(A, np.log(S[:, 2] / F["rc"]), rcond=None)[0]
    return ([float(x) for x in nP], TP, [float(x) for x in nL], TL, [float(x) for x in nV], TV)


def maxwell(F, T, dl, dv):
    # Saturacion por el criterio de Maxwell (como r_sat) desde dl y dv
    try:
        tau = F["Tc"] / T
        for i in range(60):
            al, l1, l2, x, y, z = r_ders(F, tau, dl)
            av, v1, v2, x, y, z = r_ders(F, tau, dv)
            Jl = dl * (1 + dl * l1)
            Jv = dv * (1 + dv * v1)
            Kl = dl * l1 + al + log(dl)
            Kv = dv * v1 + av + log(dv)
            Jdl = 1 + 2 * dl * l1 + dl * dl * l2
            Jdv = 1 + 2 * dv * v1 + dv * dv * v2
            Kdl = 2 * l1 + dl * l2 + 1 / dl
            Kdv = 2 * v1 + dv * v2 + 1 / dv
            D = Jdv * Kdl - Jdl * Kdv
            nl = dl + ((Kv - Kl) * Jdv - (Jv - Jl) * Kdv) / D
            nv = dv + ((Kv - Kl) * Jdl - (Jv - Jl) * Kdl) / D
            if not (nl > 0 and nv > 0):
                return None
            fin = abs(nl - dl) < 1e-12 * dl and abs(nv - dv) < 1e-12 * dv
            dl, dv = nl, nv
            if fin:
                break
        if abs(dl / dv - 1) < 1e-3:
            return None
        return r_P(F, T, dl)[0], dl, dv
    except (OverflowError, ZeroDivisionError, ValueError):
        return None


def critico(F, T0):
    # Punto critico de la ecuacion: dP/dde = d2P/dde2 = 0
    def ecs(z):
        T, d = z
        h = 1e-5 * d
        p1 = r_P(F, T, d + h)[1]
        p0 = r_P(F, T, d - h)[1]
        return [r_P(F, T, d)[1] / (F["rc"] * F["R"] * T), (p1 - p0) / (2 * h) / (F["rc"] * F["R"] * T)]
    # Con un xtol tan fino fsolve avisa de que "no progresa": los residuos
    # ya estan en el ruido de las derivadas numericas (unos 1e-9) y el punto
    # es el bueno, asi que el aviso se puede ignorar.
    T, d = fsolve(ecs, [T0, 1.0], xtol=1e-13)
    return T, r_P(F, T, d)[0]


# ---------------------------------------------------------------- R-13
def r13():
    e = eos("R13")
    red = e["STATES"]["reducing"]
    M = e["molar_mass"]
    AS = CP.AbstractState("HEOS", "R13")
    Tc = AS.T_critical()
    ar = ar_terminos(e)
    g = [q[4] for q in ar if q[3] > 0][0]
    kd = g ** -0.5
    F = {"Tc": Tc, "rc": red["rhomolar"] * M * kd, "R": e["gas_constant"] / M / 1000,
         "Pc": AS.p_critical() / 1000, "Tmin": 150.0, "Tmax": 450, "pmax": 50000,
         "dh": 0.0, "ds": 0.0,
         "a0": a0_programa(a0_terminos(e, red["T"]), red["T"] / Tc),
         "ar": a_programa(ar, red["T"] / Tc, kd)}

    def sat(T):
        AS.update(CP.QT_INPUTS, 0, T)
        p, rl = AS.p() / 1000, AS.rhomass()
        AS.update(CP.QT_INPUTS, 1, T)
        return p, rl, AS.rhomass()
    F["anc"] = ajusta_anc(F, sat, F["Tmin"], Tc * 0.9995)
    eh = []
    es = []
    for f in HOJA_R13:
        T = f[0] + 273.15
        P, dl, dv = r_sat(F, T)
        a = r_eval(F, T, dl)[0]
        b = r_eval(F, T, dv)[0]
        eh += [f[4] - a[3], f[5] - b[3]]
        es += [f[6] - a[4], f[7] - b[4]]
    F["dh"] = float(np.mean(eh))
    F["ds"] = float(np.mean(es))
    return F


# ---------------------------------------------------------------- R-502
AS502 = CP.AbstractState("HEOS", "R502.mix")
X = AS502.get_mole_fractions()
E502 = [eos("R22"), eos("R115")]
M502 = sum(x * e["molar_mass"] for x, e in zip(X, E502))
RM502 = sum(x * e["gas_constant"] for x, e in zip(X, E502))


def r502_modelo(p, Tc=None):
    # a = x1 a_R22 + x2 a_R115 + terminos de mezcla, de = rho/rr, tau = Tr/T
    Tr, rr = p[0], p[1]
    if Tc is None:
        Tc = Tr
    kT = Tr / Tc
    ar = []
    a0 = []
    for x, e in zip(X, E502):
        ar += ar_terminos(e, x)
        a0 += a0_terminos(e, Tr, x)
    for n, (d, t) in zip(p[2:2 + len(MEZCLA)], MEZCLA):
        ar.append((n, d, t, 0, 0.0))
    lnt = sum(q[1] for q in a0 if q[0] == 1) + p[-1]
    a0 = [(1, lnt, 0)] + [q for q in a0 if q[0] != 1]
    return {"Tc": Tc, "rc": rr, "R": RM502 / M502 / 1000, "Pc": 0.0,
            "Tmin": 183.15, "Tmax": 450, "pmax": 20000, "dh": 0.0, "ds": 0.0,
            "a0": a0_programa(a0, kT), "ar": a_programa(ar, kT, 1.0)}


def r502_residuos(p):
    F = r502_modelo(p)
    d = []
    for f in TABLA11:
        T = f[0] + 273.15
        s = maxwell(F, T, 1000 / f[2] / F["rc"], 1 / f[3] / F["rc"])
        if s is None:
            return 100 * np.ones(5 * len(TABLA11))
        d.append((f, s[0] / 100, r_eval(F, T, s[1])[0], r_eval(F, T, s[2])[0]))
    f0 = [x for x in d if x[0][0] == 0][0]
    dh = 500 - f0[2][3]
    r = []
    for f, P, a, b in d:
        w = 0.3 if f[0] >= 70 else 1.0
        r += [w * np.log(P / f[1]) / 0.002, w * np.log(a[1] * 1000 / f[2]) / 0.002,
              w * np.log(b[1] / f[3]) / 0.003, w * (a[3] + dh - f[4]) / 0.3,
              w * (b[3] + dh - f[5]) / 0.3]
    return np.array(r)


def r502(p):
    F0 = r502_modelo(p)
    Tc, Pc = critico(F0, p[0])
    F = r502_modelo(p, Tc)
    F["Pc"] = Pc
    guia = [1000 / TABLA11[0][2] / F["rc"], 1 / TABLA11[0][3] / F["rc"]]

    def sat(T):
        s = maxwell(F, T, guia[0], guia[1])
        guia[0], guia[1] = s[1], s[2]
        return s[0], s[1] * F["rc"], s[2] * F["rc"]
    F["anc"] = ajusta_anc(F, sat, F["Tmin"], Tc * 0.9995)
    P, dl, dv = r_sat(F, 273.15)
    a = r_eval(F, 273.15, dl)[0]
    F["dh"] = 500.0 - a[3]
    F["ds"] = 1.0 - a[4]
    return F


# ---------------------------------------------------------------- texto
def num(x):
    x = float(x)
    if x == int(x) and abs(x) < 1e6:
        return str(int(x))
    return repr(float("%.12g" % x))


def texto(nombre, F):
    L = ['REFS["%s"] = {' % nombre,
         '    "Tc": %s, "rc": %s, "R": %s, "Pc": %s,' % (num(F["Tc"]), num(F["rc"]), num(F["R"]), num(F["Pc"])),
         '    "Tmin": %s, "Tmax": %s, "pmax": %s, "dh": %s, "ds": %s,' % (num(F["Tmin"]), num(F["Tmax"]), num(F["pmax"]), num(F["dh"]), num(F["ds"])),
         '    "a0": [%s],' % ", ".join("(%d, %s, %s)" % (q[0], num(q[1]), num(q[2])) for q in F["a0"])]
    a = F["anc"]
    L.append('    "anc": ([%s], [%s],' % (", ".join(num(x) for x in a[0]), ", ".join(num(x) for x in a[1])))
    L.append('            [%s], [%s],' % (", ".join(num(x) for x in a[2]), ", ".join(num(x) for x in a[3])))
    L.append('            [%s], [%s]),' % (", ".join(num(x) for x in a[4]), ", ".join(num(x) for x in a[5])))
    L.append('    "ar": [')
    for q in F["ar"]:
        L.append('        (0, %s, %s, %s, %s),' % (num(q[1]), num(q[2]), num(q[3]), num(q[4])))
    L.append('    ]}')
    return "\n".join(L)


if __name__ == "__main__":
    p = P502
    if "--ajusta" in sys.argv:
        x0 = [AS502.T_reducing(), AS502.rhomolar_reducing() * M502] + [0.0] * (len(MEZCLA) + 1)
        sol = least_squares(r502_residuos, x0, x_scale=[1, 10] + [0.01] * len(MEZCLA) + [0.1])
        p = [float("%.7g" % v) for v in sol.x]
        print("# parametros ajustados:", p)
    print(texto("R-502", r502(p)))
    print(texto("R-13", r13()))
