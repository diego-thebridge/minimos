# Capítulo 2 · Planificación

> **Código de este capítulo:** [`minimos/kernel/scheduler.py`](../minimos/kernel/scheduler.py)
> y `Kernel.schedule` en [`minimos/kernel/kernel.py`](../minimos/kernel/kernel.py)
> **Demo:** `python -m minimos run 2`
> **Lectura complementaria:** OSTEP, capítulos 7 ("Scheduling: Introduction") y 8 ("Multi-level Feedback").

## La idea

En el capítulo 1 el kernel aprendió a turnar procesos. Queda una pregunta:
cuando hay varios esperando, **¿a quién le toca?** La parte del kernel que lo
decide es el **planificador**, y la regla que sigue es la **política de
planificación**.

No hay una política perfecta, porque se pueden querer cosas distintas:

- **Que todo termine pronto.** El **tiempo de retorno** de un proceso es
  cuánto tarda desde que llega hasta que termina.
- **Que nadie espere demasiado para empezar.** El **tiempo de respuesta** es
  cuánto tarda un proceso desde que llega hasta que usa la CPU por primera
  vez. Es lo que notas cuando pulsas una tecla y el programa tarda en
  reaccionar.
- **Que el reparto sea justo**: que ningún proceso se quede sin CPU para
  siempre. A eso se le llama **inanición**.

### Primero en llegar, primero en salir

La política más simple es atender por orden de llegada y dejar que cada
proceso use la CPU hasta que termine (en inglés, FIFO o FCFS). Es fácil, pero
tiene un problema evidente: si el primero es largo, todos los demás esperan.
Y si el primero tiene un bucle infinito, esperan para siempre.

### Round-robin

**Round-robin** arregla eso con dos ingredientes:

1. Los procesos listos hacen **cola**.
2. Cada uno usa la CPU como mucho durante un **quantum**, un intervalo fijo.
   Cuando se le acaba, vuelve al **final** de la cola y entra el siguiente.

![Round-robin: el proceso que agota su quantum vuelve al final de la cola](figuras/cola-round-robin.svg)

Es la cola de la ventanilla con una regla extra: cada uno solo puede hacer un
trámite. Si tiene más, vuelve a ponerse al final.

El quantum lo impone el reloj del capítulo 0: el kernel lo programa para que
interrumpa cada `quantum` instrucciones. A esto se le llama **planificación
expropiativa**: el kernel le quita la CPU a un proceso aunque este no quiera
soltarla. Sin la interrupción del reloj sería imposible; el proceso tendría
que ceder la CPU voluntariamente, y un proceso con un bucle infinito no lo
haría nunca.

Round-robin es justo, porque nadie espera más de una vuelta de cola, y da un
buen tiempo de respuesta. A cambio, los trabajos largos tardan más en
terminar, porque comparten la CPU con todos los demás.

### El tamaño del quantum

- **Quantum muy grande:** round-robin se convierte en "primero en llegar".
  Un proceso largo bloquea a los demás.
- **Quantum muy pequeño:** la respuesta es excelente, pero el kernel pasa más
  tiempo cambiando de contexto que dejando trabajar a los procesos. En
  MinimOS el cambio de contexto no cuesta nada, porque el kernel es Python y
  no gasta instrucciones de la máquina. En una máquina real sí cuesta:
  guardar y cargar registros, y sobre todo perder lo que había en las
  memorias caché.

Los sistemas reales usan quantums de unos pocos milisegundos, lo bastante
largos para que el coste del cambio sea pequeño y lo bastante cortos para que
la interacción parezca instantánea.

## Recorrido por el código

### El planificador

`RoundRobinScheduler`, en [`minimos/kernel/scheduler.py`](../minimos/kernel/scheduler.py),
cabe en pocas líneas. Su cola es un `deque` de Python:

- `add_ready_process` pone un proceso al final de la cola.
- `choose_next_process` saca al primero, o devuelve `None` si la cola está
  vacía.
- `waiting_processes` devuelve la cola, solo para la visualización.

