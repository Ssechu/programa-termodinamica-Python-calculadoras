# Sesion completa por el menu principal (como en la calculadora). Las
# paginas de resultados avanzan solas con Enter. Muestra la pantalla y
# comprueba el ancho de las lineas (21 caracteres).
# Se pueden pasar otras entradas como argumentos, por ejemplo:
#   python3 pruebas/test_sesion.py 1 1 1 "1 2" 300 100 7
import sys
from harness import carga, PROGRAMA

ns = carga(PROGRAMA)
cola = list(sys.argv[1:]) if len(sys.argv) > 1 else [
    "2", "1",                       # T en C, P en kPa
    "1",                            # Aire
    "1 2", "12", "100",             # punto 1: T = 12 C, P = 100 kPa
    "3", "1", "", "P1*8", "80",     # compresor, entrada 1, P2 = 8 P1, 80 %
    "4", "2s", "",                  # memoria: ver 2s y volver al menu
    "1", "1 2", "T2s+10", "P2",     # punto 3 con datos de los puntos 2 y 2s
    "2", "8",                       # otra sustancia: agua
    "2 3", "1000", "1",             # punto 4: vapor saturado a 1 MPa
    "4", "u", "",                   # memoria: borrar el ultimo (el 4)
    "1", "2 7", "100", "s3",        # agua con P = 100 kPa y s = s3 (mal a proposito)
    "1", "2 3", "1000", "x9",       # punto que no existe: pide otra vez
    "1",
    "7", "2",                       # salir? no
    "7", "1",                       # salir? si
]
pantalla = []
largas = []


def fake_input(texto=""):
    if texto == "[Ent]sig [p]ant ":
        r = ""
    else:
        r = cola.pop(0)
    pantalla.append(texto + r)
    if len(texto + r) > 21:
        largas.append(texto + r)
    return r


def fake_print(*a):
    l = " ".join(str(x) for x in a)
    pantalla.append(l)
    if len(l) > 21:
        largas.append(l)


ns["input"] = fake_input
ns["print"] = fake_print
ns["main"]()
for l in pantalla:
    print("|" + l)
print("=" * 30)
print("Sin usar:", cola)
print("Lineas de mas de 21:", largas)
print("Puntos al salir:", ns["ids_orden"]())
