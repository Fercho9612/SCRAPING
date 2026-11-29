# -*- coding: utf-8 -*-
"""
API web ligera para publicar los resultados del scraper de Éxito Colombia.
No ejecuta Selenium: sirve los CSV que genera el pipeline (data/).
"""
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request, send_file

# src/app.py -> la raíz del proyecto es el nivel superior (igual que SCRAPING.py)
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("DATA_DIR", BASE_DIR / "data"))

CATALOGO = DATA_DIR / "catalogo_exito.csv"
DETALLES = DATA_DIR / "detalles_sentimientos_exito.csv"

# Rango razonable en COP para computadores / All-in-One y evitar valores concatenados
PRECIO_MIN_VALIDO = 100_000
PRECIO_MAX_VALIDO = 50_000_000

app = Flask(__name__, template_folder="templates")
app.config["TEMPLATES_AUTO_RELOAD"] = os.environ.get("FLASK_ENV") != "production"
app.json.ensure_ascii = False  # respeta tildes y ñ en el JSON


def _leer(ruta):
    """Lee un CSV probando varias codificaciones; ignora filas mal formadas."""
    if not ruta.exists():
        return None
    for enc in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            df = pd.read_csv(
                ruta,
                encoding=enc,
                quotechar='"',
                on_bad_lines="skip",
            )
            if df is not None and not df.empty:
                return df
        except UnicodeDecodeError:
            continue
        except Exception:
            try:
                df = pd.read_csv(
                    ruta,
                    encoding=enc,
                    sep=None,
                    engine="python",
                    quotechar='"',
                    on_bad_lines="skip",
                )
                if df is not None and not df.empty:
                    return df
            except Exception:
                continue
    return None


def _parsear_precio_texto(texto_precio):
    """
    Intenta extraer un precio válido en COP desde un texto como '$ 2.399.000'.
    Devuelve float o np.nan si no encuentra un monto razonable.
    """
    if texto_precio is None or (isinstance(texto_precio, float) and np.isnan(texto_precio)):
        return np.nan
    s = str(texto_precio)
    # Busca patrones tipo $ 2.399.000 o 2.399.000 o 2399000
    candidatos = re.findall(r"(?:\$\s*)?(\d{1,3}(?:[.\s]\d{3})+|\d{6,8})", s)
    valores_validos = []
    for c in candidatos:
        limpio = re.sub(r"[^\d]", "", c)
        if not limpio:
            continue
        val = float(limpio)
        if PRECIO_MIN_VALIDO <= val <= PRECIO_MAX_VALIDO:
            valores_validos.append(val)
    if not valores_validos:
        return np.nan
    # En vitrinas de e-commerce suele aparecer primero tachado/normal o el vigente;
    # si hay varios válidos, tomamos el menor/vigente o el primero según convenga.
    return float(min(valores_validos))


def _extraer_precio_limpio(row):
    """
    Obtiene un precio numérico limpio por fila:
    1) Usa precio_num si es numérico y está en rango COP válido.
    2) Si está inflado/concatenado o faltante, intenta extraerlo desde 'precio'.
    """
    val_num = np.nan
    if "precio_num" in row.index and pd.notna(row["precio_num"]):
        try:
            # Evita que un entero gigante se convierta en float con notación científica rara
            raw_str = str(row["precio_num"]).strip()
            if re.fullmatch(r"\d+(?:\.\d+)?", raw_str):
                # Si es un string con muchos dígitos concatenados (> 8 dígitos enteros), no es un precio simple
                parte_entera = raw_str.split(".")[0]
                if len(parte_entera) <= 8:
                    posible = float(raw_str)
                    if PRECIO_MIN_VALIDO <= posible <= PRECIO_MAX_VALIDO:
                        val_num = posible
        except Exception:
            val_num = np.nan

    if np.isnan(val_num) and "precio" in row.index:
        val_num = _parsear_precio_texto(row["precio"])

    return val_num


def _extraer_marca(nombre):
    texto = str(nombre or "").strip()
    if not texto:
        return "Otras"
    # Si empieza con palabras genéricas como "Portátil", "Computador", "PC", "All", toma la siguiente
    palabras = texto.split()
    genericas = {"PORTÁTIL", "PORTATIL", "COMPUTADOR", "PC", "ALL", "TORRE", "EQUIPO", "NOTEBOOK", "LAPTOP"}
    elegida = palabras[0]
    for p in palabras:
        limpia_p = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúÑñ0-9-]", "", p).upper()
        if limpia_p and limpia_p not in genericas:
            elegida = p
            break
    limpia = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúÑñ0-9-]", "", elegida)
    return limpia.upper() if limpia else "Otras"


def _obtener_sentimiento_principal(det, cat=None):
    candidatos_df = [df for df in (det, cat) if df is not None and not df.empty]
    nombres_posibles = [
        "sentimiento",
        "sentimientos",
        "polaridad",
        "clasificacion_sentimiento",
        "analisis_sentimiento",
        "sentiment",
        "label",
        "etiqueta",
    ]

    for df in candidatos_df:
        # Coincidencia exacta o insensible a mayúsculas/tildes
        cols_map = {str(c).strip().lower(): c for c in df.columns}
        for candidato in nombres_posibles:
            if candidato in cols_map:
                col_real = cols_map[candidato]
                serie = df[col_real].dropna().astype(str).str.strip()
                serie = serie[serie != ""]
                if not serie.empty:
                    return str(serie.mode().iloc[0])

    return "No disponible"


