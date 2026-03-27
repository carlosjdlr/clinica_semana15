"""
app.py – ClínicaSalud · Semana 15
CRUD completo por capas (models / services / forms) + PDF
"""

import os
from flask import (Flask, render_template, request, redirect,
                   url_for, flash, send_file)
from flask_login import (LoginManager, login_user, logout_user,
                         login_required, current_user)
from io import BytesIO

# ── Semanas anteriores ────────────────────────────────────────────────────────
from models_old   import Paciente, GestorPacientes          # renombrado para no colisionar
from database import (init_db, obtener_todos, obtener_por_id,
                      buscar_por_nombre, insertar_paciente,
                      actualizar_paciente, eliminar_paciente,
                      estadisticas, get_connection)
from inventario.bd         import db, MedicamentoDB
from inventario.inventario import (guardar_txt, leer_txt,
                                   guardar_json, leer_json,
                                   guardar_csv, leer_csv)
from inventario.productos  import Medicamento

# ── Semana 13: MySQL ──────────────────────────────────────────────────────────
from Conexion.conexion import probar_conexion
from database_mysql import (init_mysql,
    usuario_obtener_todos, usuario_obtener_por_id,
    usuario_insertar, usuario_actualizar, usuario_eliminar,
    paciente_my_obtener_todos, paciente_my_obtener_por_id,
    paciente_my_buscar, paciente_my_insertar,
    paciente_my_actualizar, paciente_my_eliminar,
    medicamento_my_obtener_todos, medicamento_my_obtener_por_id,
    medicamento_my_insertar, medicamento_my_actualizar,
    medicamento_my_eliminar, estadisticas_mysql)

# ── Semana 14: Auth ───────────────────────────────────────────────────────────
from auth.auth_db       import (crear_tabla_usuarios, registrar_usuario,
                                verificar_login, obtener_usuario_id,
                                email_existe, obtener_todos_usuarios)
from auth.usuario_model import Usuario

# ── Semana 15: Capas (models / services / forms) + PDF ───────────────────────
from models.paciente_model    import PacienteModel
from models.medicamento_model import MedicamentoModel
from models.cita_model        import CitaModel

from services.paciente_service   import PacienteService
from services.medicamento_service import MedicamentoService
from services.cita_service       import CitaService
from services.reporte_service    import (generar_reporte_pacientes,
                                         generar_reporte_medicamentos,
                                         generar_reporte_citas)
from forms.paciente_form    import PacienteForm
from forms.medicamento_form import MedicamentoForm
from forms.cita_form        import CitaForm

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURACIÓN
# ─────────────────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "clinica_salud_2025_key_segura"
app.config["SQLALCHEMY_DATABASE_URI"]        = "sqlite:///inventario.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view             = "login"
login_manager.login_message          = "⚠️ Debes iniciar sesión para acceder."
login_manager.login_message_category = "warning"

@login_manager.user_loader
def cargar_usuario(id_usuario):
    try:
        return obtener_usuario_id(int(id_usuario))
    except Exception:
        return None

# SQLAlchemy
db.init_app(app)
with app.app_context():
    db.create_all()
    if MedicamentoDB.query.count() == 0:
        for item in [
            MedicamentoDB(nombre="Ibuprofeno 400mg",  precio=2.50, cantidad=150, categoria="Analgésico",       descripcion="Analgésico y antiinflamatorio"),
            MedicamentoDB(nombre="Amoxicilina 500mg", precio=5.80, cantidad=80,  categoria="Antibiótico",      descripcion="Tratamiento de infecciones bacterianas"),
            MedicamentoDB(nombre="Loratadina 10mg",   precio=3.20, cantidad=60,  categoria="Antihistamínico",  descripcion="Alergia y rinitis alérgica"),
            MedicamentoDB(nombre="Enalapril 10mg",    precio=4.00, cantidad=100, categoria="Antihipertensivo", descripcion="Control de presión arterial"),
            MedicamentoDB(nombre="Vitamina C 500mg",  precio=1.90, cantidad=200, categoria="Vitaminas",        descripcion="Suplemento vitamínico"),
        ]:
            db.session.add(item)
        db.session.commit()

