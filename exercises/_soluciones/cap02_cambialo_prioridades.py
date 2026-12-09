# Solución del ejercicio cap02_cambialo_prioridades.
#
# Guardamos a los que esperan en una lista, en orden de llegada. Para elegir,
# recorremos la lista y nos quedamos con el primero de prioridad máxima: como
# la lista está en orden de llegada, en caso de empate gana el que más espera.


class PriorityScheduler:
    def __init__(self):
        self.waiting = []

    def add_ready_process(self, process):
        self.waiting.append(process)

    def choose_next_process(self):
        if not self.waiting:
            return None
        best = self.waiting[0]
        for process in self.waiting:
            if process.priority > best.priority:
                best = process
        self.waiting.remove(best)
        return best

    def waiting_processes(self):
        # sorted() es estable: entre iguales respeta el orden de llegada.
        return sorted(self.waiting, key=lambda process: -process.priority)
