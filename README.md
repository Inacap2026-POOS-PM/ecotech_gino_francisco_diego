# Proyecto Programación Orientada a Objeto Seguro

Caso EcoTech Solutions - TI3021

## Cómo ejecutar

1. Crear y activar el entorno virtual (`python -m venv .venv` y luego `.venv\Scripts\activate` en Windows o `source .venv/bin/activate` en Linux/Mac)
2. `pip install -r requirements.txt` (incluye `bcrypt`, `requests` y `python-dotenv`)
3. (Opcional) Copiar `.env.example` como `.env`. Si no existe, el programa usa SQLite con el archivo `ecotech.db`. Para el servicio de clima, el `.env` debe tener `VC_KEY` con la clave de Visual Crossing
4. `python main.py` (con SQLite las tablas se crean solas la primera vez; `python crear_esquema.py` sigue disponible para crearlas a mano)

Para usar **Supabase** en vez de SQLite, el `.env` debe tener `DB_MOTOR=supabase`, `SUPABASE_URL` y `SUPABASE_KEY`, y el esquema de `db/02_esquema_supabase.sql` ejecutado en el editor SQL de Supabase. Las claves nunca se suben a Git (`.env` está en `.gitignore`).

> **Nota:** el login (tabla `usuario`) está implementado para SQLite. Con Supabase habría que escribir la versión equivalente de `UsuarioRepositorio` y agregar la tabla `usuario` a su esquema.

## Inicio de sesión y roles

Al ejecutar `python main.py` el programa pide autenticarse antes de mostrar el menú:

1. **Primera ejecución:** si no existe ningún usuario, se solicita crear el **primer administrador**.
2. **Pantalla de inicio:** `1. Ingresar`, `2. Crear cuenta`, `0. Salir`.
3. **Ingresar:** pide usuario y contraseña (esta no se muestra al escribirla), con **3 intentos**.
4. **Crear cuenta:** registra un empleado con rol `Empleado`. Nadie puede crearse una cuenta de administrador por su cuenta: solo un administrador puede hacerlo desde la opción 12 del menú.

Cada rol ve únicamente las opciones del menú a las que tiene permiso:

| Rol | Módulos permitidos | Opciones del menú |
|---|---|---|
| Administrador | `empleados`, `departamentos`, `informes` | 1 a 9 y 12, además de clima y monedas |
| Empleado | `horas` | clima y monedas (y registro de horas cuando se agregue) |

## Menú

`main.py` abre un menú de consola que se ajusta al rol del usuario. Permite registrar, buscar, listar, actualizar y dar de baja empleados, registrar y listar departamentos, y registrar usuarios (opción 12). La opción 8 ejecuta las pruebas automáticas (incluye el intento de inyección SQL con `' OR '1'='1`), la opción 9 muestra el polimorfismo, la 10 consulta el clima y la 11 consulta monedas.

## Arquitectura

| Capa | Archivos | Responsabilidad |
|---|---|---|
| Dominio | `dominio/` | Clases del modelo UML (`Persona`, `Empleado`, `Usuario`, `Departamento`, `Proyecto`, `RegistroTiempo`), excepciones propias y `seguridad.py` (hash y verificación de contraseñas con bcrypt). No contiene SQL |
| Persistencia | `infraestructura/` | Repositorios con el SQL (`repositorio_empleado.py`, `repositorio_usuario.py`, etc.). `base.py` define las clases abstractas (el contrato CRUD) y cada motor (SQLite, Supabase) las implementa |
| Servicios | `servicios/` | Consumo de APIs externas: clima (`clima.py`) e indicadores económicos (`indicadores.py`) |
| Aplicación | `main.py` | Inicio de sesión, menú de consola según permisos y validación de las entradas del usuario |

Como el programa solo conoce el contrato de `base.py`, cambiar de motor no obliga a modificar el dominio ni el menú.

## Decisiones (C08)

