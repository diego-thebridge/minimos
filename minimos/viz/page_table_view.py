# Capítulo 4 del libro: book/04-paginacion.md (sección "Ejecútalo").
#
# Dibuja la tabla de páginas de un proceso y el paso a paso de una
# traducción de dirección virtual a física.


def format_page_table(process, page_size):
    lines = [f"  Tabla de páginas de {process.name} (pid {process.pid}): solo las páginas que existen",
             "    página   direcciones virtuales    →  marco   permisos              usada  escrita"]
    for virtual_page, entry in enumerate(process.page_table):
        if entry is None:
            continue
        start = virtual_page * page_size
        end = start + page_size - 1
        if not entry.present:
            # Capítulo 5: la página existe, pero ahora está en el disco.
            slot = process.swap_slots.get(virtual_page)
            lines.append(f"    {virtual_page:>6}   0x{start:04X} – 0x{end:04X}      →  en el disco, hueco {slot}")
            continue
        permissions = "lectura y escritura" if entry.writable else "solo lectura"
        lines.append(
            f"    {virtual_page:>6}   0x{start:04X} – 0x{end:04X}      →  {entry.frame:>5}   {permissions:<20}"
            f"  {'sí' if entry.accessed else 'no':>5}  {'sí' if entry.dirty else 'no':>7}"
        )
    return "\n".join(lines)


def format_translation(process, virtual_address, page_size):
    page_number = virtual_address // page_size
    offset = virtual_address % page_size
    lines = [f"  Traducir la dirección virtual 0x{virtual_address:04X} ({virtual_address}) de {process.name}:",
             f"    1. página = {virtual_address} // {page_size} = {page_number}",
             f"       desplazamiento = {virtual_address} % {page_size} = {offset}"]
    entry = process.page_table[page_number] if page_number < len(process.page_table) else None
    if entry is None:
        lines.append(f"    2. la página {page_number} no está en la tabla → fallo de página")
        return "\n".join(lines)
    physical = entry.frame * page_size + offset
    lines.append(f"    2. la tabla dice: página {page_number} → marco {entry.frame}")
    lines.append(f"    3. dirección física = {entry.frame} × {page_size} + {offset} = {physical} (0x{physical:04X})")
    return "\n".join(lines)
