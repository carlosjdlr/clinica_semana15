"""
auth/usuario_model.py – Semana 14
Modelo de usuario compatible con Flask-Login.
Proyecto: ClínicaSalud
"""

from flask_login import UserMixin


class Usuario(UserMixin):
    """
    Clase de usuario para Flask-Login.
    Hereda de UserMixin, que provee los métodos requeridos:
      - is_authenticated, is_active, is_anonymous, get_id()
    """

    def __init__(self, id_usuario: int, nombre: str, email: str,
                 password: str, rol: str = "usuario"):
        self.id           = id_usuario   # Flask-Login requiere atributo 'id'
        self.id_usuario   = id_usuario
        self.nombre       = nombre
        self.email        = email
        self.password     = password
        self.rol          = rol

    def __repr__(self):
        return f"<Usuario id={self.id} email='{self.email}' rol='{self.rol}'>"
