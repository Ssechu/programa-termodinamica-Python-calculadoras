# TERMODINAMICA DE GASES IDEALES - Casio fx-CG50 (MicroPython). Solo ASCII.
# Eliges las 2 variables que conoces (T, P, v, u, h, s) y calcula el resto.
#
# DE DONDE SALEN LOS DATOS (NO son las tablas del libro, se CALCULAN):
#  - Polinomios NASA de 7 coeficientes de GRI-Mech 3.0 (ficheros de Cantera).
#  - Vapor de agua desde 500 K: ajuste Shomate de NIST-JANAF.
#  - (H298 - H0) de cada gas (kJ/kmol): h y u respecto a 0 K, como las
#    tablas de gas ideal de los libros.
#  - Aire = mezcla de N2, O2 y Ar. Su s0 usa la misma referencia que la
#    tabla A-17 de Cengel (s0 = 1.70203 kJ/kgK a 300 K).
# s0 es la entropia a 1 atm. Modelo de gas ideal: pv = RT.
# AGUA: ecuaciones IAPWS-IF97 (Industrial Formulation 1997). Eliges 2 de
# T, P, x, v, u, h, s y calcula el resto: liquido comprimido, mezcla
# saturada y vapor sobrecalentado (menos la region cercana al punto critico).
#
# PANTALLA: la consola de la fx-CG50 deja leer 7 lineas y no deja subir
# mientras espera un dato. Por eso todo sale en paginas de 6 lineas (mas
# la pregunta) de 21 caracteres como maximo: Enter = pagina siguiente,
# p = anterior. Un dato no se separa de su linea "  = ..." al pasar pagina.
# En los menus largos (sustancias, tablas), Enter = ver mas opciones.
# AIRE HUMEDO: psicrometria (ASHRAE): T seca, phi, w, T humeda, T rocio, h.
# T humeda con agua si sale >= 0 C; si no, bulbo de hielo (como ASHRAE).
# REFRIGERANTES R-134a, R-22, R-717, R-12, R-502 y R-13: ecuaciones de
# Helmholtz ajustadas a las tablas del cuadernillo (las del apendice del
# final; el R-134a, a la Tabla 10) y con su misma referencia de h y s.
# Pareja con T, P o x.
# En el menu de sustancias van juntos: "Refrigerantes" y luego cual.
# DATOS TABLAS 2 a 5 del cuadernillo: M y punto critico, cp y cv medios
# con las rectas de la tabla 3, hf, gf y s0 a 298 K, y combustibles.
# MEMORIA DE PUNTOS: cada punto calculado se guarda con un numero (1, 2,
# 3...). Al pedir un dato se puede escribir s1, h2, T3, P1, x2... en vez de
# copiar el numero a mano (T y P salen en las unidades de la pregunta).
# OPERACIONES en cualquier dato: 25+273.15, 1.5*101.325, (h1+h2)/2...
# Escribe ? al pedir un numero para ver la ayuda.
# RENDIMIENTO ISENTROPICO: con el punto de entrada, P2 y eta_s calcula el
# estado isentropico (2s) y el real (2) de un compresor/bomba o turbina.
# AL TERMINAR UN PUNTO: 1 otro punto de la misma sustancia, 2 otra
# sustancia, 3 rendimiento isentropico, 4 memoria de puntos (ver o borrar),
# 5 ver otra vez, 6 unidades, 7 salir.
# COMO EJECUTARLO: app Python > elige TERMO en la lista > F1 (RUN).
from math import log, exp, sqrt

RU = 8.314     # kJ/(kmol K)
P0 = 101.325   # 1 atm en kPa

# Por especie: (M kg/kmol, H298-H0 kJ/kmol, Tmin valido K,
#               coeficientes 200-1000 K, coeficientes 1000-3500 K)
ESP = {
    "N2": (28.013, 8670.0, 300.0,
           [3.298677, 0.0014082404, -3.963222e-06, 5.641515e-09, -2.444854e-12, -1020.8999, 3.950372],
           [2.92664, 0.0014879768, -5.68476e-07, 1.0097038e-10, -6.753351e-15, -922.7977, 5.980528]),
    "O2": (31.999, 8680.0, 200.0,
           [3.78245636, -0.00299673416, 9.84730201e-06, -9.68129509e-09, 3.24372837e-12, -1063.94356, 3.65767573],
           [3.28253784, 0.00148308754, -7.57966669e-07, 2.09470555e-10, -2.16717794e-14, -1088.45772, 5.45323129]),
    "H2": (2.016, 8468.0, 200.0,
           [2.34433112, 0.00798052075, -1.9478151e-05, 2.01572094e-08, -7.37611761e-12, -917.935173, 0.683010238],
           [3.3372792, -4.94024731e-05, 4.99456778e-07, -1.79566394e-10, 2.00255376e-14, -950.158922, -3.20502331]),
    "CO": (28.011, 8671.0, 200.0,
           [3.57953347, -0.00061035368, 1.01681433e-06, 9.07005884e-10, -9.04424499e-13, -14344.086, 3.50840928],
           [2.71518561, 0.00206252743, -9.98825771e-07, 2.30053008e-10, -2.03647716e-14, -14151.8724, 7.81868772]),
    "CH4": (16.043, 10016.0, 200.0,
           [5.14987613, -0.0136709788, 4.91800599e-05, -4.84743026e-08, 1.66693956e-11, -10246.6476, -4.64130376],
           [0.074851495, 0.0133909467, -5.73285809e-06, 1.22292535e-09, -1.0181523e-13, -9468.34459, 18.437318]),
    "H2O": (18.015, 9904.0, 200.0,
           [4.19864056, -0.0020364341, 6.52040211e-06, -5.48797062e-09, 1.77197817e-12, -30293.7267, -0.849032208],
           [3.03399249, 0.00217691804, -1.64072518e-07, -9.7041987e-11, 1.68200992e-14, -30004.2971, 4.9667701]),
    "AR": (39.948, 6197.0, 300.0,
           [2.5, 0.0, 0.0, 0.0, 0.0, -745.375, 4.366],
           [2.5, 0.0, 0.0, 0.0, 0.0, -745.375, 4.366]),
}

# Los polinomios NASA de O2, H2, CO, H2O y CH4 dan la entropia a 1 bar. Este
# valor (kJ/kmol K) se resta a s0 para dejarla a 1 atm, como las tablas.
SOFF = {'O2': 0.0993, 'H2': 0.1024, 'CO': 0.1018, 'H2O': 0.093, 'CH4': 0.2183, 'N2': 0.0, 'AR': 0.0}

# Vapor de agua a partir de 500 K: ajuste Shomate de NIST-JANAF, que reproduce
# las tablas del libro mejor que el polinomio NASA a alta temperatura.
# (T min, T max, A, B, C, D, E, F, G, H)
SHO = [(500.0, 1700.0, 30.09200, 6.832514, 6.793435, -2.534480, 0.082139,
        -250.8810, 223.3967, -241.8264),
       (1700.0, 6000.0, 41.96426, 8.622053, -1.499780, 0.098119, -11.15764,
        -272.1797, 219.7809, -241.8264)]

# (nombre, [(especie, fraccion molar)], M para R, nota, s0 de referencia a 300 K)
GASES = [
    ("Aire", [("N2", 0.7812), ("O2", 0.2095), ("AR", 0.0093)], 28.97, "", 1.70203),
    ("Nitrogeno (N2)", [("N2", 1.0)], 28.013, "", None),
    ("Oxigeno (O2)", [("O2", 1.0)], 31.999, "", None),
    ("CO", [("CO", 1.0)], 28.011, "", None),
    ("Hidrogeno (H2)", [("H2", 1.0)], 2.016, "", None),
    ("Metano (CH4)", [("CH4", 1.0)], 16.043, "", None),
    ("Vapor ideal A-23", [("H2O", 1.0)], 18.015, "No vale cerca de sat.", None),
    ("Agua y vapor A4-7", None, 18.015, "", None),
    ("Aire humedo psicro", "PSI", 28.966, "", None),
    ("Refrigerantes", "REFS", 0, "", None),
    ("Datos tablas 2 a 5", "TAB", 0, "", None),
]
# Submenu de refrigerantes (las ecuaciones estan en REFS, con el mismo nombre)
REFRIS = [
    ("R-134a", "REF", 102.03, "", None),
    ("R-22", "REF", 86.47, "", None),
    ("R-717 NH3", "REF", 17.03, "", None),
    ("R-12", "REF", 120.91, "", None),
    ("R-502", "REF", 111.63, "", None),
    ("R-13", "REF", 104.46, "", None),
]

# Unidades de presion: (nombre, factor para pasar a kPa)
UP = [("kPa", 1.0), ("MPa", 1000.0), ("bar", 100.0), ("atm", 101.325)]

# Variables que se pueden elegir (el aire anade Pr y vr de la tabla A-17)
VARS = ["T", "P", "v", "u", "h", "s", "s0"]
VARS_AIRE = ["T", "P", "v", "u", "h", "s", "s0", "Pr", "vr"]
# Las que dependen solo de T: con una sola de ellas basta para dar el estado
TV = ("T", "u", "h", "s0", "Pr", "vr")
DESC = {"T": "temperatura", "P": "presion", "v": "vol. especifico",
        "u": "energia interna", "h": "entalpia", "s": "entropia",
        "s0": "entropia s0", "Pr": "presion relativa", "vr": "volumen relativo"}


# ---------- FORMULAS (por kmol) ----------
def coef(e, T):
    # Coeficientes del tramo de temperatura que corresponde
    if T < 1000.0:
        return ESP[e][3]
    return ESP[e][4]


def sho(T):
    # Fila de coeficientes Shomate que corresponde a T (vapor de agua)
    if T < 1700.0:
        return SHO[0]
    return SHO[1]


def cp_mol(e, T):
    # cp = R (a1 + a2 T + a3 T^2 + a4 T^3 + a5 T^4)
    if e == "H2O" and T >= 500.0:
        q = sho(T)
        t = T / 1000.0
        return q[2] + t * (q[3] + t * (q[4] + t * q[5])) + q[6] / (t * t)
    a = coef(e, T)
    return RU * (a[0] + T * (a[1] + T * (a[2] + T * (a[3] + T * a[4]))))


def ent(a, T):
    # H = R T (a1 + a2 T/2 + a3 T^2/3 + a4 T^3/4 + a5 T^4/5 + a6/T)
    return RU * T * (a[0] + T * (a[1] / 2 + T * (a[2] / 3 + T * (a[3] / 4
                     + T * a[4] / 5))) + a[5] / T)


def h_mol(e, T):
    # Entalpia respecto a 0 K: H(T) - H(298.15) + (H298 - H0)
    if e == "H2O" and T >= 500.0:
        q = sho(T)
        t = T / 1000.0
        return ESP[e][1] + 1000.0 * (q[2] * t + q[3] * t * t / 2 + q[4] * t ** 3 / 3
                                     + q[5] * t ** 4 / 4 - q[6] / t + q[7] - q[9])
    return ent(coef(e, T), T) - ent(coef(e, 298.15), 298.15) + ESP[e][1]


def s_mol(e, T):
    # Entropia absoluta a 1 atm
    if e == "H2O" and T >= 500.0:
        q = sho(T)
        t = T / 1000.0
        return (q[2] * log(t) + q[3] * t + q[4] * t * t / 2 + q[5] * t ** 3 / 3
                - q[6] / (2 * t * t) + q[8] - RU * log(1.01325))
    a = coef(e, T)
    return RU * (a[0] * log(T) + T * (a[1] + T * (a[2] / 2 + T * (a[3] / 3
                 + T * a[4] / 4))) + a[6]) - SOFF[e]


def mezcla(comp, T):
    # Suma ponderada por fraccion molar: devuelve (cp, h, s0) por kmol
    cp = 0.0
    h = 0.0
    s = 0.0
    for e, y in comp:
        cp = cp + y * cp_mol(e, T)
        h = h + y * h_mol(e, T)
        s = s + y * s_mol(e, T)
    return cp, h, s


def estado(g, T):
    # Propiedades que dependen solo de T, por kg: (cp, h, u, s0, R)
    nombre, comp, M, nota, sref = g
    cp, h, s0 = mezcla(comp, T)
    if sref is not None:
        # Referencia de s0 del aire (tabla A-17): s0(300 K) = sref
        s0 = s0 - mezcla(comp, 300.0)[2] + sref * M
    R = RU / M
    h = h / M
    return cp / M, h, h - R * T, s0 / M, R


# ---------- PRESION Y VOLUMEN RELATIVOS DEL AIRE (tabla A-17) ----------
PR300 = 1.3860   # Pr del aire a 300 K en la tabla A-17 (normalizacion)


def prvr(g, T):
    # Presion relativa Pr = Pr(300 K) exp((s0 - s0(300 K)) / R)
    # y volumen relativo vr = 2.87 T / Pr, con R = 0.2870 kJ/kgK
    s0 = estado(g, T)[3]
    s300 = estado(g, 300.0)[3]
    Pr = PR300 * exp((s0 - s300) / 0.287)
    return Pr, 2.87 * T / Pr


# ---------- RESOLVER LAS VARIABLES CONOCIDAS (1 o 2) ----------
def valor(g, tipo, T, v):
    # Funcion de T (creciente) que se iguala al dato conocido
    cp, h, u, s0, R = estado(g, T)
    if tipo == "h":
        return h
    if tipo == "u":
        return u
    if tipo == "s0":
        return s0
    if tipo == "Pr":
        return prvr(g, T)[0]
    if tipo == "vr":
        return -prvr(g, T)[1]
    # "sv": s con v conocido, P = R T / v
    return s0 - R * log(R * T / (v * P0))


def busca_T(g, tipo, objetivo, v):
    # Biseccion entre 200 y 3500 K. Devuelve None si no hay solucion.
    lo = 200.0
    hi = 3500.0
    if objetivo < valor(g, tipo, lo, v) or objetivo > valor(g, tipo, hi, v):
        return None
    for i in range(55):
        mid = (lo + hi) / 2
        if valor(g, tipo, mid, v) < objetivo:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def resuelve(g, k):
    # k: dict con 1 o 2 variables conocidas, en K, kPa, m3/kg, kJ/kg, kJ/kgK
    # (Pr y vr no tienen unidades). Devuelve (T, P) o un texto de error.
    # Con una sola variable (que dependa solo de T), P sale como None.
    R = RU / g[2]
    tv = []
    for c in k:
        if c in TV:
            tv.append(c)
    if len(tv) > 1:
        return "Dependientes: solo dependen de T"
    if len(tv) == 0 and len(k) < 2:
        return "Con 1 dato usa T, u, h, s0, Pr o vr"
    if len(tv) == 1:
        c = tv[0]
        if c == "T":
            T = k["T"]
        elif c == "vr":
            T = busca_T(g, "vr", -k["vr"], 0)
        else:
            T = busca_T(g, c, k[c], 0)
    elif "P" in k and "v" in k:
        T = k["P"] * k["v"] / R
    elif "P" in k and "s" in k:
        T = busca_T(g, "s0", k["s"] + R * log(k["P"] / P0), 0)
    else:
        T = busca_T(g, "sv", k["s"], k["v"])
    if T is None or T < 200.0 or T > 3500.0:
        return "T fuera de 200-3500 K"
    if len(k) == 1:
        return T, None
    if "P" in k:
        P = k["P"]
    elif "v" in k:
        P = R * T / k["v"]
    else:
        P = P0 * exp((estado(g, T)[3] - k["s"]) / R)
    return T, P


# ---------- PANTALLA Y ENTRADAS ----------
ANCHO = 21     # caracteres por linea de la consola
LINEAS = 6     # lineas por pagina (la pantalla deja leer 7 con la pregunta)


def lineas_de(texto):
    # Parte un texto en lineas de ANCHO caracteres como maximo
    out = []
    linea = ""
    for pal in texto.split(" "):
        if linea == "":
            nueva = pal
        else:
            nueva = linea + " " + pal
        if len(nueva) <= ANCHO or linea == "":
            linea = nueva
        else:
            out.append(linea)
            linea = pal
    out.append(linea)
    return out


def avisa(texto):
    # Imprime un aviso partido en lineas cortas
    for l in lineas_de(texto):
        print(l)


def trozos(lineas, n):
    # Reparte una lista de lineas en paginas de n lineas
    pags = []
    for i in range(0, len(lineas), n):
        pags.append(lineas[i:i + n])
    return pags


def en_paginas(lineas):
    # Reparte lineas en paginas de LINEAS como maximo sin separar un dato
    # de sus lineas de continuacion (las que empiezan por espacio, como
    # "  = 25 C"). Una lista dentro de la lista (un aviso de varias lineas,
    # otra solucion) tambien va entera en la misma pagina, y una lista
    # vacia obliga a empezar pagina nueva.
    bloques = []
    for x in lineas:
        if isinstance(x, list):
            bloques.append(x)
        elif x[:1] == " " and len(bloques) > 0:
            bloques[-1] = bloques[-1] + [x]
        else:
            bloques.append([x])
    pags = []
    pag = []
    for b in bloques:
        if len(b) == 0:
            if len(pag) > 0:
                pags.append(pag)
                pag = []
            continue
        if len(pag) + len(b) > LINEAS and len(pag) > 0:
            pags.append(pag)
            pag = []
        pag = pag + b
        while len(pag) > LINEAS:
            # Un bloque mas largo que una pagina se parte
            pags.append(pag[:LINEAS])
            pag = pag[LINEAS:]
    if len(pag) > 0:
        pags.append(pag)
    return pags


def paginas(pags):
    # Muestra paginas de LINEAS lineas: Enter = siguiente, p = anterior
    i = 0
    while i < len(pags):
        for l in pags[i]:
            print(l)
        r = input("[Ent]sig [p]ant ")
        if r == "p" and i > 0:
            i = i - 1
        else:
            i = i + 1


def pide(texto, ut=1, up=0):
    # Pide un numero y repite si lo escrito no es valido. Admite
    # operaciones (25+273.15) y valores de puntos guardados (s1, h2s...).
    # ut, up: unidades de T y P de la pregunta (en ellas salen T1, P2...).
    # ? = ayuda
    while True:
        txt = input(texto)
        if txt == "?":
            paginas(AYUDA)
            continue
        try:
            return evalua(txt, ut, up)
        except Exception as e:
            avisa(mensaje(e))


