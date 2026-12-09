from . import cerrojos, checks


def test_el_contador_sale_bien():
    checks.check_counter_is_correct(cerrojos)


def test_quien_espera_duerme():
    checks.check_waiters_sleep(cerrojos)


def test_no_se_suelta_lo_ajeno():
    checks.check_release_of_someone_else_lock(cerrojos)
