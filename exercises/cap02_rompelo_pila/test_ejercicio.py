from . import checks, respuestas, stack_scheduler


def test_es_una_pila():
    checks.check_is_a_stack(stack_scheduler)


def test_la_prediccion_acierta():
    checks.check_prediction(stack_scheduler, respuestas)


def test_la_victima_pasa_hambre():
    checks.check_starvation(stack_scheduler)
