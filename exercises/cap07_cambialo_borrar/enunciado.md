# Capítulo 7 · Cámbialo: borrar ficheros

En MinimOS se pueden crear ficheros, pero no borrarlos. Vamos a añadir la
llamada `unlink(ruta)` (número 16). Se llama así, y no "delete", porque lo
que borra es un **nombre**: la entrada del directorio. El fichero de verdad
(su inodo y sus bloques) solo desaparece cuando ya no le queda ningún nombre.

## Qué tienes que hacer

Abre [`borrar.py`](borrar.py) y completa `sys_unlink`. Tiene que:

1. Leer la ruta de la memoria del proceso. Usa `read_path` de
   [`minimos/kernel/syscalls_files.py`](../../minimos/kernel/syscalls_files.py).
2. Encontrar el directorio padre y el nombre con
   `kernel.file_system.resolve_parent(ruta)`.
3. Buscar la entrada con ese nombre en `file_system.entries(padre)`, que
   devuelve tuplas `(posición, inodo, nombre)`. Si no está, devuelve -1. Si es
   un directorio, también -1: esos no se borran con `unlink`.
4. Dejar libre la entrada: escribir 16 bytes a cero en esa posición del
   directorio con `file_system.write(padre, posición, bytes(16))`.
5. Restar 1 a los enlaces del inodo. Si llegan a 0, vaciarlo con
   `file_system.truncate(inodo)` (que devuelve sus bloques), marcarlo como
   libre (`inodo.type = TYPE_FREE`) y guardarlo con `write_inode`.

Todo lo que necesitas está en
[`minimos/kernel/filesystem.py`](../../minimos/kernel/filesystem.py). Las
funciones de ahí lanzan `FileSystemError` cuando algo no se puede hacer.

## Cómo saber si está bien

```
pytest exercises/cap07_cambialo_borrar
```

En xv6 es `sys_unlink()`, en `kernel/sysfile.c`. Hace lo mismo, más algo que
nosotros no necesitamos: si el fichero está abierto, espera a que se cierre
para liberarlo.
