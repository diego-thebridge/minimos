# Capítulo 4 · Espacios de direcciones y paginación

> **Demo:** `python -m minimos run 4`
> **Código de este capítulo:** [`minimos/machine/mmu.py`](../minimos/machine/mmu.py),
> [`minimos/kernel/loader.py`](../minimos/kernel/loader.py)
> , [`minimos/kernel/syscalls_memory.py`](../minimos/kernel/syscalls_memory.py)
> y [`minimos/kernel/stack.py`](../minimos/kernel/stack.py)
> **Lectura complementaria:** OSTEP, capítulos 13 ("Address Spaces"), 18 ("Paging: Introduction") y 19 ("TLBs").

## La idea

Desde el capítulo 1, cada proceso cree que tiene la memoria para él solo:
todos empiezan en la dirección 0, todos guardan sus variables en 0x8080, y
ninguno pisa al otro. Es una ilusión, y la sostiene la **MMU** con ayuda del
kernel. En este capítulo miramos cómo funciona por dentro.

La memoria que ve un programa es su **espacio de direcciones**: 65536
direcciones (16 bits), de 0x0000 a 0xFFFF. Son direcciones **virtuales**:
no se corresponden con ningún sitio fijo de la RAM. La RAM de verdad tiene
sus propias direcciones, las **físicas**, y en MinimOS es mucho más pequeña,
16 KB. Cada acceso a memoria del programa pasa por la MMU, que traduce la
dirección virtual a una física.

### Páginas y marcos

Traducir dirección a dirección haría falta una tabla gigante. Por eso se
traduce a trozos. El espacio virtual se corta en **páginas** de 256 bytes
(256 páginas en total) y la RAM se corta en **marcos** del mismo tamaño
(64 marcos). La **tabla de páginas** de un proceso dice, para cada página
virtual, en qué marco está. O que no está en ninguno.

Una dirección virtual se lee entonces en dos partes:

- El **número de página**: el byte alto. En 0x822A, la página 0x82 (130).
- El **desplazamiento** dentro de la página: el byte bajo. En 0x822A, 0x2A (42).

La MMU busca la página en la tabla, saca el marco, y pega el mismo
desplazamiento detrás. Como página y marco miden lo mismo, el desplazamiento
no cambia.

![Traducir 0x822A: la página 130 está en el marco 5, así que la dirección física es 5 × 256 + 42 = 1322](figuras/traduccion.svg)

Si la fila de la tabla está vacía, la página no existe para ese proceso: la
MMU no puede traducir y provoca un **fallo de página**, la trampa que ya
conocemos del capítulo 0. Esto es justo lo que separa a los procesos: un
proceso solo puede llegar a los marcos que aparecen en **su** tabla. No hay
ninguna dirección virtual que lleve a la memoria de otro.

### Cada fila dice más cosas

Una fila de la tabla (en inglés, *page table entry*) no guarda solo el marco.
También guarda **permisos** y unas marcas que pone la propia MMU:

| Campo | Quién lo escribe | Para qué |
|-------|------------------|----------|
| marco | el kernel | dónde está la página en la RAM |
| escritura | el kernel | si es `no`, escribir provoca un fallo de página |
| usada | la MMU, en cada acceso | saber qué páginas se usan (capítulo 5) |
| escrita | la MMU, en cada escritura | saber qué páginas han cambiado (capítulo 5) |

Con el permiso de escritura, el kernel puede proteger el **código** de un
programa: lo carga en páginas de solo lectura. Un programa con un error que
intente escribir encima de sus propias instrucciones no se corrompe en
silencio: muere con un fallo de página que dice dónde ocurrió.

Las marcas "usada" y "escrita" no sirven de nada todavía. En el capítulo 5,
cuando falte RAM y haya que echar páginas al disco, el kernel las mirará
para decidir a quién echar.

### Pedir más memoria: sbrk

