"""
Registro de errores en el archivo errores.log.

Idea: el usuario ve un mensaje simple ("No se pudo conectar con la base
de datos"), y el detalle técnico (nombres de tablas, servidores, tipo de
error) queda guardado en errores.log, para que el programador pueda
revisarlo después. Así la pantalla no muestra información interna del
sistema. errores.log está en .gitignore.
"""

import logging

logging.basicConfig(
    filename="errores.log",
    level=logging.WARNING,
    format="%(asctime)s %(levelname)s %(message)s",
    encoding="utf-8",
)

log = logging.getLogger("ecotech")
