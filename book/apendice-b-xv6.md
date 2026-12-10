# Apéndice B · La capa real: arrancar xv6

> **Código:** [`.devcontainer/`](../.devcontainer/) y [`tools/`](../tools/)
> **Lectura complementaria:** el libro de xv6, *xv6: a simple, Unix-like
> teaching operating system*, capítulos 1 a 4.

Cada capítulo termina con un recuadro "En un SO real…" que cuenta cómo hace
lo mismo **xv6**, un sistema operativo de verdad que el MIT usa para enseñar.
Leer su código ya es un buen paso. Este apéndice es para quien quiera ir más
lejos: **compilarlo, arrancarlo y tocarlo**.

## Qué hace falta

xv6 está escrito en C para procesadores RISC-V. Para usarlo en tu ordenador
hacen falta dos cosas:

- La **toolchain de RISC-V**: un compilador de C que genera código para
  RISC-V aunque tu ordenador sea otra cosa (un *compilador cruzado*).
- **QEMU**, un emulador que hace de ordenador RISC-V completo: CPU, memoria,
  disco y consola. Es lo mismo que nuestra `Machine`, pero de verdad.

Instalarlas a mano es un pequeño lío que depende de tu sistema. Por eso el
proyecto trae un **devcontainer**: una descripción de un entorno Linux con
todo instalado, que Visual Studio Code (o GitHub Codespaces) monta por ti.

## Abrir el devcontainer

