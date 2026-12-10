# Apéndice B del libro: book/apendice-b-xv6.md (sección "Comprobar los enlaces").
#
# Revisa todos los enlaces de los ficheros Markdown del proyecto (el libro,
# los enunciados de los ejercicios y los README):
#
#   - Los relativos tienen que apuntar a un fichero o carpeta que exista.
#     (Esto también lo hace pytest, en tests/test_book_links.py.)
#   - Los de internet tienen que contestar sin error. Necesita red, así que
#     no forma parte de pytest.
#
# Uso:  python3 tools/comprobar_enlaces.py [--sin-red]

import argparse
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(([^)\s]+)\)")


GITHUB_PAGE = re.compile(r"https://github\.com/([^/]+)/([^/]+)/(blob|tree)/([^/]+)/(.+)")


def markdown_files():
    return sorted(
        path for path in REPO.rglob("*.md")
        if not any(part.startswith(".") or part == "xv6-riscv" for part in path.relative_to(REPO).parts)
    )


def checkable_url(url):
    """Las páginas de GitHub se comprueban por su versión en bruto o su API,
    que no exigen un navegador: si el fichero existe ahí, la página existe."""
    match = GITHUB_PAGE.match(url)
    if match is None:
        return url
    owner, repo, kind, branch, path = match.groups()
    if kind == "blob":
        return f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{path}"
    return f"https://api.github.com/repos/{owner}/{repo}/contents/{path}?ref={branch}"


def check_url(url):
    url = checkable_url(url)
    request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "comprobar-enlaces"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status < 400, response.status
    except urllib.error.HTTPError as error:
        return False, error.code
    except (urllib.error.URLError, TimeoutError) as error:
        return False, error


def main():
    parser = argparse.ArgumentParser(description="Comprueba los enlaces del libro.")
    parser.add_argument("--sin-red", action="store_true", help="solo los enlaces relativos")
    options = parser.parse_args()

    problems = []
    urls = {}
    for path in markdown_files():
        for target in LINK.findall(path.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://")):
                urls.setdefault(target, path.relative_to(REPO))
            elif not (path.parent / target.split("#")[0]).exists():
                problems.append(f"{path.relative_to(REPO)}: no existe {target}")
    print(f"Enlaces relativos revisados en {len(markdown_files())} ficheros.")

    if not options.sin_red:
        unchecked = []
        for url, where in sorted(urls.items()):
            ok, status = check_url(url)
            if ok:
                continue
            # 403 y 429 dicen "no te dejo mirar" (límite de peticiones, un
            # proxy), no "no existe". Se avisa, pero no cuenta como fallo.
            if status in (403, 429):
                unchecked.append(f"{where}: {url} ({status})")
            else:
                problems.append(f"{where}: {url} contesta {status}")
        print(f"Enlaces a internet revisados: {len(urls) - len(unchecked)} de {len(urls)}.")
        for line in unchecked:
            print("  sin comprobar ", line)

    for problem in problems:
        print("  FALLA ", problem)
    print(f"{len(problems)} problemas.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
