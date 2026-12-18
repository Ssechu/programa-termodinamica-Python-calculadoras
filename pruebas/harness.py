# Banco de pruebas: carga un programa de la calculadora sin ejecutar main()
# y sustituye input() y print() por versiones que leen de una lista y
# guardan lo que se imprime. Se usa en el ordenador con Python 3, no en la
# calculadora. Ejemplo (desde cualquier carpeta):
#   python3 pruebas/test_regresion.py
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
PROGRAMA = os.path.join(AQUI, "..", "TERMO.py")     # version actual
ANTERIOR = os.path.join(AQUI, "termosiete.py")      # version anterior


class SinEntradas(Exception):
    pass


def carga(ruta):
    src = open(ruta).read()
    lineas = src.rstrip("\n").split("\n")
    assert lineas[-1] == "main()"
    src = "\n".join(lineas[:-1]) + "\n"
    ns = {"__name__": "termo"}
    ns["_cola"] = []
    ns["_salida"] = []      # lineas impresas y preguntas, en orden
    ns["_preguntas"] = []

    def fake_input(texto=""):
        ns["_preguntas"].append(texto)
        if not ns["_cola"]:
            raise SinEntradas("Sin entradas en: %r" % texto)
        r = ns["_cola"].pop(0)
        ns["_salida"].append(("in", texto, r))
        return r

    def fake_print(*a):
        ns["_salida"].append(("out", " ".join(str(x) for x in a)))

    ns["input"] = fake_input
    ns["print"] = fake_print
    exec(compile(src, ruta, "exec"), ns)
    return ns


def corre(ns, fn, args, entradas):
    # Ejecuta fn(*args) con esas entradas. Devuelve (resultado, salida)
    ns["_cola"][:] = list(entradas)
    ns["_salida"][:] = []
    r = fn(*args)
    sobran = list(ns["_cola"])
    return r, list(ns["_salida"]), sobran


def impresas(salida):
    return [s[1] for s in salida if s[0] == "out"]
