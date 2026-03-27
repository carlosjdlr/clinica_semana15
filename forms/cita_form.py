"""
forms/cita_form.py – Semana 15
Validación del formulario de citas médicas.
Proyecto: ClínicaSalud
"""

from models.cita_model import CitaModel


class CitaForm:

    def __init__(self, form_data):
        self.id_paciente   = form_data.get("id_paciente", "")
        self.especialidad  = form_data.get("especialidad", "")
        self.fecha         = form_data.get("fecha", "").strip()
        self.hora          = form_data.get("hora", "").strip()
        self.estado        = form_data.get("estado", "Pendiente")
        self.observaciones = form_data.get("observaciones", "").strip()
        self.errores       = []

    def es_valido(self) -> bool:
        self.errores = []

        try:
            self.id_paciente = int(self.id_paciente)
            if self.id_paciente <= 0:
                raise ValueError
        except (ValueError, TypeError):
            self.errores.append("Selecciona un paciente válido.")

        if not self.especialidad or self.especialidad not in CitaModel.ESPECIALIDADES:
            self.errores.append("Selecciona una especialidad válida.")
        if not self.fecha:
            self.errores.append("La fecha es obligatoria.")
        if not self.hora:
            self.errores.append("La hora es obligatoria.")
        if self.estado not in CitaModel.ESTADOS:
            self.errores.append("Estado inválido.")

        return len(self.errores) == 0

    def a_dict(self) -> dict:
        return {
            "id_paciente":   self.id_paciente,
            "especialidad":  self.especialidad,
            "fecha":         self.fecha,
            "hora":          self.hora,
            "estado":        self.estado,
            "observaciones": self.observaciones,
        }
