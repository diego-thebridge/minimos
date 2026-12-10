# Capítulo 7 del libro: book/07-ficheros.md (sección "Los programas").
# La shell del capítulo 8 los usa como órdenes.
#
# Pequeños programas de Unix escritos en el ensamblador de MinimOS. Todos
# reciben sus argumentos como los deja exec: r1 = dirección del texto (ya
# acabado en 0) y r2 = su longitud.
#
#   cat RUTA        enseña el contenido de un fichero
#   ls [RUTA]       lista un directorio (la raíz si no se dice cuál)
#   echo TEXTO      escribe el texto
#   mkdir RUTA      crea un directorio
#   escribe RUTA    copia en el fichero las líneas que se teclean, hasta una
#                   línea vacía (o hasta que no queden más)
#
# Todos usan la variable 0x8080 para guardar el descriptor y 0x8090 como
# espacio para leer.

FD_VARIABLE = 0x8080
BUFFER = 0x8090
BUFFER_SIZE = 64


def _error_exit(message):
    """Escribe un mensaje de error y termina con código 1."""
    length = len(message.encode("utf-8")) + 1
    return f"""
error:
        LOADI r0, 6            ; write(1, mensaje, longitud)
        LOADI r1, 1
        LOADI r2, mensaje
        LOADI r3, {length}
        SYSCALL
        LOADI r0, 0            ; exit(1)
        LOADI r1, 1
        SYSCALL
mensaje:
        .string "{message}\\n"
"""


EXIT_OK = """
fin:
        LOADI r0, 0            ; exit(0)
        LOADI r1, 0
        SYSCALL
"""

CAT_SOURCE = f"""
        LOADI r0, 12           ; open(ruta, 0): r1 ya apunta a la ruta
        LOADI r2, 0
        SYSCALL
        LOADI r3, {FD_VARIABLE}
        STORE r0, [r3]         ; guarda el descriptor
        ADDI r0, 1             ; ¿era -1? (0xFFFF + 1 = 0)
        JZ r0, error
bucle:
        LOADI r3, {FD_VARIABLE}
        LOAD r1, [r3]
        LOADI r0, 13           ; read(fd, buffer, {BUFFER_SIZE})
        LOADI r2, {BUFFER}
        LOADI r3, {BUFFER_SIZE}
        SYSCALL
        JZ r0, fin             ; 0 bytes: se acabó el fichero
        MOV r3, r0
        LOADI r0, 6            ; write(1, buffer, lo que se ha leído)
        LOADI r1, 1
        LOADI r2, {BUFFER}
        SYSCALL
        JMP bucle
{EXIT_OK}
{_error_exit("cat: no puedo abrir el fichero")}
"""

LS_SOURCE = f"""
        JNZ r2, abrir          ; ¿hay argumentos? si no, la raíz
        LOADI r1, raiz
abrir:
        LOADI r0, 12           ; open(ruta, 0)
        LOADI r2, 0
        SYSCALL
        LOADI r3, {FD_VARIABLE}
        STORE r0, [r3]
        ADDI r0, 1
        JZ r0, error
bucle:
        LOADI r3, {FD_VARIABLE}
        LOAD r1, [r3]
        LOADI r0, 13           ; read(fd, buffer, 16): una entrada de directorio
        LOADI r2, {BUFFER}
        LOADI r3, 16
        SYSCALL
        JZ r0, fin
        LOADI r3, {BUFFER}
        LOAD r0, [r3]          ; los 2 primeros bytes: el número de inodo
        JZ r0, bucle           ; inodo 0: entrada libre, a la siguiente
        LOADI r0, 6            ; write(1, nombre, 14): los bytes 0 no se ven
        LOADI r1, 1
        LOADI r2, {BUFFER + 2}
        LOADI r3, 14
        SYSCALL
        LOADI r0, 6            ; write(1, "\\n", 1)
        LOADI r1, 1
        LOADI r2, salto
        LOADI r3, 1
        SYSCALL
        JMP bucle
{EXIT_OK}
{_error_exit("ls: no existe")}
raiz:
        .string "/"
salto:
        .string "\\n"
"""

ECHO_SOURCE = """
        MOV r3, r2             ; write(1, argumentos, longitud)
        MOV r2, r1
        LOADI r1, 1
        LOADI r0, 6
        SYSCALL
        LOADI r0, 6            ; write(1, "\\n", 1)
        LOADI r1, 1
        LOADI r2, salto
        LOADI r3, 1
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
salto:
        .string "\\n"
"""

MKDIR_SOURCE = f"""
        LOADI r0, 15           ; mkdir(ruta)
        SYSCALL
        ADDI r0, 1
        JZ r0, error
{EXIT_OK}
{_error_exit("mkdir: no puedo crearlo")}
"""

WRITE_FILE_SOURCE = f"""
        LOADI r0, 12           ; open(ruta, 1): para escribir
        LOADI r2, 1
        SYSCALL
        LOADI r3, {FD_VARIABLE}
        STORE r0, [r3]
        ADDI r0, 1
        JZ r0, error
bucle:
        LOADI r0, 13           ; read(0, buffer, {BUFFER_SIZE}): una línea del teclado
        LOADI r1, 0
        LOADI r2, {BUFFER}
        LOADI r3, {BUFFER_SIZE}
        SYSCALL
        JZ r0, cerrar          ; no hay más líneas
        MOV r3, r0
        ADDI r0, -1
        JZ r0, cerrar          ; solo un salto de línea: línea vacía
        LOADI r0, {FD_VARIABLE}
        LOAD r1, [r0]
        LOADI r0, 6            ; write(fd, buffer, n)
        LOADI r2, {BUFFER}
        SYSCALL
        JMP bucle
cerrar:
        LOADI r3, {FD_VARIABLE}
        LOAD r1, [r3]
        LOADI r0, 14           ; close(fd)
        SYSCALL
{EXIT_OK}
{_error_exit("escribe: no puedo abrir el fichero")}
"""

UTILITIES = {
    "cat": CAT_SOURCE,
    "ls": LS_SOURCE,
    "echo": ECHO_SOURCE,
    "mkdir": MKDIR_SOURCE,
    "escribe": WRITE_FILE_SOURCE,
}


def install_utilities(kernel):
    """Deja todos los programas en el catálogo de exec."""
    from .assembler import assemble

    for name, source in UTILITIES.items():
        kernel.install_program(name, assemble(source))


def make_script_source(commands):
    """Un programa que ejecuta órdenes una detrás de otra, como un guion.

    Para cada orden: la escribe precedida de "$ ", hace fork, el hijo hace
    exec de la orden y el padre espera a que termine.
    """
    parts = []
    for index, command in enumerate(commands):
        shown = f"$ {command}\\n"
        shown_length = len(f"$ {command}\n".encode("utf-8"))
        parts.append(f"""
orden{index}:
        LOADI r0, 6            ; write(1, "$ {command}", ...)
        LOADI r1, 1
        LOADI r2, texto{index}
        LOADI r3, {shown_length}
        SYSCALL
        LOADI r0, 3            ; fork()
        SYSCALL
        JZ r0, hijo{index}
        LOADI r0, 4            ; wait()
        SYSCALL
        JMP orden{index + 1}
hijo{index}:
        LOADI r0, 5            ; exec("{command}")
        LOADI r1, linea{index}
        SYSCALL
        LOADI r0, 0            ; exec ha fallado: exit(1)
        LOADI r1, 1
        SYSCALL
texto{index}:
        .string "{shown}"
linea{index}:
        .string "{command}"
""")
    parts.append(f"""
orden{len(commands)}:
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
""")
    return "".join(parts)
