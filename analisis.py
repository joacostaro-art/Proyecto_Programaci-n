import csv
import os
import pandas as pd
import archivos

RUTA_DATASET = "goals_completo.csv"
RUTA_RESPALDO = "goals_pequeno.csv"
COLUMNAS_NUMERICAS = (
    "key_id",
    "home_team",
    "away_team",
    "shirt_number",
    "minute_regulation",
    "minute_stoppage",
    "own_goal",
    "penalty",
)


def _reparar_codificacion(valor):
    if not isinstance(valor, str):
        return valor
    for enc in ("cp1252", "latin1"):
        try:
            return valor.encode(enc).decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            continue
    return valor


def _limpiar_dataframe(df):
    if df is None or df.empty:
        return pd.DataFrame()
    df_limpio = df.copy()
    for col in df_limpio.columns:
        if col in COLUMNAS_NUMERICAS:
            df_limpio[col] = pd.to_numeric(df_limpio[col], errors="coerce").fillna(0).astype(int)
        else:
            df_limpio[col] = (
                df_limpio[col]
                .fillna("")
                .astype(str)
                .str.strip()
                .map(_reparar_codificacion)
            )
    return df_limpio


def cargar_dataset_pandas(ruta_documento=RUTA_DATASET, ruta_respaldo=RUTA_RESPALDO):
    rutas = [r for r in (ruta_documento, ruta_respaldo) if r]
    for ruta in rutas:
        if os.path.exists(ruta):
            try:
                df = pd.read_csv(ruta, encoding="utf-8")
                if not df.empty:
                    return _limpiar_dataframe(df)
            except Exception:
                continue
    return pd.DataFrame()


def obtener_columnas_y_filas(df):
    df_valido = _asegurar_dataframe(df)
    if df_valido.empty:
        return [], []
    return list(df_valido.columns), df_valido.to_dict(orient="records")


def _asegurar_dataframe(datos, filas=None):
    if isinstance(datos, pd.DataFrame):
        return datos
    if filas is not None:
        return _limpiar_dataframe(pd.DataFrame(filas))
    if isinstance(datos, tuple) and len(datos) == 2:
        return _limpiar_dataframe(pd.DataFrame(datos[1]))
    if isinstance(datos, list):
        return _limpiar_dataframe(pd.DataFrame(datos))
    return pd.DataFrame()


def _empaquetar_tabla(df):
    if df is None or df.empty:
        columnas = list(df.columns) if isinstance(df, pd.DataFrame) else []
        return {
            "columnas": columnas,
            "filas": [],
            "matriz": [],
            "total": 0,
        }
    return {
        "columnas": list(df.columns),
        "filas": df.to_dict(orient="records"),
        "matriz": df.astype(str).values.tolist(),
        "total": int(len(df)),
    }


def obtener_opciones_filtros(datos, filas=None):
    df = _asegurar_dataframe(datos, filas)
    if df.empty:
        return {
            "torneos": [],
            "selecciones": [],
            "fases": [],
            "periodos": [],
            "tipos_gol": ["Todos", "Jugada regular", "Penalti", "Autogol"],
            "minuto_min": 0,
            "minuto_max": 120,
        }
    min_val = int(df["minute_regulation"].min()) if "minute_regulation" in df.columns else 0
    max_val = int(df["minute_regulation"].max()) if "minute_regulation" in df.columns else 120
    return {
        "torneos": sorted(df["tournament_name"].replace("", pd.NA).dropna().unique().tolist()) if "tournament_name" in df.columns else [],
        "selecciones": sorted(df["team_name"].replace("", pd.NA).dropna().unique().tolist()) if "team_name" in df.columns else [],
        "fases": sorted(df["stage_name"].replace("", pd.NA).dropna().unique().tolist()) if "stage_name" in df.columns else [],
        "periodos": sorted(df["match_period"].replace("", pd.NA).dropna().unique().tolist()) if "match_period" in df.columns else [],
        "tipos_gol": ["Todos", "Jugada regular", "Penalti", "Autogol"],
        "minuto_min": min_val,
        "minuto_max": max_val,
    }


