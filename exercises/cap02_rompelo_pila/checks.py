# Comprobaciones del ejercicio. Reciben tu planificador y tus respuestas.

from minimos.kernel.process import Process

from .escenarios import run_demo_workload, run_starvation


def check_is_a_stack(solution):
    scheduler = solution.StackScheduler()
    first, second, third = Process(pid=1), Process(pid=2), Process(pid=3)
    for process in (first, second, third):
        scheduler.add_ready_process(process)
    assert [process.pid for process in scheduler.waiting_processes()] == [3, 2, 1]
    assert scheduler.choose_next_process() is third
    assert scheduler.choose_next_process() is second
    assert scheduler.choose_next_process() is first
    assert scheduler.choose_next_process() is None


def check_prediction(solution, answers):
    _machine, _kernel, _trace, order = run_demo_workload(solution.StackScheduler())
    assert answers.ORDEN_DE_FIN is not None, "falta tu predicción en respuestas.py"
    assert list(answers.ORDEN_DE_FIN) == order, "tu predicción no coincide; ejecuta observar.py y piensa por qué"


def check_starvation(solution):
    machine, victim = run_starvation(solution.StackScheduler())
    assert machine.timer_interrupts > 0, "el reloj tenía que seguir interrumpiendo"
    assert victim.output == [], "con una pila, la víctima no debería llegar a imprimir"
