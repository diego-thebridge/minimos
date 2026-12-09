# Capítulo 4 · Rómpelo: un fork que comparte en vez de copiar

Copiar toda la memoria en cada `fork` es caro. ¿Y si el hijo usara
directamente los marcos del padre? Su tabla de páginas apuntaría a la misma
RAM y no habría que copiar nada. Vamos a probarlo.

## Qué tienes que hacer

1. Abre [`roto.py`](roto.py). Tiene una copia de `copy_memory`, la función
   que usa `fork` para dar memoria al hijo. Cámbiala para que, en vez de
   reservar un marco nuevo y copiar, el hijo apunte al **mismo marco** que
   el padre (`parent_entry.frame`). Apunta también ese marco en `frames`.

2. Lee el programa de [`escenario.py`](escenario.py). Antes de ejecutar
   nada, piensa:
   - ¿Qué número imprime el padre?
   - Cuando un proceso termina, el kernel devuelve al repartidor todos los
     marcos de su lista `frames` (mira `free_memory` en
     [`minimos/kernel/kernel.py`](../../minimos/kernel/kernel.py)). El padre
     tiene una página de código y una de datos. ¿Cuántos marcos acaban
     **dos veces** en la lista de libres cuando terminan los dos?

3. Escribe tus predicciones en [`respuestas.py`](respuestas.py) y compruébalas:

   ```
   python -m exercises.cap04_rompelo_compartir.observar
   ```

4. Piensa qué pasaría después: el repartidor podría entregar el mismo marco
   a dos procesos distintos que no tienen nada que ver.

## Cómo saber si está bien

```
pytest exercises/cap04_rompelo_compartir
```

Los sistemas reales sí comparten marcos tras un `fork`, pero con dos
cuidados: los marcan de solo lectura para copiarlos en cuanto alguien
escribe (*copy-on-write*) y cuentan cuántos procesos usan cada marco para
no liberarlo antes de tiempo.
