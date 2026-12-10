# Capítulo 3 del libro: book/03-llamadas-al-sistema.md (sección "Copiar datos entre usuario y kernel").
#
# Cuando un programa pasa a una llamada al sistema la dirección de un texto,
# esa dirección es VIRTUAL: solo tiene sentido dentro de la memoria de ese
# proceso. El kernel no puede leerla tal cual; tiene que traducirla él mismo
# con la tabla de páginas del proceso, igual que haría la MMU.
#
# Además, el kernel no puede fiarse: el programa podría pasar una dirección
# que no es suya. Si alguna página no está en su tabla, la copia falla y la
# llamada al sistema devuelve un error en vez de leer memoria ajena.


class BadUserAddress(Exception):
    """El programa pasó una dirección que no pertenece a su memoria."""


def translate_user_address(machine, process, virtual_address, for_writing=False):
    """Traduce una dirección virtual del proceso a una dirección física.

    Si for_writing es True, además exige que la página se pueda escribir:
    el kernel no debe escribir donde el propio proceso no podría.
    """
    page_number = virtual_address // machine.page_size
    offset = virtual_address % machine.page_size
    if virtual_address < 0 or page_number >= len(process.page_table):
        raise BadUserAddress(virtual_address)
    entry = process.page_table[page_number]
    if entry is None or (for_writing and not entry.writable):
        raise BadUserAddress(virtual_address)
    if not entry.present:
        # Capítulo 5: la página está en el disco. Quien llama tenía que
        # haberla traído antes con make_resident (minimos/kernel/paging.py).
        raise BadUserAddress(virtual_address)
    return entry.frame * machine.page_size + offset


def copy_from_user(machine, process, virtual_address, length):
    """Lee `length` bytes de la memoria del proceso, byte a byte."""
    data = bytearray()
    for offset in range(length):
        physical_address = translate_user_address(machine, process, virtual_address + offset)
        data += machine.read_physical(physical_address, 1)
    return bytes(data)


def copy_to_user(machine, process, virtual_address, data):
    """Escribe bytes en la memoria del proceso."""
    for offset, value in enumerate(data):
        physical_address = translate_user_address(machine, process, virtual_address + offset, for_writing=True)
        machine.write_physical(physical_address, bytes([value]))


def copy_string_from_user(machine, process, virtual_address, max_length=64):
    """Lee un texto acabado en byte 0. Falla si no acaba antes de max_length."""
    data = bytearray()
    for offset in range(max_length):
        byte = copy_from_user(machine, process, virtual_address + offset, 1)[0]
        if byte == 0:
            return data.decode("utf-8", errors="replace")
        data.append(byte)
    raise BadUserAddress(virtual_address)
