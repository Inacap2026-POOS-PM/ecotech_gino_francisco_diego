import time
from datetime import date
from getpass import getpass

from apis.api_moneda import MONEDAS, calcular_pago, obtener_tipo_cambio
from apis.api_tiempo import evaluar_condiciones, obtener_clima
from apis.errores import ErrorServicioExterno
from infraestructura.repositorios import crear_repositorios
from infraestructura.conexion import ErrorDeConexion
from infraestructura.registro import log
from dominio.departamento import Departamento
from dominio.empleado import Empleado, Usuario
from dominio.excepciones import (
    DatoInvalidoError,
    EcoTechError,
    EmpleadoNoEncontradoError,
)
from dominio.persona import Persona
from dominio.registro_tiempo import RegistroTiempo
from seguridad.autenticacion import ROLES, RepositorioUsuarios
from seguridad.validaciones import validar_ciudad, validar_moneda

MAX_INTENTOS_LOGIN = 3
REPO_USUARIOS = RepositorioUsuarios()


# ---------------------------------------------------------------
# Lectura de datos por consola (cada función repite hasta que el
# dato sea válido, así una entrada incorrecta nunca detiene el programa)
# ---------------------------------------------------------------

def pedir_texto(mensaje):
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("  El dato no puede estar vacío.")


def pedir_entero(mensaje):
    while True:
        try:
            return int(input(mensaje).strip())
        except ValueError:
            print("  Debes ingresar un número entero (sin puntos ni letras).")


def pedir_validado(mensaje, validador):
    """Pide un dato y lo pasa por una función de validación hasta que sea válido."""
    while True:
        try:
            return validador(input(mensaje))
        except DatoInvalidoError as e:
            print(f"  {e}")


def pedir_contrasena(mensaje):
    """Pide una contraseña sin mostrarla en pantalla (getpass)."""
    while True:
        valor = getpass(mensaje)
        if valor:
            return valor
        print("  La contraseña no puede estar vacía.")


def pedir_fecha(mensaje):
    while True:
        texto = input(mensaje).strip()
        try:
            return date.fromisoformat(texto)
        except ValueError:
            print("  Fecha inválida. Usa el formato AAAA-MM-DD, por ejemplo 2024-03-01.")


# ---------------------------------------------------------------
# Opciones del menú
# ---------------------------------------------------------------

def registrar_empleado(repo_empleados, repo_departamentos):
    rut = pedir_texto("RUT (ej. 12345678-9): ")
    nombre = pedir_texto("Nombre completo: ")
    fecha = pedir_fecha("Fecha de ingreso (AAAA-MM-DD): ")
    sueldo = pedir_entero("Sueldo base (entero, sin puntos): ")
    # Las reglas del negocio (RUT, nombre, sueldo) las valida la clase Empleado
    empleado = Empleado(rut, nombre, fecha, sueldo)
    repo_empleados.guardar(empleado)
    print(f"  Empleado guardado: {empleado}")


def buscar_empleado(repo_empleados, repo_departamentos):
    rut = pedir_texto("RUT a buscar: ")
    empleado = repo_empleados.obtener(rut)
    print(f"  {empleado}" if empleado else "  No existe un empleado activo con ese RUT.")


def listar_empleados(repo_empleados, repo_departamentos):
    filtro = input("Filtrar por nombre (Enter para ver todos): ").strip()
    empleados = repo_empleados.listar(nombre_contiene=filtro or None)
    if not empleados:
        print("  No hay empleados para mostrar.")
    for empleado in empleados:
        print(f"  {empleado}")


def actualizar_sueldo(repo_empleados, repo_departamentos):
    rut = pedir_texto("RUT del empleado: ")
    empleado = repo_empleados.obtener(rut)
    if empleado is None:
        raise EmpleadoNoEncontradoError("No existe un empleado activo con ese RUT")
    empleado.sueldo_base = pedir_entero("Nuevo sueldo base: ")
    repo_empleados.actualizar(empleado)
    print(f"  Sueldo actualizado: {empleado}")


def dar_de_baja(repo_empleados, repo_departamentos):
    rut = pedir_texto("RUT del empleado a dar de baja: ")
    if repo_empleados.eliminar(rut):
        print("  Empleado dado de baja.")
    else:
        print("  No existe un empleado activo con ese RUT.")


