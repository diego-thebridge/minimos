from . import checks, respuestas, roto


def test_la_pagina_cambiada_no_se_escribe():
    checks.check_is_broken(roto)


def test_la_respuesta_coincide():
    checks.check_answer(roto, respuestas)