Un programa no sabe de antemano cuánta memoria va a necesitar. Por eso
puede pedir más mientras se ejecuta, con la llamada `sbrk(n)` (número 7).

El kernel lleva, para cada proceso, una frontera llamada **break**: todo lo
que hay por debajo es memoria de datos del proceso. Al principio el break
está en 0x8100, justo después de la página de datos. `sbrk(n)` sube el break
`n` bytes y devuelve dónde estaba antes, que es donde empieza el trozo
nuevo.

El kernel solo reparte páginas enteras. Si el trozo nuevo cae en páginas que
el proceso todavía no tiene, reserva un marco para cada una y añade la fila
a la tabla, con permiso de escritura:

![sbrk(300): el break sube de 0x8100 a 0x822C y aparecen las páginas 129 y 130](figuras/sbrk.svg)

Si no quedan marcos, o el break se pasaría de 0xEC00, donde empieza la
pila, `sbrk` devuelve −1 y no cambia nada. Así funciona por debajo `malloc`
en C: cuando se le acaba la memoria que ya tenía, pide más al kernel con
`sbrk`.

### La pila

Hasta ahora, un programa que quería guardar un valor un rato tenía que
elegir una dirección fija de la página de datos. Eso no sirve para
**subrutinas**: trozos de código que se llaman desde varios sitios, o
incluso desde sí mismos. Cada llamada necesita su propio sitio para guardar
cosas, y la llamada de dentro no puede pisar el de la de fuera.

La solución de todas las CPU es la **pila**: una zona de memoria donde se
apilan valores y se sacan en orden inverso, el último en entrar es el
primero en salir. Nuestra CPU tiene para ella un registro aparte, el
**puntero de pila** (`sp`), y cuatro instrucciones:

| Instrucción | Qué hace |
|---|---|
| `PUSH r1` | resta 2 a `sp` y guarda r1 en esa dirección |
| `POP r1` | lee en r1 la palabra a la que apunta `sp` y le suma 2 |
| `CALL destino` | hace `PUSH` de la dirección de la instrucción siguiente y salta a `destino` |
| `RET` | hace `POP` de esa dirección y salta allí |

La pila crece **hacia abajo**. En MinimOS vive en lo alto del espacio de
direcciones: un proceso nuevo empieza con `sp = 0xF000` y la pila vacía, y
puede crecer hasta 0xEC00, cuatro páginas. Por debajo está el montón de
`sbrk`; por encima, la página compartida del capítulo 6. El mapa completo
de un proceso queda así:

```
  0x0000  código (solo lectura)
  0x8000  página de datos: argumentos y variables
  0x8100  montón: lo que se pide con sbrk, crece hacia arriba
  0xEC00  pila: crece hacia abajo desde 0xF000
  0xF000  página compartida (capítulo 6)
```

Lo interesante es **cuándo** recibe la pila sus páginas. El kernel no se las
da al crear el proceso, porque muchos programas no la usan. Cuando un
programa hace su primer `PUSH`, escribe en 0xEFFE, la MMU no encuentra la
página y salta un fallo de página. El kernel mira la dirección: cae en la
zona de la pila, así que reserva un marco a ceros, lo pone en la tabla y
deja que la CPU **repita** la instrucción, que esta vez funciona. El
programa ni se entera. Si la pila sigue creciendo y pasa a la página de
abajo, ocurre lo mismo. Si intenta bajar de 0xEC00, el fallo es de verdad:
es un **desbordamiento de pila** y el proceso muere.

Para que repetir la instrucción sea seguro, `PUSH` y `CALL` primero escriben
y solo después mueven `sp`. Si la escritura falla, la CPU queda exactamente
como estaba.

## Recorrido por el código

### La MMU

[`minimos/machine/mmu.py`](../minimos/machine/mmu.py) es hardware: el kernel
no la toca, solo le da una tabla con `Machine.set_page_table`. Ahí están:

- `PageTableEntry`, la fila de la tabla, con los campos `frame`, `writable`,
  `accessed` y `dirty`.
