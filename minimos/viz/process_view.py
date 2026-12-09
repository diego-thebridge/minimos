# Capítulo 1 del libro: book/01-procesos.md (sección "Ejecútalo").
#
# Dibuja la tabla de procesos: una fila por proceso con su estado y los
# registros que el kernel tiene guardados en su ficha.

from minimos.kernel.process import ProcessState


def format_process_table(kernel):
    header = f"  {'pid':>3}  {'nombre':<10} {'estado':<11} {'pc':>4}   registros guardados"
    lines = [header]
    for process in kernel.process_table.live_processes():
        context = process.saved_context
        registers = "  ".join(f"r{index}={value:>5}" for index, value in enumerate(context.registers))
        marker = "▶" if process is kernel.current_process else " "
        if process.state == ProcessState.ZOMBIE:
            registers = f"(terminó con código {process.exit_status})"
        lines.append(
            f"{marker} {process.pid:>3}  {process.name:<10} {process.state.value:<11} "
            f"{context.program_counter:>4}   {registers}"
        )
    return "\n".join(lines)


def format_ready_queue(scheduler):
    names = [f"{process.name}(pid {process.pid})" for process in scheduler.waiting_processes()]
    if not names:
        return "cola de listos: (vacía)"
    return "cola de listos: " + " → ".join(names)
