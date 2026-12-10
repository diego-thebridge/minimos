from . import checks, respuestas, roto


def test_la_memoria_se_comparte():
    checks.check_memory_is_shared(roto)


def test_la_respuesta_coincide():
    checks.check_answer(roto, respuestas)
