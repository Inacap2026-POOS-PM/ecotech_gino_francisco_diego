"""
Error propio para las fallas al consultar servicios externos (APIs).

Así main.py puede capturar un solo tipo de error, sin conocer los
detalles de la librería requests, y el mensaje que ve el usuario
nunca incluye la URL ni la API key.
"""


class ErrorServicioExterno(Exception):
    """No se pudo obtener o interpretar la respuesta de una API externa."""
