# Comprueba la regla de oro del brief: el kernel solo toca el hardware a
# través de la API pública de la máquina. Y también que cada módulo dice al
# principio qué capítulo del libro lo explica.

import ast
from pathlib import Path

import pytest

PACKAGE_ROOT = Path(__file__).resolve().parent.parent / "minimos"
KERNEL_FILES = sorted((PACKAGE_ROOT / "kernel").glob("*.py"))
ALL_MODULES = sorted(path for path in PACKAGE_ROOT.rglob("*.py") if path.name != "__init__.py")


def imported_modules(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            yield node.module


@pytest.mark.parametrize("path", KERNEL_FILES, ids=lambda path: path.name)
def test_kernel_only_imports_the_public_machine_api(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for module in imported_modules(tree):
        if module.startswith("minimos.machine"):
            assert module == "minimos.machine", f"{path.name} importa {module}"


@pytest.mark.parametrize("path", KERNEL_FILES, ids=lambda path: path.name)
def test_kernel_never_touches_private_attributes(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr.startswith("_") and not node.attr.startswith("__"):
            owner = node.value
            is_own_attribute = isinstance(owner, ast.Name) and owner.id == "self"
            assert is_own_attribute, f"{path.name}:{node.lineno} usa el atributo privado {node.attr}"


@pytest.mark.parametrize("path", ALL_MODULES, ids=lambda path: str(path.relative_to(PACKAGE_ROOT)))
def test_every_module_starts_by_naming_its_chapter(path):
    first_line = path.read_text(encoding="utf-8").splitlines()[0]
    assert first_line.startswith("# Cap") or first_line.startswith("# Apéndice") or first_line.startswith("# Punto de entrada"), path
