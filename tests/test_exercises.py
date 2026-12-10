# Comprueba que los ejercicios están bien planteados:
#   - con la solución de referencia, todas sus comprobaciones pasan;
#   - con el fichero de partida, sin resolver, fallan.
# Así sabemos que cada test de ejercicio de verdad distingue "resuelto" de
# "sin resolver".

import pytest

from exercises._soluciones import (
    cap00_cambialo_multiplicar as solution_multiply,
    cap00_rompelo_trampas as solution_traps,
    cap01_cambialo_kill as solution_kill,
    cap01_rompelo_contexto as solution_context,
    cap02_cambialo_prioridades as solution_priority,
    cap02_rompelo_pila as solution_stack,
    cap03_cambialo_getppid as solution_getppid,
    cap03_rompelo_fork as solution_fork,
    cap04_cambialo_encoger as solution_shrink,
    cap04_rompelo_compartir as solution_share,
    cap05_cambialo_lru as solution_lru,
    cap05_rompelo_sucia as solution_dirty,
    cap06_cambialo_dormir as solution_sleeplock,
    cap06_rompelo_cerrojo as solution_lock,
    cap07_cambialo_borrar as solution_unlink,
    cap07_rompelo_mapa as solution_bitmap,
    cap08_cambialo_exit as solution_exit,
    cap08_rompelo_wait as solution_nowait,
)
from exercises.cap00_cambialo_multiplicar import checks as multiply_checks, programa as starter_multiply
from exercises.cap00_rompelo_trampas import checks as traps_checks, programas as starter_traps
from exercises.cap01_cambialo_kill import checks as kill_checks, kill as starter_kill
from exercises.cap01_rompelo_contexto import checks as context_checks, respuestas as starter_context_answers
from exercises.cap01_rompelo_contexto import roto as starter_context
from exercises.cap02_cambialo_prioridades import checks as priority_checks
from exercises.cap02_cambialo_prioridades import priority_scheduler as starter_priority
from exercises.cap02_rompelo_pila import checks as stack_checks, respuestas as starter_stack_answers
from exercises.cap02_rompelo_pila import stack_scheduler as starter_stack
from exercises.cap03_cambialo_getppid import checks as getppid_checks, getppid as starter_getppid
from exercises.cap03_rompelo_fork import checks as fork_checks, respuestas as starter_fork_answers
from exercises.cap03_rompelo_fork import roto as starter_fork
from exercises.cap04_cambialo_encoger import checks as shrink_checks, sbrk as starter_shrink
from exercises.cap04_rompelo_compartir import checks as share_checks, respuestas as starter_share_answers
from exercises.cap04_rompelo_compartir import roto as starter_share
from exercises.cap05_cambialo_lru import checks as lru_checks, lru as starter_lru
from exercises.cap05_rompelo_sucia import checks as dirty_checks, respuestas as starter_dirty_answers
from exercises.cap05_rompelo_sucia import roto as starter_dirty
from exercises.cap06_cambialo_dormir import cerrojos as starter_sleeplock, checks as sleeplock_checks
from exercises.cap06_rompelo_cerrojo import checks as lock_checks, respuestas as starter_lock_answers
from exercises.cap06_rompelo_cerrojo import roto as starter_lock
from exercises.cap07_cambialo_borrar import borrar as starter_unlink, checks as unlink_checks
from exercises.cap07_rompelo_mapa import checks as bitmap_checks, respuestas as starter_bitmap_answers
from exercises.cap07_rompelo_mapa import roto as starter_bitmap
from exercises.cap08_cambialo_exit import checks as exit_checks, orden_exit as starter_exit
from exercises.cap08_rompelo_wait import checks as nowait_checks, respuestas as starter_nowait_answers
from exercises.cap08_rompelo_wait import roto as starter_nowait

