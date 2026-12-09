# Capítulo 2 del libro: book/02-planificacion.md.
#
# Genera la figura gantt-quantum.svg ejecutando el simulador de verdad, así
# la figura siempre coincide con lo que hace el código. Para regenerarla:
#
#   python book/figuras/generar_gantt.py

import sys
from pathlib import Path

# Para poder importar minimos al ejecutar el script desde cualquier sitio.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from minimos.demos.chapter_02_scheduling import build_scenario
from minimos.viz.timeline_view import build_cpu_intervals

QUANTUMS = [(1000, "quantum 1000: el reloj nunca interrumpe (primero en llegar)"),
            (8, "quantum 8: round-robin"),
            (3, "quantum 3: round-robin con turnos muy cortos")]
COLORS = {"largo": "#3b82f6", "corto": "#db2777", "medio": "#059669"}
LEFT_MARGIN = 70
UNIT_WIDTH = 4.8
ROW_HEIGHT = 20
PANEL_HEIGHT = 3 * ROW_HEIGHT + 52


def draw_panel(quantum, title, top):
    machine, kernel, trace = build_scenario(quantum=quantum)
    kernel.run()
    processes = kernel.process_table.live_processes()
    row_of_pid = {process.pid: row for row, process in enumerate(processes)}
    total = machine.instructions_executed
    exits = {dict(event.details)["pid"]: event.instruction_count for event in trace.events_of_kind("exit")}

    parts = [f'<text x="{LEFT_MARGIN}" y="{top + 16}" font-size="13" font-weight="bold" fill="#111827">{title}</text>']
    for process in processes:
        y = top + 26 + row_of_pid[process.pid] * ROW_HEIGHT
        parts.append(f'<text x="{LEFT_MARGIN - 8}" y="{y + 14}" font-size="12" text-anchor="end" fill="#374151">{process.name}</text>')
        parts.append(f'<rect x="{LEFT_MARGIN}" y="{y + 2}" width="{total * UNIT_WIDTH:.1f}" height="{ROW_HEIGHT - 4}" fill="#f3f4f6"/>')
        finish_x = LEFT_MARGIN + exits[process.pid] * UNIT_WIDTH
        parts.append(f'<text x="{finish_x + 4:.1f}" y="{y + 14}" font-size="10" fill="#6b7280">{exits[process.pid]}</text>')
    for pid, start, end in build_cpu_intervals(trace, total):
        name = next(process.name for process in processes if process.pid == pid)
        y = top + 26 + row_of_pid[pid] * ROW_HEIGHT
        x = LEFT_MARGIN + start * UNIT_WIDTH
        width = (end - start) * UNIT_WIDTH
        parts.append(f'<rect x="{x:.1f}" y="{y + 2}" width="{width:.1f}" height="{ROW_HEIGHT - 4}" fill="{COLORS[name]}"/>')
    return "\n".join(parts), total


def main():
    panels = []
    total = 0
    for index, (quantum, title) in enumerate(QUANTUMS):
        panel, total = draw_panel(quantum, title, top=10 + index * PANEL_HEIGHT)
        panels.append(panel)
    width = LEFT_MARGIN + total * UNIT_WIDTH + 40
    height = 10 + len(QUANTUMS) * PANEL_HEIGHT + 20
    axis_y = height - 22
    axis = (f'<line x1="{LEFT_MARGIN}" y1="{axis_y}" x2="{LEFT_MARGIN + total * UNIT_WIDTH}" y2="{axis_y}" stroke="#9ca3af"/>'
            f'<text x="{LEFT_MARGIN}" y="{axis_y + 15}" font-size="11" fill="#6b7280">0</text>'
            f'<text x="{LEFT_MARGIN + total * UNIT_WIDTH}" y="{axis_y + 15}" font-size="11" text-anchor="end" fill="#6b7280">'
            f'{total} instrucciones · el número tras cada barra es cuándo terminó</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height}" '
           f'font-family="Helvetica, Arial, sans-serif">\n<rect width="{width:.0f}" height="{height}" fill="#ffffff"/>\n'
           + "\n".join(panels) + "\n" + axis + "\n</svg>\n")
    output = Path(__file__).with_name("gantt-quantum.svg")
    output.write_text(svg, encoding="utf-8")
    print(f"escrito {output}")


if __name__ == "__main__":
    main()