# ---------- OPERACIONES EN LAS ENTRADAS ----------
# Un dato puede ser una operacion con numeros, + - * / ** (o ^),
# parentesis, ln( o log( (los dos son el logaritmo neperiano), exp( y
# sqrt(, y valores de puntos guardados: variable + numero de punto (s1,
# h2, T3...), con una s al final para el estado isentropico (h2s). El s0
# del punto 1 se escribe s01 (los numeros de punto no empiezan por 0).
# Se evalua con la prioridad de siempre (descenso recursivo):
#   expr = term + term - ...      term = fact * fact / ...
#   fact = -fact o base ** fact   base = numero, punto, funcion o (expr)
DIGITOS = "0123456789"
LETRAS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
# Variables de un punto que se pueden usar (en minusculas -> nombre real)
NOMBRES = {"t": "T", "p": "P", "v": "v", "u": "u", "h": "h", "s": "s",
           "x": "x", "s0": "s0", "pr": "Pr", "vr": "vr", "cp": "cp",
           "cv": "cv", "r": "R", "k": "k", "phi": "phi", "w": "w",
           "tw": "Tw", "tr": "Tr"}
FUNCS = ("ln", "log", "exp", "sqrt")
AYUDA = [["Puedes escribir:", "25+273.15", "1.5*101.325", "(h1+h2)/2",
          "T1*(P2/P1)**0.2857"],
         ["Punto guardado: letra", "y numero: s1 h2 T3", "P1 x2 Pr1 w1 cp1 k1",
          "Isentropico: h2s", "s0 del punto 1: s01"],
         ["T y P salen en las", "unidades de la", "pregunta.",
          "ln( exp( sqrt(", "^ es igual que **"]]


def tokens(txt):
    # Parte el texto en numeros ("n", valor), valores de puntos
    # ("v", variable, numero de punto) y signos ("o", signo)
    out = []
    i = 0
    n = len(txt)
    while i < n:
        c = txt[i]
        if c == " ":
            i = i + 1
        elif c in DIGITOS or c == ".":
            j = i
            while j < n and (txt[j] in DIGITOS or txt[j] == "."):
                j = j + 1
            if j < n and txt[j] in "eE":
                # Exponente (1.5e-3)
                m = j + 1
                if m < n and txt[m] in "+-":
                    m = m + 1
                if m < n and txt[m] in DIGITOS:
                    while m < n and txt[m] in DIGITOS:
                        m = m + 1
                    j = m
            try:
                out.append(("n", float(txt[i:j])))
            except ValueError:
                raise ValueError("Numero mal escrito")
            i = j
        elif c in LETRAS:
            j = i
            while j < n and txt[j] in LETRAS:
                j = j + 1
            m = j
            while m < n and txt[m] in DIGITOS:
                m = m + 1
            num = txt[j:m]
            # Una s detras del numero es el estado isentropico (h2s)
            if num != "" and m < n and txt[m] in "sS":
                if m + 1 == n or txt[m + 1] not in LETRAS + DIGITOS:
                    num = num + "s"
                    m = m + 1
            out.append(("v", txt[i:j], num))
            i = m
        elif txt[i:i + 2] == "**":
            out.append(("o", "^"))
            i = i + 2
        elif c in "+-*/^()":
            out.append(("o", c))
            i = i + 1
        elif c == ",":
            raise ValueError("Usa punto decimal, no coma")
        else:
            raise ValueError("No vale el signo " + c)
    return out


def mira(st):
    # Siguiente elemento sin avanzar (None si se acabo).
    # st = [elementos, posicion, unidad de T, unidad de P]
    if st[1] < len(st[0]):
        return st[0][st[1]]
    return None


def ev_expr(st):
    # Sumas y restas
    v = ev_term(st)
    while True:
        t = mira(st)
        if t == ("o", "+"):
            st[1] = st[1] + 1
            v = v + ev_term(st)
        elif t == ("o", "-"):
            st[1] = st[1] + 1
            v = v - ev_term(st)
        else:
            return v


def ev_term(st):
    # Productos y divisiones
    v = ev_fact(st)
    while True:
        t = mira(st)
        if t == ("o", "*"):
            st[1] = st[1] + 1
            v = v * ev_fact(st)
        elif t == ("o", "/"):
            st[1] = st[1] + 1
            d = ev_fact(st)
            if d == 0:
                raise ValueError("Division por cero")
            v = v / d
        else:
            return v


def ev_fact(st):
    # Signo delante y potencias, como en Python: -2**2 = -4, 2**3**2 = 2**9
    t = mira(st)
    if t == ("o", "-"):
        st[1] = st[1] + 1
        return -ev_fact(st)
    if t == ("o", "+"):
        st[1] = st[1] + 1
        return ev_fact(st)
    v = ev_base(st)
    if mira(st) == ("o", "^"):
        st[1] = st[1] + 1
        e = ev_fact(st)
        if v == 0 and e < 0:
            raise ValueError("0 elevado a negativo")
        if v < 0 and abs(e) < 1e9 and e != int(e):
            raise ValueError("Negativo elevado a no entero")
        v = v ** e
    return v


def ev_base(st):
    # Numero, valor de un punto, funcion o parentesis
    t = mira(st)
    if t is None:
        raise ValueError("Falta un numero al final")
    st[1] = st[1] + 1
    if t[0] == "n":
        return t[1]
    if t == ("o", "("):
        v = ev_expr(st)
        cierra(st)
        return v
    if t[0] == "o":
        raise ValueError("Sobra el signo " + t[1])
    f = t[1].lower()
    if f in FUNCS:
        if t[2] != "" or mira(st) != ("o", "("):
            raise ValueError("Escribe " + f + "(...)")
        st[1] = st[1] + 1
        a = ev_expr(st)
        cierra(st)
        return funcion(f, a)
    return valor_punto(t[1], t[2], st[2], st[3])


def cierra(st):
    # Comprueba que viene el ) que cierra el parentesis
    if mira(st) != ("o", ")"):
        raise ValueError("Falta cerrar parentesis")
    st[1] = st[1] + 1


def funcion(f, a):
    # ln (o log), exp y sqrt, comprobando antes que se puedan calcular
    if f == "exp":
        if a > 700:
            raise ValueError("exp demasiado grande")
        return exp(a)
    if f == "sqrt":
        if a < 0:
            raise ValueError("Raiz de un negativo")
        return sqrt(a)
    if a <= 0:
        raise ValueError("ln de un numero <= 0")
    return log(a)


def evalua(txt, ut, up):
    # Valor de lo escrito (operacion con numeros y puntos guardados)
    st = [tokens(txt), 0, ut, up]
    if len(st[0]) == 0:
        raise ValueError("Escribe un numero")
    v = ev_expr(st)
    if st[1] < len(st[0]):
        raise ValueError("Revisa la operacion (falta un signo?)")
    v = float(v)
    if v - v != 0:
        # infinito o "no es un numero"
        raise ValueError("Resultado no valido")
    return v


def norm_id(txt):
    # Numero de punto escrito -> clave de PUNTOS: "01" -> "1", "2S" -> "2s"
    txt = txt.strip().lower()
    suf = ""
    if txt[-1:] == "s":
        suf = "s"
        txt = txt[:-1]
    if txt == "":
        raise ValueError("No es un punto")
    for c in txt:
        if c not in DIGITOS:
            raise ValueError("No es un punto")
    return str(int(txt)) + suf


def valor_punto(nom, num, ut, up):
    # Valor de la variable nom del punto num, en las unidades de la pregunta
    c = NOMBRES.get(nom.lower())
    if c is None:
        raise ValueError("No conozco " + nom)
    if c == "s" and num == "0":
        raise ValueError("s0 del punto 1: s01")
    if c == "s" and len(num) > 1 and num[0] == "0":
        c = "s0"           # s01 = s0 del punto 1
        num = num[1:]
    if num == "":
        raise ValueError("Falta el No. de punto: " + nom + "1")
    pid = norm_id(num)
    if pid not in PUNTOS:
        raise ValueError("No hay punto " + pid)
    x = PUNTOS[pid]["val"].get(c)
    if x is None:
        raise ValueError("El punto %s no tiene %s" % (pid, c))
    if c in ("T", "Tw", "Tr") and ut == 2:
        return x - 273.15
    if c == "P":
        return x / UP[up][1]
    return x


def mensaje(e):
    # Texto del error para mostrarlo
    if isinstance(e, ValueError):
        return str(e)
    if isinstance(e, ZeroDivisionError):
        return "Division por cero"
    if isinstance(e, OverflowError):
        return "Numero demasiado grande"
    return "Operacion no valida"


def pide_op(texto, n):
    # Pide un entero entre 1 y n
    while True:
        x = int(pide(texto))
        if 1 <= x <= n:
            return x
        print("Elige 1 a %d" % n)


def unidades():
    # Devuelve (unidad de T, unidad de P) elegidas
    print("T en: 1=K 2=C")
    ut = pide_op("T: ", 2)
    print("P en: 1=kPa 2=MPa")
    print("3=bar 4=atm")
    up = pide_op("P: ", 4) - 1
    return ut, up


def etiqueta(c, ut, up):
    # Texto de la variable con su unidad, para pedir su valor
    if c == "T":
        if ut == 1:
            return "T [K]: "
        return "T [C]: "
    if c == "P":
        return "P [%s]: " % UP[up][0]
    if c == "v":
        return "v [m3/kg]: "
    if c == "s":
        return "s [kJ/kgK]: "
    if c == "s0":
        return "s0 [kJ/kgK]: "
    if c == "Pr":
        return "Pr: "
    if c == "vr":
        return "vr: "
    if c == "x":
        return "x (0 a 1): "
    return "%s [kJ/kg]: " % c


def pide_valor(c, ut, up, etq=None):
    # Pide el valor y lo pasa a unidades internas (K, kPa, ...).
    # etq: texto de la pregunta (por defecto, el de la variable)
    if etq is None:
        etq = etiqueta(c, ut, up)
    while True:
        x = pide(etq, ut, up)
        if c == "T" and ut == 2:
            x = x + 273.15
        elif c == "P":
            x = x * UP[up][1]
        if (c in ("T", "P", "v", "Pr", "vr")) and x <= 0:
            print("Debe ser > 0")
        elif c == "x" and (x < 0 or x > 1):
            print("x entre 0 y 1")
        else:
            return x


def elige():
    # Menu de sustancias: 6 por pagina. Numero, o Enter para ver mas.
    # "Refrigerantes" abre su propio menu (0 vuelve a la lista general)
    while True:
        g = GASES[elige_de([x[0] for x in GASES])]
        if g[1] != "REFS":
            return g
        r = elige_ref()
        if r is not None:
            return r


def elige_ref():
    # Todos los refrigerantes en una pantalla, de dos en dos.
    # Devuelve su fila de REFRIS, o None con 0 (volver)
    n = len(REFRIS)
    pre = ""
    while True:
        for i in range(0, n, 2):
            fila = "%-12s" % ("%d %s" % (i + 1, REFRIS[i][0]))
            if i + 1 < n:
                fila = fila + "%d %s" % (i + 2, REFRIS[i + 1][0])
            print(fila.rstrip())
        print("0 Volver")
        txt = input(pre + "Refrigerante: ")
        pre = "?"
        try:
            k = int(float(txt))
        except ValueError:
            continue
        if k == 0:
            return None
        if 1 <= k <= n:
            return REFRIS[k - 1]


def elige_vars(claves, desc, tvars, minimo):
    # Pide las variables conocidas por su numero (ej. 1 2). ? = ayuda
    # minimo = 1: vale una sola si solo depende de T (las de tvars); 2: siempre dos
    n = len(claves)
    err = ""
    while True:
        fila = ""
        cuenta = 0
        for i in range(n):
            fila = fila + "%d %s  " % (i + 1, claves[i])
            cuenta = cuenta + 1
            if cuenta == 3 or i == n - 1:
                print(fila.rstrip())
                fila = ""
                cuenta = 0
        if err != "":
            avisa(err)
            err = ""
        if minimo == 1:
            txt = input("Cuales (1 o 2, ?): ")
        else:
            txt = input("Cuales (ej 1 2, ?): ")
        if txt == "?":
            lin = []
            for i in range(n):
                lin.append("%d %s %s" % (i + 1, claves[i], desc[claves[i]]))
            paginas(trozos(lin, LINEAS))
            continue
        partes = txt.replace(",", " ").split()
        if len(partes) == 1 and len(partes[0]) == 2:
            partes = [partes[0][0], partes[0][1]]
        nums = []
        try:
            for p in partes:
                nums.append(int(p))
        except ValueError:
            err = "Escribe numeros"
            continue
        if len(nums) < minimo or len(nums) > 2:
            err = "Escribe %d numeros" % minimo
            continue
        malo = False
        for x in nums:
            if x < 1 or x > n:
                malo = True
        if malo:
            err = "Numeros de 1 a %d" % n
        elif len(nums) == 2 and nums[0] == nums[1]:
            err = "Elige dos distintas"
        elif len(nums) == 1 and claves[nums[0] - 1] not in tvars:
            err = "Con 1 dato usa T, u, h, s0, Pr o vr"
        elif len(nums) == 2 and claves[nums[0] - 1] in tvars and claves[nums[1] - 1] in tvars:
            err = "Ambas dependen de T. Otra pareja"
        else:
            res = []
            for x in nums:
                res.append(claves[x - 1])
            return res


def marca(k, c):
    # Asterisco si la variable c es un dato
    if c in k:
        return "*"
    return ""


def gas(g, ut, up):
    # Gas ideal: 1 o 2 variables conocidas y calcula el resto.
    # Devuelve el punto calculado (None si hay un aviso)
    if g[0] == "Aire":
        lista = VARS_AIRE
    else:
        lista = VARS
    claves = elige_vars(lista, DESC, TV, 1)
    k = {}
    for c in claves:
        k[c] = pide_valor(c, ut, up)
    return resultado(calcula(g, k))


def pags_gas(pt, up):
    # Paginas de resultados de un punto de gas ideal
    g = pt["g"]
    k = pt["k"]
    T, P = pt["r"]
    aire = g[0] == "Aire"
    cp, h, u, s0, R = estado(g, T)
    cv = cp - R
    if aire:
        Pr, vr = prvr(g, T)
    if P is None:
        # 1 dato: solo salen las variables que dependen de T
        p1 = [titulo(pt, g[0]),
              "T = %.6g K%s" % (T, marca(k, "T")),
              "  = %.6g C" % (T - 273.15),
              "h = %.6g kJ/kg%s" % (h, marca(k, "h")),
              "u = %.6g kJ/kg%s" % (u, marca(k, "u"))]
        resto = ["s0 = %.6g kJ/kgK%s" % (s0, marca(k, "s0"))]
    else:
        v = R * T / P
        s = s0 - R * log(P / P0)
        p1 = [titulo(pt, g[0]),
              "T = %.6g K%s" % (T, marca(k, "T")),
              "  = %.6g C" % (T - 273.15),
              "P = %.6g %s%s" % (P / UP[up][1], UP[up][0], marca(k, "P")),
              "v = %.5g m3/kg%s" % (v, marca(k, "v"))]
        resto = ["u = %.6g kJ/kg%s" % (u, marca(k, "u")),
                 "h = %.6g kJ/kg%s" % (h, marca(k, "h")),
                 "s = %.6g kJ/kgK%s" % (s, marca(k, "s")),
                 "s0 = %.6g kJ/kgK%s" % (s0, marca(k, "s0"))]
    if aire:
        resto.append("Pr = %.5g%s" % (Pr, marca(k, "Pr")))
        resto.append("vr = %.5g%s" % (vr, marca(k, "vr")))
    resto = resto + ["R = %.5g kJ/kgK" % R,
                     "cp = %.5g kJ/kgK" % cp,
                     "cv = %.5g kJ/kgK" % cv,
                     "k = cp/cv = %.4g" % (cp / cv)]
    if g[1][0][0] == "H2O":
        resto.append("Ref 0K, no A-4 a A-7")
    if T < 299.99 and g[1][0][0] in ("N2", "AR"):
        resto.append(lineas_de("OJO: T<300 K extrapolado"))
    if g[3] != "":
        resto.append(lineas_de(g[3]))
    return en_paginas(p1 + resto)


# ---------- AGUA (IAPWS-IF97: regiones 1, 2, 4 y 5) ----------
# Cubre: liquido comprimido y saturado, mezcla saturada y vapor
# sobrecalentado, de 0.01 C a 1000 C y hasta 100 MPa (50 MPa por encima
# de 800 C). NO esta la region 3 (cerca del punto critico: unos 350 a
# 375 C con P > 16.5 MPa). Referencia como las tablas de vapor:
# u = 0 y s = 0 en liquido saturado a 0.01 C.
RW = 0.461526              # kJ/(kg K)
PMIN = 0.000611212677444   # MPa (saturacion a 0.01 C)
PS623 = 16.5291642526      # MPa (saturacion a 350 C)
TMAX = 2273.15             # K

# Region 1 (liquido): exponentes I, J y coeficientes n
R1I = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 8, 8, 21, 23, 29, 30, 31, 32]
R1J = [-2, -1, 0, 1, 2, 3, 4, 5, -9, -7, -1, 0, 1, 3, -3, 0, 1, 3, 17, -4, 0, 6, -5, -2, 10, -8, -11, -6, -29, -31, -38, -39, -40, -41]
R1N = [0.14632971213167, -0.84548187169114, -3.756360367204, 3.3855169168385, -0.95791963387872, 0.15772038513228, -0.016616417199501, 0.00081214629983568, 0.00028319080123804, -0.00060706301565874, -0.018990068218419, -0.032529748770505, -0.021841717175414, -5.283835796993e-05, -0.00047184321073267, -0.00030001780793026, 4.7661393906987e-05, -4.4141845330846e-06, -7.2694996297594e-16, -3.1679644845054e-05, -2.8270797985312e-06, -8.5205128120103e-10, -2.2425281908e-06, -6.5171222895601e-07, -1.4341729937924e-13, -4.0516996860117e-07, -1.2734301741641e-09, -1.7424871230634e-10, -6.8762131295531e-19, 1.4478307828521e-20, 2.6335781662795e-23, -1.1947622640071e-23, 1.8228094581404e-24, -9.3537087292458e-26]

