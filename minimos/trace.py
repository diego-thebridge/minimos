# Capítulo 0 del libro: book/00-la-maquina.md (sección "Determinismo").
#
# El registro de eventos (traza) de una ejecución. La máquina y el kernel
# anotan aquí lo que pasa: interrupciones, cambios de contexto, salidas...
# Sirve para dos cosas:
#   1. La visualización lee la traza para dibujar lo que ha ocurrido.
#   2. Los tests comparan trazas para comprobar que la misma semilla
#      produce siempre exactamente la misma ejecución.

from dataclasses import dataclass, field


@dataclass(frozen=True)
class TraceEvent:
    """Un suceso de la ejecución.

    instruction_count: cuántas instrucciones llevaba ejecutadas la CPU
        cuando ocurrió. Es nuestro "reloj de pared".
    source: quién lo anota, "machine" o "kernel".
    kind: tipo de suceso, por ejemplo "trap" o "dispatch".
    details: datos concretos del suceso, como texto legible.
    """

    instruction_count: int
    source: str
    kind: str
    details: tuple = field(default_factory=tuple)


class Trace:
    """Lista ordenada de eventos. Solo se añaden eventos, nunca se borran."""

    def __init__(self):
        self.events = []

    def record(self, instruction_count, source, kind, **details):
        # Guardamos los detalles como tupla ordenada para que dos trazas
        # iguales se comparen como iguales.
        sorted_details = tuple(sorted(details.items()))
        event = TraceEvent(instruction_count, source, kind, sorted_details)
        self.events.append(event)

    def events_of_kind(self, kind):
        return [event for event in self.events if event.kind == kind]