@app.route("/")
def home():
    if request.args.get("formato") == "json":
        return jsonify({
            "proyecto": "Scraping de computadores - Éxito Colombia",
            "estado": "activo",
            "endpoints": ["/health", "/resumen", "/catalogo.csv", "/detalles.csv"],
        })

    cat = _leer(CATALOGO)
    det = _leer(DETALLES)
    sentimiento_top = _obtener_sentimiento_principal(det, cat)

    if cat is None or cat.empty:
        return render_template(
            "dashboard.html",
            sin_datos=True,
            marcas=[],
            marca_seleccionada="Todas",
            kpis={
                "total": 0,
                "promedio": "$0",
                "minimo": "$0",
                "maximo": "$0",
                "sentimiento_top": sentimiento_top,
            },
            grafico_labels=[],
            grafico_valores=[],
            productos=[],
        )

    df = cat.copy()
    nombre_col = (
        "producto"
        if "producto" in df.columns
        else ("nombre" if "nombre" in df.columns else df.columns[0])
    )
    df["_marca"] = df[nombre_col].apply(_extraer_marca)
    df["_precio_limpio"] = df.apply(_extraer_precio_limpio, axis=1)

    marcas = sorted(df["_marca"].dropna().unique().tolist())
    marca_sel = request.args.get("marca", "Todas")
    if marca_sel != "Todas" and marca_sel in marcas:
        df_filtrado = df[df["_marca"] == marca_sel]
    else:
        marca_sel = "Todas"
        df_filtrado = df

    precios_validos = df_filtrado["_precio_limpio"].dropna()
    fmt = lambda n: f"${int(round(n)):,}".replace(",", ".")

    kpis = {
        "total": int(len(df_filtrado)),
        "promedio": fmt(precios_validos.mean()) if len(precios_validos) > 0 else "No disponible",
        "minimo": fmt(precios_validos.min()) if len(precios_validos) > 0 else "No disponible",
        "maximo": fmt(precios_validos.max()) if len(precios_validos) > 0 else "No disponible",
        "sentimiento_top": sentimiento_top,
    }

    conteo_marcas = df["_marca"].value_counts().head(10)
    grafico_labels = [str(k) for k in conteo_marcas.index]
    grafico_valores = [int(v) for v in conteo_marcas.values]

    filas = []
    for _, row in df_filtrado.head(60).iterrows():
        if pd.notna(row["_precio_limpio"]):
            precio_txt = fmt(row["_precio_limpio"])
        elif "precio" in row and pd.notna(row["precio"]):
            # Limpia saltos de línea excesivos si se muestra texto crudo
            precio_txt = " ".join(str(row["precio"]).split())[:45]
        else:
            precio_txt = "No disponible"

        filas.append({
            "producto": str(row[nombre_col]),
            "marca": str(row["_marca"]),
            "precio": precio_txt,
            "url": str(row["url_detalle"]) if "url_detalle" in row and pd.notna(row["url_detalle"]) else "#",
        })

    return render_template(
        "dashboard.html",
        sin_datos=False,
        marcas=marcas,
        marca_seleccionada=marca_sel,
        kpis=kpis,
        grafico_labels=grafico_labels,
        grafico_valores=grafico_valores,
        productos=filas,
    )


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "catalogo_disponible": CATALOGO.exists(),
        "detalles_disponible": DETALLES.exists(),
    })


@app.route("/resumen")
def resumen():
    try:
        cat = _leer(CATALOGO)
        if cat is None:
            return jsonify({"error": "catalogo_exito.csv no disponible o ilegible"}), 404

        salida = {"total_productos": int(len(cat))}

        precios_serie = cat.apply(_extraer_precio_limpio, axis=1).dropna()
        if len(precios_serie) > 0:
            salida["precio_min"] = int(round(precios_serie.min()))
            salida["precio_max"] = int(round(precios_serie.max()))
            salida["precio_promedio"] = int(round(precios_serie.mean()))
            salida["precios_validos"] = int(len(precios_serie))

        det = _leer(DETALLES)
        if det is not None and not det.empty and "sentimiento" in det.columns:
            conteo = det["sentimiento"].dropna().value_counts()
            salida["sentimientos"] = {str(k): int(v) for k, v in conteo.items()}
            salida["productos_analizados"] = int(len(det))
        return jsonify(salida)
    except Exception as e:
        app.logger.exception("Fallo en /resumen")
        return jsonify({"error": "no se pudo generar el resumen", "detalle": str(e)}), 500


@app.route("/catalogo.csv")
def catalogo():
    if not CATALOGO.exists():
        return jsonify({"error": "CSV aún no generado"}), 404
    return send_file(CATALOGO, mimetype="text/csv", download_name="catalogo_exito.csv")


@app.route("/detalles.csv")
def detalles():
    if not DETALLES.exists():
        return jsonify({"error": "CSV aún no generado"}), 404
    return send_file(DETALLES, mimetype="text/csv", download_name="detalles_sentimientos_exito.csv")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))