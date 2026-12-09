from minimos.demos.chapter_02_scheduling import build_scenario, finishing_order
from minimos.kernel import RoundRobinScheduler
from minimos.kernel.process import Process
from minimos.programs.busy_loop import make_busy_loop_source, make_infinite_loop_source
from minimos.programs.counter import make_counter_source

from .helpers import make_kernel, spawn_source


def test_round_robin_serves_in_arrival_order():
    scheduler = RoundRobinScheduler()
    first, second, third = Process(pid=1), Process(pid=2), Process(pid=3)
    for process in (first, second, third):
        scheduler.add_ready_process(process)
    assert scheduler.choose_next_process() is first
    scheduler.add_ready_process(first)  # Vuelve al final de la cola.
    assert [process.pid for process in scheduler.waiting_processes()] == [2, 3, 1]


def test_empty_queue_returns_none():
    assert RoundRobinScheduler().choose_next_process() is None


def test_short_job_finishes_first_with_round_robin():
    _machine, kernel, trace = build_scenario(quantum=8)
    kernel.run()
    assert finishing_order(kernel, trace) == ["corto", "medio", "largo"]


def test_without_preemption_order_is_arrival_order():
    # Con un quantum enorme, el reloj nunca interrumpe: cada proceso corre
    # hasta terminar, en orden de llegada (FIFO).
    _machine, kernel, trace = build_scenario(quantum=10_000)
    kernel.run()
    assert finishing_order(kernel, trace) == ["largo", "corto", "medio"]


def test_infinite_loop_cannot_starve_the_others():
    machine, kernel, _trace = make_kernel(quantum=5)
    spawn_source(kernel, "egoísta", make_infinite_loop_source())
    victim = spawn_source(kernel, "víctima", make_counter_source(1, 3))
    kernel.run(max_instructions=500)
    assert victim.output == [1, 2, 3]
    assert machine.instructions_executed == 500  # El egoísta sigue vivo.


def test_each_turn_lasts_at_most_one_quantum():
    quantum = 6
    _machine, kernel, trace = build_scenario(quantum=quantum)
    kernel.run()
    dispatch_times = [event.instruction_count for event in trace.events_of_kind("dispatch")]
    turn_lengths = [later - earlier for earlier, later in zip(dispatch_times, dispatch_times[1:])]
    assert max(turn_lengths) <= quantum


def test_busy_loop_takes_the_documented_number_of_instructions():
    machine, kernel, _trace = make_kernel(quantum=10_000)
    spawn_source(kernel, "solo", make_busy_loop_source(10, 1))
    kernel.run()
    assert machine.instructions_executed == 2 * 10 + 7
