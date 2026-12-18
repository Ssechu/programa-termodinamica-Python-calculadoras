# Compara el programa viejo y el nuevo con las mismas entradas: los
# resultados deben ser identicos salvo el titulo (ahora lleva el numero de
# punto) y, en aire humedo, la linea de P que paso a la ultima pagina.
# Las lineas se comparan en orden, sin mirar donde cae el cambio de pagina
# (el viejo tenia paginas de 5 lineas y el nuevo de 6); aparte se comprueba
# que ninguna pagina nueva pasa de LINEAS ni empieza por una linea "  = ...".
import sys
from harness import carga, corre, impresas, PROGRAMA, ANTERIOR

viejo = carga(ANTERIOR)
nuevo = carga(PROGRAMA)
G = viejo["GASES"]
# En el programa nuevo los refrigerantes estan en un submenu (REFRIS)
GN = {}
for g in nuevo["GASES"] + nuevo["REFRIS"]:
    GN[g[0]] = g
ABREV = nuevo["ABREV"]

# (indice de sustancia 1.., ut, up, entradas)
CASOS = [
    # Aire
    (1, 1, 0, ["1", "300"]), (1, 1, 0, ["1 2", "300", "100"]),
    (1, 1, 0, ["2 3", "100", "0.861"]), (1, 1, 0, ["2 6", "800", "2.2"]),
    (1, 1, 0, ["3 6", "0.5", "2.5"]), (1, 1, 0, ["5", "500"]),
    (1, 1, 0, ["4 2", "300", "500"]), (1, 1, 0, ["8", "9.2672"]),
    (1, 1, 0, ["9 2", "200", "100"]), (1, 1, 0, ["7 2", "2.3", "300"]),
    (1, 1, 0, ["1", "5000"]), (1, 2, 3, ["1 2", "25", "1"]),
    (1, 2, 1, ["2 6", "0.8", "2.4"]),
    # Otros gases
    (2, 1, 0, ["1 2", "250", "100"]), (3, 1, 0, ["1 2", "500", "200"]),
    (4, 1, 0, ["5 2", "500", "100"]), (5, 1, 0, ["1 2", "400", "100"]),
    (6, 1, 0, ["1 2", "300", "100"]), (7, 1, 0, ["1 2", "600", "10"]),
    (7, 2, 2, ["2 6", "1", "11"]),
    # Agua
    (8, 2, 1, ["1 2", "400", "3"]), (8, 2, 1, ["1 2", "50", "5"]),
    (8, 2, 1, ["1 3", "100", "0.5"]), (8, 2, 1, ["2 3", "0.075", "0"]),
    (8, 2, 1, ["2 6", "0.05", "2500"]), (8, 2, 1, ["2 7", "0.01", "6.5"]),
    (8, 2, 1, ["1 6", "200", "2900"]), (8, 2, 1, ["1 7", "200", "7"]),
    (8, 2, 1, ["1 4", "200", "0.5"]), (8, 2, 1, ["6 7", "3000", "6.8"]),
    (8, 2, 1, ["3 6", "0.9", "2400"]), (8, 2, 1, ["4 5", "0.2", "2600"]),
    (8, 2, 1, ["1 2", "370", "20"]), (8, 2, 1, ["2 6", "0.05", "9999"]),
    (8, 1, 2, ["1 2", "673.15", "30"]), (8, 2, 0, ["3 7", "0", "1.5"]),
    (8, 2, 0, ["2 7", "75", "1.2132"]),
    # Refrigerantes
    (10, 2, 0, ["1 3", "-10", "1"]), (10, 2, 0, ["2 6", "800", "280"]),
    (10, 2, 0, ["2 7", "800", "1.75"]), (10, 2, 0, ["1 2", "40", "500"]),
    (10, 2, 0, ["1 6", "20", "300"]), (10, 2, 1, ["2 3", "0.14", "1"]),
    (11, 2, 0, ["1 3", "0", "0.5"]), (12, 2, 0, ["2 3", "200", "1"]),
    (13, 2, 0, ["1 2", "30", "1000"]), (10, 2, 0, ["3 6", "0.5", "300"]),
    (10, 2, 0, ["4 6", "0.1", "300"]),
    # Aire humedo
    (9, 2, 0, ["", "1 2", "25", "60"]), (9, 2, 0, ["", "1 4", "30", "20"]),
    (9, 2, 0, ["95", "1 3", "20", "8"]), (9, 2, 0, ["", "2 6", "50", "60"]),
    (9, 2, 0, ["", "1 2", "25", "100"]), (9, 2, 0, ["", "4 5", "20", "15"]),
]


