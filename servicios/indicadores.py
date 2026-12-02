"""
En esta pestaña se conecta con la API de monedas internacionales que nos entrega
información de los indicadores económicos, entregando el tipo de cambio y las 
monedas internacionales a la que se refiere
"""

import requests


url = 'https://api.frankfurter.dev/v2/rates?base=clp'

CLP = 1

respuesta = requests.get(url)

monedas = respuesta.json()

moneda_busqueda = input("Indica la sigla de la moneda a buscar:")
moneda_busqueda_fix = moneda_busqueda.upper()

moneda_cantidad = float(input("indica la cantidad a convertir:"))



for moneda in monedas:
    if moneda["quote"] == moneda_busqueda_fix:
        resultado = moneda["rate"]
        resultado_final = resultado * moneda_cantidad
        print(f"El valor final es: ", resultado_final)

print(respuesta.status_code)
