from . import checks, kill


def test_matar_antes_de_arrancar():
    checks.check_kill_before_running(kill)


def test_matar_mientras_espera_en_la_cola():
    checks.check_kill_while_waiting_in_queue(kill)


def test_no_mata_lo_que_no_existe():
    checks.check_cannot_kill_what_does_not_exist(kill)


def test_no_mata_al_que_esta_ejecutandose():
    checks.check_does_not_kill_the_running_process(kill)
