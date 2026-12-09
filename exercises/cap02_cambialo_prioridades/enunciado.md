# Capítulo 2 · Cámbialo: planificación por prioridades

El round-robin trata a todos por igual. A veces no queremos eso: un proceso
que atiende al usuario debería pasar por delante de uno que hace una copia de
seguridad.

## Qué tienes que hacer

Abre [`priority_scheduler.py`](priority_scheduler.py) y completa la clase
`PriorityScheduler`, con los mismos tres métodos que
[`RoundRobinScheduler`](../../minimos/kernel/scheduler.py):

- `add_ready_process(proceso)`: el proceso pasa a esperar turno.
- `choose_next_process()`: devuelve el proceso listo con la **prioridad más
  alta** (`proceso.priority`; un número mayor es más prioridad) y lo saca de
  la espera. Si hay empate, el que lleve más tiempo esperando. Si no hay
  nadie, `None`.
- `waiting_processes()`: lista de los que esperan, en el orden en que los
  elegirías.

Lo del empate importa: dos procesos con la misma prioridad tienen que
alternarse igual que en round-robin.

Para probarlo a mano, el kernel acepta cualquier planificador:

```python
kernel = Kernel(machine, scheduler=PriorityScheduler())
kernel.spawn("urgente", programa, priority=10)
```

## Para pensar

Con tu planificador, si un proceso de prioridad alta no termina nunca, ¿qué
les pasa a los demás? Ese problema se llama **inanición**. Busca cómo lo
resuelve la "planificación con colas multinivel" (MLFQ) en el capítulo 8 de
OSTEP.

## Cómo saber si está bien

```
pytest exercises/cap02_cambialo_prioridades
```
