"""
models/paciente_model.py – Semana 15
Modelo de datos para la entidad Paciente.
Proyecto: ClínicaSalud
"""


class PacienteModel:
    """
    Representa un paciente en la capa de modelos.
    Define la estructura de datos de la entidad.
    """

    ESPECIALIDADES = (
        "Cardiología", "Neurología", "Pediatría",
        "Traumatología", "Dermatología", "Oftalmología", "General"
    )

    GENEROS = ("Masculino", "Femenino", "Otro")

    def __init__(self, id_paciente=None, nombre="", apellido="",
                 edad=0, genero="", telefono="", email="",
                 especialidad="", observaciones=""):
        self.id_paciente   = id_paciente
        self.nombre        = nombre
        self.apellido      = apellido
        self.edad          = edad
        self.genero        = genero
        self.telefono      = telefono
        self.email         = email
        self.especialidad  = especialidad
        self.observaciones = observaciones

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"

    @classmethod
    def desde_dict(cls, datos: dict):
        """Crea una instancia desde un diccionario (fila de BD)."""
        return cls(
            id_paciente   = datos.get("id_paciente"),
            nombre        = datos.get("nombre", ""),
            apellido      = datos.get("apellido", ""),
            edad          = datos.get("edad", 0),
            genero        = datos.get("genero", ""),
            telefono      = datos.get("telefono", ""),
            email         = datos.get("email", ""),
            especialidad  = datos.get("especialidad", ""),
            observaciones = datos.get("observaciones", "") or "",
        )

    def a_dict(self) -> dict:
        """Convierte la instancia a diccionario."""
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

    def __repr__(self):
        return f"<PacienteModel id={self.id_paciente} nombre='{self.nombre_completo}'>"