Esos tres métodos son el **contrato** de cualquier planificador. El kernel no
sabe qué política hay detrás: solo llama a esos métodos. Por eso
`Kernel.__init__` acepta un planificador como parámetro, y los ejercicios de
este capítulo pueden enchufar otros sin tocar el kernel.

### Dónde se usa

En [`minimos/kernel/kernel.py`](../minimos/kernel/kernel.py):

- `Kernel.__init__` programa el reloj con `machine.set_timer_interval(quantum)`.
- `Kernel.spawn` mete en la cola a cada proceso nuevo.
- Cuando salta la interrupción del reloj, `Kernel.handle_trap` llama a
  `Kernel.yield_cpu`, que marca al proceso como *listo* y lo devuelve a la
  cola.
- `Kernel.schedule` pide al planificador el siguiente con
  `choose_next_process` y le cede la CPU con `Kernel.switch_to`. Si la cola
  está vacía y el proceso actual ya no puede seguir, el kernel apaga la
  máquina.

Un detalle: el reloj no se reinicia en cada cambio de contexto. Interrumpe
cada `quantum` instrucciones contadas desde el arranque. Si un proceso
termina a mitad de su turno, el siguiente solo disfruta de lo que quedaba
de ese turno. xv6 hace lo mismo.

### La carga de trabajo de la demo

[`minimos/programs/busy_loop.py`](../minimos/programs/busy_loop.py) define un
programa que solo calcula: da vueltas a un bucle sin hacer llamadas al
sistema, y al final imprime su número y termina. Necesita exactamente
`2 × vueltas + 7` instrucciones. La demo,
[`minimos/demos/chapter_02_scheduling.py`](../minimos/demos/chapter_02_scheduling.py),
crea tres, en este orden:

| Proceso | Instrucciones que necesita |
|---------|----------------------------|
| largo   | 67 |
| corto   | 19 |
| medio   | 37 |

El diagrama de Gantt lo dibuja `format_timeline`, en
[`minimos/viz/timeline_view.py`](../minimos/viz/timeline_view.py), a partir
de la traza: cada evento `dispatch` del kernel marca cuándo un proceso recibe
la CPU.

## Ejecútalo

```
python -m minimos run 2
```

La demo dibuja en la terminal un **diagrama de Gantt**: cada fila es un
proceso y cada columna, un par de instrucciones. Un `█` significa que la CPU
era de ese proceso.

```
     largo │████········████········████····████····████····██████████████│
     corto │····████········████········██································│
     medio │········████········████·····███····████····████··············│
            0                                                          123
```

Qué observar con el quantum por defecto, 8:

- **Los turnos.** Los tres procesos se van alternando en el orden de la
  cola: largo, corto, medio, largo, corto, medio...
- **El corto termina primero**, en la instrucción 59, aunque llegó
  segundo.
- **El largo se queda solo al final**: cuando los otros terminan, la cola
  solo lo tiene a él y encadena turnos.

Ahora prueba otros quantums:

```
python -m minimos run 2 --quantum 1000
python -m minimos run 2 --quantum 3
```

Con 1000, el reloj no llega a interrumpir: es "primero en llegar". Puestas
una encima de otra, las tres ejecuciones se ven así:

![Diagramas de Gantt con quantum 1000, 8 y 3](figuras/gantt-quantum.svg)

Esta figura no está dibujada a mano: la genera
[`book/figuras/generar_gantt.py`](figuras/generar_gantt.py) ejecutando el
simulador, así que siempre coincide con lo que hace el código. Los números
dicen mucho:

| quantum | largo termina | corto termina | medio termina | cambios de contexto | corto empieza |
|---------|---------------|---------------|---------------|---------------------|---------------|
| 1000 | 67 | 86 | 123 | 3 | 67 |
| 8 | 123 | 59 | 96 | 18 | 8 |
| 3 | 123 | 58 | 95 | 43 | 3 |

