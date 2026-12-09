# Capítulo 1 · Cámbialo: matar un proceso

En Unix, `kill` termina un proceso desde fuera. Vamos a escribir la versión
más sencilla posible dentro de nuestro kernel.

## Qué tienes que hacer

Abre [`kill.py`](kill.py) y completa `kill_process(kernel, pid)`:

- Si no existe ningún proceso con ese `pid`, o ya ha terminado (estado
  `ZOMBIE`), no hagas nada y devuelve `False`.
- Si el proceso está **listo** (`RUNNABLE`), sácalo de la cola del
  planificador, termínalo con código de salida `-9` y devuelve `True`.
- Si el proceso está **ejecutándose** (`RUNNING`), devuelve `False` sin
  tocar nada. Matar al proceso que tiene la CPU es más delicado; el recuadro
  "En un SO real…" del capítulo 1 cuenta cómo lo resuelve xv6.

Lo que necesitas ya existe:

- `kernel.process_table.find(pid)` busca la ficha de un proceso.
- `kernel.terminate_process(proceso, exit_status, reason)` lo termina y
  libera su memoria. Míralo en
  [`minimos/kernel/kernel.py`](../../minimos/kernel/kernel.py).
- La cola del planificador round-robin es `kernel.scheduler.ready_queue`
  (un `deque`, ver [`minimos/kernel/scheduler.py`](../../minimos/kernel/scheduler.py)).

Piensa qué pasaría si terminases el proceso pero lo dejases en la cola: el
test lo comprueba.

## Cómo saber si está bien

```
pytest exercises/cap01_cambialo_kill
```