# Region 2 (vapor): parte ideal (J0, N0) y parte residual (I, J, n)
R2JO = [0, 1, -5, -4, -3, -2, -1, 2, 3]
R2NO = [-9.6927686500217, 10.086655968018, -0.005608791128302, 0.071452738081455, -0.40710498223928, 1.4240819171444, -4.383951131945, -0.28408632460772, 0.021268463753307]
R2I = [1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 4, 4, 4, 5, 6, 6, 6, 7, 7, 7, 8, 8, 9, 10, 10, 10, 16, 16, 18, 20, 20, 20, 21, 22, 23, 24, 24, 24]
R2J = [0, 1, 2, 3, 6, 1, 2, 4, 7, 36, 0, 1, 3, 6, 35, 1, 2, 3, 7, 3, 16, 35, 0, 11, 25, 8, 36, 13, 4, 10, 14, 29, 50, 57, 20, 35, 48, 21, 53, 39, 26, 40, 58]
R2N = [-0.0017731742473213, -0.017834862292358, -0.045996013696365, -0.057581259083432, -0.05032527872793, -3.3032641670203e-05, -0.00018948987516315, -0.0039392777243355, -0.043797295650573, -2.6674547914087e-05, 2.0481737692309e-08, 4.3870667284435e-07, -3.227767723857e-05, -0.0015033924542148, -0.040668253562649, -7.8847309559367e-10, 1.2790717852285e-08, 4.8225372718507e-07, 2.2922076337661e-06, -1.6714766451061e-11, -0.0021171472321355, -23.895741934104, -5.905956432427e-18, -1.2621808899101e-06, -0.038946842435739, 1.1256211360459e-11, -8.2311340897998, 1.9809712802088e-08, 1.0406965210174e-19, -1.0234747095929e-13, -1.0018179379511e-09, -8.0882908646985e-11, 0.10693031879409, -0.33662250574171, 8.9185845355421e-25, 3.0629316876232e-13, -4.2002467698208e-06, -5.9056029685639e-26, 3.7826947613457e-06, -1.2768608934681e-15, 7.3087610595061e-29, 5.5414715350778e-17, -9.436970724121e-07]

# Region 5 (vapor a mas de 800 C)
R5JO = [0, 1, -3, -2, -1, 2]
R5NO = [-13.179983674201, 6.8540841634434, -0.024805148933466, 0.36901534980333, -3.1161318213925, -0.32961626538917]
R5I = [1, 1, 1, 2, 2, 3]
R5J = [1, 2, 3, 3, 9, 7]
R5N = [0.0015736404855259, 0.00090153761673944, -0.0050270077677648, 2.2440037409485e-06, -4.1163275453471e-06, 3.7919454822955e-08]

# Region 4 (saturacion): n1 a n10 (el primer 0 es de relleno)
S4 = [0.0, 0.11670521452767e4, -0.72421316703206e6, -0.17073846940092e2,
      0.12020824702470e5, -0.32325550322333e7, 0.14915108613530e2,
      -0.48232657361591e4, 0.40511340542057e6, -0.23855557567849,
      0.65017534844798e3]


def psat(T):
    # Presion de saturacion en MPa (T en K)
    t = T + S4[9] / (T - S4[10])
    A = t * t + S4[1] * t + S4[2]
    B = S4[3] * t * t + S4[4] * t + S4[5]
    C = S4[6] * t * t + S4[7] * t + S4[8]
    return (2 * C / (-B + (B * B - 4 * A * C) ** 0.5)) ** 4


def tsat(P):
    # Temperatura de saturacion en K (P en MPa)
    be = P ** 0.25
    E = be * be + S4[3] * be + S4[6]
    F = S4[1] * be * be + S4[4] * be + S4[7]
    G = S4[2] * be * be + S4[5] * be + S4[8]
    D = 2 * G / (-F - (F * F - 4 * E * G) ** 0.5)
    return (S4[10] + D - ((S4[10] + D) ** 2 - 4 * (S4[9] + S4[10] * D)) ** 0.5) / 2


def pb23(T):
    # Frontera entre las regiones 2 y 3: presion (MPa) a la temperatura T
    return 348.05185628969 - 1.1671859879975 * T + 1.0192970039326e-3 * T * T


def tb23(P):
    # Frontera entre las regiones 2 y 3: temperatura (K) a la presion P
    return 572.54459862746 + ((P - 13.91883977887) / 1.0192970039326e-3) ** 0.5


def liquido(T, P):
    # Liquido (region 1). T en K, P en MPa. Devuelve (v, u, h, s)
    ta = 1386.0 / T
    pr = P / 16.53
    a = 7.1 - pr
    b = ta - 1.222
    g = 0.0
    gp = 0.0
    gt = 0.0
    for i in range(34):
        n = R1N[i]
        I = R1I[i]
        J = R1J[i]
        g = g + n * a ** I * b ** J
        gp = gp - n * I * a ** (I - 1) * b ** J
        gt = gt + n * J * a ** I * b ** (J - 1)
    h = ta * gt * RW * T
    v = pr * gp * RW * T / (P * 1000.0)
    return v, h - P * 1000.0 * v, h, RW * (ta * gt - g)


def vapor2(T, P):
    # Vapor (region 2). T en K, P en MPa. Devuelve (v, u, h, s)
    ta = 540.0 / T
    c = ta - 0.5
    go = log(P)
    got = 0.0
    for i in range(9):
        go = go + R2NO[i] * ta ** R2JO[i]
        got = got + R2NO[i] * R2JO[i] * ta ** (R2JO[i] - 1)
    gr = 0.0
    grp = 0.0
    grt = 0.0
    for i in range(43):
        n = R2N[i]
        I = R2I[i]
        J = R2J[i]
        gr = gr + n * P ** I * c ** J
        grp = grp + n * I * P ** (I - 1) * c ** J
        grt = grt + n * J * P ** I * c ** (J - 1)
    h = ta * (got + grt) * RW * T
    v = P * (1.0 / P + grp) * RW * T / (P * 1000.0)
    return v, h - P * 1000.0 * v, h, RW * (ta * (got + grt) - (go + gr))


def vapor5(T, P):
    # Vapor a mas de 800 C (region 5). T en K, P en MPa
    ta = 1000.0 / T
    go = log(P)
    got = 0.0
    for i in range(6):
        go = go + R5NO[i] * ta ** R5JO[i]
        got = got + R5NO[i] * R5JO[i] * ta ** (R5JO[i] - 1)
    gr = 0.0
    grp = 0.0
    grt = 0.0
    for i in range(6):
        n = R5N[i]
        I = R5I[i]
        J = R5J[i]
        gr = gr + n * P ** I * ta ** J
        grp = grp + n * I * P ** (I - 1) * ta ** J
        grt = grt + n * J * P ** I * ta ** (J - 1)
    h = ta * (got + grt) * RW * T
    v = P * (1.0 / P + grp) * RW * T / (P * 1000.0)
    return v, h - P * 1000.0 * v, h, RW * (ta * (got + grt) - (go + gr))


def vap(T, P):
    # Vapor: region 2 hasta 800 C y region 5 por encima
    if T <= 1073.15:
        return vapor2(T, P)
    return vapor5(T, P)


def mezcla_agua(f, g, x):
    # Propiedades de la mezcla a partir del liquido f y el vapor g saturados
    return (f[0] + x * (g[0] - f[0]), f[1] + x * (g[1] - f[1]),
            f[2] + x * (g[2] - f[2]), f[3] + x * (g[3] - f[3]))


# ---------- BUSQUEDA DE RAICES ----------
def raiz(fn, ar, a, b, tol):
    # Metodo de Illinois en [a, b]. Devuelve None si no hay cambio de signo.
    fa = fn(a, ar)
    fb = fn(b, ar)
    if abs(fa) <= tol:
        return a
    if abs(fb) <= tol:
        return b
    if fa * fb > 0:
        return None
    lado = 0
    c = a
    for i in range(80):
        cprev = c
        c = (a * fb - b * fa) / (fb - fa)
        fc = fn(c, ar)
        if fc == 0.0 or abs(fc) < tol or (i > 1 and abs(c - cprev) < 1e-13 * (1.0 + abs(c))):
            break
        if fc * fb > 0:
            b = c
            fb = fc
            if lado == -1:
                fa = fa / 2
            lado = -1
        else:
            a = c
            fa = fc
            if lado == 1:
                fb = fb / 2
            lado = 1
    return c


def f_liq_T(T, ar):
    # ar = (P, k, y): propiedad k del liquido a P menos y
    return liquido(T, ar[0])[ar[1]] - ar[2]


def f_vap_T(T, ar):
    return vap(T, ar[0])[ar[1]] - ar[2]


def f_liq_P(lp, ar):
    # ar = (T, k, y), lp = ln P
    return liquido(ar[0], exp(lp))[ar[1]] - ar[2]


def f_vap_P(lp, ar):
    return vap(ar[0], exp(lp))[ar[1]] - ar[2]


def f_dome_T(T, ar):
    # ar = (x, k, y): propiedad k de la mezcla de titulo x a T, menos y
    Ps = psat(T)
    f = liquido(T, Ps)
    g = vapor2(T, Ps)
    return f[ar[1]] + ar[0] * (g[ar[1]] - f[ar[1]]) - ar[2]


# ---------- ESTADOS DEL AGUA ----------
# Cada funcion devuelve (T, P, x, (v, u, h, s)) o un texto de error.
# T en K, P en MPa, x = None si no es mezcla. k: 0=v 1=u 2=h 3=s.
def agua_x_T(T, x):
    if T < 273.15 or T > 623.15:
        return "T fuera de 0 a 350 C"
    P = psat(T)
    return T, P, x, mezcla_agua(liquido(T, P), vapor2(T, P), x)


def agua_x_P(P, x):
    if P < PMIN or P > PS623:
        return "P fuera de saturacion"
    T = tsat(P)
    return T, P, x, mezcla_agua(liquido(T, P), vapor2(T, P), x)


def agua_T_P(T, P):
    if T < 273.15 or T > TMAX or P < PMIN or P > 100.0:
        return "T o P fuera de rango"
    if T > 1073.15 and P > 50.0:
        return "P > 50 MPa con T > 800 C: fuera"
    if T <= 623.15:
        Ps = psat(T)
        if abs(P - Ps) <= 5e-4 * Ps:
            return "T y P en saturacion: usa T y x"
        if P > Ps:
            return T, P, None, liquido(T, P)
        return T, P, None, vapor2(T, P)
    if P <= PS623:
        return T, P, None, vap(T, P)
    if T < tb23(P):
        return "Region 3 (punto critico): no incluida"
    return T, P, None, vap(T, P)


def agua_isobara(P, k, y):
    # Estado a presion P con la propiedad k igual a y
    if P < PMIN or P > 100.0:
        return "P fuera de rango"
    ar = (P, k, y)
    tol = 1e-12 * (1.0 + abs(y))
    if P <= PS623:
        Ts = tsat(P)
        f = liquido(Ts, P)
        g = vapor2(Ts, P)
        if f[k] <= y <= g[k]:
            x = (y - f[k]) / (g[k] - f[k])
            return Ts, P, x, mezcla_agua(f, g, x)
        if y < f[k]:
            T = raiz(f_liq_T, ar, 273.15, Ts, tol)
            if T is None:
                return "Valor fuera de rango"
            return T, P, None, liquido(T, P)
        Tm = TMAX
        if P > 50.0:
            Tm = 1073.15
        T = raiz(f_vap_T, ar, Ts, Tm, tol)
        if T is None:
            return "Valor fuera de rango"
        return T, P, None, vap(T, P)
    TB = tb23(P)
    if y <= liquido(623.15, P)[k]:
        T = raiz(f_liq_T, ar, 273.15, 623.15, tol)
        if T is None:
            return "Valor fuera de rango"
        return T, P, None, liquido(T, P)
    if y < vap(TB, P)[k]:
        return "Region 3 (punto critico): no incluida"
    Tm = TMAX
    if P > 50.0:
        Tm = 1073.15
    T = raiz(f_vap_T, ar, TB, Tm, tol)
    if T is None:
        return "Valor fuera de rango"
    return T, P, None, vap(T, P)


def agua_isoterma(T, k, y):
    # Estado a temperatura T con la propiedad k igual a y
    if T < 273.15 or T > TMAX:
        return "T fuera de rango"
    tol = 1e-12 * (1.0 + abs(y))
    ar = (T, k, y)
    if T <= 623.15:
        Ps = psat(T)
        f = liquido(T, Ps)
        g = vapor2(T, Ps)
        if f[k] <= y <= g[k]:
            x = (y - f[k]) / (g[k] - f[k])
            return T, Ps, x, mezcla_agua(f, g, x)
        if y < f[k]:
            lp = raiz(f_liq_P, ar, log(Ps), log(100.0), tol)
            if lp is None:
                return "Valor fuera de rango"
            return T, exp(lp), None, liquido(T, exp(lp))
        pmax = Ps
    elif T < 863.15:
        pmax = pb23(T)
    elif T <= 1073.15:
        pmax = 100.0
    else:
        pmax = 50.0
    lp = raiz(f_vap_P, ar, log(PMIN), log(pmax), tol)
    if lp is None:
        if 623.15 < T < 863.15:
            return "Region 3 o fuera de rango"
        return "Valor fuera de rango"
    return T, exp(lp), None, vap(T, exp(lp))


def agua_x_prop(x, k, y):
    # Mezcla de titulo x y propiedad k = y: busca T en la campana
    ar = (x, k, y)
    tol = 1e-12 * (1.0 + abs(y))
    N = 40
    raices = []
    Ta = 273.15
    fa = f_dome_T(Ta, ar)
    for i in range(1, N + 1):
        Tb = 273.15 + (623.15 - 273.15) * i / N
        fb = f_dome_T(Tb, ar)
        if fa == 0.0:
            raices.append(Ta)
        elif fa * fb < 0:
            raices.append(raiz(f_dome_T, ar, Ta, Tb, tol))
        Ta = Tb
        fa = fb
    if fb == 0.0:
        raices.append(Tb)
    if len(raices) == 0:
        return "Sin solucion con ese x"
    r = agua_x_T(raices[0], x)
    if len(raices) > 1:
        r = r + (raices[1:],)
    return r


def pclamp(lp):
    # exp(lp) sin pasar de 100 MPa por errores de redondeo
    P = exp(lp)
    if P > 100.0:
        return 100.0
    return P


def f_dos(lp, ar):
    r = agua_isobara(pclamp(lp), ar[0], ar[1])
    if isinstance(r, str):
        return 1e30
    return r[3][ar[2]] - ar[3]


def agua_dos_props(k1, y1, k2, y2):
    # Dos propiedades (v, u, h, s) sin T ni P: se busca P por barrido y
    # biseccion; en cada P el estado sale de la primera propiedad.
    # Si entre dos presiones validas hay otras que caen en la region 3 (sin
    # datos), ese tramo se vuelve a barrer con mas puntos.
    N = 30
    lmin = log(PMIN * 1.0000001)
    lmax = log(100.0)
    pts = []
    for i in range(N + 1):
        pts.append(exp(lmin + (lmax - lmin) * i / N))
    pts.append(PS623)
    pts.append(50.0)
    pts.sort()
    ar = (k1, y1, k2, y2)
    tol = 1e-12 * (1.0 + abs(y2))
    ant = None
    hueco = False
    huecos = []
    for P in pts:
        if P > 100.0:
            P = 100.0
        r = agua_isobara(P, k1, y1)
        if isinstance(r, str):
            hueco = True
            continue
        gv = r[3][k2] - y2
        if abs(gv) <= 1e-9 * (1.0 + abs(y2)):
            return r
        lp = log(P)
        if ant is not None and ant[1] * gv < 0:
            if hueco:
                huecos.append((ant[0], lp))
            else:
                lq = raiz(f_dos, ar, ant[0], lp, tol)
                if lq is not None:
                    r2 = agua_isobara(pclamp(lq), k1, y1)
                    if not isinstance(r2, str):
                        return r2
        ant = (lp, gv)
        hueco = False
    for h in huecos:
        M = 24
        ant = None
        for j in range(M + 1):
            lp = h[0] + (h[1] - h[0]) * j / M
            r = agua_isobara(pclamp(lp), k1, y1)
            if isinstance(r, str):
                ant = None
                continue
            gv = r[3][k2] - y2
            if ant is not None and ant[1] * gv < 0:
                lq = raiz(f_dos, ar, ant[0], lp, tol)
                if lq is not None:
                    r2 = agua_isobara(pclamp(lq), k1, y1)
                    if not isinstance(r2, str):
                        return r2
            ant = (lp, gv)
    return "Sin solucion (o region 3)"


IDX = {"v": 0, "u": 1, "h": 2, "s": 3}


def agua_resuelve(k):
    # k: dict con 2 variables conocidas (T en K, P en MPa, x, v, u, h, s)
    # Devuelve (T, P, x, (v, u, h, s)) o un texto de error.
    p = []
    for c in k:
        if c in IDX:
            p.append(c)
    if "T" in k and "P" in k:
        return agua_T_P(k["T"], k["P"])
    if "T" in k:
        if "x" in k:
            return agua_x_T(k["T"], k["x"])
        return agua_isoterma(k["T"], IDX[p[0]], k[p[0]])
    if "P" in k:
        if "x" in k:
            return agua_x_P(k["P"], k["x"])
        return agua_isobara(k["P"], IDX[p[0]], k[p[0]])
    if "x" in k:
        return agua_x_prop(k["x"], IDX[p[0]], k[p[0]])
    return agua_dos_props(IDX[p[0]], k[p[0]], IDX[p[1]], k[p[1]])


def fase_agua(T, P, x):
    # Nombre de la fase para mostrarlo
    if x is not None:
        if x <= 0.000000001:
            return "liquido saturado"
        if x >= 0.999999999:
            return "vapor saturado"
        return "mezcla saturada"
    if T <= 623.15 and P > psat(T):
        return "liquido comprimido"
    if T <= 623.15:
        return "vapor sobrecalentado"
    if P > PS623 and T < tb23(P):
        return "region 3"
    return "vapor sobrecalentado"


