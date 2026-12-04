from datetime import date
from getpass import getpass
import re
from infraestructura.repositorios import crear_repositorios
from infraestructura.repositorio_usuario import UsuarioRepositorio
from infraestructura.conexion import ErrorDeConexion
from dominio.departamento import Departamento
from dominio.empleado import Empleado, Usuario
from dominio.excepciones import (
    EcoTechError,
    EmpleadoNoEncontradoError,
)
from dominio.persona import Persona
from dominio.registro_tiempo import RegistroTiempo
from dominio.seguridad import hash_contrasena, validar_contrasena

from servicios.clima import clima_api
from servicios.indicadores import moneda_api


repo_usuarios = UsuarioRepositorio()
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

def pedir_rol():
    roles = {"1": "Administrador", "2": "Empleado"}
    while True:
        print("  Roles disponibles:")
        for clave, nombre in roles.items():
            print(f"    {clave}. {nombre}")
        opcion = input("Elige el rol: ").strip()
        if opcion in roles:
            return roles[opcion]
        print("  Opción no válida.")

def pedir_fecha(mensaje):
    while True:
        texto = input(mensaje).strip()
        try:
            return date.fromisoformat(texto)
        except ValueError:
            print("  Fecha inválida. Usa el formato AAAA-MM-DD, por ejemplo 2024-03-01.")

def pedir_rut(mensaje):
    while True:
        valor = input(mensaje).strip()
        if re.fullmatch(r"\d{7,8}-[\dkK]", valor):
            return valor
        print("  El RUT debe tener el formato 12345678-9")
# ---------------------------------------------------------------
# Opciones del menú
# ---------------------------------------------------------------
def registrar_usuario(repo_empleados, repo_departamentos=None, rol_fijo=None):
    rut = pedir_rut("RUT (ej. 12345678-9): ")
    nombre = pedir_texto("Nombre completo: ")
    fecha = pedir_fecha("Fecha de ingreso (AAAA-MM-DD): ")
    sueldo = pedir_entero("Sueldo base (entero, sin puntos): ")
    nombre_usuario = pedir_texto("Nombre de usuario: ")
    rol = rol_fijo or pedir_rol()
    psw = getpass("Contraseña (mínimo 8 caracteres): ")
    psw2 = getpass("Repite tu contraseña: ")

    if psw != psw2:
        print("  Las contraseñas no coinciden.")
        return
    validar_contrasena(psw)  # valida el texto plano antes de hashear
    nuevo = Usuario(rut, nombre, fecha, sueldo,
                    nombre_usuario, hash_contrasena(psw), rol)
    repo_empleados.guardar(nuevo)             # persona + empleado
    repo_usuarios.guardar_credenciales(nuevo)  # usuario
    print(f"  Usuario registrado: {nuevo}")


def login():
    for restantes in range(2, -1, -1):
        nombre_usuario = pedir_texto("Usuario: ")
        psw = getpass("Contraseña: ")
        usuario = repo_usuarios.obtener_por_usuario(nombre_usuario)
        if usuario and usuario.autenticar(psw):
            print(f"\nBienvenido, {usuario.nombre} ({usuario.rol})")
            return usuario
        print(f"  Credenciales incorrectas. Intentos restantes: {restantes}")
    print("  Acceso bloqueado.")
    return None


def pantalla_inicio(repo_empleados):
    """Pide usuario y contraseña al arrancar; permite crear una cuenta si no se tiene."""
    primer_uso = not repo_usuarios.hay_usuarios()
    if primer_uso:
        print("No hay usuarios registrados. Crea el primer administrador.")
        registrar_usuario(repo_empleados, rol_fijo="Administrador")

    while True:
        print("\n---- Bienvenido al sistema ----")
        print("  1. Ingresar")
        print("  2. Crear cuenta")
        print("  0. Salir")
        opcion = input("Elige una opción: ").strip()

        if opcion == "1":
            usuario = login()
            if usuario:
                return usuario
            return None  # agotó los intentos
        elif opcion == "2":
            try:
                # Quien se registra solo puede ser "Empleado"
                registrar_usuario(repo_empleados, rol_fijo="Empleado")
            except EcoTechError as e:
                print("  Error:", e)
        elif opcion == "0":
            return None
        else:
            print("Opción no válida.")

def registrar_empleado(repo_empleados, repo_departamentos):
    rut = pedir_rut("RUT (ej. 12345678-9): ")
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
                      900_000, "uejemplo", hash_contrasena("clave-de-ejemplo"),
                      "Administrador")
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


OPCIONES = {
    "1": ("Registrar empleado", registrar_empleado, "empleados"),
    "2": ("Buscar empleado por RUT", buscar_empleado, "empleados"),
    "3": ("Listar empleados", listar_empleados, "empleados"),
    "4": ("Actualizar sueldo de un empleado", actualizar_sueldo, "empleados"),
    "5": ("Dar de baja a un empleado", dar_de_baja, "empleados"),
    "6": ("Registrar departamento", registrar_departamento, "departamentos"),
    "7": ("Listar departamentos", listar_departamentos, "departamentos"),
    "8": ("Ejecutar pruebas automáticas (incluye inyección SQL)", ejecutar_pruebas, "informes"),
    "9": ("Demostración de polimorfismo", demostrar_polimorfismo, "informes"),
    "10": ("Servicio de clima", lambda re, rd: clima_api(), None),
    "11": ("Servicio de monedas", lambda re, rd: moneda_api(), None),
    "12": ("Registrar usuario", registrar_usuario, "empleados"),
}



def mostrar_menu(usuario):
    print(f"\n=== EcoTech Solutions - Gestión de empleados ({usuario.usuario}) ===")
    for clave, (texto, _, modulo) in OPCIONES.items():
        if modulo is None or usuario.permiso(modulo):
            print(f"  {clave}. {texto}")
    print("  0. Salir")


def main():
    try:
        repo_empleados, repo_departamentos = crear_repositorios()
        usuario = pantalla_inicio(repo_empleados)
    except (EcoTechError, ErrorDeConexion) as e:
        print("Error:", e)
        return
    except (EOFError, KeyboardInterrupt):
        print("\nEntrada cancelada. Hasta luego.")
        return

    if usuario is None:
        print("Hasta luego.")
        return

    while True:
        mostrar_menu(usuario)
        try:
            opcion = input("Elige una opción: ").strip()
            if opcion == "0":
                print("Hasta luego.")
                return
            if opcion not in OPCIONES:
                print("  Opción no válida. Elige un número del menú.")
                continue
            _, funcion, modulo = OPCIONES[opcion]
            if modulo and not usuario.permiso(modulo):
                print("  No tienes permiso para esta opción.")
                continue
            funcion(repo_empleados, repo_departamentos)

        except (EcoTechError, ErrorDeConexion) as e:
            print("  Error:", e)
        except (EOFError, KeyboardInterrupt):
            print("\nEntrada cancelada. Hasta luego.")
            return


if __name__ == "__main__":
    main()
