# Capítulo 8 · Cámbialo: la orden interna exit

Ahora mismo, la shell solo termina cuando no queda nada que leer (Ctrl+D en
el modo interactivo). Vamos a enseñarle la orden `exit`.

`exit` no puede ser un programa aparte: un programa que termina solo se
termina a sí mismo, no a la shell que lo lanzó. Tiene que ser una **orden
interna**: algo que la shell reconoce y hace ella misma, sin `fork` ni
`exec`. Las shells de verdad tienen varias: `exit`, `cd`, `export`...

## Qué tienes que hacer

Escribe en [`orden_exit.py`](orden_exit.py) el ensamblador que mira si la
línea leída es exactamente `exit`. Si lo es, salta a la etiqueta `salir`
(que ya existe en la shell y hace `exit(0)`). Si no, deja que el código
siga hacia abajo.

Lo que sabes cuando empieza tu código:

- La línea está en memoria desde 0x8090, terminada en salto de línea y con
  un byte 0 detrás. La línea `exit` es: `e x i t \n 0`.
- Nuestra CPU no tiene instrucciones para leer un byte suelto, pero `LOAD`
  lee **dos** bytes: el de la dirección y el siguiente, como un número
  (el primero es la parte alta). Así, en 0x8090 hay 0x6578 (`e` es 0x65 y
  `x` es 0x78).
- Para comparar dos números, réstalos con `SUB` y mira si queda 0 con `JZ`
  o `JNZ`.
- Puedes usar los cuatro registros. Pon tus etiquetas con nombres que no
  existan ya en la shell (por ejemplo `no_es_exit`).

Pista: hacen falta tres comparaciones, en 0x8090, 0x8092 y 0x8094. Busca en
una tabla ASCII los números de `i`, `t` y el salto de línea.

## Cómo saber si está bien

```
pytest exercises/cap08_cambialo_exit
```