- `MemoryManagementUnit.translate(virtual_address, is_write)`, que hace la
  traducción en cuatro pasos: partir la dirección, buscar la fila, comprobar
  el permiso si es una escritura, y marcar la fila como usada (y escrita).
- `PageFault`, la excepción que lanza cuando no puede traducir. La CPU
  ([`minimos/machine/cpu.py`](../minimos/machine/cpu.py), función
  `page_fault_trap`) la convierte en una trampa `PAGE_FAULT` que lleva la
  dirección que falló y si era una escritura.

### Dar memoria a un proceso

En [`minimos/kernel/loader.py`](../minimos/kernel/loader.py), `load_program`
reserva un marco por cada página de código y otro para la página de datos, y
crea la tabla. Las páginas de código van con `writable=False`; la de datos,
con `writable=True`.

Los marcos los reparte `FrameAllocator`, en
[`minimos/kernel/frame_allocator.py`](../minimos/kernel/frame_allocator.py):
una lista de marcos libres, de la que siempre sale el de número más bajo para
que la ejecución sea predecible. Cada proceso apunta en `process.frames` los
marcos que tiene, y `Kernel.free_memory` los devuelve todos cuando termina.

`fork` también construye una tabla: `copy_memory`, en
[`minimos/kernel/syscalls_process.py`](../minimos/kernel/syscalls_process.py),
reserva un marco nuevo por cada página del padre, copia su contenido y
**copia también los permisos**. El código del hijo también es de solo lectura.

### sbrk

[`minimos/kernel/syscalls_memory.py`](../minimos/kernel/syscalls_memory.py)
tiene `sys_sbrk` y su ayudante `map_pages_up_to`, que recorre las páginas
entre el break viejo y el nuevo y reserva las que falten. Si a mitad de
camino se acaban los marcos, devuelve los que ya había reservado: o se hace
todo, o nada.

El break de cada proceso vive en `process.break_address`. `fork` lo copia al
hijo y `exec` lo devuelve a 0x8100, porque tira la memoria vieja.

### La pila

Las cuatro instrucciones están en `CentralProcessingUnit.execute`, en
[`minimos/machine/cpu.py`](../minimos/machine/cpu.py). El `sp` forma parte de
`CpuContext`, junto a los registros y el pc: el kernel lo guarda y lo
restaura en cada cambio de contexto, y `fork` se lo copia al hijo igual que
copia las páginas de la pila.

[`minimos/kernel/stack.py`](../minimos/kernel/stack.py) tiene `grow_stack`,
que el kernel llama ante un fallo de página (en `Kernel.handle_trap`). Solo
lo resuelve si la dirección está entre `STACK_LIMIT` y `STACK_TOP` (en
[`minimos/kernel/loader.py`](../minimos/kernel/loader.py)) y la página
todavía no existe. `spawn` y `exec` ponen el `sp` en `STACK_TOP`: la pila
empieza vacía.

### El kernel también respeta los permisos

Cuando el kernel escribe en la memoria de un proceso (por ejemplo, `exec`
copiando los argumentos), no pasa por la MMU: escribe directamente en la RAM.
Así que tiene que comprobar los permisos él mismo. Lo hace
`translate_user_address` en
[`minimos/kernel/user_memory.py`](../minimos/kernel/user_memory.py): con
`for_writing=True` rechaza las páginas de solo lectura. Si no lo hiciera, un
programa podría pedirle al kernel que escribiera por él donde él no puede.

## Ejecútalo

```
python -m minimos run 4
```

Hay dos procesos. **datos** pide 300 bytes con `sbrk`, guarda un 1234 al
final del trozo nuevo, lo lee y lo imprime. **vándalo** intenta escribir en
la dirección 0, encima de su propio código. El código de los dos está en
[`minimos/programs/memory_demo.py`](../minimos/programs/memory_demo.py).

