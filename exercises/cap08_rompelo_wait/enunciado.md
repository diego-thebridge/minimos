# Capítulo 8 · Rómpelo: una shell que no espera

Después de lanzar una orden, la shell hace `wait()` y no vuelve a escribir
el indicador hasta que la orden termina. ¿Y si no esperara?

## Qué tienes que hacer

1. Abre [`roto.py`](roto.py). Tiene una copia del trozo de la shell que
   lanza las órdenes. Borra las dos líneas del `wait()`.

2. El escenario ([`escenario.py`](escenario.py)) teclea diez órdenes
   seguidas: `echo eco 1`, `echo eco 2`... hasta `echo eco 10`.

3. Antes de ejecutar nada, piensa dos cosas:
   - ¿En qué orden saldrán el indicador `$ ` y los ecos?
   - Cuando un hijo termina, se queda como **zombi** hasta que su padre
     hace `wait()` (capítulo 3). La tabla de procesos tiene 8 casillas
     (`MAX_PROCESSES` en
     [`minimos/kernel/process.py`](../../minimos/kernel/process.py)), y la
     shell ocupa una. ¿Qué pasa cuando se llenan? ¿Qué devuelve `fork`?
     ¿Qué hace entonces la shell con ese resultado?

4. Escribe en [`respuestas.py`](respuestas.py) cuántos de los diez ecos
   llegan a salir, y compruébalo:

   ```
   python -m exercises.cap08_rompelo_wait.observar
   ```

## Cómo saber si está bien

```
pytest exercises/cap08_rompelo_wait
```

Las shells de verdad sí saben lanzar órdenes sin esperarlas: es lo que hace
`orden &`. Pero entonces tienen que acordarse de recoger a esos hijos más
tarde, o la tabla de procesos se llena de zombis.
