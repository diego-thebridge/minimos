# Comprobaciones del ejercicio. Reciben el módulo con tu solución.

from minimos.demos.chapter_02_scheduling import finishing_order
from minimos.kernel.process import Process
from minimos.programs.busy_loop import make_busy_loop_source
from minimos.programs.counter import make_counter_source
from tests.helpers import make_kernel, spawn_source


def check_highest_priority_first(solution):
    scheduler = solution.PriorityScheduler()
    low = Process(pid=1, priority=1)
    high = Process(pid=2, priority=5)
    lowest = Process(pid=3, priority=0)
    for process in (low, high, lowest):
        scheduler.add_ready_process(process)
    assert [process.pid for process in scheduler.waiting_processes()] == [2, 1, 3]
    assert scheduler.choose_next_process() is high
    assert scheduler.choose_next_process() is low
    assert scheduler.choose_next_process() is lowest
    assert scheduler.choose_next_process() is None


def check_ties_are_round_robin(solution):
    scheduler = solution.PriorityScheduler()
    first = Process(pid=1, priority=5)
    second = Process(pid=2, priority=5)
    scheduler.add_ready_process(first)
    scheduler.add_ready_process(second)
    chosen = scheduler.choose_next_process()
    assert chosen is first, "con empate, primero el que llegó antes"
    scheduler.add_ready_process(chosen)  # Se le acaba el quantum y vuelve.
    assert scheduler.choose_next_process() is second, "con empate, tienen que alternarse"


def check_inside_the_kernel(solution):
    _machine, kernel, trace = make_kernel(quantum=8, scheduler=solution.PriorityScheduler())
    spawn_source(kernel, "largo", make_busy_loop_source(30, 1), priority=10)
    spawn_source(kernel, "corto", make_busy_loop_source(6, 2), priority=1)
    spawn_source(kernel, "medio", make_busy_loop_source(15, 3), priority=5)
    kernel.run()
    assert finishing_order(kernel, trace) == ["largo", "medio", "corto"]


def check_equal_priorities_still_share_the_cpu(solution):
    _machine, kernel, _trace = make_kernel(quantum=5, scheduler=solution.PriorityScheduler())
    spawn_source(kernel, "A", make_counter_source(1, 5), priority=3)
    spawn_source(kernel, "B", make_counter_source(100, 5), priority=3)
    kernel.run()
    pids_in_print_order = [pid for pid, _number in kernel.printed_numbers]
    assert pids_in_print_order != sorted(pids_in_print_order), "A y B deberían alternarse"
