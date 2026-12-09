# Ejercicios

Cada capítulo tiene al menos dos ejercicios:

- **Cámbialo**: modificas o amplías algo que funciona (otro algoritmo, una
  instrucción nueva, una función más del kernel).
- **Rómpelo**: estropeas algo a propósito, predices qué va a pasar y lo
  compruebas. Se aprende mucho viendo fallar un sistema de forma controlada.

Cada ejercicio vive en su carpeta, con un `enunciado.md`, el fichero que
tienes que editar y un test. El test falla hasta que el ejercicio está bien
resuelto:

```
pytest exercises/cap02_cambialo_prioridades
```

| Capítulo | Ejercicio | Tipo |
|----------|-----------|------|
| 0 | [Multiplicar sumando](cap00_cambialo_multiplicar/enunciado.md) | Cámbialo |
| 0 | [Provoca las trampas](cap00_rompelo_trampas/enunciado.md) | Rómpelo |
| 1 | [Matar un proceso](cap01_cambialo_kill/enunciado.md) | Cámbialo |
| 1 | [Un cambio de contexto a medias](cap01_rompelo_contexto/enunciado.md) | Rómpelo |
| 2 | [Planificación por prioridades](cap02_cambialo_prioridades/enunciado.md) | Cámbialo |
| 2 | [Una pila en vez de una cola](cap02_rompelo_pila/enunciado.md) | Rómpelo |
| 3 | [Una llamada al sistema nueva](cap03_cambialo_getppid/enunciado.md) | Cámbialo |
| 3 | [Un fork que no distingue](cap03_rompelo_fork/enunciado.md) | Rómpelo |
| 4 | [Que sbrk también sepa encoger](cap04_cambialo_encoger/enunciado.md) | Cámbialo |
| 4 | [Un fork que comparte en vez de copiar](cap04_rompelo_compartir/enunciado.md) | Rómpelo |
| 5 | [Reemplazo LRU](cap05_cambialo_lru/enunciado.md) | Cámbialo |
| 5 | [Olvidarse de la marca "escrita"](cap05_rompelo_sucia/enunciado.md) | Rómpelo |
| 6 | [Cerrojos que duermen](cap06_cambialo_dormir/enunciado.md) | Cámbialo |
| 6 | [Un cerrojo sin SWAP](cap06_rompelo_cerrojo/enunciado.md) | Rómpelo |
| 7 | [Borrar ficheros](cap07_cambialo_borrar/enunciado.md) | Cámbialo |
| 7 | [Olvidarse de apuntar el bloque](cap07_rompelo_mapa/enunciado.md) | Rómpelo |
| 8 | [La orden interna exit](cap08_cambialo_exit/enunciado.md) | Cámbialo |
| 8 | [Una shell que no espera](cap08_rompelo_wait/enunciado.md) | Rómpelo |

Las soluciones están en [`_soluciones/`](_soluciones/). Inténtalo antes de
mirarlas.
