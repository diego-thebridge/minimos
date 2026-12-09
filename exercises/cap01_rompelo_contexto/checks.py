# Comprobaciones del ejercicio. Reciben tu kernel roto y tus respuestas.

from .escenario import COUNT, run_scenario


def first_wrong_number(output, first_value):
    for position, number in enumerate(output):
        if number != first_value + position:
            return number
    return None


def check_kernel_is_broken_as_asked(broken_kernel_module):
    _kernel, process_a, _process_b = run_scenario(broken_kernel_module.BrokenKernel)
    assert process_a.output[:1] == [1], "A debería empezar bien: su primer turno no depende de nadie"
    assert process_a.output != list(range(1, COUNT + 1)), (
        "A ha impreso justo lo correcto: tu BrokenKernel todavía restaura los registros"
    )


def check_answer_matches_observation(broken_kernel_module, answers):
    _kernel, process_a, _process_b = run_scenario(broken_kernel_module.BrokenKernel)
    observed = first_wrong_number(process_a.output, first_value=1)
    assert answers.PRIMER_NUMERO_EXTRANO_DE_A is not None, "falta tu respuesta en respuestas.py"
    assert answers.PRIMER_NUMERO_EXTRANO_DE_A == observed, "vuelve a ejecutar observar.py y mira la salida de A"
