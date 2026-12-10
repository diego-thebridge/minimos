#!/usr/bin/env bash
# Apéndice B del libro: book/apendice-b-xv6.md.
#
# Descarga xv6 en la carpeta xv6-riscv/ del proyecto (git no la sigue: está
# en .gitignore). Si ya está, la actualiza.
#
#   bash tools/xv6/descargar.sh           # la última versión de xv6
#   bash tools/xv6/descargar.sh fa2ddcb   # la versión exacta con la que se comprobó el libro
set -euo pipefail
cd "$(dirname "$0")/../.."

if [ ! -d xv6-riscv/.git ]; then
    git clone https://github.com/mit-pdos/xv6-riscv.git xv6-riscv
else
    git -C xv6-riscv fetch --quiet origin
    git -C xv6-riscv checkout --quiet riscv
    git -C xv6-riscv merge --quiet --ff-only origin/riscv
fi
if [ $# -ge 1 ]; then
    git -C xv6-riscv checkout --quiet "$1"
fi
echo "xv6 listo en xv6-riscv/ ($(git -C xv6-riscv log --oneline -1))."
echo "Para arrancarlo:   cd xv6-riscv && make qemu      (sal con Ctrl+A y luego x)"
