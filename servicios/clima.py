"""
En esta pestaña se conecta la API del clima para obtener información acerca de
la temperatura, estado del tiempo y humedad
"""

import requests


url = ''

respuesta = requests.get(url, timeout=10)


temperaturas = respuesta.json()
estado_tiempo = ...
humedad = ...

for temperatura in temperaturas:
    if temperatura['']:
        ...

print(respuesta.status_code)
print(respuesta.text)
