from . import checks, sbrk


def test_devuelve_el_break_antiguo():
    checks.check_shrink_returns_old_break(sbrk)


def test_libera_las_paginas():
    checks.check_shrink_frees_pages(sbrk)


def test_la_memoria_devuelta_ya_no_se_puede_usar():
    checks.check_freed_memory_is_gone(sbrk)

