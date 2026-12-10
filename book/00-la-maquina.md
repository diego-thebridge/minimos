# Capítulo 0 · Qué es un sistema operativo

> **Demo:** `python -m minimos run 0`
> **Código de este capítulo:** [`minimos/machine/`](../minimos/machine/)
> **Lectura complementaria:** OSTEP, capítulo 2 ("Introduction to Operating Systems").

Este capítulo es la puerta de entrada. Explica qué es un sistema operativo,
qué problemas resuelve y cómo está montado este libro. Después presenta la
máquina simulada sobre la que vamos a construir el nuestro. No hace falta
saber nada de sistemas operativos para seguirlo, solo un poco de Python.

## La idea

### Un programa que manda sobre los demás

Ahora mismo, en tu ordenador, hay decenas de programas abiertos: el
navegador, la música, el editor, el correo... Todos usan la misma CPU, la
misma memoria y el mismo disco. Y aun así no se pisan. El navegador no borra
los ficheros del editor, la música no se corta porque el correo esté
descargando, y si un programa se cuelga, los demás siguen.

Eso no pasa solo. Detrás hay un programa especial que hace de árbitro: el
**sistema operativo**. Su parte central, la que siempre está en marcha, se
llama **kernel** (núcleo).

![Los programas no tocan el hardware directamente: el sistema operativo hace de intermediario](figuras/capas.svg)

Una forma de imaginarlo es como el conserje de un edificio de oficinas. Los
programas son las empresas inquilinas. Ninguna tiene llave de la sala de
máquinas: si necesitan algo (más espacio, usar la sala de reuniones, guardar
algo en el archivo), se lo piden al conserje. El conserje reparte lo que hay,
decide quién va primero y se asegura de que nadie entre en la oficina de
otro.

### Las tres grandes tareas

El libro *Operating Systems: Three Easy Pieces* (OSTEP), que nos sirve de
guía, resume el trabajo de un sistema operativo en tres ideas. Cada una
ocupa unos cuantos capítulos de este libro:

![Mapa del libro: virtualizar, concurrencia y persistencia](figuras/mapa-del-libro.svg)

1. **Virtualizar.** Hay una sola CPU y una sola memoria, pero cada programa
   cree que las tiene para él solo. El sistema operativo reparte la CPU por
   turnos tan cortos que no se notan (capítulos 1 a 3) y da a cada programa
   una memoria propia que en realidad es un trocito de la de verdad
   (capítulos 4 y 5).
2. **Concurrencia.** Cuando varias cosas pasan a la vez, pueden estropearse
   unas a otras de formas muy difíciles de ver. El capítulo 6 enseña el
   problema y cómo se evita.
3. **Persistencia.** La memoria se borra al apagar el ordenador; el disco no.
   El sistema de ficheros (capítulo 7) organiza el disco para que los datos
   sobrevivan.

El capítulo 8 lo junta todo en una **shell**, el programa donde escribes
órdenes y el sistema las ejecuta.

### Cómo está hecho este libro

Aprender con un sistema operativo real es duro: está escrito en C, habla
directamente con el hardware y no se deja observar con calma. Por eso aquí
trabajamos en dos capas.

- **Capa 1, MinimOS.** Un ordenador entero simulado en Python, con su
  sistema operativo. Es pequeño, se lee de un tirón y se puede parar,
  inspeccionar y romper. Todo lo que pasa en él es reproducible.
- **Capa 2, xv6.** Un sistema operativo real y didáctico del MIT, escrito en
  C. No lo construimos, pero al final de cada capítulo el apartado
  **"En un SO real…"** cuenta cómo resuelve xv6 lo mismo y enlaza a su código.

Cada capítulo sigue el mismo orden:

| Apartado | Qué encontrarás |
|----------|-----------------|
| **La idea** | El problema y su solución, explicados sin código. |
| **Recorrido por el código** | Dónde está cada cosa en MinimOS, por fichero y nombre de función. |
| **Ejecútalo** | Una demo de un solo comando y qué mirar en ella. |
| **En un SO real…** | Qué hace el hardware de verdad y dónde está en xv6. |
| **Ejercicios** | Uno para cambiar algo y otro para romperlo a propósito. |

Para ejecutar las demos solo necesitas Python 3.12 o posterior. Desde la
carpeta del proyecto:

```
python -m minimos list       # qué capítulos tienen demo
python -m minimos run 0      # la de este capítulo
```

### La máquina

