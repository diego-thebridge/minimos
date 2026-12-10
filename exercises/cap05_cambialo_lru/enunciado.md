# Capítulo 5 · Cámbialo: reemplazo LRU

FIFO echa la página que lleva más tiempo en la RAM, aunque se esté usando
sin parar. **LRU** (*least recently used*) echa la que lleva más tiempo **sin
usarse**: si no la has necesitado en mucho rato, probablemente tampoco la
necesites pronto.

## Qué tienes que hacer

Abre [`lru.py`](lru.py) y completa `LruPolicy`. Tiene los mismos cuatro
métodos que `FifoPolicy`, en
[`minimos/kernel/replacement.py`](../../minimos/kernel/replacement.py):

- `loaded(key, now)`: la página acaba de entrar. Cuenta como usada en `now`.
- `used(key, now)`: la página se ha usado en el instante `now`.
- `forget(key)`: la página ha salido; olvídala.
- `choose_victim(candidates)`: de las claves de `candidates`, devuelve la
  que se usó hace más tiempo (la de `now` más pequeño). Si hay empate, la de
  clave más pequeña, para que todo sea predecible.

Pista: basta con un diccionario `clave → último uso`.

## Cómo saber si está bien

```
pytest exercises/cap05_cambialo_lru
```

Los tests prueban tu política en el simulador (con la lista de OSTEP y con
la de la anomalía de Belady) y luego dentro del kernel de la demo.

Una cosa curiosa: en el simulador, tu LRU ve **cada** acceso. Dentro del
kernel, no. El kernel solo se entera de que una página se ha usado por la
marca "usada" de la MMU, y solo la mira cuando entra por una trampa. Así que
dentro del kernel tu LRU es una aproximación: sabe qué páginas se usaron
durante el último rato, no el orden exacto. Los sistemas reales tienen el
mismo problema y lo resuelven igual, con aproximaciones como el algoritmo
del reloj.
