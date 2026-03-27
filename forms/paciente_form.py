"""
forms/paciente_form.py – Semana 15
Validación y procesamiento del formulario de pacientes.
Proyecto: ClínicaSalud
"""

from models.paciente_model import PacienteModel


class PacienteForm:
    """
    Procesa y valida los datos del formulario HTML de pacientes.
    No usa Flask-WTF para mantener compatibilidad con el proyecto.
    """

    def __init__(self, form_data):
        self.nombre        = form_data.get("nombre", "").strip().title()
        self.apellido      = form_data.get("apellido", "").strip().title()
        self.edad          = form_data.get("edad", "0")
        self.genero        = form_data.get("genero", "")
        self.telefono      = form_data.get("telefono", "").strip()
        self.email         = form_data.get("email", "").strip().lower()
        self.especialidad  = form_data.get("especialidad", "")
        self.observaciones = form_data.get("observaciones", "").strip()
        self.errores       = []

    def es_valido(self) -> bool:
        """Valida los campos y acumula errores."""
        self.errores = []

        if not self.nombre:
            self.errores.append("El nombre es obligatorio.")
        if not self.apellido:
            self.errores.append("El apellido es obligatorio.")

        try:
            edad = int(self.edad)
            if not (0 <= edad <= 120):
                self.errores.append("La edad debe estar entre 0 y 120.")
            self.edad = edad
        except (ValueError, TypeError):
            self.errores.append("La edad debe ser un número entero.")

        if not self.genero or self.genero not in PacienteModel.GENEROS:
            self.errores.append("Selecciona un género válido.")
        if not self.telefono:
            self.errores.append("El teléfono es obligatorio.")
        if not self.email or "@" not in self.email:
            self.errores.append("Ingresa un email válido.")
        if not self.especialidad or self.especialidad not in PacienteModel.ESPECIALIDADES:
            self.errores.append("Selecciona una especialidad válida.")

        return len(self.errores) == 0

    def a_dict(self) -> dict:
        """Retorna los datos validados como diccionario para el servicio."""
        return {
            "nombre":        self.nombre,
            "apellido":      self.apellido,
            "edad":          self.edad,
            "genero":        self.genero,
            "telefono":      self.telefono,
            "email":         self.email,
            "especialidad":  self.especialidad,
            "observaciones": self.observaciones,
        }
