"""
forms/medicamento_form.py – Semana 15
Validación del formulario de medicamentos.
Proyecto: ClínicaSalud
"""

from models.medicamento_model import MedicamentoModel


class MedicamentoForm:

    def __init__(self, form_data):
        self.nombre      = form_data.get("nombre", "").strip().title()
        self.precio      = form_data.get("precio", "0")
        self.cantidad    = form_data.get("cantidad", "0")
        self.categoria   = form_data.get("categoria", "")
        self.descripcion = form_data.get("descripcion", "").strip()
        self.errores     = []

    def es_valido(self) -> bool:
        self.errores = []

        if not self.nombre:
            self.errores.append("El nombre es obligatorio.")

        try:
            self.precio = float(self.precio)
            if self.precio < 0:
                self.errores.append("El precio no puede ser negativo.")
        except (ValueError, TypeError):
            self.errores.append("El precio debe ser un número.")

        try:
            self.cantidad = int(self.cantidad)
            if self.cantidad < 0:
                self.errores.append("La cantidad no puede ser negativa.")
        except (ValueError, TypeError):
            self.errores.append("La cantidad debe ser un número entero.")

        if not self.categoria or self.categoria not in MedicamentoModel.CATEGORIAS:
            self.errores.append("Selecciona una categoría válida.")

        return len(self.errores) == 0

    def a_dict(self) -> dict:
        return {
            "nombre":      self.nombre,
            "precio":      self.precio,
            "cantidad":    self.cantidad,
            "categoria":   self.categoria,
            "descripcion": self.descripcion,
        }