def buscar_texto(datos, termino="", columna=None, filas=None, registrar=True):
    df = _asegurar_dataframe(datos, filas)
    termino_limpio = str(termino).strip()
    if df.empty or not termino_limpio:
        resultado = _empaquetar_tabla(df.iloc[0:0] if not df.empty else df)
        resultado["termino"] = termino_limpio
        resultado["columna"] = columna if columna else "Todas"
        return resultado

    if columna and columna in df.columns and columna != "Todas":
        mascara = df[columna].astype(str).str.contains(termino_limpio, case=False, na=False, regex=False)
    else:
        mascara = (
            df.astype(str)
            .apply(lambda col: col.str.contains(termino_limpio, case=False, na=False, regex=False))
            .any(axis=1)
        )

    df_filtrado = df.loc[mascara].copy()
    resultado = _empaquetar_tabla(df_filtrado)
    resultado["termino"] = termino_limpio
    resultado["columna"] = columna if columna else "Todas"

    if registrar:
        archivos.registrar_consulta(termino_limpio, resultado["total"])

    return resultado


Buscar_Texto = buscar_texto


def filtrar_dataset(
    datos,
    torneo=None,
    seleccion=None,
    fase=None,
    periodo=None,
    tipo_gol=None,
    minuto_min=None,
    minuto_max=None,
    texto=None,
    columna_texto=None,
    filas=None,
):
    df = _asegurar_dataframe(datos, filas)
    if df.empty:
        return _empaquetar_tabla(df)

    mascara = pd.Series(True, index=df.index)

    if torneo and torneo != "Todos" and "tournament_name" in df.columns:
        mascara &= df["tournament_name"] == torneo

    if seleccion and seleccion != "Todas" and "team_name" in df.columns:
        mascara &= df["team_name"] == seleccion

    if fase and fase != "Todas" and "stage_name" in df.columns:
        mascara &= df["stage_name"] == fase

    if periodo and periodo != "Todos" and "match_period" in df.columns:
        mascara &= df["match_period"] == periodo

    if tipo_gol and tipo_gol != "Todos":
        if tipo_gol == "Penalti" and "penalty" in df.columns:
            mascara &= pd.to_numeric(df["penalty"], errors="coerce").fillna(0) == 1
        elif tipo_gol == "Autogol" and "own_goal" in df.columns:
            mascara &= pd.to_numeric(df["own_goal"], errors="coerce").fillna(0) == 1
        elif tipo_gol == "Jugada regular":
            if "penalty" in df.columns:
                mascara &= pd.to_numeric(df["penalty"], errors="coerce").fillna(0) == 0
            if "own_goal" in df.columns:
                mascara &= pd.to_numeric(df["own_goal"], errors="coerce").fillna(0) == 0

    if minuto_min is not None and "minute_regulation" in df.columns:
        minutos = pd.to_numeric(df["minute_regulation"], errors="coerce")
        mascara &= minutos >= int(minuto_min)

    if minuto_max is not None and "minute_regulation" in df.columns:
        minutos = pd.to_numeric(df["minute_regulation"], errors="coerce")
        mascara &= minutos <= int(minuto_max)

    df_filtrado = df.loc[mascara].copy()

    if texto and str(texto).strip():
        return buscar_texto(df_filtrado, termino=texto, columna=columna_texto, registrar=False)

    return _empaquetar_tabla(df_filtrado)


def estadisticas_basicas(datos, filas=None):
    df = _asegurar_dataframe(datos, filas)
    if df.empty or "minute_regulation" not in df.columns:
        return None

    serie = pd.to_numeric(df["minute_regulation"], errors="coerce").dropna()
    if serie.empty:
        return None

    return {
        "total_datos": int(serie.count()),
        "minimo": float(serie.min()),
        "maximo": float(serie.max()),
        "promedio": round(float(serie.mean()), 2),
        "mediana": round(float(serie.median()), 2),
        "desviacion_estandar": round(float(serie.std(ddof=0)), 2),
    }


