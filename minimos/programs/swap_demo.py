# Capítulo 5 del libro: book/05-memoria-virtual.md (sección "Ejecútalo").
#
# "recorre" pide 4 páginas con sbrk, escribe 1, 2, 3 y 4 al principio de
# cada una, y después vuelve a leerlas y suma lo que encuentra. Si la memoria
# virtual funciona, siempre imprime 10, aunque sus páginas hayan pasado por el
# disco entre la escritura y la lectura.

WALKER_SOURCE = """
        LOADI r0, 7            ; sbrk(1024): cuatro páginas más
        LOADI r1, 1024
        SYSCALL
        MOV r3, r0             ; r3 = 0x8100, la primera página nueva
        LOADI r2, 1            ; r2 = el valor que toca escribir
        LOADI r1, 4            ; r1 = cuántas páginas quedan
escribe:
        STORE r2, [r3]
        ADDI r3, 256           ; a la página siguiente
        ADDI r2, 1
        ADDI r1, -1
        JNZ r1, escribe

        LOADI r3, 0x8100
        LOADI r1, 4
        LOADI r2, 0            ; r2 = la suma
lee:
        LOAD r0, [r3]
        ADD r2, r0
        ADDI r3, 256
        ADDI r1, -1
        JNZ r1, lee

        MOV r1, r2
        LOADI r0, 1            ; print_number(suma)
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
"""

# Una lista de accesos para el simulador: la del libro OSTEP (capítulo 22).
OSTEP_REFERENCES = [0, 1, 2, 0, 1, 3, 0, 3, 1, 2, 1]

# La lista clásica de la anomalía de Belady.
BELADY_REFERENCES = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
