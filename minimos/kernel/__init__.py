# El kernel de MinimOS. Empieza a leer por kernel.py (capítulo 1 del libro).
#
# Regla de oro: los módulos de esta carpeta solo usan la máquina a través de
# su API pública, `from minimos.machine import ...`. Hay un test que lo vigila
# (tests/test_kernel_machine_boundary.py).

from .kernel import Kernel
from .process import Process, ProcessState
from .scheduler import RoundRobinScheduler

__all__ = ["Kernel", "Process", "ProcessState", "RoundRobinScheduler"]
