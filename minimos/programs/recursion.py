# Capítulo 4 del libro: book/04-paginacion.md (sección "La pila").
#
# Una suma recursiva: suma(n) = n + suma(n - 1), con suma(0) = 0.
#
# Cada llamada deja dos palabras en la pila: la dirección de vuelta (CALL)
# y su propio n (PUSH), que necesita después de que vuelva la llamada de
# dentro. Son 4 bytes por nivel. Con n = 100 la pila usa 404 bytes, dos
# páginas. Con n = 300 necesitaría 1204, más de los 1024 que caben entre
# 0xEC00 y 0xF000: desbordamiento de pila.

DEEP_ENOUGH = 100
TOO_DEEP = 300
BYTES_PER_LEVEL = 4


def make_recursive_sum_source(n):
    return f"""
        LOADI r1, {n}
        CALL suma              ; r0 = suma(n)
        MOV r1, r0
        LOADI r0, 1            ; imprime el resultado
        SYSCALL
        LOADI r0, 0            ; exit(0)
        LOADI r1, 0
        SYSCALL

; suma: recibe n en r1 y devuelve n + (n-1) + ... + 0 en r0.
suma:
        JNZ r1, sigue
        LOADI r0, 0            ; suma(0) = 0
        RET
sigue:
        PUSH r1                ; guardamos n: la llamada de dentro pisa r1
        ADDI r1, -1
        CALL suma              ; r0 = suma(n - 1)
        POP r1                 ; recuperamos nuestro n
        ADD r0, r1             ; r0 = n + suma(n - 1)
        RET
"""
