# MinimOS · Un sistema operativo que se puede leer entero

![Mapa del libro: virtualizar, concurrencia y persistencia](figuras/mapa-del-libro.svg)

Este libro construye un sistema operativo pequeño, **MinimOS**, y lo explica
pieza a pieza. Está escrito en Python y corre sobre una máquina simulada: una
CPU de 16 bits con su memoria, su MMU, un reloj y un disco. Nada de C ni de
hardware de verdad, para que puedas centrarte en lo importante: **qué decide
un sistema operativo y por qué**.

Cada idea del libro está en un sitio concreto del código, y el libro te lleva
hasta él. Cada capítulo tiene una demo que se ejecuta con una sola orden, y
ejercicios con tests que te dicen cuándo los has resuelto. Al final de cada
capítulo, un recuadro te enseña cómo hace lo mismo **xv6**, un sistema
operativo real de enseñanza del MIT, para que veas que lo aprendido no es un
juguete.

## Para quién es

Para quien sepa algo de Python y quiera entender qué pasa por debajo de sus
programas. No hace falta saber nada de sistemas operativos, ni de
ensamblador, ni de C. El capítulo 0 empieza desde cero.

## Cómo leerlo

Los capítulos van en orden: cada uno usa lo que construyó el anterior. Todos
tienen las mismas cinco partes:

1. **La idea.** El problema y cómo se resuelve, con dibujos.
2. **Recorrido por el código.** Dónde está cada cosa en MinimOS. Ten el
   código abierto al lado.
3. **Ejecútalo.** La demo del capítulo y qué mirar en lo que sale.
4. **En un SO real…** Lo mismo en xv6 y, a veces, en Linux.
5. **Ejercicios.** Uno para *cambiar* MinimOS y otro para *romperlo* a
   propósito y predecir qué pasa.

Para empezar solo necesitas Python 3.12 o posterior:

```
python -m minimos run 0       # la demo del capítulo 0
python -m pytest              # los tests del proyecto
```

## Índice

### Primera parte · Virtualizar la CPU

| | Capítulo | Qué construyes | Demo |
|---|---|---|---|
| 0 | [Qué es un sistema operativo](00-la-maquina.md) | Nada todavía: conoces la máquina simulada, sus trampas y su modo usuario. | `run 0` |
| 1 | [Procesos y cambio de contexto](01-procesos.md) | Procesos, la tabla de procesos y el cambio de contexto. | `run 1` |
| 2 | [Planificación](02-planificacion.md) | Un planificador *round-robin* y su diagrama de Gantt. | `run 2` |
| 3 | [Llamadas al sistema](03-llamadas-al-sistema.md) | `fork`, `exec`, `exit` y `wait`, y dormir y despertar. | `run 3` |

### Segunda parte · Virtualizar la memoria

| | Capítulo | Qué construyes | Demo |
|---|---|---|---|
| 4 | [Espacios de direcciones y paginación](04-paginacion.md) | Tablas de páginas, permisos, `sbrk` y una pila que crece sola. | `run 4` |
| 5 | [Memoria virtual: fallos de página y reemplazo](05-memoria-virtual.md) | Páginas que van y vienen del disco, FIFO y la anomalía de Belady. | `run 5` |

### Tercera parte · Concurrencia

| | Capítulo | Qué construyes | Demo |
|---|---|---|---|
| 6 | [Concurrencia: cerrojos y condiciones de carrera](06-concurrencia.md) | Memoria compartida, una carrera y tres cerrojos para evitarla. | `run 6` |

### Cuarta parte · Persistencia, y todo junto

| | Capítulo | Qué construyes | Demo |
|---|---|---|---|
| 7 | [Sistema de ficheros](07-ficheros.md) | Un disco con inodos y directorios, y descriptores de fichero. | `run 7` |
| 8 | [La shell: todo junto](08-shell.md) | Una shell, en el ensamblador de la máquina, que usa todo lo anterior. | `run 8 --interactivo` |

### Apéndices

- [A · Las instrucciones de la máquina](apendice-a-instrucciones.md): las 18
  instrucciones, cómo escribir un programa y la tabla de llamadas al sistema.
- [B · La capa real: arrancar xv6](apendice-b-xv6.md): un entorno listo con
  QEMU para compilar y arrancar xv6, y cómo se comprueba lo que el libro dice
  de él.

Los ejercicios de todos los capítulos están en
[`exercises/`](../exercises/README.md).

## Para seguir

- **OSTEP**, *Operating Systems: Three Easy Pieces*, de Remzi y Andrea
  Arpaci-Dusseau, gratis en internet. Cada capítulo indica qué partes leer.
  El mapa de arriba sigue sus tres piezas.
- **xv6** y su libro, *xv6: a simple, Unix-like teaching operating system*,
  del MIT. Es el paso natural después de este: el mismo tipo de sistema, en C
  y sobre RISC-V. El [apéndice B](apendice-b-xv6.md) te deja listo para
  arrancarlo.
