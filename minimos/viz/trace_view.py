# Capítulos 0 a 2 del libro.
#
# Convierte los eventos de la traza en frases legibles.

from minimos.machine import TrapKind


def describe_event(event, names_by_pid):
    details = dict(event.details)
    when = f"[{event.instruction_count:>4}]"

    def name(pid):
        if pid is None:
            return "nadie"
        return f"{names_by_pid.get(pid, '?')} (pid {pid})"

    if event.kind == "trap":
        trap_kind = TrapKind[details["trap"]]
        text = f"trampa: {trap_kind.value} en pc={details['pc']}"
        if details.get("detail"):
            text += f" ({details['detail']})"
        return f"{when} máquina → {text}"
    if event.kind == "spawn":
        return f"{when} kernel  → crea {name(details['pid'])}"
    if event.kind == "dispatch":
        return f"{when} kernel  → cambio de contexto: {name(details['previous_pid'])} ⇒ {name(details['pid'])}"
    if event.kind == "print":
        return f"{when} kernel  → {name(details['pid'])} imprime {details['number']}"
    if event.kind == "exit":
        reason = f": {details['reason']}" if details.get("reason") else ""
        return f"{when} kernel  → {name(details['pid'])} termina con código {details['status']}{reason}"
    if event.kind == "idle":
        return f"{when} kernel  → no queda ningún proceso listo"
    if event.kind == "halt":
        return f"{when} máquina → apagada"
    return f"{when} {event.source} → {event.kind} {details}"
