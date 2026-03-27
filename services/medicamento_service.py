"""
services/medicamento_service.py – Semana 15
Capa de servicios para la entidad Medicamento en MySQL.
Proyecto: ClínicaSalud
"""

from Conexion.conexion import get_connection_mysql
from models.medicamento_model import MedicamentoModel


class MedicamentoService:
    """Servicio CRUD completo para medicamentos en MySQL."""

    @staticmethod
    def crear(datos: dict) -> int:
        conn   = get_connection_mysql()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO medicamentos_my (nombre, precio, cantidad, categoria, descripcion)
            VALUES (%(nombre)s, %(precio)s, %(cantidad)s, %(categoria)s, %(descripcion)s)
        """, datos)
        nuevo_id = cursor.lastrowid
        conn.commit()
        cursor.close(); conn.close()
        return nuevo_id

    @staticmethod
    def obtener_todos() -> list:
        conn   = get_connection_mysql()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM medicamentos_my ORDER BY nombre")
        filas = cursor.fetchall()
        cursor.close(); conn.close()
        return [MedicamentoModel.desde_dict(f) for f in filas]

    @staticmethod
    def obtener_por_id(id_med: int):
        conn   = get_connection_mysql()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM medicamentos_my WHERE id = %s", (id_med,))
        fila = cursor.fetchone()
        cursor.close(); conn.close()
        return MedicamentoModel.desde_dict(fila) if fila else None

    @staticmethod
    def actualizar(id_med: int, datos: dict) -> bool:
        conn   = get_connection_mysql()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE medicamentos_my SET
                nombre      = %(nombre)s,
                precio      = %(precio)s,
                cantidad    = %(cantidad)s,
                categoria   = %(categoria)s,
                descripcion = %(descripcion)s
            WHERE id = %(id)s
        """, {**datos, "id": id_med})
        afectadas = cursor.rowcount
        conn.commit()
        cursor.close(); conn.close()
        return afectadas > 0

    @staticmethod
    def eliminar(id_med: int) -> bool:
        conn   = get_connection_mysql()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM medicamentos_my WHERE id = %s", (id_med,))
        afectadas = cursor.rowcount
        conn.commit()
        cursor.close(); conn.close()
        return afectadas > 0

    @staticmethod
    def stock_bajo() -> list:
        """Retorna medicamentos con cantidad < 20."""
        conn   = get_connection_mysql()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM medicamentos_my WHERE cantidad < 20 ORDER BY cantidad ASC"
        )
        filas = cursor.fetchall()
        cursor.close(); conn.close()
        return [MedicamentoModel.desde_dict(f) for f in filas]
