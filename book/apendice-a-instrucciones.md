# Apéndice A · Las instrucciones de la máquina

> Este apéndice es una referencia, no hace falta leerlo de corrido. Vuelve
> aquí cuando quieras escribir o entender un programa de MinimOS.
> **Código:** [`minimos/machine/instructions.py`](../minimos/machine/instructions.py)
> y [`minimos/programs/assembler.py`](../minimos/programs/assembler.py)

## El juego de instrucciones

Nuestra CPU entiende 18 instrucciones (las cuatro de la pila llegan en el
capítulo 4 y `SWAP` en el capítulo 6), definidas en la clase `Opcode` de
[`minimos/machine/instructions.py`](../minimos/machine/instructions.py).

| Instrucción | Qué hace |
|-------------|----------|
| `LOADI r1, 5` | r1 = 5 |
| `LOAD r1, [r2]` | r1 = lo que hay en memoria en la dirección r2 |
| `STORE r1, [r2]` | guarda r1 en memoria, en la dirección r2 |
| `MOV r1, r2` | r1 = r2 |
| `ADD r1, r2` / `SUB r1, r2` | r1 = r1 + r2 / r1 = r1 − r2 |
| `ADDI r1, -1` | r1 = r1 + (−1) |
| `JMP destino` | salta a destino |
| `JZ r1, destino` / `JNZ r1, destino` | salta si r1 es / no es 0 |
| `SYSCALL` | llamada al sistema (provoca una trampa) |
| `HALT` | apaga la CPU (prohibida en modo usuario) |
| `NOP` | no hace nada |
| `SWAP r1, [r2]` | intercambia r1 con la memoria en la dirección r2, de una vez (capítulo 6) |
| `PUSH r1` / `POP r1` | guarda r1 en la pila / saca lo último de la pila a r1 (capítulo 4) |
| `CALL destino` / `RET` | llama a una subrutina / vuelve de ella (capítulo 4) |

Hay cuatro registros, `r0` a `r3`, de 16 bits cada uno: guardan números del 0
al 65535. Si una suma se pasa, da la vuelta (65535 + 1 = 0). Por eso
`ADDI r1, -1` funciona: −1 se guarda como 65535, y sumar 65535 es lo mismo
que restar 1. Las palabras de memoria que leen `LOAD` y `STORE` también
tienen 16 bits, es decir, 2 bytes.

Además está el **puntero de pila** (`sp`), que no es uno de los cuatro
registros: solo lo mueven `PUSH`, `POP`, `CALL` y `RET`. Un proceso empieza
con `sp = 0xF000` y la pila vacía; cada `PUSH` o `CALL` le resta 2.

## Cómo se guarda una instrucción

Todas las instrucciones ocupan 4 bytes:

```
  byte 0      byte 1               bytes 2 y 3
┌─────────┬───────────┬───────────┬───────────────────────┐
│ opcode  │ registro A│ registro B│  valor (16 bits)      │
└─────────┴───────────┴───────────┴───────────────────────┘
   qué        4 bits      4 bits     un número o una
 instrucción                         dirección de salto
```

Por ejemplo, `ADDI r1, -1` se guarda como los bytes `07 10 FF FF`: opcode 7
(`ADDI`), registro A = 1, registro B = 0 y el valor 0xFFFF, que es −1. Las
funciones `encode_instruction` y `decode_instruction` hacen esta traducción
en los dos sentidos.

## Escribir programas

Escribir bytes a mano sería un tormento, así que hay un **ensamblador**:
`assemble`, en [`minimos/programs/assembler.py`](../minimos/programs/assembler.py),
convierte texto en bytes. Reglas:

- Lo que va detrás de `;` es un comentario.
- `nombre:` define una **etiqueta**, un nombre para la dirección de la
  instrucción que viene después. Los saltos pueden usar ese nombre.
- Los registros se escriben `r0` a `r3`, y las direcciones de memoria entre
  corchetes: `[r2]`.
- Los números pueden ser decimales (`42`, `-1`) o hexadecimales (`0x2A`).
- `.word 42` mete un dato de 2 bytes en medio del programa.

Este es el programa de la demo del capítulo 0, de
[`minimos/programs/sum_numbers.py`](../minimos/programs/sum_numbers.py):

```
    LOADI r1, 5            ; r1 = n, el número que vamos a sumar
    LOADI r2, 0            ; r2 = total acumulado
bucle:
    ADD r2, r1             ; total = total + r1
    ADDI r1, -1            ; r1 = r1 - 1
    JNZ r1, bucle          ; mientras r1 no sea 0, repetimos
    LOADI r3, 128          ; r3 = dirección donde guardar el total
    STORE r2, [r3]         ; memoria[r3] = total
    HALT                   ; prohibido en modo usuario: trampa
```

El ensamblador da dos pasadas. En la primera solo apunta en qué dirección cae
cada etiqueta (`bucle` cae en la 8, porque antes hay dos instrucciones de 4
bytes). En la segunda traduce cada línea, y ya puede resolver saltos a
etiquetas que aparecen más abajo.

## Las llamadas al sistema disponibles

Un programa pide algo al kernel poniendo en `r0` el número de la llamada, en
`r1`, `r2` y `r3` los argumentos, y ejecutando `SYSCALL`. El resultado vuelve
en `r0`; 65535 (−1 en 16 bits) significa error. La tabla está en
[`minimos/kernel/syscalls.py`](../minimos/kernel/syscalls.py):

| `r0` | Llamada | Argumentos | Devuelve | Capítulo |
|------|---------|------------|----------|----------|
| 0 | `exit` | `r1`: código de salida | no vuelve | 1 |
| 1 | `print_number` | `r1`: el número | 0 | 1 |
| 2 | `getpid` | — | el pid | 3 |
| 3 | `fork` | — | pid del hijo al padre, 0 al hijo | 3 |
| 4 | `wait` | — | pid del hijo en `r0`, su código en `r1` | 3 |
| 5 | `exec` | `r1`: dirección del texto "programa argumentos", acabado en 0 | no vuelve si va bien | 3 |
| 6 | `write` | `r1`: descriptor, `r2`: dirección, `r3`: longitud | bytes escritos | 3 y 7 |
| 7 | `sbrk` | `r1`: cuántos bytes más | dónde empieza el trozo nuevo | 4 |
| 8 | `shared_page` | — | 0xF000, donde queda la página compartida | 6 |
| 9 | `yield` | — | 0, cuando le vuelve a tocar la CPU | 6 |
| 10 | `lock_acquire` | `r1`: número de cerrojo | 0 (ejercicio del capítulo 6) | 6 |
| 11 | `lock_release` | `r1`: número de cerrojo | 0, o −1 si no era suyo (ejercicio) | 6 |
| 12 | `open` | `r1`: ruta, `r2`: 0 leer / 1 escribir | un descriptor | 7 |
| 13 | `read` | `r1`: descriptor, `r2`: dirección, `r3`: longitud | bytes leídos (0 = fin) | 7 |
| 14 | `close` | `r1`: descriptor | 0 | 7 |
| 15 | `mkdir` | `r1`: ruta | 0 | 7 |
| 16 | `unlink` | `r1`: ruta | 0 (ejercicio del capítulo 7) | 7 |

---

[← Anterior](08-shell.md) · [Índice](README.md) · [Siguiente →](apendice-b-xv6.md)
