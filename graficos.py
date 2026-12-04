import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
import analisis


def crear_lienzos_graficos():
    """
    Crea las dos figuras de Matplotlib y sus respectivos lienzos (FigureCanvas)
    para incrustarlos en PyQt5 usando únicamente funciones y diccionarios.
    """
    # Gráfico 1: Barras (Top selecciones)
    fig_barras, ax_barras = plt.subplots(figsize=(6, 4), dpi=100)
    canvas_barras = FigureCanvas(fig_barras)

    # Gráfico 2: Líneas (Evolución de goles por torneo)
    fig_lineas, ax_lineas = plt.subplots(figsize=(6, 4), dpi=100)
    canvas_lineas = FigureCanvas(fig_lineas)

    return {
        "fig_barras": fig_barras,
        "ax_barras": ax_barras,
        "canvas_barras": canvas_barras,
        "fig_lineas": fig_lineas,
        "ax_lineas": ax_lineas,
        "canvas_lineas": canvas_lineas,
    }


def actualizar_grafico_barras(lienzos, selecciones, goles, titulo="Top Selecciones por Goles"):
    """
    Dibuja o actualiza el gráfico de barras en el primer lienzo.
    Recibe dos listas limpias: selecciones (eje X) y goles (eje Y).
    """
    ax = lienzos["ax_barras"]
    fig = lienzos["fig_barras"]
    canvas = lienzos["canvas_barras"]

    ax.clear()

    if selecciones and goles:
        barras = ax.bar(selecciones, goles, color="#1f4e78", width=0.6)
        ax.set_title(titulo, fontsize=11, fontweight="bold", color="#1f4e78")
        ax.set_xlabel("Selección Nacional", fontsize=9)
        ax.set_ylabel("Cantidad de Goles", fontsize=9)
        ax.tick_params(axis="x", rotation=30, labelsize=8)
        ax.grid(True, linestyle="--", alpha=0.4)
        ax.bar_label(barras, padding=2, fontsize=8)
    else:
        ax.set_title("Sin datos para graficar", fontsize=11)

    fig.tight_layout()
    canvas.draw()


def actualizar_grafico_lineas(lienzos, etiquetas, valores, titulo="Evolución de Goles por Torneo"):
    """
    Dibuja o actualiza el gráfico de líneas en el segundo lienzo.
    Se conecta directamente con analisis.goles_por_torneo(df).
    """
    ax = lienzos["ax_lineas"]
    fig = lienzos["fig_lineas"]
    canvas = lienzos["canvas_lineas"]

    ax.clear()

    if etiquetas and valores:
        # Ordenamos cronológicamente los torneos (ej. '1930 FIFA World Cup' -> '2022 FIFA World Cup')
        pares_ordenados = sorted(zip(etiquetas, valores), key=lambda par: par[0])
        torneos = [par[0].replace(" FIFA World Cup", "") for par in pares_ordenados]
        goles = [par[1] for par in pares_ordenados]

        ax.plot(
            torneos,
            goles,
            color="#10B981",
            marker="o",
            linewidth=2,
            markersize=5,
            label="Goles por edición",
        )
        ax.set_title(titulo, fontsize=11, fontweight="bold", color="#1f4e78")
        ax.set_xlabel("Edición del Mundial", fontsize=9)
        ax.set_ylabel("Total de Goles", fontsize=9)
        ax.tick_params(axis="x", rotation=45, labelsize=8)
        ax.grid(True, linestyle="--", alpha=0.4)
        ax.legend(fontsize=8)
    else:
        ax.set_title("Sin datos para graficar", fontsize=11)

    fig.tight_layout()
    canvas.draw()
