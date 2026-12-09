# Solución del ejercicio cap06_cambialo_dormir.

from minimos.machine import INSTRUCTION_SIZE

ERROR = 0xFFFF
LOCK_ACQUIRE_NUMBER = 10
LOCK_RELEASE_NUMBER = 11


def lock_owners(kernel):
    if not hasattr(kernel, "lock_owners"):
        kernel.lock_owners = {}
    return kernel.lock_owners


def sys_lock_acquire(kernel, process, lock_number, _unused_1, _unused_2):
    owners = lock_owners(kernel)
    if lock_number not in owners:
        owners[lock_number] = process.pid
        return 0
    # Como wait: al despertar, repetirá la llamada y volverá a probar.
    process.saved_context.program_counter -= INSTRUCTION_SIZE
    kernel.sleep(process, ("lock", lock_number))
    return None


def sys_lock_release(kernel, process, lock_number, _unused_1, _unused_2):
    owners = lock_owners(kernel)
    if owners.get(lock_number) != process.pid:
        return ERROR
    del owners[lock_number]
    kernel.wakeup(("lock", lock_number))
    return 0
