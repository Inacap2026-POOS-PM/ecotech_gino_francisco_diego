"""
En esta pestaña se conecta con la API de monedas internacionales que nos entrega
información de los indicadores económicos, entregando el tipo de cambio y las 
monedas internacionales a la que se refiere
"""

import requests


url = ''

respuesta = requests.get(url)

print(respuesta.status_code)
print(respuesta.text)
