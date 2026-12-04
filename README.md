# Proyecto Programación Orientada a Objeto Seguro

Caso EcoTech Solutions - TI3021

## Cómo ejecutar

1. Crear y activar el entorno virtual (`python -m venv .venv` y luego `.venv\Scripts\activate` en Windows o `source .venv/bin/activate` en Linux/Mac)
2. `pip install -r requirements.txt`
3. (Opcional) Copiar `.env.example` como `.env`. Si no existe, el programa usa SQLite con el archivo `ecotech.db`
4. `python main.py` (con SQLite las tablas se crean solas la primera vez; `python crear_esquema.py` sigue disponible para crearlas a mano)

Para usar **Supabase** en vez de SQLite, el `.env` debe tener `DB_MOTOR=supabase`, `SUPABASE_URL` y `SUPABASE_KEY`, y el esquema de `db/02_esquema_supabase.sql` ejecutado en el editor SQL de Supabase. Las claves nunca se suben a Git (`.env` está en `.gitignore`).

`main.py` abre un menú de consola para registrar, buscar, listar, actualizar y dar de baja empleados, y para registrar y listar departamentos. La opción 8 ejecuta las pruebas automáticas (incluye el intento de inyección SQL con `' OR '1'='1`) y la opción 9 muestra el polimorfismo.

## Arquitectura

| Capa | Archivos | Responsabilidad |
|---|---|---|
| Dominio | `dominio/` | Clases del modelo UML (`Persona`, `Empleado`, `Usuario`, `Departamento`, `Proyecto`, `RegistroTiempo`) y excepciones propias. No contiene SQL |
| Persistencia | `infraestructura/` | Repositorios con el SQL. `base.py` define las clases abstractas (el contrato CRUD) y cada motor (SQLite, Supabase) las implementa |
| Aplicación | `main.py` | Menú de consola y validación de las entradas del usuario |

Como el programa solo conoce el contrato de `base.py`, cambiar de motor no obliga a modificar el dominio ni el menú.

## Decisiones (C08)

| Decisión | Opciones | La nuestra |
|---|---|---|
| ¿Se borra de verdad? | DELETE real · marcar activo = 0 | Borrado lógico: se marca activo = 0 y las consultas filtran activo = 1 |
| ¿Qué pasa con los hijos? | Cascada · impedir el borrado · dejarlos huérfanos | Como el borrado de empleados es lógico, sus registros de tiempo se conservan como historial. La cascada (ON DELETE CASCADE) queda en el esquema por si se borra físicamente. Un departamento con empleados asignados no se puede borrar (lo impide la llave foránea) |
| ¿Qué pasa si se vuelve a guardar un empleado dado de baja? | Error por RUT duplicado · reactivarlo | Se reactiva: `guardar` actualiza sus datos y pone activo = 1. Si el empleado sigue activo, se rechaza por RUT duplicado |
| ¿Quién asigna el id? | La base (autoincremento) · el programa | El empleado usa el RUT como id; departamento y proyecto usan autoincremento de la base |

## Qué pasa cuando algo falla (C09)

| Situación | Qué pasa | ¿Bien manejado? |
|---|---|---|
| Guardar un empleado con un RUT que ya está activo | `RutDuplicadoError`. No se escribe nada | ✔ |
| Guardar un empleado dado de baja con el mismo RUT | Se reactiva con los datos nuevos | ✔ |
| Crear un empleado con sueldo negativo | `DatoInvalidoError: El sueldo debe ser mayor a 0` (lo valida el setter) | ✔ |
| Crear un empleado con sueldo en texto (`"mil"`) | `DatoInvalidoError: El sueldo base debe ser un número entero` | ✔ |
| Crear un empleado con la fecha en texto (`"2024-01-01"`) | `DatoInvalidoError: La fecha de ingreso debe ser una fecha válida` | ✔ |
| Crear un empleado con RUT o nombre vacío, o con RUT mal formado | `DatoInvalidoError` desde `Persona` | ✔ |
| Guardar un departamento con un nombre repetido | `ErrorDeIntegridad: UNIQUE constraint failed: departamento.nombre` | ✔ |
| Guardar un departamento sin gerente | `DatoInvalidoError: El gerente no puede estar vacío` | ✔ |
| Borrar un departamento que tiene empleados | `ErrorDeIntegridad: FOREIGN KEY constraint failed`. La llave foránea impide el borrado | ✔ |
| Buscar un empleado o departamento que no existe | `obtener` devuelve `None`. No encontrar algo no es un error | ✔ |
| Eliminar un empleado que no existe | `eliminar` devuelve `False` | ✔ |
| Actualizar un empleado que no existe | `actualizar` devuelve 0 filas modificadas y el menú informa `EmpleadoNoEncontradoError` | ✔ |
| Buscar con `' OR '1'='1` | `listar` devuelve `[]` y `obtener` devuelve `None`. No hay inyección SQL | ✔ |
| Ejecutar sin el archivo `.env` | Usa SQLite con `ecotech.db` por defecto y crea las tablas | ✔ |
| Ejecutar en un computador limpio sin las tablas | `crear_repositorios()` las crea antes de empezar | ✔ |
| Escribir texto, fechas inválidas o números mal escritos en el menú | Se vuelve a pedir el dato; el programa no se cae | ✔ |
| Falla la segunda escritura al guardar un empleado | SQLite: rollback de toda la transacción. Supabase: se borra a mano la persona recién creada | ✔ |

