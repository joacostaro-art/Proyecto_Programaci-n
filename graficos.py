from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt


def crear_lienzos_graficos():
    """
    Crea las dos figuras de Matplotlib y sus respectivos lienzos (FigureCanvas)
    para incrustarlos en la interfaz de PyQt5 usando únicamente funciones.
    """
    # Gráfico 1: Barras (Top selecciones)
    fig_barras, ax_barras = plt.subplots(figsize=(5.5, 4), dpi=100)
    canvas_barras = FigureCanvas(fig_barras)

    # Gráfico 2: Líneas (Evolución de goles por torneo)
    fig_lineas, ax_lineas = plt.subplots(figsize=(5.5, 4), dpi=100)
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


def actualizar_grafico_lineas(
    lienzos,
    etiquetas,
    valores,
    anio_inicio=1930,
    anio_fin=2022,
    titulo="Evolución de Goles por Mundial",
):
    """
    Dibuja o actualiza el gráfico de líneas filtrando por el rango de años elegido.
    """
    ax = lienzos["ax_lineas"]
    fig = lienzos["fig_lineas"]
    canvas = lienzos["canvas_lineas"]

    ax.clear()

    if etiquetas and valores:
        pares_ordenados = sorted(zip(etiquetas, valores), key=lambda par: par[0])

        # Filtramos según el rango de años seleccionado en la interfaz
        torneos = []
        goles = []
        for etiqueta, total in pares_ordenados:
            anio = int(etiqueta[:4])
            if anio_inicio <= anio <= anio_fin:
                torneos.append(str(anio))
                goles.append(total)

        if torneos and goles:
            ax.plot(
                torneos,
                goles,
                color="#10B981",
                marker="o",
                linewidth=2,
                markersize=5,
                label="Goles por edición",
            )
            ax.set_title(
                f"{titulo} ({anio_inicio}-{anio_fin})",
                fontsize=11,
                fontweight="bold",
                color="#1f4e78",
            )
            ax.set_xlabel("Año del Mundial", fontsize=9)
            ax.set_ylabel("Total de Goles", fontsize=9)
            ax.tick_params(axis="x", rotation=45, labelsize=8)
            ax.grid(True, linestyle="--", alpha=0.4)
            ax.legend(fontsize=8)
        else:
            ax.set_title("Sin mundiales en ese rango de años", fontsize=11)
    else:
        ax.set_title("Sin datos para graficar", fontsize=11)

    fig.tight_layout()
    canvas.draw()
