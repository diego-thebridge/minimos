# Capítulo 5 del libro: book/05-memoria-virtual.md.
#
# Dibuja el simulador de reemplazo como una tabla: una columna por acceso y
# una fila por marco. Los fallos se marcan con un asterisco.


def format_simulation(steps, frame_count):
    width = 4
    header = "  acceso " + "".join(f"{step.page:>{width}}" for step in steps)
    lines = [header]
    for frame in range(frame_count):
        cells = []
        for step in steps:
            page = step.frames[frame]
            cells.append(f"{'·' if page is None else page:>{width}}")
        lines.append(f"  marco {frame}" + "".join(cells))
    marks = "".join(f"{'' if step.hit else '*':>{width}}" for step in steps)
    lines.append("  fallo  " + marks)
    lines.append("  sale   " + "".join(f"{'' if step.victim is None else step.victim:>{width}}" for step in steps))
    return "\n".join(lines)
