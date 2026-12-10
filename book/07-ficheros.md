# Capítulo 7 · Sistema de ficheros

> **Demo:** `python -m minimos run 7`
> **Código de este capítulo:** [`minimos/kernel/filesystem.py`](../minimos/kernel/filesystem.py),
> [`minimos/kernel/buffer_cache.py`](../minimos/kernel/buffer_cache.py),
> [`minimos/kernel/files.py`](../minimos/kernel/files.py)
> y [`minimos/kernel/syscalls_files.py`](../minimos/kernel/syscalls_files.py)
> **Lectura complementaria:** OSTEP, capítulos 39 ("Files and Directories") y 40 ("File System Implementation").

## La idea

Todo lo que hemos visto hasta ahora se pierde al apagar la máquina: la RAM
se borra, y con ella los procesos y sus datos. Lo que tiene que durar va al
**disco**. Pero el disco, como vimos en el capítulo 0, solo sabe leer y
escribir bloques numerados de 256 bytes. Nadie quiere guardar sus notas "en
el bloque 6". Queremos nombres, carpetas y ficheros que crecen.

El **sistema de ficheros** es la parte del kernel que construye esa ilusión
encima de los bloques. El de MinimOS sigue el diseño de Unix v6, de 1975, que
es el mismo que usa xv6 y, en lo esencial, los de Linux.

### El disco por dentro

El sistema de ficheros ocupa los bloques 0 a 31 del disco (los 32 a 63 son
el área de intercambio del capítulo 5), repartidos en zonas fijas:

![El disco por dentro y cómo se busca /docs/notas.txt](figuras/disco-ficheros.svg)

- **Bloque 0, el superbloque:** un número mágico, que dice "este disco tiene
  un sistema de ficheros de MinimOS", y dónde empieza cada zona.
- **Bloque 1, el mapa de bits:** un bit por bloque, 1 si está ocupado y 0 si
  está libre. Para dar un bloque nuevo a un fichero se busca un 0.
- **Bloques 2 y 3, la tabla de inodos.**
- **Bloques 4 a 31, los datos:** el contenido de ficheros y directorios.

### Inodos: el fichero sin su nombre

Un **inodo** describe un fichero: de qué tipo es (fichero o directorio),
cuántos nombres tiene, cuánto mide y en qué bloques de datos está su
contenido. Cada inodo ocupa 32 bytes y tiene un número: su posición en la
tabla. MinimOS tiene 16.

Un inodo guarda los números de hasta 12 bloques de datos, así que un fichero
puede medir como mucho 12 × 256 = 3072 bytes. Los bloques no tienen por qué
estar seguidos: el inodo dice dónde está cada trozo, igual que una tabla de
páginas dice dónde está cada página.

Lo curioso es lo que el inodo **no** guarda: el nombre. Los nombres están
en otro sitio.

### Directorios: ficheros que guardan nombres

Un **directorio** es un fichero normal cuyo contenido es una lista de
entradas de 16 bytes: un número de inodo (2 bytes) y un nombre (14 bytes,
como en Unix v6). Nada más. "Meter un fichero en una carpeta" es añadir una
línea a esa lista.

Todo directorio empieza con dos entradas: `.`, que apunta a él mismo, y
`..`, que apunta a su padre. El directorio raíz, `/`, es siempre el inodo 1.

Así, encontrar `/docs/notas.txt` es un paseo:

1. Leer el inodo 1 (la raíz) y su contenido: la lista de nombres.
2. Buscar `docs` en la lista: es el inodo 2. Leer su contenido.
3. Buscar `notas.txt` en esa lista: es el inodo 3.
4. El inodo 3 dice en qué bloques están los datos.

Como el nombre está en el directorio y no en el inodo, un mismo fichero
podría tener varios nombres, en varios directorios. Por eso el inodo cuenta
sus **enlaces**: cuántas entradas apuntan a él. El fichero solo se borra de
verdad cuando no le queda ninguna, y es lo que harás en el ejercicio
"cámbialo".

### La caché de bloques

Buscar una ruta lee el mismo superbloque, los mismos inodos y el mismo mapa
de bits una y otra vez. Ir al disco cada vez sería lentísimo. Por eso el
kernel guarda en su memoria una copia de los últimos bloques usados: la
**caché de bloques**. Si el bloque está en la caché, es un acierto y no se
toca el disco. Si no, es un fallo: se lee y se guarda, echando al que lleve
más tiempo sin usarse (LRU, como en el capítulo 5).

Cuando se escribe un bloque, MinimOS actualiza la caché **y** el disco en el
momento. Es más lento que esperar, pero si la máquina se apaga, el disco
nunca se queda atrás.

### Descriptores de fichero