Primero se ve la tabla de páginas de datos recién cargado: una página de
código de solo lectura y la de datos.

```
  Tabla de páginas de datos (pid 1): solo las páginas que existen
    página   direcciones virtuales    →  marco   permisos              usada  escrita
         0   0x0000 – 0x00FF      →      0   solo lectura             no       no
       128   0x8000 – 0x80FF      →      1   lectura y escritura      no       no
```

La demo ejecuta siete instrucciones de datos, hasta su `STORE`, y vuelve a
enseñar la tabla:

```
       129   0x8100 – 0x81FF      →      4   lectura y escritura      no       no
       130   0x8200 – 0x82FF      →      5   lectura y escritura      sí       sí
```

Fíjate en tres cosas:

- `sbrk(300)` ha añadido **dos** páginas, porque 0x8100 + 300 = 0x822C cae en
  la página 130.
- Los marcos son el 4 y el 5, no el 2 y el 3: esos ya los tenía vándalo.
  Las páginas de un proceso no tienen por qué estar seguidas en la RAM.
- Solo la página 130 está usada y escrita: el `STORE` cayó en 0x822A. La
  página 0 aparece como usada porque la CPU lee de ella cada instrucción.

Después viene la traducción de 0x822A, paso a paso, y el final:

```
  [  13] datos termina con código 0
  [  16] vándalo termina con código -1 — fallo de página en pc=8 dirección 0: escritura en una página de solo lectura
  «datos» imprimió: [1234]
```

Prueba a cambiar `VANDAL_SOURCE` para que escriba en 0x8100 en vez de en 0.
Esa página no la ha pedido con `sbrk`, así que también es un fallo de página,
pero esta vez porque "la página no existe".

La última parte de la demo es la pila. Un programa calcula
`suma(n) = n + suma(n − 1)` de forma recursiva
([`minimos/programs/recursion.py`](../minimos/programs/recursion.py)). Cada
nivel deja 4 bytes en la pila: la dirección de vuelta del `CALL` y su propio
`n`, que guarda con `PUSH` porque la llamada de dentro usa el mismo registro.

```
  suma(100):
    [   2] la pila llega a la página 239 (0xEF00): el kernel le da el marco 2
    [ 259] la pila llega a la página 238 (0xEE00): el kernel le da el marco 3
    [ 713] termina con código 0
    imprimió: [5050]

  suma(300):
    [   2] la pila llega a la página 239 (0xEF00): el kernel le da el marco 2
    [ 259] la pila llega a la página 238 (0xEE00): el kernel le da el marco 3
    [ 516] la pila llega a la página 237 (0xED00): el kernel le da el marco 4
    [ 773] la pila llega a la página 236 (0xEC00): el kernel le da el marco 5
    [1030] termina con código -1 — fallo de página en pc=52 dirección 60414: la página no existe
    imprimió: []
```

Con n = 100 la pila usa 404 bytes y el kernel le da dos páginas, una cuando
hace falta cada una. Con n = 300 necesitaría 1204 bytes y solo caben 1024:
la escritura en 60414 (0xEBFE) cae fuera de la zona de la pila y el proceso
muere por desbordamiento.

## En un SO real…

