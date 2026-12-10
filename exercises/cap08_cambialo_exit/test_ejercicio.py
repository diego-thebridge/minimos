from . import checks, orden_exit


def test_exit_termina_la_shell():
    checks.check_exit_ends_the_shell(orden_exit)