Antes de construir un sistema operativo hay que conocer la máquina sobre la
que va a correr. La nuestra tiene cinco piezas:

![La máquina simulada: CPU, reloj, MMU, RAM y disco](figuras/la-maquina.svg)

#### La CPU

La CPU es la que trabaja: ejecuta **instrucciones**, órdenes muy simples
como "suma estos dos números" o "salta a tal sitio". Guarda los números con
los que está trabajando en cuatro **registros** (`r0` a `r3`) y lleva la
cuenta de por dónde va en el **contador de programa** (pc).

Su vida entera es este bucle:

![El ciclo de la CPU: leer, entender, hacer](figuras/ciclo-cpu.svg)

Nuestra CPU entiende 13 instrucciones (en los capítulos 4 y 6 llegarán cinco
más).
Para seguir el libro basta con
reconocerlas al verlas; si quieres la lista completa y cómo se escribe un
programa, está en el [apéndice A](apendice-a-instrucciones.md).

#### La memoria

La memoria (RAM) es una fila muy larga de bytes, numerados desde 0. Ese
número es la **dirección** de cada byte. En la memoria conviven el código de
los programas y sus datos, mezclados. La CPU no distingue unos de otros: lee
como instrucción lo que haya donde apunte el pc.

#### La MMU

La MMU (unidad de gestión de memoria) se pone entre la CPU y la RAM y
**traduce direcciones**. El programa usa direcciones "virtuales" y la MMU las
convierte en direcciones "físicas" de la RAM, siguiendo una tabla que prepara
el sistema operativo. Gracias a ella cada programa cree que su memoria
empieza en la dirección 0, aunque en la RAM esté en otro sitio. En este
capítulo casi no la usamos; el capítulo 4 está dedicado a ella.

#### El reloj

El reloj interrumpe a la CPU cada cierto tiempo. Da igual lo que esté
haciendo el programa: cuando llega la interrupción, la CPU deja lo que hace y
salta al sistema operativo. Parece un detalle, pero es la pieza que permite
al sistema operativo mandar. Sin reloj, un programa con un bucle infinito se
quedaría con la CPU para siempre.

#### El disco

El disco guarda datos aunque se apague la máquina. Se lee y se escribe por
**bloques** de tamaño fijo, nunca byte a byte. Lo usaremos en el capítulo 7.

### Trampas e interrupciones

Volvamos al conserje. Si cualquier programa pudiera hacer lo que quisiera
con el hardware, el conserje no serviría de nada. Por eso la CPU tiene un
**bit de modo**:

- En **modo kernel** se puede hacer todo. Es el modo del sistema operativo.
- En **modo usuario** hay cosas prohibidas, como la instrucción `HALT`, que
  apaga la CPU. Es el modo de los programas normales.

¿Y cómo pasa el control del programa al sistema operativo? Con una
**trampa**: la CPU deja de ejecutar el programa, cambia a modo kernel y salta
al código del sistema operativo. Hay tres motivos para que salte una:

1. **Una interrupción**: algo de fuera pide atención. En nuestra máquina, el
   reloj.
2. **Una llamada al sistema**: el programa pide un servicio a propósito, con
   la instrucción `SYSCALL`. Es el "por favor, conserje".
3. **Una excepción**: el programa ha hecho algo que no puede hacer, como
   ejecutar una instrucción prohibida o usar una dirección que no existe.

![Una trampa: el programa se detiene, decide el kernel y luego sigue un programa](figuras/trampa.svg)

Las tres acaban igual: CPU en modo kernel y el sistema operativo al mando.
Cuando termina, el sistema operativo vuelve a modo usuario y deja seguir a un
programa, que no tiene por qué ser el mismo.

Este es el truco central de todo el libro. **Los programas corren
directamente en la CPU, a toda velocidad, pero el hardware garantiza que el
sistema operativo recupera el control cuando hace falta.** OSTEP lo llama
*limited direct execution*: ejecución directa, pero limitada.

### Determinismo

Un sistema operativo real nunca hace lo mismo dos veces: las interrupciones
llegan en momentos que dependen del ratón, de la red o de la temperatura del
procesador. Eso hace que algunos errores aparezcan una vez de cada mil.

En MinimOS el reloj no mira la hora: cuenta instrucciones. Si queremos algo
de variación, sale de un generador aleatorio con **semilla**, y la misma
semilla produce siempre la misma ejecución, instrucción por instrucción. En
el capítulo 6 eso nos permitirá repetir un error de concurrencia tantas veces
como queramos, algo casi imposible en un ordenador de verdad.

