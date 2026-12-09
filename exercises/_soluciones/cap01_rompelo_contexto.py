# Solución del ejercicio cap01_rompelo_contexto.

from minimos.kernel import Kernel


class BrokenKernel(Kernel):
    def restore_context(self, process):
        self.machine.set_page_table(process.page_table)
        context_in_cpu = self.machine.read_context()
        context_in_cpu.program_counter = process.saved_context.program_counter
        self.machine.write_context(context_in_cpu)


PRIMER_NUMERO_EXTRANO_DE_A = 101
