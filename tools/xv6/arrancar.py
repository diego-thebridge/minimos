# Apéndice B del libro: book/apendice-b-xv6.md (sección "Arrancar xv6 sin pantalla").
#
# Arranca xv6 en QEMU sin pantalla, le escribe órdenes en la consola como si
# las tecleáramos y comprueba lo que contesta. Cada prueba corresponde a una
# afirmación de un recuadro "En un SO real…" del libro.
#
# Uso (dentro del devcontainer, después de tools/xv6/descargar.sh):
#
#     python3 tools/xv6/arrancar.py              # todas las pruebas
#     python3 tools/xv6/arrancar.py --dir otra/ruta/xv6-riscv
#
# Solo usa la biblioteca estándar de Python. No es un test de pytest porque
# compilar y arrancar xv6 tarda casi un minuto y necesita QEMU.

import argparse
import os
import re
import select
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEFAULT_XV6_DIR = REPO / "xv6-riscv"
PROMPT = "$ "
CTRL_P = "\x10"  # xv6 lista los procesos al recibir Ctrl+P.

# (capítulo, qué afirma el libro, orden que se escribe, patrón que debe salir)
CHECKS = [
    ("0 y 2", "xv6 arranca con 3 CPU (CPUS := 3 en el Makefile)",
     None, r"hart 2 starting"),
    ("1 y 8", "el proceso 1 es init y el 2 es la shell; los dos duermen esperando",
     CTRL_P, r"1 sleep\s+init.*\n.*2 sleep\s+sh"),
    ("8", "los programas son ficheros del disco: ls los lista",
     "ls", r"cat .*\n(.*\n)*.*echo .*\n(.*\n)*.*mkdir .*\n(.*\n)*.*rm "),
    ("8", "echo hola > f redirige la salida a un fichero",
     "echo hola > f", None),
    ("8", "... y cat f lo lee",
     "cat f", r"^hola\r?$"),
    ("8", "ls | cat conecta dos procesos con una tubería",
     "ls | cat", r"README"),
    ("8", "cd es una orden interna de la shell",
     "cd /no-existe", r"cannot cd /no-existe"),
    ("7", "mkdir crea un directorio y open crea ficheros dentro",
     "mkdir d", None),
    ("7", "... que ls ve dentro del directorio",
     "echo x > d/a ; ls d", r"\ba\s+2\s+\d+\s+2"),
    ("4", "debajo de la pila hay una página de guarda: desbordarla mata al proceso",
     "usertests stacktest", r"ALL TESTS PASSED"),
    ("4 y 5", "sbrklazy() reserva las páginas al primer fallo de página",
     "usertests lazy_alloc", r"ALL TESTS PASSED"),
    ("1", "kill marca al proceso y muere al volver a usertrap()",
     "usertests killstatus", r"ALL TESTS PASSED"),
    ("3", "fork falla cuando la tabla de procesos (NPROC) se llena",
     "forktest", r"fork test OK"),
]


class Console:
    """La consola de xv6 dentro de QEMU: escribir órdenes y leer respuestas."""

    def __init__(self, xv6_dir):
        self.process = subprocess.Popen(
            ["make", "qemu"], cwd=xv6_dir,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        os.set_blocking(self.process.stdout.fileno(), False)
        self.buffer = ""

    def read_until(self, text, timeout):
        """Lee hasta que aparece `text`. Devuelve todo lo leído (y lo consume)."""
        deadline = time.monotonic() + timeout
        while text not in self.buffer:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"no ha salido {text!r}. Última salida:\n{self.buffer[-2000:]}")
            ready, _, _ = select.select([self.process.stdout], [], [], remaining)
            if ready:
                chunk = self.process.stdout.read()
                if chunk:
                    self.buffer += chunk.decode("utf-8", "replace")
                elif self.process.poll() is not None:
                    raise RuntimeError(f"QEMU ha terminado. Salida:\n{self.buffer[-2000:]}")
        end = self.buffer.index(text) + len(text)
        seen, self.buffer = self.buffer[:end], self.buffer[end:]
        return seen

    def run(self, command, timeout=120):
        """Escribe una orden y devuelve lo que sale hasta el siguiente indicador."""
        if command == CTRL_P:
            # La lista de procesos sale sin indicador detrás. La leemos antes
            # de pulsar Intro: si no, la shell ya estaría ejecutando algo.
            # Justo después de escribir el indicador, la shell puede estar
            # todavía en marcha en otra CPU antes de dormirse en read: le
            # damos unos instantes y, si hace falta, volvemos a mirar.
            for _attempt in range(5):
                time.sleep(0.5)
                self.send(CTRL_P)
                listing = self.read_until(" sh", timeout)
                if re.search(r"2 sleep\s+sh", listing):
                    break
            self.send("\n")
            self.read_until("\n" + PROMPT, timeout)
            return listing
        else:
            self.send(command + "\n")
        return self.read_until("\n" + PROMPT, timeout)

    def send(self, text):
        self.process.stdin.write(text.encode())
        self.process.stdin.flush()

    def stop(self):
        try:
            self.send("\x01x")  # Ctrl+A y luego x: salir de QEMU.
            self.process.wait(timeout=10)
        except (OSError, subprocess.TimeoutExpired):
            self.process.kill()


def main():
    parser = argparse.ArgumentParser(description="Arranca xv6 y comprueba lo que dice el libro.")
    parser.add_argument("--dir", type=Path, default=DEFAULT_XV6_DIR, help="carpeta con xv6-riscv")
    options = parser.parse_args()
    if not (options.dir / "Makefile").exists():
        sys.exit(f"No encuentro xv6 en {options.dir}. Ejecuta antes tools/xv6/descargar.sh.")

    # Un disco nuevo en cada arranque: si no, quedarían los ficheros que
    # crearon las pruebas de la vez anterior.
    (options.dir / "fs.img").unlink(missing_ok=True)
    print("Compilando xv6 (la primera vez tarda un poco)...")
    subprocess.run(["make", "kernel/kernel", "fs.img"], cwd=options.dir, check=True,
                   stdout=subprocess.DEVNULL)
    print("Arrancando xv6 en QEMU, sin pantalla...\n")
    console = Console(options.dir)
    failures = 0
    try:
        boot_output = console.read_until("\n" + PROMPT, timeout=120)
        for chapter, claim, command, pattern in CHECKS:
            output = boot_output if command is None else console.run(command)
            ok = pattern is None or re.search(pattern, output, re.MULTILINE) is not None
            failures += not ok
            shown = "Ctrl+P" if command == CTRL_P else command or "(arranque)"
            print(f"  {'ok   ' if ok else 'FALLA'}  cap. {chapter:<5}  {shown:<22}  {claim}")
            if not ok:
                print("         salió:\n" + "\n".join("           " + line for line in output.splitlines()))
    finally:
        console.stop()
    print(f"\n{len(CHECKS) - failures} de {len(CHECKS)} comprobaciones correctas.")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
