# Comprobaciones del ejercicio. Reciben tu cerrojo roto y tu respuesta.

from .escenario import run_scenario


def check_is_broken(broken_module):
    results = run_scenario(broken_module.ACQUIRE)
    assert any(printed != 400 for printed in results), (
        "con todas las semillas sale 400: tu cerrojo todavía es atómico"
    )


def check_answer(broken_module, answers):
    assert answers.SEMILLAS_CON_400 is not None, "falta tu respuesta en respuestas.py"
    results = run_scenario(broken_module.ACQUIRE)
    assert answers.SEMILLAS_CON_400 == sum(1 for printed in results if printed == 400), (
        "no coincide; ejecuta observar.py"
    )
