# Capítulo 3 del libro: book/03-llamadas-al-sistema.md (sección "La consola").
# El capítulo 8 la usa también para leer lo que escribe el usuario.
#
# La consola es la pantalla y el teclado de MinimOS. Para que las ejecuciones
# sean reproducibles, el teclado no es de verdad: es una lista de líneas
# preparadas de antemano que se van entregando en orden. La demo de la shell
# puede cambiarla por el teclado real si se pide el modo interactivo.


class Console:
    def __init__(self, input_lines=None, read_from_keyboard=False, echo=False):
        self.output = ""
        self.pending_input_lines = list(input_lines or [])
        self.read_from_keyboard = read_from_keyboard
        # Si echo es True, lo que se escribe también sale por la terminal real.
        self.echo = echo

    def write(self, data):
        """Escribe bytes en la pantalla. Los bytes 0 se ignoran."""
        text = bytes(byte for byte in data if byte != 0).decode("utf-8", errors="replace")
        self.output += text
        if self.echo:
            print(text, end="", flush=True)

    def read_line(self):
        """Devuelve la siguiente línea tecleada, con su "\\n", o b"" si no hay más."""
        if self.read_from_keyboard:
            try:
                line = input()
            except EOFError:
                return b""
            return (line + "\n").encode("utf-8")
        if not self.pending_input_lines:
            return b""
        line = self.pending_input_lines.pop(0)
        if self.echo:
            print(line)
        self.output += line + "\n"
        return (line + "\n").encode("utf-8")
