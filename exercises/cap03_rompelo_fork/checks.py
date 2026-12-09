# Comprobaciones del ejercicio. Reciben tu fork roto y tus respuestas.

from .escenario import run_scenario


def check_fork_is_broken(broken_module):
    kernel, _trace = run_scenario(broken_module.broken_fork)
    assert "hola" not in kernel.console.output, (
        "el hijo ha llegado a hacer exec: tu fork todavía le devuelve 0"
    )


def check_answer(broken_module, answers):
    kernel, _trace = run_scenario(broken_module.broken_fork)
    observed = [number for _pid, number in kernel.printed_numbers]
    assert answers.NUMEROS_IMPRESOS is not None, "falta tu respuesta en respuestas.py"
    assert list(answers.NUMEROS_IMPRESOS) == observed, "no coincide; ejecuta observar.py y repasa"