# SQLite + MySQL + Citas
init_db()
try:
    init_mysql()
    crear_tabla_usuarios()
    CitaService.crear_tabla()
    print("✅ MySQL conectado correctamente.")
except Exception as e:
    print(f"⚠️  MySQL no disponible: {e}")

gestor         = GestorPacientes()
ESPECIALIDADES = Paciente.ESPECIALIDADES
GENEROS        = Paciente.GENEROS_VALIDOS
CATEGORIAS_MED = Medicamento.CATEGORIAS


# ─────────────────────────────────────────────────────────────────────────────
# AUTENTICACIÓN (Semana 14)
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        nombre   = request.form['nombre'].strip().title()
        email    = request.form['email'].strip().lower()
        password = request.form['password'].strip()
        confirmar = request.form['confirmar'].strip()
        if not nombre or not email or not password:
            flash("❌ Todos los campos son obligatorios.", "error")
        elif password != confirmar:
            flash("❌ Las contraseñas no coinciden.", "error")
        elif len(password) < 6:
            flash("❌ La contraseña debe tener al menos 6 caracteres.", "error")
        else:
            try:
                registrar_usuario(nombre, email, password)
                flash(f"✅ Usuario '{nombre}' registrado.", "success")
                return redirect(url_for('login'))
            except ValueError as ve:
                flash(f"❌ {ve}", "error")
            except Exception as e:
                flash(f"❌ Error: {e}", "error")
    return render_template('auth/registro.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email    = request.form['email'].strip().lower()
        password = request.form['password'].strip()
        usuario  = verificar_login(email, password)
        if usuario:
            login_user(usuario)
            flash(f"✅ Bienvenido, {usuario.nombre}.", "success")
            return redirect(request.args.get('next') or url_for('dashboard'))
        flash("❌ Email o contraseña incorrectos.", "error")
    return render_template('auth/login.html')


@app.route('/logout')
@login_required
def logout():
    nombre = current_user.nombre
    logout_user()
    flash(f"👋 Hasta pronto, {nombre}!", "info")
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    stats = estadisticas()
    try:
        stats_my = estadisticas_mysql()
    except Exception:
        stats_my = None
    try:
        stats_citas = CitaService.estadisticas()
    except Exception:
        stats_citas = None
    return render_template('auth/dashboard.html',
                           stats=stats, stats_my=stats_my, stats_citas=stats_citas)


@app.route('/admin/usuarios')
@login_required
def admin_usuarios():
    if current_user.rol != 'admin':
        flash("⛔ Acceso restringido.", "error")
        return redirect(url_for('dashboard'))
    return render_template('auth/admin_usuarios.html', usuarios=obtener_todos_usuarios())


# ─────────────────────────────────────────────────────────────────────────────
# RUTAS PÚBLICAS
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    especialidades = [
        {"nombre": "Cardiología",   "icono": "❤️",  "descripcion": "Diagnóstico y tratamiento del corazón."},
        {"nombre": "Neurología",    "icono": "🧠",  "descripcion": "Trastornos del sistema nervioso."},
        {"nombre": "Pediatría",     "icono": "👶",  "descripcion": "Atención médica para niños y adolescentes."},
        {"nombre": "Traumatología", "icono": "🦴",  "descripcion": "Lesiones y enfermedades del sistema óseo."},
        {"nombre": "Dermatología",  "icono": "🩺",  "descripcion": "Diagnóstico de enfermedades de la piel."},
        {"nombre": "Oftalmología",  "icono": "👁️",  "descripcion": "Salud visual y enfermedades del ojo."},
    ]
    return render_template('index.html', especialidades=especialidades, stats=estadisticas())


@app.route('/cita/<paciente>')
def cita(paciente):
    return render_template('cita.html', paciente=paciente.capitalize())


@app.route('/especialidad/<nombre>')
def especialidad(nombre):
    info = {
        "cardiologia":   {"titulo":"Cardiología","icono":"❤️","descripcion":"Afecciones del corazón.","horario":"Lun–Vie 8:00–18:00"},
        "neurologia":    {"titulo":"Neurología","icono":"🧠","descripcion":"Trastornos del sistema nervioso.","horario":"Lun–Jue 9:00–17:00"},
        "pediatria":     {"titulo":"Pediatría","icono":"👶","descripcion":"Atención de niños y adolescentes.","horario":"Lun–Sáb 8:00–14:00"},
        "traumatologia": {"titulo":"Traumatología","icono":"🦴","descripcion":"Lesiones músculo-esqueléticas.","horario":"Mar–Vie 8:00–16:00"},
        "dermatologia":  {"titulo":"Dermatología","icono":"🩺","descripcion":"Enfermedades de la piel.","horario":"Lun/Mié/Vie 10:00–18:00"},
        "oftalmologia":  {"titulo":"Oftalmología","icono":"👁️","descripcion":"Enfermedades del ojo.","horario":"Mar–Sáb 9:00–15:00"},
    }
    key   = nombre.lower().replace("á","a").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u")
    datos = info.get(key, {"titulo":nombre.capitalize(),"icono":"🏥","descripcion":"Especialidad disponible.","horario":"Consultar recepción"})
    return render_template('especialidad.html', datos=datos)


@app.route('/acerca')
def acerca():
    return render_template('acerca.html')


@app.route('/medicos')
def medicos():
    doctores = [
        {"nombre":"Dr. Carlos Mendoza","especialidad":"Cardiología","experiencia":"15 años","educacion":"Universidad Nacional · Maestría en Cardiología","icono":"❤️"},
        {"nombre":"Dra. Ana Torres","especialidad":"Neurología","experiencia":"12 años","educacion":"Universidad de los Andes · Neurología","icono":"🧠"},
        {"nombre":"Dr. Luis Ramírez","especialidad":"Pediatría","experiencia":"10 años","educacion":"Universidad Central · Pediatría Integral","icono":"👶"},
        {"nombre":"Dra. María González","especialidad":"Dermatología","experiencia":"8 años","educacion":"Universidad Javeriana · Dermatología","icono":"🩺"},
        {"nombre":"Dr. Jorge Castro","especialidad":"Traumatología","experiencia":"18 años","educacion":"Universidad del Rosario · Cirugía Ortopédica","icono":"🦴"},
        {"nombre":"Dra. Patricia Rojas","especialidad":"Oftalmología","experiencia":"14 años","educacion":"Universidad Nacional · Cirugía Láser Ocular","icono":"👁️"},
    ]
    return render_template('medicos.html', doctores=doctores)


@app.route('/horarios')
def horarios():
    horarios_data = {
        "clinica":{"lunes_viernes":"7:00 AM - 8:00 PM","sabados":"8:00 AM - 2:00 PM","domingos":"Cerrado","urgencias":"24/7"},
        "especialidades":[
            {"nombre":"Cardiología","horario":"Lunes a Viernes 8:00 – 18:00"},
            {"nombre":"Neurología","horario":"Lunes a Jueves 9:00 – 17:00"},
            {"nombre":"Pediatría","horario":"Lunes a Sábado 8:00 – 14:00"},
            {"nombre":"Traumatología","horario":"Martes a Viernes 8:00 – 16:00"},
            {"nombre":"Dermatología","horario":"Lunes, Miércoles y Viernes 10:00 – 18:00"},
            {"nombre":"Oftalmología","horario":"Martes a Sábado 9:00 – 15:00"},
        ]
    }
    return render_template('horarios.html', horarios=horarios_data)


@app.route('/servicios')
def servicios():
    servicios_list = [
        {"titulo":"Laboratorio Clínico","icono":"🔬","descripcion":"Análisis de sangre y estudios especializados.","incluye":["Hemograma completo","Perfil lipídico","Glucosa","Análisis de orina"]},
        {"titulo":"Radiología e Imágenes","icono":"📷","descripcion":"Rayos X, ecografías y resonancias.","incluye":["Rayos X digital","Ecografía 4D","Tomografía","Resonancia magnética"]},
        {"titulo":"Farmacia 24 Horas","icono":"💊","descripcion":"Medicamentos las 24 horas.","incluye":["Entrega inmediata","Medicamentos recetados","Genéricos","Cuidado personal"]},
        {"titulo":"Urgencias","icono":"🚑","descripcion":"Atención de emergencia todos los días.","incluye":["Atención inmediata","Ambulancia","Sala de observación","Médicos especializados"]},
        {"titulo":"Vacunación","icono":"💉","descripcion":"Esquemas de vacunación.","incluye":["Vacunas infantiles","Vacunas adultos","Certificados internacionales","Asesoría médica"]},
        {"titulo":"Telemedicina","icono":"💻","descripcion":"Consultas médicas virtuales.","incluye":["Consulta en línea","Recetas digitales","Seguimiento","Historial digital"]},
    ]
    return render_template('servicios.html', servicios=servicios_list)


@app.route('/contacto')
def contacto():
    return render_template('contacto.html', contacto={
        "direccion":"Calle Principal #45-67, Sector Centro",
        "telefono":"+593 (02) 234-5678",
        "whatsapp":"+593 98 765 4321",
        "email":"contacto@clinicasalud.com",
        "horario_atencion":"Lunes a Viernes: 7:00 AM - 8:00 PM | Sábados: 8:00 AM - 2:00 PM",
    })


# ─────────────────────────────────────────────────────────────────────────────
# SEMANA 11 – PACIENTES SQLite
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/pacientes')
@login_required
def pacientes_lista():
    termino    = request.args.get('q', '').strip()
    filtro_esp = request.args.get('especialidad', '').strip()
    if termino:
        filas = buscar_por_nombre(termino)
    elif filtro_esp:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute("SELECT * FROM pacientes WHERE especialidad=? ORDER BY apellido", (filtro_esp,))
        filas = cur.fetchall()
        conn.close()
    else:
        filas = obtener_todos()
    gestor.cargar_desde_db(obtener_todos())
    return render_template('pacientes/lista.html',
        pacientes=[dict(f) for f in filas],
        stats={"total":gestor.total(),"promedio_edad":gestor.promedio_edad(),"especialidades":sorted(gestor.especialidades_activas())},
        termino=termino, especialidades=ESPECIALIDADES, filtro_esp=filtro_esp)


@app.route('/pacientes/<int:id_paciente>')
@login_required
def paciente_detalle(id_paciente):
    fila = obtener_por_id(id_paciente)
    if not fila:
        flash("Paciente no encontrado.", "error")
        return redirect(url_for('pacientes_lista'))
    return render_template('pacientes/detalle.html', paciente=dict(fila))


@app.route('/pacientes/nuevo', methods=['GET','POST'])
@login_required
def paciente_nuevo():
    if request.method == 'POST':
        datos = {"nombre":request.form['nombre'].strip().title(),"apellido":request.form['apellido'].strip().title(),"edad":int(request.form['edad']),"genero":request.form['genero'],"telefono":request.form['telefono'].strip(),"email":request.form['email'].strip().lower(),"especialidad":request.form['especialidad'],"observaciones":request.form.get('observaciones','').strip()}
        try:
            nuevo_id = insertar_paciente(datos)
            flash(f"✅ Paciente registrado (ID #{nuevo_id}).", "success")
            return redirect(url_for('pacientes_lista'))
        except Exception as e:
            flash(f"❌ Error: {e}", "error")
    return render_template('pacientes/formulario.html', paciente=None, especialidades=ESPECIALIDADES, generos=GENEROS, accion="Registrar")


@app.route('/pacientes/<int:id_paciente>/editar', methods=['GET','POST'])
@login_required
def paciente_editar(id_paciente):
    fila = obtener_por_id(id_paciente)
    if not fila:
        flash("No encontrado.", "error"); return redirect(url_for('pacientes_lista'))
    if request.method == 'POST':
        datos = {"nombre":request.form['nombre'].strip().title(),"apellido":request.form['apellido'].strip().title(),"edad":int(request.form['edad']),"genero":request.form['genero'],"telefono":request.form['telefono'].strip(),"email":request.form['email'].strip().lower(),"especialidad":request.form['especialidad'],"observaciones":request.form.get('observaciones','').strip()}
        try:
            actualizar_paciente(id_paciente, datos)
            flash("✅ Paciente actualizado.", "success")
            return redirect(url_for('paciente_detalle', id_paciente=id_paciente))
        except Exception as e:
            flash(f"❌ Error: {e}", "error")
    return render_template('pacientes/formulario.html', paciente=dict(fila), especialidades=ESPECIALIDADES, generos=GENEROS, accion="Actualizar")


@app.route('/pacientes/<int:id_paciente>/eliminar', methods=['POST'])
@login_required
def paciente_eliminar(id_paciente):
    ok = eliminar_paciente(id_paciente)
    flash("🗑️ Eliminado." if ok else "❌ No encontrado.", "success" if ok else "error")
    return redirect(url_for('pacientes_lista'))


@app.route('/pacientes/estadisticas')
@login_required
def pacientes_estadisticas():
    return render_template('pacientes/estadisticas.html', stats=estadisticas())


# ─────────────────────────────────────────────────────────────────────────────
# SEMANA 12 – INVENTARIO SQLAlchemy
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/datos')
@login_required
def datos():
    return render_template('datos.html',
        datos_txt=leer_txt(), datos_json=leer_json(), datos_csv=leer_csv(),
        datos_sql=[m.to_dict() for m in MedicamentoDB.query.order_by(MedicamentoDB.nombre).all()],
        categorias=CATEGORIAS_MED)


@app.route('/datos/guardar', methods=['POST'])
@login_required
def datos_guardar():
    try:
        registro = {"nombre":request.form['nombre'].strip().title(),"precio":float(request.form['precio']),"cantidad":int(request.form['cantidad']),"categoria":request.form['categoria'],"descripcion":request.form.get('descripcion','').strip()}
        guardar_txt(registro); guardar_json(registro); guardar_csv(registro)
        flash("✅ Medicamento guardado en TXT, JSON y CSV.", "success")
    except Exception as e:
        flash(f"❌ Error: {e}", "error")
    return redirect(url_for('datos'))


@app.route('/inventario/nuevo', methods=['GET','POST'])
@login_required
def inventario_nuevo():
    if request.method == 'POST':
        try:
            med = MedicamentoDB(nombre=request.form['nombre'].strip().title(),precio=float(request.form['precio']),cantidad=int(request.form['cantidad']),categoria=request.form['categoria'],descripcion=request.form.get('descripcion','').strip())
            db.session.add(med); db.session.commit()
            flash(f"✅ '{med.nombre}' agregado.", "success")
            return redirect(url_for('datos'))
        except Exception as e:
            db.session.rollback(); flash(f"❌ Error: {e}", "error")
    return render_template('inventario_form.html', categorias=CATEGORIAS_MED, medicamento=None, accion="Agregar")


@app.route('/inventario/<int:id_med>/editar', methods=['GET','POST'])
@login_required
def inventario_editar(id_med):
    med = MedicamentoDB.query.get_or_404(id_med)
    if request.method == 'POST':
        try:
            med.nombre=request.form['nombre'].strip().title(); med.precio=float(request.form['precio']); med.cantidad=int(request.form['cantidad']); med.categoria=request.form['categoria']; med.descripcion=request.form.get('descripcion','').strip()
            db.session.commit(); flash(f"✅ '{med.nombre}' actualizado.", "success")
            return redirect(url_for('datos'))
        except Exception as e:
            db.session.rollback(); flash(f"❌ Error: {e}", "error")
    return render_template('inventario_form.html', categorias=CATEGORIAS_MED, medicamento=med, accion="Actualizar")


@app.route('/inventario/<int:id_med>/eliminar', methods=['POST'])
@login_required
def inventario_eliminar(id_med):
    med = MedicamentoDB.query.get_or_404(id_med)
    nombre = med.nombre
    try:
        db.session.delete(med); db.session.commit()
        flash(f"🗑️ '{nombre}' eliminado.", "success")
    except Exception as e:
        db.session.rollback(); flash(f"❌ Error: {e}", "error")
    return redirect(url_for('datos'))


# ─────────────────────────────────────────────────────────────────────────────
# SEMANA 13 – MySQL CRUD
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/mysql/estado')
@login_required
def mysql_estado():
    return render_template('mysql/estado.html', resultado=probar_conexion())


@app.route('/mysql/usuarios')
@login_required
def mysql_usuarios():
    return render_template('mysql/usuarios.html', usuarios=usuario_obtener_todos())


@app.route('/mysql/usuarios/nuevo', methods=['GET','POST'])
@login_required
def mysql_usuario_nuevo():
    if request.method == 'POST':
        try:
            usuario_insertar(nombre=request.form['nombre'].strip().title(),mail=request.form['mail'].strip().lower(),password=request.form['password'].strip(),rol=request.form.get('rol','usuario'))
            flash("✅ Usuario registrado.", "success")
            return redirect(url_for('mysql_usuarios'))
        except Exception as e:
            flash(f"❌ Error: {e}", "error")
    return render_template('mysql/usuario_form.html', usuario=None, accion="Registrar")


@app.route('/mysql/usuarios/<int:id_usuario>/editar', methods=['GET','POST'])
@login_required
def mysql_usuario_editar(id_usuario):
    usuario = usuario_obtener_por_id(id_usuario)
    if not usuario:
        flash("No encontrado.", "error"); return redirect(url_for('mysql_usuarios'))
    if request.method == 'POST':
        try:
            usuario_actualizar(id_usuario,nombre=request.form['nombre'].strip().title(),mail=request.form['mail'].strip().lower(),rol=request.form.get('rol','usuario'))
            flash("✅ Actualizado.", "success")
            return redirect(url_for('mysql_usuarios'))
        except Exception as e:
            flash(f"❌ Error: {e}", "error")
    return render_template('mysql/usuario_form.html', usuario=usuario, accion="Actualizar")


@app.route('/mysql/usuarios/<int:id_usuario>/eliminar', methods=['POST'])
@login_required
def mysql_usuario_eliminar(id_usuario):
    ok = usuario_eliminar(id_usuario)
    flash("🗑️ Eliminado." if ok else "❌ No encontrado.", "success" if ok else "error")
    return redirect(url_for('mysql_usuarios'))


@app.route('/mysql/pacientes')
@login_required
def mysql_pacientes():
    termino   = request.args.get('q','').strip()
    pacientes = paciente_my_buscar(termino) if termino else paciente_my_obtener_todos()
    return render_template('mysql/pacientes.html', pacientes=pacientes, termino=termino, especialidades=ESPECIALIDADES, generos=GENEROS)


@app.route('/mysql/pacientes/nuevo', methods=['GET','POST'])
@login_required
def mysql_paciente_nuevo():
    if request.method == 'POST':
        try:
            paciente_my_insertar({"nombre":request.form['nombre'].strip().title(),"apellido":request.form['apellido'].strip().title(),"edad":int(request.form['edad']),"genero":request.form['genero'],"telefono":request.form['telefono'].strip(),"email":request.form['email'].strip().lower(),"especialidad":request.form['especialidad'],"observaciones":request.form.get('observaciones','').strip()})
            flash("✅ Paciente registrado en MySQL.", "success")
            return redirect(url_for('mysql_pacientes'))
        except Exception as e:
            flash(f"❌ Error: {e}", "error")
    return render_template('mysql/paciente_form.html', paciente=None, especialidades=ESPECIALIDADES, generos=GENEROS, accion="Registrar")


@app.route('/mysql/pacientes/<int:id_paciente>/editar', methods=['GET','POST'])
@login_required
def mysql_paciente_editar(id_paciente):
    paciente = paciente_my_obtener_por_id(id_paciente)
    if not paciente:
        flash("No encontrado.", "error"); return redirect(url_for('mysql_pacientes'))
    if request.method == 'POST':
        try:
            paciente_my_actualizar(id_paciente,{"nombre":request.form['nombre'].strip().title(),"apellido":request.form['apellido'].strip().title(),"edad":int(request.form['edad']),"genero":request.form['genero'],"telefono":request.form['telefono'].strip(),"email":request.form['email'].strip().lower(),"especialidad":request.form['especialidad'],"observaciones":request.form.get('observaciones','').strip()})
            flash("✅ Actualizado.", "success")
            return redirect(url_for('mysql_pacientes'))
        except Exception as e:
            flash(f"❌ Error: {e}", "error")
    return render_template('mysql/paciente_form.html', paciente=paciente, especialidades=ESPECIALIDADES, generos=GENEROS, accion="Actualizar")


@app.route('/mysql/pacientes/<int:id_paciente>/eliminar', methods=['POST'])
@login_required
def mysql_paciente_eliminar(id_paciente):
    ok = paciente_my_eliminar(id_paciente)
    flash("🗑️ Eliminado." if ok else "❌ No encontrado.", "success" if ok else "error")
    return redirect(url_for('mysql_pacientes'))


@app.route('/mysql/medicamentos')
@login_required
def mysql_medicamentos():
    return render_template('mysql/medicamentos.html', medicamentos=medicamento_my_obtener_todos(), categorias=CATEGORIAS_MED)


@app.route('/mysql/medicamentos/nuevo', methods=['GET','POST'])
@login_required
def mysql_medicamento_nuevo():
    if request.method == 'POST':
        try:
            medicamento_my_insertar({"nombre":request.form['nombre'].strip().title(),"precio":float(request.form['precio']),"cantidad":int(request.form['cantidad']),"categoria":request.form['categoria'],"descripcion":request.form.get('descripcion','').strip()})
            flash("✅ Agregado a MySQL.", "success")
            return redirect(url_for('mysql_medicamentos'))
        except Exception as e:
            flash(f"❌ Error: {e}", "error")
    return render_template('mysql/medicamento_form.html', medicamento=None, categorias=CATEGORIAS_MED, accion="Agregar")


@app.route('/mysql/medicamentos/<int:id_med>/editar', methods=['GET','POST'])
@login_required
def mysql_medicamento_editar(id_med):
    med = medicamento_my_obtener_por_id(id_med)
    if not med:
        flash("No encontrado.", "error"); return redirect(url_for('mysql_medicamentos'))
    if request.method == 'POST':
        try:
            medicamento_my_actualizar(id_med,{"nombre":request.form['nombre'].strip().title(),"precio":float(request.form['precio']),"cantidad":int(request.form['cantidad']),"categoria":request.form['categoria'],"descripcion":request.form.get('descripcion','').strip()})
            flash("✅ Actualizado.", "success")
            return redirect(url_for('mysql_medicamentos'))
        except Exception as e:
            flash(f"❌ Error: {e}", "error")
    return render_template('mysql/medicamento_form.html', medicamento=med, categorias=CATEGORIAS_MED, accion="Actualizar")


@app.route('/mysql/medicamentos/<int:id_med>/eliminar', methods=['POST'])
@login_required
def mysql_medicamento_eliminar(id_med):
    ok = medicamento_my_eliminar(id_med)
    flash("🗑️ Eliminado." if ok else "❌ No encontrado.", "success" if ok else "error")
    return redirect(url_for('mysql_medicamentos'))


@app.route('/mysql/estadisticas')
@login_required
def mysql_estadisticas():
    return render_template('mysql/estadisticas.html', stats=estadisticas_mysql())


# ─────────────────────────────────────────────────────────────────────────────
# SEMANA 15 – CITAS (models / services / forms)
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/citas')
@login_required
def citas_lista():
    citas = CitaService.obtener_todos()
    return render_template('citas/lista.html', citas=citas)


@app.route('/citas/nueva', methods=['GET', 'POST'])
@login_required
def cita_nueva():
    errores = []
    if request.method == 'POST':
        form = CitaForm(request.form)
        if form.es_valido():
            try:
                CitaService.crear(form.a_dict())
                flash("✅ Cita registrada correctamente.", "success")
                return redirect(url_for('citas_lista'))
            except Exception as e:
                flash(f"❌ Error: {e}", "error")
        else:
            errores = form.errores

    pacientes     = PacienteService.obtener_todos()
    especialidades = CitaModel.ESPECIALIDADES
    estados        = CitaModel.ESTADOS
    return render_template('citas/formulario.html',
                           cita=None, pacientes=pacientes,
                           especialidades=especialidades, estados=estados,
                           errores=errores, accion="Registrar")


@app.route('/citas/<int:id_cita>/editar', methods=['GET', 'POST'])
@login_required
def cita_editar(id_cita):
    cita = CitaService.obtener_por_id(id_cita)
    if not cita:
        flash("Cita no encontrada.", "error")
        return redirect(url_for('citas_lista'))
    errores = []
    if request.method == 'POST':
        form = CitaForm(request.form)
        if form.es_valido():
            try:
                CitaService.actualizar(id_cita, form.a_dict())
                flash("✅ Cita actualizada.", "success")
                return redirect(url_for('citas_lista'))
            except Exception as e:
                flash(f"❌ Error: {e}", "error")
        else:
            errores = form.errores

    pacientes      = PacienteService.obtener_todos()
    especialidades = CitaModel.ESPECIALIDADES
    estados        = CitaModel.ESTADOS
    return render_template('citas/formulario.html',
                           cita=cita, pacientes=pacientes,
                           especialidades=especialidades, estados=estados,
                           errores=errores, accion="Actualizar")


@app.route('/citas/<int:id_cita>/eliminar', methods=['POST'])
@login_required
def cita_eliminar(id_cita):
    ok = CitaService.eliminar(id_cita)
    flash("🗑️ Cita eliminada." if ok else "❌ No encontrada.",
          "success" if ok else "error")
    return redirect(url_for('citas_lista'))


# ─────────────────────────────────────────────────────────────────────────────
# SEMANA 15 – REPORTES PDF
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/reportes/pacientes')
@login_required
def reporte_pacientes_pdf():
    pacientes = PacienteService.obtener_todos()
    pdf_bytes = generar_reporte_pacientes(pacientes)
    return send_file(
        BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=False,
        download_name="reporte_pacientes.pdf"
    )


@app.route('/reportes/medicamentos')
@login_required
def reporte_medicamentos_pdf():
    medicamentos = MedicamentoService.obtener_todos()
    pdf_bytes    = generar_reporte_medicamentos(medicamentos)
    return send_file(
        BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=False,
        download_name="reporte_medicamentos.pdf"
    )


@app.route('/reportes/citas')
@login_required
def reporte_citas_pdf():
    citas     = CitaService.obtener_todos()
    pdf_bytes = generar_reporte_citas(citas)
    return send_file(
        BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=False,
        download_name="reporte_citas.pdf"
    )


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=False)
