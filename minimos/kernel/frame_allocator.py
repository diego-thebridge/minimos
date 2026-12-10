# Capítulo 1 del libro: book/01-procesos.md (sección "Cargar un programa").
# El capítulo 4 vuelve sobre esto con más detalle, y el capítulo 5
# (book/05-memoria-virtual.md) le añade dos ganchos:
#   - reclaim: a quién llamar cuando no quedan marcos libres. El kernel echa
#     una página al disco y así deja un marco libre.
#   - policy: la política de reemplazo, que quiere saber cuándo se reparte y
#     cuándo se libera cada marco.
# Sin ganchos (capítulos 1 a 4), quedarse sin marcos es un MemoryError.
#
# La RAM se reparte en marcos del tamaño de una página. Este repartidor lleva
# la cuenta de qué marcos están libres. Es deliberadamente ingenuo: siempre
# entrega el marco libre de número más bajo, así la ejecución es predecible.


class FrameAllocator:
    def __init__(self, machine):
        self.machine = machine
        frame_count = machine.ram_size // machine.page_size
        self.free_frames = list(range(frame_count))
        self.reclaim = None
        self.policy = None

    def allocate_frame(self):
        """Reserva un marco, lo llena de ceros y devuelve su número."""
        if not self.free_frames and self.reclaim is not None:
            self.reclaim()  # Capítulo 5: echa una página al disco.
        if not self.free_frames:
            raise MemoryError("no quedan marcos libres en la RAM")
        frame_number = min(self.free_frames)
        self.free_frames.remove(frame_number)
        start_address = frame_number * self.machine.page_size
        self.machine.write_physical(start_address, bytes(self.machine.page_size))
        if self.policy is not None:
            self.policy.loaded(frame_number, self.machine.instructions_executed)
        return frame_number

    def free_frame(self, frame_number):
        self.free_frames.append(frame_number)
        if self.policy is not None:
            self.policy.forget(frame_number)

    def free_frame_count(self):
        return len(self.free_frames)
