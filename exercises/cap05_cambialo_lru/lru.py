# Capítulo 5 · Ejercicio "cámbialo": reemplazo LRU.
# Enunciado en enunciado.md, en esta misma carpeta.
#
# Completa los cuatro métodos. Mira FifoPolicy en
# minimos/kernel/replacement.py para ver qué hace cada uno.


class LruPolicy:
    name = "LRU"

    def __init__(self):
        pass

    def loaded(self, key, now):
        raise NotImplementedError("escribe aquí tu LRU")

    def used(self, key, now):
        raise NotImplementedError("escribe aquí tu LRU")

    def forget(self, key):
        raise NotImplementedError("escribe aquí tu LRU")

    def choose_victim(self, candidates):
        raise NotImplementedError("escribe aquí tu LRU")
