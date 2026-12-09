# Solución del ejercicio cap00_cambialo_multiplicar.

RESULT_ADDRESS = 0x80


def make_multiply_source(a, b):
    return f"""
        LOADI r1, {a}          ; lo que sumamos cada vez
        LOADI r2, 0            ; total
        LOADI r3, {b}          ; vueltas que faltan
        JZ r3, guardar         ; si b = 0, no hay nada que sumar
    bucle:
        ADD r2, r1
        ADDI r3, -1
        JNZ r3, bucle
    guardar:
        LOADI r3, {RESULT_ADDRESS}
        STORE r2, [r3]
        HALT
    """
