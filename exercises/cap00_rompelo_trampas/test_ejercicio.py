from . import checks, programas


def test_llamada_al_sistema():
    checks.check_system_call(programas)


def test_basura():
    checks.check_garbage(programas)


def test_fallo_de_pagina():
    checks.check_page_fault(programas)
