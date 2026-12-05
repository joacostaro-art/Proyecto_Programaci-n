import json
import os
import sys
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QSplitter,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import analisis
import archivos
import graficos

RUTA_DATASET = "goals_completo.csv"
RUTA_RESPALDO = "goals_pequeno.csv"
RUTA_RESUMEN = "resumen.json"
ARCHIVOS_PROTEGIDOS = (
    RUTA_DATASET.lower(),
    RUTA_RESPALDO.lower(),
    RUTA_RESUMEN.lower(),
    "historial.csv",
)


class DataLabGUI(QMainWindow):
    def __init__(self, df, resumen):
        super().__init__()
        self.df = df
        self.resumen = resumen
        self.resultado_actual = analisis.filtrar_dataset(self.df)
        self.opciones = analisis.obtener_opciones_filtros(self.df)

        self.setWindowTitle("DataLab - Explorador de Goles del Mundial (E3)")
        self.resize(1320, 780)
        self._aplicar_estilos()
        self._construir_interfaz()
        self._cargar_datos_iniciales()

    def _aplicar_estilos(self):
        self.setStyleSheet(
            """
            QMainWindow { background-color: #f4f6f9; }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #cfd8dc;
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #1f4e78;
            }
            QPushButton {
                background-color: #1f4e78;
                color: #ffffff;
                border: none;
                border-radius: 4px;
                padding: 6px 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #163a5c; }
            QPushButton#btnSecundario {
                background-color: #546e7a;
            }
            QPushButton#btnSecundario:hover {
                background-color: #37474f;
            }
            QTableWidget {
                background-color: #ffffff;
                gridline-color: #e0e0e0;
                selection-background-color: #d0e2f2;
                selection-color: #000000;
            }
            QHeaderView::section {
                background-color: #1f4e78;
                color: #ffffff;
                padding: 5px;
                font-weight: bold;
                border: 1px solid #163a5c;
            }
            """
        )

    def _construir_interfaz(self):
        contenedor = QWidget()
        layout_principal = QVBoxLayout(contenedor)

        encabezado = QLabel("DATALAB - EXPLORADOR DE GOLES DE LA COPA MUNDIAL")
        encabezado.setAlignment(Qt.AlignCenter)
        encabezado.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: #1f4e78; padding-top: 6px;"
        )
        layout_principal.addWidget(encabezado)

        subtitulo_grupo = QLabel(
            "Grupo The Com | Integrantes: Juan José Riaño Carreño, Sebastián Meneses Forero, "
            "Daniel Felipe Pachón Perilla, Emanuel Campo Gomez, Johan Mateo Acosta, Juan Pablo Rozo Martínez"
        )
        subtitulo_grupo.setAlignment(Qt.AlignCenter)
        subtitulo_grupo.setWordWrap(True)
        subtitulo_grupo.setStyleSheet(
            "font-size: 12px; color: #546e7a; padding-bottom: 6px;"
        )
        layout_principal.addWidget(subtitulo_grupo)

        self.pestanas = QTabWidget()
        self.pestanas.addTab(self._crear_tab_explorador(), "Explorador y Filtros")
        self.pestanas.addTab(self._crear_tab_estadisticas(), "Estadísticas y Resumen")
        self.pestanas.addTab(self._crear_tab_rankings(), "Rankings y Gráficos")
        self.pestanas.addTab(self._crear_tab_historial(), "Historial y Recuperar")
        layout_principal.addWidget(self.pestanas)

        barra_salida = QHBoxLayout()
        barra_salida.addStretch()
        btn_salir = QPushButton("Salir")
        btn_salir.setStyleSheet("background-color: #c62828; color: white; padding: 6px 20px;")
        btn_salir.clicked.connect(self.close)
        barra_salida.addWidget(btn_salir)
        layout_principal.addLayout(barra_salida)

        self.setCentralWidget(contenedor)

    def _crear_tab_explorador(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        grupo_filtros = QGroupBox("Búsqueda por Texto y Filtros Dinámicos")
        grid = QGridLayout(grupo_filtros)

        self.input_busqueda = QLineEdit()
        self.input_busqueda.setPlaceholderText("Buscar jugador, selección, torneo, partido...")
        self.input_busqueda = QLineEdit()
        self.input_busqueda.setPlaceholderText("Buscar jugador, selección, torneo, partido...")
        self.input_busqueda.returnPressed.connect(self._aplicar_filtros_explorador)
        self.combo_columna = QComboBox()
        self.combo_columna.addItem("Todas")
        if not self.df.empty:
            self.combo_columna.addItems(list(self.df.columns))

        self.combo_torneo = QComboBox()
        self.combo_torneo.addItem("Todos")
        self.combo_torneo.addItems(self.opciones["torneos"])

        self.combo_seleccion = QComboBox()
        self.combo_seleccion.addItem("Todas")
        self.combo_seleccion.addItems(self.opciones["selecciones"])

        self.combo_fase = QComboBox()
        self.combo_fase.addItem("Todas")
        self.combo_fase.addItems(self.opciones["fases"])

        self.combo_periodo = QComboBox()
        self.combo_periodo.addItem("Todos")
        self.combo_periodo.addItems(self.opciones["periodos"])

        self.combo_tipo_gol = QComboBox()
        self.combo_tipo_gol.addItems(self.opciones["tipos_gol"])

        self.spin_min_inicio = QSpinBox()
        self.spin_min_inicio.setRange(0, 150)
        self.spin_min_inicio.setValue(self.opciones["minuto_min"])

        self.spin_min_fin = QSpinBox()
        self.spin_min_fin.setRange(0, 150)
        self.spin_min_fin.setValue(self.opciones["minuto_max"])

        grid.addWidget(QLabel("Texto:"), 0, 0)
        grid.addWidget(self.input_busqueda, 0, 1, 1, 3)
        grid.addWidget(QLabel("Columna:"), 0, 4)
        grid.addWidget(self.combo_columna, 0, 5)

        grid.addWidget(QLabel("Torneo:"), 1, 0)
        grid.addWidget(self.combo_torneo, 1, 1)
        grid.addWidget(QLabel("Selección:"), 1, 2)
        grid.addWidget(self.combo_seleccion, 1, 3)
        grid.addWidget(QLabel("Fase:"), 1, 4)
        grid.addWidget(self.combo_fase, 1, 5)

        grid.addWidget(QLabel("Periodo:"), 2, 0)
        grid.addWidget(self.combo_periodo, 2, 1)
        grid.addWidget(QLabel("Tipo de Gol:"), 2, 2)
        grid.addWidget(self.combo_tipo_gol, 2, 3)
        grid.addWidget(QLabel("Minuto (Desde / Hasta):"), 2, 4)

        layout_minutos = QHBoxLayout()
        layout_minutos.addWidget(self.spin_min_inicio)
        layout_minutos.addWidget(self.spin_min_fin)
        grid.addLayout(layout_minutos, 2, 5)

        barra_botones = QHBoxLayout()
        btn_aplicar = QPushButton("Buscar / Aplicar Filtros")
        btn_aplicar.clicked.connect(self._aplicar_filtros_explorador)
        btn_limpiar = QPushButton("Limpiar Filtros")
        btn_limpiar.setObjectName("btnSecundario")
        btn_limpiar.clicked.connect(self._limpiar_filtros_explorador)
        btn_export_csv = QPushButton("Exportar CSV")
        btn_export_csv.clicked.connect(
            lambda: self._exportar_datos("busqueda_filtrada", self.resultado_actual["filas"], self.resultado_actual["filas"], "csv")
        )
        btn_export_json = QPushButton("Exportar JSON")
        btn_export_json.clicked.connect(
            lambda: self._exportar_datos("busqueda_filtrada", self.resultado_actual["filas"], self.resultado_actual["filas"], "json")
        )

        self.lbl_conteo_explorador = QLabel("Registros encontrados: 0")
        self.lbl_conteo_explorador.setStyleSheet("font-weight: bold; color: #1f4e78;")

        barra_botones.addWidget(btn_aplicar)
        barra_botones.addWidget(btn_limpiar)
        barra_botones.addWidget(btn_export_csv)
        barra_botones.addWidget(btn_export_json)
        barra_botones.addStretch()
        barra_botones.addWidget(self.lbl_conteo_explorador)

        grid.addLayout(barra_botones, 3, 0, 1, 6)
        layout.addWidget(grupo_filtros)

        self.tabla_explorador = self._crear_tabla_base()
        layout.addWidget(self.tabla_explorador)
        return tab

    def _crear_tab_estadisticas(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        grupo_resumen = QGroupBox("Resumen Global del Dataset (Guardado en resumen.json)")
        form_resumen = QFormLayout(grupo_resumen)
        self.lbl_total_reg = QLabel("-")
        self.lbl_sel_unicas = QLabel("-")
        self.lbl_tor_unicos = QLabel("-")
        self.lbl_par_unicos = QLabel("-")
        form_resumen.addRow("Total de registros procesados:", self.lbl_total_reg)
        form_resumen.addRow("Selecciones únicas:", self.lbl_sel_unicas)
        form_resumen.addRow("Torneos únicos:", self.lbl_tor_unicos)
        form_resumen.addRow("Partidos únicos:", self.lbl_par_unicos)

        grupo_stats = QGroupBox("Estadísticas Básicas del Minuto de Regulación")
        form_stats = QFormLayout(grupo_stats)
        self.lbl_stat_total = QLabel("-")
        self.lbl_stat_min = QLabel("-")
        self.lbl_stat_max = QLabel("-")
        self.lbl_stat_prom = QLabel("-")
        self.lbl_stat_med = QLabel("-")
        self.lbl_stat_std = QLabel("-")
        form_stats.addRow("Total de datos numéricos:", self.lbl_stat_total)
        form_stats.addRow("Minuto mínimo:", self.lbl_stat_min)
        form_stats.addRow("Minuto máximo:", self.lbl_stat_max)
        form_stats.addRow("Minuto promedio:", self.lbl_stat_prom)
        form_stats.addRow("Minuto mediana:", self.lbl_stat_med)
        form_stats.addRow("Desviación estándar:", self.lbl_stat_std)

        barra_acciones = QHBoxLayout()
        btn_stats_global = QPushButton("Calcular sobre Dataset Completo")
        btn_stats_global.clicked.connect(lambda: self._actualizar_estadisticas(usar_filtro=False))
        btn_stats_filtro = QPushButton("Calcular sobre Filtro Actual")
        btn_stats_filtro.setObjectName("btnSecundario")
        btn_stats_filtro.clicked.connect(lambda: self._actualizar_estadisticas(usar_filtro=True))
        btn_guardar_stats = QPushButton("Exportar Estadísticas (JSON)")
        btn_guardar_stats.clicked.connect(self._exportar_estadisticas_actuales)

        barra_acciones.addWidget(btn_stats_global)
        barra_acciones.addWidget(btn_stats_filtro)
        barra_acciones.addWidget(btn_guardar_stats)
        barra_acciones.addStretch()

        layout.addWidget(grupo_resumen)
        layout.addWidget(grupo_stats)
        layout.addLayout(barra_acciones)
        layout.addStretch()
        return tab

    def _crear_tab_rankings(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        grupo_ctrl = QGroupBox("Criterios de Agrupación, Mejor Equipo y Visualización")
        barra = QHBoxLayout(grupo_ctrl)

        self.combo_criterio = QComboBox()
        self.combo_criterio.addItems(
            [
                "Mejor equipo por cantidad de goles",
                "Mejor equipo por partidos ganados",
                "Agrupación de goles y tipos de anotación",
            ]
        )
        self.spin_top_n = QSpinBox()
        self.spin_top_n.setRange(3, 30)
        self.spin_top_n.setValue(10)

        self.spin_anio_inicio = QSpinBox()
        self.spin_anio_inicio.setRange(1930, 2026)
        self.spin_anio_inicio.setValue(1930)

        self.spin_anio_fin = QSpinBox()
        self.spin_anio_fin.setRange(1930, 2026)
        self.spin_anio_fin.setValue(2022)

        btn_calcular = QPushButton("Generar Ranking y Gráficos")
        btn_calcular.clicked.connect(self._actualizar_rankings)
        btn_export_rank_csv = QPushButton("Exportar Ranking CSV")
        btn_export_rank_csv.clicked.connect(self._exportar_ranking_csv)
        btn_export_rank_json = QPushButton("Exportar Ranking JSON")
        btn_export_rank_json.clicked.connect(self._exportar_ranking_json)

        barra.addWidget(QLabel("Criterio:"))
        barra.addWidget(self.combo_criterio)
        barra.addWidget(QLabel("Top:"))
        barra.addWidget(self.spin_top_n)
        barra.addWidget(QLabel("Años:"))
        barra.addWidget(self.spin_anio_inicio)
        barra.addWidget(QLabel("-"))
        barra.addWidget(self.spin_anio_fin)
        barra.addWidget(btn_calcular)
        barra.addWidget(btn_export_rank_csv)
        barra.addWidget(btn_export_rank_json)
        barra.addStretch()

        layout.addWidget(grupo_ctrl)

        self.lbl_resultado_destacado = QLabel("")
        self.lbl_resultado_destacado.setStyleSheet(
            "font-size: 13px; font-weight: bold; color: #1f4e78; padding: 6px; background-color: #e8f0fe; border-radius: 4px;"
        )
        layout.addWidget(self.lbl_resultado_destacado)

        divisor = QSplitter(Qt.Horizontal)
        self.tabla_rankings = self._crear_tabla_base()
        self.lienzos_graficos = graficos.crear_lienzos_graficos()

        divisor.addWidget(self.tabla_rankings)
        divisor.addWidget(self.lienzos_graficos["canvas_barras"])
        divisor.addWidget(self.lienzos_graficos["canvas_lineas"])
        divisor.setSizes([380, 460, 460])

        layout.addWidget(divisor)
        return tab

    def _crear_tab_historial(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        divisor = QSplitter(Qt.Horizontal)

        grupo_hist = QGroupBox("Historial de Consultas (historial.csv)")
        layout_hist = QVBoxLayout(grupo_hist)
        btn_recargar_hist = QPushButton("Actualizar Historial")
        btn_recargar_hist.clicked.connect(self._cargar_historial)
        self.tabla_historial = self._crear_tabla_base()
        layout_hist.addWidget(btn_recargar_hist)
        layout_hist.addWidget(self.tabla_historial)

        grupo_rec = QGroupBox("Recuperar Resultado Guardado (.csv o .json)")
        layout_rec = QVBoxLayout(grupo_rec)
        btn_abrir_archivo = QPushButton("Seleccionar Archivo Guardado...")
        btn_abrir_archivo.clicked.connect(self._recuperar_archivo_guardado)
        self.visor_recuperado = QTextEdit()
        self.visor_recuperado.setReadOnly(True)
        layout_rec.addWidget(btn_abrir_archivo)
        layout_rec.addWidget(self.visor_recuperado)

        divisor.addWidget(grupo_hist)
        divisor.addWidget(grupo_rec)
        divisor.setSizes([600, 640])

        layout.addWidget(divisor)
        return tab

    def _crear_tabla_base(self):
        tabla = QTableWidget()
        tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        tabla.setAlternatingRowColors(True)
        tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        return tabla

    def _poblar_tabla(self, tabla, columnas, matriz):
        tabla.clear()
        tabla.setColumnCount(len(columnas))
        tabla.setHorizontalHeaderLabels([str(c) for c in columnas])
        tabla.setRowCount(len(matriz))
        for fila_idx, fila in enumerate(matriz):
            for col_idx, valor in enumerate(fila):
                tabla.setItem(fila_idx, col_idx, QTableWidgetItem(str(valor)))

    def _cargar_datos_iniciales(self):
        self._poblar_tabla(
            self.tabla_explorador,
            self.resultado_actual["columnas"],
            self.resultado_actual["matriz"],
        )
        self.lbl_conteo_explorador.setText(
            f"Registros encontrados: {self.resultado_actual['total']}"
        )
        self._actualizar_estadisticas(usar_filtro=False)
        self._actualizar_rankings()
        self._cargar_historial()

    def _aplicar_filtros_explorador(self):
        texto = self.input_busqueda.text().strip()
        columna = self.combo_columna.currentText()
        torneo = self.combo_torneo.currentText()
        seleccion = self.combo_seleccion.currentText()
        fase = self.combo_fase.currentText()
        periodo = self.combo_periodo.currentText()
        tipo_gol = self.combo_tipo_gol.currentText()
        min_inicio = self.spin_min_inicio.value()
        min_fin = self.spin_min_fin.value()

        if min_inicio > min_fin:
            QMessageBox.warning(
                self,
                "Rango inválido",
                "El minuto inicial no puede ser mayor que el minuto final.",
            )
            return

        self.resultado_actual = analisis.filtrar_dataset(
            self.df,
            torneo=torneo,
            seleccion=seleccion,
            fase=fase,
            periodo=periodo,
            tipo_gol=tipo_gol,
            minuto_min=min_inicio,
            minuto_max=min_fin,
            texto=texto,
            columna_texto=columna,
        )

        if texto:
            archivos.registrar_consulta(texto, self.resultado_actual["total"])
            self._cargar_historial()

        self._poblar_tabla(
            self.tabla_explorador,
            self.resultado_actual["columnas"],
            self.resultado_actual["matriz"],
        )
        self.lbl_conteo_explorador.setText(
            f"Registros encontrados: {self.resultado_actual['total']}"
        )

    def _limpiar_filtros_explorador(self):
        self.input_busqueda.clear()
        self.combo_columna.setCurrentIndex(0)
        self.combo_torneo.setCurrentIndex(0)
        self.combo_seleccion.setCurrentIndex(0)
        self.combo_fase.setCurrentIndex(0)
        self.combo_periodo.setCurrentIndex(0)
        self.combo_tipo_gol.setCurrentIndex(0)
        self.spin_min_inicio.setValue(self.opciones["minuto_min"])
        self.spin_min_fin.setValue(self.opciones["minuto_max"])
        self._aplicar_filtros_explorador()

    def _actualizar_estadisticas(self, usar_filtro=False):
        if usar_filtro:
            if not self.resultado_actual["filas"]:
                QMessageBox.information(
                    self,
                    "Filtro sin resultados",
                    "El filtro actual no tiene registros. Se mostrarán las estadísticas del dataset completo.",
                )
                resumen = self.resumen
                stats = analisis.estadisticas_basicas(self.df)
            else:
                resumen = analisis.generar_resumen_dataset(self.resultado_actual["filas"])
                stats = analisis.estadisticas_basicas(self.resultado_actual["filas"])
        else:
            resumen = self.resumen
            stats = analisis.estadisticas_basicas(self.df)

        self.stats_actuales = stats or {}
        self.lbl_total_reg.setText(str(resumen["total_registros_procesados"]))
        self.lbl_sel_unicas.setText(str(resumen["total_selecciones_unicas"]))
        self.lbl_tor_unicos.setText(str(resumen.get("total_torneos_unicos", "-")))
        self.lbl_par_unicos.setText(str(resumen.get("total_partidos_unicos", "-")))

        if stats:
            self.lbl_stat_total.setText(str(stats["total_datos"]))
            self.lbl_stat_min.setText(f"{stats['minimo']:.0f}'")
            self.lbl_stat_max.setText(f"{stats['maximo']:.0f}'")
            self.lbl_stat_prom.setText(f"{stats['promedio']:.2f}'")
            self.lbl_stat_med.setText(f"{stats['mediana']:.2f}'")
            self.lbl_stat_std.setText(f"{stats['desviacion_estandar']:.2f}'")
        else:
            for lbl in (
                self.lbl_stat_total,
                self.lbl_stat_min,
                self.lbl_stat_max,
                self.lbl_stat_prom,
                self.lbl_stat_med,
                self.lbl_stat_std,
            ):
                lbl.setText("Sin datos")

    def _exportar_estadisticas_actuales(self):
        if not getattr(self, "stats_actuales", None):
            QMessageBox.information(self, "Sin datos", "No hay estadísticas para exportar.")
            return
        self._exportar_datos("estadisticas", [self.stats_actuales], self.stats_actuales, "json")

    def _actualizar_rankings(self):
        anio_inicio = self.spin_anio_inicio.value()
        anio_fin = self.spin_anio_fin.value()

        if anio_inicio > anio_fin:
            QMessageBox.warning(
                self,
                "Rango de años inválido",
                "El año inicial no puede ser mayor que el año final.",
            )
            return

        idx = self.combo_criterio.currentIndex()
        top_n = self.spin_top_n.value()

        if idx == 0:
            res = analisis.mejor_equipo(self.df, criterio="goles", top_n=top_n)
            self.ranking_export_tabla = res["ranking"]
            self.ranking_export_json = res
            columnas = ["Posición", "Selección", "Goles", "Criterio"]
            matriz = [[r["posicion"], r["equipo"], r["valor"], r["criterio"]] for r in res["ranking"]]
            self._poblar_tabla(self.tabla_rankings, columnas, matriz)
            ganadores = ", ".join(res["mejores"]) if res["mejores"] else "Sin datos"
            etiqueta_ganador = "Empate en el primer lugar" if res["es_empate"] else "Mejor selección por goles"
            self.lbl_resultado_destacado.setText(f"{etiqueta_ganador}: {ganadores}")
            graficos.actualizar_grafico_barras(
                self.lienzos_graficos,
                res["equipos_top"],
                res["valores_top"],
                f"Top {top_n} Selecciones por Goles",
            )
            archivos.registrar_consulta("mejor equipo por goles", len(res["ranking"]))
        elif idx == 1:
            res = analisis.mejor_equipo(self.df, criterio="partidos ganados", top_n=top_n)
            self.ranking_export_tabla = res["ranking"]
            self.ranking_export_json = res
            columnas = ["Posición", "Selección", "Partidos Ganados", "Criterio"]
            matriz = [[r["posicion"], r["equipo"], r["valor"], r["criterio"]] for r in res["ranking"]]
            self._poblar_tabla(self.tabla_rankings, columnas, matriz)
            ganadores = ", ".join(res["mejores"]) if res["mejores"] else "Sin datos"
            etiqueta_ganador = "Empate en el primer lugar" if res["es_empate"] else "Mejor selección por partidos ganados"
            self.lbl_resultado_destacado.setText(f"{etiqueta_ganador}: {ganadores}")
            graficos.actualizar_grafico_barras(
                self.lienzos_graficos,
                res["equipos_top"],
                res["valores_top"],
                f"Top {top_n} Selecciones por Partidos Ganados",
            )
            archivos.registrar_consulta("mejor equipo por partidos ganados", len(res["ranking"]))
        else:
            agr = analisis.agrupar_goles_por_seleccion(self.df)
            self.ranking_export_tabla = agr["ranking"]
            self.ranking_export_json = agr
            columnas = ["Posición", "Selección", "Goles"]
            matriz = [[r["posicion"], r["seleccion"], r["goles"]] for r in agr["ranking"]]
            self._poblar_tabla(self.tabla_rankings, columnas, matriz)
            self.lbl_resultado_destacado.setText(
                f"Total goles: {agr['total_goles']} | Jugada regular: {agr['jugada_regular']} ({agr['porcentaje_jugada_regular']}%) | "
                f"Penaltis: {agr['penaltis']} ({agr['porcentaje_penaltis']}%) | Autogoles: {agr['autogoles']} ({agr['porcentaje_autogoles']}%)"
            )
            graficos.actualizar_grafico_barras(
                self.lienzos_graficos,
                agr["selecciones"][:top_n],
                agr["goles"][:top_n],
                f"Top {top_n} Goles por Selección",
            )
            archivos.registrar_consulta("goles por selección", len(agr["ranking"]))

        torneos = analisis.goles_por_torneo(self.df)
        graficos.actualizar_grafico_lineas(
            self.lienzos_graficos,
            torneos["etiquetas"],
            torneos["valores"],
            anio_inicio=anio_inicio,
            anio_fin=anio_fin,
            titulo="Evolución de Goles por Mundial",
        )

        self._cargar_historial()

    def _exportar_ranking_csv(self):
        datos = getattr(self, "ranking_export_tabla", [])
        self._exportar_datos("ranking_selecciones", datos, datos, "csv")

    def _exportar_ranking_json(self):
        datos = getattr(self, "ranking_export_json", {})
        self._exportar_datos("ranking_selecciones", [], datos, "json")

    def _exportar_datos(self, sugerido, tabla, datos_json, formato):
        if (formato == "csv" and not tabla) or (formato == "json" and not datos_json):
            QMessageBox.information(self, "Sin datos", "No hay resultados para guardar.")
            return

        filtro = "Archivos CSV (*.csv)" if formato == "csv" else "Archivos JSON (*.json)"
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar Resultado", sugerido, filtro)
        if not ruta:
            return

        if os.path.basename(ruta).lower() in ARCHIVOS_PROTEGIDOS:
            QMessageBox.warning(
                self,
                "Archivo protegido",
                "No se puede sobrescribir un archivo base del sistema.",
            )
            return

        if formato == "csv":
            if not ruta.lower().endswith(".csv"):
                ruta += ".csv"
            ok = archivos.guardar_resultado_csv(ruta, tabla)
        else:
            if not ruta.lower().endswith(".json"):
                ruta += ".json"
            ok = archivos.guardar_resultado_json(ruta, datos_json)

        if ok:
            QMessageBox.information(self, "Guardado", f"Archivo guardado en:\n{ruta}")
        else:
            QMessageBox.critical(self, "Error", "No se pudo guardar el archivo.")

    def _cargar_historial(self):
        hist = analisis.obtener_historial_consultas()
        self._poblar_tabla(self.tabla_historial, hist["columnas"], hist["matriz"])

    def _recuperar_archivo_guardado(self):
        ruta, _ = QFileDialog.getOpenFileName(
            self,
            "Recuperar Resultado Guardado",
            "",
            "Resultados (*.csv *.json)",
        )
        if not ruta:
            return

        datos = archivos.cargar_resultado_anterior(ruta)
        if datos is None:
            QMessageBox.warning(self, "Error", "No se pudo cargar el archivo seleccionado.")
            return

        texto_formateado = json.dumps(datos, ensure_ascii=False, indent=2)
        self.visor_recuperado.setPlainText(texto_formateado)
        cantidad = len(datos["filas"]) if isinstance(datos, dict) and "filas" in datos else (len(datos) if isinstance(datos, list) else 1)
        archivos.registrar_consulta("recuperar " + os.path.basename(ruta), cantidad)
        self._cargar_historial()


def cargar_datos():
    return analisis.cargar_dataset_pandas(RUTA_DATASET, RUTA_RESPALDO)


def generar_resumen_inicial(df):
    resumen = analisis.generar_resumen_dataset(df)
    archivos.guardar_resultado_json(RUTA_RESUMEN, resumen)
    return resumen


def iniciar_gui():
    df = cargar_datos()
    resumen = generar_resumen_inicial(df)
    app = QApplication(sys.argv)
    if df.empty:
        QMessageBox.critical(
            None,
            "Error de carga",
            f"No se pudo cargar '{RUTA_DATASET}' ni '{RUTA_RESPALDO}'.",
        )
        return 1
    ventana = DataLabGUI(df, resumen)
    ventana.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(iniciar_gui())