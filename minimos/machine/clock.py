# Capítulo 0 del libro: book/00-la-maquina.md (sección "El reloj").
#
# El reloj cuenta instrucciones ejecutadas y, cada cierto número de ellas,
# avisa de que toca una interrupción. Es lo que permite al kernel recuperar la
# CPU aunque el programa que corre no quiera soltarla (capítulo 2).
#
# Para que la ejecución sea reproducible, el reloj no mira la hora real: cuenta
# instrucciones. Si se le pone "jitter" (variación), cada intervalo cambia un
# poco, pero la variación sale de un generador aleatorio con semilla, así que
# la misma semilla da siempre los mismos intervalos.


class Clock:
    def __init__(self, interval, jitter, random_generator):
        if interval < 1:
            raise ValueError("el intervalo del reloj tiene que ser al menos 1")
        self.interval = interval
        self.jitter = jitter
        self.random_generator = random_generator
        self.interrupts_raised = 0
        self.instructions_until_interrupt = self._next_interval()

    def set_interval(self, interval):
        """Cambia cada cuántas instrucciones interrumpe y reinicia la cuenta."""
        if interval < 1:
            raise ValueError("el intervalo del reloj tiene que ser al menos 1")
        self.interval = interval
        self.instructions_until_interrupt = self._next_interval()

    def tick(self):
        """Se llama tras cada instrucción. Devuelve True si toca interrumpir."""
        self.instructions_until_interrupt -= 1
        if self.instructions_until_interrupt > 0:
            return False
        self.interrupts_raised += 1
        self.instructions_until_interrupt = self._next_interval()
        return True

    def _next_interval(self):
        if self.jitter == 0:
            return self.interval
        variation = self.random_generator.randint(-self.jitter, self.jitter)
        return max(1, self.interval + variation)
