# Capítulo 0 del libro: book/00-la-maquina.md (sección "Ejecútalo").
#
# La máquina desnuda, sin sistema operativo. Cargamos un programa que suma
# 1 + 2 + ... + 5 y lo seguimos instrucción a instrucción. Por el camino
# veremos dos trampas:
#   - una interrupción de reloj, que llega aunque el programa no la pida;
#   - una instrucción ilegal, porque el programa intenta HALT en modo usuario.
#
# Como aquí no hay kernel, el "manejador de trampas" es una función mínima
# escrita en esta misma demo.

from minimos.machine import CpuContext, Machine, TrapKind, REGISTER_COUNT
from minimos.programs.assembler import assemble
from minimos.programs.sum_numbers import RESULT_ADDRESS, make_sum_numbers_source
from minimos.viz.cpu_view import disassemble_at, format_cpu_state

TIMER_INTERVAL = 12


def run_demo(seed=0, **_options):
    machine = Machine(timer_interval=TIMER_INTERVAL, seed=seed)
    program = assemble(make_sum_numbers_source(5))

    # Lo que cuenta el manejador se imprime después de la fila de la
    # instrucción, para que se lea en el orden en que ocurre.
    messages_from_handler = []

    def handle_trap(trap):
        say = messages_from_handler.append
        say(f"\n   *** TRAMPA: {trap.kind.value} en pc={trap.program_counter} ***")
        say(f"   La CPU está ahora en modo {machine.cpu_mode.value}.")
        if trap.kind == TrapKind.TIMER_INTERRUPT:
            say("   Un kernel podría aprovechar para dar la CPU a otro programa.")
            say("   Este manejador no hace nada y devuelve el control.\n")
            machine.return_to_user()
        else:
            say(f"   Motivo: {trap.detail}")
            result_bytes = machine.read_physical(RESULT_ADDRESS, 2)
            result = (result_bytes[0] << 8) | result_bytes[1]
            say(f"   Antes de parar, miramos la RAM: en la dirección {RESULT_ADDRESS} hay un {result}.")
            say("   El manejador decide apagar la máquina.")
            machine.halt()

    # Arranque: la máquina empieza en modo kernel. Copiamos el programa a la
    # RAM, ponemos el pc en 0 y bajamos a modo usuario.
    machine.write_physical(0, program)
    machine.write_context(CpuContext([0] * REGISTER_COUNT, 0))
    machine.set_trap_handler(handle_trap)

    print("Capítulo 0 — La máquina\n")
    print(f"Programa de {len(program)} bytes cargado en la dirección 0.")
    print(f"El reloj interrumpe cada {TIMER_INTERVAL} instrucciones.\n")
    print("  nº   instrucción          estado de la CPU DESPUÉS de ejecutarla")

    machine.return_to_user()
    while not machine.is_halted:
        _mode, before = machine.observe_cpu()
        text = disassemble_at(program, before.program_counter)
        machine.step()
        mode, after = machine.observe_cpu()
        print(f"{machine.instructions_executed:>4}   {text:<20} {format_cpu_state(mode, after)}")
        for message in messages_from_handler:
            print(message)
        messages_from_handler.clear()

    print(f"\nInstrucciones ejecutadas: {machine.instructions_executed}. "
          f"Interrupciones de reloj: {machine.timer_interrupts}.")
