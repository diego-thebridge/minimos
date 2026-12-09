from . import checks, respuestas, roto


def test_la_shell_no_espera():
    checks.check_is_broken(roto)


def test_la_respuesta_coincide():
    checks.check_answer(roto, respuestas)
