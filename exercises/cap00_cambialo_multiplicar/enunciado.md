# Capítulo 0 · Cámbialo: multiplicar sumando

Nuestra CPU sabe sumar y restar, pero no multiplicar. Tampoco hace falta:
multiplicar `a × b` es sumar `a` consigo mismo `b` veces.

## Qué tienes que hacer

Abre [`programa.py`](programa.py) y completa la función
`make_multiply_source(a, b)`. Tiene que devolver el texto de un programa que:

1. calcule `a × b` usando un bucle de sumas,
2. guarde el resultado en la dirección `RESULT_ADDRESS` (128),
3. y termine con `HALT` (que en modo usuario provoca una trampa; el test la
   usa para saber que el programa ha acabado).

Puedes partir del programa que suma `1 + 2 + ... + n`, en
[`minimos/programs/sum_numbers.py`](../../minimos/programs/sum_numbers.py).

Cuidado con el caso `b = 0`: el resultado es 0 y el bucle no debe dar ninguna
vuelta.

## Cómo saber si está bien

```
pytest exercises/cap00_cambialo_multiplicar
```