Un programa no trabaja con inodos, sino con **descriptores**: números
pequeños que le da `open`. Cada proceso tiene su tabla de descriptores, y
cada casilla apunta a un **fichero abierto**, que sabe qué hay detrás (un
inodo o la consola) y por dónde va leyendo o escribiendo: su
**desplazamiento**.

![Las tablas de descriptores apuntan a ficheros abiertos, que apuntan a la consola o a un inodo](figuras/descriptores.svg)

Por convenio, todo proceso nace con dos descriptores ya abiertos: el 0, la
**entrada estándar** (el teclado), y el 1, la **salida estándar** (la
pantalla). Por eso, desde el capítulo 3, los programas escriben en pantalla
con `write(1, ...)`. Ahora la consola es un fichero más, y `write` funciona
igual con ella que con un fichero del disco.

Cuando un proceso hace `fork`, el hijo recibe una copia de la tabla de
descriptores: sus casillas apuntan a los **mismos** ficheros abiertos que
las del padre, con el mismo desplazamiento. Si los dos escriben en el mismo
fichero, uno escribe detrás del otro, sin pisarse.

### Las llamadas

| `r0` | Llamada | Argumentos | Devuelve |
|------|---------|------------|----------|
| 12 | `open` | `r1`: ruta, `r2`: 0 para leer, 1 para escribir | un descriptor |
| 13 | `read` | `r1`: descriptor, `r2`: dirección, `r3`: cuántos bytes | cuántos ha leído (0 = se acabó) |
| 6 | `write` | `r1`: descriptor, `r2`: dirección, `r3`: cuántos bytes | cuántos ha escrito |
| 14 | `close` | `r1`: descriptor | 0 |
| 15 | `mkdir` | `r1`: ruta | 0 |

Todas devuelven −1 si algo falla. Abrir para escribir crea el fichero si no
existe y lo vacía si existe. Un directorio se puede abrir para leer: `read`
devuelve sus entradas de 16 bytes tal cual. Así funciona `ls`.

## Recorrido por el código

### El sistema de ficheros

[`minimos/kernel/filesystem.py`](../minimos/kernel/filesystem.py) tiene la
clase `FileSystem`, organizada por capas, de abajo arriba:

- **Formatear:** `FileSystem.format` escribe el superbloque, marca como
  ocupadas las zonas fijas y crea la raíz. Al crear un `FileSystem` sobre un
  disco, comprueba el número mágico.
- **Bloques:** `allocate_block` busca un 0 en el mapa de bits, lo pone a 1 y
  entrega el bloque a ceros. `free_block` lo devuelve.
- **Inodos:** `read_inode` y `write_inode` traducen entre los 32 bytes del
  disco y la clase `Inode`. `allocate_inode` busca uno libre.
- **Contenido:** `read` y `write` leen y escriben bytes de un inodo a partir
  de un desplazamiento, bloque a bloque. `write` pide bloques nuevos cuando
  el fichero crece. `truncate` lo vacía.
- **Directorios:** `entries` lista las entradas, `lookup` busca un nombre y
  `add_entry` añade uno (en una entrada libre, si la hay).
- **Rutas:** `resolve` hace el paseo desde la raíz; `resolve_parent` separa
  el directorio y el nombre final; `create` usa las dos para crear ficheros y
  directorios.

Todas las lecturas y escrituras de bloques pasan por `self.cache`, la
`BufferCache` de [`minimos/kernel/buffer_cache.py`](../minimos/kernel/buffer_cache.py),
que lleva la cuenta de aciertos y fallos.

### Ficheros abiertos y descriptores

[`minimos/kernel/files.py`](../minimos/kernel/files.py) tiene dos clases de
fichero abierto, `ConsoleFile` e `InodeFile`, con los mismos métodos `read` y
`write`. Las llamadas no necesitan saber qué hay detrás. También tiene las
funciones que manejan la tabla: `install` (pone un fichero abierto en la
**casilla libre más baja**, como manda Unix: el capítulo 8 cuenta para qué sirve),
`close`, `close_all` (al terminar un proceso) y `share_all` (en `fork`).

Cada fichero abierto cuenta cuántas casillas lo usan (`references`), porque
tras un `fork` lo comparten padre e hijo.

### Las llamadas y los programas

[`minimos/kernel/syscalls_files.py`](../minimos/kernel/syscalls_files.py)
tiene `open`, `read`, `close` y `mkdir`. `write` sigue en
[`syscalls_console.py`](../minimos/kernel/syscalls_console.py), pero ahora
busca el descriptor en la tabla en vez de suponer que es la consola.

[`minimos/programs/utilities.py`](../minimos/programs/utilities.py) tiene
programas de Unix escritos en el ensamblador de MinimOS: `cat`, `ls`,
`echo`, `mkdir` y `escribe` (que copia en un fichero las líneas que se
teclean). Y `make_script_source`, que genera un "guion": un programa que
ejecuta una lista de órdenes una detrás de otra, con `fork`, `exec` y
`wait`. Es casi una shell; en el capítulo 8 le quitaremos el "casi".

