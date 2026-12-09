# Capítulo 1 · Ejercicio "rómpelo": un cambio de contexto a medias.
# Enunciado en enunciado.md, en esta misma carpeta.

from minimos.kernel import Kernel


class BrokenKernel(Kernel):
    def restore_context(self, process):
        # Ahora mismo restaura todo, igual que el kernel normal.
        # Cámbialo para que restaure la tabla de páginas y el pc,
        # pero deje en la CPU los registros del proceso anterior.
        super().restore_context(process)
