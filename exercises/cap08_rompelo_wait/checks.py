# Comprobaciones del ejercicio. Reciben tu shell rota y tu respuesta.

from .escenario import run_scenario


def check_is_broken(broken_module):
    _output, echoes = run_scenario(broken_module.RUN_COMMAND)
    assert echoes < 10, "salen los diez ecos: tu shell todavía espera a sus hijos"


def check_answer(broken_module, answers):
    assert answers.ECOS_QUE_SALEN is not None, "falta tu respuesta en respuestas.py"
    _output, echoes = run_scenario(broken_module.RUN_COMMAND)
    assert answers.ECOS_QUE_SALEN == echoes, "no coincide; ejecuta observar.py"
