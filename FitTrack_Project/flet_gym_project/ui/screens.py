import flet as ft
from database import get_connection
import platform, subprocess
from openpyxl import Workbook
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


# ============================================================
#   ESTILO GLASS FUTURISTA (VERSION COMPATIBLE)
# ============================================================
def glass(content):
    return ft.Container(
        content=content,
        width=950,
        padding=25,
        bgcolor="rgba(13, 13, 17, 0.20)",  # fondo translúcido compatible
        border_radius=20,
        border=ft.border.all(1, "#6a00ff55"),  # borde violeta suave
    )


# ============================================================
#   DASHBOARD
# ============================================================
def dashboard_view(page: ft.Page):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) AS total FROM asistencias")
    total_asist = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS total FROM miembros")
    total_miembros = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS total FROM clases")
    total_clases = cur.fetchone()["total"]

    conn.close()

    return ft.Row(
        [
            glass(
                ft.Column(
                    [
                        ft.Text("FitTrack Dashboard", size=28, weight="bold", color="#b57bff"),
                        ft.Text(f"Asistencias registradas: {total_asist}", size=18, color="white"),
                        ft.Text(f"Miembros activos: {total_miembros}", size=18, color="white"),
                        ft.Text(f"Clases creadas: {total_clases}", size=18, color="white"),
                    ],
                    horizontal_alignment="center",
                    spacing=20
                )
            )
        ],
        alignment="center",
        expand=True
    )


# ============================================================
#   MIEMBROS CRUD
# ============================================================
def miembros_view(page: ft.Page):
    nombre_tf = ft.TextField(label="Nombre", width=250)
    documento_tf = ft.TextField(label="Documento", width=250)
    telefono_tf = ft.TextField(label="Teléfono", width=250)

    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Nombre")),
            ft.DataColumn(ft.Text("Documento")),
            ft.DataColumn(ft.Text("Teléfono")),
            ft.DataColumn(ft.Text("Editar")),
            ft.DataColumn(ft.Text("Eliminar")),
        ],
        rows=[]
    )

    edit_id = None

    def cargar_tabla():
        tabla.rows.clear()
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM miembros ORDER BY id DESC")
        datos = cur.fetchall()
        conn.close()

        for row in datos:
            tabla.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(row["nombre"])),
                        ft.DataCell(ft.Text(row["documento"])),
                        ft.DataCell(ft.Text(row["telefono"] or "")),
                        ft.DataCell(ft.ElevatedButton("✏️", on_click=lambda e, r=row: cargar_edicion(r))),
                        ft.DataCell(ft.ElevatedButton("🗑️", on_click=lambda e, r=row: eliminar(r["id"]))),
                    ]
                )
            )
        page.update()

    def cargar_edicion(row):
        nonlocal edit_id
        edit_id = row["id"]
        nombre_tf.value = row["nombre"]
        documento_tf.value = row["documento"]
        telefono_tf.value = row["telefono"]
        btn_guardar.text = "Actualizar"
        page.update()

    def eliminar(_id):
        def conf(e):
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM miembros WHERE id=?", (_id,))
            conn.commit()
            conn.close()
            dialog.open = False
            cargar_tabla()

        dialog = ft.AlertDialog(
            title=ft.Text("Eliminar miembro"),
            content=ft.Text("¿Seguro que deseas eliminar este miembro?"),
            actions=[ft.TextButton("Cancelar"), ft.TextButton("Eliminar", on_click=conf)]
        )

        page.dialog = dialog
        dialog.open = True
        page.update()

    def guardar(e):
        nonlocal edit_id
        if not nombre_tf.value or not documento_tf.value:
            return

        conn = get_connection()
        cur = conn.cursor()

        # insertar
        if edit_id is None:
            cur.execute(
                "INSERT INTO miembros(nombre, documento, telefono) VALUES(?,?,?)",
                (nombre_tf.value, documento_tf.value, telefono_tf.value)
            )
        else:
            cur.execute(
                "UPDATE miembros SET nombre=?, documento=?, telefono=? WHERE id=?",
                (nombre_tf.value, documento_tf.value, telefono_tf.value, edit_id)
            )
            edit_id = None
            btn_guardar.text = "Registrar"

        conn.commit()
        conn.close()

        nombre_tf.value = documento_tf.value = telefono_tf.value = ""
        cargar_tabla()

    btn_guardar = ft.ElevatedButton("Registrar", on_click=guardar)

    cargar_tabla()

    return ft.Row(
        [
            glass(
                ft.Column(
                    [
                        ft.Text("Gestión de Miembros", size=26, color="#b57bff"),
                        ft.Row([nombre_tf, documento_tf, telefono_tf]),
                        ft.Row([btn_guardar]),
                        tabla,
                    ],
                    spacing=25
                )
            )
        ],
        alignment="center"
    )


