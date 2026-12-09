# Solución del ejercicio cap00_rompelo_trampas.

SYSTEM_CALL_SOURCE = """
    SYSCALL
"""

# JMP salta a los datos: la CPU los lee como si fueran una instrucción.
# 0xFF no es ningún opcode, así que salta la trampa.
GARBAGE_SOURCE = """
    NOP
    JMP datos
datos:
    .word 0xFF00
    .word 0x0000
"""

# Leemos de la dirección 0x1000 (página 16), que no está en la tabla.
PAGE_FAULT_SOURCE = """
    LOADI r1, 0x1000
    LOAD r2, [r1]
"""

# NOP (4 bytes) + JMP (4 bytes): los datos empiezan en la dirección 8.
PC_DE_LA_TRAMPA_DE_BASURA = 8
