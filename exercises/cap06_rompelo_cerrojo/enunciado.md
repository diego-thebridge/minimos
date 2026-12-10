# Capítulo 6 · Rómpelo: un cerrojo sin SWAP

¿Hace falta de verdad una instrucción especial para hacer un cerrojo? Parece
que bastaría con mirar si está libre y, si lo está, cogerlo.

## Qué tienes que hacer

1. Abre [`roto.py`](roto.py). Tiene el cerrojo del capítulo, hecho con
   `SWAP`. Cámbialo por este, que mira con `LOAD` y coge con `STORE`:

   ```
   coger:
           LOADI r3, 0xF002
           LOAD r0, [r3]          ; ¿está libre?
           JNZ r0, coger          ; no: otra vez
           LOADI r0, 1
           STORE r0, [r3]         ; sí: lo cojo
   ```

2. Antes de ejecutar nada, piensa: ¿qué pasa si el reloj interrumpe a un
   proceso justo después del `JNZ`, cuando ya ha visto el cerrojo libre pero
   todavía no ha escrito el 1? ¿Qué ve el otro proceso entonces?

3. El escenario ejecuta el contador con 10 semillas distintas. Escribe en
   [`respuestas.py`](respuestas.py) con cuántas crees que acaba en 400, y
   compruébalo:

   ```
   python -m exercises.cap06_rompelo_cerrojo.observar
   ```

## Cómo saber si está bien

```
pytest exercises/cap06_rompelo_cerrojo
```

Mirar y coger tienen que ser **una sola operación** que nadie pueda partir
por la mitad. Ese es el trabajo de `SWAP`, y de las instrucciones atómicas
de los procesadores reales.
