# Capítulo 2 · Ejercicio "rómpelo": una pila en vez de una cola.
# Enunciado en enunciado.md, en esta misma carpeta.


class StackScheduler:
    def __init__(self):
        self.stack = []

    def add_ready_process(self, process):
        raise NotImplementedError("escribe aquí add_ready_process")

    def choose_next_process(self):
        raise NotImplementedError("escribe aquí choose_next_process")

    def waiting_processes(self):
        raise NotImplementedError("escribe aquí waiting_processes")
