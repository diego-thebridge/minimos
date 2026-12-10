# Capítulo 5 · Memoria virtual: fallos de página y reemplazo

> **Demo:** `python -m minimos run 5`
> **Código de este capítulo:** [`minimos/kernel/paging.py`](../minimos/kernel/paging.py),
> [`minimos/kernel/replacement.py`](../minimos/kernel/replacement.py)
> y [`minimos/kernel/swap.py`](../minimos/kernel/swap.py)
> **Lectura complementaria:** OSTEP, capítulos 21 y 22 ("Beyond Physical Memory: Mechanisms" y "Policies").

## La idea

En el capítulo 4, si un proceso pedía memoria y no quedaban marcos libres,
`sbrk` devolvía −1 y ya está. La RAM era un límite duro. Pero la RAM es
cara y pequeña, y el disco es barato y grande. ¿Y si las páginas que no se
están usando esperaran en el disco, y la RAM quedara para las que sí?

Eso es la **memoria virtual** en el sentido completo: cada proceso puede
tener más páginas de las que caben en la RAM, y entre todos pueden ocupar
mucho más que la RAM entera. El truco es que, en cada momento, un programa
solo usa unas pocas páginas. Las demás pueden estar en el disco sin que se
note.

### Sacar páginas al disco

El kernel reserva una parte del disco para esto: el **área de intercambio**
(en inglés, *swap*). Un bloque del disco mide lo mismo que una página, así
que cada página cabe justo en un **hueco**.

Cuando hace falta un marco y no queda ninguno libre, el kernel:

1. Elige una página que esté en la RAM: la **víctima**.
2. La copia a un hueco del área de intercambio.
3. Marca su fila de la tabla de páginas como **no presente** y apunta en qué
   hueco ha quedado.
4. Libera su marco, que ya puede usar quien lo necesitaba.

![Las páginas que no caben esperan en el área de intercambio, al final del disco](figuras/intercambio.svg)

La página sigue siendo del proceso. Solo ha cambiado de sitio.

### Traerlas de vuelta: el fallo de página

¿Qué pasa cuando el proceso vuelve a usar una página que está en el disco?
La MMU mira la fila, ve que no está presente y no puede traducir: provoca un
**fallo de página**, la misma trampa del capítulo 4.

Igual que con la pila del capítulo 4, el kernel no mata al proceso. Mira la
fila, ve que la página existe y está en el disco, y la trae: busca un marco (echando a otra víctima
si hace falta), copia el hueco al marco y vuelve a marcar la fila como
presente. Luego devuelve el control al proceso **sin mover su pc**, así que
la instrucción que falló se ejecuta otra vez, y ahora funciona.

![Un fallo de página que se resuelve: la página vuelve del disco y el programa repite la instrucción](figuras/fallo-de-pagina.svg)

El programa no se entera de nada. Solo tarda un poco más. Un fallo de
página no siempre es un error: muchas veces es la forma que tiene el
hardware de decirle al kernel "aquí te necesito".

### La marca "escrita" ahorra trabajo

Escribir en un disco de verdad es lento: miles de veces más que la RAM. Por
eso el kernel intenta escribir lo menos posible.

Cuando una página vuelve del disco, el kernel no borra su hueco: deja la
copia allí. Si la página sale otra vez **sin que nadie la haya cambiado**,
la copia del disco sigue valiendo y no hace falta escribirla. ¿Cómo sabe el
kernel si alguien la cambió? Por la marca **escrita** (*dirty*) que pone la
MMU en cada escritura, la del capítulo 4. Al traer la página, el kernel la
pone a "no"; al sacarla, la mira.

Las páginas de código, por ejemplo, nunca se escriben. Basta con copiarlas al
disco una vez.

### ¿A quién echamos?

Elegir bien a la víctima importa mucho. Si echamos una página que se va a
usar enseguida, provocaremos otro fallo, otra lectura del disco, y quizá
otra víctima. Esa elección es la **política de reemplazo**.

La más sencilla es **FIFO** (primero en entrar, primero en salir): sale la
página que lleva más tiempo en la RAM. Es fácil de hacer, pero no tiene en
cuenta si la página se usa mucho o poco. Puede echar justo la página de
código que el programa lee en cada instrucción.

Para comparar políticas sin máquina ni kernel se usa una **lista de
accesos**: la secuencia de páginas que pide un programa. Se simula con un
número fijo de marcos y se cuentan los fallos. Así se ve FIFO con 3 marcos y
la lista del libro OSTEP:

```
  acceso    0   1   2   0   1   3   0   3   1   2   1
  marco 0   0   0   0   0   0   3   3   3   3   2   2
  marco 1   ·   1   1   1   1   1   0   0   0   0   0
  marco 2   ·   ·   2   2   2   2   2   2   1   1   1
  fallo     *   *   *           *   *       *   *
  sale                          0   1       2   3
```

Los tres primeros fallos son inevitables: los marcos empiezan vacíos. Pero
cuando llega la página 3, FIFO echa la 0... que se pide justo en el acceso
siguiente.

