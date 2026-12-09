# Capítulo 3 · Cámbialo: una llamada al sistema nueva

Un proceso sabe quién es con `getpid()`. Vamos a añadir `getppid()`, que le
dice quién es su **padre**.

## Qué tienes que hacer

Abre [`getppid.py`](getppid.py) y completa `sys_getppid`. Recibe los mismos
argumentos que cualquier otra llamada (mira `sys_getpid` en
[`minimos/kernel/syscalls_process.py`](../../minimos/kernel/syscalls_process.py))
y tiene que devolver:

- el pid del padre del proceso,
- o 0 si no tiene padre (lo creó el propio kernel, o su padre ya terminó).

El número de la llamada es `GETPPID_NUMBER = 20`. No hace falta que toques el
kernel: el test registra tu función en la tabla de llamadas así:

```python
kernel.syscall_table[20] = ("getppid", sys_getppid)
```

Y luego ejecuta un programa que hace `fork`. El hijo imprime lo que le
devuelve `getppid()` y el padre, tras esperar al hijo, también.

## Cómo saber si está bien

```
pytest exercises/cap03_cambialo_getppid
```
