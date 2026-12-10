# Capítulo 6 · Concurrencia: cerrojos y condiciones de carrera

> **Demo:** `python -m minimos run 6`
> **Código de este capítulo:** [`minimos/programs/shared_counter.py`](../minimos/programs/shared_counter.py),
> [`minimos/kernel/shared_memory.py`](../minimos/kernel/shared_memory.py)
> y la instrucción `SWAP` en [`minimos/machine/cpu.py`](../minimos/machine/cpu.py)
> **Lectura complementaria:** OSTEP, capítulos 26 ("Concurrency: An Introduction") y 28 ("Locks").

## La idea

Hasta ahora cada proceso vivía en su propia memoria y nadie podía tocársela.
Eso los protege, pero también los aísla: dos procesos no pueden trabajar
juntos sobre los mismos datos. En cuanto les damos memoria en común,
aparece un problema nuevo y muy traicionero: las **condiciones de carrera**.

### Memoria compartida

MinimOS tiene una **página compartida**. Un proceso la pide con la llamada
`shared_page()` (número 8) y el kernel la pone en su tabla de páginas, en la
dirección 0xF000. Todos los procesos que la piden tienen en esa fila **el
mismo marco** de la RAM: lo que escribe uno, lo lee el otro. Y si un proceso
que la tiene hace `fork`, el hijo la comparte en vez de recibir una copia.

### Una carrera

El programa de este capítulo hace algo muy sencillo. Un padre y su hijo
suman 1 a un contador que está en la página compartida, 200 veces cada uno.
Al final, el contador debería valer 400.

Sumar 1 a un número de la memoria son tres instrucciones:

```
        LOAD r2, [r3]          ; leer el contador
        ADDI r2, 1             ; sumarle 1 (en el registro)
        STORE r2, [r3]         ; escribirlo
```

El reloj puede interrumpir **entre dos instrucciones cualesquiera**. Si
interrumpe a uno de los dos procesos entre su `LOAD` y su `STORE`, pasa
esto:

![El padre lee 57, el reloj cambia al hijo, el hijo lee 57 y escribe 58, el padre vuelve y escribe 58: se pierde una suma](figuras/carrera.svg)

El padre tenía el 58 preparado en su registro, que es privado. Mientras
estaba parado, el hijo hizo su suma completa. Cuando el padre vuelve,
escribe su 58 encima, como si la suma del hijo no hubiera pasado.

Eso es una **condición de carrera**: el resultado depende de cómo se
intercalen los dos procesos, es decir, de en qué instrucción exacta salta el
reloj. En la demo, sin protección, el contador acaba en 316, 325, 272... y
cambia con cada semilla. Es el peor tipo de error: no siempre se ve, y
cuando se ve no se puede repetir a voluntad. (En MinimOS sí, gracias a la
semilla. En un ordenador de verdad, no.)

Las tres instrucciones de la suma forman una **sección crítica**: un trozo
de código que, para funcionar, tiene que ejecutarse entero sin que nadie más
toque los mismos datos a la vez.

### Cerrojos

La solución es un **cerrojo** (en inglés, *lock*): una variable compartida
que dice si alguien está dentro de la sección crítica. Antes de entrar, un
proceso **coge** el cerrojo; al salir, lo **suelta**. Si al llegar el
cerrojo ya está cogido, espera.

En MinimOS el cerrojo es la palabra que está en 0xF002: 0 es libre y 1 es
cogido. Soltarlo es fácil: escribir un 0. Cogerlo parece fácil también:
mirar si hay un 0 y, si lo hay, escribir un 1. Pero "mirar" y "escribir"
son dos instrucciones, y el reloj puede colarse entre ellas. Es la misma
carrera de antes, ahora en el propio cerrojo. Lo comprobarás en el ejercicio
"rómpelo".

### Una instrucción que no se puede partir

Para hacer un cerrojo de verdad hace falta ayuda del hardware: una
instrucción que mire y escriba **de una sola vez**. En este capítulo
añadimos a la CPU una instrucción más: `SWAP`.

```
        SWAP r0, [r3]          ; intercambia r0 con la palabra de memoria en r3
```

