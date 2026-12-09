from . import checks, getppid


def test_getppid():
    checks.check_getppid(getppid)