# (nombre, comprobación, argumentos con la solución, argumentos con el inicio)
EXERCISE_CHECKS = [
    ("multiplicar", multiply_checks.check_multiplication, (solution_multiply,), (starter_multiply,)),
    ("trampa_syscall", traps_checks.check_system_call, (solution_traps,), (starter_traps,)),
    ("trampa_basura", traps_checks.check_garbage, (solution_traps,), (starter_traps,)),
    ("trampa_pagina", traps_checks.check_page_fault, (solution_traps,), (starter_traps,)),
    ("kill_antes", kill_checks.check_kill_before_running, (solution_kill,), (starter_kill,)),
    ("kill_en_cola", kill_checks.check_kill_while_waiting_in_queue, (solution_kill,), (starter_kill,)),
    ("kill_inexistente", kill_checks.check_cannot_kill_what_does_not_exist, (solution_kill,), (starter_kill,)),
    ("kill_ejecutando", kill_checks.check_does_not_kill_the_running_process, (solution_kill,), (starter_kill,)),
    ("contexto_roto", context_checks.check_kernel_is_broken_as_asked, (solution_context,), (starter_context,)),
    ("contexto_respuesta", context_checks.check_answer_matches_observation,
     (solution_context, solution_context), (starter_context, starter_context_answers)),
    ("prioridad_orden", priority_checks.check_highest_priority_first, (solution_priority,), (starter_priority,)),
    ("prioridad_empates", priority_checks.check_ties_are_round_robin, (solution_priority,), (starter_priority,)),
    ("prioridad_kernel", priority_checks.check_inside_the_kernel, (solution_priority,), (starter_priority,)),
    ("prioridad_comparte", priority_checks.check_equal_priorities_still_share_the_cpu,
     (solution_priority,), (starter_priority,)),
    ("pila", stack_checks.check_is_a_stack, (solution_stack,), (starter_stack,)),
    ("pila_prediccion", stack_checks.check_prediction,
     (solution_stack, solution_stack), (starter_stack, starter_stack_answers)),
    ("pila_hambre", stack_checks.check_starvation, (solution_stack,), (starter_stack,)),
    ("getppid", getppid_checks.check_getppid, (solution_getppid,), (starter_getppid,)),
    ("fork_roto", fork_checks.check_fork_is_broken, (solution_fork,), (starter_fork,)),
    ("fork_respuesta", fork_checks.check_answer, (solution_fork, solution_fork), (starter_fork, starter_fork_answers)),
    ("encoger_break", shrink_checks.check_shrink_returns_old_break, (solution_shrink,), (starter_shrink,)),
    ("encoger_libera", shrink_checks.check_shrink_frees_pages, (solution_shrink,), (starter_shrink,)),
    ("encoger_fallo", shrink_checks.check_freed_memory_is_gone, (solution_shrink,), (starter_shrink,)),
    ("compartir_roto", share_checks.check_memory_is_shared, (solution_share,), (starter_share,)),
    ("compartir_respuesta", share_checks.check_answer,
     (solution_share, solution_share), (starter_share, starter_share_answers)),
    ("lru_ostep", lru_checks.check_ostep_example, (solution_lru,), (starter_lru,)),
    ("lru_belady", lru_checks.check_no_belady, (solution_lru,), (starter_lru,)),
    ("lru_kernel", lru_checks.check_inside_the_kernel, (solution_lru,), (starter_lru,)),
    ("sucia_rota", dirty_checks.check_is_broken, (solution_dirty,), (starter_dirty,)),
    ("sucia_respuesta", dirty_checks.check_answer,
     (solution_dirty, solution_dirty), (starter_dirty, starter_dirty_answers)),
    ("dormir_contador", sleeplock_checks.check_counter_is_correct, (solution_sleeplock,), (starter_sleeplock,)),
    ("dormir_duerme", sleeplock_checks.check_waiters_sleep, (solution_sleeplock,), (starter_sleeplock,)),
    ("dormir_ajeno", sleeplock_checks.check_release_of_someone_else_lock,
     (solution_sleeplock,), (starter_sleeplock,)),
    ("cerrojo_roto", lock_checks.check_is_broken, (solution_lock,), (starter_lock,)),
    ("cerrojo_respuesta", lock_checks.check_answer,
     (solution_lock, solution_lock), (starter_lock, starter_lock_answers)),
    ("borrar_nombre", unlink_checks.check_removes_the_name, (solution_unlink,), (starter_unlink,)),
    ("borrar_libera", unlink_checks.check_frees_inode_and_blocks, (solution_unlink,), (starter_unlink,)),
    ("borrar_errores", unlink_checks.check_errors, (solution_unlink,), (starter_unlink,)),
    ("mapa_roto", bitmap_checks.check_is_broken, (solution_bitmap,), (starter_bitmap,)),
    ("mapa_respuesta", bitmap_checks.check_answer,
     (solution_bitmap, solution_bitmap), (starter_bitmap, starter_bitmap_answers)),
    ("exit_termina", exit_checks.check_exit_ends_the_shell, (solution_exit,), (starter_exit,)),
    ("espera_rota", nowait_checks.check_is_broken, (solution_nowait,), (starter_nowait,)),
    ("espera_respuesta", nowait_checks.check_answer,
     (solution_nowait, solution_nowait), (starter_nowait, starter_nowait_answers)),
]

@pytest.mark.parametrize("name, check, solution_args, _starter_args", EXERCISE_CHECKS,
                         ids=[entry[0] for entry in EXERCISE_CHECKS])
def test_reference_solution_passes(name, check, solution_args, _starter_args):
    check(*solution_args)


@pytest.mark.parametrize("name, check, _solution_args, starter_args", EXERCISE_CHECKS,
                         ids=[entry[0] for entry in EXERCISE_CHECKS])
def test_starter_file_fails(name, check, _solution_args, starter_args):
    with pytest.raises((AssertionError, NotImplementedError)):
        check(*starter_args)