def registrar_departamento(repo_empleados, repo_departamentos):
    nombre = pedir_texto("Nombre del departamento: ")
    gerente = pedir_texto("Gerente: ")
    departamento = Departamento(None, nombre, gerente)
    repo_departamentos.guardar(departamento)
    print(f"  Departamento guardado: {departamento}")


def listar_departamentos(repo_empleados, repo_departamentos):
    departamentos = repo_departamentos.listar()
    if not departamentos:
        print("  No hay departamentos registrados.")
    for departamento in departamentos:
        print(f"  {departamento}")


# ---------------------------------------------------------------
# Servicios externos (ES3 - Paso 1): clima e indicadores económicos
# ---------------------------------------------------------------

def consultar_clima_proyecto(repo_empleados, repo_departamentos):
    ciudad = pedir_validado("Ciudad donde se ejecuta el proyecto (ej. Santiago): ", validar_ciudad)
    clima = obtener_clima(ciudad)
    print(f"  Clima en {clima['ciudad']}:")
    print(f"    Temperatura : {clima['temperatura']:.1f} °C")
    print(f"    Humedad     : {clima['humedad']} %")
    print(f"    Estado      : {clima['estado']}")
    advertencias = evaluar_condiciones(clima)
    if advertencias:
        print("  Condiciones NO favorables para trabajo en terreno:")
        for advertencia in advertencias:
            print(f"    - {advertencia}")
    else:
        print("  Condiciones favorables para trabajo en terreno.")


def calcular_pago_internacional(repo_empleados, repo_departamentos):
    rut = pedir_texto("RUT del empleado: ")
    empleado = repo_empleados.obtener(rut)
    if empleado is None:
        raise EmpleadoNoEncontradoError("No existe un empleado activo con ese RUT")
    moneda = pedir_validado(
        f"Moneda del país del proyecto ({', '.join(MONEDAS)}): ",
        lambda texto: validar_moneda(texto, MONEDAS),
    )
    cambio = obtener_tipo_cambio(moneda)
    pago = calcular_pago(empleado.sueldo_base, cambio["valor"])
    print(f"  {cambio['nombre']} al {cambio['fecha']}: ${cambio['valor']:,.2f} CLP")
    print(f"  Sueldo base de {empleado.nombre}: ${empleado.sueldo_base:,} CLP")
    print(f"  Pago equivalente: {pago:,.2f} {moneda}")


# ---------------------------------------------------------------
# Autenticación (ES3 - Paso 2)
# ---------------------------------------------------------------

def pedir_nueva_cuenta(rol):
    """Pide usuario y contraseña (dos veces) y crea la cuenta."""
    while True:
        nombre = pedir_texto("  Nuevo usuario: ")
        contrasena = pedir_contrasena("  Contraseña (mín. 8, con letras y números): ")
        if pedir_contrasena("  Repite la contraseña: ") != contrasena:
            print("  Las contraseñas no coinciden.")
            continue
        try:
            nombre = REPO_USUARIOS.crear(nombre, contrasena, rol)
        except DatoInvalidoError as e:
            print(f"  {e}")
            continue
        print(f"  Usuario '{nombre}' creado con rol {rol}.")
        return


def crear_usuario_sistema(repo_empleados, repo_departamentos):
    rol = pedir_validado(
        f"Rol ({' / '.join(ROLES)}): ",
        lambda texto: _validar_rol(texto),
    )
    pedir_nueva_cuenta(rol)


def _validar_rol(texto):
    for rol in ROLES:
        if texto.strip().lower() == rol.lower():
            return rol
    raise DatoInvalidoError(f"Rol desconocido. Opciones: {', '.join(ROLES)}")