Una política mejor es **LRU** (*least recently used*): echar la página que
lleva más tiempo **sin usarse**. Si no la has necesitado en un buen rato,
probablemente tampoco la necesites pronto. Programarla es el ejercicio
"cámbialo" de este capítulo.

### Más memoria, más fallos: la anomalía de Belady

Lo lógico sería pensar que con más marcos siempre hay menos fallos. Con FIFO,
no siempre. Mira esta lista de accesos con 3 y con 4 marcos:

```
  1 2 3 4 1 2 5 1 2 3 4 5

  Con 3 marcos: 9 fallos.
  Con 4 marcos: 10 fallos.
```

Con un marco más, ¡un fallo más! Es la **anomalía de Belady**, que se
descubrió en 1969. Pasa porque con FIFO lo que hay en la RAM con 4 marcos no
incluye necesariamente lo que habría con 3. LRU no tiene este problema: con
LRU, más marcos nunca dan más fallos. La demo enseña las dos tablas enteras.

## Recorrido por el código

### La MMU sabe que una página no está

[`minimos/machine/mmu.py`](../minimos/machine/mmu.py): `PageTableEntry`
tiene un campo más, `present`. Si es `False`, `translate` lanza un
`PageFault` con el motivo "la página está en el disco". Es hardware: la MMU
no sabe nada de huecos ni de discos, solo que no puede traducir.

### El área de intercambio

[`minimos/kernel/swap.py`](../minimos/kernel/swap.py): `SwapArea` reparte los
huecos (bloques 32 a 63 del disco; los bloques 0 a 31 serán del sistema de
ficheros del capítulo 7) y lee y escribe páginas enteras con la API del
disco de la máquina. Lleva la cuenta de lecturas y escrituras.

Cada proceso guarda en `process.swap_slots` qué hueco tiene cada una de sus
páginas que han pasado por el disco. `Kernel.free_memory` devuelve esos
huecos cuando el proceso termina.

### Sacar y traer páginas

Todo está en [`minimos/kernel/paging.py`](../minimos/kernel/paging.py):

- `resident_pages` hace el inventario: qué página de qué proceso hay en cada
  marco.
- `evict_one_page` le pide a la política una víctima de entre esos marcos y
  llama a `evict_page`, que la copia al disco (si hace falta, según la marca
  "escrita"), marca la fila como no presente y libera el marco.
- `page_in` hace el camino de vuelta, y `handle_page_fault` decide si un
  fallo de página es de los que se arreglan trayendo una página o un error
  de verdad.
- `make_resident` trae las páginas que el **kernel** va a leer o escribir
  por su cuenta, por ejemplo el texto de un `write`. El kernel copia
  directamente en la RAM sin pasar por la MMU, así que nadie le avisaría con
  un fallo de página.

¿Y quién llama a `evict_one_page`? El repartidor de marcos,
[`minimos/kernel/frame_allocator.py`](../minimos/kernel/frame_allocator.py).
Tiene un gancho, `reclaim`, al que llama cuando no le quedan marcos. Así no
ha habido que tocar a nadie que pide marcos: `load_program`, `sbrk` o
`fork` siguen llamando a `allocate_frame` como en el capítulo 4, y si falta
sitio, alguien sale al disco por debajo.

Hay un detalle delicado en `copy_memory` (el `fork`): ahora lee la página
del padre **antes** de reservar el marco del hijo, porque reservar ese marco
puede echar al disco justo la página que iba a copiar. Y si la página del
padre ya está en el disco, la lee de allí con `read_page_content`.

### El kernel en las trampas

En [`minimos/kernel/kernel.py`](../minimos/kernel/kernel.py), el kernel se
crea con `swap=SwapArea(...)` para activar todo esto. Sin área de
intercambio funciona como en el capítulo 4. Con ella, `handle_trap` hace dos
cosas nuevas:

- Si la trampa es un fallo de página que `handle_page_fault` sabe resolver,
  el proceso sigue como si nada.
- En cada trampa, `record_page_usage` mira la marca "usada" de todas las
  páginas que están en la RAM, se lo cuenta a la política y la borra. El
  kernel no ve cada acceso a memoria: solo esa marca, y solo cuando entra.

### Las políticas

[`minimos/kernel/replacement.py`](../minimos/kernel/replacement.py) tiene
`FifoPolicy` y el simulador, `simulate`. Una política tiene cuatro métodos:
`loaded`, `used`, `forget` y `choose_victim`. Trabaja con "claves": en el
simulador son números de página; dentro del kernel, números de marco. Por eso
la misma clase sirve para las dos cosas.

## Ejecútalo

```
python -m minimos run 5
```

La primera parte es el simulador: FIFO con la lista de OSTEP y la anomalía
de Belady, con las tablas que has visto arriba.

