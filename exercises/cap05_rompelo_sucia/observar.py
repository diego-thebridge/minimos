# Ejecuta el contador con tu evict_page rota.
#   python -m exercises.cap05_rompelo_sucia.observar

from minimos.viz.trace_view import describe_event

from .escenario import run_scenario
from .roto import broken_evict_page


def main():
    kernel, trace = run_scenario(broken_evict_page)
    names = {1: "contador"}
    for event in trace.events:
        if event.kind in ("swap_out", "swap_in", "print"):
            details = dict(event.details)
            if event.kind == "print" or details["page"] == 0x81:  # solo la página A
                print("  " + describe_event(event, names))
    print(f"\nprint_number imprimió: {[number for _pid, number in kernel.printed_numbers]}")


if __name__ == "__main__":
    main()