def viejo_paginas(i, ut, up, ent):
    g = G[i - 1]
    if g[1] is None:
        return corre(viejo, viejo["agua"], (ut, up), ent)
    if g[1] == "PSI":
        return corre(viejo, viejo["psicro"], (), ent)
    if g[1] == "REF":
        return corre(viejo, viejo["refri"], (g[0], ut, up), ent)
    return corre(viejo, viejo["gas"], (g, ut, up), ent)


def nuevo_paginas(i, ut, up, ent):
    g = GN[G[i - 1][0]]
    if g[1] is None:
        f, a = nuevo["agua"], (g, ut, up)
    elif g[1] == "PSI":
        f, a = nuevo["psicro"], (g,)
    elif g[1] == "REF":
        f, a = nuevo["refri"], (g, ut, up)
    else:
        f, a = nuevo["gas"], (g, ut, up)
    pt, sal, sob = corre(nuevo, f, a, ent)
    if pt is None:
        return None, sal, sob, None
    nuevo["guarda"](pt)
    return nuevo["pags_de"](pt, up), sal, sob, pt


def plano(pags):
    # Todas las lineas de las paginas, en orden
    return [l for p in pags for l in p]


def paginas_bien(pags):
    # Ninguna pagina pasa de LINEAS lineas ni empieza por una continuacion
    return all(0 < len(p) <= nuevo["LINEAS"] and p[0][:1] != " " for p in pags)


fallos = 0
for n, (i, ut, up, ent) in enumerate(CASOS):
    pv, sv, sobv = viejo_paginas(i, ut, up, ent)
    pn, sn, sobn, pt = nuevo_paginas(i, ut, up, ent)
    assert sobv == sobn, (n, sobv, sobn)
    if pv is None or pn is None:
        ok = pv is None and pn is None and impresas(sv) == impresas(sn)
        if not ok:
            fallos += 1
            print("FALLO aviso", n, impresas(sv), impresas(sn))
        else:
            print("caso %2d aviso igual: %s" % (n, " ".join(impresas(sv)[-2:])))
        continue
    pid = pt["id"]
    if G[i - 1][1] == "PSI":
        # Aire humedo: titulo nuevo y P movida a la ultima pagina
        assert pn[0][0] == pid + ": Aire humedo", pn[0][0]
        plano_v = [l for p in pv for l in p][1:]
        plano_n = [l for p in pn for l in p][1:]
        lp = [l for l in plano_n if l.startswith("P = ")]
        assert len(lp) == 1
        plano_n.remove(lp[0])
        assert pv[0][0].startswith("Aire humedo P=")
        assert lp[0] == "P = %s kPa" % pv[0][0].split("P=")[1], (lp, pv[0][0])
        ok = plano_v == plano_n
    else:
        tv = pv[0][0]
        esperado = pid + ": " + tv
        if len(esperado) > 21:
            esperado = pid + ": " + ABREV.get(tv, tv)
        ok = pn[0][0] == esperado[:21]
        ok = ok and plano(pv)[1:] == plano(pn)[1:]
    ok = ok and paginas_bien(pn)
    if not ok:
        fallos += 1
        print("FALLO", n, i, ent)
        print(" viejo:", pv)
        print(" nuevo:", pn)
    else:
        print("caso %2d igual (%s) -> %s" % (n, G[i - 1][0], pn[0][0]))

# Tabla 3 (cp y cv medios) con T en K y en C
for ut, ent in ((1, ["2", "1", "300", "500"]), (2, ["2", "3", "25", "300"])):
    pv = corre(viejo, viejo["tablas"], (ut, 0), ent)[0]
    pn = corre(nuevo, nuevo["tablas"], (ut, 0), ent)[0]
    if pv != pn:
        fallos += 1
        print("FALLO tabla3", pv, pn)
    else:
        print("tabla3 ut=%d igual" % ut)
print("FALLOS:", fallos, "de", len(CASOS) + 2)
sys.exit(1 if fallos else 0)
