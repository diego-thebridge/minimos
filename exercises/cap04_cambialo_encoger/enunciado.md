# Capítulo 4 · Cámbialo: que sbrk también sepa encoger

`sbrk(n)` mueve el *break*, la frontera de la memoria de datos del proceso,
`n` bytes hacia arriba. En Unix también se puede mover hacia abajo con un
número negativo: el proceso devuelve memoria que ya no necesita.

## Qué tienes que hacer

Abre [`sbrk.py`](sbrk.py). Tiene una copia de `sys_sbrk` que solo sabe
crecer. Cámbiala para que:

1. Entienda los números negativos. Los registros son de 16 bits sin signo,
   así que un -1000 llega como `0xFC18` (65536 - 1000). Cualquier valor
   de `0x8000` en adelante es negativo: réstale 65536.
2. Al encoger, quite de la tabla de páginas las páginas que quedan
   **enteras** por encima del nuevo break y devuelva sus marcos con
   `kernel.frame_allocator.free_frame`. No te olvides de sacarlos también
   de `process.frames`.
3. Devuelva -1 (`0xFFFF`) si el break quedaría por debajo de `HEAP_START`
   (0x8100), sin tocar nada.
4. Siga devolviendo el break antiguo cuando todo va bien.

Pista: una página `p` queda entera por encima del break nuevo `b` si
`p * 256 >= b`. Redondea hacia arriba: `(b + 255) // 256` es la primera
página que sobra.

## Cómo saber si está bien

```
pytest exercises/cap04_cambialo_encoger
```

Uno de los tests pide memoria, la devuelve e intenta leerla. Si tu sbrk de
verdad quitó la página, la MMU no encuentra la traducción y el kernel mata
al proceso.