| Decisión | Opciones | La nuestra |
|---|---|---|
| ¿Se borra de verdad? | DELETE real · marcar activo = 0 | Borrado lógico: se marca activo = 0 y las consultas filtran activo = 1 |
| ¿Qué pasa con los hijos? | Cascada · impedir el borrado · dejarlos huérfanos | Como el borrado de empleados es lógico, sus registros de tiempo se conservan como historial. La cascada (ON DELETE CASCADE) queda en el esquema por si se borra físicamente. Un departamento con empleados asignados no se puede borrar (lo impide la llave foránea) |
| ¿Qué pasa si se vuelve a guardar un empleado dado de baja? | Error por RUT duplicado · reactivarlo | Se reactiva: `guardar` actualiza sus datos y pone activo = 1. Si el empleado sigue activo, se rechaza por RUT duplicado |
| ¿Quién asigna el id? | La base (autoincremento) · el programa | El empleado usa el RUT como id; departamento y proyecto usan autoincremento de la base |
| ¿Cómo se guardan las contraseñas? | Texto plano · hash simple · hash con sal | Solo se guarda el hash bcrypt (12 rondas) con sal incluida en el propio hash. La contraseña en texto plano nunca se almacena y no se puede recuperar |
| ¿Cómo se asignan los roles? | Libre elección · fijo por flujo de registro | Quien crea su cuenta es siempre `Empleado`. El primer usuario del sistema es `Administrador` y solo un administrador puede crear otros |
| ¿Qué pasa con un empleado dado de baja que tiene cuenta? | Dejarlo entrar · bloquearlo | No puede iniciar sesión: la consulta de login exige `activo = 1` |

## Qué pasa cuando algo falla (C09)

| Situación | Qué pasa | ¿Bien manejado? |
|---|---|---|
| Guardar un empleado con un RUT que ya está activo | `RutDuplicadoError`. No se escribe nada | ✔ |
| Guardar un empleado dado de baja con el mismo RUT | Se reactiva con los datos nuevos | ✔ |
| Crear un empleado con sueldo negativo | `DatoInvalidoError: El sueldo debe ser mayor a 0` (lo valida el setter) | ✔ |
| Crear un empleado con sueldo en texto (`"mil"`) | `DatoInvalidoError: El sueldo base debe ser un número entero` | ✔ |
| Crear un empleado con la fecha en texto (`"2024-01-01"`) | `DatoInvalidoError: La fecha de ingreso debe ser una fecha válida` | ✔ |
| Crear un empleado con RUT o nombre vacío, o con RUT mal formado | `DatoInvalidoError` desde `Persona`. En el menú el RUT se vuelve a pedir hasta que tenga formato válido | ✔ |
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
| Contraseña de menos de 8 caracteres o de más de 72 bytes | `DatoInvalidoError`. Se valida antes de calcular el hash | ✔ |
| Las dos contraseñas escritas al registrarse no coinciden | Se informa y no se crea la cuenta | ✔ |
| Iniciar sesión con usuario inexistente o contraseña incorrecta | Mismo mensaje en ambos casos, para no revelar qué usuarios existen. Tras 3 intentos fallidos se cierra el programa | ✔ |
| Registrar un nombre de usuario que ya existe | `DatoInvalidoError: Ese nombre de usuario ya está en uso` (además lo impide `UNIQUE` en la base) | ✔ |
| Registrar un rol que no existe | `DatoInvalidoError: Rol desconocido`. Los roles se eligen de una lista, no se escriben | ✔ |
| Usar una opción del menú sin permiso | Mensaje "No tienes permiso para esta opción" y el menú continúa | ✔ |
| Hash guardado corrupto o con formato inválido | `verificar_contrasena` devuelve `False` en vez de lanzar error | ✔ |
| Falla la consulta al servicio de clima (sin conexión, timeout, clave inválida) | Se informa el problema y se vuelve al menú | ✔ |

Jerarquía de errores: `EcoTechError` (negocio: `DatoInvalidoError`, `RutDuplicadoError`, `EmpleadoNoEncontradoError`) y `ErrorDeConexion` (base de datos; su subclase `ErrorDeIntegridad` indica una restricción violada). `main.py` captura ambas familias por separado y nunca usa un `except` genérico.