## Ejecútalo

```
python -m minimos run 7
```

La demo arranca la máquina dos veces sobre el mismo disco. En el primer
arranque formatea el disco y ejecuta un guion. Las líneas que siguen a
`escribe` son las que "se teclean" (la consola de la demo tiene el teclado
preparado de antemano):

```
  $ mkdir /docs
  $ escribe /docs/notas.txt
  Hola, disco.
  Esto sigue aquí tras apagar.

  $ ls /docs
  .
  ..
  notas.txt
  $ cat /docs/notas.txt
  Hola, disco.
  Esto sigue aquí tras apagar.
```

Después enseña cómo ha quedado el disco por dentro: el mapa de bloques, la
tabla de inodos, los directorios y el paseo para encontrar
`/docs/notas.txt`:

```
  inodo  tipo         enlaces  tamaño  bloques de datos
      1  directorio         1      48  [4]
      2  directorio         1      48  [5]
      3  fichero            1      42  [6]
```

Los dos directorios miden 48 bytes: tres entradas de 16. Y la caché de
bloques: unas 120 lecturas de bloques, de las que solo 5 han ido al disco.

En el segundo arranque, una máquina nueva, con la RAM vacía, monta el mismo
disco y hace `cat /docs/notas.txt`. El texto sigue ahí.

## En un SO real…

El sistema de ficheros de xv6 es el mismo diseño, con bloques de 1024 bytes
(`BSIZE`), y está en
[`kernel/fs.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/fs.c)
y [`kernel/fs.h`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/fs.h).
`struct dinode` es nuestro inodo: tipo, enlaces (`nlink`), tamaño y
`addrs[NDIRECT + 1]`, con `NDIRECT` = 12 como nosotros. El bloque número 13
es la diferencia: es un **bloque indirecto**, un bloque de datos lleno de
números de otros bloques, que permite ficheros mucho más grandes. Las
entradas de directorio son `struct dirent`, con nombres de `DIRSIZ` = 14
caracteres. La raíz es `ROOTINO`, el inodo 1.

Las funciones de `kernel/fs.c` se corresponden casi una a una con las
nuestras: `balloc` y `bfree` (bloques), `ialloc` e `iupdate` (inodos),
`readi` y `writei` (contenido; `bmap` decide qué bloque toca a cada trozo),
`itrunc` (vaciar), `dirlookup` y `dirlink` (directorios), y `namei` y
`nameiparent` (rutas). El formato inicial lo crea un programa aparte,
[`mkfs/mkfs.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/mkfs/mkfs.c),
al compilar xv6.

La caché de bloques es
[`kernel/bio.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/bio.c):
`bread` lee un bloque a través de la caché, `bwrite` lo escribe y `brelse`
lo suelta. Los bloques forman una lista enlazada ordenada por uso reciente,
para elegir víctima con LRU. Cada bloque de la caché tiene un cerrojo que
duerme (capítulo 6), porque dos procesos podrían querer el mismo bloque a la
vez.

Lo que xv6 tiene y MinimOS no es un **diario** (*log*), en
[`kernel/log.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/log.c).
Crear un fichero toca varios bloques: el mapa de bits, un inodo, un
directorio. Si la máquina se apaga a medias, el disco queda incoherente:
por ejemplo, un bloque marcado como ocupado que nadie usa. xv6 escribe
primero todos los cambios en el diario y solo después en su sitio; al
arrancar, si encuentra un diario completo, lo vuelve a aplicar. Así cada
operación se hace entera o no se hace.

Los descriptores son
[`kernel/file.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/file.c):
una tabla de ficheros abiertos de todo el sistema (`NFILE`), y en cada
proceso una tabla `ofile` de `NOFILE` = 16 casillas. `filedup` y
`fileclose` llevan la cuenta de referencias, y `fileread` y `filewrite`
deciden qué hay detrás (un inodo, una tubería o un dispositivo como la
consola). Las llamadas están en
[`kernel/sysfile.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/sysfile.c):
`sys_open`, `sys_read`, `sys_write`, `sys_close`, `sys_mkdir`,
`sys_unlink`... `fdalloc` busca la casilla libre más baja, igual que nuestro
`install`.

## Ejercicios

- **Cámbialo** · [Borrar ficheros](../exercises/cap07_cambialo_borrar/enunciado.md):
  escribe la llamada `unlink`.
- **Rómpelo** · [Olvidarse de apuntar el bloque](../exercises/cap07_rompelo_mapa/enunciado.md):
  quita la línea que marca el bloque en el mapa de bits y predice qué enseña `cat`.

---

[← Anterior](06-concurrencia.md) · [Índice](README.md) · [Siguiente →](08-shell.md)
