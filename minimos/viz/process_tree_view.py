# Capítulo 3 del libro: book/03-llamadas-al-sistema.md (sección "Ejecútalo").
#
# Dibuja los procesos como un árbol: cada hijo debajo de su padre.


def format_process_tree(kernel):
    processes = kernel.process_table.live_processes()
    pids = {process.pid for process in processes}
    lines = []

    def draw(process, depth):
        indent = "    " * depth + ("└── " if depth else "")
        lines.append(f"  {indent}{process.name} (pid {process.pid}, {process.state.value})")
        for child in processes:
            if child.parent_pid == process.pid:
                draw(child, depth + 1)

    for process in processes:
        if process.parent_pid is None or process.parent_pid not in pids:
            draw(process, 0)
    return "\n".join(lines)
