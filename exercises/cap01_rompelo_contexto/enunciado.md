# Capítulo 1 · Rómpelo: un cambio de contexto a medias

El cambio de contexto tiene que restaurar **todo** el estado de la CPU del
proceso que entra. Vamos a ver qué pasa si se olvida de una parte.

## Qué tienes que hacer

1. Abre [`roto.py`](roto.py). Ahí hay un `BrokenKernel`, un kernel igual
   que el normal salvo por `restore_context`. Cámbialo para que restaure la
   tabla de páginas y el pc del proceso que entra, **pero no sus
   registros**: la CPU se queda con los registros que dejó el proceso
   anterior. Pista: `self.machine.read_context()` te da los registros que
   hay ahora en la CPU.

2. Ejecuta el escenario con tu kernel roto:

   ```
   python -m exercises.cap01_rompelo_contexto.observar
   ```

   Son los mismos dos contadores de la demo del capítulo 1: A cuenta desde 1
   y B desde 100.

3. Mira la salida de A. Al principio todo va bien, pero en algún momento
   A imprime un número que no le corresponde. Escribe ese primer número
   extraño en [`respuestas.py`](respuestas.py), en
   `PRIMER_NUMERO_EXTRANO_DE_A`.

4. Piensa por qué. ¿De dónde sale ese número? ¿Por qué B se salta números
   y luego se pone a contar sin parar, hasta que el seguro de 2000
   instrucciones detiene la máquina? Pista: mira qué hay en r3 en cada
   proceso. (Esto no lo comprueba ningún test, pero es la parte importante.)

## Cómo saber si está bien

```
pytest exercises/cap01_rompelo_contexto
```

El test comprueba que tu kernel de verdad estropea a A y que tu respuesta
coincide con lo que hace tu kernel.
