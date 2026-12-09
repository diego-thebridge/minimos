# Capítulo 0 · Ejercicio "rómpelo": provoca las trampas.
# Enunciado en enunciado.md, en esta misma carpeta.

# 1. Un programa que haga una llamada al sistema.
SYSTEM_CALL_SOURCE = """
    NOP
"""

# 2. Un programa que haga a la CPU ejecutar algo que no es una instrucción.
GARBAGE_SOURCE = """
    NOP
"""

# 3. Un programa que provoque un fallo de página (solo existe la página 0).
PAGE_FAULT_SOURCE = """
    NOP
"""

# ¿Qué pc tendrá la CPU cuando salte la trampa de GARBAGE_SOURCE?
PC_DE_LA_TRAMPA_DE_BASURA = None
