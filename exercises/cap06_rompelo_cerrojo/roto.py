# Capítulo 6 · Ejercicio "rómpelo": un cerrojo sin SWAP.
# Enunciado en enunciado.md, en esta misma carpeta.
#
# Este es el cerrojo que gira del capítulo (SPIN_LOCK en
# minimos/programs/shared_counter.py). Cámbialo por la versión del enunciado,
# que mira el cerrojo con LOAD y lo coge con STORE.

ACQUIRE = """
coger:
        LOADI r3, 0xF002
        LOADI r0, 1
        SWAP r0, [r3]
        JNZ r0, coger
"""