def generar_resumen_dataset(datos, filas=None):
    df = _asegurar_dataframe(datos, filas)
    if df.empty:
        return {
            "total_registros_procesados": 0,
            "total_selecciones_unicas": 0,
            "total_torneos_unicos": 0,
            "total_partidos_unicos": 0,
            "lista_selecciones": [],
            "estadisticas_minuto_gol": {
                "maximo": 0,
                "minimo": 0,
                "promedio": 0,
            },
        }

    if "team_name" in df.columns:
        selecciones = sorted(df["team_name"].astype(str).str.strip().replace("", pd.NA).dropna().unique().tolist())
    else:
        selecciones = []

    stats = estadisticas_basicas(df)
    if stats:
        maximo = round(stats["maximo"], 1)
        minimo = round(stats["minimo"], 1)
        promedio = round(stats["promedio"], 2)
    else:
        maximo = minimo = promedio = 0

    return {
        "total_registros_procesados": int(len(df)),
        "total_selecciones_unicas": int(len(selecciones)),
        "total_torneos_unicos": int(df["tournament_name"].nunique()) if "tournament_name" in df.columns else 0,
        "total_partidos_unicos": int(df["match_id"].nunique()) if "match_id" in df.columns else 0,
        "lista_selecciones": selecciones,
        "estadisticas_minuto_gol": {
            "maximo": maximo,
            "minimo": minimo,
            "promedio": promedio,
        },
    }


def agrupar_goles_por_seleccion(datos, filas=None):
    df = _asegurar_dataframe(datos, filas)
    if df.empty or "team_name" not in df.columns:
        return {
            "ranking": [],
            "selecciones": [],
            "goles": [],
            "jugada_regular": 0,
            "penaltis": 0,
            "autogoles": 0,
            "total_goles": 0,
            "porcentaje_jugada_regular": 0.0,
            "porcentaje_penaltis": 0.0,
            "porcentaje_autogoles": 0.0,
        }

    equipos_validos = df["team_name"].astype(str).str.strip()
    equipos_validos = equipos_validos[equipos_validos != ""]
    conteo = equipos_validos.value_counts().reset_index()
    conteo.columns = ["seleccion", "goles"]
    conteo = conteo.sort_values(by=["goles", "seleccion"], ascending=[False, True]).reset_index(drop=True)
    conteo["posicion"] = conteo.index + 1

    ranking = conteo[["posicion", "seleccion", "goles"]].to_dict(orient="records")
    selecciones = conteo["seleccion"].tolist()
    goles = conteo["goles"].astype(int).tolist()

    total_goles = int(len(df))
    penaltis = int((pd.to_numeric(df["penalty"], errors="coerce").fillna(0) == 1).sum()) if "penalty" in df.columns else 0
    autogoles = int((pd.to_numeric(df["own_goal"], errors="coerce").fillna(0) == 1).sum()) if "own_goal" in df.columns else 0
    jugada_regular = max(0, total_goles - penaltis - autogoles)

    porc_reg = round((jugada_regular / total_goles) * 100, 1) if total_goles > 0 else 0.0
    porc_pen = round((penaltis / total_goles) * 100, 1) if total_goles > 0 else 0.0
    porc_auto = round((autogoles / total_goles) * 100, 1) if total_goles > 0 else 0.0

    return {
        "ranking": ranking,
        "selecciones": selecciones,
        "goles": goles,
        "jugada_regular": jugada_regular,
        "penaltis": penaltis,
        "autogoles": autogoles,
        "total_goles": total_goles,
        "porcentaje_jugada_regular": porc_reg,
        "porcentaje_penaltis": porc_pen,
        "porcentaje_autogoles": porc_auto,
    }


def contar_goles(datos, filas=None):
    df = _asegurar_dataframe(datos, filas)
    if df.empty or "team_name" not in df.columns:
        return {}
    equipos = df["team_name"].astype(str).str.strip()
    equipos = equipos[equipos != ""]
    conteo = equipos.value_counts()
    return {str(equipo): int(cantidad) for equipo, cantidad in conteo.items()}


def armar_marcadores(datos, filas=None):
    df = _asegurar_dataframe(datos, filas)
    requeridas = {"match_id", "match_name", "team_name"}
    if df.empty or not requeridas.issubset(df.columns):
        return {}

    df_valido = df[["match_id", "match_name", "team_name"]].copy()
    for col in ("match_id", "match_name", "team_name"):
        df_valido[col] = df_valido[col].astype(str).str.strip()
    df_valido = df_valido[
        (df_valido["match_id"] != "")
        & (df_valido["match_name"] != "")
        & (df_valido["team_name"] != "")
    ]
    if df_valido.empty:
        return {}

    partidos = {}
    unicos = df_valido[["match_id", "match_name"]].drop_duplicates("match_id")
    for id_partido, nombre_partido in zip(unicos["match_id"], unicos["match_name"]):
        separador = " vs " if " vs " in nombre_partido else " v "
        partidos[id_partido] = {nombre.strip(): 0 for nombre in nombre_partido.split(separador)}

    goles_partido = df_valido.groupby(["match_id", "team_name"]).size()
    for (id_partido, equipo), cantidad in goles_partido.items():
        partidos[id_partido][equipo] = int(cantidad)

    return partidos


