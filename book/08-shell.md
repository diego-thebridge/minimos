# Capítulo 8 · La shell: todo junto

> **Demo:** `python -m minimos run 8` (o `python -m minimos run 8 --interactivo` para escribir tú las órdenes)
> **Código de este capítulo:** [`minimos/programs/shell.py`](../minimos/programs/shell.py)
> y [`minimos/demos/chapter_08_shell.py`](../minimos/demos/chapter_08_shell.py)
> **Lectura complementaria:** OSTEP, capítulo 5 ("Process API"), sección sobre la shell.

## La idea

Una **shell** es el programa que lee lo que escribes y lo ejecuta. Parece
una parte importante del sistema operativo, y lo es para quien lo usa, pero
para el kernel es un programa más: corre en modo usuario y solo puede hacer
lo que hacen todos, pedir cosas con llamadas al sistema. No tiene ningún
privilegio especial.

Eso la convierte en un buen final para el libro. Para que la shell funcione
hace falta, a la vez, casi todo lo que hemos construido.

### El bucle de la shell

La shell de MinimOS repite siempre lo mismo:

![El bucle de la shell: escribir el indicador, leer una línea, fork, el hijo hace exec y el padre espera](figuras/shell.svg)

1. Escribe el indicador `$ ` con `write(1, ...)`.
2. Lee una línea del teclado con `read(0, ...)`.
3. Hace `fork()`. El hijo hace `exec(línea)` y se convierte en el programa
   pedido. Si `exec` falla, el hijo escribe "sh: no existe la orden" y
   termina.
4. El padre hace `wait()`, duerme hasta que el hijo termine y vuelve al
   paso 1.

¿Por qué `fork` y luego `exec`, y no algo como "ejecuta este programa"
directamente? Porque `exec` **sustituye** al proceso que lo llama. Si la
shell hiciera `exec("ls")`, dejaría de ser la shell: se convertiría en `ls`
y, al terminar `ls`, no quedaría nadie para leer la siguiente orden. Por eso
primero se copia a sí misma y es la copia la que se transforma.

La separación tiene otra ventaja, que aprovechan todas las shells de Unix:
entre el `fork` y el `exec`, el hijo todavía es código de la shell, y puede
preparar cosas para el programa que va a ejecutar. Lo verás en "En un SO
real…".

### Lo que pasa por debajo de una orden

Cuando escribes `cat /LEEME` y pulsas Intro, intervienen todos los
capítulos:

- **La máquina (capítulo 0):** cada instrucción de la shell y de `cat` pasa
  por el ciclo de la CPU; cada `SYSCALL` es una trampa.
- **Procesos (capítulo 1):** el hijo es un proceso nuevo, con su ficha en la
  tabla de procesos y su contexto guardado cada vez que deja la CPU.
- **Planificación (capítulo 2):** el reloj sigue interrumpiendo, y el
  planificador decide quién corre. Mientras el padre duerme en `wait`, no
  compite por la CPU.
- **Llamadas al sistema (capítulo 3):** `fork`, `exec`, `wait`, `exit`,
  `read` y `write`.
- **Memoria (capítulos 4 y 5):** `fork` copia la memoria de la shell en
  marcos nuevos; `exec` la tira y carga la de `cat`, con el código de solo
  lectura.
- **Ficheros (capítulo 7):** el programa `cat` lee `/LEEME` del disco,
  recorriendo directorios e inodos, a través de la caché de bloques. Su
  salida va al descriptor 1, que heredó de la shell en el `fork` y que es la
  consola.

Al final de la demo, una línea resume lo que ha costado una sesión corta:
nueve procesos, cien llamadas al sistema, más de quinientas instrucciones.

### Las órdenes

Las órdenes no son parte de la shell: son los programas del capítulo 7,
guardados en el catálogo de `exec` ([`minimos/programs/utilities.py`](../minimos/programs/utilities.py)):

| Orden | Qué hace |
|-------|----------|
| `ls [ruta]` | lista un directorio (la raíz si no se dice cuál) |
| `cat ruta` | enseña un fichero |
| `echo texto` | escribe el texto |
| `mkdir ruta` | crea un directorio |
| `escribe ruta` | guarda en el fichero las líneas que escribas, hasta una línea vacía |

Añadir una orden nueva es escribir un programa y meterlo en el catálogo. La
shell no cambia.

Una diferencia con Unix: en MinimOS los programas están en un catálogo del
kernel, no en el disco. En xv6, `ls` es el fichero `/ls`, y `exec` lo lee
del sistema de ficheros.

## Recorrido por el código

### La shell

[`minimos/programs/shell.py`](../minimos/programs/shell.py) tiene la shell en
ensamblador, en cuatro trozos que `make_shell_source` pega en orden:

- `PROMPT_SOURCE`: la etiqueta `indicador` y el `write` del `$ `.
- `READ_LINE_SOURCE`: el `read(0, ...)`. Si devuelve 0, no hay más que leer y
  salta a `salir`. Si no, pone un byte 0 detrás de lo leído, porque `exec`
  necesita saber dónde acaba el texto y `read` no lo marca. Si solo se leyó
  un byte (el salto de línea), la línea está vacía y vuelve al indicador.
