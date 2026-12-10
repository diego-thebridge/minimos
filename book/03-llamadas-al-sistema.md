# Capítulo 3 · Llamadas al sistema

> **Demo:** `python -m minimos run 3`
> **Código de este capítulo:** [`minimos/kernel/syscalls.py`](../minimos/kernel/syscalls.py)
> y [`syscalls_process.py`](../minimos/kernel/syscalls_process.py)
> **Lectura complementaria:** OSTEP, capítulo 5 ("Process API").

## La idea

Un programa en modo usuario no puede hacer casi nada por su cuenta. No puede
escribir en la pantalla, ni leer un fichero, ni crear otro programa: todo eso
pasa por el hardware, y el hardware solo obedece al modo kernel. Lo que sí
puede hacer es **pedírselo al kernel**. Esa petición es una **llamada al
sistema**.

Ya vimos la mecánica en el capítulo 0: la instrucción `SYSCALL` provoca una
trampa, la CPU pasa a modo kernel y el kernel toma el control. Lo que falta
es un **acuerdo** entre el programa y el kernel: cómo dice el programa qué
quiere y cómo le contesta el kernel. Es como un formulario de ventanilla:
casilla 1, el trámite; casillas 2 a 4, los datos.

### El acuerdo

En MinimOS:

- `r0` lleva el **número** de la llamada: 6 es `write`, 3 es `fork`...
- `r1`, `r2` y `r3` llevan los **argumentos**.
- Al volver, `r0` lleva el **resultado**. El valor 65535, que en 16 bits es
  −1, significa error.

![Una llamada al sistema: el programa rellena los registros, la trampa lleva al kernel, la tabla elige la función](figuras/llamada-al-sistema.svg)

El kernel no tiene un `if` gigante con todas las llamadas: tiene una
**tabla** que asocia cada número con la función que la atiende. Añadir una
llamada nueva es añadir una fila a la tabla, y eso es justo lo que haces en el
ejercicio "cámbialo".

### No fiarse del programa

Cuando un programa pide `write(1, 100, 6)`, "escribe en la consola 6 bytes a
partir de la dirección 100", esa dirección es **virtual**: solo tiene sentido
dentro de la memoria de ese proceso. El kernel tiene que traducirla él mismo
con la tabla de páginas del proceso, igual que haría la MMU.

Además, el kernel **no puede fiarse**. El programa podría pasarle, por error
o con mala intención, una dirección que no es suya, con la esperanza de que
el kernel lea o escriba memoria de otro. Por eso el kernel comprueba cada
dirección y, si no pertenece al proceso, la llamada devuelve −1. Es una de las
reglas de oro de cualquier sistema operativo: **todo lo que llega del modo
usuario se comprueba**.

### Crear procesos al estilo Unix

En los capítulos anteriores era el kernel quien creaba los procesos. En Unix,
los crean los propios procesos, con cuatro llamadas que se combinan:

- **`fork()`** hace una copia exacta del proceso que la llama: misma
  memoria, mismos registros, mismo punto del programa. A partir de ahí hay
  dos procesos, **padre** e **hijo**, ejecutando el mismo código. La única
  diferencia es lo que les devuelve `fork`: al padre, el pid del hijo; al
  hijo, un 0. Así cada uno sabe quién es.
- **`exec("programa argumentos")`** cambia el programa del proceso por otro.
  El proceso es el mismo (mismo pid, mismo padre), pero su memoria se tira y
  se carga el programa nuevo desde el principio. Si todo va bien, `exec` no
  vuelve nunca: no queda nada a lo que volver.
- **`exit(código)`** termina el proceso. El código es un número pequeño que
  resume cómo le ha ido; por convención, 0 significa "todo bien".
- **`wait()`** espera a que termine algún hijo y recoge su código de salida.

![fork, exec, exit y wait en la demo de este capítulo](figuras/fork-exec-wait.svg)