def contar_partidos_ganados(partidos):
    ganados = {}
    for marcador in partidos.values():
        if len(marcador) != 2:
            continue
        (equipo_a, goles_a), (equipo_b, goles_b) = marcador.items()
        if goles_a > goles_b:
            ganados[equipo_a] = ganados.get(equipo_a, 0) + 1
        elif goles_b > goles_a:
            ganados[equipo_b] = ganados.get(equipo_b, 0) + 1
    return ganados


def armar_ranking(datos):
    return sorted(
        [(str(equipo), int(valor)) for equipo, valor in datos.items()],
        key=lambda par: (-par[1], par[0]),
    )


def buscar_mejores(ranking):
    if not ranking:
        return []
    mejor_valor = ranking[0][1]
    return [equipo for equipo, valor in ranking if valor == mejor_valor]


def mejor_equipo(datos, criterio="goles", top_n=5, filas=None):
    df = _asegurar_dataframe(datos, filas)
    criterio_norm = str(criterio).strip().casefold()

    if criterio_norm in ("partidos ganados", "partidos_ganados", "victorias", "2"):
        metricas = contar_partidos_ganados(armar_marcadores(df))
        titulo = "partidos ganados"
    else:
        metricas = contar_goles(df)
        titulo = "goles"

    ranking_tuplas = armar_ranking(metricas)
    mejores = buscar_mejores(ranking_tuplas)
    ranking_estructurado = [
        {"posicion": idx, "equipo": equipo, "valor": valor, "criterio": titulo}
        for idx, (equipo, valor) in enumerate(ranking_tuplas, start=1)
    ]
    top_estructurado = ranking_estructurado[:top_n]

    return {
        "criterio": titulo,
        "ranking": ranking_estructurado,
        "top": top_estructurado,
        "equipos_top": [item["equipo"] for item in top_estructurado],
        "valores_top": [item["valor"] for item in top_estructurado],
        "mejores": mejores,
        "es_empate": len(mejores) > 1,
    }


def goles_por_torneo(datos, filas=None):
    df = _asegurar_dataframe(datos, filas)
    if df.empty or "tournament_name" not in df.columns:
        return {"etiquetas": [], "valores": [], "filas": []}
    serie = df["tournament_name"].astype(str).str.strip()
    serie = serie[serie != ""].value_counts()
    df_res = serie.reset_index()
    df_res.columns = ["torneo", "goles"]
    return {
        "etiquetas": df_res["torneo"].tolist(),
        "valores": df_res["goles"].astype(int).tolist(),
        "filas": df_res.to_dict(orient="records"),
    }


def goles_por_periodo(datos, filas=None):
    df = _asegurar_dataframe(datos, filas)
    if df.empty or "match_period" not in df.columns:
        return {"etiquetas": [], "valores": [], "filas": []}
    serie = df["match_period"].astype(str).str.strip()
    serie = serie[serie != ""].value_counts()
    df_res = serie.reset_index()
    df_res.columns = ["periodo", "goles"]
    return {
        "etiquetas": df_res["periodo"].tolist(),
        "valores": df_res["goles"].astype(int).tolist(),
        "filas": df_res.to_dict(orient="records"),
    }


def obtener_historial_consultas(ruta_historial="historial.csv"):
    columnas = ["Fecha y Hora", "Consulta", "Resultados"]
    if not os.path.exists(ruta_historial):
        return {"columnas": columnas, "filas": [], "matriz": [], "total": 0}
    registros = []
    try:
        with open(ruta_historial, mode="r", encoding="utf-8") as archivo:
            lector = csv.reader(archivo)
            for fila in lector:
                if len(fila) >= 3:
                    registros.append(
                        {
                            "Fecha y Hora": fila[0],
                            "Consulta": fila[1],
                            "Resultados": fila[2],
                        }
                    )
    except Exception:
        return {"columnas": columnas, "filas": [], "matriz": [], "total": 0}

    df_hist = pd.DataFrame(registros, columns=columnas)
    return _empaquetar_tabla(df_hist)