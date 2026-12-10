# Capítulo 1 · Procesos y cambio de contexto

> **Código de este capítulo:** [`minimos/kernel/`](../minimos/kernel/), empezando por
> [`kernel.py`](../minimos/kernel/kernel.py)
> **Demo:** `python -m minimos run 1`
> **Lectura complementaria:** OSTEP, capítulos 4 ("The Abstraction: The Process") y 6 ("Limited Direct Execution").

## La idea

Tu ordenador tiene unos pocos núcleos de CPU y, sin embargo, ahora mismo
están en marcha cientos de programas. El navegador, el reproductor de música,
el editor... todos parecen avanzar a la vez. El truco es que el sistema
operativo los turna tan deprisa que no se nota. Cada programa usa la CPU un
ratito, lo apartan, entra otro, y así continuamente.

Para que eso funcione, cada programa tiene que poder ser interrumpido en
cualquier instrucción y retomado después **exactamente donde estaba**, sin
enterarse de que alguien más ha usado la CPU entre medias. A un programa en
ejecución, con todo lo necesario para pararlo y retomarlo, lo llamamos
**proceso**.

### Qué es un proceso

Para el kernel, un proceso es una ficha con:

- un **identificador** (pid), un número único;
- un **estado**: si está ejecutándose, si espera turno o si ya ha terminado;
- su **memoria**: dónde están en la RAM su código y sus datos;
- su **contexto guardado**: el valor de los registros y del pc la última vez
  que dejó la CPU.

Todas las fichas viven en la **tabla de procesos**, que en MinimOS (como en
xv6) tiene un tamaño fijo.

Un proceso pasa por varios estados a lo largo de su vida:

![Estados de un proceso: libre, listo, ejecutando y terminado](figuras/estados-proceso.svg)

Solo un proceso puede estar *ejecutando* a la vez, porque solo hay una CPU.
Los *listos* esperan en una cola su turno. Los *terminados* ya no ejecutan,
pero su ficha se queda en la tabla con el código de salida (en Unix se les
llama **zombis**; el capítulo 3 explica para qué sirven).

### El cambio de contexto

Turnar procesos tiene un paso delicado: el **cambio de contexto**. Cuando el
kernel aparta al proceso A para dar la CPU al proceso B, tiene que:

1. **Guardar** los registros y el pc de la CPU en la ficha de A.
2. **Cargar** en la CPU los registros y el pc que había guardados en la
   ficha de B, y decirle a la MMU que use la memoria de B.
3. Volver a modo usuario. La CPU sigue por el pc que acaba de cargar, así
   que B continúa justo donde lo dejó.

![Cambio de contexto: guardar la CPU en la ficha de A y cargar la de B](figuras/cambio-de-contexto.svg)

Es como compartir un escritorio por turnos: antes de irte, guardas tus
papeles en tu carpeta; el siguiente saca los suyos de la suya. Si alguien se
olvida de guardar, el siguiente se encuentra papeles ajenos encima de la
mesa.

Si el paso 1 o el 2 se hacen mal, los procesos se pisan unos a otros: A
continúa con los registros de B y calcula disparates. El ejercicio "rómpelo"
de este capítulo consiste exactamente en eso.

¿Y cuándo hace el kernel el cambio? Solo puede actuar cuando tiene la CPU, y
solo la tiene cuando salta una trampa (capítulo 0). Así que la vida del
kernel es esta: esperar a que salte una trampa, atenderla, decidir quién usa
la CPU a continuación y devolverle el control.

### Llamadas al sistema mínimas

Para que un proceso pueda enseñar resultados y terminar, le damos ya dos
**llamadas al sistema**: imprimir un número y terminar (`exit`). Un proceso
las pide poniendo en `r0` el número de la llamada, en `r1` el argumento, y
ejecutando `SYSCALL`. El capítulo 3 explica las llamadas al sistema con
calma y añade muchas más.

## Recorrido por el código

### La ficha y la tabla