¿Por qué dos pasos, `fork` y luego `exec`, en lugar de una sola llamada
"arranca este programa"? Porque entre uno y otro, el hijo puede preparar
cosas antes de cambiar de programa. Por ejemplo, las shells de Unix usan
ese hueco para redirigir la salida a un fichero. Es una idea antigua de Unix
y sigue en todos los sistemas que descienden de él.

### Zombis y huérfanos

Cuando un proceso termina, su ficha no desaparece enseguida. Se queda en la
tabla como **zombi**, con el código de salida, hasta que su padre lo recoge
con `wait`. Solo entonces se libera el hueco. Si el padre nunca llama a
`wait`, el zombi se queda ahí para siempre ocupando sitio. Con 8 huecos en la
tabla, se nota pronto.

Si es el padre el que termina primero, el hijo se queda **huérfano**. En Unix
lo adopta un proceso especial, `init`. MinimOS todavía no tiene `init`, así
que el huérfano simplemente sigue sin padre, y nadie lo recoge al terminar.

### Dormir y despertar

¿Qué hace `wait` si el hijo todavía no ha terminado? No puede quedarse dando
vueltas preguntando "¿ya?, ¿ya?", porque gastaría CPU que el hijo necesita
para terminar. En su lugar, el kernel lo **duerme**: el proceso pasa al estado
`SLEEPING` y deja de competir por la CPU. Cuando el hijo termina, el kernel
**despierta** al padre y este vuelve a la cola de listos.

Dormir y despertar son dos funciones del kernel que se usan en muchos sitios:

- `sleep(proceso, canal)` lo duerme esperando a un **canal**, una etiqueta
  cualquiera que identifica lo que espera. Para `wait` el canal es
  `("wait", pid_del_padre)`.
- `wakeup(canal)` despierta a todos los que duermen en ese canal.

Las volveremos a ver con los locks del capítulo 6.

### El mapa de memoria de un proceso

Para que `exec` pueda pasar argumentos, y los programas tengan dónde guardar
sus variables, todos los procesos siguen el mismo mapa de memoria:

![Mapa de memoria de un proceso](figuras/mapa-de-memoria.svg)

## Recorrido por el código

### La tabla de llamadas

En [`minimos/kernel/syscalls.py`](../minimos/kernel/syscalls.py),
`SYSCALL_TABLE` asocia cada número con un nombre y una función, y
`handle_system_call` la usa:

1. Avanza el pc del proceso 4 bytes, para que al volver no repita la
   `SYSCALL`.
2. Lee el número de `r0` y los argumentos de `r1` a `r3`.
3. Busca el número en `kernel.syscall_table`. Si no está, el proceso muere.
4. Llama a la función y guarda el resultado en `r0`.

Las funciones que devuelven `None` no tocan `r0`, porque o el proceso ya no va
a volver (`exit`) o ya han preparado ellas los registros (`exec`, o `wait`
cuando tiene que dormir).

Cada kernel tiene su propia copia de la tabla, `kernel.syscall_table`. Así un
ejercicio puede añadir una llamada sin tocar las de los demás.

### La consola

`sys_write`, en [`minimos/kernel/syscalls_console.py`](../minimos/kernel/syscalls_console.py),
copia los bytes de la memoria del proceso y se los da a la consola,
[`minimos/kernel/console.py`](../minimos/kernel/console.py). Su primer
argumento, el 1, es un **descriptor de fichero**: un número que identifica
dónde escribir. De momento solo existe el 1, la consola; el capítulo 7
explica los demás.

### Copiar datos entre usuario y kernel

[`minimos/kernel/user_memory.py`](../minimos/kernel/user_memory.py) tiene las
funciones con las que el kernel lee y escribe la memoria de un proceso:
`translate_user_address` hace la traducción con la tabla de páginas del
proceso, y `copy_from_user`, `copy_to_user` y `copy_string_from_user` la usan
byte a byte. Si una dirección no está en la tabla, lanzan `BadUserAddress` y
la llamada devuelve −1.

### fork, exec, exit y wait