# ============================================================
#   CLASES CRUD
# ============================================================
def clases_view(page: ft.Page):
    nombre_tf = ft.TextField(label="Nombre clase", width=250)
    entrenador_tf = ft.TextField(label="Entrenador", width=250)
    horario_tf = ft.TextField(label="Horario", width=250)

    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Clase")),
            ft.DataColumn(ft.Text("Entrenador")),
            ft.DataColumn(ft.Text("Horario")),
            ft.DataColumn(ft.Text("Editar")),
            ft.DataColumn(ft.Text("Eliminar")),
        ],
        rows=[]
    )

    edit_id = None

    def cargar():
        tabla.rows.clear()
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM clases ORDER BY id DESC")
        datos = cur.fetchall()
        conn.close()

        for d in datos:
            tabla.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(d["nombre"])),
                        ft.DataCell(ft.Text(d["entrenador"])),
                        ft.DataCell(ft.Text(d["horario"])),
                        ft.DataCell(ft.ElevatedButton("✏️", on_click=lambda e, r=d: cargar_edit(r))),
                        ft.DataCell(ft.ElevatedButton("🗑️", on_click=lambda e, r=d: borrar(r["id"]))),
                    ]
                )
            )
        page.update()

    def cargar_edit(d):
        nonlocal edit_id
        edit_id = d["id"]
        nombre_tf.value = d["nombre"]
        entrenador_tf.value = d["entrenador"]
        horario_tf.value = d["horario"]
        btn.text = "Actualizar"
        page.update()

    def borrar(_id):
        def conf(e):
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM clases WHERE id=?", (_id,))
            conn.commit()
            conn.close()
            dialog.open = False
            cargar()

        dialog = ft.AlertDialog(
            title=ft.Text("Eliminar clase"),
            content=ft.Text("¿Seguro que deseas eliminar esta clase?"),
            actions=[ft.TextButton("Cancelar"), ft.TextButton("Eliminar", on_click=conf)]
        )

        page.dialog = dialog
        dialog.open = True
        page.update()

    def guardar(e):
        nonlocal edit_id
        if not nombre_tf.value or not entrenador_tf.value:
            return

        conn = get_connection()
        cur = conn.cursor()

        if edit_id is None:
            cur.execute(
                "INSERT INTO clases(nombre, entrenador, horario) VALUES(?,?,?)",
                (nombre_tf.value, entrenador_tf.value, horario_tf.value)
            )
        else:
            cur.execute(
                "UPDATE clases SET nombre=?, entrenador=?, horario=? WHERE id=?",
                (nombre_tf.value, entrenador_tf.value, horario_tf.value, edit_id)
            )
            edit_id = None
            btn.text = "Registrar"

        conn.commit()
        conn.close()

        nombre_tf.value = entrenador_tf.value = horario_tf.value = ""
        cargar()

    btn = ft.ElevatedButton("Registrar", on_click=guardar)

    cargar()

    return ft.Row(
        [
            glass(
                ft.Column(
                    [
                        ft.Text("Gestión de Clases", size=26, color="#b57bff"),
                        ft.Row([nombre_tf, entrenador_tf, horario_tf]),
                        ft.Row([btn]),
                        tabla,
                    ],
                    spacing=25
                )
            )
        ],
        alignment="center"
    )


