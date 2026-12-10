# MinimOS

Un sistema operativo educativo escrito en Python, que corre sobre una máquina
simulada, y un libro que explica cada concepto enlazando a la parte exacta del
código que lo implementa. Sigue la línea de MINIX y xv6, pero sin C ni
hardware: el objetivo es entender **qué decide un sistema operativo y por
qué**.

## Empezar

Necesitas Python 3.12 o posterior. No hay dependencias salvo `pytest` para los
tests.

```
python -m minimos list        # capítulos con demo
python -m minimos run 0       # la máquina desnuda, instrucción a instrucción
python -m minimos run 1       # dos procesos y sus cambios de contexto
python -m minimos run 2       # planificación round-robin con diagrama de Gantt
python -m minimos run 3       # fork, exec, exit y wait
python -m minimos run 4       # tablas de páginas, sbrk y protección de memoria
python -m minimos run 5       # páginas que van y vienen del disco; FIFO y Belady
python -m minimos run 6       # una carrera y tres formas de evitarla
python -m minimos run 7       # ficheros y directorios que sobreviven al apagado
python -m minimos run 8       # la shell (añade --interactivo para escribir tú)
python -m pytest              # tests del proyecto
```

## El libro

Empieza por el [índice del libro](book/README.md), que hace de portada.

| # | Capítulo | Estado |
|---|----------|--------|
| 0 | [Qué es un sistema operativo (y la máquina sobre la que corre)](book/00-la-maquina.md) | Escrito |
| 1 | [Procesos y cambio de contexto](book/01-procesos.md) | Escrito |
| 2 | [Planificación](book/02-planificacion.md) | Escrito |
| 3 | [Llamadas al sistema](book/03-llamadas-al-sistema.md) | Escrito |
| 4 | [Espacios de direcciones y paginación](book/04-paginacion.md) | Escrito |
| 5 | [Memoria virtual: fallos de página y reemplazo](book/05-memoria-virtual.md) | Escrito |
| 6 | [Concurrencia: cerrojos y condiciones de carrera](book/06-concurrencia.md) | Escrito |
| 7 | [Sistema de ficheros](book/07-ficheros.md) | Escrito |
| 8 | [La shell: todo junto](book/08-shell.md) | Escrito |
| A | [Apéndice: las instrucciones de la máquina](book/apendice-a-instrucciones.md) | Escrito |
| B | [Apéndice: la capa real, arrancar xv6](book/apendice-b-xv6.md) | Escrito |

Cada capítulo tiene ejercicios en [`exercises/`](exercises/README.md).

## Cómo está organizado

```
minimos/
  machine/     # Hardware simulado: CPU, RAM, MMU, reloj, disco
  kernel/      # El sistema operativo: procesos, planificador, llamadas al sistema
  programs/    # Ensamblador y programas de usuario
  viz/         # Visualización en terminal
  demos/       # Una demo por capítulo
book/          # El libro, un fichero por capítulo
exercises/     # Ejercicios con tests que dicen si están resueltos
tests/
tools/         # Comprobar enlaces y lo que el libro dice de xv6 (apéndice B)
.devcontainer/ # Entorno con QEMU y la toolchain de RISC-V para arrancar xv6
```

**Regla de oro:** `kernel/` solo toca el hardware a través de la API pública
de `minimos.machine`. Un test lo comprueba
([`tests/test_kernel_machine_boundary.py`](tests/test_kernel_machine_boundary.py)).

Toda ejecución es reproducible: la misma semilla produce exactamente la misma
ejecución ([`tests/test_determinism.py`](tests/test_determinism.py)).