1. Instala [Docker](https://www.docker.com/) y Visual Studio Code con la
   extensión *Dev Containers*.
2. Abre la carpeta del proyecto en Visual Studio Code. Te ofrecerá
   "Reopen in Container"; acepta. La primera vez tarda unos minutos.
3. Al terminar, el entorno ejecuta [`tools/xv6/descargar.sh`](../tools/xv6/descargar.sh),
   que deja el código de xv6 en la carpeta `xv6-riscv/`.

Lo que se instala está en [`.devcontainer/Dockerfile`](../.devcontainer/Dockerfile):
Ubuntu 24.04, Python con pytest, `gcc-riscv64-linux-gnu` y
`qemu-system-misc`. Dentro del contenedor también funciona todo MinimOS:
`python3 -m minimos run 8 --interactivo`, `python3 -m pytest`...

## Arrancar xv6

```
cd xv6-riscv
make qemu
```

`make` compila el kernel y los programas de usuario, crea la imagen del disco
(`fs.img`) con ellos dentro y arranca QEMU. Verás algo así:

```
xv6 kernel is booting

hart 2 starting
hart 1 starting
init: starting sh
$
```

Cada `hart` es una CPU: xv6 arranca con tres. El resto ya lo conoces del
capítulo 8: `init` arranca la shell y la shell escribe `$ `. Prueba:

| Escribe | Qué verás | Capítulo |
|---|---|---|
| `ls` | los programas del disco, con su tipo, inodo y tamaño | 7 y 8 |
| `echo hola > f` y luego `cat f` | la redirección que MinimOS no tiene | 8 |
| `ls \| grep sh` | una tubería entre dos procesos | 8 |
| Ctrl+P | la lista de procesos y su estado (`sleep`, `run`...) | 1 |
| `usertests stacktest` | un programa que desborda la pila y muere en la página de guarda | 4 |
| `forktest` | `fork` hasta llenar la tabla de procesos | 3 |

Para salir de QEMU, pulsa **Ctrl+A** y luego **x**.

## Comprobar lo que dice el libro

Los recuadros "En un SO real…" citan funciones, constantes y ficheros de xv6.
xv6 cambia con el tiempo, así que el proyecto trae tres herramientas para
comprobar que lo que dice el libro sigue siendo cierto. Todas usan solo la
biblioteca estándar de Python.

### Comprobar el código citado

```
python3 tools/xv6/comprobar_codigo.py
```

[`tools/xv6/comprobar_codigo.py`](../tools/xv6/comprobar_codigo.py) revisa,
contra la copia de `xv6-riscv/`:

- que cada enlace del libro a xv6 apunta a un fichero que existe;
- que cada nombre de código que aparece en un recuadro (`usertrap()`,
  `NPROC`, `p->trapframe`...) existe en xv6 o en MinimOS;
- y una lista de datos concretos: que `NPROC` vale 64, que las páginas miden
  4096 bytes, que `exec()` deja una página de guarda bajo la pila, que
  `SYS_fork` es el 1... Están en la lista `CLAIMS`, cada uno con el capítulo
  que lo afirma.

Con `xv6-riscv/` descargado, `python3 -m pytest` también lo ejecuta
(`tests/test_xv6_references.py`). Sin él, ese test se salta.

### Arrancar xv6 sin pantalla

```
python3 tools/xv6/arrancar.py
```

[`tools/xv6/arrancar.py`](../tools/xv6/arrancar.py) compila xv6, lo arranca
en QEMU sin ventana y le escribe órdenes por la consola, como si las
tecleáramos. Cada orden comprueba una afirmación del libro **viéndola
funcionar**:

```
  ok     cap. 0 y 2  (arranque)              xv6 arranca con 3 CPU (CPUS := 3 en el Makefile)
  ok     cap. 1 y 8  Ctrl+P                  el proceso 1 es init y el 2 es la shell; los dos duermen esperando
  ok     cap. 8      ls                      los programas son ficheros del disco: ls los lista
  ok     cap. 8      echo hola > f           echo hola > f redirige la salida a un fichero
  ok     cap. 8      cat f                   ... y cat f lo lee
  ok     cap. 8      ls | cat                ls | cat conecta dos procesos con una tubería
  ok     cap. 8      cd /no-existe           cd es una orden interna de la shell
  ok     cap. 7      mkdir d                 mkdir crea un directorio y open crea ficheros dentro
  ok     cap. 7      echo x > d/a ; ls d     ... que ls ve dentro del directorio
  ok     cap. 4      usertests stacktest     debajo de la pila hay una página de guarda: desbordarla mata al proceso
  ok     cap. 4 y 5  usertests lazy_alloc    sbrklazy() reserva las páginas al primer fallo de página
  ok     cap. 1      usertests killstatus    kill marca al proceso y muere al volver a usertrap()
  ok     cap. 3      forktest                fork falla cuando la tabla de procesos (NPROC) se llena

13 de 13 comprobaciones correctas.
```

Tarda menos de un minuto. Fíjate en un detalle de la prueba de Ctrl+P: justo
después de escribir `$ `, la shell puede seguir en marcha en otra CPU antes
de dormirse esperando una línea. Por eso el script, si la ve en `run`, espera
un poco y vuelve a mirar. Con varias CPU, "qué está pasando ahora mismo" no
tiene una sola respuesta: es el capítulo 6 en acción.

### Comprobar los enlaces

```
python3 tools/comprobar_enlaces.py
```

[`tools/comprobar_enlaces.py`](../tools/comprobar_enlaces.py) revisa todos
los enlaces de los ficheros Markdown del proyecto: los relativos (también los
revisa pytest) y los de internet. Los enlaces a páginas de GitHub los
comprueba a través de su versión en bruto, que no necesita navegador.

## La versión de xv6

xv6 se sigue desarrollando, y el libro enlaza siempre a su rama principal,
`riscv`. Las comprobaciones de este apéndice se hicieron con la versión
`fa2ddcb`, del 5 de noviembre de 2026. Si algo deja de cuadrar, puedes volver a esa
versión exacta con:

```
bash tools/xv6/descargar.sh fa2ddcb
```

O, mejor, averiguar qué ha cambiado en xv6 y arreglar el libro.

---

[← Anterior](apendice-a-instrucciones.md) · [Índice](README.md)
