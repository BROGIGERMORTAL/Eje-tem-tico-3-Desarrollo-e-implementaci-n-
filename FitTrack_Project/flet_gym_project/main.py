import flet as ft
from ui import screens

def main(page: ft.Page):
    page.title = "FitTrack - Gimnasio"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0

    content = ft.Column(expand=True)

    # Controlador de vistas
    def show_view(route):
        content.controls.clear()

        if route == "/":
            content.controls.append(screens.dashboard_view(page))

        elif route == "/asistencias":
            content.controls.append(screens.asistencia_view(page))

        elif route == "/miembros":
            content.controls.append(screens.miembros_view(page))

        elif route == "/clases":
            content.controls.append(screens.clases_view(page))

        elif route == "/reportes":
            content.controls.append(screens.reportes_view(page))

        page.update()

    # Barra lateral (NavigationRail)
    nav = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        expand=True,
        group_alignment=-0.85,
        destinations=[
            ft.NavigationRailDestination(
                icon=ft.Icons.DASHBOARD,
                label="Dashboard"
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.FITNESS_CENTER,
                label="Asistencias"
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.PEOPLE,
                label="Miembros"
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.SCHOOL,   # ← ICONO CORREGIDO
                label="Clases"
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.PICTURE_AS_PDF,
                label="Reportes"
            ),
        ],
        on_change=lambda e: show_view(
            ["/", "/asistencias", "/miembros", "/clases", "/reportes"][e.control.selected_index]
        ),
    )

    # Layout general
    page.add(
        ft.Row(
            [
                nav,
                ft.VerticalDivider(width=2),
                content
            ],
            expand=True,
        )
    )

    # Cargar vista inicial
    show_view("/")


ft.app(target=main)
