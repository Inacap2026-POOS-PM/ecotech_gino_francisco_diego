from datetime import date
from dominio.empleado import Usuario
from dominio.excepciones import DatoInvalidoError
from infraestructura.conexion import obtener_conexion

SQL_POR_USUARIO = """SELECT p.rut, p.nombre, e.fecha_ingreso, e.sueldo_base,
                            u.usuario, u.contrasena, u.rol
                     FROM usuario u
                     JOIN empleado e ON e.rut = u.rut_empleado
                     JOIN persona p ON p.rut = e.rut
                     WHERE u.usuario = ? AND e.activo = 1"""


class UsuarioRepositorio:

    def guardar_credenciales(self, usuario):
        """Guarda usuario/hash/rol. El empleado (persona + empleado) debe existir ya."""
        with obtener_conexion() as conn:
            existe = conn.execute(
                "SELECT 1 FROM usuario WHERE usuario = ?", (usuario.usuario,)
            ).fetchone()
            if existe:
                raise DatoInvalidoError("Ese nombre de usuario ya está en uso")
            conn.execute(
                """INSERT INTO usuario (rut_empleado, usuario, contrasena, rol)
                   VALUES (?, ?, ?, ?)""",
                (usuario.rut, usuario.usuario, usuario.hash_contrasena, usuario.rol),
            )

    def obtener_por_usuario(self, nombre_usuario):
        with obtener_conexion() as conn:
            fila = conn.execute(SQL_POR_USUARIO, (nombre_usuario,)).fetchone()
        if not fila:
            return None
        return Usuario(
            rut=fila[0], nombre=fila[1],
            fecha_ingreso=date.fromisoformat(fila[2]), sueldo_base=fila[3],
            usuario=fila[4], hash_almacenado=fila[5], rol=fila[6],
        )
    
    def hay_usuarios(self):
        with obtener_conexion() as conn:
            return conn.execute("SELECT 1 FROM usuario LIMIT 1").fetchone() is not None