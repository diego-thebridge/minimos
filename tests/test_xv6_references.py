# Lo que el libro dice del código de xv6 sigue siendo cierto.
#
# Solo se comprueba si hay una copia de xv6 en xv6-riscv/ (en el devcontainer
# la descarga tools/xv6/descargar.sh). Sin ella, el test se salta.

import importlib.util
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
XV6_DIR = REPOSITORY_ROOT / "xv6-riscv"


def load_checker():
    path = REPOSITORY_ROOT / "tools" / "xv6" / "comprobar_codigo.py"
    spec = importlib.util.spec_from_file_location("comprobar_codigo", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.skipif(not (XV6_DIR / "Makefile").exists(), reason="no hay copia de xv6 en xv6-riscv/")
def test_book_claims_about_xv6_still_hold():
    assert load_checker().check(XV6_DIR) == []


def test_checker_notices_a_wrong_claim(tmp_path):
    checker = load_checker()
    (tmp_path / "kernel").mkdir()
    (tmp_path / "kernel" / "param.h").write_text("#define NPROC 32\n")
    problems = checker.check(tmp_path)
    assert any("NPROC vale 64" in problem for problem in problems)
    assert any("enlace a un fichero que no existe" in problem for problem in problems)
