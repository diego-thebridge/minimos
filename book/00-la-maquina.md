# Capítulo 0 · La máquina

> **Código de este capítulo:** [`minimos/machine/`](../minimos/machine/)
> **Demo:** `python -m minimos run 0`
> **Lectura complementaria:** OSTEP, capítulos 2 ("Introduction") y 6 ("Limited Direct Execution").

## La idea

Antes de hablar de sistemas operativos hay que saber sobre qué trabajan. Un
sistema operativo no es magia: es un programa más, que corre en el mismo
ordenador que tus programas. Lo que lo hace especial es que el hardware le da
unos privilegios que los demás programas no tienen.

Nuestro ordenador simulado tiene cinco piezas.

**La CPU** ejecuta instrucciones, una detrás de otra. Tiene unos pocos
registros (cajitas donde guarda números mientras trabaja) y un **contador de
programa** (pc), que dice en qué dirección de memoria está la siguiente
instrucción. Su vida entera es un bucle de tres pasos: leer la instrucción a
la que apunta el pc, entender qué pide y hacerlo.

**La memoria (RAM)** es una fila muy larga de bytes, numerados desde 0. Ese
número es la **dirección** de cada byte. En la RAM conviven el código de los
programas y sus datos; la CPU no distingue unos de otros, solo sigue al pc.

**El reloj** interrumpe a la CPU cada cierto tiempo. Da igual lo que esté
haciendo el programa: cuando llega la interrupción, la CPU deja lo que hace y
salta al sistema operativo. Esto parece un detalle, pero es la pieza que
permite al sistema operativo mandar. Sin reloj, un programa con un bucle
infinito se quedaría con la CPU para siempre.

**La MMU** (unidad de gestión de memoria) se pone entre la CPU y la RAM y
traduce direcciones. El programa usa direcciones "virtuales" y la MMU las
convierte en direcciones "físicas" de la RAM, siguiendo una tabla que prepara
el sistema operativo. Gracias a eso cada programa puede creer que su memoria
empieza en la dirección 0, aunque en la RAM esté en otro sitio. En este
capítulo apenas la usamos; el capítulo 4 está dedicado a ella.

**El disco** guarda datos aunque se apague la máquina. Se lee y se escribe
por bloques de tamaño fijo, nunca byte a byte. Lo usaremos en el capítulo 7.

### Modo usuario y modo kernel

La CPU tiene un **bit de modo**. En **modo kernel** puede hacerlo todo. En
**modo usuario** hay cosas prohibidas: por ejemplo, la instrucción `HALT`, que
apaga la CPU. Si un programa en modo usuario intenta algo prohibido, la CPU no
lo hace: salta una **trampa**.

Una trampa es el mecanismo por el que la CPU deja de ejecutar el programa,
cambia a modo kernel y le pasa el control al sistema operativo. Hay tres
motivos para que salte:

1. **Una interrupción**: algo de fuera del programa pide atención. En nuestra
   máquina, el reloj.
2. **Una llamada al sistema**: el programa pide un servicio a propósito, con
   la instrucción `SYSCALL`.
3. **Una excepción**: el programa ha hecho algo que no puede hacer, como
   ejecutar una instrucción prohibida o usar una dirección que no tiene
   traducción.

Las tres terminan igual: CPU en modo kernel y el sistema operativo al mando.
Este es el truco central de todo el libro. **El programa de usuario corre
directamente en la CPU, a toda velocidad, pero el hardware garantiza que el
sistema operativo recupera el control cuando hace falta.** OSTEP lo llama
*limited direct execution*: ejecución directa, pero limitada.

### Determinismo

Un sistema operativo real es difícil de estudiar porque nunca hace lo mismo
dos veces: las interrupciones llegan en momentos que dependen de la
temperatura del procesador, de la red o del ratón. En MinimOS, el reloj no
mira la hora: cuenta instrucciones. Si queremos algo de variación, sale de un
generador aleatorio con **semilla**. La misma semilla produce siempre la misma
ejecución, instrucción por instrucción. Eso nos permitirá, en el capítulo 6,
repetir una condición de carrera tantas veces como queramos.

