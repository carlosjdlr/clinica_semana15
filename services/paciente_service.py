"""
services/paciente_service.py – Semana 15
Capa de servicios para la entidad Paciente.
Centraliza toda la lógica de negocio y acceso a MySQL.
Proyecto: ClínicaSalud
"""

from Conexion.conexion import get_connection_mysql
from models.paciente_model import PacienteModel


class PacienteService:
    """Servicio CRUD completo para pacientes en MySQL."""

    # ── CREAR ─────────────────────────────────────────────────────────────────

    @staticmethod
    def crear(datos: dict) -> int:
        """Inserta un nuevo paciente. Retorna el id generado."""
        conn   = get_connection_mysql()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO pacientes_my
                (nombre, apellido, edad, genero, telefono, email, especialidad, observaciones)
            VALUES (%(nombre)s, %(apellido)s, %(edad)s, %(genero)s,
                    %(telefono)s, %(email)s, %(especialidad)s, %(observaciones)s)
        """, datos)
        nuevo_id = cursor.lastrowid
        conn.commit()
        cursor.close(); conn.close()
        return nuevo_id

    # ── LEER ──────────────────────────────────────────────────────────────────

    @staticmethod
    def obtener_todos() -> list:
        """Retorna lista de PacienteModel ordenada por apellido."""
        conn   = get_connection_mysql()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM pacientes_my ORDER BY apellido, nombre")
        filas = cursor.fetchall()
        cursor.close(); conn.close()
        return [PacienteModel.desde_dict(f) for f in filas]

    @staticmethod
    def obtener_por_id(id_paciente: int):
        """Retorna PacienteModel o None."""
        conn   = get_connection_mysql()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM pacientes_my WHERE id_paciente = %s", (id_paciente,))
        fila = cursor.fetchone()
        cursor.close(); conn.close()
        return PacienteModel.desde_dict(fila) if fila else None

    @staticmethod
    def buscar(termino: str) -> list:
        """Búsqueda parcial por nombre o apellido."""
        conn   = get_connection_mysql()
        cursor = conn.cursor(dictionary=True)
        like   = f"%{termino}%"
        cursor.execute(
            "SELECT * FROM pacientes_my WHERE nombre LIKE %s OR apellido LIKE %s ORDER BY apellido",
            (like, like)
        )
        filas = cursor.fetchall()
        cursor.close(); conn.close()
        return [PacienteModel.desde_dict(f) for f in filas]

    # ── ACTUALIZAR ────────────────────────────────────────────────────────────

    @staticmethod
    def actualizar(id_paciente: int, datos: dict) -> bool:
        conn   = get_connection_mysql()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE pacientes_my SET
                nombre        = %(nombre)s,
                apellido      = %(apellido)s,
                edad          = %(edad)s,
                genero        = %(genero)s,
                telefono      = %(telefono)s,
                email         = %(email)s,
                especialidad  = %(especialidad)s,
                observaciones = %(observaciones)s
            WHERE id_paciente = %(id_paciente)s
        """, {**datos, "id_paciente": id_paciente})
        afectadas = cursor.rowcount
        conn.commit()
        cursor.close(); conn.close()
        return afectadas > 0

    # ── ELIMINAR ──────────────────────────────────────────────────────────────

    @staticmethod
    def eliminar(id_paciente: int) -> bool:
        conn   = get_connection_mysql()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM pacientes_my WHERE id_paciente = %s", (id_paciente,))
        afectadas = cursor.rowcount
        conn.commit()
        cursor.close(); conn.close()
        return afectadas > 0

    # ── ESTADÍSTICAS ──────────────────────────────────────────────────────────

    @staticmethod
    def estadisticas() -> dict:
        conn   = get_connection_mysql()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) AS total FROM pacientes_my")
        total = cursor.fetchone()["total"]
        cursor.execute("SELECT AVG(edad) AS prom FROM pacientes_my")
        prom  = cursor.fetchone()["prom"] or 0
        cursor.execute(
            "SELECT especialidad, COUNT(*) AS total FROM pacientes_my "
            "GROUP BY especialidad ORDER BY total DESC"
        )
        por_esp = cursor.fetchall()
        cursor.close(); conn.close()
        return {
            "total":          total,
            "promedio_edad":  round(float(prom), 1),
            "por_especialidad": por_esp,
        }
