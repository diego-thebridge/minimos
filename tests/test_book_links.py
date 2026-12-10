# Comprueba que los enlaces relativos del libro y de los enunciados apuntan
# a ficheros que existen. Los enlaces a xv6 y a internet los revisan
# tools/xv6/comprobar_codigo.py y tools/comprobar_enlaces.py (apéndice B).

import re
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
MARKDOWN_FILES = sorted(
    list((REPOSITORY_ROOT / "book").glob("*.md")) + list((REPOSITORY_ROOT / "exercises").rglob("*.md"))
    + [REPOSITORY_ROOT / "README.md"]
)
LINK_PATTERN = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


@pytest.mark.parametrize("markdown_file", MARKDOWN_FILES, ids=lambda path: str(path.relative_to(REPOSITORY_ROOT)))
def test_relative_links_point_to_existing_files(markdown_file):
    for target in LINK_PATTERN.findall(markdown_file.read_text(encoding="utf-8")):
        if target.startswith("http"):
            continue
        assert (markdown_file.parent / target).exists(), f"{markdown_file.name}: enlace roto a {target}"
