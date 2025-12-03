-- Crear base de datos (NO ejecutar esto en PythonAnywhere)
-- CREATE DATABASE IF NOT EXISTS sistema_biblioteca;
-- USE sistema_biblioteca;

-- Tabla libros
CREATE TABLE IF NOT EXISTS libros (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    titulo VARCHAR(200) NOT NULL,
    autor VARCHAR(100),
    editorial VARCHAR(100),
    ano_publicacion INT,
    cantidad INT DEFAULT 1,
    disponibles INT DEFAULT 1
);

-- Tabla estudiantes (usuarios)
CREATE TABLE IF NOT EXISTS estudiantes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    carrera VARCHAR(100),
    semestre INT
);

-- Tabla préstamos
CREATE TABLE IF NOT EXISTS prestamos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    libro_id INT NOT NULL,
    estudiante_id INT NOT NULL,
    fecha_prestamo DATE NOT NULL,
    fecha_devolucion DATE,
    estado ENUM('prestado', 'devuelto', 'vencido') DEFAULT 'prestado',
    observaciones TEXT,
    FOREIGN KEY (libro_id) REFERENCES libros(id) ON DELETE CASCADE,
    FOREIGN KEY (estudiante_id) REFERENCES estudiantes(id) ON DELETE CASCADE
);

-- Insertar datos de prueba (OPCIONAL)
INSERT INTO libros (codigo, titulo, autor, editorial, ano_publicacion, cantidad, disponibles) VALUES
('LIB-001', 'El Principito', 'Antoine de Saint-Exupéry', 'Salamandra', 1943, 5, 5),
('LIB-002', 'Cien años de soledad', 'Gabriel García Márquez', 'Sudamericana', 1967, 3, 3),
('LIB-003', '1984', 'George Orwell', 'Secker & Warburg', 1949, 4, 4),
('LIB-004', 'Don Quijote de la Mancha', 'Miguel de Cervantes', 'Juan de la Cuesta', 1605, 2, 2),
('LIB-005', 'Harry Potter y la piedra filosofal', 'J.K. Rowling', 'Salamandra', 1997, 6, 6);

INSERT INTO estudiantes (codigo, nombre, apellido, carrera, semestre) VALUES
('EST-001', 'Juan Carlos', 'Pérez López', 'Ingeniería de Sistemas', 3),
('EST-002', 'María Elena', 'González Ríos', 'Administración', 4),
('EST-003', 'Carlos Andrés', 'Martínez Soto', 'Ingeniería Civil', 2),
('EST-004', 'Ana Patricia', 'Rodríguez Vargas', 'Medicina', 5),
('EST-005', 'Luis Fernando', 'Torres Mendoza', 'Derecho', 3);

INSERT INTO prestamos (libro_id, estudiante_id, fecha_prestamo, fecha_devolucion, estado) VALUES
(1, 1, '2024-01-10', '2024-01-20', 'devuelto'),
(2, 2, '2024-01-15', NULL, 'prestado'),
(3, 3, '2024-01-20', '2024-01-30', 'devuelto'),
(4, 4, '2024-02-01', NULL, 'prestado');