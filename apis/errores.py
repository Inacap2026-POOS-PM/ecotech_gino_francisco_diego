"""
Error propio para las fallas al consultar servicios externos (APIs).

Así main.py puede capturar un solo tipo de error, sin conocer los
detalles de la librería requests, y el mensaje que ve el usuario
nunca incluye la URL ni la API key.
"""


class ErrorServicioExterno(Exception):
    """No se pudo obtener o interpretar la respuesta de una API externa."""


def mensaje_segun_codigo(codigo, servicio):
    """Traduce el código HTTP de la respuesta a un mensaje para el usuario.

    200 = correcto (no llega aquí)
    401 = la API key no es válida o no está activa
    404 = no se encontró lo que se buscó
    429 = demasiadas consultas en poco tiempo
    500 o más = el servidor de la API tiene problemas
    """
    if codigo == 401:
        return f"El servicio {servicio} rechazó la API key (revísala en el archivo .env)"
    if codigo == 404:
        return f"El servicio {servicio} no encontró el dato solicitado"
    if codigo == 429:
        return f"Se hicieron demasiadas consultas al servicio {servicio}. Espera un momento"
    if codigo >= 500:
        return f"El servicio {servicio} no está disponible en este momento. Intenta más tarde"
    return f"El servicio {servicio} respondió con un error (código {codigo})"