- `BUILTINS_SOURCE`: vacío. Es el sitio de las órdenes internas, como la
  `exit` del ejercicio "cámbialo".
- `RUN_COMMAND_SOURCE`: el `fork`, el `exec` del hijo y el `wait` del padre.

La shell no separa la orden de sus argumentos: le pasa a `exec` la línea
entera, y es `exec` (en [`minimos/kernel/syscalls_process.py`](../minimos/kernel/syscalls_process.py),
capítulo 3) quien separa el nombre del programa del resto. Hacerlo en
ensamblador sería muy trabajoso, porque nuestra CPU no tiene instrucciones
para leer un byte suelto.

### Arrancar el sistema

[`minimos/demos/chapter_08_shell.py`](../minimos/demos/chapter_08_shell.py)
tiene `boot_shell`, que hace lo que haría el arranque de un sistema de
verdad: crea la máquina con su disco, formatea el sistema de ficheros y deja
un fichero de bienvenida, `/LEEME` (`prepare_disk`), crea el kernel, instala
los programas y lanza la shell como primer proceso.

En la demo normal, lo que "se teclea" es la lista `SCRIPTED_SESSION`, para
que la salida sea siempre la misma. Con `--interactivo`, la consola lee del
teclado de verdad
([`minimos/kernel/console.py`](../minimos/kernel/console.py), opción
`read_from_keyboard`).

## Ejecútalo

```
python -m minimos run 8
```

La sesión preparada:

```
  $ ls
  .
  ..
  LEEME
  $ cat /LEEME
  Bienvenido a MinimOS.
  Programas: cat echo escribe ls mkdir
  $ mkdir /tmp
  $ escribe /tmp/lista.txt
  pan
  leche

  $ cat /tmp/lista.txt
  pan
  leche
  $
  $ ls /tmp
  .
  ..
  lista.txt
  $ echo hola, mundo
  hola, mundo
  $ rm /tmp/lista.txt
  sh: no existe la orden
  $
```

Fíjate en la línea vacía después de `cat /tmp/lista.txt`: la shell
simplemente vuelve a escribir el indicador. Y en `rm`: no existe ese
programa, así que `exec` falla y el hijo lo dice. (Si resuelves el ejercicio
"cámbialo" del capítulo 7, tendrás la llamada `unlink` para escribirlo.)

Ahora prueba tú:

```
python -m minimos run 8 --interactivo
```

Escribe órdenes y termina con Ctrl+D. Cada vez que arranca, el disco está
recién formateado.

## En un SO real…

La shell de xv6 es
[`user/sh.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/user/sh.c).
Su `main()` es nuestro bucle: `getcmd()` escribe `$ ` y lee una línea;
después `fork1()` (un `fork` que se rinde si falla), el hijo ejecuta la
orden con `runcmd()` y el padre hace `wait(0)`. Antes de hacer `fork`,
`main()` mira si la línea es `cd`: es una orden interna, porque cambiar de
directorio en un hijo no serviría de nada a la shell. Es el mismo motivo por
el que `exit` tiene que ser interna, como verás en el ejercicio.

La shell de xv6 sí analiza la línea, con `parsecmd()`, y la convierte en un
árbol de órdenes: `execcmd` (una orden normal), `redircmd` (con `<` o `>`),
`pipecmd` (con `|`), `listcmd` (con `;`) y `backcmd` (con `&`, sin
esperar). Aquí se ve por qué `fork` y `exec` van separados:

- **Redirigir la salida**, `echo hola > f`: el hijo, antes del `exec`, hace
  `close(1)` y luego `open("f", ...)`. Como `open` usa siempre el descriptor
  libre más bajo, el fichero queda en el 1. Cuando `echo` escriba en el 1,
  escribirá en el fichero sin saberlo. Es la regla de la "casilla libre más
  baja" del capítulo 7.
- **Tuberías**, `ls | cat`: la shell crea una tubería con `pipe()` y dos
  hijos. Uno pone el extremo de escritura en su descriptor 1 (con `close` y
  `dup`) y hace `exec("ls")`; el otro pone el de lectura en su 0 y hace
  `exec("cat")`. La shell espera a los dos.

Los programas `ls`, `cat`, `echo`, `mkdir`, `rm`... son ficheros de
[`user/`](https://github.com/mit-pdos/xv6-riscv/tree/riscv/user), compilados
y copiados al disco al construir xv6.

¿Y quién arranca la shell? En xv6, el primer proceso es `init`
([`user/init.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/user/init.c)),
que abre la consola en los descriptores 0, 1 y 2 y hace `fork` y
`exec("sh", ...)`. Si la shell termina, `init` arranca otra. Además, `init`
hace `wait` en bucle: como vimos en el capítulo 3, es quien adopta a los
huérfanos, y así recoge a sus zombis.

## Ejercicios

- **Cámbialo** · [La orden interna exit](../exercises/cap08_cambialo_exit/enunciado.md):
  enseña a la shell a reconocer `exit`, comparando la línea palabra a palabra.
- **Rómpelo** · [Una shell que no espera](../exercises/cap08_rompelo_wait/enunciado.md):
  quita el `wait` y predice cuántas órdenes llegan a ejecutarse.

---

[← Anterior](07-ficheros.md) · [Índice](README.md) · [Siguiente →](apendice-a-instrucciones.md)