## Recorrido por el código

Cada pieza de la máquina tiene su fichero en
[`minimos/machine/`](../minimos/machine/):

| Pieza | Fichero | Qué mirar |
|-------|---------|-----------|
| CPU | [`cpu.py`](../minimos/machine/cpu.py) | `CentralProcessingUnit.step`: el ciclo leer, entender, hacer |
| Instrucciones | [`instructions.py`](../minimos/machine/instructions.py) | `Opcode`: las instrucciones |
| Memoria | [`memory.py`](../minimos/machine/memory.py) | `PhysicalMemory`: un `bytearray` |
| MMU | [`mmu.py`](../minimos/machine/mmu.py) | `MemoryManagementUnit.translate` |
| Reloj | [`clock.py`](../minimos/machine/clock.py) | `Clock.tick`: ¿toca interrumpir? |
| Disco | [`disk.py`](../minimos/machine/disk.py) | `Disk.read_block` y `Disk.write_block` |
| Trampas | [`traps.py`](../minimos/machine/traps.py) | `TrapKind`: los motivos de una trampa |
| Todo junto | [`machine.py`](../minimos/machine/machine.py) | `Machine.step` y `Machine.run` |

Merece la pena leer `CentralProcessingUnit.step` entero, porque es corto y
es exactamente el dibujo del ciclo: `fetch_and_decode` lee y entiende, y
`execute` hace. Antes de ejecutar comprueba dos cosas, y si alguna se cumple
devuelve una trampa en vez de ejecutar: que la instrucción no esté prohibida
en el modo actual, y que no sea `SYSCALL`. Cuando salta una trampa, el pc se
queda apuntando a la instrucción que la provocó.

Fíjate también en que **todo** acceso a memoria de la CPU pasa por
`read_virtual_byte` y `write_virtual_byte`, que piden la traducción a la
MMU. La CPU nunca toca la RAM con una dirección sin traducir.

### La máquina completa

La clase `Machine` de [`minimos/machine/machine.py`](../minimos/machine/machine.py)
junta las piezas y es la **única puerta** del sistema operativo al hardware.
El kernel solo puede usar sus métodos públicos: `read_context`,
`write_context`, `set_page_table`, `write_physical`, `set_timer_interval`,
`return_to_user`, `halt` y algunos más. Todos comprueban que la CPU está en
modo kernel; si un programa de usuario pudiera llamarlos, el modo kernel no
serviría de nada. El test
[`tests/test_kernel_machine_boundary.py`](../tests/test_kernel_machine_boundary.py)
vigila que el kernel no se salte esta puerta.

Una diferencia con un ordenador real conviene tenerla clara desde ya. En una
máquina de verdad, el sistema operativo también son instrucciones que
ejecuta la CPU. En MinimOS el kernel está escrito en Python. Cuando salta una
trampa, la máquina pone la CPU en modo kernel y llama a una función Python
del kernel, el **manejador de trampas**. Mientras esa función trabaja, la
CPU simulada está quieta. Cuando termina, el kernel llama a
`return_to_user()` y la CPU sigue con instrucciones de usuario. Perdemos poco
(no veremos al kernel ejecutarse instrucción a instrucción) y ganamos mucho:
el kernel se lee como Python normal.

## Ejecútalo

```
python -m minimos run 0
```

La demo hace algo que normalmente nunca verás: pone un programa a correr
**sin sistema operativo**. Lo carga en la RAM, baja a modo usuario y lo
sigue instrucción a instrucción. El programa suma 1 + 2 + 3 + 4 + 5, guarda el
resultado en la memoria y, al final, intenta apagar la máquina con `HALT`.
En lugar del kernel hay una función mínima que atiende las trampas, escrita
en la propia demo
([`minimos/demos/chapter_00_machine.py`](../minimos/demos/chapter_00_machine.py)).

Así empieza la salida:

```
  nº   instrucción          estado de la CPU DESPUÉS de ejecutarla
   1   LOADI r1, 5          pc=   4  r0=    0  r1=    5  r2=    0  r3=    0  modo=usuario
   2   LOADI r2, 0          pc=   8  r0=    0  r1=    5  r2=    0  r3=    0  modo=usuario
   3   ADD r2, r1           pc=  12  r0=    0  r1=    5  r2=    5  r3=    0  modo=usuario
   4   ADDI r1, -1          pc=  16  r0=    0  r1=    4  r2=    5  r3=    0  modo=usuario
   5   JNZ r1, 8            pc=   8  r0=    0  r1=    4  r2=    5  r3=    0  modo=usuario
```

