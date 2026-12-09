# Capítulo 2 del libro: book/02-planificacion.md.
#
# El planificador decide qué proceso usa la CPU a continuación.
#
# Esta versión es round-robin, la más sencilla que es justa: los procesos
# listos hacen cola y cada uno, por turno, usa la CPU durante un "quantum"
# (el intervalo del reloj). Cuando se le acaba, vuelve al final de la cola.
#
# Cualquier planificador del kernel tiene que ofrecer estos dos métodos:
#   add_ready_process(proceso)  -> el proceso pasa a esperar su turno.
#   choose_next_process()       -> devuelve el siguiente (o None si no hay).

from collections import deque


class RoundRobinScheduler:
    def __init__(self):
        self.ready_queue = deque()

    def add_ready_process(self, process):
        """Pone al proceso al final de la cola."""
        self.ready_queue.append(process)

    def choose_next_process(self):
        """Saca al primero de la cola. None si la cola está vacía."""
        if not self.ready_queue:
            return None
        return self.ready_queue.popleft()

    def waiting_processes(self):
        """Los procesos en cola, en orden, para la visualización."""
        return list(self.ready_queue)
