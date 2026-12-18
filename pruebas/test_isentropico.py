# Rendimiento isentropico frente a ejemplos resueltos del Cengel
import sys
from harness import carga, corre, PROGRAMA

ns = carga(PROGRAMA)
SUST = {}
for _g in ns["GASES"] + ns["REFRIS"]:
    SUST[_g[0]] = _g
fallos = 0


def punto(nombre, k):
    p = ns["calcula"](SUST[nombre], k)
    assert not isinstance(p, str), p
    ns["guarda"](p)
    return p


def isen(ut, up, ent):
    pags, sal, sob = corre(ns, ns["isentropico"], (ut, up), ent)
    assert not sob, sob
    return pags, sal


def mira(nombre, valor, ref, tol):
    global fallos
    ok = abs(valor - ref) <= tol
    if not ok:
        fallos += 1
    print("  %-22s %10.4f  (libro %s) %s" % (nombre, valor, ref, "ok" if ok else "FALLO"))


def muestra(pags):
    for p in pags:
        for l in p:
            print("   |" + l)
        print("   +---")


# (a) Turbina de vapor (Cengel ej. 7-14): 3 MPa y 400 C -> 50 kPa
print("(a) Turbina de vapor 3 MPa 400 C -> 50 kPa, eta = 0.667")
ns["PUNTOS"].clear()
p1 = punto("Agua y vapor A4-7", {"T": 673.15, "P": 3000.0})
pags, sal = isen(2, 0, ["2", "", "50", "0.667"])
P = ns["PUNTOS"]
mira("h1", p1["val"]["h"], 3231.7, 0.6)
mira("s1", p1["val"]["s"], 6.9235, 0.002)
mira("h2s", P["2s"]["val"]["h"], 2407.9, 1.0)
mira("x2s", P["2s"]["val"]["x"], 0.897, 0.002)
mira("h2", P["2"]["val"]["h"], 2682.4, 1.0)
mira("T2 (C)", P["2"]["val"]["T"] - 273.15, 100.0, 0.6)
muestra(pags[:2])

# (b) Compresor de aire (Cengel ej. 7-15): 100 kPa y 12 C -> 800 kPa
print("(b) Compresor de aire 100 kPa 12 C -> 800 kPa, eta = 0.80")
ns["PUNTOS"].clear()
p1 = punto("Aire", {"T": 285.15, "P": 100.0})
pags, sal = isen(1, 0, ["1", "1", "800", "80"])   # 80 = 80 %
mira("h1", p1["val"]["h"], 285.14, 0.5)
mira("h2s", P["2s"]["val"]["h"], 517.05, 1.0)
mira("h2", P["2"]["val"]["h"], 575.03, 1.2)
mira("T2 (K)", P["2"]["val"]["T"], 569.5, 1.2)
mira("w = h2-h1", P["2"]["val"]["h"] - p1["val"]["h"], 289.9, 1.2)
muestra(pags[:2])

# (c) Ciclo Rankine (Cengel ej. 10-1): bomba 75 kPa -> 3 MPa y turbina
print("(c) Rankine: bomba 75 kPa (liq. sat.) -> 3 MPa, eta = 1")
ns["PUNTOS"].clear()
p1 = punto("Agua y vapor A4-7", {"P": 75.0, "x": 0.0})
pags, sal = isen(2, 1, ["1", "", "3", "1"])         # P en MPa
mira("h1", p1["val"]["h"], 384.44, 0.1)
mira("wb = h2-h1", P["2"]["val"]["h"] - p1["val"]["h"], 3.03, 0.02)
print("    turbina 3 MPa 350 C -> 75 kPa, eta = 1")
p3 = punto("Agua y vapor A4-7", {"T": 623.15, "P": 3000.0})
pags, sal = isen(2, 1, ["2", "", "0.075", "1"])
mira("h3", p3["val"]["h"], 3116.1, 0.6)
mira("h4", P["4"]["val"]["h"], 2403.0, 1.0)
mira("x4", P["4"]["val"]["x"], 0.8861, 0.002)
print("    lista de puntos:", ns["ids_orden"]())

# (d) R-134a: vapor saturado a 0.14 MPa -> 0.8 MPa (Cengel ej. 11-1)
print("(d) R-134a vapor sat. 0.14 MPa -> 0.8 MPa, eta = 1")
ns["PUNTOS"].clear()
p1 = punto("R-134a", {"P": 140.0, "x": 1.0})
pags, sal = isen(2, 0, ["1", "", "800", "1"])
mira("h2s-h1", P["2s"]["val"]["h"] - p1["val"]["h"], 36.23, 0.3)
mira("T2 (C)", P["2"]["val"]["T"] - 273.15, 38.99, 0.3)
muestra(pags[:2])

# (e) Avisos
print("(e) Avisos")
ns["PUNTOS"].clear()
r, sal = isen(2, 0, ["1"])
print("  sin puntos:", r, [s[1] for s in sal if s[0] == "out"][-2:])
p1 = punto("Aire", {"T": 300.0})                         # aire con 1 dato: sin s
r, sal = isen(2, 0, ["2", ""])
print("  sin s:", r, [s[1] for s in sal if s[0] == "out"][-2:])
p2 = punto("Aire", {"T": 300.0, "P": 1000.0})
pags, sal = isen(2, 0, ["1", "", "500", "0.85"])    # compresor que expande
print("  aviso P2<P1:", pags[2])
pags, sal = isen(2, 0, ["1", "9", "2", "", "1e-9", "0", "1.5", "150", "85"])
print("  P2 absurda:", pags, [s[1] for s in sal if s[0] == "out"][-3:])
print("  eta 85 ->", ns["evalua"]("85", 1, 0) / 100)
r, sal = isen(2, 0, ["2", "2", "100", "0.9"])
print("  turbina aire 300 K 1000->100 kPa:", r, [s[1] for s in sal if s[0] == "out"][-2:])
# Turbina de gas: 1400 K y 1000 kPa -> 100 kPa. Tabla A-17: Pr pasa de 450.5
# a 45.05, que da T2s = 787.7 K y h2s = 808.5 kJ/kg
print("    turbina de gas 1400 K 1000 -> 100 kPa, eta = 0.9")
p5 = punto("Aire", {"T": 1400.0, "P": 1000.0})
r, sal = isen(2, 0, ["2", "", "100", "0.9"])
n = str(ns["siguiente"]() - 1)          # numero que recibio la salida
mira("h entrada", p5["val"]["h"], 1515.42, 0.5)
mira("T2s (K)", P[n + "s"]["val"]["T"], 787.7, 0.5)
mira("h2s", P[n + "s"]["val"]["h"], 808.5, 0.6)
print("  lista:", ns["ids_orden"]())
print("FALLOS:", fallos)
sys.exit(1 if fallos else 0)
