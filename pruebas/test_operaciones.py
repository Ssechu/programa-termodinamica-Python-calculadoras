# Pruebas del evaluador de operaciones y de las referencias a puntos
import sys
from math import log, exp, sqrt
from harness import carga, corre, PROGRAMA

ns = carga(PROGRAMA)
ev = ns["evalua"]
fallos = 0

# 1) Operaciones validas: mismo resultado que Python
validas = ["25+273.15", "1.5*101.325", "-5", "+5", "2**3**2", "-2**2",
           "2**-1", "2^10", "(1+2)*3", "1/3", "1e3", "1.5E-3", "2.5e+2",
           "  12  ", "10-2-3", "100/10/2", "2*(3+(4-1))/0.5", ".5+.25",
           "ln(10)", "log(10)", "exp(1)", "sqrt(2)", "LN(2)*2",
           "300*(800/100)**(0.4/1.4)", "-(3)", "--3", "3--2", "(-8)**2",
           "(-8)**(1/1)", "1.17e-5*2", "100*(1-0.85)", "5**0.5"]
for e in validas:
    py = e.replace("^", "**").replace("LN", "log").replace("ln", "log")
    esperado = float(eval(py, {"log": log, "exp": exp, "sqrt": sqrt}))
    r = ev(e, 1, 0)
    if abs(r - esperado) > 1e-12 * max(1, abs(esperado)):
        fallos += 1
        print("FALLO", e, r, esperado)
print("validas comprobadas:", len(validas))

# 2) Entradas no validas: deben dar un mensaje (ValueError) y no romper
malas = ["", "abc", "1,5", "2+", "(2+3", "2)", "1 2", "*3", "1/0",
         "ln(0)", "ln(-1)", "sqrt(-4)", "exp(1000)", "0**-1", "(-8)**(1/3)",
         "1.2.3", "2e", "s1", "T", "h0", "s0", "ln 2", "ln2", "1#2",
         "1e400", "10**400", "q1"]
for e in malas:
    try:
        r = ev(e, 1, 0)
        fallos += 1
        print("FALLO: deberia dar error", repr(e), r)
    except ValueError as x:
        print("%-12r -> %s" % (e, ns["mensaje"](x)))
    except Exception as x:
        print("%-12r -> (%s) %s" % (e, type(x).__name__, ns["mensaje"](x)))

# 3) Referencias a puntos guardados
G = ns["GASES"]
aire = G[0]
p = ns["calcula"](aire, {"T": 300.0, "P": 100.0})
ns["guarda"](p)                       # punto 1
q = ns["calcula"](G[7], {"T": 673.15, "P": 3000.0})
ns["guarda"](q)                       # punto 2 (agua, 400 C y 3 MPa)
q2s = ns["calcula"](G[7], {"P": 75.0, "s": q["val"]["s"]})
ns["guarda"](q2s, "3s")               # punto 3s (mezcla)
v1 = p["val"]


def comprueba(expr, ut, up, esperado):
    global fallos
    r = ev(expr, ut, up)
    ok = abs(r - esperado) <= 1e-9 * max(1, abs(esperado))
    if not ok:
        fallos += 1
    print("%-10s ut=%d up=%d -> %.10g %s" % (expr, ut, up, r, "ok" if ok else "FALLO %r" % esperado))


comprueba("T1", 1, 0, 300.0)
comprueba("T1", 2, 0, 300.0 - 273.15)          # en C si la pregunta es en C
comprueba("t1+10", 2, 0, 300.0 - 273.15 + 10)
comprueba("P1", 1, 0, 100.0)
comprueba("P1", 1, 1, 0.1)                     # MPa
comprueba("P1", 1, 2, 1.0)                     # bar
comprueba("P1*8", 1, 3, 800 / 101.325)         # atm
comprueba("s1", 1, 0, v1["s"])
comprueba("S1", 1, 0, v1["s"])
comprueba("s01", 1, 0, v1["s0"])               # s0 del punto 1
comprueba("Pr1*8", 1, 0, v1["Pr"] * 8)
comprueba("PR1", 1, 0, v1["Pr"])
comprueba("vr1", 1, 0, v1["vr"])
comprueba("k1", 1, 0, v1["k"])
comprueba("cp1-cv1", 1, 0, v1["R"])
comprueba("T1*(P2/P1)**((k1-1)/k1)", 1, 0,
          300 * (3000 / 100.0) ** ((v1["k"] - 1) / v1["k"]))
comprueba("h2", 1, 0, q["val"]["h"])
comprueba("h3s", 1, 0, q2s["val"]["h"])
comprueba("h3S", 1, 0, q2s["val"]["h"])
comprueba("x3s", 1, 0, q2s["val"]["x"])
comprueba("h2-0.85*(h2-h3s)", 1, 0, q["val"]["h"] - 0.85 * (q["val"]["h"] - q2s["val"]["h"]))
comprueba("(h1+h2)/2", 1, 0, (v1["h"] + q["val"]["h"]) / 2)
comprueba("h01", 1, 0, v1["h"])                # numero con cero delante
for e in ["x1", "x2", "h4", "h3", "s2s", "phi1", "Tw1", "s012"]:
    try:
        ev(e, 1, 0)
        fallos += 1
        print("FALLO: deberia dar error", e)
    except ValueError as x:
        print("%-8s -> %s" % (e, x))

# 4) pide(): repite hasta que lo escrito es valido y ? muestra la ayuda
r, sal, sob = corre(ns, ns["pide"], ("s [kJ/kgK]: ", 1, 0),
                    ["1,74", "?", "", "", "", "s1+0.1"])
print("pide ->", r, "| salida:", [s[1] for s in sal if s[0] == "out"][:3], "...")
if abs(r - (v1["s"] + 0.1)) > 1e-12 or sob:
    fallos += 1
    print("FALLO pide")
# pide_valor con T en C: el numero escrito en C se pasa a K
r, sal, sob = corre(ns, ns["pide_valor"], ("T", 2, 0), ["T1+100"])
print("pide_valor T (C) con T1+100 ->", r, "K")
if abs(r - 400.0) > 1e-9:
    fallos += 1
r, sal, sob = corre(ns, ns["pide_valor"], ("P", 1, 1), ["P1*8"])
print("pide_valor P (MPa) con P1*8 ->", r, "kPa")
if abs(r - 800.0) > 1e-9:
    fallos += 1
print("FALLOS:", fallos)
sys.exit(1 if fallos else 0)
