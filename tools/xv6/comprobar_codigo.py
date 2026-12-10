# Apéndice B del libro: book/apendice-b-xv6.md (sección "Comprobar el código citado").
#
# Comprueba, contra una copia del código de xv6, lo que dicen los recuadros
# "En un SO real…" del libro:
#
#   1. Cada enlace a github.com/mit-pdos/xv6-riscv apunta a un fichero que
#      existe.
#   2. Cada nombre entre `comillas` del recuadro que parece código (funciones,
#      constantes, campos) existe en xv6 o en MinimOS. Si no, o el libro se
#      equivoca o xv6 ha cambiado desde que se escribió.
#   3. Los datos concretos (tamaños, números, constantes) siguen siendo
#      ciertos: la lista CLAIMS, más abajo.
#
# Uso:
#
#     python3 tools/xv6/comprobar_codigo.py            # usa ./xv6-riscv
#     python3 tools/xv6/comprobar_codigo.py --dir otra/ruta/xv6-riscv

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEFAULT_XV6_DIR = REPO / "xv6-riscv"
XV6_LINK = re.compile(r"https://github\.com/mit-pdos/xv6-riscv/(?:blob|tree)/riscv/([^)\s#]+)")
BOX = re.compile(r"^## En un SO real…\n(.*?)(?=^## )", re.MULTILINE | re.DOTALL)

# Nombres que el libro cita y no son ni de xv6 ni de MinimOS.
EXTERNAL_NAMES = {"pthread_mutex_lock"}

# (capítulo, fichero de xv6, patrón que tiene que aparecer, qué afirma el libro)
CLAIMS = [
    (0, "kernel/riscv.h", r"#define PGSIZE\s+4096", "las páginas de xv6 miden 4096 bytes"),
    (0, "kernel/start.c", r"w_satp\(0\)", "start() arranca con la paginación apagada"),
    (0, "kernel/trap.c", r"w_stimecmp\(r_time\(\) \+ 1000000\)", "el reloj interrumpe cada 1.000.000 de ciclos"),
    (1, "kernel/proc.h", r"enum procstate \{\s*UNUSED, USED, SLEEPING, RUNNABLE, RUNNING, ZOMBIE\s*\}",
     "los estados de un proceso"),
    (1, "kernel/param.h", r"#define NPROC\s+64", "NPROC vale 64"),
    (1, "kernel/trap.c", r"p->trapframe->epc \+= 4", "usertrap() suma 4 al pc en las llamadas"),
    (1, "kernel/trap.c", r"kexit\(-1\)", "un proceso marcado muere con kexit(-1)"),
    (1, "kernel/proc.c", r"p->killed = 1", "kkill() solo marca al proceso"),
    (1, "kernel/swtch.S", r"sd s11, 104\(a0\)", "swtch guarda ra, sp y s0 a s11 (14 registros)"),
    (2, "kernel/trap.c", r"which_dev == 2", "en una interrupción de reloj, usertrap() cede la CPU"),
    (2, "Makefile", r"^CPUS := 3", "QEMU arranca con 3 CPU"),
    (3, "kernel/syscall.h", r"#define SYS_fork\s+1\b", "SYS_fork es 1"),
    (3, "kernel/syscall.h", r"#define SYS_exit\s+2\b", "SYS_exit es 2"),
    (3, "kernel/syscall.h", r"#define SYS_wait\s+3\b", "SYS_wait es 3"),
    (3, "kernel/syscall.h", r"#define SYS_exec\s+7\b", "SYS_exec es 7"),
    (3, "kernel/syscall.h", r"#define SYS_write\s+16\b", "SYS_write es 16"),
    (3, "kernel/syscall.c", r"p->trapframe->a7", "syscall() lee el número de a7"),
    (3, "kernel/proc.c", r"np->trapframe->a0 = 0", "el hijo de fork recibe un 0"),
    (4, "kernel/riscv.h", r"#define SATP_SV39", "xv6 usa el esquema Sv39"),
    (4, "kernel/kalloc.c", r"memset\(pa, 1, PGSIZE\)", "kfree() llena el marco de unos"),
    (4, "kernel/param.h", r"#define USERSTACK\s+1\b", "la pila de usuario es una página"),
    (4, "kernel/exec.c", r"uvmclear\(pagetable, sz - \(USERSTACK \+ 1\) \* PGSIZE\)",
     "exec() deja una página de guarda debajo de la pila"),
    (4, "user/ulib.c", r"sys_sbrk\(n, SBRK_EAGER\)", "sbrk() reserva en el momento"),
    (4, "user/ulib.c", r"sbrklazy\(int n\)", "existe sbrklazy()"),
    (5, "kernel/memlayout.h", r"#define PHYSTOP\s+\(KERNBASE \+ 128 \* 1024 \* 1024\)", "xv6 tiene 128 MB de RAM"),
    (5, "kernel/trap.c", r"r_scause\(\) == 15 \|\| r_scause\(\) == 13", "los fallos de página son las causas 13 y 15"),
    (6, "kernel/spinlock.c", r"__atomic_exchange_n\(&lk->locked, 1,", "acquire() usa un intercambio atómico"),
    (6, "kernel/spinlock.c", r"push_off\(\)", "acquire() desactiva las interrupciones"),
    (7, "kernel/fs.h", r"#define BSIZE\s+1024", "los bloques miden 1024 bytes"),
    (7, "kernel/fs.h", r"#define NDIRECT\s+12\b", "12 bloques directos por inodo"),
    (7, "kernel/fs.h", r"#define DIRSIZ\s+14\b", "nombres de 14 caracteres"),
    (7, "kernel/fs.h", r"#define ROOTINO\s+1\b", "el inodo raíz es el 1"),
    (7, "kernel/fs.h", r"addrs\[NDIRECT \+ 1\]", "un bloque indirecto además de los directos"),
    (7, "kernel/param.h", r"#define NOFILE\s+16\b", "16 ficheros abiertos por proceso"),
    (7, "kernel/param.h", r"#define NFILE\s+100\b", "100 ficheros abiertos en todo el sistema"),
    (8, "user/sh.c", r"struct backcmd", "la shell entiende &"),
    (8, "user/sh.c", r"Chdir must be called by the parent",
     "cd es una orden interna"),
    (8, "user/init.c", r"exec\(\"sh\", argv\)", "init arranca la shell"),
]


