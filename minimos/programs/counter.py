# Capítulo 1 del libro: book/01-procesos.md.
#
# Un contador: imprime first_value, first_value + 1, ... (how_many números)
# y termina. Usa dos llamadas al sistema:
#   - llamada 1 (imprimir): imprime el número que hay en r1.
#   - llamada 0 (exit): termina el proceso con el código que hay en r1.
#
# El valor del contador vive en el registro r2. Si el kernel no guardase bien
# los registros al cambiar de proceso, el contador se volvería loco.


def make_counter_source(first_value, how_many):
    return f"""
        LOADI r2, {first_value}        ; r2 = valor actual del contador
        LOADI r3, {how_many}           ; r3 = cuántos números faltan
    bucle:
        LOADI r0, 1            ; llamada al sistema 1: imprimir
        MOV r1, r2             ; ...el valor de r2
        SYSCALL
        ADDI r2, 1             ; siguiente valor
        ADDI r3, -1            ; uno menos por imprimir
        JNZ r3, bucle
        LOADI r0, 0            ; llamada al sistema 0: exit
        LOADI r1, 0            ; código de salida 0 (todo bien)
        SYSCALL
    """
