# Solución del ejercicio cap08_cambialo_exit.
#
# La línea "exit" queda en memoria como los bytes e x i t \n 0. Leídos de
# dos en dos: 0x6578 ("ex"), 0x6974 ("it") y 0x0A00 ("\n" y el 0).

BUILTINS = """
        LOADI r3, 0x8090
        LOAD r0, [r3]
        LOADI r2, 0x6578       ; "ex"
        SUB r0, r2
        JNZ r0, no_es_exit
        LOADI r3, 0x8092
        LOAD r0, [r3]
        LOADI r2, 0x6974       ; "it"
        SUB r0, r2
        JNZ r0, no_es_exit
        LOADI r3, 0x8094
        LOAD r0, [r3]
        LOADI r2, 0x0A00       ; salto de línea y el byte 0
        SUB r0, r2
        JNZ r0, no_es_exit
        JMP salir
no_es_exit:
"""
