# Comprobaciones del ejercicio. Reciben tu evict_page rota y tu respuesta.

from .escenario import run_scenario


def printed_numbers(broken_module):
    kernel, _trace = run_scenario(broken_module.broken_evict_page)
    return [number for _pid, number in kernel.printed_numbers]


def check_is_broken(broken_module):
    assert printed_numbers(broken_module) != [5], (
        "el contador sigue llegando a 5: tu evict_page todavía escribe las páginas cambiadas"
    )


def check_answer(broken_module, answers):
    assert answers.NUMERO_IMPRESO is not None, "falta tu respuesta en respuestas.py"
    assert [answers.NUMERO_IMPRESO] == printed_numbers(broken_module), (
        "no coincide; ejecuta observar.py y sigue a la página A"
    )
