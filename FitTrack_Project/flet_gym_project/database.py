import sqlite3

def get_connection():
    conn = sqlite3.connect("fittrack.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS miembros(id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, documento TEXT UNIQUE, telefono TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS clases(id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, entrenador TEXT, horario TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS asistencias(id INTEGER PRIMARY KEY AUTOINCREMENT, miembro_id INTEGER, clase_id INTEGER, fecha TEXT)")
    conn.commit()
    conn.close()

init_db()