La segunda parte es la máquina de verdad, con una RAM de solo 8 marcos. Hay
dos procesos "recorre"
([`minimos/programs/swap_demo.py`](../minimos/programs/swap_demo.py)): cada
uno pide 4 páginas con `sbrk`, escribe 1, 2, 3 y 4 al principio de cada una,
y luego las lee y las suma. Cada uno tiene 6 páginas; los dos juntos, 12.
No caben.

A mitad de camino, la demo enseña la tabla del primer proceso. Algunas
páginas ya están en el disco:

```
    página   direcciones virtuales    →  marco   permisos              usada  escrita
         0   0x0000 – 0x00FF      →      5   solo lectura             no       no
       128   0x8000 – 0x80FF      →  en el disco, hueco 1
       129   0x8100 – 0x81FF      →  en el disco, hueco 4
       130   0x8200 – 0x82FF      →      6   lectura y escritura      no       sí
```

La columna "usada" está a "no" en todas: el kernel la borra en cada trampa,
como hemos visto.

Después viene cada página que sale y entra:

```
  [  13] kernel  → saca la página 0 de recorre (pid 1) del marco 0 al hueco 0 (la copia al disco)
  ...
  [  93] kernel  → saca la página 0 de recorre (pid 2) del marco 4 al hueco 2 (no la copia: el disco ya la tiene igual)
  ...
  [ 108] kernel  → recorre (pid 1) imprime 10
  [ 118] kernel  → recorre (pid 2) imprime 10
```

Fíjate en el primer momento: en la instrucción 13, el `sbrk` del segundo
proceso necesita 4 marcos y FIFO echa a las 4 páginas más antiguas, que son
el código y los datos de **los dos** procesos. Enseguida los dos tienen que
traer su código de vuelta. FIFO no sabe que el código se usa sin parar.

Y fíjate en el final: los dos imprimen 10. Sus páginas han ido y venido del
disco, pero el resultado es el correcto. Al final del todo, la demo cuenta
cuántas veces se ha ahorrado escribir gracias a la marca "escrita".

Prueba con `--quantum 3` o `--quantum 50`: cambia el orden en que se
reparten la CPU, y con él qué páginas salen y cuántas veces.

## En un SO real…

xv6 **no** saca páginas al disco. Si `kalloc()`, en
[`kernel/kalloc.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/kalloc.c),
no encuentra un marco libre, devuelve 0 y quien lo pidió falla: `fork`
devuelve −1, `sbrk` devuelve −1. Es lo que hacía MinimOS en el capítulo 4.
xv6 se lo puede permitir porque arranca con 128 MB de RAM (`PHYSTOP` en
[`kernel/memlayout.h`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/memlayout.h))
y sus programas son pequeños.

Lo que sí tiene xv6 es la otra mitad de la idea: **fallos de página que no
son errores**. Como vimos en el capítulo 4, un programa puede pedir memoria
de forma perezosa con `sbrklazy()`. En `usertrap()`, en
[`kernel/trap.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/trap.c),
si la causa de la trampa (`scause`) es 13 (fallo al leer) o 15 (fallo al
escribir), llama a `vmfault()`, en
[`kernel/vm.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/vm.c).
Si la dirección es del proceso, `vmfault()` reserva el marco en ese momento
y el programa repite la instrucción, igual que nuestro `handle_page_fault`.
Si no, `usertrap()` marca el proceso como muerto con `setkilled()`.

Los sistemas de uso diario sí paginan a disco. Linux usa una partición o un
fichero de intercambio (los ves con `swapon --show`), y Windows el fichero
`pagefile.sys`. Las diferencias con MinimOS son sobre todo dos:

- **El disco es lento y no esperan.** Mientras se lee una página, el proceso
  que la pidió se duerme y la CPU atiende a otro. En MinimOS el disco
  responde al instante y el proceso sigue sin dormirse.
- **Nadie hace LRU exacto.** Apuntar la hora de cada acceso sería carísimo.
  Se usan aproximaciones basadas en la marca "usada", como la nuestra. La
  clásica es el **algoritmo del reloj** (o de la segunda oportunidad): se
  recorren las páginas en círculo; si una tiene la marca puesta, se le borra
  y se le da otra vuelta; si no, sale. Linux mantiene dos listas, páginas
  activas e inactivas, en
  [`mm/vmscan.c`](https://github.com/torvalds/linux/blob/master/mm/vmscan.c).

En RISC-V, la marca "usada" y la marca "escrita" son los bits A y D de cada
fila de la tabla de páginas. xv6 no los usa, porque no los necesita.

## Ejercicios

- **Cámbialo** · [Reemplazo LRU](../exercises/cap05_cambialo_lru/enunciado.md):
  escribe la política LRU y pruébala en el simulador y dentro del kernel.
- **Rómpelo** · [Olvidarse de la marca "escrita"](../exercises/cap05_rompelo_sucia/enunciado.md):
  haz que el kernel no vuelva a escribir las páginas que ya tienen copia y
  predice qué imprime un contador.

---

[← Anterior](04-paginacion.md) · [Índice](README.md) · [Siguiente →](06-concurrencia.md)
