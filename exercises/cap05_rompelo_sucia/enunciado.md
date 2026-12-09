# Capítulo 5 · Rómpelo: olvidarse de la marca "escrita"

Cuando el kernel saca una página de la RAM que ya tiene una copia en el
disco, solo la vuelve a escribir si ha cambiado. Lo sabe por la marca
"escrita" (`dirty`) que pone la MMU. Así se ahorra escrituras, que en un
disco de verdad son lentas. ¿Y si nos saltamos la comprobación y no la
escribimos nunca?

## Qué tienes que hacer

1. Abre [`roto.py`](roto.py). Tiene una copia de `evict_page`. Cambia la
   línea `must_write = entry.dirty` por `must_write = False`.

2. Lee el programa de [`escenario.py`](escenario.py): un contador que suma 1
   cinco veces a un número guardado en la página A, mientras escribe en
   otras dos páginas. Solo hay 3 marcos de RAM, así que A sale al disco y
   vuelve varias veces.

3. Antes de ejecutar nada, piensa: ¿qué valor tiene A en el disco la primera
   vez que sale? Cuando vuelve y el programa le suma 1, ¿llega ese 1 al
   disco? ¿Qué número imprime al final?

4. Escribe tu predicción en [`respuestas.py`](respuestas.py) y compruébala:

   ```
   python -m exercises.cap05_rompelo_sucia.observar
   ```

   La salida enseña solo los viajes de la página A (la página 129).

## Cómo saber si está bien

```
pytest exercises/cap05_rompelo_sucia
```

Fíjate en que el programa no falla ni muere: simplemente da un resultado
equivocado. Es el peor tipo de error en un sistema operativo, porque nadie
se entera.
