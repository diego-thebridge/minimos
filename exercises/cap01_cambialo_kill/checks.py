# Comprobaciones del ejercicio. Reciben el módulo con tu solución.

from minimos.kernel import ProcessState
from minimos.programs.counter import make_counter_source
from tests.helpers import make_kernel, spawn_source


def spawn_three_counters(kernel):
    return [
        spawn_source(kernel, "A", make_counter_source(1, 5)),
        spawn_source(kernel, "B", make_counter_source(100, 5)),
        spawn_source(kernel, "C", make_counter_source(200, 5)),
    ]


def check_kill_before_running(solution):
    _machine, kernel, _trace = make_kernel(quantum=5)
    free_frames_at_start = kernel.frame_allocator.free_frame_count()
    process_a, process_b, process_c = spawn_three_counters(kernel)

    assert solution.kill_process(kernel, process_b.pid) is True
    kernel.run()

    assert process_b.output == [], "B no debería haber llegado a ejecutarse"
    assert process_b.state == ProcessState.ZOMBIE
    assert process_b.exit_status == solution.KILLED_EXIT_STATUS
    assert process_a.output == [1, 2, 3, 4, 5]
    assert process_c.output == [200, 201, 202, 203, 204]
    assert kernel.frame_allocator.free_frame_count() == free_frames_at_start, "no se liberó toda la memoria"


def check_kill_while_waiting_in_queue(solution):
    _machine, kernel, _trace = make_kernel(quantum=5)
    process_a, process_b, process_c = spawn_three_counters(kernel)
    results = []

    def kill_b_when_it_leaves_the_cpu(kernel, previous_process, next_process):
        if previous_process is process_b and not results:
            results.append(solution.kill_process(kernel, process_b.pid))

    kernel.context_switch_observers.append(kill_b_when_it_leaves_the_cpu)
    kernel.run()

    assert results == [True]
    assert 0 < len(process_b.output) < 5, "B tenía que morir a medias"
    assert process_b.output == [100 + index for index in range(len(process_b.output))]
    assert process_a.output == [1, 2, 3, 4, 5]
    assert process_c.output == [200, 201, 202, 203, 204]


def check_cannot_kill_what_does_not_exist(solution):
    _machine, kernel, _trace = make_kernel()
    process = spawn_source(kernel, "A", make_counter_source(1, 1))
    assert solution.kill_process(kernel, 999) is False
    kernel.run()
    assert solution.kill_process(kernel, process.pid) is False, "ya había terminado"
    assert process.exit_status == 0


def check_does_not_kill_the_running_process(solution):
    _machine, kernel, _trace = make_kernel(quantum=5)
    process_a, _process_b, _process_c = spawn_three_counters(kernel)
    results = []

    def try_to_kill_the_one_entering(kernel, previous_process, next_process):
        if next_process is process_a and not results:
            results.append(solution.kill_process(kernel, process_a.pid))

    kernel.context_switch_observers.append(try_to_kill_the_one_entering)
    kernel.run()
    assert results == [False]
    assert process_a.output == [1, 2, 3, 4, 5]
