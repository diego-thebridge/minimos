# Capítulo 5 del libro: book/05-memoria-virtual.md (sección "¿A quién echamos?").
#
# Una política de reemplazo decide qué página sale de la RAM cuando hace
# falta sitio. Aquí está FIFO: sale la que lleva más tiempo dentro.
#
# Todas las políticas tienen los mismos cuatro métodos. Trabajan con
# "claves": en el simulador de abajo, una clave es un número de página; en
# el kernel, un número de marco. A la política le da igual.
#
#   loaded(key, now)          la clave acaba de entrar en la RAM
#   used(key, now)            se ha usado (el kernel lo sabe por la marca "usada")
#   forget(key)               ha salido de la RAM: olvídala
#   choose_victim(candidates) elige qué clave sale, de entre las candidatas
#
# `now` es un reloj: en el simulador, la posición en la lista de accesos; en
# el kernel, el número de instrucciones ejecutadas.

from dataclasses import dataclass


class FifoPolicy:
    """Primero en entrar, primero en salir."""

    name = "FIFO"

    def __init__(self):
        self.arrival_order = []  # La primera es la que lleva más tiempo dentro.

    def loaded(self, key, now):
        self.arrival_order.append(key)

    def used(self, key, now):
        pass  # A FIFO le da igual si una página se usa mucho o poco.

    def forget(self, key):
        if key in self.arrival_order:
            self.arrival_order.remove(key)

    def choose_victim(self, candidates):
        for key in self.arrival_order:
            if key in candidates:
                return key
        return None


@dataclass
class Step:
    """Un paso del simulador: qué página se pidió y qué pasó."""

    page: int
    hit: bool            # True si ya estaba en la RAM.
    victim: int          # La página que salió para hacerle sitio, o None.
    frames: tuple        # Qué hay en cada marco después del paso (None = vacío).


def simulate(policy, references, frame_count):
    """Simula una lista de accesos a páginas con `frame_count` marcos.

    No usa la máquina ni el kernel: es la cuenta de la vieja, para ver una
    política trabajar sobre una lista de accesos. Devuelve una lista de Step.
    """
    frames = [None] * frame_count
    steps = []
    for now, page in enumerate(references):
        if page in frames:
            policy.used(page, now)
            steps.append(Step(page, True, None, tuple(frames)))
            continue
        victim = None
        if None in frames:
            slot = frames.index(None)
        else:
            victim = policy.choose_victim(set(frames))
            policy.forget(victim)
            slot = frames.index(victim)
        frames[slot] = page
        policy.loaded(page, now)
        steps.append(Step(page, False, victim, tuple(frames)))
    return steps


def count_faults(steps):
    return sum(1 for step in steps if not step.hit)