`SWAP` lee lo que hay en memoria y escribe lo que hay en el registro en la
misma instrucción. Como el reloj solo interrumpe **entre** instrucciones,
nadie puede meterse por medio: la operación es **atómica**. Con ella, coger
el cerrojo es así:

```
coger:
        LOADI r3, 0xF002
        LOADI r0, 1
        SWAP r0, [r3]          ; r0 = lo que había; en memoria queda un 1
        JNZ r0, coger          ; había un 1: lo tenía otro, otra vez
```

Si había un 0, el cerrojo estaba libre y ahora es nuestro (hemos dejado un
1). Si había un 1, lo tenía otro; nuestro 1 no cambia nada, y probamos otra
vez.

![Sin SWAP, los dos ven el cerrojo libre; con SWAP solo uno ve el 0](figuras/cerrojo.svg)

### Esperar sin malgastar

Este cerrojo **gira** (en inglés, *spinlock*): mientras espera, el proceso
da vueltas al bucle sin hacer nada útil. Con una sola CPU es especialmente
tonto: si el cerrojo lo tiene el otro proceso, el otro no puede soltarlo
mientras nosotros ocupemos la CPU. Así que giramos hasta que el reloj nos
quite la CPU, gastando el resto del quantum.

Una mejora sencilla: si el cerrojo está cogido, **ceder la CPU** con la
llamada `yield()` (número 9) en vez de seguir girando. La demo mide la
diferencia en instrucciones ejecutadas.

Mejor aún es que quien espera **se duerma** y que lo despierte quien suelta
el cerrojo. Eso necesita al kernel, que es quien sabe dormir y despertar
procesos. Lo programarás en el ejercicio "cámbialo".

## Recorrido por el código

### SWAP

En [`minimos/machine/instructions.py`](../minimos/machine/instructions.py),
`Opcode.SWAP` es la instrucción 13 (se cuenta desde 0). En
[`minimos/machine/cpu.py`](../minimos/machine/cpu.py), `CentralProcessingUnit.execute` la
ejecuta en tres pasos: leer la palabra, escribir el registro en memoria y
dejar el valor viejo en el registro. Lee antes de escribir: si la página es
de solo lectura, el fallo de página salta antes de cambiar nada. El
ensamblador ([`minimos/programs/assembler.py`](../minimos/programs/assembler.py))
la reconoce con el mismo formato que `LOAD` y `STORE`.

### La página compartida

[`minimos/kernel/shared_memory.py`](../minimos/kernel/shared_memory.py):

- `map_shared_page` pone la página compartida en la tabla del proceso. La
  primera vez reserva el marco y lo apunta en `kernel.shared_frame`.
- `release_shared_page_if_unused` libera ese marco cuando ya no lo tiene
  ningún proceso. La llama `Kernel.free_memory`.

El marco compartido no está en la lista `frames` de ningún proceso, porque
no es de ninguno en concreto. Además, hubo que tocar dos sitios de capítulos
anteriores: `copy_memory`
([`minimos/kernel/syscalls_process.py`](../minimos/kernel/syscalls_process.py))
no copia esa página en el `fork`, sino que la comparte; y `resident_pages`
([`minimos/kernel/paging.py`](../minimos/kernel/paging.py)) se la salta, para
que nunca salga al disco.

Las llamadas `shared_page` y `yield` están en
[`minimos/kernel/syscalls_sync.py`](../minimos/kernel/syscalls_sync.py).

### El contador

[`minimos/programs/shared_counter.py`](../minimos/programs/shared_counter.py)
tiene el programa, `make_counter_source`, y las distintas formas de coger el
cerrojo: `NO_LOCK`, `SPIN_LOCK` y `SPIN_YIELD_LOCK`. El programa guarda en su
página de datos (0x8080) lo que le devolvió `fork`, para saber al final si es
el padre (que espera e imprime) o el hijo (que solo termina).

## Ejecútalo

```
python -m minimos run 6
```

La demo ejecuta el contador con las tres variantes y cinco semillas
distintas para el reloj (con quantum 50 y una variación de ±4
instrucciones):

```
                                             semilla 0   semilla 1   semilla 2   semilla 3   semilla 4
  sin cerrojo                                      316         325         272         306         314
    instrucciones ejecutadas                      2429        2429        2429        2429        2429

  cerrojo que gira (SWAP)                          400         400         400         400         400
    instrucciones ejecutadas                      7661        8373        7908        7920        7493

  cerrojo que gira y cede (SWAP + yield)           400         400         400         400         400
    instrucciones ejecutadas                      5606        5578        5627        5627        5607
```