AV = ["T", "P", "x", "v", "u", "h", "s"]
ADESC = {"T": "temperatura", "P": "presion", "x": "titulo (0 a 1)",
         "v": "vol. especifico", "u": "energia interna", "h": "entalpia",
         "s": "entropia"}


def agua(g, ut, up):
    # Agua: eliges 2 variables y calcula el resto. Devuelve el punto
    a, b = elige_vars(AV, ADESC, (), 2)
    k = {}
    k[a] = pide_valor(a, ut, up)
    k[b] = pide_valor(b, ut, up)
    print("Calculando...")
    return resultado(calcula(g, k))


def pags_agua(pt, up):
    # Paginas de resultados de un punto de agua (r lleva P en MPa)
    k = pt["k"]
    r = pt["r"]
    T = r[0]
    P = r[1]
    x = r[2]
    pr = r[3]
    if x is None:
        lx = "x = -"
    else:
        lx = "x = %.5g%s" % (x, marca(k, "x"))
    p1 = [titulo(pt, fase_agua(T, P, x)),
          "T = %.6g K%s" % (T, marca(k, "T")),
          "  = %.6g C" % (T - 273.15),
          "P = %.6g %s%s" % (P * 1000.0 / UP[up][1], UP[up][0], marca(k, "P")),
          lx]
    bloque1 = ["v = %.5g m3/kg%s" % (pr[0], marca(k, "v")),
               "u = %.6g kJ/kg%s" % (pr[1], marca(k, "u")),
               "h = %.6g kJ/kg%s" % (pr[2], marca(k, "h")),
               "s = %.6g kJ/kgK%s" % (pr[3], marca(k, "s"))]
    if len(r) > 4:
        bloque1.append("Otra solucion T:")
        for t2 in r[4]:
            bloque1.append("  %.6g K" % t2)
            bloque1.append("  = %.6g C" % (t2 - 273.15))
        bloque1.append([])  # lo que sigue va en otra pagina, para no mezclarlo
    info = []
    if T <= 623.15:
        info.append("Psat = %.6g %s" % (psat(T) * 1000.0 / UP[up][1], UP[up][0]))
    if P <= PS623:
        Ts = tsat(P)
        info.append("Tsat = %.6g K" % Ts)
        info.append("     = %.6g C" % (Ts - 273.15))
    sat = []
    if x is not None:
        f = liquido(T, P)
        g = vapor2(T, P)
        sat = ["vf = %.6g" % f[0], "vg = %.6g" % g[0],
               "uf = %.6g" % f[1], "ufg = %.6g" % (g[1] - f[1]),
               "ug = %.6g" % g[1], "hf = %.6g" % f[2],
               "hfg = %.6g" % (g[2] - f[2]), "hg = %.6g" % g[2],
               "sf = %.6g" % f[3], "sfg = %.6g" % (g[3] - f[3]),
               "sg = %.6g" % g[3]]
    return en_paginas(p1 + bloque1 + sat + info)


# ---------- AIRE HUMEDO (psicrometria, ASHRAE Fundamentals cap. 1) ----------
# Presion de saturacion: IF97 sobre agua (t >= 0 C) y Hyland-Wexler sobre
# hielo (t < 0 C). w = 0.621945 pv / (P - pv), h = 1.006 t + w (2501 + 1.86 t)
# Temperaturas en C, presiones en kPa, w en kg/kg de aire seco (as).
PV = ["T", "phi", "w", "Tw", "Tr", "h"]
PDESC = {"T": "T seca", "phi": "humedad rel. %", "w": "humedad abs g/kg",
         "Tw": "T humeda (bulbo)", "Tr": "T de rocio", "h": "entalpia kJ/kg as"}
PETQ = {"T": "T seca [C]: ", "phi": "phi [%]: ", "w": "w [g/kg as]: ",
        "Tw": "T humeda [C]: ", "Tr": "T rocio [C]: ", "h": "h [kJ/kg as]: "}


def pws(t):
    # Presion de saturacion del agua (kPa) a t (C)
    T = t + 273.15
    if T >= 273.15:
        return psat(T) * 1000.0
    return exp(-5674.5359 / T + 6.3925247 + T * (-9.677843e-3 + T * (6.2215701e-7
               + T * (2.0747825e-9 - 9.484024e-13 * T))) + 4.1635019 * log(T)) / 1000.0


def w_pv(pv, p):
    # Humedad absoluta (kg/kg as) a partir de la presion de vapor
    if pv >= p:
        return 1e9
    return 0.621945 * pv / (p - pv)


def t_pws(pv):
    # Temperatura (C) a la que pws = pv (por biseccion)
    lo = -100.0
    hi = 200.0
    for i in range(60):
        m = (lo + hi) / 2
        if pws(m) < pv:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def w_bulbo(t, tw, p):
    # w con T seca t y T humeda tw (ASHRAE, ec. 33 y 35)
    ws = w_pv(pws(tw), p)
    if tw >= 0:
        return ((2501.0 - 2.326 * tw) * ws - 1.006 * (t - tw)) / (2501.0 + 1.86 * t - 4.186 * tw)
    return ((2830.0 - 0.24 * tw) * ws - 1.006 * (t - tw)) / (2830.0 + 1.86 * t - 2.1 * tw)


def w_de(c, y, t, p):
    # w a la T seca t compatible con la variable c = y
    if c == "phi":
        return w_pv(y / 100.0 * pws(t), p)
    if c == "Tw":
        return w_bulbo(t, y, p)
    if c == "h":
        return (y - 1.006 * t) / (2501.0 + 1.86 * t)
    if c == "w":
        return y / 1000.0
    return w_pv(pws(y), p)          # "Tr": la de saturacion a la T de rocio


def psi_resuelve(k, p):
    # k: 2 variables de PV. Devuelve (t, w) o un texto de error
    c = []
    for x in k:
        c.append(x)
    if "T" in k:
        otra = c[0]
        if otra == "T":
            otra = c[1]
        return k["T"], w_de(otra, k[otra], k["T"], p)
    a = c[0]
    b = c[1]
    tmax = t_pws(p) - 0.01
    if tmax > 200.0:
        tmax = 200.0
    N = 80
    ant = None
    for i in range(N + 1):
        t = -60.0 + (tmax + 60.0) * i / N
        f = w_de(a, k[a], t, p) - w_de(b, k[b], t, p)
        if ant is not None and ant[1] * f <= 0:
            lo = ant[0]
            hi = t
            flo = ant[1]
            for j in range(60):
                m = (lo + hi) / 2
                fm = w_de(a, k[a], m, p) - w_de(b, k[b], m, p)
                if flo * fm <= 0:
                    hi = m
                else:
                    lo = m
                    flo = fm
            t = (lo + hi) / 2
            return t, w_de(a, k[a], t, p)
        ant = (t, f)
    return "Sin solucion"


def psi_tw(t, w, p):
    # T humeda (C) para t y w, por biseccion. Primero con agua (ec. 33): si
    # sale >= 0 C es esa. Si no, bulbo de hielo (ec. 35). Justo debajo de la
    # linea de 0 C valen las dos (a 0 C la de hielo da algo mas de w que la de
    # agua): asi se elige siempre la de agua, sin saltos por encima de 0 C
    if t >= 0 and w_bulbo(t, 0.0, p) <= w:
        lo = 0.0
        hi = t
    else:
        lo = -60.0
        hi = t
        if hi > 0:
            hi = 0.0
    for i in range(60):
        m = (lo + hi) / 2
        if w_bulbo(t, m, p) < w:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def pide_p():
    # Presion barometrica en kPa (Enter = 101.325). Admite operaciones
    while True:
        txt = input("P kPa (Ent=101.325): ")
        if txt == "":
            return 101.325
        try:
            p = evalua(txt, 2, 0)
        except Exception as e:
            avisa(mensaje(e))
            continue
        if p > 0:
            return p
        print("Debe ser > 0")


def psicro(g):
    # Aire humedo: 2 variables de PV y presion barometrica.
    # Devuelve el punto calculado (None si hay un aviso)
    p = pide_p()
    a, b = elige_vars(PV, PDESC, (), 2)
    if a + b in ("wTr", "Trw"):
        avisa("w y T rocio dan lo mismo. Otra pareja")
        return None
    if a + b in ("Twh", "hTw"):
        avisa("T humeda y h casi paralelas. Otra pareja")
        return None
    k = {}
    # Las preguntas del aire humedo van en C y kPa
    k[a] = pide(PETQ[a], 2, 0)
    k[b] = pide(PETQ[b], 2, 0)
    if "phi" in k and (k["phi"] <= 0 or k["phi"] > 100):
        avisa("phi entre 0 y 100")
        return None
    if "w" in k and k["w"] <= 0:
        avisa("w debe ser > 0")
        return None
    r = psi_resuelve(k, p)
    if isinstance(r, str):
        avisa(r)
        return None
    t, w = r
    if w <= 0 or w > 10:
        avisa("Datos incompatibles")
        return None
    pt = {"g": g, "k": k, "r": r, "p": p, "id": "?"}
    pt["val"] = vals_de(pt)
    return pt


def psi_props(t, w, p):
    # Aire humedo con T seca t (C), w (kg/kg as) y P (kPa). Devuelve
    # (pv, ps, phi, T rocio, T humeda, h, v, ws)
    pv = p * w / (0.621945 + w)
    ps = pws(t)
    phi = 100.0 * pv / ps
    tr = t_pws(pv)
    tw = psi_tw(t, w, p)
    h = 1.006 * t + w * (2501.0 + 1.86 * t)
    v = 0.287042 * (t + 273.15) * (1.0 + 1.607858 * w) / p
    ws = w_pv(ps, p)
    return pv, ps, phi, tr, tw, h, v, ws


def pags_psi(pt):
    # Paginas de resultados de un punto de aire humedo
    k = pt["k"]
    t, w = pt["r"]
    p = pt["p"]
    pv, ps, phi, tr, tw, h, v, ws = psi_props(t, w, p)
    if "Tw" in k:
        tw = k["Tw"]                # la T humeda que se dio (agua o hielo)
    p1 = [titulo(pt, "Aire humedo"),
          "T = %.5g C%s" % (t, marca(k, "T")),
          "phi = %.4g %%%s" % (phi, marca(k, "phi")),
          "w = %.5g g/kg%s" % (w * 1000.0, marca(k, "w")),
          "Tw = %.4g C%s" % (tw, marca(k, "Tw"))]
    p2 = ["Tr = %.4g C%s" % (tr, marca(k, "Tr")),
          "h = %.5g kJ/kg%s" % (h, marca(k, "h")),
          "v = %.5g m3/kg" % v,
          "w = %.5g kg/kg" % w,
          "pv = %.5g kPa" % pv]
    p3 = ["P = %.6g kPa" % p,
          "ps(T) = %.5g kPa" % ps,
          "ws(T) = %.5g g/kg" % (ws * 1000.0),
          "(h y v por kg as)"]
    if phi > 100.05:
        p3.append(lineas_de("OJO: phi>100, aire sobresaturado"))
    return en_paginas(p1 + p2 + p3)


# Datos: ecuaciones de estado de Helmholtz (coeficientes de CoolProp 8.0.0):
#  R-134a Tillner-Roth y Baehr (1994), R-22 Kamei et al. (1995),
#  R-717 (amoniaco) Gao et al. (2023), R-12 Marx et al. (1992).
#  R-13: Platzer et al. (1990), de CoolProp 8.1.0.
#  R-502 (azeotropo R-22/R-115, 48.8/51.2 % en masa): mezcla de las
#  ecuaciones de R-22 (Kamei) y R-115 (Lemmon y Span 2016) a composicion
#  fija, con la temperatura y densidad reductoras, tres terminos de mezcla
#  y el cp de gas ideal ajustados a la Tabla 11 del cuadernillo. La
#  saturacion se calcula como en un fluido puro (casi no hay deslizamiento).
# AJUSTE A LAS TABLAS DEL CUADERNILLO: los ultimos terminos de "ar" (y el
#  ultimo de "a0") son correcciones pequenas, ajustadas para que la
#  saturacion (P, v', v'', h', h'', s', s'') de cada fluido coincida con su
#  tabla del apendice "Tablas y diagramas de refrigerantes" (R-12, R-22,
#  R-502, R-717 y R-13) o con la Tabla 10 (R-134a). dh y ds dan la misma
#  referencia de h y s que esas tablas.
REFS = {}
REFS["R-134a"] = {
    "Tc": 374.18, "rc": 508.000000007, "R": 0.0814888564372, "Pc": 4059.27637379,
    "Tmin": 169.85, "Tmax": 455, "pmax": 70000, "dh": 2.2737242853, "ds": 0.00287034714329,
    "a0": [(0, -3.92717, -0.75), (0, -9.723916, -0.5), (0, -1.019535, 0), (0, 9.047135, 1), (1, -1.629789, 0), (1, -0.208350605124, 0)],
    "anc": ([-7.68076001914, 1.90369902421, -2.9571019861, 0.470122878363, -3.68127656367], [1, 1.5, 2.5, 3.5, 5],
            [1.87198974781, 0.744247104345, 0.244050555848, 0.433728975437, -8.17304471646], [0.333333333333, 0.666666666667, 1.66666666667, 5.33333333333, 14.3333333333],
            [-1.84045615808, -2.41673764508, -5.76806344528, -17.2444227074, -52.1516876304, -61.4552519304], [0.333333333333, 0.666666666667, 1.33333333333, 3, 6.16666666667, 11.8333333333]),
    "ar": [
        (0, 0.05586817, 2, -0.5, 0),
        (0, 0.498223, 1, 0, 0),
        (0, 0.02458698, 3, 0, 0),
        (0, 0.0008570145, 6, 0, 0),
        (0, 0.0004788584, 6, 1.5, 0),
        (0, -1.800808, 1, 1.5, 0),
        (0, 0.2671641, 1, 2, 0),
        (0, -0.04781652, 2, 2, 0),
        (0, 0.01423987, 5, 1, 1),
        (0, 0.3324062, 2, 3, 1),
        (0, -0.007485907, 2, 5, 1),
        (0, 0.0001017263, 4, 1, 2),
        (0, -0.5184567, 1, 5, 2),
        (0, -0.08692288, 4, 5, 2),
        (0, 0.2057144, 1, 6, 2),
        (0, -0.005000457, 2, 10, 2),
        (0, 0.0004603262, 4, 10, 2),
        (0, -0.003497836, 1, 10, 3),
        (0, 0.006995038, 5, 18, 3),
        (0, -0.01452184, 3, 22, 3),
        (0, -0.0001285458, 10, 50, 4),
        (0, -0.561025555077, 1, 0.5, 0),
        (0, 0.286868240983, 1, 2, 0),
        (0, -0.00892257598629, 1, 4, 0),
        (0, 0.651179965124, 2, 1, 0),
        (0, 0.0213415483094, 2, 3, 0),
        (0, -0.147458091353, 3, 1, 0),
        (0, -0.00190565341201, 4, 1.5, 0),
        (0, -0.000198358314658, 5, 2, 0),
        (0, 0.246587691688, 2, 1, 1),
        (0, -1.00082027791, 3, 2, 1),
        (0, 0.11917506315, 4, 1, 2),
        (0, -0.0129948281599, 5, 3, 2),
        (0, -0.103427998018, 3, 0.5, 2),
    ]}
REFS["R-12"] = {
    "Tc": 385.12, "rc": 565, "R": 0.0687640783042, "Pc": 4136.16562844,
    "Tmin": 116.099, "Tmax": 525, "pmax": 200000, "dh": -132.625477963, "ds": -0.720786039761,
    "a0": [(0, -14.7178998484, 0), (0, 9.40302167414, 1), (1, 3.00361974999, 0), (2, 2.12152336002, 1.07087607), (2, 3.56226038998, 1.78037889), (2, 3.16062357001, 3.72204562), (2, 0.371258135994, 6.30985083), (1, -0.189891434699, 0)],
    "anc": ([-6.95000978709, 1.74033233804, -2.03651258085, 0.334037250985, -2.67552752852], [1, 1.5, 2.5, 3.5, 5],
            [1.66238778261, 0.79050984188, 0.176464153247, 0.322514850534, -0.962104190987], [0.333333333333, 0.666666666667, 1.66666666667, 5.33333333333, 14.3333333333],
            [-1.60265697157, -2.58047385296, -4.49497071774, -15.2118265802, -38.1934621803, -78.8089939793], [0.333333333333, 0.666666666667, 1.33333333333, 3, 6.16666666667, 11.8333333333]),
    "ar": [
        (0, 2.075343402, 1, 0.5, 0),
        (0, -2.962525996, 1, 1, 0),
        (0, 0.01001589616, 1, 2, 0),
        (0, 0.01781347612, 2, 2.5, 0),
        (0, 0.02556929157, 4, -0.5, 0),
        (0, 0.002352142637, 6, 0, 0),
        (0, -8.495553314e-05, 8, 0, 0),
        (0, -0.01535945599, 1, -0.5, 1),
        (0, -0.2108816776, 1, 1.5, 1),
        (0, -0.01654228806, 5, 2.5, 1),
        (0, -0.0118131613, 7, -0.5, 1),
        (0, -4.16029583e-05, 12, 0, 1),
        (0, 2.784861664e-05, 12, 0.5, 1),
        (0, 1.618686433e-06, 14, -0.5, 1),
        (0, -0.1064614686, 1, 4, 2),
        (0, 0.0009369665207, 9, 4, 2),
        (0, 0.02590095447, 1, 2, 3),
        (0, -0.04347025025, 1, 4, 3),
        (0, 0.1012308449, 3, 12, 3),
        (0, -0.1100003438, 3, 14, 3),
        (0, -0.003361012009, 5, 0, 3),
        (0, 0.0003789190008, 9, 14, 4),
        (0, -0.3016734191, 1, 0.5, 0),
        (0, 0.0207569982352, 1, 2, 0),
        (0, -0.00102215776928, 1, 4, 0),
        (0, -0.162314665625, 2, 1, 0),
        (0, 0.0120902113662, 2, 3, 0),
        (0, 0.0920795639832, 3, 1, 0),
        (0, -0.00731100374575, 4, 1.5, 0),
        (0, -0.000604401758275, 5, 2, 0),
        (0, 1.43888869302, 2, 1, 1),
        (0, -0.16148421739, 3, 2, 1),
        (0, 0.337330528496, 4, 1, 2),
        (0, -0.118203399859, 5, 3, 2),
        (0, -0.634537358203, 3, 0.5, 2),
    ]}
