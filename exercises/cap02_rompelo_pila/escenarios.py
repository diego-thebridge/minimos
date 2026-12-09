# Los dos escenarios del ejercicio.

from minimos.demos.chapter_02_scheduling import build_scenario, finishing_order
from minimos.programs.busy_loop import make_infinite_loop_source
from minimos.programs.counter import make_counter_source
from tests.helpers import make_kernel, spawn_source


def run_demo_workload(scheduler):
    machine, kernel, trace = build_scenario(quantum=8, scheduler=scheduler)
    kernel.run()
    return machine, kernel, trace, finishing_order(kernel, trace)


def run_starvation(scheduler):
    machine, kernel, _trace = make_kernel(quantum=5, scheduler=scheduler)
    victim = spawn_source(kernel, "víctima", make_counter_source(1, 3))
    spawn_source(kernel, "egoísta", make_infinite_loop_source())
    kernel.run(max_instructions=500)
    return machine, victim