def iniciar_sesion():
    """Devuelve (usuario, rol) si las credenciales son correctas, o None
    si se agotan los intentos."""
    if not REPO_USUARIOS.hay_usuarios():
        print("\nNo hay usuarios registrados. Crea la cuenta de Administrador.")
        pedir_nueva_cuenta("Administrador")

    print("\n=== Inicio de sesión ===")
    for intento in range(1, MAX_INTENTOS_LOGIN + 1):
        nombre = pedir_texto("Usuario: ")
        contrasena = pedir_contrasena("Contraseña: ")
        rol = REPO_USUARIOS.autenticar(nombre, contrasena)
        if rol:
            return nombre.strip().lower(), rol
        restantes = MAX_INTENTOS_LOGIN - intento
        # Mensaje genérico: no revela si falló el usuario o la contraseña
        print(f"  Usuario o contraseña incorrectos. Intentos restantes: {restantes}")
        time.sleep(1)  # frena los intentos automáticos de adivinar
    print("Demasiados intentos fallidos. El programa se cerrará.")
    return None


# ---------------------------------------------------------------
# Pruebas automáticas (incluye el intento de inyección SQL)
# ---------------------------------------------------------------

def probar_empleados(repo):
    print("--- Empleados ---")
    # Si una corrida anterior dejó a Ana activa, se la da de baja primero para
    # que la prueba parta siempre del mismo estado y se pueda repetir.
    repo.eliminar("12345678-9")
    ana = Empleado("12345678-9", "Ana Rojas", date(2024, 3, 1), 950_000)
    repo.guardar(ana)
    print("1. Guardar y leer por RUT      :", repo.obtener("12345678-9"))
    print("2. Total de empleados activos  :", len(repo.listar()))
    print("3. Filtro 'Ana' (parametrizado):", len(repo.listar(nombre_contiene="Ana")), "resultado(s)")
    print("4. Inyeccion en el filtro      :", repo.listar(nombre_contiene="' OR '1'='1"), "(sin resultados: ataque inofensivo)")
    print("5. Inyeccion en el RUT         :", repo.obtener("' OR '1'='1"), "(no existe: ataque inofensivo)")
    ana.sueldo_base = 1_050_000
    print("6. Actualizar sueldo (filas)   :", repo.actualizar(ana))
    print("7. Dar de baja (borrado logico):", repo.eliminar("12345678-9"))
    print("8. Leer tras la baja           :", repo.obtener("12345678-9"), "(ya no aparece)")


def probar_departamentos(repo):
    print("--- Departamentos ---")
    ti = Departamento(None, "Tecnología", "Pedro Soto")
    repo.guardar(ti)
    print("1. Guardar (id asignado)       :", ti.id, ti.nombre, ti.gerente)
    print("2. Total de departamentos      :", len(repo.listar()))
    print("3. Inyeccion en el filtro      :", repo.listar(nombre_contiene="' OR '1'='1"), "(sin resultados: ataque inofensivo)")
    print("4. Inyeccion en el id          :", repo.obtener("' OR '1'='1"), "(no existe: ataque inofensivo)")
    ti.gerente = "María Pérez"
    print("5. Actualizar gerente (filas)  :", repo.actualizar(ti))
    print("6. Leer gerente actualizado    :", repo.obtener(ti.id).gerente)
    print("7. Eliminar                    :", repo.eliminar(ti.id))
    print("8. Leer tras eliminar          :", repo.obtener(ti.id), "(ya no existe)")


def ejecutar_pruebas(repo_empleados, repo_departamentos):
    for prueba, repo in ((probar_empleados, repo_empleados),
                         (probar_departamentos, repo_departamentos)):
        try:
            prueba(repo)
        except (EcoTechError, ErrorDeConexion) as e:
            print("Error:", e)


# ---------------------------------------------------------------
# Polimorfismo: un mismo mensaje (str / print) sobre objetos de
# distintas clases, sin preguntar de qué tipo es cada uno
# ---------------------------------------------------------------

def demostrar_polimorfismo(repo_empleados, repo_departamentos):
    persona = Persona("11111111-1", "Persona de ejemplo")
    empleado = Empleado("22222222-2", "Empleado de ejemplo", date(2024, 1, 15), 800_000)
    usuario = Usuario("33333333-3", "Usuario de ejemplo", date(2023, 6, 1),
                      900_000, "uejemplo", "clave-de-ejemplo", "Administrador")
    usuario.asignar_departamento(Departamento(1, "Tecnología", "Pedro Soto"))
    usuario.registrarHoras(RegistroTiempo(1, 8, date(2026, 10, 1), "Desarrollo", usuario.rut, 1))
    for objeto in (persona, empleado, usuario):
        print(f"  [{type(objeto).__name__}] {objeto}")
    print(f"  {usuario.generar_informe()}")
    print(f"  Contraseña correcta : {usuario.autenticar('clave-de-ejemplo')}")
    print(f"  Contraseña incorrecta: {usuario.autenticar('otra-clave')}")
    print(f"  Permiso 'informes'  : {usuario.permiso('informes')}")
    print(f"  Permiso 'horas'     : {usuario.permiso('horas')}")