REFS["R-22"] = {
    "Tc": 369.295, "rc": 523.84216696, "R": 0.0961570754499, "Pc": 4990.00000046,
    "Tmin": 115.73, "Tmax": 550, "pmax": 60000, "dh": -121.668742809, "ds": -0.668520463158,
    "a0": [(0, -0.0222800370562, -1), (0, -11.8534209224, 0), (0, 8.08689498246, 1), (1, 3.00526140304, 0), (2, 1.00000010034, 1.43763067466), (2, 0.999999839301, 1.64022361527), (2, 1.00000015588, 2.32202678076), (2, 0.999999742325, 3.14798261552), (2, 1.00000304984, 4.34795618679), (2, 0.999995220065, 4.58950930828), (2, 1.00000539897, 5.11157573214), (2, 0.999996501725, 5.24014432906), (2, 1.00000001095, 11.7854547178), (1, 0.0241081806251, 0)],
    "anc": ([-7.02290294737, 1.35569728954, -1.32731163156, -0.8505244523, -2.22800357119], [1, 1.5, 2.5, 3.5, 5],
            [1.71341671591, 0.812450566278, 0.198592643519, 0.295318467181, -0.915282282709], [0.333333333333, 0.666666666667, 1.66666666667, 5.33333333333, 14.3333333333],
            [-1.80048959736, -2.16608087967, -5.38091321656, -15.1492389099, -42.9288590789, -75.3689373855], [0.333333333333, 0.666666666667, 1.33333333333, 3, 6.16666666667, 11.8333333333]),
    "ar": [
        (0, 0.0695645445236, 1, -1, 0),
        (0, 25.2275419999, 1, 1.75, 0),
        (0, -202.351148311, 1, 2.25, 0),
        (0, 350.063090302, 1, 2.5, 0),
        (0, -223.134648863, 1, 2.75, 0),
        (0, 48.8345904592, 1, 3, 0),
        (0, 0.0108874958556, 1, 5.5, 0),
        (0, 0.590315073614, 2, 1.5, 0),
        (0, -0.689043767432, 2, 1.75, 0),
        (0, 0.284224445844, 2, 3.5, 0),
        (0, 0.125436457897, 3, 1, 0),
        (0, -0.0113338666416, 3, 4.5, 0),
        (0, -0.063138895917, 4, 1.5, 0),
        (0, 0.00974021015232, 5, 0.5, 0),
        (0, -0.000408406844722, 6, 4.5, 0),
        (0, 0.00074194877357, 7, 1, 0),
        (0, 0.000315912525922, 7, 4, 0),
        (0, 8.76009723338e-06, 7, 5, 0),
        (0, -0.000110343340301, 8, -0.5, 0),
        (0, -7.05323356879e-05, 8, 3.5, 0),
        (0, 0.23585073151, 2, 5, 2),
        (0, -0.192640494729, 2, 7, 2),
        (0, 0.00375218008557, 2, 12, 2),
        (0, -4.48926036678e-05, 2, 15, 2),
        (0, 0.0198120520635, 3, 3.5, 3),
        (0, -0.0356958425255, 4, 3.5, 2),
        (0, 0.0319594161562, 4, 8, 2),
        (0, 2.60284291078e-06, 4, 15, 2),
        (0, -0.00897629021967, 4, 25, 4),
        (0, 0.0345482791645, 6, 3, 2),
        (0, -0.00411831711251, 6, 9, 2),
        (0, 0.00567428536529, 6, 19, 4),
        (0, -0.00563368989908, 8, 2, 2),
        (0, 0.00191384919423, 8, 7, 2),
        (0, -0.00178930036389, 8, 13, 4),
        (0, 0.0840375134968, 1, 0.5, 0),
        (0, 0.0191936038841, 1, 2, 0),
        (0, -0.0290605406183, 1, 4, 0),
        (0, 0.204429613589, 2, 1, 0),
        (0, 0.0560401133403, 2, 3, 0),
        (0, -0.0684450359732, 3, 1, 0),
        (0, 0.00817869810524, 4, 1.5, 0),
        (0, -0.00244222800676, 5, 2, 0),
        (0, -0.543271295381, 2, 1, 1),
        (0, -0.420889525236, 3, 2, 1),
        (0, -0.441112677707, 4, 1, 2),
        (0, 0.184389562945, 5, 3, 2),
        (0, 0.580653701419, 3, 0.5, 2),
    ]}
REFS["R-717 NH3"] = {
    "Tc": 405.56, "rc": 233.25000192, "R": 0.48820939114, "Pc": 11363.3911574,
    "Tmin": 195.495, "Tmax": 725, "pmax": 1000000, "dh": -19.5488605228, "ds": -0.0979144568546,
    "a0": [(0, -6.59406093944, 0), (0, 5.60101151988, 1), (1, 3, 0), (2, 2.224, 4.05858565934), (2, 3.148, 9.77660518789), (2, 0.957899999916, 17.8296676201), (1, -0.00106360153396, 0)],
    "anc": ([-7.24089393324, 1.41137304905, -1.35729232874, -0.856291059305, -1.64545998074], [1, 1.5, 2.5, 3.5, 5],
            [1.70243762878, 1.21190492602, -0.0765205577684, 1.02360733182, -112.32076741], [0.333333333333, 0.666666666667, 1.66666666667, 5.33333333333, 14.3333333333],
            [-1.65460929406, -2.88207858487, -4.92075351075, -16.0433223394, -41.241425909, -67.0783177099], [0.333333333333, 0.666666666667, 1.33333333333, 3, 6.16666666667, 11.8333333333]),
    "ar": [
        (0, 0.006132232, 4, 1, 0),
        (0, 1.7395866, 1, 0.382, 0),
        (0, -2.2261792, 1, 1, 0),
        (0, -0.30127553, 2, 1, 0),
        (0, 0.08967023, 3, 0.677, 0),
        (0, -0.076387037, 3, 2.915, 2),
        (0, -0.84063963, 2, 3.51, 2),
        (0, -0.27026327, 3, 1.063, 1),
        (1, 6.212578, 1, 0.655, 0.42776, -0.0726, 1.708, 1.036),
        (1, -5.7844357, 1, 1.3, 0.6424, -0.1274, 1.4865, 1.2777),
        (1, 2.4817542, 1, 3.1, 0.8175, 0.7527, 2.0915, 1.083),
        (1, -2.3739168, 2, 1.4395, 0.7995, 0.57, 2.43, 1.2906),
        (1, 0.01493697, 2, 1.623, 0.91, 2.2, 0.488, 0.928),
        (1, -3.7749264, 1, 0.643, 0.3574, -0.243, 1.1, 0.934),
        (1, 0.0006254348, 3, 1.13, 1.21, 2.96, 0.85, 0.919),
        (1, -1.7359e-05, 3, 4.5, 4.14, 3.02, 1.14, 1.852),
        (1, -0.13462033, 1, 1, 22.56, 0.9574, 945.64, 1.05897),
        (1, 0.07749072839, 1, 4, 22.68, 0.9576, 993.85, 1.05277),
        (2, -1.6909858, 1, 4.3315, -2.8452, 0.4478, 0.3696, 1.108, 1.244),
        (2, 0.93739074, 1, 4.015, -2.8342, 0.44689, 0.2962, 1.313, 0.6826),
        (0, 3.59608266071e-05, 1, 0.5, 0),
        (0, -7.78352495283e-05, 1, 2, 0),
        (0, 7.40570741022e-05, 1, 4, 0),
        (0, -8.19368582222e-05, 2, 1, 0),
        (0, 1.90344983558e-05, 2, 3, 0),
        (0, -3.46122138945e-05, 3, 1, 0),
        (0, -5.43614892857e-06, 4, 1.5, 0),
        (0, 1.50517998903e-07, 5, 2, 0),
        (0, 0.00250160117826, 2, 1, 1),
        (0, -0.000101059882221, 3, 2, 1),
        (0, -0.0050925152524, 4, 1, 2),
        (0, 0.00140716013624, 5, 3, 2),
        (0, -0.0181583343706, 3, 0.5, 2),
        (0, 5.82562480675e-05, 3, 3, 1),
        (0, 7.96531895723e-05, 4, 0.5, 1),
        (0, -0.00102768100124, 5, 1, 2),
        (0, 0.000898370097332, 6, 2, 2),
    ]}
REFS["R-502"] = {
    "Tc": 355.485613073, "rc": 570.7522, "R": 0.0744840712707, "Pc": 4080.48965849,
    "Tmin": 183.15, "Tmax": 450, "pmax": 20000, "dh": 101.440886486, "ds": 0.20627119574,
    "a0": [(1, 2.6429284557, 0), (0, -0.0135114288513, -1), (2, 0.629994467194, 12.2432788837), (2, 0.629994467194, 5.44370581772), (2, 0.629994467194, 5.31014277535), (2, 0.629994467194, 4.76779587604), (2, 0.629994467194, 4.51685925099), (2, 0.629994467194, 3.27027085555), (2, 0.629994467194, 2.41222949246), (2, 0.629994467194, 1.70394063142), (2, 0.629994467194, 1.49347765557), (2, 2.6425795153, 0.812972422434), (2, 3.92575870307, 3.65978242763), (1, 0.325206519523, 0)],
    "anc": ([-7.13840768958, 1.35295768935, 2.08617839356, -6.25120885193, 6.274753484, -11.5648083027, 16.694329213], [1, 1.5, 2, 2.5, 3.5, 5, 7],
            [-0.0931084777366, 2.08693934075, 0.0110564314578, 0.488156734263, 0.139762144572, -0.621534789265, 49.9468083211], [0, 0.333333333333, 0.666666666667, 1, 1.66666666667, 5.33333333333, 14.3333333333],
            [0.00223060639963, -1.63903956845, -3.13572954385, 1.7382748601, -6.42163844433, -14.8911787429, -37.9246133557, 111.441173812], [0, 0.333333333333, 0.666666666667, 1, 1.33333333333, 3, 6.16666666667, 11.8333333333]),
    "ar": [
        (0, 0.04409007902, 1, -1, 0),
        (0, 15.7265453052, 1, 1.75, 0),
        (0, -125.763891679, 1, 2.25, 0),
        (0, 217.241387508, 1, 2.5, 0),
        (0, -138.264029749, 1, 2.75, 0),
        (0, 30.2145198836, 1, 3, 0),
        (0, 0.00663553066546, 1, 5.5, 0),
        (0, 0.368549914269, 2, 1.5, 0),
        (0, -0.429541571107, 2, 1.75, 0),
        (0, 0.175324043441, 2, 3.5, 0),
        (0, 0.0785496621185, 3, 1, 0),
        (0, -0.00694931426595, 3, 4.5, 0),
        (0, -0.0394193469172, 4, 1.5, 0),
        (0, 0.00611782379918, 5, 0.5, 0),
        (0, -0.000250412996913, 6, 4.5, 0),
        (0, 0.000464616320089, 7, 1, 0),
        (0, 0.000194284787977, 7, 4, 0),
        (0, 5.35506420857e-06, 7, 5, 0),
        (0, -6.97253912739e-05, 8, -0.5, 0),
        (0, -4.35079194171e-05, 8, 3.5, 0),
        (0, 0.144176003671, 2, 5, 2),
        (0, -0.116351222002, 2, 7, 2),
        (0, 0.00219900419873, 2, 12, 2),
        (0, -2.58385769246e-05, 2, 15, 2),
        (0, 0.0122210778398, 3, 3.5, 3),
        (0, -0.0220190048292, 4, 3.5, 2),
        (0, 0.0191869527029, 4, 8, 2),
        (0, 1.49810327934e-06, 4, 15, 2),
        (0, -0.00486439376692, 4, 25, 4),
        (0, 0.0213754156212, 6, 3, 2),
        (0, -0.00245759750049, 6, 9, 2),
        (0, 0.00318816056937, 6, 19, 4),
        (0, -0.00350668924632, 8, 2, 2),
        (0, 0.00115592878221, 8, 7, 2),
        (0, -0.001042340083, 8, 13, 4),
        (0, 0.446563754457, 1, 0.25, 0),
        (0, -1.30168292063, 1, 1.25, 0),
        (0, 0.273285261864, 1, 1.5, 0),
        (0, 0.0421644438118, 3, 0.25, 0),
        (0, 0.000160684847584, 7, 0.875, 0),
        (0, 0.360512974185, 1, 2.375, 1),
        (0, 0.416308863695, 2, 2, 1),
        (0, -0.0078770577055, 5, 2.125, 1),
        (0, -0.228323495725, 1, 3.5, 2),
        (0, 0.00597387632892, 1, 6.5, 2),
        (0, -0.0537238053429, 4, 4.75, 2),
        (0, -0.00930508153967, 2, 12.5, 3),
        (0, -0.0121193770574, 1, 3, 0),
        (0, 0.00130674209205, 2, 5, 0),
        (0, 0.0004090694117, 3, 2, 0),
        (0, -0.0266961649253, 1, 0.5, 0),
        (0, 0.00261262335984, 1, 2, 0),
        (0, 0.0142357117066, 1, 4, 0),
        (0, 0.0123977722676, 2, 1, 0),
        (0, -0.00850187305439, 2, 3, 0),
        (0, 0.00841724195529, 3, 1, 0),
        (0, -0.000920290276924, 4, 1.5, 0),
        (0, -0.000395122076149, 5, 2, 0),
        (0, 0.0181671483996, 2, 1, 1),
        (0, -0.0327835454523, 3, 2, 1),
        (0, -0.112670020089, 4, 1, 2),
        (0, 0.0113077794509, 5, 3, 2),
        (0, 0.157416157885, 3, 0.5, 2),
    ]}
REFS["R-13"] = {
    "Tc": 303.049905634, "rc": 587.158388271, "R": 0.0795959180157, "Pc": 3973.10904475,
    "Tmin": 150, "Tmax": 450, "pmax": 50000, "dh": 120.53869434, "ds": 0.278748102368,
    "a0": [(1, 1.4766458, 0), (0, -2.73870275743, -1), (0, -0.335910228702, -2), (0, 0.19902262058, -3), (0, -0.0266525028432, -4), (1, -0.012226207854, 0)],
    "anc": ([-6.85763097636, 1.60806986127, 0.228653007143, -2.49307780959, 1.08432923627, -2.93987917415, -0.419587372332], [1, 1.5, 2, 2.5, 3.5, 5, 7],
            [-0.0659269840708, 1.42336083206, 2.49253419816, -2.57152363027, 1.64703258363, -1.65659610846, 267.234976268], [0, 0.333333333333, 0.666666666667, 1, 1.66666666667, 5.33333333333, 14.3333333333],
            [-0.00185541932434, -0.799267104544, -7.10083218879, 9.82398361856, -11.991352288, -11.7890670601, -45.0565718253, -5.46574497286], [0, 0.333333333333, 0.666666666667, 1, 1.33333333333, 3, 6.16666666667, 11.8333333333]),
    "ar": [
        (0, 0.767969672482, 1, 0, 0),
        (0, -1.95451794958, 1, 1, 0),
        (0, 0.942062060875, 1, 2, 0),
        (0, -1.07818277321, 1, 3, 0),
        (0, 0.116735301716, 1, 4, 0),
        (0, 0.232418853086, 2, 0, 0),
        (0, -0.409021275277, 2, 1, 0),
        (0, 0.379406750203, 2, 2, 0),
        (0, -0.0634309328999, 3, 0, 0),
        (0, 0.174275016805, 3, 1, 0),
        (0, 0.0556124433027, 4, 0, 0),
        (0, -0.156508971946, 4, 1, 0),
        (0, 0.0262522835189, 5, 1, 0),
        (0, -0.621097536049, 0, 3, 0),
        (0, 0.780625640221, 0, 4, 0),
        (0, -0.131471644856, 0, 5, 0),
        (0, -0.0402372517993, 2, 3, 2),
        (0, 0.437453570185, 2, 4, 2),
        (0, -0.448060571105, 2, 5, 2),
        (0, 0.621097536049, 0, 3, 2),
        (0, -0.780625640221, 0, 4, 2),
        (0, 0.131471644856, 0, 5, 2),
        (0, 0.00851890112611, 1, 0.5, 0),
        (0, 0.0129482498087, 1, 2, 0),
        (0, -0.0363665309299, 1, 4, 0),
        (0, -0.0632765873345, 2, 1, 0),
        (0, 0.0701459650128, 2, 3, 0),
        (0, 0.065851726963, 3, 1, 0),
        (0, -0.0107372231259, 4, 1.5, 0),
        (0, -0.00179082371939, 5, 2, 0),
        (0, 0.0424500518363, 2, 1, 1),
        (0, -0.349261856584, 3, 2, 1),
        (0, -0.224319157585, 4, 1, 2),
        (0, 0.137664304991, 5, 3, 2),
        (0, 0.287133851304, 3, 0.5, 2),
    ]}


# ---------- REFRIGERANTES (ecuaciones de estado de Helmholtz) ----------
# a = a0 + ar (energia libre de Helmholtz reducida), tau = Tc/T, de = rho/rc.
# Saturacion por el criterio de Maxwell (metodo de Akasaka). h, u y s llevan
# la referencia del cuadernillo (dh, ds). T en K, P en kPa.