# ============================================================
#   ASISTENCIAS
# ============================================================
def asistencia_view(page: ft.Page):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM miembros")
    miembros = cur.fetchall()

    cur.execute("SELECT * FROM clases")
    clases = cur.fetchall()

    conn.close()

    miembro_dd = ft.Dropdown(
        label="Miembro",
        width=250,
        options=[ft.dropdown.Option(str(m["id"]), m["nombre"]) for m in miembros]
    )

    clase_dd = ft.Dropdown(
        label="Clase",
        width=250,
        options=[ft.dropdown.Option(str(c["id"]), c["nombre"]) for c in clases]
    )

    fecha_tf = ft.TextField(label="Fecha", read_only=True, width=250)

    def sel_fecha(e):
        fecha_tf.value = e.control.value
        page.update()

    fecha_dp = ft.DatePicker(on_change=sel_fecha)

    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Miembro")),
            ft.DataColumn(ft.Text("Clase")),
            ft.DataColumn(ft.Text("Fecha")),
        ],
        rows=[]
    )

    def cargar_tabla():
        tabla.rows.clear()
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT a.fecha, m.nombre AS miembro, c.nombre AS clase
            FROM asistencias a
            JOIN miembros m ON m.id=a.miembro_id
            JOIN clases c ON c.id=a.clase_id
            ORDER BY a.id DESC
        """)
        datos = cur.fetchall()
        conn.close()

        for d in datos:
            tabla.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(d["miembro"])),
                        ft.DataCell(ft.Text(d["clase"])),
                        ft.DataCell(ft.Text(d["fecha"])),
                    ]
                )
            )
        page.update()

    def registrar(e):
        if not miembro_dd.value or not clase_dd.value or not fecha_tf.value:
            return

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO asistencias(miembro_id, clase_id, fecha) VALUES(?,?,?)",
            (miembro_dd.value, clase_dd.value, fecha_tf.value)
        )
        conn.commit()
        conn.close()

        fecha_tf.value = ""
        cargar_tabla()

    cargar_tabla()

    return ft.Row(
        [
            glass(
                ft.Column(
                    [
                        ft.Text("Registro de Asistencias", size=26, color="#b57bff"),
                        ft.Row([miembro_dd, clase_dd]),
                        ft.Row([
                            fecha_tf,
                            ft.ElevatedButton(
                                "Fecha",
                                icon=ft.Icons.DATE_RANGE,
                                on_click=lambda e: page.open(fecha_dp)
                            )
                        ]),
                        ft.ElevatedButton("Registrar asistencia", on_click=registrar),
                        tabla,
                    ],
                    spacing=25
                )
            )
        ],
        alignment="center"
    )


# ============================================================
#   REPORTES
# ============================================================
def reportes_view(page: ft.Page):

    def excel(e):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT a.fecha, m.nombre AS miembro, c.nombre AS clase
            FROM asistencias a
            JOIN miembros m ON m.id=a.miembro_id
            JOIN clases c ON c.id=a.clase_id
        """)
        rows = cur.fetchall()

        wb = Workbook()
        ws = wb.active
        ws.append(["Fecha", "Miembro", "Clase"])

        for r in rows:
            ws.append([r["fecha"], r["miembro"], r["clase"]])

        wb.save("reporte_asistencias.xlsx")

        page.snack_bar = ft.SnackBar(ft.Text("Reporte Excel generado"))
        page.snack_bar.open = True
        page.update()

        if platform.system() == "Windows":
            subprocess.Popen(["start", "reporte_asistencias.xlsx"], shell=True)

    def pdf(e):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT a.fecha, m.nombre AS miembro, c.nombre AS clase
            FROM asistencias a
            JOIN miembros m ON m.id=a.miembro_id
            JOIN clases c ON c.id=a.clase_id
        """)
        rows = cur.fetchall()

        file = "reporte_asistencias.pdf"
        pdf = canvas.Canvas(file, pagesize=letter)
        y = 760

        pdf.setFont("Helvetica-Bold", 14)
        pdf.drawString(30, y, "Reporte de Asistencias FitTrack")
        y -= 30

        pdf.setFont("Helvetica", 10)
        for r in rows:
            if y < 40:
                pdf.showPage()
                y = 760
            pdf.drawString(30, y, f"{r['fecha']} - {r['miembro']} - {r['clase']}")
            y -= 20

        pdf.save()

        page.snack_bar = ft.SnackBar(ft.Text("Reporte PDF generado"))
        page.snack_bar.open = True
        page.update()

        if platform.system() == "Windows":
            subprocess.Popen(["start", file], shell=True)

    return ft.Row(
        [
            glass(
                ft.Column(
                    [
                        ft.Text("Reportes", size=26, color="#b57bff"),
                        ft.ElevatedButton("Exportar Excel", on_click=excel),
                        ft.ElevatedButton("Exportar PDF", on_click=pdf),
                    ],
                    spacing=20
                )
            )
        ],
        alignment="center"
    )
