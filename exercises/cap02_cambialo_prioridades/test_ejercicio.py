from . import checks, priority_scheduler


def test_primero_la_prioridad_mas_alta():
    checks.check_highest_priority_first(priority_scheduler)


def test_los_empates_se_alternan():
    checks.check_ties_are_round_robin(priority_scheduler)


def test_dentro_del_kernel():
    checks.check_inside_the_kernel(priority_scheduler)


def test_misma_prioridad_comparte_cpu():
    checks.check_equal_priorities_still_share_the_cpu(priority_scheduler)
