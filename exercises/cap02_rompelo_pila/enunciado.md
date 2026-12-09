# Capítulo 2 · Rómpelo: una pila en vez de una cola

El round-robin es justo porque usa una **cola**: quien acaba su turno se pone
al final. ¿Qué pasa si cambiamos la cola por una **pila**, donde el último
en llegar es el primero en salir?

## Qué tienes que hacer

1. Abre [`stack_scheduler.py`](stack_scheduler.py) y completa
   `StackScheduler`: los mismos tres métodos que `RoundRobinScheduler`, pero
   `choose_next_process()` devuelve el **último** proceso que se añadió.
   `waiting_processes()` los devuelve en el orden en que saldrían.

2. Antes de ejecutar nada, predice: con la carga de la demo del capítulo 2
   (`largo`, `corto` y `medio`, creados en ese orden) y un quantum de 8,
   ¿en qué orden terminan? Escríbelo en [`respuestas.py`](respuestas.py).

3. Compruébalo:

   ```
   python -m exercises.cap02_rompelo_pila.observar
   ```

4. Ahora mira el segundo escenario que enseña `observar`: un proceso que no
   termina nunca y una víctima que solo quiere imprimir tres números. ¿Por
   qué la víctima no imprime nada, si el reloj sigue interrumpiendo?

## Cómo saber si está bien

```
pytest exercises/cap02_rompelo_pila
```
