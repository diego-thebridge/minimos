# Capítulo 2 · Ejercicio "cámbialo": planificación por prioridades.
# Enunciado en enunciado.md, en esta misma carpeta.


class PriorityScheduler:
    def __init__(self):
        self.waiting = []

    def add_ready_process(self, process):
        raise NotImplementedError("escribe aquí add_ready_process")

    def choose_next_process(self):
        raise NotImplementedError("escribe aquí choose_next_process")

    def waiting_processes(self):
        raise NotImplementedError("escribe aquí waiting_processes")