El trabajo total es siempre el mismo, 123 instrucciones, y el último siempre
acaba en la 123. Lo que cambia es **el reparto**. Con "primero en llegar",
el corto espera 67 instrucciones antes de empezar; con round-robin, 8 o 3.
Fíjate también en el coste: pasar de quantum 8 a 3 apenas mejora los
tiempos, pero multiplica por más de dos los cambios de contexto.

¿Y si conocieras de antemano cuánto dura cada proceso? Ejecutar primero el
más corto (en inglés, *shortest job first*) da el mejor tiempo de retorno
medio: corto en 19, medio en 56, largo en 123. El problema es que un sistema
operativo casi nunca sabe cuánto va a durar un proceso. El capítulo 8 de
OSTEP cuenta cómo intentan adivinarlo los planificadores reales.

### La semilla

Los relojes reales no son perfectamente regulares. Con `--variacion` el
reloj varía cada turno unas cuantas instrucciones arriba o abajo:

```
python -m minimos run 2 --variacion 3 --semilla 1
python -m minimos run 2 --variacion 3 --semilla 2
```

Las dos ejecuciones dan diagramas distintos. Pero repite cualquiera de ellas
y saldrá **idéntica**, instrucción a instrucción: la variación sale de un
generador aleatorio con semilla. El test
[`tests/test_determinism.py`](../tests/test_determinism.py) lo comprueba.

## En un SO real…

El planificador de xv6 es la función `scheduler()` de
[`kernel/proc.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/proc.c).
Es un bucle infinito que recorre la tabla `proc[]` de principio a fin y, cada
vez que encuentra un proceso `RUNNABLE`, le cede la CPU con `swtch`. Cuando
ese proceso devuelve la CPU, el bucle sigue por el siguiente de la tabla. No
hay cola: el orden lo da la posición en la tabla. Pero el efecto es el mismo
que el nuestro, un round-robin.

La expropiación ocurre en `usertrap()`, en
[`kernel/trap.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/trap.c):
si la trampa fue una interrupción de reloj (`which_dev == 2`), llama a
`yield()`. `yield()`, en `kernel/proc.c`, pone el proceso en `RUNNABLE` y
llama a `sched()`, que vuelve al bucle de `scheduler()`. Es nuestro
`Kernel.yield_cpu` seguido de `Kernel.schedule`.

El quantum de xv6 es el intervalo del reloj: `clockintr()` programa la
siguiente interrupción para dentro de 1.000.000 de ciclos, que su comentario
estima en una décima de segundo en QEMU.

Dos diferencias importantes:

- **Varias CPU.** xv6 corre en varias CPU a la vez (el `Makefile` arranca
  QEMU con 3 por defecto) y cada una ejecuta su propio `scheduler()`. Por eso
  `scheduler()` toma el lock `p->lock` de cada proceso antes de mirarlo: dos
  CPU podrían elegir el mismo proceso a la vez. Los locks son el tema del
  capítulo 6.
- **Sin nada que hacer.** Si no hay ningún proceso listo, nuestro kernel
  apaga la máquina. xv6 no puede: ejecuta la instrucción `wfi` (*wait for
  interrupt*) y la CPU se queda dormida hasta la siguiente interrupción.

Linux usa desde 2023 un planificador llamado EEVDF, mucho más elaborado:
tiene en cuenta prioridades, cuánto ha usado cada proceso la CPU y cuánto
tiempo de respuesta necesita. Pero el mecanismo de fondo es el mismo de este
capítulo: el reloj interrumpe y el kernel decide quién sigue.

## Ejercicios

- **Cámbialo** · [Planificación por prioridades](../exercises/cap02_cambialo_prioridades/enunciado.md):
  escribe un planificador que atienda primero a los procesos más
  importantes, y descubre su punto débil.
- **Rómpelo** · [Una pila en vez de una cola](../exercises/cap02_rompelo_pila/enunciado.md):
  cambia la cola por una pila y observa cómo deja de servir de nada que el
  reloj interrumpa.

---

[← Anterior](01-procesos.md) · [Índice](README.md) · [Siguiente →](03-llamadas-al-sistema.md)