Están en [`minimos/kernel/syscalls_process.py`](../minimos/kernel/syscalls_process.py):

- `sys_fork` pide un hueco en la tabla, copia la memoria del padre en marcos
  nuevos con `copy_memory`, copia sus registros y pone a 0 el `r0` del hijo.
  El pc del hijo ya apunta detrás de la `SYSCALL`, porque `handle_system_call`
  lo avanzó antes de copiar.
- `sys_exec` lee el texto de la orden, busca el programa con
  `kernel.find_program`, libera la memoria vieja, carga la nueva con
  `load_program` y deja los argumentos en la dirección `0x8000`.
- `sys_exit` llama a `Kernel.terminate_process`, que ahora también despierta
  al padre y deja huérfanos a los hijos.
- `sys_wait` busca un hijo zombi. Si lo encuentra, guarda su código en `r1`,
  libera su hueco con `ProcessTable.release` y devuelve su pid. Si no, usa un
  truco: **retrasa el pc 4 bytes**, para que vuelva a apuntar a la `SYSCALL`,
  y duerme al proceso. Cuando un hijo termina y lo despierta, el proceso
  repite la llamada a `wait` y esta vez sí encuentra al zombi.

`Kernel.sleep` y `Kernel.wakeup` están en
[`minimos/kernel/kernel.py`](../minimos/kernel/kernel.py). `Kernel.schedule`
también ha cambiado: si no queda nadie listo pero hay procesos dormidos, anota
un **bloqueo** (todos esperan algo que ya no va a pasar) antes de apagar.

### Los programas de la demo

Los dos están en [`minimos/programs/greeter.py`](../minimos/programs/greeter.py).
El **lanzador** es el esqueleto de cualquier shell:

```
    LOADI r0, 3            ; fork()
    SYSCALL
    JZ r0, hijo            ; el hijo recibe un 0; el padre, el pid del hijo
padre:
    LOADI r0, 4            ; wait(): r0 = pid del hijo, r1 = su código
    SYSCALL
    LOADI r0, 1            ; print_number(r1)
    SYSCALL
    ...
hijo:
    LOADI r0, 5            ; exec(orden)
    LOADI r1, orden
    SYSCALL
    LOADI r0, 0            ; si exec vuelve es que ha fallado: exit(1)
    LOADI r1, 1
    SYSCALL
orden:
    .string "saluda MinimOS"
```

`.string` guarda un texto en el programa, acabado en un byte 0 (el
[apéndice A](apendice-a-instrucciones.md) tiene los detalles). **saluda**
escribe "hola, " seguido de sus argumentos y termina con `exit(longitud de
los argumentos)`.

## Ejecútalo

```
python -m minimos run 3
```

La demo enseña primero el árbol de procesos justo después del `fork`:

```
Árbol de procesos justo después del fork:
  lanzador (pid 1, dormido)
      └── lanzador (pid 2, ejecutando)
```

El hijo todavía se llama "lanzador": es una copia del padre. Después viene
cada llamada al sistema, con la instrucción en que ocurrió, quién la hizo, sus
argumentos y su resultado:

```
  [   2] lanzador (pid 1) → fork() = 2
  [   5] lanzador (pid 1) → wait()   … no hay hijos terminados: se duerme
  [   9] lanzador (pid 2) → exec(64)   … no vuelve: empieza el programa nuevo
  [  18] saluda (pid 2) → write(1, 100, 6) = 6
  [  25] saluda (pid 2) → write(1, 32768, 7) = 7
  [  30] saluda (pid 2) → write(1, 107, 1) = 1
  [  34] kernel  → saluda (pid 2) termina con código 7
  [  34] kernel  → despierta a lanzador (pid 1)
  [  35] lanzador (pid 1) → wait() = 2
  [  37] lanzador (pid 1) → print_number(7) = 0
```

Qué observar:

- **fork devuelve dos veces.** Solo aparece una línea, la del padre, con
  resultado 2. El hijo recibe su 0 en silencio: para él, es como si la
  llamada acabara de volver.
