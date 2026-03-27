"""
auth/auth_db.py – Semana 14
Operaciones de base de datos MySQL para autenticación.
Proyecto: ClínicaSalud

Funciones:
  - crear_tabla_usuarios()   : crea la tabla si no existe
  - registrar_usuario()      : inserta nuevo usuario con password hasheada
  - obtener_usuario_email()  : busca usuario por email (para login)
  - obtener_usuario_id()     : busca usuario por ID (para Flask-Login loader)
  - email_existe()           : verifica si un email ya está registrado
"""

from werkzeug.security import generate_password_hash, check_password_hash
from Conexion.conexion import get_connection_mysql
from auth.usuario_model import Usuario


# ─────────────────────────────────────────────────────────────────────────────
# CREAR TABLA
# ─────────────────────────────────────────────────────────────────────────────

def crear_tabla_usuarios():
    """
    Crea la tabla 'usuarios' en MySQL si no existe.
    Campos: id_usuario, nombre, email, password, rol, creado_en
    """
    conn   = get_connection_mysql()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id_usuario INT          AUTO_INCREMENT PRIMARY KEY,
            nombre     VARCHAR(100) NOT NULL,
            email      VARCHAR(150) NOT NULL UNIQUE,
            password   VARCHAR(255) NOT NULL,
            rol        VARCHAR(30)  NOT NULL DEFAULT 'usuario',
            creado_en  TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)
    conn.commit()
    cursor.close()
    conn.close()


# ─────────────────────────────────────────────────────────────────────────────
# REGISTRO
# ─────────────────────────────────────────────────────────────────────────────

def registrar_usuario(nombre: str, email: str, password: str,
                      rol: str = "usuario") -> int:
    """
    Inserta un nuevo usuario.
    La contraseña se almacena hasheada con werkzeug (pbkdf2:sha256).

    Returns:
        int : id_usuario generado.
    Raises:
        ValueError : si el email ya existe.
    """
    if email_existe(email):
        raise ValueError(f"El email '{email}' ya está registrado.")

    hash_pw  = generate_password_hash(password)
    conn     = get_connection_mysql()
    cursor   = conn.cursor()
    cursor.execute(
        "INSERT INTO usuarios (nombre, email, password, rol) VALUES (%s, %s, %s, %s)",
        (nombre, email, hash_pw, rol)
    )
    nuevo_id = cursor.lastrowid
    conn.commit()
    cursor.close()
    conn.close()
    return nuevo_id


# ─────────────────────────────────────────────────────────────────────────────
# VERIFICAR LOGIN
# ─────────────────────────────────────────────────────────────────────────────

def verificar_login(email: str, password: str) -> "Usuario | None":
    """
    Verifica credenciales.

    Returns:
        Usuario  : si email y contraseña son correctos.
        None     : si las credenciales son incorrectas.
    """
    fila = obtener_usuario_email(email)
    if fila and check_password_hash(fila["password"], password):
        return Usuario(
            id_usuario = fila["id_usuario"],
            nombre     = fila["nombre"],
            email      = fila["email"],
            password   = fila["password"],
            rol        = fila["rol"],
        )
    return None


# ─────────────────────────────────────────────────────────────────────────────
# CONSULTAS
# ─────────────────────────────────────────────────────────────────────────────

def obtener_usuario_email(email: str) -> dict | None:
    """Retorna dict con datos del usuario o None."""
    conn   = get_connection_mysql()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE email = %s", (email,))
    fila = cursor.fetchone()
    cursor.close()
    conn.close()
    return fila


def obtener_usuario_id(id_usuario: int) -> "Usuario | None":
    """
    Carga un usuario por ID.
    Usado por Flask-Login (user_loader).
    """
    conn   = get_connection_mysql()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM usuarios WHERE id_usuario = %s", (id_usuario,)
    )
    fila = cursor.fetchone()
    cursor.close()
    conn.close()
    if fila:
        return Usuario(
            id_usuario = fila["id_usuario"],
            nombre     = fila["nombre"],
            email      = fila["email"],
            password   = fila["password"],
            rol        = fila["rol"],
        )
    return None


def email_existe(email: str) -> bool:
    """Verifica si el email ya está registrado."""
    conn   = get_connection_mysql()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM usuarios WHERE email = %s", (email,)
    )
    count = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    return count > 0


def obtener_todos_usuarios() -> list:
    """Lista todos los usuarios (para panel admin)."""
    conn   = get_connection_mysql()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id_usuario, nombre, email, rol, creado_en "
        "FROM usuarios ORDER BY creado_en DESC"
    )
    filas = cursor.fetchall()
    cursor.close()
    conn.close()
    return filas
