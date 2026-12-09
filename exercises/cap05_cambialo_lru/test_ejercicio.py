from . import checks, lru


def test_ejemplo_de_ostep():
    checks.check_ostep_example(lru)


def test_sin_anomalia_de_belady():
    checks.check_no_belady(lru)


def test_dentro_del_kernel():
    checks.check_inside_the_kernel(lru)
