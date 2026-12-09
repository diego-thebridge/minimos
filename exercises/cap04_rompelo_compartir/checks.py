# Comprobaciones del ejercicio. Reciben tu copy_memory rota y tus respuestas.

from .escenario import run_scenario


def check_memory_is_shared(broken_module):
    kernel, _repeated = run_scenario(broken_module.broken_copy_memory)
    printed = [number for _pid, number in kernel.printed_numbers]
    assert printed != [0], "el padre no ve lo que escribe el hijo: todavía copias la memoria"


def check_answer(broken_module, answers):
    kernel, repeated = run_scenario(broken_module.broken_copy_memory)
    printed = [number for _pid, number in kernel.printed_numbers]
    assert answers.NUMERO_IMPRESO is not None, "falta NUMERO_IMPRESO en respuestas.py"
    assert answers.MARCOS_LIBERADOS_DOS_VECES is not None, "falta MARCOS_LIBERADOS_DOS_VECES"
    assert [answers.NUMERO_IMPRESO] == printed, "el número no coincide; ejecuta observar.py"
    assert answers.MARCOS_LIBERADOS_DOS_VECES == len(repeated), (
        "los marcos repetidos no coinciden; piensa quién libera cada marco al terminar"
    )