En xv6 las páginas son de 4096 bytes (`PGSIZE` en
[`kernel/riscv.h`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/riscv.h))
y las direcciones virtuales tienen 39 bits útiles: es el esquema **Sv39** de
RISC-V (`SATP_SV39`). Con tantas direcciones, una tabla plana como la
nuestra no cabría en memoria, así que la tabla tiene **tres niveles**: cada
nivel usa 9 bits de la dirección para elegir una fila (la macro `PX`) y solo
existen las partes de la tabla que hacen falta. La función `walk()` de
[`kernel/vm.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/vm.c)
baja por los tres niveles hasta la fila de una página.

Los permisos son bits de la fila, también en `kernel/riscv.h`: `PTE_V`
(la fila es válida), `PTE_R`, `PTE_W` y `PTE_X` (leer, escribir, ejecutar) y
`PTE_U` (accesible en modo usuario). El hardware de RISC-V tiene además bits
de "usada" y "escrita" (A y D), aunque xv6 no los usa.

En `kernel/vm.c` están también:

- `mappages()`, que añade filas a una tabla, y `uvmcreate()`, que crea una
  tabla vacía para un proceso.
- `uvmalloc()` y `uvmdealloc()`, que hacen crecer y encoger la memoria de un
  proceso, página a página, como nuestro `map_pages_up_to`.
- `uvmcopy()`, que usa `kfork()`: reserva un marco por página con
  `kalloc()`, copia el contenido y copia los permisos (`PTE_FLAGS`). Es
  nuestro `copy_memory`.

El repartidor de marcos es
[`kernel/kalloc.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/kalloc.c):
`kalloc()` y `kfree()` sobre una lista enlazada de marcos libres. `kfree()`
llena el marco de basura (bytes a 1) antes de devolverlo, para que un fallo
que use memoria ya liberada se note enseguida.

`exec()`, en
[`kernel/exec.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/exec.c),
lee del fichero ELF qué permisos quiere cada trozo del programa y los
traduce con `flags2perm()`. Así el código queda sin `PTE_W`, como el nuestro.

`sys_sbrk()` está en
[`kernel/sysproc.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/sysproc.c).
En la versión actual de xv6 tiene dos modos, y la biblioteca de usuario
([`user/ulib.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/user/ulib.c))
ofrece una función para cada uno. `sbrk()` usa el modo `SBRK_EAGER`: llama a
`growproc()` (en `kernel/proc.c`), que reserva los marcos en el momento,
como el nuestro. `sbrklazy()` usa el modo **perezoso**: solo sube el tamaño
del proceso, `p->sz`, sin reservar nada. Cuando el programa toca por primera
vez una de esas páginas, salta un fallo de página; `usertrap()`, en
`kernel/trap.c`, ve que la dirección está por debajo de `p->sz` y llama a
`vmfault()`, que reserva el marco en ese momento y deja que el programa
siga. Un fallo de página no siempre es un error: a veces es la señal para
que el kernel haga su trabajo. Es la misma idea de nuestra pila, y en el
capítulo 5 la llevaremos más lejos.

La pila de xv6 es más sencilla que la nuestra. `exec()` reserva una página
de pila fija (`USERSTACK`, en
[`kernel/param.h`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/param.h))
justo encima del programa, y debajo deja una **página de guarda**: la
reserva con `uvmalloc()` y luego le quita el permiso de usuario con
`uvmclear()`. Si la pila se desborda, cae en la guarda, salta un fallo de
página y el proceso muere. Linux, en cambio, hace crecer la pila sola, como
MinimOS. En RISC-V el puntero de pila es un registro más, `sp` (el `x2`), y
la instrucción de llamada no usa la pila: deja la dirección de vuelta en el
registro `ra`, y es la función llamada la que la guarda en la pila si va a
llamar a otras.

Las CPU reales no recorren la tabla en cada acceso, porque sería muy lento:
guardan las traducciones recientes en una pequeña memoria, la **TLB**. Cuando
el kernel cambia una tabla, tiene que vaciarla (en RISC-V, con la
instrucción `sfence.vma`). MinimOS no tiene TLB: nuestra MMU siempre mira la
tabla.

## Ejercicios

- **Cámbialo** · [Que sbrk también sepa encoger](../exercises/cap04_cambialo_encoger/enunciado.md):
  acepta cantidades negativas y devuelve las páginas que sobran.
- **Rómpelo** · [Un fork que comparte en vez de copiar](../exercises/cap04_rompelo_compartir/enunciado.md):
  haz que el hijo use los marcos del padre y predice qué se rompe.

---

[← Anterior](03-llamadas-al-sistema.md) · [Índice](README.md) · [Siguiente →](05-memoria-virtual.md)
