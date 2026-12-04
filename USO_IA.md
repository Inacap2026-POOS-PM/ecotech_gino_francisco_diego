# Paso 4: uso y ajuste de código generado con IA

**Herramienta usada:** Claude (asistente de IA de Anthropic).

**Cómo se usó:** se le pidió explicar la guía y generar código para cada paso. Todo el código propuesto se probó y se revisó buscando problemas de **validación**, **autenticación** y **manejo de errores** antes de dejarlo en el proyecto. Algunas partes se usaron tal cual, otras se modificaron y otras se descartaron.

## 1. Fragmentos generados, problemas encontrados y ajustes

### 1.1 Consulta del clima (`apis/api_tiempo.py`)

Código propuesto por la IA:

```python
def obtener_clima(ciudad, api_key):
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": ciudad, "appid": api_key, "units": "metric", "lang": "es"}
    respuesta = requests.get(url, params=params, timeout=10)
    if respuesta.status_code == 200:
        d = respuesta.json()
        return {"temperatura": d["main"]["temp"], "humedad": d["main"]["humidity"],
                "estado": d["weather"][0]["description"]}
    return None
```

| Problema detectado | Tipo | Ajuste |
|---|---|---|
| Faltaba `import requests`: al usarla fallaba con `NameError` | Error | Se agregó el import |
| La API key llegaba como parámetro, lo que invita a escribirla dentro del código | Seguridad (datos sensibles) | Se lee desde `.env` con `os.getenv("OPENWEATHER_API_KEY")` |
| Ante cualquier error devolvía `None`, sin decir qué pasó | Manejo de errores | Lanza `ErrorServicioExterno` con un mensaje según el código HTTP |
| Si el JSON venía incompleto, se caía con `KeyError` | Manejo de errores | Se captura y se informa como "formato inesperado" |
| La ciudad se enviaba sin revisar (por ejemplo `Santiago&appid=otra`) | Validación | `validar_ciudad` solo acepta letras, espacios y guiones |
| Solo se buscaba por nombre: "Santiago" podía ser otra ciudad del mundo | Lógica | Se agrega el país: `Santiago,CL` |

**Decisión:** se usó la idea (`requests.get` con `params` y `timeout`) y se **modificó**.

### 1.2 Consulta del dólar (`apis/api_moneda.py`)

Código propuesto por la IA:

```python
def obtener_dolar():
    respuesta = requests.get("https://mindicador.cl/api/dolar", timeout=10)
    if respuesta.status_code == 200:
        return respuesta.json()["serie"][0]["valor"]
    return None
```

| Problema detectado | Tipo | Ajuste |
|---|---|---|
| Solo servía para el dólar | Diseño | `obtener_tipo_cambio(moneda)` con una lista de monedas permitidas (USD, EUR) |
| Sin internet, `requests` lanzaba una excepción y el programa se cerraba | Manejo de errores | `try/except` de `requests.Timeout` y `requests.RequestException` |
| Si la serie venía vacía, fallaba con `IndexError` | Manejo de errores | Se captura `IndexError` (y `KeyError`, `ValueError`) |
| No revisaba que el valor fuera positivo (se dividiría por 0) | Validación | Se rechaza un valor menor o igual a 0 |
| La moneda la escribía el usuario sin revisar | Validación | `validar_moneda` solo acepta USD o EUR |

**Decisión:** se **modificó**.

### 1.3 Mensajes de error (revisión de código existente)

Al probar el sistema sin internet apareció: `Error: No se pudo conectar con Supabase: [Errno 8] nodename nor servname provided, or not known`. Al guardar un departamento repetido: `UNIQUE constraint failed: departamento.nombre`.

| Problema detectado | Tipo | Ajuste |
|---|---|---|
| Los mensajes mostraban detalles internos: errores del sistema operativo, nombres de tablas y columnas | Seguridad (exposición de información) | Mensajes simples para el usuario y el detalle en `errores.log` |
| Al proponer el registro de errores, se vio que el texto de las excepciones de `requests` incluye la URL completa, y en OpenWeatherMap esa URL lleva la API key | Seguridad (datos sensibles) | Solo se registra el tipo de error (`type(e).__name__`), nunca el texto completo |

**Decisión:** se **modificó**.

### 1.4 Contraseñas (`seguridad/contrasenas.py`)

| Problema detectado | Tipo | Ajuste |
|---|---|---|
| La clase `Usuario` tenía su propio código de hash y el inicio de sesión necesitaba otro: dos copias de lo mismo pueden quedar distintas | Autenticación | Una sola función (`generar_hash` / `verificar_contrasena`) usada por ambos |
| La sal solo existía en memoria, así que no se podía guardar al usuario y verificarlo al día siguiente | Autenticación | Se guarda junto al hash: `pbkdf2_sha256$iteraciones$sal$hash` |
| Si el usuario no existía, la respuesta era más rápida, y eso revela qué usuarios existen | Autenticación | Se calcula un hash falso igual, para que tarde lo mismo |

**Decisión:** se **modificó**.

## 2. Alternativas evaluadas y descartadas

| Alternativa | Por qué se descartó |
|---|---|
| Encriptar las contraseñas con una llave (por ejemplo, Fernet de `cryptography`) | Lo encriptado se puede desencriptar: quien robe la llave obtiene todas las contraseñas. Un hash no se puede revertir y basta para comparar |
| Comparar el hash con `==` | `==` termina antes cuando encuentra la primera diferencia. `hmac.compare_digest` tarda siempre lo mismo |
| Mostrar "usuario no existe" o "contraseña incorrecta" por separado | Le dice a un atacante qué usuarios existen. Se muestra un solo mensaje |
| Escribir la API key en el código para probar más rápido | Quedaría en GitHub. Se usa `.env`, que está en `.gitignore` |
| Mostrar el error completo (`print(e)`) para depurar más fácil | Expone información interna. El detalle va solo a `errores.log` |

## 3. Pruebas realizadas

- Consulta real del dólar (opción 11): 500.000 CLP → 487,99 USD con el dólar a $1.024,61.
- API key recién creada → mensaje "rechazó la API key" (código 401) y el menú siguió funcionando.
- Sin conexión a Supabase → mensaje de error y el programa no se cerró.
- Ciudad con símbolos (`Santiago&x=1`) → rechazada y se vuelve a pedir.
- 3 intentos de inicio de sesión fallidos → el programa se cierra.
- Un usuario con rol Empleado intenta la opción 1 → "No tienes permiso".
- Se revisó `errores.log` después de los errores: no contiene la API key.
