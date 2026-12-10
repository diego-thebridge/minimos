# Apéndice B del libro: book/apendice-b-xv6.md.
#
# El entorno para la "capa real": todo lo que hace falta para MinimOS
# (Python 3.12 y pytest) y para compilar y arrancar xv6 en QEMU (la toolchain
# de RISC-V y el emulador). Es Ubuntu 24.04, la misma combinación con la que
# se comprobó el libro: QEMU 8.2 y gcc para riscv64.
FROM mcr.microsoft.com/devcontainers/base:ubuntu-24.04

RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        python3 python3-pytest \
        build-essential git \
        gcc-riscv64-linux-gnu binutils-riscv64-linux-gnu \
        qemu-system-misc \
    && rm -rf /var/lib/apt/lists/*
