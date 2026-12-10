# Capítulo 6 · Cámbialo: cerrojos que duermen

El cerrojo que gira gasta CPU mientras espera: da vueltas comprobando si ya
está libre. Ceder la CPU con `yield` ayuda, pero el proceso sigue
despertándose una y otra vez para comprobarlo. Lo ideal es que quien espera
se **duerma** y que lo despierte quien suelta el cerrojo. Para eso hace falta
el kernel: es quien sabe dormir y despertar procesos (capítulo 3).

## Qué tienes que hacer

Abre [`cerrojos.py`](cerrojos.py) y completa dos llamadas al sistema:

- `lock_acquire(n)` (número 10): si el cerrojo `n` está libre, apunta que
  ahora es del proceso y devuelve 0. Si lo tiene otro, el proceso se duerme
  en el canal `("lock", n)`.
- `lock_release(n)` (número 11): si el cerrojo es del proceso, lo suelta,
  despierta a quien duerma en `("lock", n)` y devuelve 0. Si no era suyo,
  devuelve -1 (`0xFFFF`).

Para saber quién tiene cada cerrojo usa el diccionario que te da
`lock_owners(kernel)`.

Pista: mira cómo duerme `sys_wait` en
[`minimos/kernel/syscalls_process.py`](../../minimos/kernel/syscalls_process.py).
Retrasa el pc del proceso 4 bytes antes de dormirlo: así, al despertar,
**repite la llamada** y vuelve a probar. Hace falta, porque cuando se
despierta otro puede haber cogido el cerrojo antes. Y devuelve `None` para
que el kernel no toque `r0`.

## Cómo saber si está bien

```
pytest exercises/cap06_cambialo_dormir
```

El test ejecuta el contador del capítulo con tus cerrojos y cinco semillas
distintas. Tiene que salir siempre 400, y tiene que haber algún proceso
dormido esperando el cerrojo.

Es la misma idea que los *sleeplocks* de xv6, en `kernel/sleeplock.c`.
