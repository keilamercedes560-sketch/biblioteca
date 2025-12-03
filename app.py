from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.secret_key = 'clave_secreta_biblioteca'

# Configuración de la base de datos
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'biblioteca_db'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

# -------------------- RUTAS PRINCIPALES --------------------

@app.route('/')
def index():
    """Página principal del sistema"""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Obtener estadísticas
    cursor.execute("SELECT COUNT(*) as total FROM libros")
    total_libros = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as total FROM estudiantes")
    total_estudiantes = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as total FROM prestamos WHERE estado = 'prestado'")
    prestamos_activos = cursor.fetchone()['total']
    
    # Obtener últimos préstamos
    cursor.execute("""
        SELECT p.id, l.titulo, e.nombre, e.apellido, p.fecha_prestamo, p.estado
        FROM prestamos p
        JOIN libros l ON p.libro_id = l.id
        JOIN estudiantes e ON p.estudiante_id = e.id
        ORDER BY p.fecha_prestamo DESC
        LIMIT 5
    """)
    ultimos_prestamos = cursor.fetchall()
    
    conn.close()
    
    return render_template('index.html',
                         total_libros=total_libros,
                         total_estudiantes=total_estudiantes,
                         prestamos_activos=prestamos_activos,
                         ultimos_prestamos=ultimos_prestamos)

# -------------------- GESTIÓN DE LIBROS --------------------

@app.route('/libros')
def listar_libros():
    """Lista todos los libros"""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM libros ORDER BY titulo")
    libros = cursor.fetchall()
    conn.close()
    return render_template('libros.html', libros=libros)

@app.route('/libros/agregar', methods=['GET', 'POST'])
def agregar_libro():
    """Agregar un nuevo libro"""
    if request.method == 'POST':
        codigo = request.form['codigo']
        titulo = request.form['titulo']
        autor = request.form['autor']
        editorial = request.form['editorial']
        ano_publicacion = request.form['ano_publicacion']
        cantidad = request.form['cantidad']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO libros (codigo, titulo, autor, editorial, ano_publicacion, cantidad, disponibles)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (codigo, titulo, autor, editorial, ano_publicacion, cantidad, cantidad))
            
            conn.commit()
            flash('✅ Libro agregado exitosamente', 'success')
            return redirect(url_for('listar_libros'))
            
        except mysql.connector.Error as err:
            flash(f'❌ Error: {err}', 'danger')
        finally:
            conn.close()
    
    return render_template('agregar_libro.html')

# -------------------- GESTIÓN DE ESTUDIANTES --------------------

@app.route('/estudiantes')
def listar_estudiantes():
    """Lista todos los estudiantes"""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM estudiantes ORDER BY apellido, nombre")
    estudiantes = cursor.fetchall()
    conn.close()
    return render_template('estudiantes.html', estudiantes=estudiantes)

@app.route('/estudiantes/agregar', methods=['GET', 'POST'])
def agregar_estudiante():
    """Agregar un nuevo estudiante"""
    if request.method == 'POST':
        codigo = request.form['codigo']
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        carrera = request.form['carrera']
        semestre = request.form['semestre']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO estudiantes (codigo, nombre, apellido, carrera, semestre)
                VALUES (%s, %s, %s, %s, %s)
            """, (codigo, nombre, apellido, carrera, semestre))
            
            conn.commit()
            flash('✅ Estudiante agregado exitosamente', 'success')
            return redirect(url_for('listar_estudiantes'))
            
        except mysql.connector.Error as err:
            flash(f'❌ Error: {err}', 'danger')
        finally:
            conn.close()
    
    return render_template('agregar_estudiante.html')

# -------------------- GESTIÓN DE PRÉSTAMOS --------------------

@app.route('/prestamos')
def listar_prestamos():
    """Lista todos los préstamos"""
    estado = request.args.get('estado', 'todos')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if estado == 'prestados':
        query = """
            SELECT p.*, l.titulo, l.codigo as libro_codigo, 
                   e.nombre, e.apellido, e.codigo as estudiante_codigo
            FROM prestamos p
            JOIN libros l ON p.libro_id = l.id
            JOIN estudiantes e ON p.estudiante_id = e.id
            WHERE p.estado = 'prestado'
            ORDER BY p.fecha_prestamo DESC
        """
    else:
        query = """
            SELECT p.*, l.titulo, l.codigo as libro_codigo, 
                   e.nombre, e.apellido, e.codigo as estudiante_codigo
            FROM prestamos p
            JOIN libros l ON p.libro_id = l.id
            JOIN estudiantes e ON p.estudiante_id = e.id
            ORDER BY p.fecha_prestamo DESC
        """
    
    cursor.execute(query)
    prestamos = cursor.fetchall()
    conn.close()
    
    return render_template('prestamos.html', prestamos=prestamos, estado=estado)

@app.route('/prestamos/nuevo', methods=['GET', 'POST'])
def nuevo_prestamo():
    """Registrar un nuevo préstamo"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        libro_id = request.form['libro_id']
        estudiante_id = request.form['estudiante_id']
        fecha_prestamo = request.form['fecha_prestamo']
        
        cursor = conn.cursor()
        
        try:
            # Verificar si hay libros disponibles
            cursor.execute("SELECT disponibles FROM libros WHERE id = %s", (libro_id,))
            libro = cursor.fetchone()
            
            if not libro or libro[0] <= 0:
                flash('❌ No hay ejemplares disponibles de este libro', 'danger')
                return redirect(url_for('nuevo_prestamo'))
            
            # Registrar préstamo
            cursor.execute("""
                INSERT INTO prestamos (libro_id, estudiante_id, fecha_prestamo, estado)
                VALUES (%s, %s, %s, 'prestado')
            """, (libro_id, estudiante_id, fecha_prestamo))
            
            # Actualizar cantidad disponible
            cursor.execute("""
                UPDATE libros SET disponibles = disponibles - 1 WHERE id = %s
            """, (libro_id,))
            
            conn.commit()
            flash('✅ Préstamo registrado exitosamente', 'success')
            return redirect(url_for('listar_prestamos'))
            
        except mysql.connector.Error as err:
            flash(f'❌ Error: {err}', 'danger')
        finally:
            conn.close()
    
    # Para GET: obtener libros disponibles y estudiantes
    cursor = conn.cursor(dictionary=True)
    
    # Libros disponibles
    cursor.execute("SELECT id, codigo, titulo, autor, disponibles FROM libros WHERE disponibles > 0")
    libros = cursor.fetchall()
    
    # Estudiantes
    cursor.execute("SELECT id, codigo, nombre, apellido FROM estudiantes")
    estudiantes = cursor.fetchall()
    
    conn.close()
    
    return render_template('nuevo_prestamo.html', libros=libros, estudiantes=estudiantes)

