from . import borrar, checks


def test_quita_el_nombre():
    checks.check_removes_the_name(borrar)


def test_libera_inodo_y_bloques():
    checks.check_frees_inode_and_blocks(borrar)


def test_errores():
    checks.check_errors(borrar)
