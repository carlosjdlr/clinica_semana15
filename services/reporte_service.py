"""
services/reporte_service.py – Semana 15
Generación de reportes en PDF usando fpdf2.
Proyecto: ClínicaSalud

Instalar: pip install fpdf2
"""

from fpdf import FPDF
from datetime import datetime
from io import BytesIO


class ReportePDF(FPDF):
    """Clase base con encabezado y pie de página personalizados."""

    TITULO_SISTEMA = "ClínicaSalud"
    COLOR_PRIMARIO = (13, 110, 253)    # azul Bootstrap
    COLOR_OSCURO   = (33, 37, 41)      # casi negro
    COLOR_CLARO    = (248, 249, 250)   # gris muy claro

    def header(self):
        # Banda de color superior
        self.set_fill_color(*self.COLOR_PRIMARIO)
        self.rect(0, 0, 210, 18, "F")
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 14)
        self.set_xy(10, 4)
        self.cell(0, 10, self.TITULO_SISTEMA, align="L")
        self.set_font("Helvetica", "", 9)
        self.set_xy(0, 4)
        self.cell(200, 10, f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}", align="R")
        self.ln(16)
        self.set_text_color(*self.COLOR_OSCURO)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Página {self.page_no()} — Sistema ClínicaSalud", align="C")

    def titulo_reporte(self, texto: str):
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(*self.COLOR_PRIMARIO)
        self.cell(0, 10, texto, ln=True, align="C")
        self.set_draw_color(*self.COLOR_PRIMARIO)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)
        self.set_text_color(*self.COLOR_OSCURO)

    def subtitulo(self, texto: str):
        self.set_font("Helvetica", "B", 11)
        self.set_fill_color(*self.COLOR_CLARO)
        self.set_text_color(*self.COLOR_OSCURO)
        self.cell(0, 8, f"  {texto}", ln=True, fill=True)
        self.ln(2)

    def tabla_encabezado(self, columnas: list, anchos: list):
        self.set_fill_color(*self.COLOR_PRIMARIO)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 9)
        for col, ancho in zip(columnas, anchos):
            self.cell(ancho, 8, col, border=1, fill=True, align="C")
        self.ln()
        self.set_text_color(*self.COLOR_OSCURO)

    def tabla_fila(self, datos: list, anchos: list, fill: bool = False):
        self.set_font("Helvetica", "", 9)
        if fill:
            self.set_fill_color(*self.COLOR_CLARO)
        for dato, ancho in zip(datos, anchos):
            self.cell(ancho, 7, str(dato)[:35], border=1, fill=fill)
        self.ln()


# ─────────────────────────────────────────────────────────────────────────────
# FUNCIONES DE REPORTE
# ─────────────────────────────────────────────────────────────────────────────

def generar_reporte_pacientes(pacientes: list) -> bytes:
    """
    Genera reporte PDF con listado de pacientes.
    Retorna bytes del PDF listo para enviar como respuesta Flask.
    """
    pdf = ReportePDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()
    pdf.titulo_reporte("Reporte de Pacientes")

    # Resumen
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 7, f"Total de pacientes: {len(pacientes)}", ln=True)
    pdf.ln(3)

    # Tabla
    cols   = ["#", "Nombre",     "Apellido",   "Edad", "Género",    "Especialidad",  "Teléfono",   "Email"]
    anchos = [10,   40,           40,            15,     25,          35,              30,           52]

    pdf.tabla_encabezado(cols, anchos)
    for i, p in enumerate(pacientes):
        pdf.tabla_fila([
            i + 1,
            p.nombre,
            p.apellido,
            p.edad,
            p.genero,
            p.especialidad,
            p.telefono,
            p.email,
        ], anchos, fill=(i % 2 == 0))

    # Distribución por especialidad
    pdf.ln(8)
    pdf.subtitulo("Distribución por especialidad")
    from services.paciente_service import PacienteService
    stats = PacienteService.estadisticas()
    pdf.set_font("Helvetica", "", 9)
    for row in stats["por_especialidad"]:
        pdf.cell(80, 6, f"  {row['especialidad']}", border=0)
        pdf.cell(20, 6, str(row['total']), border=0, ln=True)

    return bytes(pdf.output())


def generar_reporte_medicamentos(medicamentos: list) -> bytes:
    """Genera reporte PDF con inventario de medicamentos."""
    pdf = ReportePDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()
    pdf.titulo_reporte("Reporte de Inventario de Medicamentos")

    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 7, f"Total de medicamentos: {len(medicamentos)}", ln=True)
    pdf.cell(0, 7, f"Generado el: {datetime.now().strftime('%d/%m/%Y a las %H:%M')}", ln=True)
    pdf.ln(4)

    cols   = ["#", "Nombre",           "Categoría",       "Precio $", "Stock", "Estado"]
    anchos = [10,   70,                 40,                 25,         20,      25]

    pdf.tabla_encabezado(cols, anchos)
    for i, m in enumerate(medicamentos):
        estado = "BAJO" if m.cantidad < 20 else "OK"
        pdf.tabla_fila([
            i + 1,
            m.nombre,
            m.categoria,
            f"${m.precio:.2f}",
            m.cantidad,
            estado,
        ], anchos, fill=(i % 2 == 0))

    # Alerta de stock bajo
    stock_bajo = [m for m in medicamentos if m.cantidad < 20]
    if stock_bajo:
        pdf.ln(8)
        pdf.subtitulo(f"Alerta: {len(stock_bajo)} medicamentos con stock bajo (<20 unidades)")
        pdf.set_font("Helvetica", "", 9)
        for m in stock_bajo:
            pdf.set_text_color(200, 30, 30)
            pdf.cell(0, 6, f"  • {m.nombre} — stock actual: {m.cantidad}", ln=True)
        pdf.set_text_color(33, 37, 41)

    return bytes(pdf.output())


def generar_reporte_citas(citas: list) -> bytes:
    """Genera reporte PDF con listado de citas médicas."""
    pdf = ReportePDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()
    pdf.titulo_reporte("Reporte de Citas Médicas")

    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 7, f"Total de citas: {len(citas)}", ln=True)
    pdf.ln(3)

    cols   = ["#", "Paciente",           "Especialidad",  "Fecha",      "Hora",  "Estado"]
    anchos = [10,   70,                   45,               30,           25,      27]

    pdf.tabla_encabezado(cols, anchos)
    for i, c in enumerate(citas):
        fecha_str = c.fecha.strftime("%d/%m/%Y") if hasattr(c.fecha, "strftime") else str(c.fecha)
        hora_str  = str(c.hora)[:5] if c.hora else ""
        pdf.tabla_fila([
            i + 1,
            c.paciente_completo,
            c.especialidad,
            fecha_str,
            hora_str,
            c.estado,
        ], anchos, fill=(i % 2 == 0))

    return bytes(pdf.output())
