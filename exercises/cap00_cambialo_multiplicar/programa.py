# Capítulo 0 · Ejercicio "cámbialo": multiplicar sumando.
# Enunciado en enunciado.md, en esta misma carpeta.

RESULT_ADDRESS = 0x80


def make_multiply_source(a, b):
    """Devuelve un programa que guarda a * b en RESULT_ADDRESS y hace HALT."""
    # Escribe aquí tu programa. Este de ejemplo guarda siempre un 0.
    return f"""
        LOADI r2, 0
        LOADI r3, {RESULT_ADDRESS}
        STORE r2, [r3]
        HALT
    """