def r_ders(F, tau, de):
    # ar y sus derivadas (a, a_d, a_dd, a_t, a_tt, a_dt) en una pasada
    lt = log(tau)
    ld = log(de)
    a = 0.0
    ad = 0.0
    add = 0.0
    at = 0.0
    att = 0.0
    adt = 0.0
    for q in F["ar"]:
        k = q[0]
        d = q[2]
        t = q[3]
        G = 0.0
        G1 = 0.0
        G2 = 0.0
        H = 0.0
        H1 = 0.0
        H2 = 0.0
        if k == 0:
            if q[4] > 0:
                p = de ** q[4]
                G = -p
                G1 = -q[4] * p / de
                G2 = -q[4] * (q[4] - 1) * p / (de * de)
        elif k == 1:
            x = de - q[5]
            y = tau - q[7]
            G = -q[4] * x * x
            G1 = -2 * q[4] * x
            G2 = -2 * q[4]
            H = -q[6] * y * y
            H1 = -2 * q[6] * y
            H2 = -2 * q[6]
        else:
            x = de - q[5]
            y = tau - q[7]
            G = q[4] * x * x
            G1 = 2 * q[4] * x
            G2 = 2 * q[4]
            w = q[6] * y * y + q[8]
            w1 = 2 * q[6] * y
            H = 1 / w
            H1 = -w1 / (w * w)
            H2 = -2 * q[6] / (w * w) + 2 * w1 * w1 / (w * w * w)
        v = q[1] * exp(d * ld + t * lt + G + H)
        A1 = d / de + G1
        B1 = t / tau + H1
        a = a + v
        ad = ad + v * A1
        add = add + v * (A1 * A1 - d / (de * de) + G2)
        at = at + v * B1
        att = att + v * (B1 * B1 - t / (tau * tau) + H2)
        adt = adt + v * A1 * B1
    return a, ad, add, at, att, adt


def r_a0(F, tau):
    # Parte ideal (sin ln de) y sus dos derivadas respecto de tau
    a = 0.0
    at = 0.0
    att = 0.0
    for q in F["a0"]:
        c = q[1]
        e = q[2]
        if q[0] == 0:
            a = a + c * tau ** e
            if e != 0:
                at = at + c * e * tau ** (e - 1)
                att = att + c * e * (e - 1) * tau ** (e - 2)
        elif q[0] == 1:
            a = a + c * log(tau)
            at = at + c / tau
            att = att - c / (tau * tau)
        elif q[0] == 2:
            z = exp(e * tau)
            a = a + c * log(1 - 1 / z)
            at = at + c * e / (z - 1)
            att = att - c * e * e * z / ((z - 1) * (z - 1))
        else:
            a = a + c * tau * log(tau)
            at = at + c * (log(tau) + 1)
            att = att + c / tau
    return a, at, att


def r_eval(F, T, de):
    # Valores (P, v, u, h, s) y sus derivadas respecto de de (a T fija)
    # y de T (a de fija)
    R = F["R"]
    Tc = F["Tc"]
    rc = F["rc"]
    tau = Tc / T
    a, ad, add, at, att, adt = r_ders(F, tau, de)
    o, ot, ott = r_a0(F, tau)
    P = rc * de * R * T * (1 + de * ad)
    Pd = rc * R * T * (1 + 2 * de * ad + de * de * add)
    PT = rc * de * R * (1 + de * ad - de * tau * adt)
    v = 1 / (rc * de)
    vd = -v / de
    u = R * Tc * (ot + at) + F["dh"]
    ud = R * Tc * adt
    uT = -R * Tc * (ott + att) * tau / T
    s = R * (tau * (ot + at) - o - log(de) - a) + F["ds"]
    sd = R * (tau * adt - 1 / de - ad)
    sT = -R * tau * tau * (ott + att) / T
    return ((P, v, u, u + P * v, s),
            (Pd, vd, ud, ud + Pd * v + P * vd, sd),
            (PT, 0.0, uT, uT + PT * v, sT))


def r_P(F, T, de):
    # Presion y su derivada respecto de de (solo parte residual)
    a, ad, add, at, att, adt = r_ders(F, F["Tc"] / T, de)
    k = F["rc"] * F["R"] * T
    return k * de * (1 + de * ad), k * (1 + 2 * de * ad + de * de * add)


def r_anc(F, T):
    # Ecuaciones auxiliares (solo valores iniciales): (P, de liq, de vap)
    th = 1 - T / F["Tc"]
    if th < 0:
        th = 0.0
    c = F["anc"]
    s = 0.0
    for i in range(len(c[0])):
        s = s + c[0][i] * th ** c[1][i]
    dl = 1.0
    for i in range(len(c[2])):
        dl = dl + c[2][i] * th ** c[3][i]
    dv = 0.0
    for i in range(len(c[4])):
        dv = dv + c[4][i] * th ** c[5][i]
    return F["Pc"] * exp(s * F["Tc"] / T), dl, exp(dv)


def r_sat(F, T):
    # Saturacion a T (criterio de Maxwell): (P, de liquido, de vapor)
    tau = F["Tc"] / T
    P, dl, dv = r_anc(F, T)
    for i in range(30):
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
        if D == 0:
            break
        nl = dl + ((Kv - Kl) * Jdv - (Jv - Jl) * Kdv) / D
        nv = dv + ((Kv - Kl) * Jdl - (Jv - Jl) * Kdl) / D
        if nl <= 0 or nv <= 0 or nl > 8 or nv >= nl:
            break       # sin solucion (muy cerca del punto critico)
        ok = abs(nl - dl) < 1e-10 * dl and abs(nv - dv) < 1e-10 * dv
        dl = nl
        dv = nv
        if ok:
            break
    return r_P(F, T, dl)[0], dl, dv


def r_tsat(F, P):
    # Temperatura de saturacion (K) a P (kPa): secante sobre ln P
    lo = F["Tmin"]
    hi = F["Tc"]
    for i in range(50):
        m = (lo + hi) / 2
        if r_anc(F, m)[0] < P:
            lo = m
        else:
            hi = m
    T0 = (lo + hi) / 2
    T1 = T0 * 1.0005
    f0 = log(r_sat(F, T0)[0] / P)
    f1 = log(r_sat(F, T1)[0] / P)
    for i in range(15):
        if f1 == f0:
            break
        T2 = T1 - f1 * (T1 - T0) / (f1 - f0)
        T0 = T1
        f0 = f1
        T1 = T2
        if abs(T1 - T0) < 1e-10 * T1:
            break
        f1 = log(r_sat(F, T1)[0] / P)
    return T1


def r_dens(F, T, P, lo, hi, x):
    # de con P(T, de) = P en [lo, hi], empezando en x (Newton con
    # biseccion geometrica de seguridad)
    n = 0
    while r_P(F, T, hi)[0] < P and n < 40:
        lo = hi
        hi = hi * 1.3
        n = n + 1
    if x <= lo or x >= hi:
        x = (lo * hi) ** 0.5
    for i in range(100):
        p, dp = r_P(F, T, x)
        if p > P:
            hi = x
        else:
            lo = x
        if abs(p - P) <= 1e-11 * P:
            return x
        xn = -1.0
        if dp > 0:
            xn = x - (p - P) / dp
        if xn <= lo or xn >= hi:
            xn = (lo * hi) ** 0.5
        if abs(xn - x) <= 1e-14 * x:
            return xn
        x = xn
    return x


def r_TP(F, T, P, x0):
    # de en (T, P), sabiendo si es liquido (P > Psat) o vapor.
    # x0: valor inicial (o 0 si no hay).
    Tc = F["Tc"]
    lo = 1e-9
    hi = 3.0
    xi = P / (F["rc"] * F["R"] * T)
    if T < Tc:
        if T > 0.95 * Tc:
            Ps, dl, dv = r_sat(F, T)
        else:
            Ps, dl, dv = r_anc(F, T)
            dl = dl * 0.98
            dv = dv * 1.02
        if P > Ps:
            lo = dl
            xi = dl / 0.98
        else:
            hi = dv
    if x0 > lo and x0 < hi:
        xi = x0
    return r_dens(F, T, P, lo, hi, xi)


def r_mezcla(F, T, x):
    # Estado de mezcla de titulo x a T
    P, dl, dv = r_sat(F, T)
    f = r_eval(F, T, dl)[0]
    g = r_eval(F, T, dv)[0]
    pr = []
    for j in range(1, 5):
        pr.append(f[j] + x * (g[j] - f[j]))
    return T, P, x, pr


def r_iso_P(F, P, j, y, lo, hi):
    # Newton en T (P fija) para que la propiedad j valga y
    fl = r_eval(F, lo, r_TP(F, lo, P, 0))[0][j] - y
    fh = r_eval(F, hi, r_TP(F, hi, P, 0))[0][j] - y
    if fl * fh > 0:
        return None
    T = (lo + hi) / 2
    de = 0.0
    for i in range(60):
        de = r_TP(F, T, P, de)
        val, dd, dT = r_eval(F, T, de)
        f = val[j] - y
        if abs(f) <= 1e-10 * (1 + abs(y)):
            return T
        if f * fl > 0:
            lo = T
            fl = f
        else:
            hi = T
        dydT = dT[j] - dd[j] * dT[0] / dd[0]
        Tn = -1.0
        if dydT != 0:
            Tn = T - f / dydT
        if Tn <= lo or Tn >= hi:
            Tn = (lo + hi) / 2
        if abs(Tn - T) <= 1e-12 * T:
            return Tn
        T = Tn
    return T


def r_fxT(F, T, x, j, y):
    P, dl, dv = r_sat(F, T)
    f = r_eval(F, T, dl)[0][j]
    g = r_eval(F, T, dv)[0][j]
    return f + x * (g - f) - y


def r_illinois(fun, a, b, fa, fb):
    # Raiz de fun entre a y b, con fa y fb de distinto signo (regula
    # falsi, metodo Illinois)
    m = a
    for n in range(60):
        m = a - fa * (b - a) / (fb - fa)
        fm = fun(m)
        if abs(fm) <= 1e-11 or abs(b - a) <= 1e-12 * abs(b):
            return m
        if fm * fa > 0:
            a = m
            fa = fm
            fb = fb / 2
        else:
            b = m
            fb = fm
            fa = fa / 2
    return m


def r_raices(fun, xs):
    # Todas las raices de fun en la malla xs. Mira los cambios de signo y,
    # si |fun| tiene un minimo sin cambio de signo, busca el extremo
    # (seccion aurea): si cruza el cero hay dos raices muy juntas.
    fs = []
    for x in xs:
        fs.append(fun(x))
    sol = []
    for i in range(len(xs) - 1):
        if fs[i] * fs[i + 1] <= 0:
            r = r_illinois(fun, xs[i], xs[i + 1], fs[i], fs[i + 1])
            if len(sol) == 0 or abs(r - sol[-1]) > 1e-9 * abs(r):
                sol.append(r)
        elif i > 0 and fs[i - 1] * fs[i] > 0 and abs(fs[i]) < abs(fs[i - 1]) and abs(fs[i]) < abs(fs[i + 1]):
            sg = 1.0
            if fs[i] < 0:
                sg = -1.0
            a = xs[i - 1]
            b = xs[i + 1]
            c = b - 0.618034 * (b - a)
            d = a + 0.618034 * (b - a)
            fc = sg * fun(c)
            fd = sg * fun(d)
            for n in range(12):
                if fc < fd:
                    b = d
                    d = c
                    fd = fc
                    c = b - 0.618034 * (b - a)
                    fc = sg * fun(c)
                else:
                    a = c
                    c = d
                    fc = fd
                    d = a + 0.618034 * (b - a)
                    fd = sg * fun(d)
            xe = (a + b) / 2
            fe = fun(xe)
            if fe * fs[i] <= 0:
                sol.append(r_illinois(fun, xs[i - 1], xe, fs[i - 1], fe))
                sol.append(r_illinois(fun, xe, xs[i + 1], fe, fs[i + 1]))
    return sol


def r_resuelve(F, k):
    # k: 2 variables (T en K, P en kPa, x, v, u, h, s). Devuelve
    # (T, P, x, [v, u, h, s]) o un texto de error.
    J = {"v": 1, "u": 2, "h": 3, "s": 4}
    otra = None
    for c in k:
        if c in J:
            otra = c
    Tc = F["Tc"]
    if "T" in k and (k["T"] < F["Tmin"] or k["T"] > F["Tmax"]):
        return "T fuera de rango"
    if "P" in k and k["P"] > F["pmax"]:
        return "P fuera de rango"
    if "T" in k and "P" in k:
        T = k["T"]
        P = k["P"]
        if T < Tc:
            Ps = r_sat(F, T)[0]
            if abs(P - Ps) <= 5e-4 * Ps:
                return "T y P en saturacion: usa T y x"
        return T, P, None, r_eval(F, T, r_TP(F, T, P, 0))[0][1:]
    if "x" in k:
        x = k["x"]
        if "T" in k:
            if k["T"] >= Tc * 0.999:
                return "T >= Tc: sin campana"
            return r_mezcla(F, k["T"], x)
        if "P" in k:
            if k["P"] >= F["Pc"] * 0.999:
                return "P >= Pc: sin campana"
            return r_mezcla(F, r_tsat(F, k["P"]), x)
        j = J[otra]
        y = k[otra]
        # Recorre la campana (puntos mas juntos cerca de Tc)
        N = 20
        Ts = []
        for i in range(N + 1):
            w = 1.0 - i / N
            Ts.append(F["Tmin"] + (Tc * 0.995 - F["Tmin"]) * (1 - w * w))
        esc = 1 + abs(y)
        sol = r_raices(lambda T: r_fxT(F, T, x, j, y) / esc, Ts)
        if len(sol) == 0:
            return "Sin solucion con ese x"
        r = r_mezcla(F, sol[0], x)
        otras = []
        for T in sol[1:]:
            if abs(T - sol[0]) > 1e-6:
                otras.append((T, r_sat(F, T)[0]))
        if len(otras) > 0:
            r = r + (otras,)
        return r
    if otra is None or ("T" not in k and "P" not in k):
        return "Usa T, P o x en la pareja"
    j = J[otra]
    y = k[otra]
    if "T" in k:
        T = k["T"]
        dmax = r_TP(F, T, F["pmax"], 0)
        tramos = [(1e-9, dmax, 24)]
        mez = None
        if T < Tc * 0.999:
            P, dl, dv = r_sat(F, T)
            f = r_eval(F, T, dl)[0]
            g = r_eval(F, T, dv)[0]
            if f[j] <= y <= g[j]:
                mez = r_mezcla(F, T, (y - f[j]) / (g[j] - f[j]))
            tramos = [(1e-9, dv, 16), (dl, dmax, 8)]
        sol = []
        if j == 1:
            de = 1 / (y * F["rc"])
            for a, b, n in tramos:
                if a <= de <= b:
                    sol.append(de)
        else:
            # Malla uniforme en de^(1/3): densa tambien en la zona de liquido
            esc = 1 + abs(y)
            for a, b, n in tramos:
                a3 = a ** (1 / 3.0)
                b3 = b ** (1 / 3.0)
                ds = []
                for i in range(n + 1):
                    ds.append((a3 + (b3 - a3) * i / n) ** 3)
                ds[0] = a
                ds[n] = b
                sol = sol + r_raices(lambda d: (r_eval(F, T, d)[0][j] - y) / esc, ds)
        otras = []
        for de in sol:
            otras.append((T, r_P(F, T, de)[0]))
        if mez is not None:
            r = mez
        elif len(sol) > 0:
            p = r_eval(F, T, sol[0])[0]
            r = (T, p[0], None, p[1:])
            otras = otras[1:]
        else:
            return "Valor fuera de rango"
        if len(otras) > 0:
            r = r + (otras,)
        return r
    P = k["P"]
    lo = F["Tmin"]
    hi = F["Tmax"]
    if P < F["Pc"] * 0.999:
        Ts = r_tsat(F, P)
        Ps, dl, dv = r_sat(F, Ts)
        f = r_eval(F, Ts, dl)[0]
        g = r_eval(F, Ts, dv)[0]
        if f[j] <= y <= g[j]:
            return r_mezcla(F, Ts, (y - f[j]) / (g[j] - f[j]))
        if y < f[j]:
            hi = Ts * (1 - 1e-7)
        else:
            lo = Ts * (1 + 1e-7)
    T = r_iso_P(F, P, j, y, lo, hi)
    if T is None:
        return "Valor fuera de rango"
    return T, P, None, r_eval(F, T, r_TP(F, T, P, 0))[0][1:]


def fase_ref(F, T, P, x):
    # Nombre de la fase de un refrigerante
    if x is not None:
        if x <= 0.000000001:
            return "liquido saturado"
        if x >= 0.999999999:
            return "vapor saturado"
        return "mezcla saturada"
    if T >= F["Tc"]:
        return "supercritico"
    if P > r_sat(F, T)[0]:
        return "liquido comprimido"
    return "vapor sobrecalentado"


def refri(g, ut, up):
    # Refrigerante: 2 variables (una de ellas T, P o x) y calcula el resto.
    # Devuelve el punto calculado (None si hay un aviso)
    a, b = elige_vars(AV, ADESC, (), 2)
    if a not in ("T", "P", "x") and b not in ("T", "P", "x"):
        avisa("Pon T, P o x como uno de los datos")
        return None
    k = {}
    k[a] = pide_valor(a, ut, up)
    k[b] = pide_valor(b, ut, up)
    print("Calculando...")
    return resultado(calcula(g, k))


def pags_ref(pt, up):
    # Paginas de resultados de un punto de refrigerante (P en kPa)
    F = REFS[pt["g"][0]]
    k = pt["k"]
    r = pt["r"]
    T = r[0]
    P = r[1]
    x = r[2]
    pr = r[3]
    if x is None:
        lx = "x = -"
    else:
        lx = "x = %.5g%s" % (x, marca(k, "x"))
    p1 = [titulo(pt, fase_ref(F, T, P, x)),
          "T = %.6g K%s" % (T, marca(k, "T")),
          "  = %.6g C" % (T - 273.15),
          "P = %.6g %s%s" % (P / UP[up][1], UP[up][0], marca(k, "P")),
          lx]
    b1 = ["v = %.5g m3/kg%s" % (pr[0], marca(k, "v")),
          "u = %.6g kJ/kg%s" % (pr[1], marca(k, "u")),
          "h = %.6g kJ/kg%s" % (pr[2], marca(k, "h")),
          "s = %.6g kJ/kgK%s" % (pr[3], marca(k, "s"))]
    if len(r) > 4:
        for t2, p2 in r[4]:
            # Las 4 lineas de cada solucion van juntas en la misma pagina
            b1.append(["Otra solucion:",
                       "T = %.6g K" % t2,
                       "  = %.6g C" % (t2 - 273.15),
                       "P = %.6g %s" % (p2 / UP[up][1], UP[up][0])])
        b1.append([])       # lo que sigue va en otra pagina, para no mezclarlo
    info = []
    sat = []
    if T < F["Tc"] * 0.999:
        Ps, dl, dv = r_sat(F, T)
        if x is None:
            info.append("Psat = %.6g %s" % (Ps / UP[up][1], UP[up][0]))
        if x is not None:
            f = r_eval(F, T, dl)[0]
            g = r_eval(F, T, dv)[0]
            sat = ["vf = %.6g" % f[1], "vg = %.6g" % g[1],
                   "uf = %.6g" % f[2], "ufg = %.6g" % (g[2] - f[2]),
                   "ug = %.6g" % g[2],
                   "hf = %.6g" % f[3], "hfg = %.6g" % (g[3] - f[3]),
                   "hg = %.6g" % g[3], "sf = %.6g" % f[4],
                   "sfg = %.6g" % (g[4] - f[4]), "sg = %.6g" % g[4]]
    if x is None and P < F["Pc"] * 0.999:
        Ts = r_tsat(F, P)
        info.append("Tsat = %.6g K" % Ts)
        info.append("     = %.6g C" % (Ts - 273.15))
    return en_paginas(p1 + b1 + sat + info)


