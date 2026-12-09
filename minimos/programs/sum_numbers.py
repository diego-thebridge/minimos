# Capítulo 0 del libro: book/00-la-maquina.md (demo "Ejecútalo").
#
# Programa para la máquina desnuda, sin sistema operativo: suma 1 + 2 + ... + n,
# guarda el resultado en memoria y luego intenta apagar la CPU con HALT.
# Como corre en modo usuario, HALT está prohibida y salta una trampa.

RESULT_ADDRESS = 0x80


def make_sum_numbers_source(n):
    return f"""
        LOADI r1, {n}          ; r1 = n, el número que vamos a sumar
        LOADI r2, 0            ; r2 = total acumulado
    bucle:
        ADD r2, r1             ; total = total + r1
        ADDI r1, -1            ; r1 = r1 - 1
        JNZ r1, bucle          ; mientras r1 no sea 0, repetimos
        LOADI r3, {RESULT_ADDRESS}       ; r3 = dirección donde guardar el total
        STORE r2, [r3]         ; memoria[r3] = total
        HALT                   ; prohibido en modo usuario: trampa
    """
