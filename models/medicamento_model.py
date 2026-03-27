"""
models/medicamento_model.py – Semana 15
Modelo de datos para la entidad Medicamento.
Proyecto: ClínicaSalud
"""


class MedicamentoModel:
    """Representa un medicamento en la capa de modelos."""

    CATEGORIAS = (
        "Analgésico", "Antibiótico", "Antiinflamatorio",
        "Vitaminas", "Antihipertensivo", "Antihistamínico", "Otro"
    )

    def __init__(self, id=None, nombre="", precio=0.0,
                 cantidad=0, categoria="", descripcion=""):
        self.id          = id
        self.nombre      = nombre
        self.precio      = precio
        self.cantidad    = cantidad
        self.categoria   = categoria
        self.descripcion = descripcion

    @property
    def stock_bajo(self):
        return self.cantidad < 20

    @classmethod
    def desde_dict(cls, datos: dict):
        return cls(
            id          = datos.get("id"),
            nombre      = datos.get("nombre", ""),
            precio      = float(datos.get("precio", 0)),
            cantidad    = int(datos.get("cantidad", 0)),
            categoria   = datos.get("categoria", ""),
            descripcion = datos.get("descripcion", "") or "",
        )

    def a_dict(self) -> dict:
        return {
            "nombre":      self.nombre,
            "precio":      self.precio,
            "cantidad":    self.cantidad,
            "categoria":   self.categoria,
            "descripcion": self.descripcion,
        }

    def __repr__(self):
        return f"<MedicamentoModel id={self.id} nombre='{self.nombre}'>"