- **exec cambia el nombre.** El pid 2 hace `exec` como "lanzador" y a partir
  de ahí es "saluda". El 64 es la dirección del texto `"saluda MinimOS"`
  dentro del programa lanzador.
- **Los argumentos de write.** El segundo `write` escribe desde la dirección
  32768, que es `0x8000`: ahí dejó `exec` el texto "MinimOS".
- **El padre duerme.** Entre las instrucciones 5 y 34 el padre no ejecuta
  nada. Toda la CPU es para el hijo. Cuando el hijo termina, el kernel lo
  despierta y el padre repite `wait`, que ahora devuelve el pid 2 y deja el
  código 7 (la longitud de "MinimOS") en `r1`.

## En un SO real…

En xv6 la tabla de llamadas es el array `syscalls[]` de
[`kernel/syscall.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/syscall.c),
y la función `syscall()` del mismo fichero hace lo mismo que nuestro
`handle_system_call`: lee el número del registro `a7` del `trapframe`, llama a
la función que toca y deja el resultado en `a0`. Los números están en
[`kernel/syscall.h`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/syscall.h):
`SYS_fork` es 1, `SYS_exit` 2, `SYS_wait` 3, `SYS_exec` 7 y `SYS_write` 16.

En el lado del usuario, nadie escribe `ecall` a mano. El script
[`user/usys.pl`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/user/usys.pl)
genera una función pequeñita por cada llamada, que solo hace
`li a7, SYS_...`, `ecall` y `ret`. Así un programa en C llama a `fork()` como
a cualquier otra función. Las bibliotecas de C de Linux o macOS hacen lo mismo.

Los argumentos los recogen `argint`, `argaddr` y `argstr`, en
`kernel/syscall.c`. Para copiar datos de y hacia la memoria del usuario,
xv6 tiene `copyin`, `copyout` y `copyinstr` en
[`kernel/vm.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/vm.c),
que recorren la tabla de páginas del proceso como nuestro `user_memory.py`.

Las llamadas de procesos están en
[`kernel/sysproc.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/sysproc.c),
y el trabajo de verdad en
[`kernel/proc.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/proc.c):

- `kfork()` copia la memoria con `uvmcopy()`, copia el `trapframe` entero y
  pone `np->trapframe->a0 = 0` para que el hijo reciba un 0. Es nuestra línea
  `child.saved_context.registers[0] = 0`.
- `kexit()` cierra los ficheros, entrega los hijos a `init` con `reparent()`,
  despierta al padre y se queda como `ZOMBIE`.
- `kwait()` recorre la tabla buscando hijos zombis. Si no hay, se duerme y,
  al despertar, **vuelve a recorrer la tabla** dentro de un bucle `for (;;)`.
  Nuestro truco de retrasar el pc consigue lo mismo, repetir la búsqueda, sin
  bucle dentro del kernel.
- `kexec()` está en
  [`kernel/exec.c`](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/exec.c).
  Lee el programa de un fichero en formato ELF, construye una memoria nueva y,
  solo cuando todo ha ido bien, tira la vieja. Copia los argumentos a la pila
  del proceso.

Dormir y despertar están en `kernel/proc.c`. En la versión actual de xv6,
dormir son dos pasos, `sleep_prepare()` y `sleep()`, para que un `wakeup()`
que llegue justo entre medias no se pierda. Con varias CPU a la vez ese
peligro es real. En MinimOS no existe, porque el kernel nunca se interrumpe a
sí mismo.

## Ejercicios

- **Cámbialo** · [Una llamada al sistema nueva](../exercises/cap03_cambialo_getppid/enunciado.md):
  añade `getppid()`, que devuelve el pid del padre.
- **Rómpelo** · [Un fork que no distingue](../exercises/cap03_rompelo_fork/enunciado.md):
  quita el 0 que recibe el hijo y predice qué pasa.

---

[← Anterior](02-planificacion.md) · [Índice](README.md) · [Siguiente →](04-paginacion.md)
