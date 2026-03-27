"""
services/cita_service.py – Semana 15
Capa de servicios para la entidad Cita médica.
Tabla: citas (relacionada con pacientes_my mediante id_paciente FK)
Proyecto: ClínicaSalud
"""

from Conexion.conexion import get_connection_mysql
from models.cita_model import CitaModel


class CitaService:
    """Servicio CRUD completo para citas médicas en MySQL."""

    # ── INICIALIZAR TABLA ────────────────────────────────────────────────────

    @staticmethod
    def crear_tabla():
        """Crea la tabla citas si no existe."""
        conn   = get_connection_mysql()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS citas (
                id_cita       INT AUTO_INCREMENT PRIMARY KEY,
                id_paciente   INT NOT NULL,
                especialidad  VARCHAR(50)  NOT NULL,
                fecha         DATE         NOT NULL,
                hora          TIME         NOT NULL,
                estado        VARCHAR(20)  NOT NULL DEFAULT 'Pendiente',
                observaciones TEXT,
                creado_en     TIMESTAMP    DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_paciente) REFERENCES pacientes_my(id_paciente)
                    ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
        conn.commit()
        cursor.close(); conn.close()

    # ── CREAR ────────────────────────────────────────────────────────────────

    @staticmethod
    def crear(datos: dict) -> int:
        conn   = get_connection_mysql()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO citas (id_paciente, especialidad, fecha, hora, estado, observaciones)
            VALUES (%(id_paciente)s, %(especialidad)s, %(fecha)s,
                    %(hora)s, %(estado)s, %(observaciones)s)
        """, datos)
        nuevo_id = cursor.lastrowid
        conn.commit()
        cursor.close(); conn.close()
        return nuevo_id

    # ── LEER ─────────────────────────────────────────────────────────────────

    @staticmethod
    def obtener_todos() -> list:
        """Retorna todas las citas con datos del paciente (JOIN)."""
        conn   = get_connection_mysql()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.*,
                   p.nombre  AS paciente_nombre,
                   p.apellido AS paciente_apellido
            FROM citas c
            JOIN pacientes_my p ON c.id_paciente = p.id_paciente
            ORDER BY c.fecha DESC, c.hora DESC
        """)
        filas = cursor.fetchall()
        cursor.close(); conn.close()
        return [CitaModel.desde_dict(f) for f in filas]

    @staticmethod
    def obtener_por_id(id_cita: int):
        conn   = get_connection_mysql()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.*,
                   p.nombre  AS paciente_nombre,
                   p.apellido AS paciente_apellido
            FROM citas c
            JOIN pacientes_my p ON c.id_paciente = p.id_paciente
            WHERE c.id_cita = %s
        """, (id_cita,))
        fila = cursor.fetchone()
        cursor.close(); conn.close()
        return CitaModel.desde_dict(fila) if fila else None

    @staticmethod
    def obtener_por_paciente(id_paciente: int) -> list:
        conn   = get_connection_mysql()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.*,
                   p.nombre  AS paciente_nombre,
                   p.apellido AS paciente_apellido
            FROM citas c
            JOIN pacientes_my p ON c.id_paciente = p.id_paciente
            WHERE c.id_paciente = %s
            ORDER BY c.fecha DESC
        """, (id_paciente,))
        filas = cursor.fetchall()
        cursor.close(); conn.close()
        return [CitaModel.desde_dict(f) for f in filas]

    # ── ACTUALIZAR ────────────────────────────────────────────────────────────

    @staticmethod
    def actualizar(id_cita: int, datos: dict) -> bool:
        conn   = get_connection_mysql()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE citas SET
                id_paciente   = %(id_paciente)s,
                especialidad  = %(especialidad)s,
                fecha         = %(fecha)s,
                hora          = %(hora)s,
                estado        = %(estado)s,
                observaciones = %(observaciones)s
            WHERE id_cita = %(id_cita)s
        """, {**datos, "id_cita": id_cita})
        afectadas = cursor.rowcount
        conn.commit()
        cursor.close(); conn.close()
        return afectadas > 0

    @staticmethod
    def cambiar_estado(id_cita: int, estado: str) -> bool:
        conn   = get_connection_mysql()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE citas SET estado = %s WHERE id_cita = %s",
            (estado, id_cita)
        )
        afectadas = cursor.rowcount
        conn.commit()
        cursor.close(); conn.close()
        return afectadas > 0

    # ── ELIMINAR ──────────────────────────────────────────────────────────────

    @staticmethod
    def eliminar(id_cita: int) -> bool:
        conn   = get_connection_mysql()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM citas WHERE id_cita = %s", (id_cita,))
        afectadas = cursor.rowcount
        conn.commit()
        cursor.close(); conn.close()
        return afectadas > 0

    # ── ESTADÍSTICAS ──────────────────────────────────────────────────────────

    @staticmethod
    def estadisticas() -> dict:
        conn   = get_connection_mysql()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) AS total FROM citas")
        total = cursor.fetchone()["total"]
        cursor.execute(
            "SELECT estado, COUNT(*) AS total FROM citas GROUP BY estado ORDER BY total DESC"
        )
        por_estado = cursor.fetchall()
        cursor.execute(
            "SELECT especialidad, COUNT(*) AS total FROM citas "
            "GROUP BY especialidad ORDER BY total DESC"
        )
        por_esp = cursor.fetchall()
        cursor.close(); conn.close()
        return {
            "total":          total,
            "por_estado":     por_estado,
            "por_especialidad": por_esp,
        }