# ---------- DATOS DEL CUADERNILLO: TABLAS 2 A 5 ----------
# Tabla 2: (nombre, M kg/kmol, Tc K, pc bar, Zc); 0 = sin datos criticos
T2 = [
    ("Acetileno C2H2", 26.04, 309, 62.8, 0.274),
    ("Agua H2O", 18.02, 647.3, 220.9, 0.233),
    ("Aire", 28.97, 133, 37.7, 0.284),
    ("Amoniaco NH3", 17.04, 406, 112.8, 0.242),
    ("Argon Ar", 39.94, 151, 48.6, 0.290),
    ("Benceno C6H6", 78.11, 563, 49.3, 0.274),
    ("Butano C4H10", 58.12, 425, 38.0, 0.274),
    ("Carbono C", 12.01, 0, 0, 0),
    ("Cobre Cu", 63.54, 0, 0, 0),
    ("Diox. azufre SO2", 64.06, 431, 78.7, 0.268),
    ("Diox. carbono CO2", 44.01, 304, 73.9, 0.276),
    ("Etano C2H6", 30.07, 305, 48.8, 0.285),
    ("Etanol C2H5OH", 46.07, 516, 63.8, 0.249),
    ("Etileno C2H4", 28.05, 283, 51.2, 0.270),
    ("Helio He", 4.003, 5.2, 2.3, 0.300),
    ("Hidrogeno H2", 2.018, 33.2, 13.0, 0.304),
    ("Metano CH4", 16.04, 191, 46.4, 0.290),
    ("Metanol CH3OH", 32.05, 513, 79.5, 0.220),
    ("Monox. carbono CO", 28.01, 133, 35.0, 0.294),
    ("Nitrogeno N2", 28.01, 126, 33.9, 0.291),
    ("Octano C8H18", 114.22, 569, 24.9, 0.258),
    ("Oxigeno O2", 32.00, 154, 50.5, 0.290),
    ("Propano C3H8", 44.09, 370, 42.7, 0.276),
    ("Propileno C3H6", 42.08, 365, 46.2, 0.276),
    ("R-12 CCl2F2", 120.92, 385, 41.2, 0.278),
    ("R-134a CF3CH2F", 102.03, 374, 40.7, 0.260),
]
# Tabla 3: cp = a + b t, cv = av + b t (kJ/kg K, t en C, de 0 a 1500 C).
# El valor medio entre t1 y t2 es el de t = (t1 + t2) / 2.
# (gas, a, av, b), tal como vienen en el cuadernillo
T3 = [
    ("O2", 0.9203, 0.6603, 0.000213),
    ("N2", 1.024, 0.7272, 0.0001771),
    ("Aire", 0.9956, 0.7088, 0.000018598),
    ("H2O", 1.8330, 1.3716, 0.0006222),
    ("CO2", 0.8654, 0.6764, 0.0004886),
    ("CO", 1.0311, 0.7337, 0.00004886),
    ("SO2", 0.6539, 0.5241, 0.0002722),
]
# Tabla 4: hf y gf en kJ/kmol, s0 en kJ/(kmol K), a 298 K y 1 atm.
# (nombre, M kg/kmol, hf, gf, s0); None = no viene en la tabla
T4 = [
    ("C(s) Carbono", 12.011, 0, 0, 5.74),
    ("H2(g) Hidrogeno", 2.016, 0, 0, 130.57),
    ("N2(g) Nitrogeno", 28.014, 0, 0, 191.50),
    ("O2(g) Oxigeno", 31.998, 0, 0, 205.03),
    ("CO(g) Monox. carb.", 28.010, -110530, -137150, 197.54),
    ("CO2(g) Diox. carb.", 44.009, -393520, -394380, 213.69),
    ("H2O(g) Agua vapor", 18.015, -241820, -228590, 188.72),
    ("H2O(l) Agua liq.", 18.015, -285830, -237180, 69.95),
    ("H2O2(g) Peroxido", 34.014, -136310, -105600, 232.63),
    ("NH3(g) Amoniaco", 17.031, -46190, -16590, 192.33),
    ("O(g) Oxigeno at.", 15.999, 249170, 231770, 160.95),
    ("H(g) Hidrogeno at.", 1.008, 218000, 203290, 114.61),
    ("N(g) Nitrogeno at.", 14.007, 472680, 455510, 153.19),
    ("OH(g) Oxidrilo", 17.007, 39460, 34280, 183.75),
    ("CH4(g) Metano", 16.043, -74850, -50790, 186.16),
    ("C2H2(g) Acetileno", 26.038, 226730, 209170, 200.85),
    ("C2H4(g) Etileno", 28.054, 52280, 68120, 219.83),
    ("C2H6(g) Etano", 30.070, -84680, -32890, 229.49),
    ("C3H6(g) Propileno", 42.081, 20410, 62720, 266.94),
    ("C3H8(g) Propano", 44.097, -103850, -23490, 269.91),
    ("C4H10(g) Butano", 58.124, -126150, -15710, 310.03),
    ("C5H12(g) Pentano", 72.151, -146440, -8200, 348.40),
    ("C8H18(g) Octano", 114.232, -208450, 17320, 463.67),
    ("C8H18(l) Octano", 114.232, -249910, 6610, 360.79),
    ("C6H6(g) Benceno", 78.114, 82930, 129660, 269.20),
    ("CH3OH(g) Metanol", 32.042, -200890, -162140, 239.70),
    ("CH3OH(l) Metanol", 32.042, -238810, -166290, 126.80),
    ("C2H5OH(g) Etanol", 46.069, -235310, -168570, 282.59),
    ("C2H5OH(l) Etanol", 46.069, -277690, -174890, 160.70),
    ("SO2(g) Diox. azuf.", 64.058, -296991, None, None),
]


def elige_de(nombres):
    # Menu numerado de LINEAS en LINEAS (Enter = ver mas; tambien vale m).
    # Devuelve el indice elegido
    pag = 0
    pre = ""
    while True:
        for i in range(pag * LINEAS, min(pag * LINEAS + LINEAS, len(nombres))):
            print("%d %s" % (i + 1, nombres[i]))
        txt = input(pre + "No. (Ent=mas): ")
        pre = ""
        if txt == "" or txt == "m":
            pag = pag + 1
            if pag * LINEAS >= len(nombres):
                pag = 0
        else:
            try:
                n = int(float(txt))
            except ValueError:
                pre = "?"
                continue
            if 1 <= n <= len(nombres):
                return n - 1
            pre = "?"


def tabla2(up):
    # Masa molar, R y punto critico
    n, M, Tc, Pc, Zc = T2[elige_de([e[0] for e in T2])]
    l = [n, "M = %.5g kg/kmol" % M, "R = %.5g kJ/kgK" % (RU / M)]
    if Tc > 0:
        l.append("Tc = %.5g K" % Tc)
        l.append("   = %.5g C" % (Tc - 273.15))
        l.append("pc = %.4g bar" % Pc)
        if up != 2:
            l.append("   = %.6g %s" % (Pc * 100.0 / UP[up][1], UP[up][0]))
        l.append("Zc = %.3f" % Zc)
    else:
        l.append("Sin punto critico")
    return en_paginas(l)


def tabla3(ut):
    # cp y cv medios entre t1 y t2 con las rectas de la tabla 3
    g, a, av, b = T3[elige_de([e[0] for e in T3])]
    if ut == 1:
        t1 = pide("T1 [K]: ", 1) - 273.15
        t2 = pide("T2 [K]: ", 1) - 273.15
    else:
        t1 = pide("t1 [C]: ", 2)
        t2 = pide("t2 [C]: ", 2)
    tm = (t1 + t2) / 2
    cp = a + b * tm
    cv = av + b * tm
    p1 = [g + " (cp, cv medios)",
          "t media = %.6g C" % tm,
          "cp = %.5g kJ/kgK" % cp,
          "cv = %.5g kJ/kgK" % cv,
          "k = cp/cv = %.5g" % (cp / cv)]
    p2 = ["dh = cp (t2 - t1)",
          "   = %.6g kJ/kg" % (cp * (t2 - t1)),
          "du = cv (t2 - t1)",
          "   = %.6g kJ/kg" % (cv * (t2 - t1)),
          "R = cp - cv = %.4g" % (a - av)]
    p3 = ["Recta (t en C):",
          "cp = %.5g" % a,
          "   + %.6g t" % b,
          "cv = %.5g" % av,
          "   + %.6g t" % b]
    if tm < 0 or tm > 1500:
        p1[0] = g + " (fuera 0-1500C)"
    return [p1, p2, p3]


def tabla4():
    # Entalpia y funcion de Gibbs de formacion y entropia absoluta
    n, M, hf, gf, s0 = T4[elige_de([e[0] for e in T4])]
    l = [n, "hf = %d kJ/kmol" % hf]
    if gf is None:
        l = l + ["gf = - (no en tabla)", "s0 = - (no en tabla)"]
    else:
        l = l + ["gf = %d kJ/kmol" % gf, "s0 = %.2f kJ/kmolK" % s0]
    l = l + ["M = %.5g kg/kmol" % M]
    # Los valores por kg van juntos, con su titulo, en la misma pagina
    kg = ["Por kg:", "hf = %.6g kJ/kg" % (hf / M)]
    if gf is not None:
        kg = kg + ["gf = %.6g kJ/kg" % (gf / M), "s0 = %.5g kJ/kgK" % (s0 / M)]
    l.append(kg)
    return en_paginas(l)


# Tabla 5: composicion y poder calorifico de combustibles (tal como vienen
# en el cuadernillo). (subtabla, unidades, [(combustible, "dato=valor;...")])
T5 = [
    ("5.1.1 Carbones", "% peso; PCS kJ/kg", [
        ("Turba", "base seca sin ceniz;M.volatil=68;PCS=20950;C=57.5;H=5.5;N=1.9;S=0.1;O=35"),
        ("Lignito", "Humedad=33.3;M.volatil=43.6;C fijo=45.3;Cenizas=11.1;PCS=16491;C=63.3;H=4.5;N=1;S=1.1;A=11.1;O=19"),
        ("Sub-bituminoso", "Humedad=23.4;M.volatil=40.8;C fijo=54;Cenizas=5.2;PCS=21376;C=72;H=5;N=0.95;S=0.44;A=5.2;O=16.41"),
        ("Bituminoso", "Humedad=5.2;M.volatil=40.2;C fijo=50.7;Cenizas=9.1;PCS=29168;C=74;H=5.1;N=1.6;S=2.3;A=9.1;O=7.9"),
        ("Antracita", "Humedad=7.7;M.volatil=6.4;C fijo=83.1;Cenizas=10.5;PCS=27656;C=83.7;H=1.9;N=0.9;S=0.7;A=10.5;O=2.3"),
    ]),
    ("5.1.2 Carbones Esp.", "% peso; PCS kJ/kg", [
        ("Lignito fibroso", "M.volatil=70;PCS=16720;C=55-65;H=5-6;O+N=30-39"),
        ("Lignito comun", "M.volatil=65;PCS=22990;C=65-75;H=4-6;O+N=20-30"),
        ("Lignito bitumin.", "M.volatil=60;PCS=29260;C=70-80;H=6-8;O+N=12-24"),
        ("Hulla seca", "M.volatil=40-50;PCS=27170 a 33440;C=75-80;H=4.5-5.5;O+N=12.5-15"),
        ("Hulla grasa ll.lar", "M.volatil=32-40;PCS=27170 a 33440;C=80-85;H=5-6;O+N=10-14"),
        ("Hulla grasa", "M.volatil=26-32;PCS=27170 a 33440;C=84-89;H=5-5.5;O+N=5.5-11"),
        ("Hulla grasa ll.cor", "M.volatil=18-26;PCS=27170 a 33440;C=88-91;H=4.5-5.5;O+N=5.5-7"),
        ("Hulla magra", "M.volatil=8-18;PCS=27170 a 33440;C=90-93;H=4-4.5;O+N=3-5.5"),
    ]),
    ("5.1.3 Maderas", "8% humed.; PCS kJ/kg", [
        ("Roble", "C=48.78;H=6.09;O=44.98;A=0.15;PCS=19030"),
        ("Pino", "C=59.00;H=7.19;O=32.68;A=1.13;PCS=26330"),
        ("Cipres", "C=54.98;H=6.54;O=38.08;A=0.40;PCS=22960"),
        ("Manzano", "C=50.64;H=6.02;O=41.74;N=0.25;A=1.35;PCS=19960"),
        ("Abeto", "C=52.3;H=6.3;O=40.5;N=0.1;A=0.8;PCS=21050"),
        ("Cedro", "C=48.80;H=6.37;O=44.46;A=0.37;PCS=19540"),
        ("Alamo", "C=51.64;H=6.26;O=41.45;A=0.65;PCS=20750"),
        ("Haya", "C=51.64;H=6.26;O=41.45;A=0.65;PCS=20380"),
    ]),
    ("5.1.4 Cortezas", "base seca; PCS kJ/kg", [
        ("Corteza de pino", "M.volatil=72.9;C fijo=24.2;Cenizas=2.9;H=5.6;C=53.4;S=0.1;N=0.1;O=37.9;A=2.9;PCS=21004"),
        ("Corteza de roble", "M.volatil=76.0;C fijo=18.7;Cenizas=5.3;H=5.4;C=49.7;S=0.1;N=0.2;O=39.3;A=5.3;PCS=19469"),
        ("Corteza de abeto", "M.volatil=69.6;C fijo=26.6;Cenizas=3.8;H=5.7;C=51.8;S=0.1;N=0.2;O=38.4;A=3.8;PCS=20330"),
        ("Corteza de secoya", "M.volatil=72.6;C fijo=27.0;Cenizas=0.4;H=5.1;C=51.9;S=0.1;N=0.1;O=42.4;A=0.4;PCS=19442"),
    ]),
    ("5.1.5 Sol. artific.", "% peso; PCS kJ/kg", [
        ("Polvo de madera", "Humedad=16.5;M.volatil=78.6;Cenizas=5.2;C=51.2;H=6.3;PCS=9880"),
        ("Bagazo", "Humedad=50;Cenizas=1.25;C=23.5;H=3.25;O=22;N o S=0;PCS=1825"),
        ("Cascara de arroz", "Humedad=20;Cenizas=22;C=31.9;H=4.16;O=20.8;N o S=0.5;PCS=2800"),
        ("Fibra de palma", "Humedad=39;Cenizas=5;C=36.8;H=0.57;O=17.9;N o S=0.14;PCS=2500"),
        ("Coke", "Humedad=0.5;Cenizas=7.8;C=89.3;H=0.2;O+N=2.2"),
        ("Coke de petroleo", "Humedad=5;M.volatil=1.3;C fijo=83.7;Cenizas=10;C=82;H=0.5;N=0.7;S=0.8;A=10;O=6;PCS=28377"),
        ("Derivado de RSU", "Humedad=15-25;M.volatil=50-60;Cenizas=15-20;PCS=12700-13960"),
    ]),
    ("5.2.1 Liquidos Esp.", "% peso; PCS kJ/kg", [
        ("Metanol", "d rel=0.793;C util=18.8;C total=37.5;H=12.5;O=50.0 (libro 5.0);PCS=22690"),
        ("Nafta ligera", "d rel=0.700;C util=84.8;C total=84.8;H=15.1;Humedad=0.1;PCS=42025"),
        ("Nafta pesada", "d rel=0.776;C util=85.8;C total=85.8;H=14.1;S=0.05;Humedad=0.05;PCS=42025"),
        ("Keroseno", "d rel=0.790;C util=86.0;C total=86.0;H=13.8;S=0.1;Humedad=0.1;PCS=46500"),
        ("Gasoleo C", "d rel=0.860;C util=86.5;C total=86.5;H=13.1;S=0.3;Humedad=0.1;PCS=43115"),
        ("Fuel-oil N.1", "d rel=0.910;C util=85.5;C total=85.5;H=10.8;S=2.7;Humedad=1;PCS=42695"),
        ("Fuel-oil N.2", "d rel=0.965;C util=84.4;C total=84.4;H=10.5;S=3.5;A=0.2;Humedad=1.4;PCS=41860"),
    ]),
    ("5.2.2 Destil. ASTM", "% peso; PCS kJ/kg", [
        ("ASTM N.1", "d rel=0.825-0.806;S=0.01-0.5;H=13.3-14.1;C=85.9-86.7;N=0-0.1;PCS=45637-46079"),
        ("ASTM N.2", "d rel=0.887-0.825;S=0.05-1.0;H=11.8-13.9;C=86.1-88.2;N=0-0.1;PCS=44478-45823;Hum+cen %v=0-0.1"),
        ("ASTM N.3", "S=0.2-2.0;H=10.6-13.0;C=86.5-89.2;A=0-0.1;PCS=42413-45011"),
        ("ASTM N.4", "d rel=0.966-0.876;S=0.2-2.0;H=10.6-13.0;C=86.5-89.2;A=0-0.1;PCS=42410-45008;Hum+cen %v=0-1.0"),
        ("ASTM N.5", "d rel=0.972-0.922;S=0.5-3.0;H=10.5-12.0;C=86.5-89.2;A=0-0.1;PCS=41995-44130;Hum+cen %v=0.05-1.0"),
        ("ASTM N.6", "d rel=1.022-0.922;S=0.7-3.5;H=9.5-12.0;C=86.5-90.2;A=0.01-0.5;PCS=40394-44060;Hum+cen %v=0.05-2.0"),
    ]),
    ("5.3.1 Gases manuf.", "% vol; PCS kJ/m3N", [
        ("Gas de hulla", "CH4=30;Otros HC=4;H2=50;N2=4;CO2=2;CO=10;dens kg/m3N=0.55;d rel=0.43;PCS=22352;PCI=17925"),
        ("Gas de coqueria", "CH4=28;Otros HC=2.6;H2=54;N2=5.6;CO2=2;CO=7.4;O2=0.4;dens kg/m3N=0.51;d rel=0.40;PCS=20765;PCI=16088"),
        ("Gas de generador", "CH4=3;H2=14;N2=50.9;CO2=4.5;CO=27;O2=0.6;dens kg/m3N=1.10;d rel=0.85;PCS=6390;PCI=6025"),
        ("Gas de agua", "CH4=0.8;H2=49;N2=4.5;CO2=4.7;CO=41;dens kg/m3N=0.71;d rel=0.55;PCS=11751;PCI=10314"),
        ("Gas agua carburado", "CH4=15.5;Otros HC=7;H2=34;N2=6.5;CO2=4.3;CO=32;O2=0.7;dens kg/m3N=0.85;d rel=0.66;PCS=18987;PCI=17384"),
        ("Gas de horno alto", "CH4=0.5;H2=3;N2=58;CO2=10;CO=27.5;O2=1;dens kg/m3N=1.29;d rel=0.99;PCS=4056;PCI=3993"),
    ]),
    ("5.3.2 Gas natural", "% vol; PCS kJ/m3", [
        ("Gas natural Espana", "CH4=91.08;C2H6=6.65;C3H8=0.65;iC4H10=0.04;nC4H10=0.04;N2=1.54;PCS norm.=41791;PCI norm.=37393;PCS estand.=39620;PCI estand.=35447"),
    ]),
    ("5.3.3 GLP", "% vol; PCS kJ/m3N", [
        ("Propano comercial", "C2H6=0.63;C3H8=87.48;C4H10=5.59;iC4H10=6.30;dens kg/m3N=2.03;d rel=1.57;PCS=102400;PCI=98320"),
        ("Propano metalurg.", "C2H6=1.10;C3H8=96.25;C4H10=1.21;iC4H10=1.14;dens kg/m3N=1.96;d rel=1.52;PCS=99165;PCI=95058"),
        ("Butano comercial", "C2H6=0.46;C3H8=9.14;C4H10=59.60;iC4H10=30.80;dens kg/m3N=2.52;d rel=1.95;PCS=125491;PCI=121577"),
    ]),
    ("5.3.4 Sinteticos", "% vol; PCS kJ/m3N", [
        ("Cracking fueloleo", "Otros HC=18;H2=51.2;N2=2.4;CO2=4;CO=23.9;O2=0.5;dens kg/m3N=0.81;d rel=0.63;PCS=22085;PCI=19998"),
        ("Cracking gasoleo", "Otros HC=14;H2=54.4;N2=2.6;CO2=5;CO=23.5;O2=0.5;dens kg/m3N=0.76;d rel=0.58;PCS=19658;PCI=17509"),
        ("De gas natural", "CH4=30.3;Otros HC=1.4;H2=26.5;N2=29.1;CO2=3.6;CO=9.1;dens kg/m3N=0.82;d rel=0.63;PCS=17550;PCI=15329"),
        ("De propano", "CH4=2.1;Otros HC=10.8;H2=33;N2=33.1;CO2=5.1;CO=15.9;dens kg/m3N=0.97;d rel=0.75;PCS=14574;PCI=13476"),
        ("De butano", "CH4=1.5;Otros HC=9;H2=32.9;N2=35.1;CO2=6.9;CO=14.6;dens kg/m3N=0.97;d rel=0.75;PCS=12905;PCI=11900"),
    ]),
]


