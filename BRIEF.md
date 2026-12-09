# Brief — MinimOS: un sistema operativo educativo en Python

## Objetivo

Construir un **simulador de sistema operativo con fines educativos**, en la línea de MINIX (Tanenbaum) y xv6 (MIT), acompañado de un **libro digital** que explique cada concepto y enlace a la parte exacta del código que lo implementa.

La prioridad es **siempre la claridad didáctica**. La eficiencia no importa: entre una solución rápida y una que se entiende a la primera, elige la que se entiende.

## Público

Personas curiosas con una base de programación en Python, sin formación en sistemas operativos ni en C. El enfoque es conceptual: entender qué decide un SO y por qué, no programar hardware.

## Enfoque en dos capas

1. **Capa 1, el simulador (lo que construimos):** un SO en Python que corre sobre una máquina simulada. Aquí el concepto se ve, se toca y se rompe.
2. **Capa 2, xv6 (no lo construimos, lo enlazamos):** cada capítulo termina con un recuadro **"En un SO real…"** que explica qué hace el hardware en ese punto y enlaza a los ficheros y funciones equivalentes de `xv6-riscv`.

Los capítulos se alinean con los de xv6 y con el libro *Operating Systems: Three Easy Pieces* (OSTEP), que se puede leer gratis y sirve de guion conceptual.

## Arquitectura

```
minimos/
  machine/     # Hardware simulado: CPU, RAM, reloj, disco
  kernel/      # El SO: procesos, planificador, memoria, syscalls, ficheros
  programs/    # Programas de usuario que corren en el simulador
  viz/         # Visualización en terminal (colas, tablas de páginas, disco)
book/          # Libro en Markdown, un fichero por capítulo
exercises/     # Ejercicios por capítulo, con tests que los validan
tests/
```

**Regla de oro:** `kernel/` solo puede tocar el hardware a través de la API de `machine/`. Nunca accede directamente a sus estructuras internas. Esa frontera es lo que hace honesto al simulador: el SO no "hace trampa".

### La máquina simulada (`machine/`)

- **CPU:** un juego de instrucciones mínimo (unas 10–15 instrucciones: cargar, guardar, sumar, saltar, llamada al sistema, etc.), con registros, contador de programa y un bit de modo usuario/kernel.
- **RAM:** un `bytearray` de tamaño fijo. Los "punteros" son direcciones (índices).
- **Reloj:** genera una interrupción cada N instrucciones. La expropiación de procesos tiene que ser **real**, por interrupción de reloj, no cooperativa.
- **MMU sencilla:** traduce direcciones virtuales a físicas usando la tabla de páginas que mantiene el kernel; si la traducción falla, lanza un fallo de página.
- **Disco:** un fichero de bloques de tamaño fijo.

### Determinismo

Toda ejecución debe ser **reproducible** con una semilla. Una condición de carrera tiene que poder repetirse paso a paso, porque esa es una de las grandes ventajas pedagógicas frente a un SO real.

## Principios de código

- Python 3.12, **solo la biblioteca estándar**. `pytest` para los tests.
- Un concepto, un módulo. Ficheros cortos.
- Nombres largos y explícitos. Nada de trucos ingeniosos, metaprogramación ni comprensiones anidadas difíciles de leer.
- **Identificadores en inglés; comentarios, docstrings y libro en español.**
- Cada módulo empieza con un comentario que dice qué capítulo del libro lo explica.
- Algoritmos ingenuos y legibles. Las versiones más sofisticadas quedan como ejercicios.
- Ejecución sencilla: `python -m minimos run <capitulo>` arranca la demo de ese capítulo con su visualización.

## Estructura de cada capítulo del libro

1. **La idea:** el problema que resuelve el SO, explicado sin código.
2. **Recorrido por el código:** enlaces a los ficheros y funciones que lo implementan. Enlaza por **ruta y nombre de función**, no por número de línea, porque los números cambian.
3. **Ejecútalo:** el comando de la demo y qué hay que observar en la visualización.
4. **En un SO real…:** qué hace el hardware de verdad y dónde está en xv6.
5. **Ejercicios:** al menos uno de tipo **"cámbialo"** (por ejemplo, otro algoritmo) y uno de tipo **"rómpelo"** (por ejemplo, quita un lock y observa la carrera). Cada ejercicio tiene tests que confirman si está resuelto.

## Mapa de capítulos

| # | Capítulo | En xv6 |
|---|----------|--------|
| 0 | La máquina: CPU, memoria, reloj y modo usuario/kernel | `kernel/start.c`, `kernel/trap.c` |
| 1 | Procesos y cambio de contexto | `kernel/proc.c`, `kernel/swtch.S` |
| 2 | Planificación (round-robin; prioridades como ejercicio) | `scheduler()` en `kernel/proc.c` |
| 3 | Llamadas al sistema | `kernel/syscall.c`, `kernel/sysproc.c` |
| 4 | Espacios de direcciones y paginación | `kernel/vm.c` |
| 5 | Fallos de página y reemplazo (FIFO; LRU como ejercicio) | — (xv6 no pagina a disco; explicarlo) |
| 6 | Concurrencia: locks y condiciones de carrera | `kernel/spinlock.c`, `kernel/sleeplock.c` |
| 7 | Sistema de ficheros (estilo Unix v6: inodos y directorios) | `kernel/fs.c`, `kernel/bio.c` |
| 8 | La shell: todo junto | `user/sh.c` |

Comprueba las referencias a xv6 contra el repositorio real `mit-pdos/xv6-riscv` antes de escribirlas en el libro; la tabla es orientativa.

## Fases de trabajo

**Fase 1: la plantilla (para y espera mi revisión al terminar).**
Construye la máquina (capítulo 0), los procesos (capítulo 1) y el planificador (capítulo 2), de principio a fin: código, visualización, capítulo del libro, recuadro de xv6, ejercicios y tests. Estos tres capítulos fijan el patrón para todo lo demás, así que **no empieces la fase 2 hasta que yo dé el visto bueno.**

**Fase 2: el resto de capítulos.**
Capítulos 3 a 8 siguiendo exactamente el patrón aprobado. Los que sean independientes pueden ir en paralelo. Ojo con las dependencias: la memoria (4–5) necesita syscalls (3), y la shell (8) necesita casi todo.

**Fase 3: integración y capa real.**
- Un índice del libro que funcione como portada, y comprobación de que todos los enlaces a código y a xv6 funcionan.
- Un `devcontainer` con QEMU y la toolchain de RISC-V para quien quiera compilar y arrancar xv6 (`make qemu`). Si es posible, verifica las afirmaciones del recuadro "En un SO real…" arrancando xv6 sin pantalla.

## Criterios de aceptación

- `pytest` pasa en verde.
- Cada capítulo tiene su demo, y esta funciona con un solo comando.
- Ningún módulo de `kernel/` importa estructuras internas de `machine/`.
- La misma semilla produce siempre la misma ejecución.
- Una persona sin formación en SO puede seguir el capítulo leyendo el libro y el código, sin ayuda externa.

## Fuera de alcance

- Rendimiento y optimizaciones.
- Escribir un kernel en C propio (la capa real es xv6).
- Interfaz gráfica: la visualización es en terminal.
- Red, multiprocesador y drivers de dispositivos.

## Cómo trabajar conmigo

- Ante una decisión de diseño que afecte a varios capítulos, pregúntame antes de seguir.
- Al cerrar cada fase, dame un resumen corto: qué se ha hecho, qué decisiones has tomado y qué queda abierto.