[`minimos/kernel/process.py`](../minimos/kernel/process.py) define
`ProcessState`, con los mismos nombres de estado que usa xv6, la ficha
`Process` y la tabla `ProcessTable`. `ProcessTable.allocate` busca un hueco
libre y prepara en él una ficha nueva con el siguiente pid.

### Cargar un programa

`Kernel.spawn`, en [`minimos/kernel/kernel.py`](../minimos/kernel/kernel.py),
crea un proceso en tres pasos: pide una ficha a la tabla, carga el programa
en memoria y pone el proceso en la cola de listos.

La carga la hace `load_program`, en
[`minimos/kernel/loader.py`](../minimos/kernel/loader.py). Reserva marcos de
RAM con el `FrameAllocator` de
[`minimos/kernel/frame_allocator.py`](../minimos/kernel/frame_allocator.py),
copia el código en ellos y construye la **tabla de páginas** del proceso.
Gracias a ella, todos los procesos ven su código empezando en la dirección
virtual 0, aunque en la RAM estén en marcos distintos:

![Dos procesos ven su memoria empezando en 0, pero ocupan marcos distintos de la RAM](figuras/memoria-procesos.svg)

Así quedan exactamente los dos contadores de la demo: cada uno ocupa dos
páginas, una para el código y otra para datos. Por ahora basta con esa idea;
el capítulo 4 explica las tablas de páginas a fondo.

Un proceso recién creado tiene todos los registros a 0 y el pc en 0, donde el
cargador ha puesto su primera instrucción.

### Atender una trampa

`Kernel.handle_trap` es el corazón del kernel. La máquina lo llama cada vez
que salta una trampa, y siempre hace lo mismo:

1. `save_context`: guarda la CPU en la ficha del proceso que corría.
2. Atiende el motivo:
   - **Reloj**: `yield_cpu` devuelve el proceso a la cola de listos.
   - **Llamada al sistema**: `handle_system_call`, en
     [`minimos/kernel/syscalls.py`](../minimos/kernel/syscalls.py).
   - **Instrucción ilegal o fallo de página**: `terminate_process` mata al
     proceso. Un programa con errores no puede tumbar la máquina entera.
3. `schedule`: decide quién usa la CPU ahora.

En `handle_system_call` hay un detalle que merece la pena ver. Recuerda del
capítulo 0 que, cuando salta la trampa de `SYSCALL`, el pc sigue apuntando a
la propia `SYSCALL`. El kernel le suma 4 al pc guardado; si no lo hiciera, al
volver el proceso repetiría la llamada para siempre.

### El cambio de contexto

Las dos mitades del cambio de contexto están en
[`minimos/kernel/context_switch.py`](../minimos/kernel/context_switch.py),
y son cortísimas:

- `save_context` copia los registros y el pc de la CPU a
  `process.saved_context`.
- `restore_context` le da a la MMU la tabla de páginas del proceso y carga en
  la CPU sus registros y su pc.

`Kernel.schedule` decide si el proceso actual puede seguir (por ejemplo,
después de imprimir) o si hay que elegir otro. En ese caso llama a
`Kernel.switch_to`, que marca al nuevo como *ejecutando*, restaura su
contexto y vuelve a modo usuario. Si no queda nadie que ejecutar, el kernel
apaga la máquina.

Quién va después lo decide el **planificador**, que es el tema del
capítulo 2. De momento basta saber que es una cola: el primero que llega es
el primero que sale.

## Ejecútalo

```
python -m minimos run 1
```

Dos procesos cuentan a la vez: A imprime 1, 2, 3, 4 y B imprime 100, 101,
102, 103. El programa de ambos es el mismo,
[`minimos/programs/counter.py`](../minimos/programs/counter.py); solo cambia
el número de partida. El valor del contador vive en `r2`, y cuántos números
faltan, en `r3`.

En cada cambio de contexto la demo enseña la tabla de procesos. El `▶` marca
al que tiene la CPU; los demás muestran los registros guardados en su ficha.

Este es el primer cambio de contexto de la salida:

```
Cambio de contexto: sale A, entra B.
  pid  nombre     estado        pc   registros guardados
    1  A          listo         28   r0=    1  r1=    1  r2=    2  r3=    3
▶   2  B          ejecutando     0   r0=    0  r1=    0  r2=    0  r3=    0
```

Qué observar:

- **Los registros guardados.** Cuando A sale de la CPU, su ficha guarda
  `r2=2, r3=3`: ya imprimió el 1 y le quedan 3. Mientras B trabaja, esos
  valores siguen ahí, intactos. Cuando A vuelve, continúa con ellos.
- **El pc guardado.** Fíjate en que A no siempre sale en el mismo punto de
  su programa. El reloj interrumpe cada 7 instrucciones, caiga donde caiga.
- **La salida.** Al final, cada proceso ha impreso su secuencia correcta,
  aunque los números de A y B salieron entremezclados.

Prueba también `python -m minimos run 1 --quantum 3` y compara cuántos
cambios de contexto hay.

## En un SO real…

En xv6 la ficha de un proceso es `struct proc`, en
[`kernel/proc.h`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/proc.h).
Sus estados son `UNUSED, USED, SLEEPING, RUNNABLE, RUNNING, ZOMBIE`; los
nuestros son un subconjunto (`SLEEPING` llegará cuando un proceso pueda
esperar a algo). La tabla es el array `proc[NPROC]`, con `NPROC` igual a 64 en
[`kernel/param.h`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/param.h).
`allocproc()` en
[`kernel/proc.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/proc.c)
busca un hueco `UNUSED`, igual que nuestro `ProcessTable.allocate`.

La gran diferencia es que en xv6 el cambio de contexto tiene **dos
niveles**, porque el kernel también ejecuta instrucciones en la CPU:

1. Cuando salta una trampa desde modo usuario, `uservec` (en
   [`kernel/trampoline.S`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/trampoline.S))
   guarda **todos** los registros del programa en el `trapframe` del proceso.
   Esto es lo que hace nuestro `save_context`. Al volver, `userret` los
   restaura, como nuestro `restore_context`.
2. Después, ya dentro del kernel, si hay que cambiar de proceso, la función
   `swtch` de
   [`kernel/swtch.S`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/swtch.S)
   cambia de un *hilo del kernel* a otro. Solo guarda 14 registros (`ra`,
   `sp` y `s0` a `s11`) en el `struct context` del proceso: los demás ya los
   ha guardado el compilador de C según sus convenios. Nosotros no
   necesitamos este segundo nivel porque nuestro kernel es Python y no usa
   los registros de la máquina simulada.

Otros dos detalles de xv6 que se corresponden con lo nuestro:

- `usertrap()` en
  [`kernel/trap.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/trap.c)
  hace `p->trapframe->epc += 4` en las llamadas al sistema, por el mismo
  motivo que nuestro `handle_system_call` suma 4 al pc.
- Cuando un proceso hace algo ilegal, `usertrap()` imprime un aviso y lo marca
  con `setkilled()`; un poco más abajo, al ver la marca, llama a `kexit(-1)`.
  Es nuestro `terminate_process(..., exit_status=-1)`.

Ese mecanismo de "marcar y que muera él solo" es también cómo funciona
`kill` en xv6: `kkill()` en `kernel/proc.c` no destruye al proceso, solo le
pone `killed = 1`. El proceso muere la próxima vez que pasa por `usertrap()`.
Así se evita destruir a un proceso que está a mitad de algo en otra CPU.
Compáralo con lo que haces en el ejercicio "cámbialo".

## Ejercicios

- **Cámbialo** · [Matar un proceso](../exercises/cap01_cambialo_kill/enunciado.md):
  escribe un `kill` sencillo para procesos que esperan en la cola.
- **Rómpelo** · [Un cambio de contexto a medias](../exercises/cap01_rompelo_contexto/enunciado.md):
  haz que el kernel olvide restaurar los registros y descubre qué le pasa a
  cada proceso.

---

[← Anterior](00-la-maquina.md) · [Índice](README.md) · [Siguiente →](02-planificacion.md)