## Recorrido por el código

### El juego de instrucciones

Nuestra CPU entiende 13 instrucciones, definidas en la clase `Opcode` de
[`minimos/machine/instructions.py`](../minimos/machine/instructions.py).
Todas ocupan 4 bytes: el primero dice qué instrucción es y los otros tres
llevan los operandos. Las funciones `encode_instruction` y
`decode_instruction` del mismo fichero pasan de instrucción a bytes y al
revés.

| Instrucción | Qué hace |
|-------------|----------|
| `LOADI r1, 5` | r1 = 5 |
| `LOAD r1, [r2]` | r1 = lo que hay en memoria en la dirección r2 |
| `STORE r1, [r2]` | guarda r1 en memoria, en la dirección r2 |
| `MOV r1, r2` | r1 = r2 |
| `ADD r1, r2` / `SUB r1, r2` | r1 = r1 + r2 / r1 = r1 − r2 |
| `ADDI r1, -1` | r1 = r1 + (−1) |
| `JMP destino` | salta a destino |
| `JZ r1, destino` / `JNZ r1, destino` | salta si r1 es / no es 0 |
| `SYSCALL` | llamada al sistema (trampa) |
| `HALT` | apaga la CPU (prohibida en modo usuario) |
| `NOP` | no hace nada |

Hay cuatro registros, `r0` a `r3`, de 16 bits cada uno: guardan números del 0
al 65535. Si una suma se pasa, da la vuelta (65535 + 1 = 0). Por eso
`ADDI r1, -1` funciona: −1 se guarda como 65535, y sumar 65535 es lo mismo
que restar 1.

### Escribir programas

Escribir bytes a mano sería un tormento, así que hay un ensamblador:
`assemble` en [`minimos/programs/assembler.py`](../minimos/programs/assembler.py)
convierte texto en bytes. Permite comentarios con `;` y **etiquetas**,
nombres para direcciones a las que luego se salta. Este es el programa de la
demo, de [`minimos/programs/sum_numbers.py`](../minimos/programs/sum_numbers.py):

```
    LOADI r1, 5            ; r1 = n, el número que vamos a sumar
    LOADI r2, 0            ; r2 = total acumulado
bucle:
    ADD r2, r1             ; total = total + r1
    ADDI r1, -1            ; r1 = r1 - 1
    JNZ r1, bucle          ; mientras r1 no sea 0, repetimos
    LOADI r3, 128          ; r3 = dirección donde guardar el total
    STORE r2, [r3]         ; memoria[r3] = total
    HALT                   ; prohibido en modo usuario: trampa
```

### La CPU

La clase `CentralProcessingUnit` de
[`minimos/machine/cpu.py`](../minimos/machine/cpu.py) guarda los registros,
el pc y el modo. Su método `step` es el ciclo de instrucción completo:

1. `fetch_and_decode` lee 4 bytes a partir del pc y los decodifica.
2. Si la instrucción está prohibida en el modo actual, devuelve una trampa de
   instrucción ilegal sin ejecutarla.
3. Si es `SYSCALL`, devuelve una trampa de llamada al sistema.
4. Si no, `execute` aplica su efecto y avanza el pc.

Fíjate en que **todo** acceso a memoria pasa por `read_virtual_byte` y
`write_virtual_byte`, que piden la traducción a la MMU. La CPU nunca toca la
RAM con una dirección sin traducir.

Cuando salta una trampa, el pc se queda apuntando a la instrucción que la
provocó. En una llamada al sistema, eso significa que apunta a la propia
`SYSCALL`. Avanzar a la siguiente es trabajo del sistema operativo; lo veremos
en el capítulo 1.

### La memoria, la MMU, el reloj y el disco

