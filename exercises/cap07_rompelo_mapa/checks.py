# Comprobaciones del ejercicio. Reciben tu allocate_block roto y tu respuesta.

from .escenario import run_scenario


def check_is_broken(broken_module):
    assert run_scenario(broken_module.broken_allocate_block) != "hola mundo\n", (
        "/a.txt sigue intacto: tu allocate_block todavía apunta el bloque en el mapa de bits"
    )


def check_answer(broken_module, answers):
    assert answers.LO_QUE_ENSENA_CAT is not None, "falta tu respuesta en respuestas.py"
    assert answers.LO_QUE_ENSENA_CAT == run_scenario(broken_module.broken_allocate_block), (
        "no coincide; ejecuta observar.py"
    )
