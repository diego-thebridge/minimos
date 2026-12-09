# Capítulo 3 · Rómpelo: un fork que no distingue

Tras un `fork` hay dos procesos idénticos ejecutando el mismo código. La
única diferencia entre ellos es lo que `fork` les devuelve en `r0`: el pid
del hijo al padre, y 0 al hijo. Vamos a quitar esa diferencia.

## Qué tienes que hacer

1. Abre [`roto.py`](roto.py). Tiene una copia de `sys_fork`. Borra la línea
   que pone a 0 el `r0` del hijo.

2. Antes de ejecutar nada, piensa qué hará el programa
   [`lanzador`](../../minimos/programs/greeter.py) con tu fork roto. Ojo:
   al hijo le llega en `r0` lo que tenía el padre en el momento de la
   llamada, el número de la llamada (3). ¿Por qué rama del `JZ` irá? ¿Qué
   le pasará a su `wait`?

3. Escribe en [`respuestas.py`](respuestas.py) qué números se imprimen con
   `print_number`, en orden, y compruébalo:

   ```
   python -m exercises.cap03_rompelo_fork.observar
   ```

## Cómo saber si está bien

```
pytest exercises/cap03_rompelo_fork
```
