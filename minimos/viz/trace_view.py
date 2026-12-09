# Capítulos 0 a 5 del libro.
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
        if details.get("parent") is not None:
            return f"{when} kernel  → fork: {name(details['parent'])} crea a {name(details['pid'])}"
        return f"{when} kernel  → crea {name(details['pid'])}"
    if event.kind == "syscall":
        return f"{when} {name(details['pid'])} → {format_syscall(details)}"
    if event.kind == "sleep":
        return f"{when} kernel  → {name(details['pid'])} se duerme esperando {details['channel']}"
    if event.kind == "wakeup":
        return f"{when} kernel  → despierta a {name(details['pid'])}"
    if event.kind == "exec":
        return f"{when} kernel  → {name(details['pid'])} cambia su programa por «{details['name']}»"
    if event.kind == "deadlock":
        return f"{when} kernel  → ¡bloqueo! todos los procesos duermen: {details['sleeping']}"
    if event.kind == "dispatch":
        return f"{when} kernel  → cambio de contexto: {name(details['previous_pid'])} ⇒ {name(details['pid'])}"
    if event.kind == "print":
        return f"{when} kernel  → {name(details['pid'])} imprime {details['number']}"
    if event.kind == "exit":
        reason = f": {details['reason']}" if details.get("reason") else ""
        return f"{when} kernel  → {name(details['pid'])} termina con código {details['status']}{reason}"
    if event.kind == "idle":
        return f"{when} kernel  → no queda ningún proceso listo"
    if event.kind == "swap_out":
        how = "la copia al disco" if details["written"] else "no la copia: el disco ya la tiene igual"
        return (f"{when} kernel  → saca la página {details['page']} de {name(details['pid'])} "
                f"del marco {details['frame']} al hueco {details['slot']} ({how})")
    if event.kind == "swap_in":
        return (f"{when} kernel  → trae la página {details['page']} de {name(details['pid'])} "
                f"del hueco {details['slot']} al marco {details['frame']}")
    if event.kind == "halt":
        return f"{when} máquina → apagada"
    return f"{when} {event.source} → {event.kind} {details}"


def format_syscall(details):
    """Escribe una llamada como 'write(1, 100, 6) = 6'."""
    name = details["name"]
    first, second, third = details["args"]
    if name in ("fork", "wait", "getpid"):
        call = f"{name}()"
    elif name in ("exit", "print_number", "exec", "sbrk"):
        call = f"{name}({first})"
    else:
        call = f"{name}({first}, {second}, {third})"
    result = details["result"]
    if result is None and name == "wait":
        return f"{call}   … no hay hijos terminados: se duerme"
    if result is None and name == "exec":
        return f"{call}   … no vuelve: empieza el programa nuevo"
    if result is None:
        return call
    if result == 0xFFFF:
        return f"{call} = -1"
    return f"{call} = {result}"
