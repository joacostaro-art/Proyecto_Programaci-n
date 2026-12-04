import csv
import json
import os
from datetime import datetime
import pandas as pd

RUTA_HISTORIAL = "historial.csv"


def _serializar_json(obj):
    """Convierte objetos de Pandas/NumPy a tipos nativos serializables en JSON."""
    if isinstance(obj, pd.DataFrame):
        return obj.to_dict(orient="records")
    if hasattr(obj, "item"):
        return obj.item()
    raise TypeError(f"Tipo no serializable en JSON: {type(obj).__name__}")


def _normalizar_datos_csv(datos):
    """Desempaqueta estructuras de analisis.py para escritura CSV."""
    if isinstance(datos, dict):
        if "filas" in datos and isinstance(datos["filas"], list):
            return datos["filas"]
        return [datos] if datos else []
    return datos


def cargar_dataset(ruta_documento):
    """Carga un CSV y devuelve (columnas, filas) como lista de diccionarios."""
    if not ruta_documento or not os.path.exists(ruta_documento):
        return [], []
    try:
        with open(ruta_documento, mode="r", encoding="utf-8-sig", newline="") as f:
            lector = csv.DictReader(f)
            columnas = list(lector.fieldnames) if lector.fieldnames else []
            filas = [dict(fila) for fila in lector]
        return columnas, filas
    except OSError:
        return [], []


def guardar_resultado_csv(ruta_archivo, datos, columnas=None):
    """
    Exporta resultados a CSV.
    Compatible con DataFrame de Pandas, diccionarios de analisis.py,
    listas de diccionarios y listas de filas.
    """
    if not ruta_archivo or datos is None:
        return False

    if not ruta_archivo.lower().endswith(".csv"):
        ruta_archivo = f"{ruta_archivo}.csv"

    try:
        if isinstance(datos, pd.DataFrame):
            if datos.empty:
                return False
            datos.to_csv(ruta_archivo, index=False, encoding="utf-8")
            return True

        datos_norm = _normalizar_datos_csv(datos)
        if not datos_norm:
            return False

        if isinstance(datos_norm[0], dict):
            campos = list(columnas) if columnas else list(datos_norm[0].keys())
            with open(ruta_archivo, mode="w", newline="", encoding="utf-8") as f:
                escritor = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
                escritor.writeheader()
                escritor.writerows(datos_norm)
        else:
            with open(ruta_archivo, mode="w", newline="", encoding="utf-8") as f:
                escritor = csv.writer(f)
                if columnas:
                    escritor.writerow(columnas)
                escritor.writerows(datos_norm)
        return True
    except (OSError, ValueError, TypeError):
        return False


def guardar_resultado_json(ruta_archivo, datos):
    """Exporta resultados a un archivo JSON."""
    if not ruta_archivo or datos is None:
        return False

    try:
        with open(ruta_archivo, mode="w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=4, default=_serializar_json)
        return True
    except (OSError, TypeError):
        return False


def cargar_resultado_anterior(ruta_archivo):
    """Abre y lee archivos previamente exportados (.csv o .json)."""
    if not ruta_archivo or not os.path.exists(ruta_archivo):
        return None

    ruta_lower = ruta_archivo.lower()
    if ruta_lower.endswith(".csv"):
        columnas, filas = cargar_dataset(ruta_archivo)
        return {"columnas": columnas, "filas": filas} if columnas or filas else None

    if ruta_lower.endswith(".json"):
        try:
            with open(ruta_archivo, mode="r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError):
            return None

    return None


def registrar_consulta(termino_buscado, numero_resultados, ruta_historial=RUTA_HISTORIAL):
    """Registra una consulta realizada desde la aplicación en historial.csv."""
    termino = str(termino_buscado).strip()
    if not termino:
        return False

    fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M")
    fila_guardar = [fecha_hora, termino, f"{numero_resultados} resultados"]
    try:
        with open(ruta_historial, mode="a", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(fila_guardar)
        return True
    except OSError:
        return False


def leer_historial(ruta_historial=RUTA_HISTORIAL):
    """Lee historial.csv y devuelve una lista de diccionarios para la interfaz."""
    if not os.path.exists(ruta_historial):
        return []

    registros = []
    try:
        with open(ruta_historial, mode="r", encoding="utf-8-sig", newline="") as archivo:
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
        return registros
    except OSError:
        return []