- Sin cerrojo, el resultado es incorrecto y distinto con cada semilla.
- Con cerrojo, siempre 400. Pero cuesta: el trabajo útil son unas 5200
  instrucciones (13 por vuelta, 400 vueltas), y el cerrojo que gira gasta
  2000 o 3000 más dando vueltas.
- Cediendo la CPU, el derroche casi desaparece.

Prueba con `--quantum 10`. Con un quantum tan corto, el reloj interrumpe
casi en cada vuelta, a menudo con el cerrojo cogido, y ceder ya no ahorra
tanto. Y prueba `--semilla 100`: otras cinco semillas, otras carreras.

## En un SO real…

Los procesos de xv6 no pueden compartir memoria: cada uno tiene la suya, y
se comunican con tuberías (*pipes*). Pero el kernel de xv6 sí tiene que
preocuparse mucho por la concurrencia, más que el de MinimOS, por dos
motivos: las interrupciones pueden llegar mientras el kernel trabaja, y
xv6 corre en **varias CPU a la vez** (`CPUS := 3` en el `Makefile`). Dos
CPU pueden ejecutar código del kernel exactamente al mismo tiempo, sobre la
misma tabla de procesos o la misma lista de marcos libres. El kernel de
MinimOS nunca se interrumpe a sí mismo y solo hay una CPU, así que no le
hacen falta cerrojos.

[`kernel/spinlock.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/spinlock.c)
es el cerrojo que gira de xv6. `acquire()` hace lo mismo que nuestro
`SPIN_LOCK`: un bucle `while` sobre `__atomic_exchange_n(&lk->locked, 1, ...)`,
que el compilador convierte en la instrucción atómica `amoswap.w.aq` de
RISC-V, la prima hermana de nuestro `SWAP`. Además, `acquire()` desactiva
las interrupciones con `push_off()`: si una interrupción llegara mientras la
CPU tiene un cerrojo y su manejador intentara coger el mismo cerrojo, la
CPU se quedaría girando para siempre esperándose a sí misma. `release()`
suelta el cerrojo con una escritura atómica y vuelve a activar las
interrupciones con `pop_off()`.

Los usa por todas partes: `kmem.lock` protege la lista de marcos libres en
[`kernel/kalloc.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/kalloc.c),
y cada `struct proc` tiene su `p->lock` en
[`kernel/proc.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/proc.c),
que también tiene `pid_lock` y `wait_lock`.

[`kernel/sleeplock.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/sleeplock.c)
tiene los cerrojos que duermen. `acquiresleep()` duerme con `sleep()`
mientras `lk->locked` valga 1; `releasesleep()` lo pone a 0 y llama a
`wakeup()`. Para proteger sus propios campos usan... un cerrojo que gira,
`lk->lk`. xv6 los usa donde la espera puede ser larga, como mientras se lee
un bloque del disco: los verás en `kernel/bio.c` y `kernel/fs.c`, en el
capítulo 7.

En los sistemas de uso diario, los programas sí comparten memoria (los
**hilos** de un mismo proceso la comparten entera) y la biblioteca de C
ofrece cerrojos como `pthread_mutex_lock`. En Linux están hechos con una
combinación de las dos ideas de este capítulo: primero se intenta coger el
cerrojo con una instrucción atómica, sin molestar al kernel; solo si está
cogido se le pide al kernel que duerma al hilo, con la llamada `futex`.

## Ejercicios

- **Cámbialo** · [Cerrojos que duermen](../exercises/cap06_cambialo_dormir/enunciado.md):
  escribe las llamadas `lock_acquire` y `lock_release` con `sleep` y `wakeup`.
- **Rómpelo** · [Un cerrojo sin SWAP](../exercises/cap06_rompelo_cerrojo/enunciado.md):
  haz el cerrojo con `LOAD` y `STORE` y cuenta las semillas con las que falla.

---

[← Anterior](05-memoria-virtual.md) · [Índice](README.md) · [Siguiente →](07-ficheros.md)
