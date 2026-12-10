# Capítulo 7 · Rómpelo: olvidarse de apuntar el bloque

Cuando un fichero crece, el sistema de ficheros busca un bloque libre en el
mapa de bits, lo marca como ocupado y se lo da. ¿Qué pasa si se olvida de
marcarlo?

## Qué tienes que hacer

1. Abre [`roto.py`](roto.py). Tiene una copia de `allocate_block`. Borra la
   línea `self.set_block_used(block_number, True)`.

2. Lee [`escenario.py`](escenario.py). Se escribe "hola mundo" en `/a.txt`,
   luego "adios" en `/b.txt`, y después se hace `cat /a.txt`.

3. Antes de ejecutar nada, piensa: cuando `/b.txt` pide un bloque, ¿cuál le
   toca? Recuerda que `allocate_block` también **pone a ceros** el bloque que
   entrega, y que la consola no enseña los bytes 0. ¿Qué enseña el `cat`?

4. Escribe tu predicción en [`respuestas.py`](respuestas.py), con los saltos
   de línea (`"\n"`), y compruébala:

   ```
   python -m exercises.cap07_rompelo_mapa.observar
   ```

## Cómo saber si está bien

```
pytest exercises/cap07_rompelo_mapa
```

Fíjate en que ninguna orden ha dado error. El sistema de ficheros está
corrupto y nadie se ha enterado. Por eso los sistemas reales tienen
herramientas como `fsck`, que recorren el disco comprobando que el mapa de
bits y los inodos cuentan la misma historia.
