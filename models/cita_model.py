"""
models/cita_model.py – Semana 15
Modelo de datos para la entidad Cita médica.
Relaciona pacientes con especialidades y fechas.
Proyecto: ClínicaSalud

Tabla MySQL: citas
  id_cita       INT PK AUTO_INCREMENT
  id_paciente   INT FK → pacientes_my
  especialidad  VARCHAR(50)
  fecha         DATE
  hora          TIME
  estado        VARCHAR(20)   -- 'Pendiente', 'Confirmada', 'Completada', 'Cancelada'
  observaciones TEXT
  creado_en     TIMESTAMP
"""


class CitaModel:
    """Representa una cita médica en la capa de modelos."""

    ESTADOS = ("Pendiente", "Confirmada", "Completada", "Cancelada")

    ESPECIALIDADES = (
        "Cardiología", "Neurología", "Pediatría",
        "Traumatología", "Dermatología", "Oftalmología", "General"
    )

    def __init__(self, id_cita=None, id_paciente=None,
                 especialidad="", fecha=None, hora=None,
                 estado="Pendiente", observaciones="",
                 creado_en=None,
                 # campos de join con paciente
                 paciente_nombre="", paciente_apellido=""):
        self.id_cita          = id_cita
        self.id_paciente      = id_paciente
        self.especialidad     = especialidad
        self.fecha            = fecha
        self.hora             = hora
        self.estado           = estado
        self.observaciones    = observaciones
        self.creado_en        = creado_en
        self.paciente_nombre  = paciente_nombre
        self.paciente_apellido = paciente_apellido

    @property
    def paciente_completo(self):
        return f"{self.paciente_nombre} {self.paciente_apellido}".strip()

    @property
    def estado_color(self):
        colores = {
            "Pendiente":  "warning",
            "Confirmada": "info",
            "Completada": "success",
            "Cancelada":  "danger",
        }
        return colores.get(self.estado, "secondary")

    @classmethod
    def desde_dict(cls, datos: dict):
        return cls(
            id_cita           = datos.get("id_cita"),
            id_paciente       = datos.get("id_paciente"),
            especialidad      = datos.get("especialidad", ""),
            fecha             = datos.get("fecha"),
            hora              = datos.get("hora"),
            estado            = datos.get("estado", "Pendiente"),
            observaciones     = datos.get("observaciones", "") or "",
            creado_en         = datos.get("creado_en"),
            paciente_nombre   = datos.get("paciente_nombre", ""),
            paciente_apellido = datos.get("paciente_apellido", ""),
        )

    def a_dict(self) -> dict:
        return {
            "id_paciente":   self.id_paciente,
            "especialidad":  self.especialidad,
            "fecha":         str(self.fecha) if self.fecha else "",
            "hora":          str(self.hora)  if self.hora  else "",
            "estado":        self.estado,
            "observaciones": self.observaciones,
        }

    def __repr__(self):
        return (f"<CitaModel id={self.id_cita} paciente={self.id_paciente} "
                f"fecha={self.fecha} estado='{self.estado}'>")
