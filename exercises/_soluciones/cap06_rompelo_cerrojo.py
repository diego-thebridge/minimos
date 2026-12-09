# Solución del ejercicio cap06_rompelo_cerrojo.
#
# Entre el LOAD que ve el cerrojo libre y el STORE que lo coge hay tres
# instrucciones. Si el reloj salta ahí, el otro proceso también ve el
# cerrojo libre y también entra: los dos están en la sección crítica a la
# vez y se pierden sumas. Pasa con las 10 semillas.

ACQUIRE = """
coger:
        LOADI r3, 0xF002
        LOAD r0, [r3]
        JNZ r0, coger
        LOADI r0, 1
        STORE r0, [r3]
"""


SEMILLAS_CON_400 = 0
