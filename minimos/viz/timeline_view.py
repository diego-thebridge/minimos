# Capítulo 2 del libro: book/02-planificacion.md (sección "Ejecútalo").
#
# Dibuja un diagrama de Gantt: una fila por proceso y una columna por cada
# instrucción ejecutada. Un "█" significa "en ese momento la CPU era suya".
#
# Se construye leyendo la traza: cada evento "dispatch" del kernel marca el
# momento en que un proceso recibe la CPU, y el siguiente "dispatch" o "idle"
# marca cuándo la suelta.


def build_cpu_intervals(trace, final_instruction_count):
    """Devuelve una lista de (pid, desde, hasta) con quién tuvo la CPU."""
    intervals = []
    running_pid = None
    started_at = 0
    for event in trace.events:
        if event.source != "kernel" or event.kind not in ("dispatch", "idle"):
            continue
        if running_pid is not None and event.instruction_count > started_at:
            intervals.append((running_pid, started_at, event.instruction_count))
        details = dict(event.details)
        running_pid = details.get("pid") if event.kind == "dispatch" else None
        started_at = event.instruction_count
    if running_pid is not None and final_instruction_count > started_at:
        intervals.append((running_pid, started_at, final_instruction_count))
    return intervals


def format_timeline(trace, processes, final_instruction_count, width=72):
    """Dibuja el diagrama. Si hay más instrucciones que `width`, agrupa."""
    if final_instruction_count == 0:
        return "(no se ejecutó ninguna instrucción)"
    instructions_per_column = max(1, -(-final_instruction_count // width))
    column_count = -(-final_instruction_count // instructions_per_column)
    intervals = build_cpu_intervals(trace, final_instruction_count)

    lines = []
    for process in processes:
        row = ["·"] * column_count
        for pid, start, end in intervals:
            if pid != process.pid:
                continue
            for instruction in range(start, end):
                row[instruction // instructions_per_column] = "█"
        lines.append(f"{process.name:>10} │{''.join(row)}│")

    if instructions_per_column == 1:
        scale = "cada columna = 1 instrucción"
    else:
        scale = f"cada columna = {instructions_per_column} instrucciones"
    lines.append(f"{'':>10}  0{'':<{max(0, column_count - len(str(final_instruction_count)) - 1)}}{final_instruction_count}")
    lines.append(f"{'':>10}  ({scale})")
    return "\n".join(lines)