Jerarquía de errores: `EcoTechError` (negocio: `DatoInvalidoError`, `RutDuplicadoError`, `EmpleadoNoEncontradoError`) y `ErrorDeConexion` (base de datos; su subclase `ErrorDeIntegridad` indica una restricción violada). `main.py` captura ambas familias por separado. En la ES3 se agregó además un `except Exception` final solo como red de seguridad para errores no previstos (ver Paso 3).

## ES3 - Paso 1: consumo de servicios externos

| API | Archivo | Para qué se usa | Datos que se toman |
|---|---|---|---|
| OpenWeatherMap (`/data/2.5/weather`) | `apis/api_tiempo.py` | Planificación operativa: saber si el clima de la ciudad del proyecto permite trabajar en terreno | Temperatura, humedad, descripción y código del clima |
| mindicador.cl (`/api/dolar`, `/api/euro`) | `apis/api_moneda.py` | Pagos internacionales: convertir el sueldo base (CLP) a la moneda del país del proyecto | Valor más reciente y su fecha |

- Se usa la librería `requests` con `timeout=10` en cada solicitud, para que el programa no quede colgado si la API no responde.
- Se revisa el código HTTP antes de leer el JSON (200 = correcto; 404, 401 y otros se informan con un mensaje claro).
- La API key de OpenWeatherMap se lee desde `.env` (`OPENWEATHER_API_KEY`); nunca se escribe en el código. `.env.example` la muestra vacía.
- Cualquier falla de una API se convierte en `ErrorServicioExterno` (`apis/errores.py`). `main.py` la captura y el menú continúa; el mensaje no muestra la URL ni la llave.
- En el menú: opción 10 (clima de un proyecto, con advertencias por lluvia, tormenta, nieve, temperatura bajo 2 °C o sobre 32 °C y humedad sobre 90 %) y opción 11 (pago de un empleado en USD o EUR).

### Uso de IA en este paso

| Código sugerido por la IA | Problema detectado | Ajuste realizado |
|---|---|---|
| `obtener_clima(ciudad, api_key)` | La llave se pasaba como parámetro, lo que invita a escribirla en el código | Se lee desde `.env` con `os.getenv` |
| `obtener_clima` | Faltaba `import requests` (fallaba con `NameError`) | Se agregó el import |
| `obtener_clima` | Devolvía `None` ante cualquier error, sin decir qué pasó | Lanza `ErrorServicioExterno` con un mensaje según el código HTTP |
| `obtener_clima` | Si el JSON venía incompleto, se caía con `KeyError` | Se captura y se informa como formato inesperado |
| `obtener_clima` | Buscaba solo por nombre de ciudad (puede encontrar una ciudad de otro país) | Se agrega el país: `Santiago,CL` |

## ES3 - Paso 2: mecanismos básicos de seguridad

### Inicio de sesión

- Al abrir `main.py` se pide usuario y contraseña. **Solo un usuario autenticado llega al menú.**
- La primera vez (si no existe `usuarios.json`), el programa pide crear la cuenta de Administrador.
- Las contraseñas se escriben con `getpass`, así no se ven en pantalla.
- Hay 3 intentos como máximo. Después de cada fallo el programa espera 1 segundo, para frenar los intentos automáticos.
- El mensaje de error es siempre "Usuario o contraseña incorrectos": no dice cuál de los dos falló, para no ayudar a adivinar cuentas.

### Cómo se guardan las credenciales (`seguridad/contrasenas.py`)

Las contraseñas **nunca se guardan**. Se guarda un hash PBKDF2-SHA256 con sal aleatoria y 200.000 iteraciones, en el formato `pbkdf2_sha256$iteraciones$sal$hash`.