- `PhysicalMemory` en [`minimos/machine/memory.py`](../minimos/machine/memory.py)
  es un `bytearray` con métodos para leer y escribir.
- `MemoryManagementUnit.translate` en
  [`minimos/machine/mmu.py`](../minimos/machine/mmu.py) parte la dirección en
  número de página y desplazamiento, busca la página en la tabla y, si no la
  encuentra, lanza `PageFault`. Si no hay tabla, deja la dirección tal cual.
- `Clock.tick` en [`minimos/machine/clock.py`](../minimos/machine/clock.py)
  se llama tras cada instrucción y dice si toca interrumpir. Si tiene
  variación (`jitter`), la saca de un `random.Random` creado con la semilla.
- `Disk` en [`minimos/machine/disk.py`](../minimos/machine/disk.py) es un
  fichero del ordenador anfitrión dividido en bloques de 256 bytes.

Los tipos de trampa están en `TrapKind`, en
[`minimos/machine/traps.py`](../minimos/machine/traps.py).

### La máquina completa y la frontera con el kernel

La clase `Machine` de [`minimos/machine/machine.py`](../minimos/machine/machine.py)
junta las piezas. Es la **única puerta** del sistema operativo al hardware:
el kernel solo usa sus métodos públicos, como `read_context`,
`write_context`, `set_page_table`, `write_physical`, `set_timer_interval`,
`return_to_user` y `halt`. Todos ellos comprueban que la CPU está en modo
kernel; si un programa de usuario pudiera llamarlos, el modo kernel no
serviría de nada.

El test [`tests/test_kernel_machine_boundary.py`](../tests/test_kernel_machine_boundary.py)
vigila esta frontera: falla si algún fichero de `minimos/kernel/` importa
piezas internas de la máquina o toca atributos privados.

Hay una diferencia con un ordenador real que conviene tener clara desde ya.
En una máquina de verdad, el sistema operativo también son instrucciones que
ejecuta la CPU. En MinimOS el kernel está escrito en Python. Cuando salta una
trampa, `Machine._deliver_trap` pone la CPU en modo kernel y llama a una
función Python del kernel, el **manejador de trampas**. Mientras esa función
trabaja, la CPU simulada está quieta. Cuando termina, el kernel llama a
`return_to_user()` y la CPU sigue ejecutando instrucciones de usuario. Lo que
se pierde con este atajo es poco (no veremos al kernel ejecutarse instrucción
a instrucción) y lo que se gana es mucho: el kernel se lee como Python normal.

El bucle principal es `Machine.step`: ejecuta una instrucción, avisa al reloj
y, si salta una trampa, la entrega al manejador. `Machine.run` repite `step`
hasta que el kernel apaga la máquina.

## Ejecútalo

```
python -m minimos run 0
```

La demo carga el programa de la suma en la RAM, baja a modo usuario y lo
ejecuta instrucción a instrucción. Cada línea enseña la instrucción y el
estado de la CPU justo después. Como no hay sistema operativo, el manejador
de trampas es una función mínima escrita en la propia demo,
[`minimos/demos/chapter_00_machine.py`](../minimos/demos/chapter_00_machine.py).

Qué observar:

- **El bucle.** El pc va de 8 a 16 y vuelve a 8. `r1` baja de 5 a 0 y `r2`
  acumula 5, 9, 12, 14 y 15.
- **La interrupción del reloj.** Tras la instrucción 12 salta una trampa
  aunque el programa no ha hecho nada especial. La CPU pasa a modo kernel, el
  manejador devuelve el control y el programa sigue como si nada: sus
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
  escribe un programa que multiplique usando solo sumas.
- **Rómpelo** · [Provoca las trampas](../exercises/cap00_rompelo_trampas/enunciado.md):
  escribe programas que hagan saltar a propósito una llamada al sistema, una
  instrucción ilegal por ejecutar datos y un fallo de página.
