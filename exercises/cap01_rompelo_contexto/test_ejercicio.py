from . import checks, respuestas, roto


def test_el_kernel_esta_roto():
    checks.check_kernel_is_broken_as_asked(roto)


def test_la_respuesta_coincide():
    checks.check_answer_matches_observation(roto, respuestas)
