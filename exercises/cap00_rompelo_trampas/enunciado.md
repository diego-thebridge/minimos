# Capítulo 0 · Rómpelo: provoca las trampas

La CPU solo le devuelve el control al kernel cuando salta una trampa. En este
ejercicio vas a escribir programas que hagan saltar, a propósito, las trampas
que no son el reloj.

## Qué tienes que hacer

Abre [`programas.py`](programas.py) y escribe tres programas:

1. `SYSTEM_CALL_SOURCE`: un programa que haga una **llamada al sistema**.
2. `GARBAGE_SOURCE`: un programa que haga que la CPU intente ejecutar algo
   que **no es una instrucción**. Pista: `.word` mete datos en medio del
   programa, y la CPU no distingue datos de código; solo sigue al pc.
3. `PAGE_FAULT_SOURCE`: un programa que provoque un **fallo de página**. El
   test lo ejecuta con la MMU encendida y una tabla de páginas en la que solo
   existe la página 0, es decir, las direcciones de 0 a 255.

Para cada uno, el test comprueba que salta exactamente la trampa pedida y
que salta en la instrucción que toca (no por casualidad en otra).

Cuando los tengas, responde en el mismo fichero: `PC_DE_LA_TRAMPA_DE_BASURA`
es el valor del pc cuando salta la trampa en tu `GARBAGE_SOURCE`. Calcúlalo a
mano, contando bytes, antes de ejecutar nada.

## Cómo saber si está bien

```
pytest exercises/cap00_rompelo_trampas
```
