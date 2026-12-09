# Ejecuta la demo del capítulo 3 con tu fork roto.
#   python -m exercises.cap03_rompelo_fork.observar

from minimos.viz.trace_view import describe_event

from .escenario import run_scenario
from .roto import broken_fork


def main():
    kernel, trace = run_scenario(broken_fork)
    names = {}
    for event in trace.events:
        details = dict(event.details)
        if event.kind == "spawn":
            names[details["pid"]] = details["name"]
        if event.source == "kernel" and event.kind in ("syscall", "exit", "wakeup"):
            print("  " + describe_event(event, names))
    print(f"\nConsola: {kernel.console.output!r}")
    print(f"print_number imprimió: {[number for _pid, number in kernel.printed_numbers]}")


if __name__ == "__main__":
    main()