def code_like(name):
    """¿Parece un nombre de código (y no una palabra o una orden)?"""
    bare = name.removesuffix("()")
    if " " in bare or "/" in bare or bare.endswith((".py", ".c", ".h")):
        return False
    return name.endswith("()") or bare.isupper() or "_" in bare or "->" in bare


def check(xv6_dir):
    sources = {
        path.relative_to(xv6_dir).as_posix(): path.read_text(errors="ignore")
        for path in xv6_dir.rglob("*")
        if path.is_file() and ".git" not in path.parts
    }
    minimos_text = "\n".join(
        path.read_text(errors="ignore") for path in (REPO / "minimos").rglob("*.py")
    )
    problems = []

    for chapter_file in sorted((REPO / "book").glob("*.md")):
        text = chapter_file.read_text()
        for target in XV6_LINK.findall(text):
            target = target.rstrip("/")
            if not (xv6_dir / target).exists():
                problems.append(f"{chapter_file.name}: enlace a un fichero que no existe: {target}")
        for box in BOX.findall(text):
            for name in sorted(set(re.findall(r"`([^`]+)`", box))):
                bare = name.removesuffix("()").split(".")[-1]  # Kernel.schedule -> schedule
                if not code_like(name) or bare in EXTERNAL_NAMES:
                    continue
                if any(bare in source for source in sources.values()) or bare in minimos_text:
                    continue
                problems.append(f"{chapter_file.name}: `{name}` no aparece ni en xv6 ni en MinimOS")

    for chapter, file_name, pattern, claim in CLAIMS:
        source = sources.get(file_name)
        if source is None:
            problems.append(f"cap. {chapter}: no existe {file_name} ({claim})")
        elif not re.search(pattern, source, re.MULTILINE):
            problems.append(f"cap. {chapter}: ya no es cierto que {claim} ({file_name})")
    return problems


def main():
    parser = argparse.ArgumentParser(description="Comprueba lo que el libro dice del código de xv6.")
    parser.add_argument("--dir", type=Path, default=DEFAULT_XV6_DIR, help="carpeta con xv6-riscv")
    options = parser.parse_args()
    if not (options.dir / "Makefile").exists():
        sys.exit(f"No encuentro xv6 en {options.dir}. Ejecuta antes tools/xv6/descargar.sh.")
    problems = check(options.dir)
    for problem in problems:
        print("  FALLA ", problem)
    print(f"{len(CLAIMS)} datos concretos y todos los enlaces y nombres de los recuadros revisados: "
          f"{len(problems)} problemas.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