| Decisión | Por qué |
|---|---|
| Hash en vez de encriptación reversible | Un hash no se puede revertir. Si alguien roba `usuarios.json`, no obtiene las contraseñas. Con encriptación, quien robe la llave podría descifrarlas todas |
| Sal aleatoria por usuario | Dos usuarios con la misma contraseña quedan con hashes distintos y no sirven las tablas precalculadas |
| 200.000 iteraciones | Hace lento probar millones de contraseñas por fuerza bruta |
| `hmac.compare_digest` para comparar | Tarda lo mismo aunque la diferencia esté en el primer carácter, así no se puede adivinar midiendo tiempos |
| Si el usuario no existe, igual se calcula un hash | La respuesta tarda lo mismo con usuarios reales e inexistentes |

La clase `Usuario` del dominio usa estas mismas funciones.

### Usuarios y roles (`seguridad/autenticacion.py`)

- Los usuarios se guardan localmente en `usuarios.json` (nombre, rol y hash). El archivo está en `.gitignore`, se crea con permisos `600` (solo el dueño puede leerlo) y se escribe por completo en un archivo temporal antes de reemplazarlo, para que nunca quede a medio escribir.
- **Administrador:** todas las opciones, incluida la 12 (crear usuarios).
- **Empleado:** solo consulta (buscar y listar empleados, listar departamentos, polimorfismo y clima). Las opciones que no puede usar no aparecen en su menú y, si las escribe igual, se rechazan.

### Validación de entradas (`seguridad/validaciones.py`)

Se usa una lista blanca: se define qué se permite y se rechaza todo lo demás. Si un dato no es válido, se vuelve a pedir y el programa no se cae.

| Dato | Regla |
|---|---|
| Usuario | 3 a 20 caracteres: letras, números, punto o guion bajo. No puede estar vacío |
| Contraseña nueva | 8 a 64 caracteres, con al menos una letra y un número. Se pide dos veces |
| Ciudad (API del clima) | 2 a 50 caracteres: letras (con tildes y ñ), espacios y guiones. Rechaza `& ? = / #`, que podrían alterar la consulta a la API |
| Moneda (API de indicadores) | Solo `USD` o `EUR` |
| RUT | Formato `12345678-9`, validado por la clase `Persona` |

### Datos sensibles

| Dato | Dónde está | Protección |
|---|---|---|
| API key de OpenWeatherMap, llaves de Supabase | `.env` | Fuera del código y en `.gitignore`. `.env.example` las muestra vacías |
| Contraseñas | `usuarios.json` | Solo el hash, archivo en `.gitignore` con permisos `600` |
| Contraseña mientras se escribe | Terminal | `getpass` no la muestra |
| Mensajes de error de las APIs | Pantalla | No muestran la URL ni la llave |

## ES3 - Paso 3: manejo de errores

**Regla principal:** el usuario ve un mensaje simple y el detalle técnico se guarda en `errores.log` (`infraestructura/registro.py`). `errores.log` está en `.gitignore`.

| Situación | Qué ve el usuario | Qué queda en `errores.log` |
|---|---|---|
| Sin internet al consultar una API | "No se pudo conectar con el servicio... Revisa tu internet" | Solo el tipo de error (`ConnectionError`) |
| La API no responde en 10 segundos | "El servicio... tardó demasiado. Intenta más tarde" | "no respondió a tiempo" |
| Código HTTP 401 | "rechazó la API key (revísala en el archivo .env)" | El código |
| Código HTTP 404 | "No se encontró la ciudad..." | El código |
| Código HTTP 429 | "Se hicieron demasiadas consultas. Espera un momento" | El código |
| Código HTTP 500 o más | "El servicio no está disponible en este momento" | El código |
| La API responde con un JSON distinto al esperado | "La respuesta no tiene el formato esperado" | El tipo de error |
| Dato repetido en la base | "Ya existe un registro con ese dato" | El mensaje real de SQLite o Supabase (con nombres de tablas) |
| No hay conexión con Supabase | "No se pudo conectar con la base de datos. Revisa tu conexión a internet..." | El tipo de error |
| Error no previsto (un bug) | "Ocurrió un error inesperado. El detalle quedó registrado en errores.log" | El traceback completo |

En todos los casos **el menú sigue funcionando**.

- Antes se mostraban mensajes como `[Errno 8] nodename nor servname provided` o `UNIQUE constraint failed: departamento.nombre`, que revelan detalles internos (servidores, tablas, columnas). Ahora esos textos solo van al log.
- En los errores de conexión de las APIs se registra solo el tipo de error, porque el texto completo de `requests` incluye la URL y en OpenWeatherMap la URL lleva la API key (`appid=...`).
- Cada solicitud usa `timeout=10` para que el programa no quede esperando para siempre.
- El `except Exception` final del menú es solo una red de seguridad: los errores esperados se capturan antes, cada uno con su propio mensaje.

Ver `USO_IA.md` para el Paso 4.