def tabla5():
    # Composicion y poder calorifico de un combustible
    tit, uni, lista = T5[elige_de([s[0] for s in T5])]
    nom, datos = lista[elige_de([c[0] for c in lista])]
    l = [nom, uni]
    for it in datos.split(";"):
        p = it.split("=")
        if len(p) == 2:
            l.append(p[0] + " = " + p[1])
        else:
            l.append(it)
    return trozos(l, LINEAS)


def tablas(ut, up):
    # Submenu de las tablas de datos del cuadernillo
    print("1 T2: M y p. critico")
    print("2 T3: cp, cv rectas")
    print("3 T4: hf, gf, s0")
    print("4 T5: combustibles")
    op = pide_op("Tabla: ", 4)
    if op == 1:
        return tabla2(up)
    if op == 2:
        return tabla3(ut)
    if op == 3:
        return tabla4()
    return tabla5()


# ---------- MEMORIA DE PUNTOS ----------
# Cada punto calculado se guarda con el numero siguiente (1, 2, 3...). El
# rendimiento isentropico guarda tambien el estado ideal, con una s (2s).
# Un punto es un diccionario con: g (la sustancia, fila de GASES), k (los
# datos, en K, kPa...), r (lo que devuelve el calculo), id (su numero) y
# val (sus valores en K, kPa, m3/kg, kJ/kg y kJ/kgK, para las entradas).
# La memoria dura mientras el programa esta abierto.
PUNTOS = {}
# Nombres cortos para la lista de puntos
CORTO = {"Nitrogeno (N2)": "N2", "Oxigeno (O2)": "O2",
         "Hidrogeno (H2)": "H2", "Metano (CH4)": "CH4",
         "Vapor ideal A-23": "Vap.id", "Agua y vapor A4-7": "Agua",
         "Aire humedo psicro": "A.hum", "R-717 NH3": "R-717"}
# Fases abreviadas, para que quepan detras del numero del punto
ABREV = {"vapor sobrecalentado": "vapor sobrecal.",
         "liquido comprimido": "liq. comprimido",
         "liquido saturado": "liq. saturado",
         "mezcla saturada": "mezcla sat."}


def num_id(i):
    # Numero de un punto ("2s" -> 2)
    if i[-1] == "s":
        return int(i[:-1])
    return int(i)


def orden_id(i):
    # Clave para ordenar la lista: 1, 2s, 2, 3s, 3...
    if i[-1] == "s":
        return 2 * num_id(i) - 1
    return 2 * num_id(i)


def ids_orden():
    return sorted(PUNTOS, key=orden_id)


def siguiente():
    # Numero del punto nuevo: uno mas que el mayor guardado
    n = 0
    for i in PUNTOS:
        if num_id(i) > n:
            n = num_id(i)
    return n + 1


def guarda(pt, pid=None):
    # Guarda el punto con el numero pid (por defecto, el siguiente)
    if pid is None:
        pid = str(siguiente())
    if pid[-1] != "s" and pid + "s" in PUNTOS:
        del PUNTOS[pid + "s"]       # estado ideal de un punto ya borrado
    pt["id"] = pid
    PUNTOS[pid] = pt


def titulo(pt, txt):
    # Primera linea de los resultados: "3: Aire" (abrevia si no cabe)
    t = pt["id"] + ": " + txt
    if len(t) > ANCHO:
        t = pt["id"] + ": " + ABREV.get(txt, txt)
    return t[:ANCHO]


def calcula(g, k):
    # Estado de la sustancia g con los datos k (T en K, P en kPa...).
    # Devuelve el punto (aun sin numero) o un texto de error
    if g[1] is None:
        k2 = {}
        for c in k:
            k2[c] = k[c]
        if "P" in k2:
            k2["P"] = k2["P"] / 1000.0      # el agua trabaja en MPa
        r = agua_resuelve(k2)
    elif g[1] == "REF":
        r = r_resuelve(REFS[g[0]], k)
    else:
        r = resuelve(g, k)
    if isinstance(r, str):
        return r
    pt = {"g": g, "k": k, "r": r, "id": "?"}
    pt["val"] = vals_de(pt)
    return pt


def resultado(r):
    # Si el calculo dio un aviso (texto), lo muestra y devuelve None
    if isinstance(r, str):
        avisa(r)
        return None
    return r


def vals_de(pt):
    # Valores del punto para usarlos en las entradas (T en K, P en kPa...)
    g = pt["g"]
    r = pt["r"]
    if g[1] is None or g[1] == "REF":
        P = r[1]
        if g[1] is None:
            P = P * 1000.0      # agua: MPa -> kPa
        pr = r[3]
        d = {"T": r[0], "P": P, "v": pr[0], "u": pr[1], "h": pr[2],
             "s": pr[3]}
        if r[2] is not None:
            d["x"] = r[2]
        return d
    if g[1] == "PSI":
        t, w = r
        pv, ps, phi, tr, tw, h, v, ws = psi_props(t, w, pt["p"])
        if "Tw" in pt.get("k", {}):
            tw = pt["k"]["Tw"]
        return {"T": t + 273.15, "phi": phi, "w": w * 1000.0,
                "Tw": tw + 273.15, "Tr": tr + 273.15, "h": h, "v": v,
                "P": pt["p"]}
    T, P = r
    cp, h, u, s0, R = estado(g, T)
    d = {"T": T, "u": u, "h": h, "s0": s0, "cp": cp, "cv": cp - R, "R": R,
         "k": cp / (cp - R)}
    if P is not None:
        d["P"] = P
        d["v"] = R * T / P
        d["s"] = s0 - R * log(P / P0)
    if g[0] == "Aire":
        Pr, vr = prvr(g, T)
        d["Pr"] = Pr
        d["vr"] = vr
    return d


def pags_de(pt, up):
    # Paginas de resultados de un punto, segun su sustancia
    t = pt["g"][1]
    if t is None:
        return pags_agua(pt, up)
    if t == "PSI":
        return pags_psi(pt)
    if t == "REF":
        return pags_ref(pt, up)
    return pags_gas(pt, up)


def linea_punto(pt, ut):
    # Linea de la lista de puntos: "2s Aire 552.53 K"
    T = pt["val"]["T"]
    if ut == 2:
        tt = "%.5g C" % (T - 273.15)
    else:
        tt = "%.5g K" % T
    nom = CORTO.get(pt["g"][0], pt["g"][0])
    return ("%s %s %s" % (pt["id"], nom, tt))[:ANCHO]


def memoria(ut, up):
    # Lista de puntos guardados (5 por pagina). Escribe un numero para ver
    # sus resultados otra vez; u = borrar el ultimo; b = borrar todos;
    # Enter = pagina siguiente (o volver al menu en la ultima); p = anterior
    j = 0
    pre = ""
    aviso = ""          # se ve una vez en lugar de la linea de ayuda
    while True:
        ids = ids_orden()
        if len(ids) == 0:
            avisa("No hay puntos guardados")
            input("Enter para seguir")
            return
        lin = []
        for i in ids:
            lin.append(linea_punto(PUNTOS[i], ut))
        pags = trozos(lin, LINEAS - 1)      # + la linea de ayuda
        if j >= len(pags):
            j = len(pags) - 1
        for l in pags[j]:
            print(l)
        if aviso == "":
            print("u=borra ult. b=todos")
        else:
            print(aviso)
            aviso = ""
        if j == len(pags) - 1:
            txt = input(pre + "Ver No.(Ent=fin): ")
        else:
            txt = input(pre + "Ver No.(Ent=mas): ")
        pre = ""
        if txt == "":
            if j == len(pags) - 1:
                return
            j = j + 1
        elif txt in ("p", "P"):
            if j > 0:
                j = j - 1
        elif txt in ("u", "U"):
            n = str(siguiente() - 1)
            for i in (n, n + "s"):
                if i in PUNTOS:
                    del PUNTOS[i]
            aviso = "Borrado el punto " + n
        elif txt in ("b", "B"):
            if input("Borrar todos? 1=si: ") == "1":
                PUNTOS.clear()
        else:
            try:
                pid = norm_id(txt)
            except ValueError:
                pid = ""
            if pid in PUNTOS:
                paginas(pags_de(PUNTOS[pid], up))
            else:
                pre = "?"


def pide_punto():
    # Punto de entrada del rendimiento isentropico (Enter = el ultimo)
    ids = ids_orden()
    if len(ids) == 0:
        avisa("No hay puntos: calcula antes el de entrada")
        return None
    ult = str(siguiente() - 1)
    if ult not in PUNTOS:
        ult = ids[-1]
    while True:
        txt = input("Entrada (Ent=%s): " % ult)
        if txt == "":
            return PUNTOS[ult]
        try:
            pid = norm_id(txt)
        except ValueError:
            pid = ""
        if pid in PUNTOS:
            return PUNTOS[pid]
        print("No hay punto " + txt)


def pide_eta():
    # Rendimiento isentropico entre 0 y 1. De 10 a 100 se toma como % (85 =
    # 0.85); entre 1 y 10 se pide otra vez (1.5 seguro que es un error)
    while True:
        e = pide("eta_s (ej 0.85): ")
        if 10 <= e <= 100:
            e = e / 100.0
        if 0 < e <= 1:
            return e
        print("eta entre 0 y 1")


def isentropico(ut, up):
    # Rendimiento isentropico desde un punto guardado (1) hasta P2:
    #  2s: P2 y s2s = s1 (el proceso ideal, sin rozamiento)
    #  compresor o bomba: h2 = h1 + (h2s - h1) / eta  (el real necesita
    #                     MAS trabajo que el ideal)
    #  turbina:           h2 = h1 - eta (h1 - h2s)    (el real da MENOS)
    #  2 real: P2 y h2
    # Guarda 2s y 2 y devuelve las paginas (None si hay un aviso)
    print("1 Compresor o bomba")
    print("2 Turbina")
    tipo = pide_op("Tipo: ", 2)
    p1 = pide_punto()
    if p1 is None:
        return None
    g = p1["g"]
    a = p1["id"]
    if g[1] == "PSI":
        avisa("No vale para aire humedo")
        return None
    h1 = p1["val"]["h"]
    s1 = p1["val"].get("s")
    if s1 is None:
        avisa("El punto %s no tiene s: calculalo con 2 datos" % a)
        return None
    n = str(siguiente())
    P2 = pide_valor("P", ut, up, "P%s [%s]: " % (n, UP[up][0]))
    eta = pide_eta()
    print("Calculando...")
    q2s = calcula(g, {"P": P2, "s": s1})
    if isinstance(q2s, str):
        avisa("Estado %ss: %s" % (n, q2s))
        return None
    h2s = q2s["val"]["h"]
    if tipo == 1:
        h2 = h1 + (h2s - h1) / eta
    else:
        h2 = h1 - eta * (h1 - h2s)
    q2 = calcula(g, {"P": P2, "h": h2})
    if isinstance(q2, str):
        avisa("Estado %s: %s" % (n, q2))
        return None
    guarda(q2, n)
    guarda(q2s, n + "s")
    if tipo == 1:
        l0 = "Comp/bomba eta=%.4g" % eta
        f = "h%s=h%s+(h%ss-h%s)/eta" % (n, a, n, a)
        f0 = "h2=h1+(h2s-h1)/eta"
        lw = "w = h%s-h%s (entra)" % (n, a)
        lws = "ws = h%ss-h%s" % (n, a)
        w = h2 - h1
        ws = h2s - h1
    else:
        l0 = "Turbina eta=%.4g" % eta
        f = "h%s=h%s-eta(h%s-h%ss)" % (n, a, a, n)
        f0 = "h2=h1-eta(h1-h2s)"
        lw = "w = h%s-h%s (sale)" % (a, n)
        lws = "ws = h%s-h%ss" % (a, n)
        w = h1 - h2
        ws = h1 - h2s
    if len(f) > ANCHO:
        f = f0
    T2s = q2s["val"]["T"]
    res = [[l0,
            "h%s = %.6g kJ/kg" % (a, h1),
            "h%ss = %.6g kJ/kg" % (n, h2s),
            "h%s = %.6g kJ/kg" % (n, h2),
            f],
           [lw, "  = %.6g kJ/kg" % w, lws, "  = %.6g kJ/kg" % ws,
            "T%ss=%.5gK=%.5gC" % (n, T2s, T2s - 273.15)]]
    P1 = p1["val"].get("P")
    if P1 is not None and tipo == 1 and P2 < P1:
        res.append(lineas_de("OJO: P2 < P1 en un compresor"))
    if P1 is not None and tipo == 2 and P2 > P1:
        res.append(lineas_de("OJO: P2 > P1 en una turbina"))
    return res + pags_de(q2, up)


def salir():
    # Al salir se pierden los puntos: pide confirmacion si hay alguno
    if len(PUNTOS) == 0:
        return True
    print("Se pierden los puntos")
    return input("Salir? 1=si: ") == "1"


def main():
    ut, up = unidades()
    g = elige()
    while True:
        # Recuerda la sustancia antes de pedir sus propiedades
        print("> " + g[0])
        pags = None
        if g[1] == "TAB":
            pags = tablas(ut, up)
        else:
            if g[1] is None:
                pt = agua(g, ut, up)
            elif g[1] == "PSI":
                pt = psicro(g)
            elif g[1] == "REF":
                pt = refri(g, ut, up)
            else:
                pt = gas(g, ut, up)
            if pt is not None:
                guarda(pt)
                pags = pags_de(pt, up)
        if pags is None:
            # Hubo un aviso: se deja leer y no hay resultados que ver
            input("Enter para seguir")
            pags = []
        ver = True
        while True:
            if ver:
                paginas(pags)
            ver = True
            print("1 Otro punto")
            print("2 Otra sustancia")
            print("3 Rend. isentropico")
            print("4 Memoria de puntos")
            print("5 Ver otra vez")
            print("6 Unidades 7 Salir")
            op = input("Opcion: ")
            if op == "1":
                break
            if op == "2":
                g = elige()
                break
            if op == "3":
                r = isentropico(ut, up)
                if r is None:
                    input("Enter para seguir")
                    ver = False
                else:
                    pags = r
            elif op == "4":
                memoria(ut, up)
                ver = False
            elif op == "6":
                ut, up = unidades()
                ver = False
            elif op == "7":
                if salir():
                    return
                ver = False
            elif op != "5":
                ver = False


main()