@app.route('/prestamos/devolver/<int:id>', methods=['POST'])
def devolver_libro(id):
    """Registrar devolución de un libro"""
    fecha_devolucion = request.form['fecha_devolucion']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Obtener libro_id del préstamo
        cursor.execute("SELECT libro_id FROM prestamos WHERE id = %s", (id,))
        prestamo = cursor.fetchone()
        
        if prestamo:
            libro_id = prestamo[0]
            
            # Actualizar préstamo
            cursor.execute("""
                UPDATE prestamos 
                SET fecha_devolucion = %s, estado = 'devuelto' 
                WHERE id = %s
            """, (fecha_devolucion, id))
            
            # Actualizar cantidad disponible del libro
            cursor.execute("""
                UPDATE libros SET disponibles = disponibles + 1 WHERE id = %s
            """, (libro_id,))
            
            conn.commit()
            flash('✅ Libro devuelto exitosamente', 'success')
        else:
            flash('❌ Préstamo no encontrado', 'danger')
            
    except mysql.connector.Error as err:
        flash(f'❌ Error: {err}', 'danger')
    finally:
        conn.close()
    
    return redirect(url_for('listar_prestamos'))

# -------------------- REPORTES --------------------

@app.route('/reportes')
def reportes():
    """Generar reportes del sistema"""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Libros más prestados
    cursor.execute("""
        SELECT l.titulo, l.autor, COUNT(p.id) as total_prestamos
        FROM libros l
        LEFT JOIN prestamos p ON l.id = p.libro_id
        GROUP BY l.id
        ORDER BY total_prestamos DESC
        LIMIT 10
    """)
    libros_mas_prestados = cursor.fetchall()
    
    # Estudiantes con más préstamos
    cursor.execute("""
        SELECT e.nombre, e.apellido, e.carrera, COUNT(p.id) as total_prestamos
        FROM estudiantes e
        LEFT JOIN prestamos p ON e.id = p.estudiante_id
        GROUP BY e.id
        ORDER BY total_prestamos DESC
        LIMIT 10
    """)
    estudiantes_activos = cursor.fetchall()
    
    # Préstamos por mes (últimos 6 meses)
    cursor.execute("""
        SELECT 
            DATE_FORMAT(fecha_prestamo, '%Y-%m') as mes,
            COUNT(*) as total
        FROM prestamos
        WHERE fecha_prestamo >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
        GROUP BY DATE_FORMAT(fecha_prestamo, '%Y-%m')
        ORDER BY mes DESC
    """)
    prestamos_por_mes = cursor.fetchall()
    
    # Libros sin devolver (vencidos)
    cursor.execute("""
        SELECT p.*, l.titulo, e.nombre, e.apellido,
               DATEDIFF(CURDATE(), p.fecha_prestamo) as dias_prestado
        FROM prestamos p
        JOIN libros l ON p.libro_id = l.id
        JOIN estudiantes e ON p.estudiante_id = e.id
        WHERE p.estado = 'prestado'
        AND DATEDIFF(CURDATE(), p.fecha_prestamo) > 15
    """)
    prestamos_vencidos = cursor.fetchall()
    
    conn.close()
    
    return render_template('reportes.html',
                         libros_mas_prestados=libros_mas_prestados,
                         estudiantes_activos=estudiantes_activos,
                         prestamos_por_mes=prestamos_por_mes,
                         prestamos_vencidos=prestamos_vencidos)

# -------------------- BUSQUEDA --------------------

@app.route('/buscar')
def buscar():
    """Búsqueda en el sistema"""
    query = request.args.get('q', '')
    
    if not query:
        return render_template('buscar.html', resultados=None)
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Buscar libros
    cursor.execute("""
        SELECT * FROM libros 
        WHERE titulo LIKE %s OR autor LIKE %s OR codigo LIKE %s
        LIMIT 10
    """, (f'%{query}%', f'%{query}%', f'%{query}%'))
    libros = cursor.fetchall()
    
    # Buscar estudiantes
    cursor.execute("""
        SELECT * FROM estudiantes 
        WHERE nombre LIKE %s OR apellido LIKE %s OR codigo LIKE %s
        LIMIT 10
    """, (f'%{query}%', f'%{query}%', f'%{query}%'))
    estudiantes = cursor.fetchall()
    
    conn.close()
    
    return render_template('buscar.html', 
                         query=query,
                         libros=libros,
                         estudiantes=estudiantes)

if __name__ == '__main__':
    app.run(debug=True, port=5000)