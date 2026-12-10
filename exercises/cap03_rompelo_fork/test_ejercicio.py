from . import checks, respuestas, roto


def test_el_fork_esta_roto():
    checks.check_fork_is_broken(roto)


def test_la_respuesta_coincide():
    checks.check_answer(roto, respuestas)