Cada fila es una vuelta del ciclo de la CPU. Lee la columna `pc`: avanza de
4 en 4, porque cada instrucción ocupa 4 bytes, hasta que `JNZ` la hace volver
a 8. Así se ve un bucle desde dentro.

Qué más observar:

- **La suma.** `r1` baja de 5 a 0 y `r2` va acumulando 5, 9, 12, 14 y 15.
- **La interrupción del reloj.** Tras la instrucción 12 aparece una trampa
  aunque el programa no ha hecho nada especial:

  ```
    12   ADD r2, r1           pc=  12  r0=    0  r1=    2  r2=   14  r3=    0  modo=usuario

     *** TRAMPA: interrupción de reloj en pc=12 ***
     La CPU está ahora en modo kernel.
  ```

  El manejador devuelve el control y el programa sigue como si nada: sus
  registros no han cambiado.
- **La instrucción prohibida.** Al llegar a `HALT`, la CPU no se apaga. Salta
  una trampa de instrucción ilegal y es el manejador quien decide apagar la
  máquina. Antes mira la RAM: en la dirección 128 está el 15 que guardó el
  programa.

## En un SO real…

Las máquinas de verdad tienen las mismas piezas, con más detalle. xv6 corre
sobre RISC-V, un juego de instrucciones real y abierto, emulado por QEMU.

- **Modos.** RISC-V tiene tres niveles de privilegio: *machine*, *supervisor*
  y *user*. xv6 arranca en modo máquina en la función `start()` de
  [`kernel/start.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/start.c),
  configura unas cuantas cosas y baja a modo supervisor, que es donde vive el
  kernel. Los programas corren en modo usuario. Lo que nosotros llamamos
  "modo kernel" equivale a su modo supervisor.
- **Bajar a modo usuario.** Nuestro `return_to_user()` es la instrucción
  `sret` de RISC-V, que xv6 ejecuta al final de `userret` en
  [`kernel/trampoline.S`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/trampoline.S).
  Antes, la función `prepare_return()` de
  [`kernel/trap.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/trap.c)
  deja preparados el modo de destino y el pc de vuelta en registros
  especiales (`sstatus` y `sepc`).
- **Trampas.** Nuestro `set_trap_handler` equivale a escribir en el registro
  `stvec` la dirección del código que atiende las trampas. En xv6, una trampa
  desde modo usuario entra por `uservec` (en `kernel/trampoline.S`), que
  guarda los registros del programa, y sigue en `usertrap()` (en
  `kernel/trap.c`), que mira el registro `scause` para saber el motivo. El
  valor 8 es una llamada al sistema (la instrucción `ecall`, nuestra
  `SYSCALL`).
- **Reloj.** `timerinit()`, en `kernel/start.c`, pide la primera
  interrupción de reloj, y `clockintr()`, en `kernel/trap.c`, programa la
  siguiente para dentro de 1.000.000 de ciclos, que según su comentario es
  más o menos una décima de segundo. Nuestro reloj cuenta instrucciones en vez
  de ciclos, pero la idea es la misma.
- **Páginas.** Nuestras páginas miden 256 bytes para que se puedan ver en
  pantalla. Las de xv6 miden 4096 (`PGSIZE` en
  [`kernel/riscv.h`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/riscv.h)).
  `start()` arranca con la paginación apagada (`w_satp(0)`), igual que
  nuestra MMU sin tabla.

Una diferencia importante: una máquina real no es determinista. Si ejecutas
xv6 dos veces, las interrupciones caerán en instrucciones distintas.

## Ejercicios

- **Cámbialo** · [Multiplicar sumando](../exercises/cap00_cambialo_multiplicar/enunciado.md):
  escribe un programa que multiplique usando solo sumas. El
  [apéndice A](apendice-a-instrucciones.md) te dice todo lo que necesitas.
- **Rómpelo** · [Provoca las trampas](../exercises/cap00_rompelo_trampas/enunciado.md):
  escribe programas que hagan saltar a propósito una llamada al sistema, una
  instrucción ilegal por ejecutar datos y un fallo de página.

---

[Índice](README.md) · [Siguiente →](01-procesos.md)
