# Termodinámica en calculadoras programables como la fx-CG50

`TERMO.py` es un programa principalmente pensado para la aplicación Python de la Casio fx-CG50, pero que al ser escrito enteramente en Python se puede utilizar tanto en otras calculadoras cientificas como en el mismo portatil. La idea surgió de la perdida excesiva de tiempo a la hora de tomar los puntos termodinámicos en los examenes universitarios.

Eliges la sustancia, das los datos que conoces (normalmente dos) y calcula el resto de propiedades del estado.

Las propiedades no se leen de tablas guardadas: se calculan con las ecuaciones de las que salen las tablas. Es como llevar las tablas del cuadernillo dentro de la calculadora, pero en lugar de buscar la fila e interpolar, la calculadora resuelve la ecuación. Por eso sirve igual para un valor que cae entre dos filas.

## Índice

- [Qué calcula](#qué-calcula)
- [Instalación en la calculadora](#instalación-en-la-calculadora)
- [Cómo se usa](#cómo-se-usa)
- [Memoria de puntos](#memoria-de-puntos)
- [Rendimiento isentrópico](#rendimiento-isentrópico)
- [Operaciones en los datos](#operaciones-en-los-datos)
- [Ejemplo: compresor de R-134a](#ejemplo-compresor-de-r-134a)
- [Precisión y límites](#precisión-y-límites)
- [Pruebas en el ordenador](#pruebas-en-el-ordenador)
- [Fuentes](#fuentes)
- [Si modificas el programa](#si-modificas-el-programa)

## Qué calcula

| Sustancia | Cómo lo calcula | Datos que le puedes dar |
|---|---|---|
| Aire, N₂, O₂, CO, H₂, CH₄ y vapor de agua como gas ideal | Gas ideal con $c_p(T)$ de los polinomios NASA (GRI-Mech 3.0). El vapor, a partir de 500 K, con el ajuste Shomate de NIST-JANAF | Dos de T, P, v, u, h, s, s⁰ (el aire, además, Pr y vr). Con una sola de T, u, h, s⁰, Pr o vr da lo que depende solo de T |
| Agua y vapor | IAPWS-IF97 | Dos de T, P, x, v, u, h, s: líquido comprimido, mezcla y vapor sobrecalentado |
| Aire húmedo | Psicrometría (ASHRAE) | Presión barométrica (Enter = 101,325 kPa) y dos de T seca, φ, w, T húmeda, T de rocío, h |
| Refrigerantes: R-134a, R-22, R-717 (NH₃), R-12, R-502 y R-13 | Ecuaciones de estado de Helmholtz | Dos de T, P, x, v, u, h, s; uno de los dos tiene que ser T, P o x |
| Datos de las tablas 2 a 5 del cuadernillo | Valores del cuadernillo | Consultas: M y punto crítico; $c_p$ y $c_v$ medios con las rectas de la tabla 3; $h_f$, $g_f$ y $s^0$ a 298 K; combustibles |

Unidades: T en K o °C, y P en kPa, MPa, bar o atm. Se eligen al empezar y se pueden cambiar en cualquier momento (opción 6 del menú).

## Instalación en la calculadora

Hace falta la aplicación **Python** en el MENU de la calculadora. Si no aparece, actualiza el sistema operativo de la calculadora desde la web de Casio.

1. Descarga `TERMO.py` de este repositorio: ábrelo y pulsa el botón de descarga («Download raw file»).
2. Conecta la calculadora al ordenador con el cable USB. En la calculadora aparece «Select Connection Mode»: pulsa **F1** (USB Flash). El ordenador la ve como un pendrive.
3. Copia `TERMO.py` en esa unidad, en la carpeta principal. Si ya tenías una versión anterior, sustitúyela.
4. Expulsa la unidad desde el ordenador antes de quitar el cable. Si no, el fichero puede quedar a medias.
5. En la calculadora: **MENU → Python**, selecciona `TERMO.py` en la lista y pulsa **F1 (RUN)**.

## Cómo se usa

### 1. Unidades

```
T en: 1=K 2=C
T: 2
P en: 1=kPa 2=MPa
3=bar 4=atm
P: 1
```

### 2. Sustancia

La lista tiene más opciones de las que caben en la pantalla. **EXE (Enter) enseña las siguientes**; la `m` también sirve. Puedes escribir el número aunque no se vea en la página en la que estás (por ejemplo, `10` en la primera).

```
1 Aire
2 Nitrogeno (N2)
3 Oxigeno (O2)
4 CO
5 Hidrogeno (H2)
6 Metano (CH4)
No. (Ent=mas):
7 Vapor ideal A-23
8 Agua y vapor A4-7
9 Aire humedo psicro
10 Refrigerantes
11 Datos tablas 2 a 5
No. (Ent=mas):
```

Los refrigerantes están todos juntos en la opción **10**, que abre otra lista. Con `0` vuelves a la lista de sustancias.

```
1 R-134a    2 R-22
3 R-717 NH3 4 R-12
5 R-502     6 R-13
0 Volver
Refrigerante:
```

### 3. Datos

El programa enseña las variables numeradas. Escribe los números de las que conoces separados por un espacio (`1 2` = T y P) y después sus valores. Si escribes `?`, sale la ayuda.

### 4. Resultados

Salen en páginas de 6 líneas: con la pregunta de abajo son las 7 que caben en la pantalla, y la consola de la calculadora no deja subir. **EXE** pasa a la página siguiente y `p` vuelve a la anterior. Un dato nunca se separa de su segunda línea (por ejemplo, `T = 254.39 K` y `  = -18.7596 C` salen siempre juntas). Los datos que has dado llevan un `*`.

### 5. Menú después de cada punto

```
1 Otro punto
2 Otra sustancia
3 Rend. isentropico
4 Memoria de puntos
5 Ver otra vez
6 Unidades 7 Salir
```

| Opción | Qué hace |
|---|---|
| 1 | Otro punto de la misma sustancia |
| 2 | Cambia de sustancia (los puntos guardados se mantienen) |
| 3 | [Rendimiento isentrópico](#rendimiento-isentrópico) de un compresor, bomba o turbina |
| 4 | [Memoria de puntos](#memoria-de-puntos): lista de puntos; escribe su número para verlo, `u` borra el último y `b` todos |
| 5 | Vuelve a enseñar los resultados |
| 6 | Cambia las unidades |
| 7 | Salir. Si hay puntos guardados pide confirmación, porque se pierden |

## Memoria de puntos

Cada punto que calculas se guarda con un número: 1, 2, 3… Cuando el programa te pide un dato, puedes escribir la propiedad seguida del número del punto en lugar de copiar el valor a mano, que es donde más errores se cometen:

| Escribes | Significa |
|---|---|
| `s1`, `h2`, `T3`, `P1`, `x2`, `v1`, `u1` | Esa propiedad de ese punto |
| `Pr1`, `vr1`, `cp1`, `cv1`, `k1`, `R1` | También valen (si el punto las tiene) |
| `w1`, `phi1`, `Tw1`, `Tr1` | Las del aire húmedo |
| `h2s` | El punto isentrópico que crea la opción 3 |
| `s01` | $s^0$ del punto 1 (`s0` y el número) |

T y P salen en las unidades de la pregunta: si te pide T en °C, `T1` vale la temperatura del punto 1 en °C.

## Rendimiento isentrópico

La opción 3 calcula la salida real de un compresor, bomba o turbina a partir de:

1. El tipo: `1` compresor o bomba, `2` turbina.
2. El punto de entrada (EXE = el último que has calculado).
3. La presión de salida $P_2$.
4. El rendimiento $\eta_s$: vale `0.85` o `85` (de 10 a 100 lo toma como porcentaje).

Primero busca el estado isentrópico $2s$, el que tiene $P_2$ y $s_{2s} = s_1$. Con él calcula el real:

Compresor o bomba:

$$h_2 = h_1 + \frac{h_{2s} - h_1}{\eta_s} \qquad w = h_2 - h_1 \;\text{(entra)}$$

Turbina:

$$h_2 = h_1 - \eta_s\,(h_1 - h_{2s}) \qquad w = h_1 - h_2 \;\text{(sale)}$$

Guarda los dos puntos con el siguiente número libre (por ejemplo `2s` y `2`), así que puedes seguir el ciclo con `h2s`, `T2`, `P2`…

## Operaciones en los datos

Cualquier dato numérico admite operaciones:

| Escribes | Resultado |
|---|---|
| `25+273.15` | 298,15 |
| `1.5*101.325` | 151,9875 |
| `(h1+h2)/2` | Media de las entalpías de los puntos 1 y 2 |
| `T1*(P2/P1)**0.2857` | Temperatura isentrópica de un gas ideal con k = 1,4 |
| `2^3` | 8 (`^` es lo mismo que `**`) |
| `ln(…)`, `exp(…)`, `sqrt(…)` | Logaritmo neperiano, exponencial y raíz cuadrada |

Ojo: `log(…)` también es el logaritmo **neperiano**, igual que `ln`, no el decimal de la tecla log de la Casio.

## Ejemplo: compresor de R-134a

Entra vapor saturado a 0,14 MPa y sale a 0,8 MPa con $\eta_s = 0{,}85$ (el ciclo del ejemplo 11-1 del Çengel, pero con rendimiento). Esto es lo que se ve en la pantalla; `(...)` marca las páginas que se han quitado:

```
T en: 1=K 2=C
T: 2
P en: 1=kPa 2=MPa
3=bar 4=atm
P: 2
1 Aire
2 Nitrogeno (N2)
3 Oxigeno (O2)
4 CO
5 Hidrogeno (H2)
6 Metano (CH4)
No. (Ent=mas): 10
1 R-134a    2 R-22
3 R-717 NH3 4 R-12
5 R-502     6 R-13
0 Volver
Refrigerante: 1
> R-134a
1 T  2 P  3 x
4 v  5 u  6 h
7 s
Cuales (ej 1 2, ?): 2 3
P [MPa]: 0.14
x (0 a 1): 1
Calculando...
1: vapor saturado
T = 254.39 K
  = -18.7596 C
P = 0.14 MPa*
x = 1*
v = 0.14015 m3/kg
[Ent]sig [p]ant
u = 367.699 kJ/kg
h = 387.32 kJ/kg
s = 1.74023 kJ/kgK
(...)
Opcion: 3
1 Compresor o bomba
2 Turbina
Tipo: 1
Entrada (Ent=1):
P2 [MPa]: 0.8
eta_s (ej 0.85): 0.85
Calculando...
Comp/bomba eta=0.85
h1 = 387.32 kJ/kg
h2s = 423.532 kJ/kg
h2 = 429.922 kJ/kg
h2=h1+(h2s-h1)/eta
[Ent]sig [p]ant
w = h2-h1 (entra)
  = 42.6024 kJ/kg
ws = h2s-h1
  = 36.212 kJ/kg
T2s=312.13K=38.977C
[Ent]sig [p]ant
2: vapor sobrecal.
T = 318.326 K
  = 45.1764 C
P = 0.8 MPa*
```

El trabajo isentrópico sale 36,21 kJ/kg, como en el libro (unos 36,2 kJ/kg). En cambio, $h_1$ no coincide con la del libro (387,32 frente a unos 239 kJ/kg) porque el programa usa la referencia del cuadernillo y el Çengel otra. Las diferencias de entalpía, que son las que entran en los balances, sí coinciden.

## Precisión y límites

### Refrigerantes

Cada refrigerante usa la misma referencia de h y s que su tabla del cuadernillo. Para comprobarlo, esto es lo que da el programa en líquido saturado a 0 °C:

| Refrigerante | T válida | P máxima | h' a 0 °C (kJ/kg) | s' a 0 °C (kJ/kg·K) |
|---|---|---|---|---|
| R-134a | −103,3 a 181,9 °C | 70 MPa | 200 | 1 |
| R-22 | −157,4 a 276,9 °C | 60 MPa | 834,26 | 0,5116 |
| R-717 (NH₃) | −77,7 a 451,9 °C | 1000 MPa | 325,71 | 1,3837 |
| R-12 | −157,1 a 251,9 °C | 200 MPa | 100 | 1 |
| R-502 | −90 a 176,9 °C | 20 MPa | 500 | 1 |
| R-13 | −123,15 a 176,9 °C | 50 MPa | 117,52 | 0,5542 |

Las diferencias $\Delta h$ y $\Delta s$, que son las que se usan en un ciclo, no dependen del origen elegido.

**R-502.** Es una mezcla azeotrópica de R-22 y R-115 (48,8/51,2 % en masa). El programa la trata como un fluido puro: casi no tiene deslizamiento de temperatura. Su ecuación combina las de R-22 y R-115 y está ajustada a la Tabla 11 del cuadernillo. Diferencias con esa tabla:

| Rango | P | v' | v'' | h | s |
|---|---|---|---|---|---|
| −70 a 60 °C | 0,33 % | 0,19 % | 0,57 % | 0,9 kJ/kg | 0,004 kJ/kg·K |
| −90 a 80 °C | 0,33 % | 0,54 % | 1,7 % | 1,0 kJ/kg | 0,004 kJ/kg·K |

Su punto crítico sale a 82,3 °C y 40,80 bar; la tabla da 82,16 °C y 40,76 bar.

El cuadernillo trae otra hoja de R-502 al final, con otro origen de h y s. Si comparas con esa hoja, h y s no coincidirán porque el origen es otro; lo que tiene que coincidir son las diferencias $\Delta h$ y $\Delta s$, dentro de la precisión de cada tabla.

**R-13.** Es la ecuación de Platzer et al. (1990), con el origen de la hoja del cuadernillo: h = s = 0 en líquido saturado a −123,15 °C. Diferencias con la hoja, de −70 a 1 °C: P 0,7 %, v' 0,1 %, v'' 1,4 %, h 0,9 kJ/kg y s 0,004 kJ/kg·K.

La hoja da P en kg/cm² (1 kg/cm² = 98,0665 kPa). Para meter una presión de la hoja, elige kPa y escribe, por ejemplo, `20*98.0665`.

### Otras sustancias

- **Agua:** IAPWS-IF97, salvo en la zona cercana al punto crítico.
- **Aire:** por debajo de 300 K avisa de que está extrapolando.
- **Vapor de agua como gas ideal:** no vale cerca de la saturación; para eso usa «Agua y vapor».

## Pruebas en el ordenador

La carpeta `pruebas/` ejecuta el programa en un ordenador con Python 3. Sustituye el teclado y la pantalla de la calculadora por listas, así que se puede comprobar casi todo sin pasar el fichero a la calculadora. Las cuatro primeras pruebas terminan con `FALLOS: 0` si todo está bien; `test_sesion.py` enseña la pantalla para revisarla a ojo.

| Prueba | Qué comprueba |
|---|---|
| `test_regresion.py` | Que los resultados son los mismos que los de la versión anterior (`termosiete.py`) |
| `test_operaciones.py` | Las operaciones y la memoria de puntos en las entradas |
| `test_isentropico.py` | El rendimiento isentrópico frente a ejemplos resueltos del Çengel |
| `test_refrigerantes.py` | R-13 y R-502 frente al cuadernillo y a CoolProp, y una sesión completa por los menús |
| `test_sesion.py` | Una sesión completa: enseña la pantalla, las líneas de más de 21 caracteres (las de «Cuales (…): 1 2» pasan solo por lo que se escribe; la pregunta sola cabe) y las pantallas que no caben en 7 líneas |

Para lanzar una prueba, desde la carpeta del repositorio:

```bash
python3 pruebas/test_regresion.py
```

El script `herramientas/genera_r13_r502.py` vuelve a generar los coeficientes del R-13 y del R-502. Necesita `pip install CoolProp numpy scipy`. Con la opción `--ajusta`, repite el ajuste del R-502 a la Tabla 11.

## Fuentes

- **Agua:** IAPWS-IF97 (Industrial Formulation 1997).
- **Gases ideales:** polinomios NASA de 7 coeficientes de GRI-Mech 3.0 (ficheros de Cantera). El vapor de agua, a partir de 500 K, con el ajuste Shomate de NIST-JANAF.
- **Aire húmedo:** ASHRAE Handbook, Fundamentals, capítulo 1.
- **Refrigerantes** (coeficientes de CoolProp):
  - R-134a: Tillner-Roth y Baehr (1994).
  - R-22: Kamei et al. (1995).
  - R-717: Gao et al. (2023).
  - R-12: Marx et al. (1992).
  - R-13: Platzer et al. (1990).
  - R-502: mezcla de R-22 (Kamei) y R-115 (Lemmon y Span, 2016), ajustada a la Tabla 11 del cuadernillo.

## Si modificas el programa

La calculadora impone unas reglas que el código tiene que respetar:

- Solo caracteres ASCII: nada de tildes ni «ñ», ni siquiera en los comentarios.
- Como mucho 21 caracteres por línea. La pantalla deja leer 7 líneas: páginas de 6 líneas más la pregunta.
- Nada de f-strings ni de `eval` (MicroPython de la calculadora).

Antes de pasar una versión nueva a la calculadora, lanza las pruebas y comprueba que los resultados que ya estaban validados no cambian.
