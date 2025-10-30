import sqlite3
import os
from flask import Flask, render_template, request, redirect, url_for, g

app = Flask(__name__)
DATABASE = "usuarios.db"

# Configuración para producción
if 'RENDER' in os.environ:
    app.config['DEBUG'] = False
else:
    app.config['DEBUG'] = True

# -----------------------------
# FUNCIONES DE BASE DE DATOS
# -----------------------------
def get_db():
    db = getattr(g, '_database', None) 
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    """Crea la tabla y un usuario inicial"""
    with sqlite3.connect(DATABASE) as conn:
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS usuarios (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nombre TEXT,
                        apellido TEXT,
                        email TEXT UNIQUE,
                        usuario TEXT UNIQUE,
                        clave TEXT
                    )''')
        # Insertar usuario por defecto si no existe
        c.execute("SELECT * FROM usuarios WHERE usuario = 'usuario1'")
        if not c.fetchone():
            c.execute("INSERT INTO usuarios (nombre, apellido, email, usuario, clave) VALUES (?, ?, ?, ?, ?)", 
                     ("Admin", "Sistema", "admin@test.com", "usuario1", "1234"))
        conn.commit()



# -----------------------------
# RUTAS DE LA APLICACIÓN
# -----------------------------
@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        usuario = request.form["usuario"]
        clave = request.form["clave"]

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE usuario = ? AND clave = ?", (usuario, clave))
        user = cursor.fetchone()

        if user:
            # user es una tupla: (id, nombre, apellido, email, usuario, clave)
            return redirect(url_for("home", usuario=user[4], nombre=user[1], apellido=user[2], email=user[3]))
        else:
            error = "Usuario o contraseña incorrectos"

    return render_template("login.html", error=error)

@app.route("/home")
def home():
    usuario = request.args.get("usuario", "Invitado")
    nombre = request.args.get("nombre", "")
    apellido = request.args.get("apellido", "")
    email = request.args.get("email", "")
    return render_template("home.html", usuario=usuario, nombre=nombre, apellido=apellido, email=email)

@app.route("/logout")
def logout():
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    success = None
    if request.method == "POST":
        nombre = request.form["nombre"]
        apellido = request.form["apellido"]
        email = request.form["email"]
        usuario = request.form["usuario"]
        clave = request.form["clave"]

        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("INSERT INTO usuarios (nombre, apellido, email, usuario, clave) VALUES (?, ?, ?, ?, ?)", 
                          (nombre, apellido, email, usuario, clave))
            conn.commit()
            success = "Usuario registrado exitosamente. Puedes iniciar sesión."
        except sqlite3.IntegrityError:
            error = "El usuario o email ya existe"

    return render_template("Registrar.html", error=error, success=success)

@app.route("/vista")
def vista():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre, apellido, email, usuario FROM usuarios")
    usuarios = cursor.fetchall()
    return render_template("vista.html", usuarios=usuarios)

# -----------------------------
# EJECUCIÓN PRINCIPAL
# -----------------------------
if __name__ == "__main__":
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=app.config['DEBUG'])
