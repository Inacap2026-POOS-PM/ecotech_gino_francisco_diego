"""
En esta pestaña se conecta con la API de monedas internacionales que nos entrega
información de los indicadores económicos, entregando el tipo de cambio y las 
monedas internacionales a la que se refiere
"""

import os
import requests
from servicios.diccionario import MONEDAS, validacion_moneda
from dotenv import load_dotenv

load_dotenv()

def validar_cantidad():
    while True:
        moneda_limite = float(input("indica la cantidad a convertir:"))
        if moneda_limite > 0:
            return moneda_limite
        print("La cantidad de dinero debe ser positiva")

def moneda_api():
    print("Indique la sigla de la moneda base: ")
    moneda_base = validacion_moneda()

    url = f'https://api.frankfurter.dev/v2/rates?base={moneda_base}'

    respuesta = requests.get(url, timeout=10)

    monedas = respuesta.json()

    print("Indique la sigla de la moneda que busca transformar: ")
    moneda_busqueda = validacion_moneda()

    moneda_cantidad = validar_cantidad()

    for moneda in monedas:
        if moneda["quote"] == moneda_busqueda:
            resultado = moneda["rate"]
            resultado_final = resultado * moneda_cantidad
            print(f"El valor a pagar en {moneda_busqueda} es de: {resultado_final}")
            return

    calculo_final, moneda_busqueda = moneda_api()
    print(f"El valor a pagar en {moneda_busqueda} es de: {calculo_final}")