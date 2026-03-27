-- ============================================================
-- ClínicaSalud - Base de datos MySQL
-- Semana 15: agrega tabla citas (FK → pacientes_my)
-- ============================================================

CREATE DATABASE IF NOT EXISTS clinica_salud_mysql;
USE clinica_salud_mysql;

-- ── Tabla USUARIOS ────────────────────────────────────────────
DROP TABLE IF EXISTS citas;
DROP TABLE IF EXISTS usuarios;
CREATE TABLE usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre     VARCHAR(100) NOT NULL,
    email      VARCHAR(150) NOT NULL UNIQUE,
    password   VARCHAR(255) NOT NULL,
    rol        VARCHAR(30)  NOT NULL DEFAULT 'usuario',
    creado_en  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── Tabla PACIENTES ───────────────────────────────────────────
DROP TABLE IF EXISTS pacientes_my;
CREATE TABLE pacientes_my (
    id_paciente   INT AUTO_INCREMENT PRIMARY KEY,
    nombre        VARCHAR(80)  NOT NULL,
    apellido      VARCHAR(80)  NOT NULL,
    edad          INT          NOT NULL,
    genero        VARCHAR(20)  NOT NULL,
    telefono      VARCHAR(20)  NOT NULL,
    email         VARCHAR(150) NOT NULL UNIQUE,
    especialidad  VARCHAR(50)  NOT NULL,
    observaciones TEXT,
    registrado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── Tabla MEDICAMENTOS ────────────────────────────────────────
DROP TABLE IF EXISTS medicamentos_my;
CREATE TABLE medicamentos_my (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    nombre      VARCHAR(100) NOT NULL,
    precio      DECIMAL(8,2) NOT NULL,
    cantidad    INT          NOT NULL DEFAULT 0,
    categoria   VARCHAR(50)  NOT NULL,
    descripcion TEXT
);

-- ── Tabla CITAS (relacionada con pacientes_my) ────────────────
CREATE TABLE citas (
    id_cita       INT AUTO_INCREMENT PRIMARY KEY,
    id_paciente   INT         NOT NULL,
    especialidad  VARCHAR(50) NOT NULL,
    fecha         DATE        NOT NULL,
    hora          TIME        NOT NULL,
    estado        VARCHAR(20) NOT NULL DEFAULT 'Pendiente',
    observaciones TEXT,
    creado_en     TIMESTAMP   DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_paciente) REFERENCES pacientes_my(id_paciente)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── Datos de prueba: USUARIOS ─────────────────────────────────
INSERT INTO usuarios (nombre, email, password, rol) VALUES
('Admin Sistema',   'admin@clinica.com',    'pbkdf2:sha256:placeholder', 'admin'),
('Medico Demo',     'medico@clinica.com',   'pbkdf2:sha256:placeholder', 'medico'),
('Usuario Demo',    'usuario@clinica.com',  'pbkdf2:sha256:placeholder', 'usuario');

-- ── Datos de prueba: PACIENTES ────────────────────────────────
INSERT INTO pacientes_my (nombre, apellido, edad, genero, telefono, email, especialidad, observaciones) VALUES
('Carlos',   'Mendoza',  45, 'Masculino', '0991234567', 'c.mendoza@email.com',  'Cardiologia',   'Hipertension arterial'),
('Ana',      'Torres',   32, 'Femenino',  '0987654321', 'ana.torres@email.com', 'Neurologia',    'Migrana cronica'),
('Luis',     'Ramirez',  8,  'Masculino', '0976543210', 'l.ramirez@email.com',  'Pediatria',     'Control de crecimiento'),
('Maria',    'Gonzalez', 29, 'Femenino',  '0965432109', 'm.gonzalez@email.com', 'Dermatologia',  'Acne severo'),
('Jorge',    'Castro',   55, 'Masculino', '0954321098', 'j.castro@email.com',   'Traumatologia', 'Fractura de muneca');

-- ── Datos de prueba: MEDICAMENTOS ─────────────────────────────
INSERT INTO medicamentos_my (nombre, precio, cantidad, categoria, descripcion) VALUES
('Ibuprofeno 400mg',  2.50, 150, 'Analgesico',      'Analgesico y antiinflamatorio'),
('Amoxicilina 500mg', 5.80,  80, 'Antibiotico',     'Tratamiento de infecciones bacterianas'),
('Loratadina 10mg',   3.20,  60, 'Antihistaminico', 'Alergia y rinitis alergica'),
('Enalapril 10mg',    4.00,  15, 'Antihipertensivo','Control de presion arterial'),
('Vitamina C 500mg',  1.90, 200, 'Vitaminas',       'Suplemento vitaminico');

-- ── Datos de prueba: CITAS ────────────────────────────────────
INSERT INTO citas (id_paciente, especialidad, fecha, hora, estado, observaciones) VALUES
(1, 'Cardiologia',   '2025-04-10', '09:00:00', 'Confirmada', 'Control mensual'),
(2, 'Neurologia',    '2025-04-11', '10:30:00', 'Pendiente',  'Seguimiento migraña'),
(3, 'Pediatria',     '2025-04-12', '08:00:00', 'Pendiente',  'Vacuna anual'),
(4, 'Dermatologia',  '2025-04-14', '11:00:00', 'Confirmada', 'Revisión tratamiento'),
(5, 'Traumatologia', '2025-04-15', '14:00:00', 'Pendiente',  'Revisión fractura');

-- ── Verificar ────────────────────────────────────────────────
SELECT 'usuarios'       AS tabla, COUNT(*) AS total FROM usuarios
UNION ALL SELECT 'pacientes_my',    COUNT(*) FROM pacientes_my
UNION ALL SELECT 'medicamentos_my', COUNT(*) FROM medicamentos_my
UNION ALL SELECT 'citas',           COUNT(*) FROM citas;
