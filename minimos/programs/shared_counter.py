# Capítulo 6 del libro: book/06-concurrencia.md.
#
# Un padre y un hijo suman 1 a un contador compartido, cada uno ITERATIONS
# veces. Al final el padre espera al hijo e imprime el contador. Si todo va
# bien, imprime 2 × ITERATIONS.
#
# La página compartida está en 0xF000:
#   0xF000  el contador
#   0xF002  el cerrojo: 0 = libre, 1 = cogido
#
# La sección crítica (leer, sumar, escribir) va entre ACQUIRE y RELEASE. Hay
# varias versiones de ACQUIRE para comparar.

ITERATIONS = 200
COUNTER_ADDRESS = 0xF000
LOCK_ADDRESS = 0xF002

# Sin cerrojo: nadie protege la sección crítica.
NO_LOCK = ""
NO_UNLOCK = ""

# Cerrojo que gira (spinlock): SWAP pone un 1 y nos dice qué había. Si había
# un 0, el cerrojo estaba libre y ahora es nuestro. Si había un 1, lo tenía
# otro: volvemos a probar.
SPIN_LOCK = f"""
coger:
        LOADI r3, {LOCK_ADDRESS}
        LOADI r0, 1
        SWAP r0, [r3]          ; r0 = lo que había; en memoria queda un 1
        JNZ r0, coger          ; había un 1: está cogido, otra vez
"""

# El mismo cerrojo, pero si está cogido cede la CPU en vez de seguir girando.
SPIN_YIELD_LOCK = f"""
coger:
        LOADI r3, {LOCK_ADDRESS}
        LOADI r0, 1
        SWAP r0, [r3]
        JZ r0, cogido          ; había un 0: es nuestro
        LOADI r0, 9            ; yield(): que corra otro, quizá quien lo tiene
        SYSCALL
        JMP coger
cogido:
"""

UNLOCK = f"""
        LOADI r3, {LOCK_ADDRESS}
        LOADI r0, 0
        STORE r0, [r3]         ; el cerrojo vuelve a estar libre
"""


def make_counter_source(acquire=NO_LOCK, release=NO_UNLOCK, iterations=ITERATIONS):
    return f"""
        LOADI r0, 8            ; shared_page(): la página compartida en 0xF000
        SYSCALL
        LOADI r0, 3            ; fork(): a partir de aquí son dos
        SYSCALL
        LOADI r3, 0x8080
        STORE r0, [r3]         ; guarda lo que devolvió fork (0 en el hijo)
        LOADI r1, {iterations} ; r1 = vueltas que quedan
vuelta:
{acquire}
        LOADI r3, {COUNTER_ADDRESS}
        LOAD r2, [r3]          ; ┐
        ADDI r2, 1             ; │ sección crítica: contador = contador + 1
        STORE r2, [r3]         ; ┘
{release}
        ADDI r1, -1
        JNZ r1, vuelta

        LOADI r3, 0x8080
        LOAD r0, [r3]
        JZ r0, fin             ; el hijo, simplemente, termina
        LOADI r0, 4            ; el padre espera al hijo...
        SYSCALL
        LOADI r3, {COUNTER_ADDRESS}
        LOAD r1, [r3]          ; ...e imprime el contador
        LOADI r0, 1
        SYSCALL
fin:
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
"""