# ---------------------------------------------------------------
# Menú principal
# ---------------------------------------------------------------

# clave: (texto, función, roles que pueden usarla)
TODOS = ROLES
SOLO_ADMIN = ("Administrador",)

OPCIONES = {
    "1": ("Registrar empleado", registrar_empleado, SOLO_ADMIN),
    "2": ("Buscar empleado por RUT", buscar_empleado, TODOS),
    "3": ("Listar empleados", listar_empleados, TODOS),
    "4": ("Actualizar sueldo de un empleado", actualizar_sueldo, SOLO_ADMIN),
    "5": ("Dar de baja a un empleado", dar_de_baja, SOLO_ADMIN),
    "6": ("Registrar departamento", registrar_departamento, SOLO_ADMIN),
    "7": ("Listar departamentos", listar_departamentos, TODOS),
    "8": ("Ejecutar pruebas automáticas (incluye inyección SQL)", ejecutar_pruebas, SOLO_ADMIN),
    "9": ("Demostración de polimorfismo", demostrar_polimorfismo, TODOS),
    "10": ("Consultar clima para un proyecto", consultar_clima_proyecto, TODOS),
    "11": ("Calcular pago en moneda extranjera", calcular_pago_internacional, SOLO_ADMIN),
    "12": ("Crear usuario del sistema", crear_usuario_sistema, SOLO_ADMIN),
}


def opciones_permitidas(rol):
    return {clave: datos for clave, datos in OPCIONES.items() if rol in datos[2]}


def mostrar_menu(usuario, rol):
    print(f"\n=== EcoTech Solutions - Gestión de empleados ===  [{usuario} · {rol}]")
    for clave, (texto, _, _) in opciones_permitidas(rol).items():
        print(f"  {clave}. {texto}")
    print("  0. Cerrar sesión y salir")


def main():
    try:
        repo_empleados, repo_departamentos = crear_repositorios()
    except ErrorDeConexion as e:
        print("Error de configuración:", e)
        return

    # Solo un usuario autenticado llega al menú
    try:
        sesion = iniciar_sesion()
    except EcoTechError as e:
        print("Error:", e)
        return
    except (EOFError, KeyboardInterrupt):
        print("\nInicio de sesión cancelado.")
        return
    if sesion is None:
        return
    usuario, rol = sesion
    print(f"Bienvenido, {usuario}.")

    while True:
        permitidas = opciones_permitidas(rol)
        mostrar_menu(usuario, rol)
        try:
            opcion = input("Elige una opción: ").strip()
            if opcion == "0":
                print("Sesión cerrada. Hasta luego.")
                return
            if opcion not in OPCIONES:
                print("  Opción no válida. Elige un número del menú.")
                continue
            if opcion not in permitidas:
                print("  No tienes permiso para usar esta opción.")
                continue
            permitidas[opcion][1](repo_empleados, repo_departamentos)
        except (EcoTechError, ErrorDeConexion, ErrorServicioExterno) as e:
            # Errores esperados: de negocio (dato inválido, RUT duplicado),
            # de la base de datos o de una API externa. Se informan y el
            # menú continúa.
            print("  Error:", e)
        except (EOFError, KeyboardInterrupt):
            print("\nEntrada cancelada. Hasta luego.")
            return
        except Exception:
            # Red de seguridad para errores NO previstos (un bug, por ejemplo).
            # El usuario ve un mensaje simple, el detalle completo va a
            # errores.log y el menú sigue funcionando.
            log.exception("Error inesperado en la opción %s", opcion)
            print("  Ocurrió un error inesperado. El detalle quedó registrado en errores.log.")


if __name__ == "__main__":
    main()
