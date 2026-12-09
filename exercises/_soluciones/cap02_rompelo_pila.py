# Solución del ejercicio cap02_rompelo_pila.
#
# Con una pila, el proceso al que se le acaba el turno vuelve encima de todo
# y el planificador lo elige otra vez. El último en llegar (medio) acapara la
# CPU hasta terminar; luego corto, y largo al final. El reloj interrumpe, sí,
# pero el kernel siempre devuelve la CPU al mismo: interrumpir no sirve de
# nada si la política no es justa.


class StackScheduler:
    def __init__(self):
        self.stack = []

    def add_ready_process(self, process):
        self.stack.append(process)

    def choose_next_process(self):
        if not self.stack:
            return None
        return self.stack.pop()

    def waiting_processes(self):
        return list(reversed(self.stack))


ORDEN_DE_FIN = ["medio", "corto", "largo"]
